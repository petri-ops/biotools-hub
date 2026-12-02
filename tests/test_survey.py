from __future__ import annotations

import json
from pathlib import Path

from biotools.deepseek import ChatResult
from biotools.survey.pipeline import SurveyOptions, run_survey


class FakeClient:
    def __init__(self):
        self.calls = 0

    def chat(
        self,
        *,
        model,
        messages,
        temperature=0.2,
        max_tokens=4096,
        json_mode=False,
        **_kwargs,
    ):
        self.calls += 1
        system = messages[0]["content"]
        if "调研专家" in system:
            content = json.dumps(
                {
                    "tools": [
                        {
                            "id": "fake-qc-a",
                            "name": "Fake QC A",
                            "summary": "fake QC tool",
                            "omics": ["genomics"],
                            "stages": ["qc_preprocessing"],
                            "type": "cli",
                            "homepage": "https://example.org/fake-a",
                            "install": {"bioconda": "fake-qc-a"},
                            "input_formats": ["fastq"],
                            "output_formats": ["json"],
                        },
                        {
                            "id": "fake-qc-b",
                            "name": "Fake QC B",
                            "summary": "fake trimming tool",
                            "omics": ["transcriptomics"],
                            "stages": ["qc_preprocessing"],
                            "type": "cli",
                        },
                    ]
                }
            )
        elif "事实核查员" in system:
            content = json.dumps(
                {
                    "results": [
                        {"id": "fake-qc-a", "verdict": "confirmed", "reason": "ok"},
                        {"id": "fake-qc-b", "verdict": "uncertain", "reason": "homepage missing"},
                    ]
                }
            )
        elif "封装工程师" in system:
            content = json.dumps(
                {
                    "tools": [
                        {
                            "id": "fake-qc-a",
                            "command_template": "fake-qc-a {inputs.reads}",
                            "inputs": [{"name": "reads", "type": "file", "format": "fastq"}],
                            "outputs": [{"name": "json", "path": "{sample}.json"}],
                            "key_metrics": [{"id": "reads", "label": "reads"}],
                            "interpretation_rules": [],
                        }
                    ]
                }
            )
        else:
            content = "{}"
        return ChatResult(content=content, model=model, usage={"total_tokens": 10})


def test_survey_pipeline_with_fake_client(settings, tmp_path: Path):
    options = SurveyOptions(
        domains=["qc_preprocessing"],
        limit=2,
        verify=True,
        enrich=True,
        use_cache=False,
        out_dir=tmp_path / "survey",
        concurrency=2,
    )
    result = run_survey(settings, options, client=FakeClient())
    assert len(result.candidates) == 2
    by_id = {item["id"]: item for item in result.candidates}
    assert by_id["fake-qc-a"]["verification"] == "confirmed"
    assert by_id["fake-qc-b"]["verification"] == "uncertain"
    assert result.report_path and result.report_path.is_file()
    assert result.catalog_path and result.catalog_path.is_file()
    data = json.loads((tmp_path / "survey" / "candidates.json").read_text(encoding="utf-8"))
    assert data["count"] == 2
    assert data["usage"]["total_tokens"] > 0
    draft = (tmp_path / "survey" / "catalog_draft.yaml").read_text(encoding="utf-8")
    assert "fake-qc-a" in draft
