from __future__ import annotations

from biotools.registry.loader import load_catalog, load_specs, load_taxonomy, validate_all


def test_catalog_is_comprehensive(settings):
    taxonomy = load_taxonomy(settings)
    catalog = load_catalog(settings, taxonomy)
    specs = load_specs(settings, catalog)
    assert len(catalog.tools) >= 350
    assert len(catalog.tools) == len(set(catalog.tools))
    assert len(specs) >= 50
    assert catalog.tools["fastp"].wrapper.status == "runnable"
    assert catalog.tools["fastp"].wrapper.spec == "specs/fastp.yaml"


def test_validate_all(settings):
    result = validate_all(settings)
    assert result["stats"]["total"] >= 350
    assert result["stats"]["by_wrapper"]["runnable"] >= 50
    assert result["warnings"] == []


def test_every_runnable_has_spec(settings):
    taxonomy = load_taxonomy(settings)
    catalog = load_catalog(settings, taxonomy)
    specs = load_specs(settings, catalog)
    for tool in catalog.tools.values():
        if tool.wrapper.status == "runnable":
            assert tool.id in specs
            assert specs[tool.id].id == tool.id
