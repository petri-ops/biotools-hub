from __future__ import annotations

from pathlib import Path

from biotools.core.config import DATA_DIR
from biotools.registry.loader import load_spec_file
from biotools.runner import Runner


def test_demo_end_to_end(settings, tmp_path: Path):
    spec = load_spec_file(settings.specs_dir / "demo_qc.yaml")
    reads = tmp_path / "demo.fastq"
    reads.write_text("@r1\nACGT\n+\nIIII\n", encoding="utf-8")
    result = Runner(settings).run(
        spec,
        inputs={"reads": str(reads)},
        params={},
        backend_name="mock",
        outdir_root=tmp_path / "runs",
        sample="demo",
    )
    assert result.status == "success"
    assert result.manifest["grade"] == "warn"
    assert result.report_md and result.report_md.is_file()
    assert result.report_html and result.report_html.is_file()
    metrics = {metric["id"]: metric["value"] for metric in result.manifest["metrics"]}
    assert metrics["after_reads"] == 850000
    rules = {rule["id"] for rule in result.manifest["rules"]["triggered"]}
    assert rules == {"low_depth", "high_duplication"}
    report = result.report_md.read_text(encoding="utf-8")
    assert "重复率偏高" in report
    assert "biotools run demo_qc" in report


def test_demo_fixture_packaged():
    assert (DATA_DIR / "demo" / "fastp" / "demo.fastp.json").is_file()
