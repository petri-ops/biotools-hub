from __future__ import annotations

from pathlib import Path

import pytest

from biotools.core.config import DATA_DIR, load_settings


@pytest.fixture()
def settings(tmp_path: Path):
    return load_settings(runs_dir=tmp_path / "runs", cache_dir=tmp_path / "cache")


@pytest.fixture()
def data_dir() -> Path:
    return DATA_DIR
