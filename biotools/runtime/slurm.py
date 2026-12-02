"""SLURM backend: renders an sbatch script, submits over SSH and polls."""

from __future__ import annotations

import posixpath
import shlex
import time
from pathlib import Path
from typing import Any

from ..core.config import SLURMConfig
from ..core.errors import BackendError
from ..core.models import ToolSpec
from ..core.util import iso_now
from .base import ExecutionResult
from .common import make_exec_context, render_execution
from .ssh import SSHBackend, SSHTransport


class SLURMBackend(SSHBackend):
    name = "slurm"

    def __init__(self, config: SLURMConfig):
        self.config = config
        self.transport = SSHTransport(config)

    def _slurm_script(
        self,
        spec: ToolSpec,
        workdir: str,
        params: dict[str, Any],
    ) -> str:
        cpus = self.config.cpus
        if "threads" in params and isinstance(params["threads"], int):
            cpus = max(cpus, params["threads"])
        job_name = f"biotools_{spec.id}"[:64]
        lines = [
            "#!/usr/bin/env bash",
            f"#SBATCH --job-name={job_name}",
            f"#SBATCH --output={workdir}/slurm.out",
            f"#SBATCH --error={workdir}/slurm.err",
            f"#SBATCH --cpus-per-task={cpus}",
            f"#SBATCH --mem={self.config.mem}",
            f"#SBATCH --time={self.config.time}",
        ]
        if self.config.partition:
            lines.append(f"#SBATCH --partition={self.config.partition}")
        if self.config.account:
            lines.append(f"#SBATCH --account={self.config.account}")
        for directive in self.config.extra_directives:
            directive = directive.strip()
            if directive.startswith("#SBATCH"):
                lines.append(directive)
            else:
                lines.append(f"#SBATCH {directive}")
        lines.extend(
            [
                f"cd {shlex.quote(workdir)}",
                "bash command.sh",
                "rc=$?",
                "echo $rc > exit_code",
                "exit $rc",
            ]
        )
        return "\n".join(lines) + "\n"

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
            slurm = self._slurm_script(spec, remote_workdir, params)
            (run_dir / "slurm.sh").write_text(slurm, encoding="utf-8")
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
                extra={"slurm_script": slurm},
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
        slurm = self._slurm_script(spec, remote_workdir, params)
        (run_dir / "slurm.sh").write_text(slurm, encoding="utf-8")
        self.transport.upload_text(slurm, posixpath.join(remote_workdir, "slurm.sh"))

        submit = self.transport._run(
            f"cd {shlex.quote(remote_workdir)} && sbatch --parsable slurm.sh"
        ).stdout.strip()
        job_id = submit.split(";")[0].strip()
        if not job_id:
            raise BackendError(f"sbatch did not return a job id: {submit!r}")

        deadline = time.time() + (timeout or self.config.max_wait)
        state = "PENDING"
        exit_code: int | None = None
        while time.time() < deadline:
            state_out = self.transport._run(
                f"squeue -h -j {shlex.quote(job_id)} -o %T"
            ).stdout.strip()
            if state_out:
                state = state_out.splitlines()[0].strip()
                if state in ("COMPLETED", "FAILED", "CANCELLED", "TIMEOUT", "OUT_OF_MEMORY"):
                    break
                time.sleep(self.config.poll_interval)
                continue
            # Job left the queue; query accounting for the final state.
            sacct = self.transport._run(
                f"sacct -j {shlex.quote(job_id)} --format=State,ExitCode -n -P"
            ).stdout.strip()
            if sacct:
                last = sacct.splitlines()[-1]
                parts = last.split("|")
                state = parts[0].strip().split()[0]
                if len(parts) > 1 and ":" in parts[1]:
                    try:
                        exit_code = int(parts[1].split(":")[0])
                    except ValueError:
                        exit_code = None
                break
            time.sleep(self.config.poll_interval)
        else:
            self.transport._run(f"scancel {shlex.quote(job_id)}", timeout=60)
            raise BackendError(
                f"SLURM job {job_id} exceeded max wait ({timeout or self.config.max_wait}s)"
            )

        try:
            remote_exit = int(
                self.transport.read_text(posixpath.join(remote_workdir, "exit_code")).strip()
            )
            exit_code = remote_exit
        except Exception:
            pass
        if exit_code is None:
            exit_code = 0 if state == "COMPLETED" else 1

        stdout = ""
        stderr = ""
        for name, target in (("slurm.out", "stdout"), ("slurm.err", "stderr")):
            try:
                text = self.transport.read_text(posixpath.join(remote_workdir, name))
            except BackendError:
                text = ""
            if target == "stdout":
                stdout = text
            else:
                stderr = text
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
            extra={"job_id": job_id, "slurm_state": state, "slurm_script": slurm},
        )
