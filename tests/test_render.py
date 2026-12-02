from __future__ import annotations

from pathlib import Path

import pytest

from biotools.core.models import ParamType
from biotools.core.render import coerce_params, make_context
from biotools.registry.loader import load_spec_file
from biotools.runtime.common import render_execution


def _spec(settings, name: str):
    return load_spec_file(settings.specs_dir / f"{name}.yaml")


def test_fastp_single_end_rendering(settings, monkeypatch):
    spec = _spec(settings, "fastp")
    monkeypatch.setenv("BIOTOOLS_DISABLE_CONTAINER", "1")
    params = coerce_params(spec, {"threads": 8})
    assert params["detect_adapter_for_pe"] is False
    ctx = make_context(
        spec,
        {"r1": "/data/R1.fq.gz", "r2": None},
        params,
        outdir="/tmp/out",
        workdir="/tmp/work",
        sample="sample",
        run_id="r1",
    )
    rendered = render_execution(spec, ctx)
    assert "if [ -n '' ]" in rendered.command
    assert "--thread 8" in rendered.command
    assert "--detect_adapter_for_pe" not in rendered.command
    assert str(ctx.outputs["json"]).endswith("sample.fastp.json")


def test_fastp_paired_end_rendering(settings, monkeypatch):
    spec = _spec(settings, "fastp")
    monkeypatch.setenv("BIOTOOLS_DISABLE_CONTAINER", "1")
    ctx = make_context(
        spec,
        {"r1": "/data/R1.fq.gz", "r2": "/data/R2.fq.gz"},
        coerce_params(spec, {}),
        outdir="/tmp/out",
        workdir="/tmp/work",
        sample="sample",
        run_id="r1",
    )
    rendered = render_execution(spec, ctx)
    assert "/data/R2.fq.gz" in rendered.command
    assert "if [ -n /data/R2.fq.gz ]" in rendered.command


def test_param_bool_coercion(settings):
    spec = _spec(settings, "featurecounts")
    params = coerce_params(spec, {"paired": "false", "strandedness": "2"})
    assert params["paired"] is False
    assert params["strandedness"] == "2"
    assert isinstance(params["threads"], int)


def test_unknown_parameter_rejected(settings):
    spec = _spec(settings, "fastp")
    with pytest.raises(Exception):
        coerce_params(spec, {"nope": 1})
