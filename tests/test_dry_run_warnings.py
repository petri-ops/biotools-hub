from __future__ import annotations

from pathlib import Path

from biotools.core.config import Settings
from biotools.registry.loader import load_spec_file
from biotools.runner import Runner


def test_dry_run_warns_missing_tool(settings, monkeypatch, tmp_path: Path):
    monkeypatch.setenv("BIOTOOLS_DISABLE_CONTAINER", "1")
    spec = load_spec_file(settings.specs_dir / "fastp.yaml")
    result = Runner(settings).run(
        spec,
        inputs={"r1": str(tmp_path / "R1.fastq.gz")},
        params={},
        backend_name="local",
        outdir_root=tmp_path / "runs",
        dry_run=True,
    )
    warnings = result.manifest.get("warnings") or []
    assert any("fastp" in item and "不在 PATH" in item for item in warnings)


def test_dry_run_no_false_warning_with_container(settings, monkeypatch, tmp_path: Path):
    monkeypatch.delenv("BIOTOOLS_DISABLE_CONTAINER", raising=False)
    spec = load_spec_file(settings.specs_dir / "fastp.yaml")
    result = Runner(settings).run(
        spec,
        inputs={"r1": str(tmp_path / "R1.fastq.gz")},
        params={},
        backend_name="local",
        outdir_root=tmp_path / "runs",
        dry_run=True,
    )
    warnings = result.manifest.get("warnings") or []
    assert all("不在 PATH" not in item for item in warnings)
