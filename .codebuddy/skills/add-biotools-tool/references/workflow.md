# Tool migration decision tree

## 1. Is the entry already runnable?

- Check `biotools/data/registry/specs/<id>.yaml`.
- If missing, create a spec only if command/inputs/outputs are verifiable
  from official docs or a trustworthy source.
- Otherwise keep catalog-only; do not invent a command.

## 2. Can it be practiced with real public data?

A practice kit is appropriate when all hold:

- A public dataset exists or can be derived deterministically from one.
- Data size is small (prefer < 50 MB per file, < 200 MB total).
- The tool can execute in its declared exact-version biocontainers image, or
  the required local runtime is documented and available in cloud notebooks.
- Metrics can be extracted from genuine tool output.

If not, mark as external-data-required in `scripts/build_site.py`.

## 3. Container policy

- Query `quay.io/biocontainers` with `scripts/sync_biocontainers.py`.
- Exact version match only (e.g. `1.21` matching `1.21--h3a4d415_1`).
- No `latest`, no approximate versions, no hand-built images unless a CI
  workflow and reproducibility story exist.
- If no exact image, leave `container` empty and document local/cloud install.

## 4. Practice kit template

```yaml
schema_version: '1.0'
tool: <tool-id>
dataset: <dataset-id>
title: <中文标题>
description: <中文说明>
inputs:
  - name: <spec-input-name>
    path: <path-after-unpack>
    type: file        # or dir
    dataset: <optional override>
params:
  threads: 2          # only params present in the spec
expect:
  status: success
  metrics:
    <metric-id>: <expression>
steps:
  - title: 准备
    text: ...
  - title: 运行
    text: biotools practice run <id>
  - title: 解读
    text: ...
runtime: short
notes: ...
```

Always check metric IDs with:

```bash
biotools spec show <id>   # or Python load_spec_file
```

## 5. External-data entry template

Add to `DB_REQUIRED` in `scripts/build_site.py`:

```python
"<tool-id>": {
    "resource": "资源名称",
    "size": "体量估计",
    "source": "https://official-source",
    "command": "tool --real-flags ...",
},
```

The command must use real tool syntax and clear placeholders like
`/path/to/db`, never `example.com` or invented flags.

## 6. Batch processing order

When working through the 312 catalog-only entries:

1. Group by omics/stage and by data family (FASTQ/FASTA, BAM/VCF, count
   matrix, imaging/mass-spec, database).
2. Prefer tools sharing an existing dataset to amortize data work.
3. For each batch, add datasets first, then specs/practices/docs, then build
   and validate.
4. Keep each commit small and explain the data provenance.
