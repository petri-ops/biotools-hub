"""Shared execution helpers: command rendering and shell wrappers."""

from __future__ import annotations

import json
import os
import shlex
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ..core.config import DATA_DIR
from ..core.errors import BackendError
from ..core.models import ToolSpec
from ..core.render import RenderContext, make_context, render_template

_INTERPRETERS = {"R": "Rscript", "python": "python3", "bash": "bash"}
_EXTENSIONS = {"R": ".R", "python": ".py", "bash": ".sh"}


@dataclass
class RenderedExecution:
    command: str
    shell_script: str
    script_text: str | None = None
    script_name: str | None = None


def make_exec_context(
    spec: ToolSpec,
    inputs: dict[str, Any],
    params: dict[str, Any],
    *,
    outdir: str,
    workdir: str,
    sample: str,
    run_id: str,
) -> RenderContext:
    return make_context(
        spec,
        inputs,
        params,
        outdir=outdir,
        workdir=workdir,
        sample=sample,
        run_id=run_id,
        script_lang=spec.execution.script_lang,
    )


def build_shell_wrapper(
    spec: ToolSpec,
    command: str,
    *,
    workdir: str,
    extra_env: dict[str, str] | None = None,
) -> str:
    lines = ["#!/usr/bin/env bash", "set -euo pipefail", f"cd {shlex.quote(workdir)}"]
    env = dict(spec.execution.env)
    if extra_env:
        env.update(extra_env)
    for key, value in sorted(env.items()):
        lines.append(f"export {key}={shlex.quote(str(value))}")
    if spec.execution.modules:
        loads = " && ".join(f"module load {shlex.quote(module)}" for module in spec.execution.modules)
        lines.append(f"if command -v module >/dev/null 2>&1; then {loads}; fi")
    if spec.execution.conda_env:
        env_name = spec.execution.conda_env
        lines.extend(
            [
                "if ! command -v conda >/dev/null 2>&1; then",
                '  for _init in "$HOME/miniconda3/etc/profile.d/conda.sh" '
                '"$HOME/anaconda3/etc/profile.d/conda.sh" '
                '"/opt/conda/etc/profile.d/conda.sh"; do',
                '    if [ -f "$_init" ]; then . "$_init"; break; fi',
                "  done",
                "fi",
                "if command -v conda >/dev/null 2>&1; then "
                'eval "$(conda shell.bash hook)" && '
                f"conda activate {shlex.quote(env_name)}; fi",
            ]
        )
    lines.append(command)
    return "\n".join(lines) + "\n"


def _container_binds(spec: ToolSpec, ctx: RenderContext) -> list[str]:
    """Paths that must be visible inside the tool container.

    Workdir is always bound. Input paths are bound as well because practice
    fixtures live outside the run directory; without this the rendered command
    points at files the container cannot see.
    """
    paths = [ctx.workdir, ctx.outdir]
    for value in ctx.inputs.values():
        if value is None:
            continue
        items = value if isinstance(value, (list, tuple)) else [value]
        for item in items:
            text = str(item)
            if not text:
                continue
            paths.append(text)
            source = Path(text)
            for suffix in (".bai", ".tbi", ".fai", ".dict"):
                sidecar = Path(str(source) + suffix)
                if sidecar.is_file():
                    paths.append(str(sidecar))
    unique: list[str] = []
    for path in paths:
        if path not in unique:
            unique.append(path)
    return unique


def _wrap_container(command: str, spec: ToolSpec, ctx: RenderContext) -> str:
    container = spec.execution.container
    runtime = spec.execution.container_runtime
    if not container or os.environ.get("BIOTOOLS_DISABLE_CONTAINER") == "1":
        return command
    binds = _container_binds(spec, ctx)
    if runtime in ("singularity", "apptainer"):
        binary = "singularity" if runtime == "singularity" else "apptainer"
        bind_args = " ".join(
            f"--bind {shlex.quote(f'{path}:{path}')}" for path in binds
        )
        return (
            f"{binary} exec {bind_args} {shlex.quote(container)} "
            f"bash -lc {shlex.quote(command)}"
        )
    if runtime == "docker":
        volume_args = " ".join(
            f"-v {shlex.quote(f'{path}:{path}')}" for path in binds
        )
        return (
            f"docker run --rm {volume_args} "
            f"-w {shlex.quote(ctx.workdir)} {shlex.quote(container)} "
            f"bash -lc {shlex.quote(command)}"
        )
    raise BackendError(f"unsupported container runtime: {runtime}")


def _runtime_env(ctx: RenderContext) -> dict[str, str]:
    return {
        "BIOTOOLS_INPUTS_JSON": json.dumps(ctx.inputs, ensure_ascii=False, default=str),
        "BIOTOOLS_PARAMS_JSON": json.dumps(ctx.params, ensure_ascii=False, default=str),
        "BIOTOOLS_SAMPLE": ctx.sample,
        "BIOTOOLS_OUTDIR": ctx.outdir,
        "BIOTOOLS_WORKDIR": ctx.workdir,
        "BIOTOOLS_RUN_ID": ctx.run_id,
    }


def render_execution(
    spec: ToolSpec,
    ctx: RenderContext,
    *,
    write_dir: Path | None = None,
) -> RenderedExecution:
    runtime_env = _runtime_env(ctx)
    if spec.execution.mode == "command":
        if not spec.execution.command:
            raise BackendError(f"{spec.id}: command template is missing")
        command = render_template(spec.execution.command, ctx, mode="command")
        post = [
            render_template(item, ctx, mode="command")
            for item in spec.execution.post_commands
        ]
        run_command = " && ".join([command, *post])
        run_command = _wrap_container(run_command, spec, ctx)
        shell_script = build_shell_wrapper(
            spec, run_command, workdir=ctx.workdir, extra_env=runtime_env
        )
        return RenderedExecution(command=run_command, shell_script=shell_script)

    if spec.execution.mode == "script":
        if not spec.execution.script and not spec.execution.script_file:
            raise BackendError(f"{spec.id}: script template is missing")
        lang = spec.execution.script_lang or "bash"
        if spec.execution.script_file:
            script_path = Path(spec.execution.script_file)
            if not script_path.is_absolute():
                script_path = DATA_DIR / "scripts" / script_path.name
            if not script_path.is_file():
                raise BackendError(f"{spec.id}: script file not found: {script_path}")
            script_text = script_path.read_text(encoding="utf-8")
        else:
            script_text = render_template(spec.execution.script or "", ctx, mode="script")
        script_name = f"analysis{_EXTENSIONS[lang]}"
        if write_dir is not None:
            (write_dir / script_name).write_text(script_text, encoding="utf-8")
        interpreter = _INTERPRETERS[lang]
        command = f"{interpreter} {shlex.quote(script_name)}"
        post = [
            render_template(item, ctx, mode="command")
            for item in spec.execution.post_commands
        ]
        run_command = " && ".join([command, *post])
        run_command = _wrap_container(run_command, spec, ctx)
        shell_script = build_shell_wrapper(
            spec, run_command, workdir=ctx.workdir, extra_env=runtime_env
        )
        return RenderedExecution(
            command=run_command,
            shell_script=shell_script,
            script_text=script_text,
            script_name=script_name,
        )

    raise BackendError(
        f"{spec.id}: execution.mode={spec.execution.mode!r} is not supported by "
        "shell backends; use command or script mode"
    )
