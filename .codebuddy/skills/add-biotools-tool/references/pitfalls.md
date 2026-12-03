# Known pitfalls in biotools-hub tool migration

## Shell command rendering

A `command: >-` YAML folded scalar preserves newlines caused by deeper
indentation. Multi-line shell commands have caused arguments to execute as
separate commands:

- fastp: `--json` became `command not found`.
- MACS3: `-g` became `command not found`.

Fix by putting each complete tool invocation on a single line inside the
folded scalar. If a shell `if/else` is needed, keep the whole branch command
on one line.

## Params must match real tool flags

Unknown params are rendered into `{flags}` and can break execution. MACS3
had a `threads` param that produced `--threads`, which `macs3 callpeak`
rejects. Remove invalid params from the spec rather than working around them
in a practice kit. Also note: `flag: ""` is invalid — every param needs a
non-empty flag starting with `-`. For params interpolated directly in the
command template, keep `exclude_from_flags: true` and give a harmless
placeholder flag (e.g. `-w`) for validation.

## Catalog wrapper status

After adding a spec, update the matching catalog entry:

```yaml
wrapper:
  status: runnable
  spec: specs/<id>.yaml
```

`spec` must include the `specs/` prefix. `catalog validate` reports a warning
if the spec exists but the catalog still says `catalog_only`.

## Metric source kinds

Allowed `kind` values are `json`, `json_count`, `regex`, `tsv`, `table`,
`files`, `constant`, `custom`. There is no `fastq_count`. Use `files` with
`aggregate: count` for simple presence checks, or `custom` with a handler for
more complex extraction. For `files`, `source.file` is a **glob pattern under
the run outdir**, not a result id (e.g. `kmer_counts.tsv`,
`*_trim_R1.fastq.gz`).

## Container input visibility

`_wrap_container` binds workdir, outdir, input paths, and index sidecars.
Without this, containers point at files they cannot see. When adding a new
input type with sidecar dependencies, extend `runtime/common.py`.

## BAM indexes

BAM tools often need `.bai`. Use `bam-indexed-airway` or add a deterministic
BAI sidecar to a dataset. Do not assume the tool image contains samtools.

## Exact-version container matching

Never use approximate tags. A version like `0.7.18` must match exactly
`0.7.18--<build>`. If no tag matches, leave the container empty and document
the tool as external-data/local-runtime.

## Dry-run warnings

Dry-run only renders commands. It warns when a tool is absent from PATH and
no container is active. A dry-run PASS with a warning is not a real test.
Prefer an actual run with a public dataset.

## Practice metric names

`expect.metrics` keys must match spec metric IDs exactly. Failures like
`unknown name 'records'` mean the expectation uses the wrong key. Check with
the spec before writing the kit.

## Report / notebook generation

- `biotools practice notebooks --tool <id>` creates a notebook only when the
  practice kit supports cloud targets and the notebook template succeeds.
- `notebook_exists` gating in `scripts/build_site.py` avoids dead Binder/Colab
  links.
- `biotools practice publish <tool>` requires a successful real run and writes
  sanitized artifacts to `biotools/data/reports/<tool>/`.

## Site generation

`scripts/build_site.py` is the deployment source. Do not edit generated HTML.
`scripts/check_site_links.py` must report zero broken links. Pages with no
practice kit and no `DB_REQUIRED` entry appear empty; avoid that.

## Git HTTPS instability

`git push` often fails with `schannel: failed to receive handshake` or
`server closed abruptly`. `git fetch` may work. If push fails repeatedly, use
`gh api -X PUT repos/petri-ops/biotools-hub/contents/<path> --input -` to push
changed files. Remember to include existing `sha` for updates.
