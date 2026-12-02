"""Backend factory."""

from __future__ import annotations

from ..core.config import Settings
from ..core.errors import ConfigError
from .local import LocalBackend
from .mock import MockBackend
from .slurm import SLURMBackend
from .ssh import SSHBackend


def make_backend(name: str | None, settings: Settings):
    name = name or settings.backends.default
    if name == "local":
        return LocalBackend(settings.backends.local)
    if name == "ssh":
        return SSHBackend(settings.backends.ssh)
    if name == "slurm":
        return SLURMBackend(settings.backends.slurm)
    if name == "mock":
        return MockBackend()
    raise ConfigError(f"unknown backend: {name!r} (choose local, ssh, slurm, mock)")
