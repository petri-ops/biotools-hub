"""Configuration loading: .env, biotools.yaml and execution backends."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from .errors import ConfigError
from .util import load_yaml

PACKAGE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PACKAGE_DIR / "data"


class LocalConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")
    bash: str | None = None
    work_root: str | None = None


class SSHConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")
    host: str | None = None
    user: str | None = None
    port: int = 22
    key: str | None = None
    remote_root: str = "~/biotools_runs"
    options: list[str] = Field(default_factory=list)
    stage_inputs: bool = True
    fetch_outputs: bool = True
    connect_timeout: int = 20

    def target(self) -> str:
        if not self.host:
            raise ConfigError("ssh backend requires 'host' in biotools.yaml")
        return f"{self.user}@{self.host}" if self.user else self.host


class SLURMConfig(SSHConfig):
    partition: str | None = None
    account: str | None = None
    cpus: int = 8
    mem: str = "32G"
    time: str = "24:00:00"
    extra_directives: list[str] = Field(default_factory=list)
    poll_interval: int = 15
    max_wait: int = 86400


class BackendsConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")
    default: str = "local"
    local: LocalConfig = Field(default_factory=LocalConfig)
    ssh: SSHConfig = Field(default_factory=SSHConfig)
    slurm: SLURMConfig = Field(default_factory=SLURMConfig)


@dataclass
class Settings:
    data_dir: Path = DATA_DIR
    catalog_dir: Path = DATA_DIR / "registry" / "catalog"
    specs_dir: Path = DATA_DIR / "registry" / "specs"
    taxonomy_file: Path = DATA_DIR / "registry" / "taxonomy.yaml"
    survey_domains_file: Path = DATA_DIR / "survey" / "domains.yaml"
    datasets_dir: Path = DATA_DIR / "datasets"
    practice_dir: Path = DATA_DIR / "practice"
    reports_dir: Path = DATA_DIR / "reports"
    runs_dir: Path = Path.cwd() / "runs"
    cache_dir: Path = Path.cwd() / ".cache"
    config_file: Path | None = None
    backends: BackendsConfig = field(default_factory=BackendsConfig)
    deepseek_api_key: str | None = None
    deepseek_base_url: str = "https://api.deepseek.com"
    # Current first-party API IDs (2026-07): deepseek-flash and deepseek-v4-pro.
    # The legacy names deepseek-chat/deepseek-reasoner were retired 2026-07-24.
    deepseek_model: str = "deepseek-flash"
    deepseek_pro_model: str = "deepseek-v4-pro"
    model_discover: str = "deepseek-flash"
    model_verify: str = "deepseek-v4-pro"
    model_enrich: str = "deepseek-flash"
    thinking_discover: bool = False
    thinking_verify: bool = True
    thinking_enrich: bool = False
    thinking_interpret: bool = True
    reasoning_effort: str | None = None
    verbose: bool = False

    @property
    def deepseek_reasoner_model(self) -> str:
        """Backward-compatible alias for older configs/scripts."""
        return self.deepseek_pro_model

    def backend(self, name: str | None = None) -> LocalConfig | SSHConfig | SLURMConfig:
        name = name or self.backends.default
        aliases = {"ssh": "ssh", "slurm": "slurm", "local": "local"}
        if name not in aliases:
            raise ConfigError(f"unknown backend: {name!r} (choose local, ssh or slurm)")
        return getattr(self.backends, aliases[name])


RETIRED_MODEL_ALIASES = {
    # Retired 2026-07-24; map to current API IDs instead of sending a 404.
    "deepseek-chat": "deepseek-flash",
    "deepseek-reasoner": "deepseek-v4-pro",
    "deepseek-coder": "deepseek-flash",
}

DEFAULT_CHAT_MODEL = "deepseek-flash"
DEFAULT_PRO_MODEL = "deepseek-v4-pro"


def _current_model(name: str) -> str:
    return RETIRED_MODEL_ALIASES.get(name.strip(), name.strip())


def _env_bool(name: str, default: bool) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on", "enabled")


def _parse_dotenv(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if value and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        values[key] = value
    return values


def _find_config_file(explicit: str | Path | None) -> Path | None:
    if explicit:
        path = Path(explicit).expanduser()
        if not path.is_file():
            raise ConfigError(f"config file not found: {path}")
        return path
    env = os.environ.get("BIOTOOLS_CONFIG")
    candidates = []
    if env:
        candidates.append(Path(env).expanduser())
    candidates.append(Path.cwd() / "biotools.yaml")
    candidates.append(Path.home() / ".config" / "biotools" / "config.yaml")
    candidates.append(Path.home() / ".biotools.yaml")
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def load_settings(
    config_path: str | Path | None = None,
    *,
    runs_dir: str | Path | None = None,
    cache_dir: str | Path | None = None,
    verbose: bool = False,
) -> Settings:
    # .env is loaded without overriding variables already present in the environment.
    for dotenv in (Path.cwd() / ".env", PACKAGE_DIR.parent / ".env", PACKAGE_DIR / ".env"):
        for key, value in _parse_dotenv(dotenv).items():
            os.environ.setdefault(key, value)

    settings = Settings(verbose=verbose)
    settings.deepseek_api_key = os.environ.get("DEEPSEEK_API_KEY") or None
    settings.deepseek_base_url = os.environ.get(
        "DEEPSEEK_BASE_URL", "https://api.deepseek.com"
    ).rstrip("/")
    settings.deepseek_model = _current_model(
        os.environ.get("DEEPSEEK_MODEL", DEFAULT_CHAT_MODEL)
    )
    settings.deepseek_pro_model = _current_model(
        os.environ.get("DEEPSEEK_PRO_MODEL")
        or os.environ.get("DEEPSEEK_REASONER_MODEL")  # legacy alias
        or DEFAULT_PRO_MODEL
    )
    settings.model_discover = _current_model(
        os.environ.get("BIOTOOLS_MODEL_DISCOVER", settings.deepseek_model)
    )
    settings.model_verify = _current_model(
        os.environ.get("BIOTOOLS_MODEL_VERIFY", settings.deepseek_pro_model)
    )
    settings.model_enrich = _current_model(
        os.environ.get("BIOTOOLS_MODEL_ENRICH", settings.deepseek_model)
    )
    settings.thinking_discover = _env_bool("BIOTOOLS_DISCOVER_THINKING", False)
    settings.thinking_verify = _env_bool("BIOTOOLS_VERIFY_THINKING", True)
    settings.thinking_enrich = _env_bool("BIOTOOLS_ENRICH_THINKING", False)
    settings.thinking_interpret = _env_bool("BIOTOOLS_INTERPRET_THINKING", True)
    settings.reasoning_effort = os.environ.get("DEEPSEEK_REASONING_EFFORT") or None

    config_file = _find_config_file(config_path)
    settings.config_file = config_file
    if config_file:
        raw = load_yaml(config_file)
        backend_raw = raw.get("backends") or raw.get("backend") or {}
        if backend_raw and "default" not in backend_raw:
            # Support a flat single-backend config: backend: {type: ssh, ...}
            backend_type = backend_raw.pop("type", None)
            if backend_type:
                backend_raw = {"default": backend_type, backend_type: backend_raw}
        merged = dict(backend_raw)
        if "default_backend" in raw and "default" not in merged:
            merged["default"] = raw["default_backend"]
        try:
            settings.backends = BackendsConfig.model_validate(merged)
        except Exception as exc:  # pydantic error -> readable config error
            raise ConfigError(f"invalid backend config in {config_file}: {exc}") from exc

    env_runs = os.environ.get("BIOTOOLS_RUNS_DIR")
    settings.runs_dir = Path(runs_dir or env_runs or settings.runs_dir).expanduser()
    env_cache = os.environ.get("BIOTOOLS_CACHE_DIR")
    settings.cache_dir = Path(cache_dir or env_cache or settings.cache_dir).expanduser()
    settings.runs_dir.mkdir(parents=True, exist_ok=True)
    settings.cache_dir.mkdir(parents=True, exist_ok=True)
    return settings
