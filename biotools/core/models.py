"""Pydantic data models shared by the catalog, wrapper specs and runtime."""

from __future__ import annotations

import re
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

SCHEMA_VERSION = "1.0"


class ParamType(str, Enum):
    STRING = "string"
    INT = "int"
    FLOAT = "float"
    BOOL = "bool"
    PATH = "path"
    ENUM = "enum"


class ParamSpec(BaseModel):
    """One CLI parameter exposed by a wrapper.

    ``flag`` is emitted through the aggregate ``{flags}`` placeholder.  Set
    ``exclude_from_flags`` for parameters that are placed explicitly in the
    command template (for example a thread count used twice in a pipe).
    """

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    name: str
    type: ParamType = ParamType.STRING
    description: str = ""
    default: Any = None
    required: bool = False
    flag: str | None = None
    style: Literal["value", "flag", "repeat", "raw"] = "value"
    choices: list[str] = Field(default_factory=list)
    minimum: float | None = Field(default=None, alias="min")
    maximum: float | None = Field(default=None, alias="max")
    exclude_from_flags: bool = False
    metavar: str | None = None

    @field_validator("flag")
    @classmethod
    def _flag_shape(cls, value: str | None) -> str | None:
        if value is not None and not value.startswith("-"):
            raise ValueError(f"param flag must start with '-': {value!r}")
        return value

    @model_validator(mode="after")
    def _check(self) -> "ParamSpec":
        if self.style == "flag" and self.flag is None:
            raise ValueError(f"param {self.name!r}: style=flag requires a flag")
        if self.choices and self.type != ParamType.ENUM:
            self.type = ParamType.ENUM
        if self.type == ParamType.ENUM and not self.choices:
            raise ValueError(f"param {self.name!r}: enum requires choices")
        if self.required and self.default is not None:
            raise ValueError(f"param {self.name!r}: required params cannot have a default")
        return self


class IOSlot(BaseModel):
    """An input or output slot.  Output paths are templates relative to outdir."""

    model_config = ConfigDict(extra="forbid")

    name: str
    type: Literal["file", "files", "dir", "string", "int", "float", "bool"] = "file"
    format: str | None = None
    description: str = ""
    required: bool = False
    default: Any = None
    must_exist: bool = True
    path: str | None = None
    glob: bool = False

    @model_validator(mode="after")
    def _check(self) -> "IOSlot":
        if self.type in ("file", "files", "dir") and self.required and self.default is not None:
            raise ValueError(f"io slot {self.name!r}: required slots cannot have a default")
        return self


class MetricSource(BaseModel):
    """Where a metric comes from.

    ``file`` is a result id declared in ``results`` (recommended) or a glob
    relative to the output directory.  Supported extractors:

    * ``json`` / ``json_count``: dotted path into a JSON document
    * ``regex``: first match, ``group`` may be an int or a named group
    * ``tsv``: a cell addressed by header name + row index
    * ``table``: CSV/TSV rows filtered by ``where`` then aggregated
    * ``files``: count / size of files matching a glob
    * ``constant``: a literal value from ``value``
    * ``custom``: handled by a registered Python parser
    """

    model_config = ConfigDict(extra="forbid")

    kind: Literal[
        "json", "json_count", "regex", "tsv", "table", "files", "constant", "custom"
    ] = "json"
    file: str | None = None
    path: str | None = None
    pattern: str | None = None
    group: int | str = 1
    column: str | None = None
    row: int = 0
    delimiter: str = "\t"
    where: str | None = None
    aggregate: Literal["count", "sum", "mean", "min", "max", "fraction"] = "count"
    value: Any = None
    encoding: str = "utf-8"
    handler: str | None = None


class MetricSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    label: str
    description: str = ""
    meaning: str = ""
    unit: str = ""
    type: Literal["int", "float", "percent", "string", "bool"] = "float"
    source: MetricSource
    scale: float | None = None
    round: int | None = None
    required: bool = False
    higher_is_better: bool | None = None
    reference: str | None = None
    format: str | None = None

    @field_validator("id")
    @classmethod
    def _id_shape(cls, value: str) -> str:
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", value):
            raise ValueError(f"metric id must be a python identifier: {value!r}")
        return value


class RuleSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    when: str
    level: Literal["good", "info", "warning", "critical"] = "info"
    title: str
    message: str
    suggestion: str = ""


class LLMInterpretationSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    enabled: bool = False
    model: str | None = None
    prompt_extra: str = ""
    max_tokens: int = 4096


class InterpretationSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rules: list[RuleSpec] = Field(default_factory=list)
    disclaimer: str = (
        "自动解读基于工具内置阈值与规则，仅用于分析质量控制，不构成临床诊断或生物学结论。"
    )
    llm: LLMInterpretationSpec = Field(default_factory=LLMInterpretationSpec)


class ReportSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = None
    include_previews: bool = True
    preview_rows: int = 10
    language: Literal["zh", "en"] = "zh"


class ResultFileSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    path: str
    format: str = "file"
    description: str = ""
    primary: bool = False
    preview: bool = False
    columns: list[str] = Field(default_factory=list)


class ExecutionSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    mode: Literal["command", "script", "python"] = "command"
    command: str | None = None
    script: str | None = None
    script_file: str | None = None
    script_lang: Literal["bash", "R", "python"] | None = None
    entrypoint: str | None = None
    shell: str = "bash"
    env: dict[str, str] = Field(default_factory=dict)
    modules: list[str] = Field(default_factory=list)
    conda_env: str | None = None
    container: str | None = None
    container_runtime: Literal["singularity", "apptainer", "docker"] | None = None
    post_commands: list[str] = Field(default_factory=list)
    timeout_sec: int | None = None
    expected_exit_codes: list[int] = Field(default_factory=lambda: [0])
    require_tools: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check(self) -> "ExecutionSpec":
        if self.mode == "command" and not self.command:
            raise ValueError("execution.mode=command requires execution.command")
        if self.mode == "script":
            if not self.script and not self.script_file:
                raise ValueError(
                    "execution.mode=script requires execution.script or execution.script_file"
                )
            if self.script and self.script_file:
                raise ValueError("use either execution.script or execution.script_file")
            if not self.script_lang:
                raise ValueError("execution.mode=script requires execution.script_lang")
        if self.mode == "python" and not self.entrypoint:
            raise ValueError("execution.mode=python requires execution.entrypoint")
        if self.container and not self.container_runtime:
            raise ValueError("execution.container requires container_runtime")
        if self.container_runtime and not self.container:
            raise ValueError("execution.container_runtime requires container")
        return self


class ExplanationSpec(BaseModel):
    """Optional curated overrides for the three-layer report explanation.

    Every field is optional. When a field is empty, the reporting layer derives
    the same section deterministically from existing trusted spec fields, so
    tools without curated text still get a complete principle/result/application
    narrative without any LLM call.
    """

    model_config = ConfigDict(extra="forbid")

    positioning: str = ""
    problem: str = ""
    mechanism: str = ""
    workflow: list[str] = Field(default_factory=list)
    use_cases: list[str] = Field(default_factory=list)
    boundaries: list[str] = Field(default_factory=list)
    upstream_downstream: str = ""
    caveats: list[str] = Field(default_factory=list)


class ToolSpec(BaseModel):
    """The standard wrapper specification for one tool."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str = SCHEMA_VERSION
    id: str
    name: str
    version: str = "unknown"
    summary: str = ""
    homepage: str | None = None
    repo: str | None = None
    docs: str | None = None
    license: str | None = None
    citation: str | None = None
    omics: list[str] = Field(default_factory=list)
    stages: list[str] = Field(default_factory=list)
    tool_type: Literal["cli", "library", "web", "workflow", "resource"] = "cli"
    tags: list[str] = Field(default_factory=list)
    execution: ExecutionSpec
    inputs: list[IOSlot] = Field(default_factory=list)
    params: list[ParamSpec] = Field(default_factory=list)
    outputs: list[IOSlot] = Field(default_factory=list)
    results: list[ResultFileSpec] = Field(default_factory=list)
    metrics: list[MetricSpec] = Field(default_factory=list)
    interpretation: InterpretationSpec = Field(default_factory=InterpretationSpec)
    explanation: ExplanationSpec = Field(default_factory=ExplanationSpec)
    report: ReportSpec = Field(default_factory=ReportSpec)
    backend_defaults: dict[str, Any] = Field(default_factory=dict)
    notes: str = ""

    @field_validator("id")
    @classmethod
    def _id_shape(cls, value: str) -> str:
        if not re.fullmatch(r"[a-z0-9][a-z0-9_\-]*", value):
            raise ValueError(
                f"tool id must be lowercase letters/digits/underscore/hyphen: {value!r}"
            )
        return value

    @model_validator(mode="after")
    def _check(self) -> "ToolSpec":
        for group_name, slots in (("input", self.inputs), ("output", self.outputs)):
            names = [slot.name for slot in slots]
            if len(names) != len(set(names)):
                raise ValueError(f"duplicate {group_name} names in {self.id}")
        if not self.outputs and self.execution.mode != "python":
            raise ValueError(f"{self.id}: at least one output slot is required")
        for out in self.outputs:
            if not out.path:
                raise ValueError(f"{self.id}: output {out.name!r} has no path template")
        param_names = [p.name for p in self.params]
        if len(param_names) != len(set(param_names)):
            raise ValueError(f"{self.id}: duplicate param names")
        result_ids = {r.id for r in self.results}
        for metric in self.metrics:
            if metric.source.file and metric.source.file not in result_ids:
                # A file glob is also allowed; only reject bare ids that don't exist.
                if not any(ch in metric.source.file for ch in "*?["):
                    raise ValueError(
                        f"{self.id}: metric {metric.id!r} references unknown result "
                        f"{metric.source.file!r}"
                    )
        return self


class InstallSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bioconda: str | None = None
    conda: str | None = None
    pip: str | None = None
    cargo: str | None = None
    npm: str | None = None
    container: str | None = None
    url: str | None = None


class IOFormats(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    input_formats: list[str] = Field(default_factory=list, alias="in")
    output_formats: list[str] = Field(default_factory=list, alias="out")


class WrapperRef(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["runnable", "spec", "planned", "catalog_only"] = "catalog_only"
    spec: str | None = None

    @model_validator(mode="after")
    def _check(self) -> "WrapperRef":
        if self.status in ("runnable", "spec") and not self.spec:
            raise ValueError("runnable/spec wrappers must point at a spec file")
        return self


class CatalogTool(BaseModel):
    """Lightweight catalog entry (no execution details)."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    id: str
    name: str
    summary: str = ""
    aliases: list[str] = Field(default_factory=list)
    omics: list[str] = Field(default_factory=list)
    stages: list[str] = Field(default_factory=list)
    tool_type: Literal["cli", "library", "web", "workflow", "resource"] = Field(
        default="cli", alias="type"
    )
    language: str | None = Field(default=None, alias="lang")
    license: str | None = None
    homepage: str | None = Field(default=None, alias="home")
    repo: str | None = None
    docs: str | None = None
    publication: str | None = None
    install: InstallSpec = Field(default_factory=InstallSpec)
    io_formats: IOFormats = Field(default_factory=IOFormats, alias="io")
    platforms: list[str] = Field(default_factory=list)
    maturity: Literal["emerging", "established", "legacy", "unknown"] = "established"
    maintenance: Literal["active", "stable", "dormant", "unknown"] = "unknown"
    wrapper: WrapperRef = Field(default_factory=WrapperRef)
    tags: list[str] = Field(default_factory=list)
    review_status: Literal["curated", "needs_review", "llm_draft"] = "curated"

    @field_validator("wrapper", mode="before")
    @classmethod
    def _wrapper_from_string(cls, value: Any) -> Any:
        if isinstance(value, str):
            return {"status": value}
        return value

    @field_validator("id")
    @classmethod
    def _id_shape(cls, value: str) -> str:
        if not re.fullmatch(r"[a-z0-9][a-z0-9_\-]*", value):
            raise ValueError(f"invalid tool id: {value!r}")
        return value

    @model_validator(mode="after")
    def _check(self) -> "CatalogTool":
        if not self.omics:
            raise ValueError(f"{self.id}: at least one omics value is required")
        if not self.stages:
            raise ValueError(f"{self.id}: at least one stage value is required")
        return self


class CatalogFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: str = SCHEMA_VERSION
    domain: str
    tools: list[CatalogTool]


class TaxonomyItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    label: str
    label_en: str | None = None
    description: str = ""
    order: int = 0
    parent: str | None = None


class Taxonomy(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: str = SCHEMA_VERSION
    omics: list[TaxonomyItem]
    stages: list[TaxonomyItem]
    research_dimensions: list[TaxonomyItem] = Field(default_factory=list)

    def omics_ids(self) -> set[str]:
        return {item.id for item in self.omics}

    def stage_ids(self) -> set[str]:
        return {item.id for item in self.stages}

    def omics_label(self, item_id: str) -> str:
        return next((i.label for i in self.omics if i.id == item_id), item_id)

    def stage_label(self, item_id: str) -> str:
        return next((i.label for i in self.stages if i.id == item_id), item_id)
