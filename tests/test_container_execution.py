from __future__ import annotations

import os
from pathlib import Path

from biotools.core.config import Settings
from biotools.registry.loader import load_spec_file
from biotools.runner import Runner


def test_container_binds_inputs_and_output(settings, tmp_path: Path):
    spec = load_spec_file(settings.specs_dir / "seqkit.yaml")
    spec.execution.container = "quay.io/biocontainers/seqkit:2.8.2--h9ee0642_1"
    spec.execution.container_runtime = "docker"
    reads = tmp_path / "outside_workdir" / "R1.fastq.gz"
    reads.parent.mkdir()
    reads.write_bytes(b"@r\nACGT\n+\nIIII\n")
    result = Runner(settings).run(
        spec,
        inputs={"reads": str(reads)},
        params={},
        backend_name="local",
        outdir_root=tmp_path / "runs",
        dry_run=True,
    )
    command = result.manifest["command"]
    normalized = str(reads).replace("\\", "/")
    assert f"-v {normalized}:{normalized}" in command or (
        f"-v '{normalized}:{normalized}'" in command
    )
    assert "R1.fastq.gz" in command
    assert "docker run --rm" in command


def test_disable_container_env_keeps_plain_command(settings, tmp_path: Path, monkeypatch):
    spec = load_spec_file(settings.specs_dir / "seqkit.yaml")
    spec.execution.container = "quay.io/biocontainers/seqkit:2.8.2--h9ee0642_1"
    spec.execution.container_runtime = "docker"
    monkeypatch.setenv("BIOTOOLS_DISABLE_CONTAINER", "1")
    result = Runner(settings).run(
        spec,
        inputs={"reads": str(tmp_path / "R1.fastq.gz")},
        params={},
        backend_name="local",
        outdir_root=tmp_path / "runs",
        dry_run=True,
    )
    assert "docker run" not in result.manifest["command"]
    assert result.manifest["command"].startswith("seqkit stats")


def test_exact_container_declarations(settings):
    spec = load_spec_file(settings.specs_dir / "fastp.yaml")
    assert spec.execution.container == "quay.io/biocontainers/fastp:0.23.4--h125f33a_5"
    assert spec.execution.container_runtime == "docker"
