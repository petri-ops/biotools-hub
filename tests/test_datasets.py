from __future__ import annotations

from biotools.datasets.manager import load_datasets, load_practices
from biotools.datasets.models import DatasetSpec


def test_dataset_registry(settings):
    datasets = load_datasets(settings)
    assert len(datasets) >= 8
    assert "fastq-pe-ecoli" in datasets
    assert "matrix-pbmc3k" in datasets
    for dataset in datasets.values():
        assert isinstance(dataset, DatasetSpec)
        assert dataset.files
        assert dataset.source.license
        assert dataset.source.provenance
        for file in dataset.files:
            assert len(file.sha256) == 64
            assert file.size_bytes > 0


def test_practice_registry(settings):
    datasets = load_datasets(settings)
    practices = load_practices(settings)
    assert len(practices) >= 13
    assert "seqkit" in practices
    assert "fastp" in practices
    for practice in practices.values():
        assert practice.dataset in datasets
        assert practice.inputs
        assert practice.expect.metrics or practice.expect.status == "any"


def test_multi_dataset_practice(settings):
    practices = load_practices(settings)
    minimap2 = practices["minimap2"]
    used = {slot.dataset or minimap2.dataset for slot in minimap2.inputs}
    assert used == {"fasta-ecoli-reference", "fastq-pe-ecoli"}
