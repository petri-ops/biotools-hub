from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

from biotools.cli import main


def test_cli_help():
    result = CliRunner().invoke(main, ["--help"])
    assert result.exit_code == 0
    assert "catalog" in result.output


def test_cli_catalog_stats(tmp_path: Path):
    result = CliRunner().invoke(
        main, ["--runs-dir", str(tmp_path / "runs"), "catalog", "stats"]
    )
    assert result.exit_code == 0, result.output
    assert "total:" in result.output


def test_cli_demo(tmp_path: Path):
    result = CliRunner().invoke(
        main, ["--runs-dir", str(tmp_path / "runs"), "demo"]
    )
    assert result.exit_code == 0, result.output
    assert "status:   success" in result.output
    assert "report:" in result.output


def test_cli_spec_validate(tmp_path: Path):
    result = CliRunner().invoke(
        main, ["--runs-dir", str(tmp_path / "runs"), "spec", "validate", "--all"]
    )
    assert result.exit_code == 0, result.output
    assert "OK:" in result.output
