---
name: add-biotools-tool
description: This skill should be used when adding, migrating, or batch-processing bioinformatics tools in biotools-hub — converting catalog-only entries into runnable ToolSpecs, creating real-data practice kits, declaring biocontainers images, publishing reports/notebooks, and updating the static portal. Use for requests like “补工具”, “迁移目录条目到 spec”, “给工具加练习包”, “批量处理 312 个工具”, or “把工具改成说明型”.
---

# Add or migrate a biotools-hub tool

## Purpose

Convert a catalog-only entry into a fully integrated tool in biotools-hub using
the project's established standards: ToolSpec v1.0, real public test data,
exact-version biocontainers images, three-layer reports, practice kits,
cloud notebooks, and the AIVC-style static portal. This skill is the single
entry point for the rules that were established across documentation and
practice; follow it instead of re-deriving conventions.

## When to use

- Adding a new tool to the catalog or registry.
- Converting any of the remaining catalog-only entries into a spec.
- Creating a practice kit, dataset manifest, or derived metadata file.
- Marking a tool as “external data required” when it cannot be practiced.
- Updating derived reports, notebooks, or the static site.
- Reviewing or validating changes for CI compliance.

## Non-negotiable rules

1. **Real public data only.** Never use random/synthetic/hand-written FASTQ,
   BAM, VCF, JSON, count matrices, or notebook fixtures as tool output.
2. **Dataset manifests are mandatory.** Every dataset needs a `https://` URL,
   `sha256`, `size_bytes`, `license`, and `provenance`. Raw data is never
   committed to Git.
3. **Derived data must be reproducible.** If generating a coldata table, BED,
   gene list, index, or depth file from public data, commit the derivation
   script under `scripts/` and record source URL + deterministic method in
   the dataset manifest.
4. **Exact version matching for containers.** Add `execution.container` only
   when a biocontainers tag exactly matches the spec version (optionally with
   a `--build` suffix). Never use `latest` or a near version. Use
   `scripts/sync_biocontainers.py` to query. Tools without an exact match stay
   local-only or become “external data required”.
5. **A tool without a viable practice kit must still be useful.** Add it to
   `DB_REQUIRED`/`EXTERNAL DATA REQUIRED` in `scripts/build_site.py` with
   resource name, size, source link, and a directly runnable command.
6. **Never commit secrets or generated dirs.** Do not touch `.env`. Never
   commit `runs/`, `site/`, `site-mkdocs/`, `.cache/`, `practice_runs/`,
   `dist/`, `.venv/`, or `.local/`.
7. **Every change must keep CI green.** Required checks: pytest, catalog
   validate, spec validate, real-data policy, site build + link check, wheel
   build, Docker build, GHCR publish.

## Workflow

### Step 1 — Inspect current state

Run:

```bash
git status
biotools catalog validate
biotools spec validate --all
biotools practice coverage
python scripts/check_test_data_policy.py
```

Check whether the tool is catalog-only, has a spec, has a practice kit, or is
already documented as external-data-required. Check available datasets with
`biotools.datasets.manager.load_datasets` or by reading `biotools/data/datasets/`.

### Step 2 — Decide the path

For each tool, choose exactly one:

- **Runnable + practice**: a small public dataset exists and the tool can
  actually run in a biocontainers image or local environment.
- **Runnable + external data required**: the tool needs a large database,
  reference index, long reads, spatial/mass-spec data, or a specialized
  format. Document it, do not create a practice kit.
- **Catalog-only**: no spec yet. Create a ToolSpec only when the command,
  inputs, outputs, and metrics can be defined from trustworthy sources.

Consult `references/workflow.md` for the full decision tree and examples.

### Step 3 — Add or update the ToolSpec

Place the spec at `biotools/data/registry/specs/<id>.yaml`. Follow
`docs/SPEC.md` and `tools/_template/tool.yaml` exactly (`extra="forbid"`, so
unknown fields fail). Key points:

- `id` must equal filename and match `^[a-z0-9][a-z0-9_-]*$`.
- Use taxonomy IDs from `biotools/data/registry/taxonomy.yaml` for `omics`
  and `stages`.
- For `mode: command`, prefer a single-line `command: >-` body; fold every
  tool invocation onto one line. Multi-line shell commands have repeatedly
  caused arguments like `--json`, `-g`, or `--threads` to be executed as
  separate commands.
- Only declare params that the tool actually accepts. Unknown params are
  rendered as flags and break execution.
- For `mode: script`, use `script_file` under `biotools/data/scripts/` rather
  than inline code.
- Add `execution.container` + `container_runtime: docker` only for exact
  biocontainers matches; use `scripts/sync_biocontainers.py`.
- Add an `explanation` block only for curated, human-reviewed text; otherwise
  the rule engine derives the three-layer report from spec fields.
- Add `meaning` to metrics when the automatic explanation is insufficient.

### Step 4 — Add real data

Refer to `references/datasets.md` for the current dataset inventory and
derivation patterns.

- Add a manifest in `biotools/data/datasets/<id>.yaml`.
- Use `files[].name` for the post-unpack path; sidecar indexes (`.bai`, `.tbi`,
  `.fai`, `.dict`) can share the dataset and are auto-copied by
  `DatasetManager.prepare`.
- For derived files, commit a script under `scripts/` and use a GitHub raw
  URL in the manifest once the file is merged, or a public source URL if the
  derived file is hosted elsewhere.
- Run `python scripts/check_test_data_policy.py`.

### Step 5 — Add a practice kit or external-data documentation

**Practice kit** — create `biotools/data/practice/<tool>.yaml` with schema
version, tool, dataset, title, description, inputs, params, expect, steps,
runtime, notes. Input `path` is relative to the dataset root after unpack.
Use per-input `dataset` overrides for multi-dataset kits. Check metric names
against the spec before writing `expect.metrics`.

Then validate:

```bash
python scripts/check_test_data_policy.py
biotools practice run <tool> --dry-run
biotools practice run <tool> --force
biotools practice notebooks --tool <tool>
biotools practice publish <tool>
biotools practice coverage
```

Actually run the kit with a real tool/container whenever possible. A dry-run
PASS with a missing tool warning is not completion.

**External-data tool** — add an entry to `DB_REQUIRED` in
`scripts/build_site.py` with `resource`, `size`, `source`, and a runnable
`command`. The site generator renders an `EXTERNAL DATA REQUIRED` section.
Do not fabricate a practice kit.

### Step 6 — Update the static site and reports

The portal is generated by `scripts/build_site.py` in AIVC-Publish style;
MkDocs is no longer the deployment source.

```bash
python scripts/build_site.py --out site-mkdocs
python scripts/check_site_links.py
python -m pytest -q
```

The generator reads registry, datasets, practices, reports and `DB_REQUIRED`
directly. No manual HTML edits.

### Step 7 — Validate and commit

Required checks:

```bash
pytest -q
biotools catalog validate
biotools spec validate --all
python scripts/check_test_data_policy.py
python scripts/build_site.py --out site-mkdocs
python scripts/check_site_links.py
python -m pip wheel . --no-deps -w dist
```

Commit small, focused batches. If `git push` fails with schannel SSL errors,
use `gh api` Contents API as a fallback; in that case note that local and
remote commit SHAs may differ while file contents match.

## Known pitfalls

See `references/pitfalls.md`. In particular:

- Multi-line `command: >-` blocks break shell commands.
- Containers only bind input paths; indexes must be sidecars and are now
  auto-detected by `runtime/common.py`.
- `container_runtime: docker` requires Docker on the host; the slim core
  image sets `BIOTOOLS_DISABLE_CONTAINER=1` and only contains seqkit.
- Binder/Colab links are generated only when the notebook file actually
  exists.
- Spec IDs such as featurecounts may need a real executable-name override
  (featureCounts) for dry-run warnings.
- `git push` via HTTPS is intermittently broken; `gh api` works.

## Output contract

When finishing one tool, report:

1. Tool ID and path chosen (practice vs external-data).
2. Dataset(s) used and their provenance.
3. Container image or reason no exact image exists.
4. Actual commands run and PASS/FAIL evidence.
5. Generated artifacts: report, notebook, derived data scripts.
6. Validation results, CI/Pages status, and commit SHA.

Do not claim completion without running the validation commands above.
