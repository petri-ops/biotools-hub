from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from biotools.core.models import ToolSpec
from biotools.runtime.local import LocalBackend


@pytest.mark.skipif(shutil.which("bash") is None, reason="bash is required")
def test_local_backend_executes_and_captures(tmp_path: Path):
    spec = ToolSpec.model_validate(
        {
            "id": "echo_demo",
            "name": "Echo Demo",
            "version": "1",
            "summary": "test",
            "omics": ["genomics"],
            "stages": ["qc_preprocessing"],
            "execution": {
                "mode": "command",
                "command": "printf 'hello\\n' > {outputs.txt}",
            },
            "outputs": [{"name": "txt", "type": "file", "path": "hello.txt"}],
            "results": [{"id": "txt", "path": "hello.txt", "format": "txt"}],
            "metrics": [
                {
                    "id": "lines",
                    "label": "lines",
                    "type": "int",
                    "source": {"kind": "regex", "file": "txt", "pattern": "hello", "group": 0},
                }
            ],
        }
    )
    backend = LocalBackend()
    result = backend.execute(
        spec,
        {},
        {},
        outdir=tmp_path / "outputs",
        run_dir=tmp_path / "run",
        sample="sample",
        run_id="test",
    )
    assert result.exit_code == 0
    assert (tmp_path / "outputs" / "hello.txt").read_text(encoding="utf-8") == "hello\n"
    assert result.stdout_path and Path(result.stdout_path).is_file()
    assert "hello.txt" in result.command
