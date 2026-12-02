from __future__ import annotations

import json
from pathlib import Path

import pytest

from biotools.core.errors import BioToolsError
from biotools.reports import publish_practice_report
from biotools.reports.publish import sanitize_text


def _make_run(tmp_path: Path, status: str = "success") -> tuple[Path, Path]:
    runs_root = tmp_path / "practice_runs" / "demo" / "runs"
    run = runs_root / "20260101_000000_demo_demo"
    run.mkdir(parents=True)
    workspace = run.parent.parent
    workspace.mkdir(parents=True, exist_ok=True)
    (run / "report.md").write_text(
        f"output: {run}\\outputs\\x.txt\nalt: {run}/outputs/x.txt\n", encoding="utf-8"
    )
    (run / "report.html").write_text("<html><body>ok</body></html>", encoding="utf-8")
    (run / "run.json").write_text(
        json.dumps(
            {
                "run_id": run.name,
                "tool": {"id": "demo", "name": "Demo", "version": "1"},
                "status": status,
                "outdir": str(run / "outputs"),
                "command": f"demo {run}/inputs/a.fq",
                "metrics": [],
            }
        ),
        encoding="utf-8",
    )
    (workspace / "workspace.json").write_text(
        json.dumps({"dataset": "ds-demo", "expected": {"status": "success"}}),
        encoding="utf-8",
    )
    return runs_root, run


def test_sanitize_text_replaces_local_paths(tmp_path: Path):
    run = tmp_path / "runs" / "x"
    text = f"a {run}\\outputs\\a.txt b {run}/outputs/b.txt c C:/Users/someone/file"
    cleaned = sanitize_text(
        text, run_dir=run, workspace=run.parent, run_root=tmp_path / "runs"
    )
    assert str(run) not in cleaned
    assert "<run_dir>" in cleaned
    assert "<local>" in cleaned


def test_publish_sanitizes_and_writes_manifest(settings, tmp_path: Path):
    runs_root, run = _make_run(tmp_path)
    out = tmp_path / "published"
    dest = publish_practice_report(
        settings,
        "demo",
        run_dir=run,
        runs_root=runs_root,
        out_dir=out,
        tool_url="https://example.org/tool.tar.gz",
        tool_sha256="0" * 64,
        tool_size_bytes=123,
    )

    report = (dest / "report.md").read_text(encoding="utf-8")
    assert str(run) not in report
    assert "<run_dir>" in report
    manifest = json.loads((dest / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["tool"] == "demo"
    assert manifest["dataset"] == "ds-demo"
    assert manifest["tool_install"]["sha256"] == "0" * 64
    run_manifest = json.loads((dest / "run.json").read_text(encoding="utf-8"))
    assert run_manifest["reports"] == {"markdown": "report.md", "html": "report.html"}
    assert str(run) not in json.dumps(run_manifest)


def test_publish_rejects_failed_run(settings, tmp_path: Path):
    runs_root, run = _make_run(tmp_path, status="failed")
    with pytest.raises(BioToolsError):
        publish_practice_report(
            settings,
            "demo",
            run_dir=run,
            runs_root=runs_root,
            out_dir=tmp_path / "published",
        )
