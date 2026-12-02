"""SSH backend with tar-over-ssh staging and result retrieval."""

from __future__ import annotations

import io
import posixpath
import shlex
import subprocess
import tarfile
import time
from pathlib import Path, PurePosixPath
from typing import Any

from ..core.config import SSHConfig
from ..core.errors import BackendError
from ..core.models import ToolSpec
from ..core.util import iso_now
from .base import ExecutionResult
from .common import make_exec_context, render_execution


class SSHTransport:
    def __init__(self, config: SSHConfig):
        self.config = config
        self._remote_home: str | None = None

    def _ssh_args(self) -> list[str]:
        args = [
            "ssh",
            "-p",
            str(self.config.port),
            "-o",
            "BatchMode=yes",
            "-o",
            "StrictHostKeyChecking=accept-new",
            "-o",
            f"ConnectTimeout={self.config.connect_timeout}",
            *self.config.options,
            self.config.target(),
        ]
        return args

    def remote_home(self) -> str:
        if self._remote_home is None:
            proc = self._run("echo $HOME", timeout=self.config.connect_timeout + 10)
            self._remote_home = proc.stdout.strip() or "/tmp"
        return self._remote_home

    def expand(self, path: str) -> str:
        if path.startswith("~"):
            suffix = path[1:].lstrip("/")
            return posixpath.join(self.remote_home(), suffix) if suffix else self.remote_home()
        return path

    def _run(
        self,
        remote_command: str,
        *,
        timeout: int | None = None,
        input_bytes: bytes | None = None,
    ) -> subprocess.CompletedProcess[str]:
        try:
            proc = subprocess.run(
                self._ssh_args() + [remote_command],
                input=input_bytes.decode("utf-8") if input_bytes is not None else None,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
            )
        except subprocess.TimeoutExpired as exc:
            raise BackendError(f"ssh command timed out: {remote_command[:160]}") from exc
        except OSError as exc:
            raise BackendError(f"failed to start ssh: {exc}") from exc
        if proc.returncode != 0:
            raise BackendError(
                f"ssh command failed ({proc.returncode}): {remote_command[:160]}\n"
                f"{proc.stderr.strip()}"
            )
        return proc

    def run_bytes(self, remote_command: str, *, timeout: int | None = None) -> bytes:
        try:
            proc = subprocess.run(
                self._ssh_args() + [remote_command],
                capture_output=True,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired as exc:
            raise BackendError(f"ssh command timed out: {remote_command[:160]}") from exc
        except OSError as exc:
            raise BackendError(f"failed to start ssh: {exc}") from exc
        if proc.returncode != 0:
            message = proc.stderr.decode("utf-8", errors="replace").strip()
            raise BackendError(
                f"ssh command failed ({proc.returncode}): {remote_command[:160]}\n{message}"
            )
        return proc.stdout

    def mkdir(self, remote_path: str) -> None:
        path = self.expand(remote_path)
        self._run(f"mkdir -p -- {shlex.quote(path)}")

    def upload_tree(self, local_path: Path, remote_dir: str) -> str:
        """Upload a file/directory into remote_dir; returns the remote path."""
        remote_dir = self.expand(remote_dir)
        self._run(f"mkdir -p -- {shlex.quote(remote_dir)}")
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
            archive.add(str(local_path), arcname=local_path.name)
        payload = buffer.getvalue()
        try:
            proc = subprocess.run(
                self._ssh_args()
                + [f"tar -xzf - -C {shlex.quote(remote_dir)}"],
                input=payload,
                capture_output=True,
                timeout=self.config.connect_timeout + 600,
            )
        except subprocess.TimeoutExpired as exc:
            raise BackendError(f"upload timed out: {local_path}") from exc
        except OSError as exc:
            raise BackendError(f"failed to start ssh upload: {exc}") from exc
        if proc.returncode != 0:
            raise BackendError(
                f"upload failed for {local_path}: "
                f"{proc.stderr.decode('utf-8', errors='replace').strip()}"
            )
        return posixpath.join(remote_dir, local_path.name)

    def upload_text(self, text: str, remote_path: str) -> None:
        remote_path = self.expand(remote_path)
        parent = posixpath.dirname(remote_path)
        self._run(f"mkdir -p -- {shlex.quote(parent)}")
        try:
            proc = subprocess.run(
                self._ssh_args() + [f"cat > {shlex.quote(remote_path)}"],
                input=text.encode("utf-8"),
                capture_output=True,
                timeout=self.config.connect_timeout + 120,
            )
        except subprocess.TimeoutExpired as exc:
            raise BackendError(f"upload timed out: {remote_path}") from exc
        if proc.returncode != 0:
            raise BackendError(
                f"upload failed for {remote_path}: "
                f"{proc.stderr.decode('utf-8', errors='replace').strip()}"
            )

    def read_text(self, remote_path: str) -> str:
        remote_path = self.expand(remote_path)
        proc = self._run(f"cat -- {shlex.quote(remote_path)}")
        return proc.stdout

    def download_tree(self, remote_dir: str, local_dir: Path) -> None:
        remote_dir = self.expand(remote_dir)
        payload = self.run_bytes(
            f"tar -czf - -C {shlex.quote(remote_dir)} .",
            timeout=self.config.connect_timeout + 1200,
        )
        local_dir.mkdir(parents=True, exist_ok=True)
        if not payload:
            return
        with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as archive:
            archive.extractall(path=str(local_dir), filter="data")

    def exists(self, remote_path: str) -> bool:
        remote_path = self.expand(remote_path)
        proc = subprocess.run(
            self._ssh_args() + [f"test -e {shlex.quote(remote_path)}"],
            capture_output=True,
            timeout=self.config.connect_timeout + 10,
        )
        return proc.returncode == 0


class SSHBackend:
    name = "ssh"

    def __init__(self, config: SSHConfig):
        self.config = config
        self.transport = SSHTransport(config)

    def _remote_workdir(self, run_id: str) -> str:
        root = self.config.remote_root.rstrip("/")
        return posixpath.join(root, run_id)

    def _stage_inputs(
        self,
        spec: ToolSpec,
        inputs: dict[str, Any],
        remote_workdir: str,
    ) -> dict[str, Any]:
        if not self.config.stage_inputs:
            mapped: dict[str, Any] = {}
            for key, value in inputs.items():
                if isinstance(value, list):
                    mapped[key] = [self.transport.expand(str(item)) for item in value]
                else:
                    mapped[key] = self.transport.expand(str(value))
            return mapped
        remote_inputs: dict[str, Any] = {}
        for slot in spec.inputs:
            value = inputs.get(slot.name)
            if value is None:
                continue
            values = value if isinstance(value, list) else [value]
            mapped: list[str] = []
            slot_dir = posixpath.join(remote_workdir, "inputs", slot.name)
            for index, item in enumerate(values):
                local = Path(str(item)).expanduser()
                if not local.exists():
                    mapped.append(self.transport.expand(str(item)))
                    continue
                remote_path = self.transport.upload_tree(local, slot_dir)
                if len(values) > 1:
                    # Avoid collisions when several files share a basename.
                    target = posixpath.join(slot_dir, f"{index:02d}_{local.name}")
                    self.transport._run(
                        f"mv -- {shlex.quote(remote_path)} {shlex.quote(target)}"
                    )
                    remote_path = target
                mapped.append(remote_path)
            remote_inputs[slot.name] = mapped if isinstance(value, list) else mapped[0]
        return remote_inputs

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
        remote_workdir = self._remote_workdir(run_id)
        started = iso_now()
        t0 = time.time()

        if dry_run:
            remote_inputs = {}
            for slot in spec.inputs:
                value = inputs.get(slot.name)
                if value is None:
                    continue
                values = value if isinstance(value, list) else [value]
                mapped = [
                    posixpath.join(remote_workdir, "inputs", slot.name, Path(str(v)).name)
                    if Path(str(v)).exists()
                    else str(v)
                    for v in values
                ]
                remote_inputs[slot.name] = mapped if isinstance(value, list) else mapped[0]
            ctx = make_exec_context(
                spec,
                remote_inputs,
                params,
                outdir=posixpath.join(remote_workdir, "outputs"),
                workdir=remote_workdir,
                sample=sample,
                run_id=run_id,
            )
            rendered = render_execution(spec, ctx)
            (run_dir / "command.sh").write_text(rendered.shell_script, encoding="utf-8")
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
                remote_workdir=remote_workdir,
            )

        self.transport.mkdir(posixpath.join(remote_workdir, "outputs"))
        remote_inputs = self._stage_inputs(spec, inputs, remote_workdir)
        ctx = make_exec_context(
            spec,
            remote_inputs,
            params,
            outdir=posixpath.join(remote_workdir, "outputs"),
            workdir=remote_workdir,
            sample=sample,
            run_id=run_id,
        )
        rendered = render_execution(spec, ctx)
        (run_dir / "command.sh").write_text(rendered.shell_script, encoding="utf-8")
        if rendered.script_text and rendered.script_name:
            (run_dir / rendered.script_name).write_text(rendered.script_text, encoding="utf-8")
        self.transport.upload_text(rendered.shell_script, posixpath.join(remote_workdir, "command.sh"))
        if rendered.script_text and rendered.script_name:
            self.transport.upload_text(
                rendered.script_text, posixpath.join(remote_workdir, rendered.script_name)
            )

        remote_cmd = (
            f"cd {shlex.quote(remote_workdir)} && "
            "bash command.sh > stdout.log 2> stderr.log; "
            "echo $? > exit_code"
        )
        effective_timeout = timeout or spec.execution.timeout_sec
        try:
            self.transport._run(remote_cmd, timeout=effective_timeout)
        except BackendError as exc:
            # The wrapper captures logs; a transport-level error is still fatal.
            raise BackendError(f"remote execution failed: {exc}") from exc

        try:
            exit_code = int(self.transport.read_text(posixpath.join(remote_workdir, "exit_code")).strip())
        except Exception:
            exit_code = 1
        stdout = self.transport.read_text(posixpath.join(remote_workdir, "stdout.log"))
        stderr = self.transport.read_text(posixpath.join(remote_workdir, "stderr.log"))
        stdout_path = run_dir / "stdout.log"
        stderr_path = run_dir / "stderr.log"
        stdout_path.write_text(stdout, encoding="utf-8")
        stderr_path.write_text(stderr, encoding="utf-8")

        if self.config.fetch_outputs:
            self.transport.download_tree(
                posixpath.join(remote_workdir, "outputs"), outdir
            )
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
            started_at=started,
            finished_at=iso_now(),
            duration_sec=round(time.time() - t0, 3),
            remote_workdir=remote_workdir,
        )
