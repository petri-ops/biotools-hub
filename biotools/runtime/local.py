"""Local subprocess backend (uses bash for POSIX-style command templates)."""

from __future__ import annotations

import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

from ..core.config import LocalConfig
from ..core.errors import BackendError
from ..core.models import ToolSpec
from ..core.util import iso_now
from .base import ExecutionResult
from .common import make_exec_context, render_execution


class LocalBackend:
    name = "local"

    def __init__(self, config: LocalConfig | None = None):
        self.config = config or LocalConfig()

    def _bash(self) -> str:
        candidate = self.config.bash or shutil.which("bash")
        # WindowsApps ships a WSL launcher named bash.exe which shadows Git Bash
        # in PATH on many machines. It cannot consume Windows-style script paths
        # (backslashes are stripped), so prefer Git Bash when available.
        if candidate and os.name == "nt" and _is_wsl_shim(candidate):
            candidate = _find_git_bash() or candidate
        if not candidate:
            raise BackendError(
                "bash not found. Install Git Bash/WSL or set backends.local.bash "
                "in biotools.yaml."
            )
        return candidate

    def execute(
        self,
        spec: ToolSpec,
        inputs: dict[str, Any],
        params: dict[str, Any],
        *,
        outdir: Path,
        run_dir: Path,
        sample: str,
        run_id: str,
        dry_run: bool = False,
        timeout: int | None = None,
    ) -> ExecutionResult:
        outdir.mkdir(parents=True, exist_ok=True)
        run_dir.mkdir(parents=True, exist_ok=True)

        def shell_path(value: Any) -> Any:
            if isinstance(value, list):
                return [shell_path(item) for item in value]
            # Git Bash accepts drive-letter paths with forward slashes; native
            # Windows backslashes are not valid POSIX path separators.
            return str(value).replace("\\", "/") if value is not None else None

        exec_inputs = {key: shell_path(value) for key, value in inputs.items()}
        ctx = make_exec_context(
            spec,
            exec_inputs,
            params,
            outdir=shell_path(str(outdir)),
            workdir=shell_path(str(run_dir)),
            sample=sample,
            run_id=run_id,
        )
        rendered = render_execution(spec, ctx, write_dir=run_dir)
        command_path = run_dir / "command.sh"
        command_path.write_text(rendered.shell_script, encoding="utf-8")
        if rendered.script_text and rendered.script_name:
            (run_dir / rendered.script_name).write_text(rendered.script_text, encoding="utf-8")

        started = iso_now()
        t0 = time.time()
        if dry_run:
            return ExecutionResult(
                backend=self.name,
                command=rendered.command,
                exit_code=None,
                script_text=rendered.script_text,
                script_name=rendered.script_name,
                dry_run=True,
                started_at=started,
                finished_at=iso_now(),
                duration_sec=0.0,
            )

        env = os.environ.copy()
        env.update(
            {
                "BIOTOOLS_RUN_ID": run_id,
                "BIOTOOLS_TOOL_ID": spec.id,
                "BIOTOOLS_OUTDIR": str(outdir),
                "BIOTOOLS_WORKDIR": str(run_dir),
            }
        )
        bash = self._bash()
        try:
            proc = subprocess.run(
                [bash, str(command_path)],
                cwd=str(run_dir),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout or spec.execution.timeout_sec,
                env=env,
            )
            stdout, stderr = proc.stdout, proc.stderr
            exit_code = proc.returncode
        except subprocess.TimeoutExpired as exc:
            stdout = _decode(exc.stdout)
            stderr = _decode(exc.stderr) + "\n[biotools] execution timed out"
            exit_code = 124
        except OSError as exc:
            raise BackendError(f"failed to start {bash}: {exc}") from exc

        stdout_path = run_dir / "stdout.log"
        stderr_path = run_dir / "stderr.log"
        stdout_path.write_text(stdout, encoding="utf-8")
        stderr_path.write_text(stderr, encoding="utf-8")
        return ExecutionResult(
            backend=self.name,
            command=rendered.command,
            exit_code=exit_code,
            stdout=stdout,
            stderr=stderr,
            stdout_path=str(stdout_path),
            stderr_path=str(stderr_path),
            script_text=rendered.script_text,
            script_name=rendered.script_name,
            dry_run=False,
            started_at=started,
            finished_at=iso_now(),
            duration_sec=round(time.time() - t0, 3),
        )


def _is_wsl_shim(path: str) -> bool:
    normalized = str(path).replace("\\", "/").lower()
    return "windowsapps" in normalized and normalized.endswith("/bash.exe")


def _find_git_bash() -> str | None:
    roots = [
        os.environ.get("ProgramFiles"),
        os.environ.get("ProgramFiles(x86)"),
        r"C:\Program Files",
        r"C:\Program Files (x86)",
    ]
    for entry in os.environ.get("PATH", "").split(os.pathsep):
        if not entry:
            continue
        parts = Path(entry).parts
        lowered = [part.lower() for part in parts]
        if "git" in lowered:
            roots.append(str(Path(*parts[: lowered.index("git") + 1])))
    checked: set[str] = set()
    for root in roots:
        if not root or root in checked:
            continue
        checked.add(root)
        for relative in ("Git/bin/bash.exe", "Git/usr/bin/bash.exe", "bin/bash.exe"):
            candidate = Path(root) / relative
            if candidate.is_file():
                return str(candidate)
    return None


def _decode(value: bytes | str | None) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value
