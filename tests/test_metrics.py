from __future__ import annotations

import json
from pathlib import Path

from biotools.core.render import RenderContext
from biotools.core.rules import evaluate_rules, safe_eval
from biotools.registry.loader import load_spec_file
from biotools.results.metrics import collect_results, extract_metrics


def _ctx(sample: str = "sample") -> RenderContext:
    return RenderContext(sample=sample, outdir=".", workdir=".")


def test_json_metrics(settings, tmp_path: Path):
    spec = load_spec_file(settings.specs_dir / "fastp.yaml")
    payload = {
        "summary": {
            "before_filtering": {"total_reads": 1200000, "q30_rate": 0.9},
            "after_filtering": {"total_reads": 850000, "q30_rate": 0.94, "gc_content": 0.47},
        },
        "duplication": {"rate": 0.62},
    }
    (tmp_path / "sample.fastp.json").write_text(json.dumps(payload), encoding="utf-8")
    records = collect_results(spec, tmp_path, _ctx())
    metrics = {metric.id: metric for metric in extract_metrics(spec, records, tmp_path)}
    assert metrics["before_reads"].value == 1200000
    assert metrics["after_reads"].value == 850000
    assert round(metrics["q30_after"].value, 2) == 94.0
    assert round(metrics["duplication_rate"].value, 2) == 62.0


def test_regex_metrics(settings, tmp_path: Path):
    spec = load_spec_file(settings.specs_dir / "fastqc.yaml")
    fastqc_dir = tmp_path / "sample_fastqc"
    fastqc_dir.mkdir()
    (fastqc_dir / "fastqc_data.txt").write_text(
        "Total Sequences\t1200000\n"
        "%GC\t48\n"
        "Sequences flagged as poor quality\t100\n"
        "Sequence length\t150\n"
        "Per base sequence quality\tPASS\n"
        "Adapter Content\tPASS\n",
        encoding="utf-8",
    )
    records = collect_results(spec, tmp_path, _ctx())
    metrics = {metric.id: metric for metric in extract_metrics(spec, records, tmp_path)}
    assert metrics["total_sequences"].value == 1200000
    assert metrics["gc_percent"].value == 48
    assert metrics["adapter_status"].value == "PASS"


def test_table_metrics(settings, tmp_path: Path):
    spec = load_spec_file(settings.specs_dir / "checkm2.yaml")
    (tmp_path / "quality_report.tsv").write_text(
        "Name\tCompleteness\tContamination\n"
        "bin1\t95.0\t2.0\n"
        "bin2\t85.0\t4.0\n",
        encoding="utf-8",
    )
    records = collect_results(spec, tmp_path, _ctx())
    metrics = {metric.id: metric for metric in extract_metrics(spec, records, tmp_path)}
    assert metrics["bins"].value == 2
    assert round(metrics["mean_completeness"].value, 2) == 90.0
    assert round(metrics["mean_contamination"].value, 2) == 3.0


def test_rule_evaluation(settings):
    spec = load_spec_file(settings.specs_dir / "fastp.yaml")
    outcome = evaluate_rules(
        spec,
        {
            "before_reads": 1200000,
            "after_reads": 850000,
            "q30_after": 94.0,
            "duplication_rate": 62.0,
        },
        {"q30_after": "94.00%", "duplication_rate": "62.00%"},
    )
    assert outcome.grade == "warn"
    assert {rule.id for rule in outcome.triggered} == {
        "low_depth",
        "high_duplication",
        "read_loss",
    }


def test_safe_eval_blocks_code():
    try:
        safe_eval("__import__('os').system('echo bad')", {})
    except Exception as exc:
        assert "unsupported" in str(exc) or "unknown" in str(exc)
    else:
        raise AssertionError("unsafe expression was accepted")
