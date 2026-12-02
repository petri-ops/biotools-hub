"""Run orchestration: validate, execute, collect, interpret, report."""

from __future__ import annotations

import json
import os
import platform
import re
import shlex
import socket
import sys
from shutil import which
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from . import __version__
from .core.config import Settings
from .core.errors import BioToolsError, ExecutionError, LLMError
from .core.models import ToolSpec
from .core.render import coerce_inputs, coerce_params
from .core.rules import evaluate_rules
from .core.util import (
    atomic_write,
    dump_json,
    iso_now,
    sha256_file,
    slugify,
)
from .results.metrics import (
    MetricResult,
    ResultRecord,
    collect_results,
    display_metric,
    extract_metrics,
    preview_result,
)
from .results.report import build_context, write_reports
from .runtime import make_backend

TERMINAL_STATUSES = {"success", "failed", "partial", "dry_run"}


@dataclass
class RunResult:
    manifest: dict[str, Any]
    run_dir: Path
    report_md: Path | None
    report_html: Path | None

    @property
    def status(self) -> str:
        return self.manifest.get("status", "unknown")

    @property
    def run_id(self) -> str:
        return self.manifest["run_id"]


def _unique_run_dir(root: Path, run_id: str) -> Path:
    candidate = root / run_id
    if not candidate.exists():
        return candidate
    for index in range(2, 1000):
        candidate = root / f"{run_id}_{index}"
        if not candidate.exists():
            return candidate
    raise ExecutionError(f"cannot allocate a unique run directory for {run_id}")


def _dry_run_warnings(spec: ToolSpec, backend_name: str) -> list[str]:
    """Warn when a dry-run would succeed in rendering but fail in execution."""
    warnings: list[str] = []
    if backend_name not in ("local", "mock"):
        return warnings
    container_active = bool(spec.execution.container) and (
        os.environ.get("BIOTOOLS_DISABLE_CONTAINER") != "1"
    )
    if container_active:
        if which("docker") is None:
            warnings.append(
                "spec 声明了工具容器但本机没有 docker；实际运行会失败"
            )
        return warnings
    tools = list(spec.execution.require_tools)
    if not tools and spec.execution.mode == "command" and spec.execution.command:
        # Heuristic: look for the spec id (or a close variant) as a command word.
        command = spec.execution.command
        candidates = [spec.id, spec.name.lower()]
        if spec.id == "featurecounts":
            candidates.insert(0, "featureCounts")
        for candidate in candidates:
            if re.search(rf"\b{re.escape(candidate)}\b", command, re.IGNORECASE):
                tools = [candidate if candidate != spec.name.lower() else spec.id]
                break
    for tool in tools:
        if which(tool) is None:
            warnings.append(f"工具 {tool} 不在 PATH，实际运行会失败")
    return warnings


def _default_run_id(spec: ToolSpec, sample: str) -> str:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return slugify(f"{stamp}_{spec.id}_{sample}", max_len=80)


def _derive_sample(spec: ToolSpec, inputs: dict[str, Any], params: dict[str, Any]) -> str:
    for key in ("sample", "sample_id", "prefix"):
        if key in params and params[key]:
            return slugify(str(params[key]))
    for slot in spec.inputs:
        value = inputs.get(slot.name)
        if isinstance(value, list) and value:
            value = value[0]
        if isinstance(value, str) and value:
            stem = Path(value).name
            for suffix in (".gz", ".bz2", ".xz", ".fastq", ".fq", ".bam", ".cram", ".vcf"):
                if stem.lower().endswith(suffix):
                    stem = stem[: -len(suffix)]
            stem = stem.replace(".R1", "").replace(".R2", "").replace("_R1", "").replace("_R2", "")
            if stem:
                return slugify(stem)
    return "sample"


def _input_manifest(
    spec: ToolSpec,
    inputs: dict[str, Any],
    *,
    checksum: bool,
) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for slot in spec.inputs:
        value = inputs.get(slot.name)
        if value is None:
            continue
        values = value if isinstance(value, list) else [value]
        for item in values:
            path = Path(str(item))
            exists = path.exists()
            record = {
                "name": slot.name,
                "path": str(item),
                "format": slot.format,
                "exists": exists,
                "size": path.stat().st_size if exists and path.is_file() else None,
                "sha256": sha256_file(path) if checksum and exists and path.is_file() else None,
            }
            items.append(record)
    return items


def _reproduce_command(
    spec: ToolSpec,
    manifest_inputs: list[dict[str, Any]],
    params: dict[str, Any],
    *,
    backend: str,
    sample: str,
    outdir_root: Path,
) -> str:
    parts = ["biotools", "run", spec.id]
    for item in manifest_inputs:
        if item.get("exists") or backend in ("ssh", "slurm"):
            parts.extend(["-i", f"{item['name']}={item['path']}"])
    for key, value in params.items():
        if value is None:
            continue
        parts.extend(["-p", f"{key}={value}"])
    parts.extend(["--sample", sample, "--backend", backend, "--outdir", str(outdir_root)])
    return " ".join(shlex.quote(part) if " " in part else part for part in parts)


def _environment() -> dict[str, Any]:
    return {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "hostname": socket.gethostname(),
        "biotools_version": __version__,
    }


def _status_from_exit(spec: ToolSpec, exit_code: int | None, dry_run: bool) -> str:
    if dry_run:
        return "dry_run"
    if exit_code is not None and exit_code in spec.execution.expected_exit_codes:
        return "success"
    return "failed"


def _write_manifest(run_dir: Path, manifest: dict[str, Any]) -> None:
    atomic_write(run_dir / "run.json", dump_json(manifest))


def _previews(
    spec: ToolSpec,
    results: list[ResultRecord],
) -> dict[str, dict[str, Any]]:
    if not spec.report.include_previews:
        return {}
    previews: dict[str, dict[str, Any]] = {}
    for record in results:
        result_spec = next((r for r in spec.results if r.id == record.id), None)
        if not result_spec or not result_spec.preview or not record.path:
            continue
        previews[record.id] = preview_result(
            record.path,
            rows=spec.report.preview_rows,
            columns=result_spec.columns or None,
        )
    return previews


def _metrics_from_manifest(manifest: dict[str, Any]) -> list[MetricResult]:
    metrics = []
    for item in manifest.get("metrics", []):
        metrics.append(
            MetricResult(
                id=item["id"],
                label=item.get("label", item["id"]),
                value=item.get("value"),
                display=item.get("display", "N/A"),
                unit=item.get("unit", ""),
                reference=item.get("reference"),
                error=item.get("error"),
                required=item.get("required", False),
            )
        )
    return metrics


def _results_from_manifest(manifest: dict[str, Any]) -> list[ResultRecord]:
    results = []
    for item in manifest.get("outputs", []):
        results.append(
            ResultRecord(
                id=item["id"],
                path=item.get("path"),
                description=item.get("description", ""),
                format=item.get("format", "file"),
                exists=item.get("exists", False),
                size=item.get("size"),
            )
        )
    return results


def rebuild_report(
    settings: Settings,
    run_dir: Path,
    *,
    llm: bool = False,
) -> tuple[Path, Path, dict[str, Any]]:
    """Regenerate report.md/html from an existing run manifest."""
    from .registry.loader import load_spec_file

    manifest_path = run_dir / "run.json"
    if not manifest_path.is_file():
        raise ExecutionError(f"run manifest not found: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    spec_path = settings.specs_dir / f"{manifest['tool']['id']}.yaml"
    spec = load_spec_file(spec_path)
    metrics = _metrics_from_manifest(manifest)
    results = _results_from_manifest(manifest)
    rule_outcome = evaluate_rules(
        spec,
        {metric.id: metric.value for metric in metrics},
        {metric.id: metric.display for metric in metrics},
    )
    if manifest.get("status") == "failed":
        rule_outcome.grade = "error"
    llm_payload = manifest.get("llm")
    llm_error = None
    if llm:
        try:
            from .interpret.llm import interpret_run

            llm_payload = interpret_run(settings, spec, manifest, metrics, rule_outcome)
            manifest["llm"] = llm_payload
            manifest["llm_error"] = None
        except LLMError as exc:
            llm_error = str(exc)
            manifest["llm_error"] = llm_error
    preview_dir = Path(manifest["outdir"])
    previews = _previews(spec, results) if preview_dir.exists() else {}
    context = build_context(
        spec,
        manifest,
        metrics,
        results,
        rule_outcome,
        previews=previews,
        llm=llm_payload,
    )
    md_path, html_path = write_reports(context, run_dir)
    manifest["reports"] = {"markdown": str(md_path), "html": str(html_path)}
    manifest["grade"] = rule_outcome.grade
    manifest["rules"] = rule_outcome.as_dict()
    _write_manifest(run_dir, manifest)
    return md_path, html_path, manifest


class Runner:
    def __init__(self, settings: Settings):
        self.settings = settings

    def run(
        self,
        spec: ToolSpec,
        *,
        inputs: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
        backend_name: str | None = None,
        outdir_root: str | Path | None = None,
        sample: str | None = None,
        run_id: str | None = None,
        dry_run: bool = False,
        checksum: bool = False,
        llm: bool = False,
    ) -> RunResult:
        backend = make_backend(backend_name, self.settings)
        remote = backend.name in ("ssh", "slurm")
        raw_inputs = inputs or {}
        raw_params = params or {}
        resolved_inputs = coerce_inputs(
            spec, raw_inputs, check_exists=not remote and not dry_run
        )
        resolved_params = coerce_params(spec, raw_params)
        sample = sample or _derive_sample(spec, resolved_inputs, resolved_params)
        run_id = slugify(run_id or _default_run_id(spec, sample), max_len=96)
        root = Path(outdir_root).expanduser() if outdir_root else self.settings.runs_dir
        root.mkdir(parents=True, exist_ok=True)
        run_dir = _unique_run_dir(root, run_id)
        run_dir.mkdir(parents=True, exist_ok=False)
        run_id = run_dir.name
        outdir = run_dir / "outputs"
        outdir.mkdir(parents=True, exist_ok=True)

        manifest_inputs = _input_manifest(spec, resolved_inputs, checksum=checksum)
        reproduce = _reproduce_command(
            spec,
            manifest_inputs,
            resolved_params,
            backend=backend.name,
            sample=sample,
            outdir_root=root,
        )
        manifest: dict[str, Any] = {
            "schema_version": "1.0",
            "run_id": run_id,
            "tool": {
                "id": spec.id,
                "name": spec.name,
                "version": spec.version,
                "summary": spec.summary,
            },
            "status": "running",
            "backend": backend.name,
            "sample": sample,
            "started_at": iso_now(),
            "finished_at": None,
            "duration_sec": 0.0,
            "outdir": str(outdir),
            "run_dir": str(run_dir),
            "inputs": manifest_inputs,
            "params": resolved_params,
            "command": "",
            "script": None,
            "reproduce": reproduce,
            "execution": {},
            "outputs": [],
            "metrics": [],
            "rules": {},
            "grade": None,
            "environment": _environment(),
            "llm": None,
            "llm_error": None,
        }
        _write_manifest(run_dir, manifest)

        try:
            execution = backend.execute(
                spec,
                resolved_inputs,
                resolved_params,
                outdir=outdir,
                run_dir=run_dir,
                sample=sample,
                run_id=run_id,
                dry_run=dry_run,
                timeout=spec.execution.timeout_sec,
            )
        except BioToolsError as exc:
            manifest.update(
                {
                    "status": "failed",
                    "finished_at": iso_now(),
                    "error": str(exc),
                }
            )
            _write_manifest(run_dir, manifest)
            raise ExecutionError(str(exc), run_id=run_id) from exc
        except Exception as exc:  # unexpected backend failure
            manifest.update(
                {
                    "status": "failed",
                    "finished_at": iso_now(),
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )
            _write_manifest(run_dir, manifest)
            raise ExecutionError(f"unexpected execution error: {exc}", run_id=run_id) from exc

        manifest.update(
            {
                "started_at": execution.started_at or manifest["started_at"],
                "finished_at": execution.finished_at or iso_now(),
                "duration_sec": execution.duration_sec,
                "command": execution.command,
                "script": execution.script_text,
                "execution": {
                    "exit_code": execution.exit_code,
                    "stdout_path": execution.stdout_path,
                    "stderr_path": execution.stderr_path,
                    "remote_workdir": execution.remote_workdir,
                    "dry_run": execution.dry_run,
                    "extra": execution.extra,
                },
                "status": _status_from_exit(spec, execution.exit_code, execution.dry_run),
            }
        )

        if execution.dry_run:
            warnings = _dry_run_warnings(spec, backend.name)
            manifest["warnings"] = warnings
            manifest["outputs"] = []
            manifest["metrics"] = []
            manifest["rules"] = {"grade": "pass", "triggered": [], "errors": []}
            manifest["grade"] = "pass"
            _write_manifest(run_dir, manifest)
            return RunResult(manifest, run_dir, None, None)

        from .core.render import RenderContext

        result_ctx = RenderContext(
            inputs=resolved_inputs,
            params=resolved_params,
            outdir=str(outdir),
            workdir=str(run_dir),
            sample=sample,
            run_id=run_id,
        )
        results = collect_results(spec, outdir, result_ctx)
        metrics = extract_metrics(spec, results, outdir)
        rule_outcome = evaluate_rules(
            spec,
            {metric.id: metric.value for metric in metrics},
            {metric.id: metric.display for metric in metrics},
        )
        if manifest["status"] == "failed":
            rule_outcome.grade = "error"
        previews = _previews(spec, results)

        llm_payload = None
        if llm:
            try:
                from .interpret.llm import interpret_run

                llm_payload = interpret_run(
                    self.settings,
                    spec,
                    manifest,
                    metrics,
                    rule_outcome,
                )
                manifest["llm"] = llm_payload
            except LLMError as exc:
                manifest["llm_error"] = str(exc)

        required_missing = [
            metric.id
            for metric in metrics
            if metric.required and metric.value is None
        ]
        if required_missing and manifest["status"] == "success":
            manifest["status"] = "partial"
            manifest["warnings"] = [
                f"required metrics not extracted: {', '.join(required_missing)}"
            ]

        manifest["outputs"] = [record.as_dict() for record in results]
        manifest["metrics"] = [metric.as_dict() for metric in metrics]
        manifest["rules"] = rule_outcome.as_dict()
        manifest["grade"] = rule_outcome.grade
        if rule_outcome.errors:
            manifest.setdefault("warnings", []).extend(rule_outcome.errors)
        _write_manifest(run_dir, manifest)

        context = build_context(
            spec,
            manifest,
            metrics,
            results,
            rule_outcome,
            previews=previews,
            llm=llm_payload,
        )
        md_path, html_path = write_reports(context, run_dir)
        manifest["reports"] = {"markdown": str(md_path), "html": str(html_path)}
        _write_manifest(run_dir, manifest)
        return RunResult(manifest, run_dir, md_path, html_path)


def load_run_manifest(run_dir: Path) -> dict[str, Any]:
    path = run_dir / "run.json"
    if not path.is_file():
        raise ExecutionError(f"run manifest not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def list_runs(settings: Settings) -> list[dict[str, Any]]:
    runs = []
    if not settings.runs_dir.is_dir():
        return runs
    for path in sorted(settings.runs_dir.glob("*/run.json"), reverse=True):
        try:
            manifest = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        runs.append(manifest)
    return runs
