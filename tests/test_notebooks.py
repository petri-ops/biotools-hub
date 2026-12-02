from __future__ import annotations

import json
from pathlib import Path

from biotools.notebooks.generator import build_notebook, generate_notebooks


def test_generate_cloud_notebooks(settings, tmp_path: Path):
    paths = generate_notebooks(settings, tmp_path / "notebooks")
    assert len(paths) == 12
    assert (tmp_path / "notebooks" / "fastp.ipynb").is_file()
    assert (tmp_path / "notebooks" / "scanpy.ipynb").is_file()
    assert not (tmp_path / "notebooks" / "colabfold.ipynb").exists()

    notebook = json.loads(
        (tmp_path / "notebooks" / "fastp.ipynb").read_text(encoding="utf-8")
    )
    text = "\n".join("".join(cell["source"]) for cell in notebook["cells"])
    assert "biotools practice run fastp" in text
    assert "biotools data fetch fastq-pe-ecoli" in text
    assert "micromamba" in text
    assert notebook["nbformat"] == 4


def test_local_only_practice_cannot_build_cloud_notebook(settings):
    try:
        build_notebook("colabfold", settings)
    except Exception as exc:
        assert "local/HPC" in str(exc)
    else:
        raise AssertionError("colabfold should not have a cloud notebook")
