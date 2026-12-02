"""Mock backend used by the built-in demo and tests (copies fixture outputs)."""

from __future__ import annotations

import shutil
import time
from pathlib import Path
from typing import Any

from ..core.config import DATA_DIR
from ..core.errors import BackendError
from ..core.models import ToolSpec
from ..core.util import iso_now
from .base import ExecutionResult
from .common import make_exec_context, render_execution


class MockBackend:
    name = "mock"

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
        ctx = make_exec_context(
            spec,
            inputs,
            params,
            outdir=str(outdir),
            workdir=str(run_dir),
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
                dry_run=True,
                started_at=started,
                finished_at=iso_now(),
                duration_sec=0.0,
            )

        fixtures = (
            spec.backend_defaults.get("mock", {}).get("fixtures")
            or spec.backend_defaults.get("fixtures")
        )
        if not fixtures:
            raise BackendError(f"{spec.id}: mock backend requires backend_defaults.fixtures")
        fixture_dir = Path(str(fixtures)).expanduser()
        if not fixture_dir.is_absolute():
            candidates = [DATA_DIR / fixture_dir, Path.cwd() / fixture_dir]
            fixture_dir = next((p for p in candidates if p.exists()), candidates[0])
        if not fixture_dir.is_dir():
            raise BackendError(f"mock fixtures not found: {fixture_dir}")
        shutil.copytree(
            fixture_dir,
            outdir,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns("__init__.py", "__pycache__", "*.pyc"),
        )

        stdout = (
            f"[mock] {spec.name} executed with fixtures from {fixture_dir}\n"
            f"[mock] command that would have run:\n{rendered.command}\n"
        )
        stderr = ""
        stdout_path = run_dir / "stdout.log"
        stderr_path = run_dir / "stderr.log"
        stdout_path.write_text(stdout, encoding="utf-8")
        stderr_path.write_text(stderr, encoding="utf-8")
        return ExecutionResult(
            backend=self.name,
            command=rendered.command,
            exit_code=0,
            stdout=stdout,
            stderr=stderr,
            stdout_path=str(stdout_path),
            stderr_path=str(stderr_path),
            script_text=rendered.script_text,
            script_name=rendered.script_name,
            started_at=started,
            finished_at=iso_now(),
            duration_sec=round(time.time() - t0, 3),
            extra={"fixtures": str(fixture_dir)},
        )
