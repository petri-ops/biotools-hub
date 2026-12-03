"""Download, verify and prepare real public practice datasets."""

from __future__ import annotations

import gzip
import hashlib
import json
import shlex
import shutil
import tarfile
import time
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urlparse

import requests

from ..core.config import Settings
from ..core.errors import BioToolsError, ValidationError
from ..core.util import atomic_write, dump_json, iso_now
from .models import DatasetFile, DatasetSpec, PracticeSpec

DEFAULT_CHUNK = 1024 * 1024


@dataclass
class FetchedFile:
    name: str
    path: str
    status: str
    size: int
    sha256: str


@dataclass
class FetchResult:
    dataset: DatasetSpec
    root: Path
    files: list[FetchedFile] = field(default_factory=list)
    unpacked: list[str] = field(default_factory=list)


@dataclass
class PracticeWorkspace:
    tool: str
    dataset: str
    path: Path
    inputs: dict[str, Any]
    params: dict[str, Any]
    command: str
    readme: Path
    run_script: Path


@dataclass
class PracticeRun:
    workspace: PracticeWorkspace
    run_result: Any
    checks: list[dict[str, Any]] = field(default_factory=list)
    passed: bool = True


def load_datasets(settings: Settings) -> dict[str, DatasetSpec]:
    root = settings.datasets_dir
    if not root.is_dir():
        return {}
    datasets: dict[str, DatasetSpec] = {}
    for path in sorted(root.glob("*.yaml")):
        if path.name.startswith("_"):
            continue
        import yaml

        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        try:
            spec = DatasetSpec.model_validate(raw)
        except Exception as exc:  # noqa: BLE001
            raise ValidationError(f"invalid dataset {path.name}: {exc}") from exc
        if spec.id in datasets:
            raise ValidationError(f"duplicate dataset id: {spec.id}")
        datasets[spec.id] = spec
    return datasets


def load_practices(settings: Settings) -> dict[str, PracticeSpec]:
    root = settings.practice_dir
    if not root.is_dir():
        return {}
    practices: dict[str, PracticeSpec] = {}
    for path in sorted(root.glob("*.yaml")):
        import yaml

        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        try:
            spec = PracticeSpec.model_validate(raw)
        except Exception as exc:  # noqa: BLE001
            raise ValidationError(f"invalid practice {path.name}: {exc}") from exc
        if spec.tool in practices:
            raise ValidationError(f"duplicate practice for tool: {spec.tool}")
        practices[spec.tool] = spec
    datasets = load_datasets(settings)
    for tool, practice in practices.items():
        used = {slot.dataset or practice.dataset for slot in practice.inputs}
        for dataset_id in used:
            if dataset_id not in datasets:
                raise ValidationError(
                    f"practice {tool}: unknown dataset {dataset_id!r}"
                )
    return practices


class DatasetManager:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.datasets = load_datasets(settings)
        self.practices = load_practices(settings)
        self.root = settings.cache_dir / "datasets"

    def dataset(self, dataset_id: str) -> DatasetSpec:
        if dataset_id not in self.datasets:
            raise BioToolsError(f"unknown dataset: {dataset_id}")
        return self.datasets[dataset_id]

    def practice(self, tool_id: str) -> PracticeSpec:
        if tool_id not in self.practices:
            raise BioToolsError(
                f"no practice kit for {tool_id!r}; see `biotools practice list`"
            )
        return self.practices[tool_id]

    def dataset_root(self, dataset_id: str) -> Path:
        self.dataset(dataset_id)
        return self.root / dataset_id

    def fetch(
        self,
        dataset_id: str,
        *,
        force: bool = False,
        dest: Path | None = None,
    ) -> FetchResult:
        spec = self.dataset(dataset_id)
        root = (dest or self.dataset_root(dataset_id)).expanduser()
        root.mkdir(parents=True, exist_ok=True)
        result = FetchResult(dataset=spec, root=root)
        for item in spec.files:
            target = root / item.name
            if target.is_file() and _verify(target, item):
                result.files.append(
                    FetchedFile(item.name, str(target), "cached", target.stat().st_size, item.sha256)
                )
            else:
                if target.exists() and force:
                    target.unlink()
                _download(item, target)
                result.files.append(
                    FetchedFile(item.name, str(target), "downloaded", target.stat().st_size, item.sha256)
                )
            if item.unpack != "none":
                result.unpacked.extend(_unpack(item, root))
        atomic_write(
            root / "fetch.json",
            dump_json(
                {
                    "dataset": spec.id,
                    "fetched_at": iso_now(),
                    "root": str(root),
                    "files": [entry.__dict__ for entry in result.files],
                    "unpacked": result.unpacked,
                }
            ),
        )
        return result

    def prepare(
        self,
        tool_id: str,
        *,
        out_dir: str | Path | None = None,
        force: bool = False,
        fetch: bool = True,
    ) -> PracticeWorkspace:
        practice = self.practice(tool_id)
        dataset = self.dataset(practice.dataset)
        used_datasets = {slot.dataset or practice.dataset for slot in practice.inputs}
        if fetch:
            for dataset_id in sorted(used_datasets):
                self.fetch(dataset_id)
        out = Path(out_dir).expanduser() if out_dir else Path.cwd() / "practice_runs" / tool_id
        if out.exists() and force:
            shutil.rmtree(out)
        elif out.exists() and any(out.iterdir()):
            raise BioToolsError(f"practice workspace already exists: {out} (use --force)")
        out.mkdir(parents=True, exist_ok=True)
        inputs_dir = out / "inputs"
        inputs_dir.mkdir(exist_ok=True)
        inputs: dict[str, Any] = {}
        for slot in practice.inputs:
            dataset_id = slot.dataset or practice.dataset
            dataset_root = self.dataset_root(dataset_id)
            source = (dataset_root / slot.path).resolve()
            if not _within(source, dataset_root.resolve()):
                raise BioToolsError(f"practice input escapes dataset root: {slot.path}")
            if not source.exists():
                raise BioToolsError(
                    f"practice input missing after fetch: {source}; "
                    f"run `biotools data fetch {dataset_id}`"
                )
            target = inputs_dir / slot.name / source.name
            target.parent.mkdir(parents=True, exist_ok=True)
            if source.is_dir():
                if target.exists():
                    shutil.rmtree(target)
                shutil.copytree(source, target)
            else:
                shutil.copy2(source, target)
                # Copy index sidecars (.bai/.tbi/.fai) that sit next to the
                # source file so BAM/VCF/FASTA tools can use them. They live
                # in the same dataset and are not separate practice inputs.
                for suffix in (".bai", ".tbi", ".fai", ".dict"):
                    sidecar = source.with_name(source.name + suffix)
                    if sidecar.is_file():
                        shutil.copy2(sidecar, target.parent / sidecar.name)
            inputs[slot.name] = str(target)

        command = _practice_command(tool_id, practice, inputs)
        readme = out / "README.md"
        run_script = out / "run.sh"
        _write_readme(readme, practice, dataset, inputs, command)
        atomic_write(run_script, _run_script(command))
        atomic_write(
            out / "workspace.json",
            dump_json(
                {
                    "tool": tool_id,
                    "dataset": dataset.id,
                    "created_at": iso_now(),
                    "inputs": inputs,
                    "params": practice.params,
                    "command": command,
                    "expected": practice.expect.model_dump(),
                }
            ),
        )
        return PracticeWorkspace(
            tool=tool_id,
            dataset=dataset.id,
            path=out,
            inputs=inputs,
            params=practice.params,
            command=command,
            readme=readme,
            run_script=run_script,
        )

    def run(
        self,
        tool_id: str,
        *,
        out_dir: str | Path | None = None,
        force: bool = False,
        dry_run: bool = False,
        fetch: bool = True,
    ) -> PracticeRun:
        from ..core.render import coerce_params
        from ..registry.loader import load_spec_file
        from ..runner import Runner

        practice = self.practice(tool_id)
        workspace = self.prepare(
            tool_id, out_dir=out_dir, force=force, fetch=fetch
        )
        spec_path = self.settings.specs_dir / f"{tool_id}.yaml"
        if not spec_path.is_file():
            raise BioToolsError(f"practice tool has no runnable spec: {tool_id}")
        spec = load_spec_file(spec_path)
        run_result = Runner(self.settings).run(
            spec,
            inputs=workspace.inputs,
            params=practice.params,
            backend_name="local",
            outdir_root=workspace.path / "runs",
            sample=tool_id,
            dry_run=dry_run,
        )
        checks: list[dict[str, Any]] = []
        passed = True
        if not dry_run:
            from ..core.rules import safe_eval

            metrics = {
                item["id"]: item.get("value") for item in run_result.manifest.get("metrics", [])
            }
            if practice.expect.status != "any" and run_result.status != practice.expect.status:
                passed = False
                checks.append(
                    {
                        "check": "status",
                        "ok": False,
                        "detail": f"expected {practice.expect.status}, got {run_result.status}",
                    }
                )
            for metric_id, expression in practice.expect.metrics.items():
                try:
                    ok = bool(safe_eval(expression, metrics))
                    detail = expression
                except Exception as exc:  # noqa: BLE001
                    ok = False
                    detail = str(exc)
                checks.append({"check": metric_id, "ok": ok, "detail": detail})
                passed = passed and ok
        return PracticeRun(
            workspace=workspace,
            run_result=run_result,
            checks=checks,
            passed=passed,
        )


def _verify(path: Path, item: DatasetFile) -> bool:
    return path.stat().st_size == item.size_bytes and _sha256(path) == item.sha256


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(DEFAULT_CHUNK), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _download(item: DatasetFile, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + ".part")
    try:
        with requests.get(item.url, stream=True, timeout=(30, 300)) as response:
            response.raise_for_status()
            with partial.open("wb") as handle:
                for chunk in response.iter_content(DEFAULT_CHUNK):
                    if chunk:
                        handle.write(chunk)
        if not _verify(partial, item):
            actual_size = partial.stat().st_size
            actual_hash = _sha256(partial)
            raise ValidationError(
                f"checksum mismatch for {item.name}: size {actual_size}/{item.size_bytes}, "
                f"sha256 {actual_hash[:12]}…/{item.sha256[:12]}…"
            )
        partial.replace(target)
    finally:
        if partial.exists():
            partial.unlink()


def _unpack(item: DatasetFile, root: Path) -> list[str]:
    source = root / item.name
    created: list[str] = []
    if item.unpack == "gzip":
        name = source.name[:-3] if source.name.endswith(".gz") else source.name + ".out"
        target = root / name
        with gzip.open(source, "rb") as src, target.open("wb") as dst:
            shutil.copyfileobj(src, dst)
        created.append(str(target))
    elif item.unpack == "tar.gz":
        with tarfile.open(source, "r:gz") as archive:
            _safe_extract_tar(archive, root)
        created.append(str(root))
    elif item.unpack == "zip":
        with zipfile.ZipFile(source) as archive:
            _safe_extract_zip(archive, root)
        created.append(str(root))
    return created


def _safe_extract_tar(archive: tarfile.TarFile, root: Path) -> None:
    root = root.resolve()
    for member in archive.getmembers():
        target = (root / member.name).resolve()
        if not _within(target, root):
            raise ValidationError(f"unsafe tar member: {member.name}")
        if member.issym() or member.islnk():
            raise ValidationError(f"links are not allowed in dataset archives: {member.name}")
    archive.extractall(root)


def _safe_extract_zip(archive: zipfile.ZipFile, root: Path) -> None:
    root = root.resolve()
    for member in archive.infolist():
        target = (root / member.filename).resolve()
        if not _within(target, root):
            raise ValidationError(f"unsafe zip member: {member.filename}")
    archive.extractall(root)


def _within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _practice_command(tool_id: str, practice: PracticeSpec, inputs: dict[str, Any]) -> str:
    parts = ["biotools", "run", tool_id]
    for slot in practice.inputs:
        parts.extend(["-i", f"{slot.name}={inputs[slot.name]}"])
    for key, value in practice.params.items():
        if isinstance(value, bool):
            value = "true" if value else "false"
        parts.extend(["-p", f"{key}={value}"])
    return " ".join(shlex.quote(part) for part in parts)


def _run_script(command: str) -> str:
    return (
        "#!/usr/bin/env bash\n"
        "set -euo pipefail\n\n"
        f"{command}\n"
    )


def _write_readme(
    path: Path,
    practice: PracticeSpec,
    dataset: DatasetSpec,
    inputs: dict[str, Any],
    command: str,
) -> None:
    lines = [
        f"# Practice: {practice.title}",
        "",
        practice.description or dataset.description,
        "",
        "## Dataset",
        "",
        f"- ID: `{dataset.id}`",
        f"- Format: `{dataset.format}`",
        f"- Source: {dataset.source.provenance}",
        f"- License: {dataset.source.license}",
        f"- Files: {len(dataset.files)} · {dataset.total_size:,} bytes",
        f"- Accession: `{dataset.source.accession or '-'}`",
        "",
        "## Inputs",
        "",
        "| slot | dataset | local file |",
        "|---|---|---|",
    ]
    for slot in practice.inputs:
        dataset_id = slot.dataset or practice.dataset
        lines.append(f"| `{slot.name}` | `{dataset_id}` | `{inputs[slot.name]}` |")
    lines.extend(
        [
            "",
            "## Run",
            "",
            "```bash",
            command,
            "```",
            "",
            "或直接重新准备并运行：",
            "",
            "```bash",
            f"biotools practice run {practice.tool} --force",
            "```",
            "",
            "## Expected checks",
            "",
            f"- status: `{practice.expect.status}`",
        ]
    )
    for metric, expression in practice.expect.metrics.items():
        lines.append(f"- `{metric}`: `{expression}`")
    if practice.steps:
        lines.extend(["", "## Steps", ""])
        for index, step in enumerate(practice.steps, 1):
            lines.append(f"{index}. **{step.title}** — {step.text}")
            if step.command:
                lines.extend(["", "   ```bash", f"   {step.command}", "   ```"])
    if practice.notes:
        lines.extend(["", "## Notes", "", practice.notes])
    lines.extend(
        [
            "",
            "## Provenance",
            "",
            f"- Source URL: {dataset.source.url or '-'}",
            f"- Citation: {dataset.source.citation or '-'}",
            f"- Downloaded by biotools-hub DatasetManager with sha256 verification.",
            "",
            "> 数据集为真实公开小数据，仅用于学习、封装演示与回归测试；不用于临床或生产结论。",
        ]
    )
    atomic_write(path, "\n".join(lines) + "\n")
