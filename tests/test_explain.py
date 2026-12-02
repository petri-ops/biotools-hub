from __future__ import annotations

from pathlib import Path

from biotools.registry.loader import load_spec_file
from biotools.results.explain import build_explanation
from biotools.runner import Runner


def test_explanation_is_derived_without_curation(settings, tmp_path: Path):
    spec = load_spec_file(settings.specs_dir / "demo_qc.yaml")
    explanation = build_explanation(spec)

    assert explanation["source"] == "rule_engine"
    assert explanation["principle"]["positioning"] == spec.summary
    assert explanation["principle"]["problem"]
    assert explanation["principle"]["mechanism"]
    assert explanation["principle"]["workflow"]
    assert "基因组学" in explanation["principle"]["domains"]["omics"]
    assert explanation["application"]["use_cases"]
    assert explanation["application"]["boundaries"]
    assert explanation["application"]["upstream_downstream"]
    for metric in spec.metrics:
        assert explanation["metric_notes"][metric.id]


def test_explanation_curated_override_for_fastp(settings):
    spec = load_spec_file(settings.specs_dir / "fastp.yaml")
    explanation = build_explanation(spec)

    assert explanation["source"] == "curated"
    assert explanation["principle"]["positioning"].startswith("fastp：一体化 FASTQ")
    assert "碱基占比" in explanation["metric_notes"]["q30_after"]
    assert "k-mer" in explanation["metric_notes"]["duplication_rate"]
    assert explanation["application"]["upstream_downstream"]


def test_report_renders_three_layers(settings, tmp_path: Path):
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

    md = result.report_md.read_text(encoding="utf-8")
    html = result.report_html.read_text(encoding="utf-8")
    for heading in (
        "## 0. 一页速览",
        "## 1. 原理层：这个工具是什么、怎么工作",
        "## 2. 结果层：本次运行得到了什么",
        "## 3. 应用层：什么时候用、边界在哪",
        "## 4. 复现与追溯",
        "## 5. 说明与限制",
    ):
        assert heading in md
    assert "解释来源 rule_engine" in md
    for marker in ("layer-1", "layer-2", "layer-3", "原理层", "结果层", "应用层"):
        assert marker in html
