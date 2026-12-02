"""Execution backend protocol and result container."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from ..core.models import ToolSpec


@dataclass
class ExecutionResult:
    backend: str
    command: str
    exit_code: int | None
    stdout: str = ""
    stderr: str = ""
    stdout_path: str | None = None
    stderr_path: str | None = None
    script_text: str | None = None
    script_name: str | None = None
    dry_run: bool = False
    started_at: str = ""
    finished_at: str = ""
    duration_sec: float = 0.0
    remote_workdir: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.dry_run or self.exit_code == 0


class Backend(Protocol):
    name: str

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
    ) -> ExecutionResult: ...
