"""Load and validate the taxonomy, catalog and wrapper specs."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from pydantic import ValidationError as PydanticValidationError

from ..core.config import Settings
from ..core.errors import CatalogError, SpecError
from ..core.models import CatalogFile, CatalogTool, Taxonomy, ToolSpec
from ..core.render import validate_templates
from ..core.util import load_yaml


@dataclass
class Catalog:
    tools: dict[str, CatalogTool]
    taxonomy: Taxonomy
    files: list[Path] = field(default_factory=list)

    def list(
        self,
        *,
        omics: str | None = None,
        stage: str | None = None,
        tool_type: str | None = None,
        wrapper_status: str | None = None,
        search: str | None = None,
    ) -> list[CatalogTool]:
        items = list(self.tools.values())
        if omics:
            items = [t for t in items if omics in t.omics]
        if stage:
            items = [t for t in items if stage in t.stages]
        if tool_type:
            items = [t for t in items if t.tool_type == tool_type]
        if wrapper_status:
            items = [t for t in items if t.wrapper.status == wrapper_status]
        if search:
            needle = search.lower()
            def matches(tool: CatalogTool) -> bool:
                haystack = " ".join(
                    [
                        tool.id,
                        tool.name,
                        tool.summary,
                        " ".join(tool.aliases),
                        " ".join(tool.tags),
                        " ".join(tool.omics),
                        " ".join(tool.stages),
                    ]
                ).lower()
                return needle in haystack
            items = [t for t in items if matches(t)]
        return sorted(items, key=lambda t: (t.name.lower(), t.id))

    def stats(self) -> dict[str, Any]:
        tools = list(self.tools.values())
        return {
            "total": len(tools),
            "by_omics": dict(Counter(o for t in tools for o in t.omics)),
            "by_stage": dict(Counter(s for t in tools for s in t.stages)),
            "by_type": dict(Counter(t.tool_type for t in tools)),
            "by_wrapper": dict(Counter(t.wrapper.status for t in tools)),
            "by_review": dict(Counter(t.review_status for t in tools)),
            "by_language": dict(Counter(t.language or "unknown" for t in tools)),
            "by_domain_file": {path.stem: _count_file(path) for path in self.files},
        }

    def coverage_matrix(self) -> dict[str, dict[str, int]]:
        matrix: dict[str, dict[str, int]] = {}
        for omics in self.taxonomy.omics:
            matrix[omics.id] = {stage.id: 0 for stage in self.taxonomy.stages}
        for tool in self.tools.values():
            for omics in tool.omics:
                for stage in tool.stages:
                    if omics in matrix and stage in matrix[omics]:
                        matrix[omics][stage] += 1
        return matrix


def _count_file(path: Path) -> int:
    try:
        raw = load_yaml(path)
        return len(raw.get("tools") or [])
    except Exception:
        return 0


def load_taxonomy(settings: Settings) -> Taxonomy:
    path = settings.taxonomy_file
    if not path.is_file():
        raise CatalogError(f"taxonomy file not found: {path}")
    try:
        taxonomy = Taxonomy.model_validate(load_yaml(path))
    except PydanticValidationError as exc:
        raise CatalogError(f"invalid taxonomy {path}: {exc}") from exc
    for group_name, items in (
        ("omics", taxonomy.omics),
        ("stages", taxonomy.stages),
        ("research_dimensions", taxonomy.research_dimensions),
    ):
        ids = [item.id for item in items]
        if len(ids) != len(set(ids)):
            raise CatalogError(f"duplicate ids in taxonomy {group_name}")
        for item in items:
            if item.parent and item.parent not in ids:
                raise CatalogError(
                    f"taxonomy {group_name}: {item.id} has unknown parent {item.parent}"
                )
    return taxonomy


def load_catalog(settings: Settings, taxonomy: Taxonomy | None = None) -> Catalog:
    taxonomy = taxonomy or load_taxonomy(settings)
    catalog_dir = settings.catalog_dir
    if not catalog_dir.is_dir():
        raise CatalogError(f"catalog directory not found: {catalog_dir}")
    tools: dict[str, CatalogTool] = {}
    files: list[Path] = []
    omics_ids = taxonomy.omics_ids()
    stage_ids = taxonomy.stage_ids()
    for path in sorted(catalog_dir.glob("*.yaml")):
        raw = load_yaml(path)
        try:
            catalog_file = CatalogFile.model_validate(raw)
        except PydanticValidationError as exc:
            raise CatalogError(f"invalid catalog file {path.name}: {exc}") from exc
        files.append(path)
        for tool in catalog_file.tools:
            if tool.id in tools:
                raise CatalogError(
                    f"duplicate tool id {tool.id!r} in {path.name} and "
                    f"{tools[tool.id].name}"
                )
            unknown_omics = set(tool.omics) - omics_ids
            unknown_stages = set(tool.stages) - stage_ids
            if unknown_omics:
                raise CatalogError(f"{tool.id}: unknown omics {sorted(unknown_omics)}")
            if unknown_stages:
                raise CatalogError(f"{tool.id}: unknown stages {sorted(unknown_stages)}")
            tools[tool.id] = tool
    return Catalog(tools=tools, taxonomy=taxonomy, files=files)


def spec_path_for(settings: Settings, spec_ref: str) -> Path:
    path = Path(spec_ref)
    if path.is_absolute():
        return path
    if path.parts and path.parts[0] == "specs":
        return settings.specs_dir / Path(*path.parts[1:])
    return settings.specs_dir / path


def load_spec_file(path: Path) -> ToolSpec:
    if not path.is_file():
        raise SpecError(f"spec file not found: {path}")
    raw = load_yaml(path)
    try:
        spec = ToolSpec.model_validate(raw)
    except PydanticValidationError as exc:
        raise SpecError(f"invalid spec {path.name}: {exc}") from exc
    issues = validate_templates(spec)
    if issues:
        raise SpecError(f"invalid templates in {path.name}: " + "; ".join(issues))
    return spec


def load_specs(
    settings: Settings,
    catalog: Catalog | None = None,
) -> dict[str, ToolSpec]:
    specs: dict[str, ToolSpec] = {}
    if not settings.specs_dir.is_dir():
        return specs
    for path in sorted(settings.specs_dir.glob("*.yaml")):
        spec = load_spec_file(path)
        if spec.id in specs:
            raise SpecError(f"duplicate spec id {spec.id!r}")
        specs[spec.id] = spec
    if catalog is not None:
        for spec in specs.values():
            if spec.id not in catalog.tools:
                raise SpecError(f"spec {spec.id!r} has no catalog entry")
            entry = catalog.tools[spec.id]
            if entry.wrapper.spec and spec_path_for(settings, entry.wrapper.spec).resolve() != (
                settings.specs_dir / f"{spec.id}.yaml"
            ).resolve():
                raise SpecError(
                    f"catalog {spec.id}: wrapper.spec points to {entry.wrapper.spec!r}, "
                    f"expected specs/{spec.id}.yaml"
                )
        for tool in catalog.tools.values():
            if tool.wrapper.status in ("runnable", "spec"):
                if not tool.wrapper.spec:
                    raise SpecError(f"catalog {tool.id}: wrapper.spec is required")
                path = spec_path_for(settings, tool.wrapper.spec)
                if not path.is_file():
                    raise SpecError(f"catalog {tool.id}: spec file missing: {path}")
    return specs


def validate_all(settings: Settings) -> dict[str, Any]:
    taxonomy = load_taxonomy(settings)
    catalog = load_catalog(settings, taxonomy)
    specs = load_specs(settings, catalog)
    warnings: list[str] = []
    for tool in catalog.tools.values():
        if tool.wrapper.status == "runnable" and tool.id not in specs:
            warnings.append(f"{tool.id}: marked runnable but spec is missing")
        if tool.wrapper.status == "catalog_only" and tool.id in specs:
            warnings.append(f"{tool.id}: spec exists but catalog status is catalog_only")
    return {
        "taxonomy": taxonomy,
        "catalog": catalog,
        "specs": specs,
        "warnings": warnings,
        "stats": catalog.stats(),
    }


def search_tools(catalog: Catalog, query: str) -> list[CatalogTool]:
    return catalog.list(search=query)


def tools_for_omics(catalog: Catalog, omics: str) -> list[CatalogTool]:
    return catalog.list(omics=omics)


def tools_for_stage(catalog: Catalog, stage: str) -> list[CatalogTool]:
    return catalog.list(stage=stage)


def iter_catalog_entries(paths: Iterable[Path]) -> Iterable[CatalogTool]:
    for path in paths:
        raw = load_yaml(path)
        for item in raw.get("tools") or []:
            yield CatalogTool.model_validate(item)
