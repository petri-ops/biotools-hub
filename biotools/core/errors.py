"""Exception hierarchy for biotools-hub."""

from __future__ import annotations


class BioToolsError(Exception):
    """Base error shown to the CLI user without a traceback."""


class ConfigError(BioToolsError):
    pass


class SpecError(BioToolsError):
    pass


class CatalogError(BioToolsError):
    pass


class ValidationError(BioToolsError):
    pass


class ExecutionError(BioToolsError):
    def __init__(self, message: str, *, exit_code: int | None = None, run_id: str | None = None):
        super().__init__(message)
        self.exit_code = exit_code
        self.run_id = run_id


class BackendError(BioToolsError):
    pass


class SurveyError(BioToolsError):
    pass


class LLMError(BioToolsError):
    pass
