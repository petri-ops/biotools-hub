"""Dataset and practice-kit models."""

from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

SHA256_RE = re.compile(r"^[a-fA-F0-9]{64}$")


class DatasetFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    url: str
    sha256: str
    size_bytes: int
    unpack: Literal["none", "gzip", "tar.gz", "zip"] = "none"
    description: str = ""

    @field_validator("url")
    @classmethod
    def _url(cls, value: str) -> str:
        if not value.startswith("https://"):
            raise ValueError("dataset file URL must be public https://")
        lowered = value.lower()
        if any(word in lowered for word in ("example.com", "localhost", "file://")):
            raise ValueError("placeholder/local URLs are not allowed")
        return value

    @field_validator("sha256")
    @classmethod
    def _sha256(cls, value: str) -> str:
        if not SHA256_RE.match(value):
            raise ValueError("sha256 must be 64 hex characters")
        return value.lower()

    @field_validator("size_bytes")
    @classmethod
    def _size(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("size_bytes must be positive")
        return value


class DatasetSource(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: Literal["ena", "ncbi", "ensembl", "10x", "rcsb", "bioconductor", "github", "other"]
    accession: str | None = None
    url: str | None = None
    license: str
    provenance: str
    citation: str | None = None


class DatasetSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: str = "1.0"
    id: str
    title: str
    description: str = ""
    format: str
    omics: list[str]
    stages: list[str] = Field(default_factory=list)
    source: DatasetSource
    files: list[DatasetFile]
    mirrors: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    notes: str = ""

    @field_validator("id")
    @classmethod
    def _id(cls, value: str) -> str:
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", value):
            raise ValueError(f"invalid dataset id: {value!r}")
        return value

    @model_validator(mode="after")
    def _check(self) -> "DatasetSpec":
        if not self.files:
            raise ValueError("dataset must contain at least one file")
        names = [item.name for item in self.files]
        if len(names) != len(set(names)):
            raise ValueError("duplicate dataset file names")
        return self

    @property
    def total_size(self) -> int:
        return sum(item.size_bytes for item in self.files)


class PracticeInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    path: str
    type: Literal["file", "dir"] = "file"
    dataset: str | None = None
    description: str = ""

    @field_validator("path")
    @classmethod
    def _path(cls, value: str) -> str:
        if value.startswith(("/", "\\")) or ".." in value.replace("\\", "/").split("/"):
            raise ValueError("practice input path must be relative and may not contain '..'")
        return value


class PracticeExpect(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["success", "any"] = "success"
    metrics: dict[str, str] = Field(default_factory=dict)


class PracticeStep(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    text: str
    command: str | None = None


class PracticeSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: str = "1.0"
    tool: str
    dataset: str
    title: str
    description: str = ""
    inputs: list[PracticeInput]
    params: dict[str, Any] = Field(default_factory=dict)
    expect: PracticeExpect = Field(default_factory=PracticeExpect)
    steps: list[PracticeStep] = Field(default_factory=list)
    runtime: Literal["short", "medium", "long"] = "short"
    cloud_targets: list[Literal["binder", "colab"]] = Field(
        default_factory=lambda: ["binder", "colab"]
    )
    notes: str = ""

    @model_validator(mode="after")
    def _check(self) -> "PracticeSpec":
        if not self.inputs:
            raise ValueError("practice must declare at least one input")
        names = [item.name for item in self.inputs]
        if len(names) != len(set(names)):
            raise ValueError("duplicate practice input names")
        return self
