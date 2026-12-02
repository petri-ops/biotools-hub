"""Publish a real practice run as a sanitized, versioned portal artifact.

Only text artifacts are copied: ``report.md``, ``report.html`` and a redacted
``run.json``. Raw sequencing data and the ``runs/`` working directory are never
committed. Every machine-specific absolute path is replaced by a readable
placeholder before the files reach the repository.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from ..core.config import Settings
from ..core.errors import BioToolsError
from ..core.util import atomic_write, dump_json, iso_now

_WINDOWS_ABS = re.compile(r"(?<![A-Za-z0-9_<])[A-Za-z]:[/\\][^\s\"'<>`|,;)\]]+")
_POSIX_HOME = re.compile(r"(?<![A-Za-z0-9_<])/(?:home|Users)/[^\s\"'<>`|,;)\]]+")


def _variants(path: Path) -> list[str]:
    text = str(path)
    return [value for value in (text, text.replace("\\", "/")) if value]


def sanitize_text(text: str, *, run_dir: Path, workspace: Path, run_root: Path) -> str:
    """Replace local absolute paths with stable placeholders."""
    replacements: list[tuple[str, str]] = []
    for path, placeholder in (
        (workspace, "<workspace>"),
        (run_dir, "<run_dir>"),
        (run_root, "<runs>"),
        (Path.home(), "<home>"),
    ):
        for variant in _variants(path):
            replacements.append((variant, placeholder))
    replacements.sort(key=lambda pair: len(pair[0]), reverse=True)
    for source, target in replacements:
        text = text.replace(source, target)
    text = _WINDOWS_ABS.sub("<local>", text)
    text = _POSIX_HOME.sub("<home>", text)
    return text


def _sanitize_value(value: Any, **kwargs: Any) -> Any:
    if isinstance(value, str):
        return sanitize_text(value, **kwargs)
    if isinstance(value, list):
        return [_sanitize_value(item, **kwargs) for item in value]
    if isinstance(value, dict):
        return {key: _sanitize_value(item, **kwargs) for key, item in value.items()}
    return value


def _latest_run(runs_root: Path, tool_id: str) -> Path:
    if not runs_root.is_dir():
        raise BioToolsError(f"no practice runs for {tool_id!r}: {runs_root}")
    candidates = sorted(path for path in runs_root.iterdir() if path.is_dir())
    if not candidates:
        raise BioToolsError(f"no practice runs for {tool_id!r}: {runs_root}")
    return candidates[-1]


def publish_practice_report(
    settings: Settings,
    tool_id: str,
    *,
    run_dir: Path | None = None,
    runs_root: Path | None = None,
    out_dir: Path | None = None,
    tool_url: str | None = None,
    tool_sha256: str | None = None,
    tool_size_bytes: int | None = None,
) -> Path:
    """Copy a real practice run into the versioned ``data/reports`` folder."""
    root = runs_root or (Path.cwd() / "practice_runs" / tool_id / "runs")
    source = run_dir or _latest_run(root, tool_id)
    workspace = source.parent.parent
    manifest = json.loads((source / "run.json").read_text(encoding="utf-8"))
    if manifest.get("tool", {}).get("id") != tool_id:
        raise BioToolsError(f"run {source} does not belong to {tool_id!r}")
    if manifest.get("status") != "success":
        raise BioToolsError(f"refusing to publish a non-success run: {manifest.get('status')}")

    workspace_manifest_path = workspace / "workspace.json"
    workspace_manifest = (
        json.loads(workspace_manifest_path.read_text(encoding="utf-8"))
        if workspace_manifest_path.is_file()
        else {}
    )
    ctx = {"run_dir": source, "workspace": workspace, "run_root": root}

    dest = out_dir or (settings.reports_dir / tool_id)
    dest.mkdir(parents=True, exist_ok=True)
    for name in ("report.md", "report.html"):
        path = source / name
        if not path.is_file():
            raise BioToolsError(f"missing {name} in {source}")
        atomic_write(dest / name, sanitize_text(path.read_text(encoding="utf-8"), **ctx))

    clean_manifest = _sanitize_value(manifest, **ctx)
    clean_manifest["reports"] = {"markdown": "report.md", "html": "report.html"}
    atomic_write(dest / "run.json", dump_json(clean_manifest))

    published = {
        "tool": tool_id,
        "dataset": workspace_manifest.get("dataset"),
        "source_run_id": manifest.get("run_id"),
        "source_status": manifest.get("status"),
        "started_at": manifest.get("started_at"),
        "published_at": iso_now(),
        "tool_version": manifest.get("tool", {}).get("version"),
        "grade": manifest.get("grade"),
        "practice_checks": workspace_manifest.get("expected", {}),
        "metrics": [
            {
                "id": item.get("id"),
                "label": item.get("label"),
                "value": item.get("value"),
                "display": item.get("display"),
                "unit": item.get("unit", ""),
            }
            for item in manifest.get("metrics", [])
        ],
        "tool_install": {
            "url": tool_url,
            "sha256": tool_sha256,
            "size_bytes": tool_size_bytes,
        },
        "provenance": (
            "Real run of a public practice dataset. Raw data is not committed; "
            "see the dataset manifest for URL, sha256, size, license and provenance."
        ),
    }
    atomic_write(dest / "manifest.json", dump_json(published))
    return dest
