"""Command line interface for biotools-hub."""

from __future__ import annotations

import functools
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import click

from . import __version__
from .core.config import Settings, load_settings
from .core.errors import BioToolsError
from .core.render import coerce_inputs, coerce_params, make_context
from .core.rules import validate_rules
from .core.util import dump_json, load_json, parse_key_value
from .results.metrics import MetricResult
from .runtime.common import render_execution


def guard(func):
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return func(*args, **kwargs)
        except click.ClickException:
            raise
        except BioToolsError as exc:
            raise click.ClickException(str(exc)) from exc
        except Exception as exc:  # noqa: BLE001 - user-facing CLI boundary
            raise click.ClickException(f"{type(exc).__name__}: {exc}") from exc

    return wrapper


def _settings(ctx: click.Context) -> Settings:
    return ctx.obj


def _print_table(headers: list[str], rows: list[list[Any]], max_width: int = 46) -> None:
    def cell(value: Any) -> str:
        text = "" if value is None else str(value)
        text = " ".join(text.split())
        return text if len(text) <= max_width else text[: max_width - 1] + "…"

    rendered = [[cell(value) for value in row] for row in rows]
    widths = [len(header) for header in headers]
    for row in rendered:
        for index, value in enumerate(row):
            widths[index] = max(widths[index], len(value))
    click.echo("  ".join(header.ljust(widths[index]) for index, header in enumerate(headers)))
    click.echo("  ".join("-" * width for width in widths))
    for row in rendered:
        click.echo("  ".join(value.ljust(widths[index]) for index, value in enumerate(row)))


def _pairs(items: tuple[str, ...], label: str) -> dict[str, str]:
    try:
        return parse_key_value(items, label=label)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc


def _load_spec(settings: Settings, tool_id: str):
    from .registry.loader import load_spec_file

    path = settings.specs_dir / f"{tool_id}.yaml"
    if not path.is_file():
        raise click.ClickException(
            f"no runnable spec for {tool_id!r}. It may be catalog_only; "
            f"see `biotools catalog show {tool_id}` and docs/SPEC.md."
        )
    return load_spec_file(path)


def _parse_inputs(spec, items: tuple[str, ...]) -> dict[str, Any]:
    raw = _pairs(items, "input")
    for slot in spec.inputs:
        if slot.name in raw and slot.type == "files":
            raw[slot.name] = [part for part in raw[slot.name].split(",") if part]
    return raw


def _find_run(settings: Settings, run_id: str) -> Path:
    candidate = Path(run_id).expanduser()
    if candidate.is_dir() and (candidate / "run.json").is_file():
        return candidate
    direct = settings.runs_dir / run_id
    if (direct / "run.json").is_file():
        return direct
    for path in settings.runs_dir.glob("*/run.json"):
        try:
            manifest = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if manifest.get("run_id") == run_id:
            return path.parent
    raise click.ClickException(f"run not found: {run_id}")


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.option("--config", type=click.Path(dir_okay=False), default=None, help="biotools.yaml 路径")
@click.option("--runs-dir", type=click.Path(file_okay=False), default=None, help="运行结果根目录")
@click.option("--cache-dir", type=click.Path(file_okay=False), default=None, help="缓存目录")
@click.option("--verbose", is_flag=True, help="输出更多诊断信息")
@click.version_option(__version__, prog_name="biotools")
@click.pass_context
def main(ctx: click.Context, config: str | None, runs_dir: str | None, cache_dir: str | None, verbose: bool) -> None:
    """biotools-hub：生信工具全景目录、标准封装、执行与解读报告。"""
    try:
        ctx.ensure_object(dict)
        ctx.obj = load_settings(config, runs_dir=runs_dir, cache_dir=cache_dir, verbose=verbose)
    except BioToolsError as exc:
        raise click.ClickException(str(exc)) from exc


@main.command()
@click.pass_context
@guard
def doctor(ctx: click.Context) -> None:
    """检查目录、DeepSeek、后端与常用运行时。"""
    from .deepseek import DeepSeekClient
    from .registry.loader import validate_all

    settings = _settings(ctx)
    click.echo(f"biotools-hub {__version__}")
    click.echo(f"Python {sys.version.split()[0]} · {sys.platform}")
    click.echo(f"runs:  {settings.runs_dir}")
    click.echo(f"cache: {settings.cache_dir}")
    click.echo("")
    result = validate_all(settings)
    stats = result["stats"]
    click.echo(
        f"catalog: {stats['total']} tools · specs: {len(result['specs'])} · "
        f"runnable: {stats['by_wrapper'].get('runnable', 0)}"
    )
    for warning in result["warnings"]:
        click.echo(f"  ! {warning}")
    click.echo("")
    if settings.deepseek_api_key:
        click.echo("DeepSeek: key present")
        try:
            models = DeepSeekClient(
                settings.deepseek_api_key, settings.deepseek_base_url
            ).list_models()
            click.echo(f"  models: {', '.join(models) if models else '(none)'}")
        except BioToolsError as exc:
            click.echo(f"  ! {exc}")
    else:
        click.echo("DeepSeek: DEEPSEEK_API_KEY not set (survey/LLM 解读不可用；离线模式仍可用)")
    click.echo("")
    for name in ("bash", "conda", "mamba", "micromamba", "docker", "singularity", "apptainer", "Rscript", "java", "nextflow", "snakemake"):
        path = shutil.which(name)
        click.echo(f"  {name:12s} {'OK  ' + path if path else '--'}")
    click.echo("")
    click.echo(f"default backend: {settings.backends.default}")
    click.echo(f"ssh host: {settings.backends.ssh.host or '(not configured)'}")
    click.echo(f"slurm host: {settings.backends.slurm.host or '(not configured)'}")


@main.group()
def catalog() -> None:
    """浏览、校验和生成工具目录。"""


@catalog.command("list")
@click.option("--omics", default=None, help="按组学过滤，如 single_cell")
@click.option("--stage", default=None, help="按阶段过滤，如 variant_calling")
@click.option("--type", "tool_type", default=None, help="cli/library/workflow/web/resource")
@click.option("--wrapper", default=None, help="runnable/catalog_only/spec/planned")
@click.option("--search", default=None, help="关键词搜索")
@click.option("--limit", type=int, default=80, show_default=True)
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def catalog_list(
    ctx: click.Context,
    omics: str | None,
    stage: str | None,
    tool_type: str | None,
    wrapper: str | None,
    search: str | None,
    limit: int,
    as_json: bool,
) -> None:
    """列出工具目录。"""
    from .registry.loader import load_catalog, load_taxonomy

    settings = _settings(ctx)
    catalog_obj = load_catalog(settings, load_taxonomy(settings))
    tools = catalog_obj.list(
        omics=omics,
        stage=stage,
        tool_type=tool_type,
        wrapper_status=wrapper,
        search=search,
    )
    if as_json:
        click.echo(dump_json([tool.model_dump(by_alias=True, exclude_none=True) for tool in tools[:limit]]))
        return
    rows = [
        [
            tool.id,
            tool.name,
            tool.tool_type,
            ",".join(tool.omics),
            ",".join(tool.stages),
            tool.wrapper.status,
        ]
        for tool in tools[:limit]
    ]
    _print_table(["ID", "名称", "类型", "组学", "阶段", "封装"], rows)
    click.echo(f"\n显示 {min(limit, len(tools))} / {len(tools)} 条")


@catalog.command("show")
@click.argument("tool_id")
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def catalog_show(ctx: click.Context, tool_id: str, as_json: bool) -> None:
    """显示单个工具条目。"""
    from .registry.loader import load_catalog, load_taxonomy

    settings = _settings(ctx)
    catalog_obj = load_catalog(settings, load_taxonomy(settings))
    tool = catalog_obj.tools.get(tool_id)
    if tool is None:
        raise click.ClickException(f"unknown tool: {tool_id}")
    if as_json:
        click.echo(dump_json(tool.model_dump(by_alias=True, exclude_none=True)))
        return
    click.echo(f"{tool.name} ({tool.id})")
    click.echo(tool.summary)
    click.echo(f"omics: {', '.join(tool.omics)}")
    click.echo(f"stages: {', '.join(tool.stages)}")
    click.echo(f"type: {tool.tool_type} · language: {tool.language or '-'} · license: {tool.license or '-'}")
    click.echo(f"home: {tool.homepage or '-'}")
    click.echo(f"repo: {tool.repo or '-'}")
    click.echo(f"install: {tool.install.model_dump(exclude_none=True)}")
    click.echo(f"wrapper: {tool.wrapper.status}" + (f" → {tool.wrapper.spec}" if tool.wrapper.spec else ""))


@catalog.command("stats")
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def catalog_stats(ctx: click.Context, as_json: bool) -> None:
    """输出目录统计。"""
    from .registry.loader import load_catalog, load_taxonomy

    settings = _settings(ctx)
    stats = load_catalog(settings, load_taxonomy(settings)).stats()
    if as_json:
        click.echo(dump_json(stats))
        return
    click.echo(f"total: {stats['total']}")
    for key in ("by_type", "by_wrapper", "by_review", "by_omics", "by_stage"):
        click.echo(f"\n{key}:")
        for name, count in sorted(stats[key].items(), key=lambda item: (-item[1], item[0])):
            click.echo(f"  {name:28s} {count}")


@catalog.command("validate")
@click.pass_context
@guard
def catalog_validate(ctx: click.Context) -> None:
    """校验 taxonomy、目录和 spec 引用。"""
    from .registry.loader import validate_all

    result = validate_all(_settings(ctx))
    click.echo(
        f"OK: {result['stats']['total']} tools, {len(result['specs'])} specs, "
        f"{len(result['warnings'])} warning(s)"
    )
    for warning in result["warnings"]:
        click.echo(f"  ! {warning}")


@catalog.command("build")
@click.option("--out", type=click.Path(file_okay=False), default="docs", show_default=True)
@click.pass_context
@guard
def catalog_build(ctx: click.Context, out: str) -> None:
    """生成 CATALOG.md / TAXONOMY.md / catalog.json / catalog.html。"""
    from .docs_gen import build_docs

    path = build_docs(_settings(ctx), out)
    click.echo(f"docs written to {path.resolve()}")
    click.echo(f"  {path / 'CATALOG.md'}")
    click.echo(f"  {path / 'catalog.html'}")


@main.group()
def spec() -> None:
    """校验与预览统一封装 spec。"""


@spec.command("validate")
@click.argument("tool_id", required=False)
@click.option("--all", "validate_everything", is_flag=True, help="校验全部 spec 与目录引用")
@click.pass_context
@guard
def spec_validate(ctx: click.Context, tool_id: str | None, validate_everything: bool) -> None:
    """校验 spec 语法、模板引用和规则表达式。"""
    settings = _settings(ctx)
    if tool_id and not validate_everything:
        from .registry.loader import load_spec_file

        path = settings.specs_dir / f"{tool_id}.yaml"
        spec_obj = load_spec_file(path)
        issues = validate_rules(spec_obj)
        if issues:
            for issue in issues:
                click.echo(f"! {issue}")
            raise click.ClickException(f"{len(issues)} rule issue(s)")
        click.echo(f"OK {tool_id}: {len(spec_obj.metrics)} metrics, {len(spec_obj.interpretation.rules)} rules")
        return
    from .registry.loader import validate_all

    result = validate_all(settings)
    click.echo(f"OK: {len(result['specs'])} specs, {result['stats']['total']} catalog tools")
    for warning in result["warnings"]:
        click.echo(f"! {warning}")


@spec.command("render")
@click.argument("tool_id")
@click.option("-i", "--input", "inputs", multiple=True, help="NAME=VALUE")
@click.option("-p", "--param", "params", multiple=True, help="NAME=VALUE")
@click.option("--sample", default="sample", show_default=True)
@click.option("--outdir", default="./out", show_default=True)
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def spec_render(
    ctx: click.Context,
    tool_id: str,
    inputs: tuple[str, ...],
    params: tuple[str, ...],
    sample: str,
    outdir: str,
    as_json: bool,
) -> None:
    """渲染命令/脚本，不执行。"""
    spec_obj = _load_spec(_settings(ctx), tool_id)
    raw_inputs = _parse_inputs(spec_obj, inputs)
    raw_params = _pairs(params, "param")
    resolved_inputs = coerce_inputs(spec_obj, raw_inputs, check_exists=False)
    resolved_params = coerce_params(spec_obj, raw_params)

    def posix_path(value: Any) -> Any:
        if isinstance(value, list):
            return [posix_path(item) for item in value]
        return str(value).replace("\\", "/") if value is not None else None

    resolved_inputs = {key: posix_path(value) for key, value in resolved_inputs.items()}
    outdir_path = posix_path(Path(outdir).resolve())
    workdir = f"{outdir_path}/_work"
    ctx_render = make_context(
        spec_obj,
        resolved_inputs,
        resolved_params,
        outdir=outdir_path,
        workdir=workdir,
        sample=sample,
        run_id="preview",
        script_lang=spec_obj.execution.script_lang,
    )
    rendered = render_execution(spec_obj, ctx_render)
    if as_json:
        click.echo(
            dump_json(
                {
                    "tool": spec_obj.id,
                    "command": rendered.command,
                    "script": rendered.script_text,
                    "shell_script": rendered.shell_script,
                    "outputs": ctx_render.outputs,
                }
            )
        )
        return
    click.echo(f"# {spec_obj.name} ({spec_obj.id})")
    click.echo(rendered.command)
    if rendered.script_text:
        click.echo("\n# script:\n" + rendered.script_text)


@main.command("run")
@click.argument("tool_id")
@click.option("-i", "--input", "inputs", multiple=True, help="NAME=VALUE；files 类型用逗号分隔")
@click.option("-p", "--param", "params", multiple=True, help="NAME=VALUE")
@click.option("--sample", default=None)
@click.option("--run-id", default=None)
@click.option("--backend", default=None, help="local/ssh/slurm/mock")
@click.option("--outdir", type=click.Path(file_okay=False), default=None, help="运行结果根目录")
@click.option("--dry-run", is_flag=True, help="只渲染命令与 manifest，不执行")
@click.option("--checksum", is_flag=True, help="为输入文件计算 sha256")
@click.option("--llm", is_flag=True, help="调用 DeepSeek 生成辅助解读")
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def run_command(
    ctx: click.Context,
    tool_id: str,
    inputs: tuple[str, ...],
    params: tuple[str, ...],
    sample: str | None,
    run_id: str | None,
    backend: str | None,
    outdir: str | None,
    dry_run: bool,
    checksum: bool,
    llm: bool,
    as_json: bool,
) -> None:
    """按统一 spec 运行一个工具并生成解读报告。"""
    from .runner import Runner

    settings = _settings(ctx)
    spec_obj = _load_spec(settings, tool_id)
    raw_inputs = _parse_inputs(spec_obj, inputs)
    raw_params = _pairs(params, "param")
    result = Runner(settings).run(
        spec_obj,
        inputs=raw_inputs,
        params=raw_params,
        backend_name=backend,
        outdir_root=outdir,
        sample=sample,
        run_id=run_id,
        dry_run=dry_run,
        checksum=checksum,
        llm=llm,
    )
    if as_json:
        click.echo(dump_json(result.manifest))
    else:
        manifest = result.manifest
        click.echo(f"run:    {result.run_id}")
        click.echo(f"status: {manifest['status']} · grade: {manifest.get('grade') or '-'} · backend: {manifest['backend']}")
        click.echo(f"dir:    {result.run_dir}")
        if dry_run:
            click.echo(f"command:\n{manifest['command']}")
            for warning in manifest.get("warnings") or []:
                click.echo(f"warning: {warning}")
        else:
            metrics = manifest.get("metrics") or []
            if metrics:
                click.echo("metrics:")
                for item in metrics:
                    suffix = f"  ({item['error']})" if item.get("error") else ""
                    click.echo(f"  {item['label']}: {item['display']}{suffix}")
            triggered = (manifest.get("rules") or {}).get("triggered") or []
            if triggered:
                click.echo("rules:")
                for item in triggered:
                    click.echo(f"  [{item['level']}] {item['title']}: {item['message']}")
            if result.report_md:
                click.echo(f"report: {result.report_md}")
                click.echo(f"html:   {result.report_html}")
        if manifest.get("llm_error"):
            click.echo(f"llm:    {manifest['llm_error']}")
    if result.status == "failed":
        raise SystemExit(1)


@main.command("report")
@click.argument("run_id")
@click.option("--llm", is_flag=True, help="调用 DeepSeek 重新生成辅助解读")
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def report_command(ctx: click.Context, run_id: str, llm: bool, as_json: bool) -> None:
    """从已有 run manifest 重新生成报告。"""
    from .runner import rebuild_report

    settings = _settings(ctx)
    run_dir = _find_run(settings, run_id)
    md_path, html_path, manifest = rebuild_report(settings, run_dir, llm=llm)
    if as_json:
        click.echo(dump_json(manifest))
        return
    click.echo(f"run:    {manifest['run_id']}")
    click.echo(f"grade:  {manifest.get('grade')}")
    click.echo(f"report: {md_path}")
    click.echo(f"html:   {html_path}")
    if manifest.get("llm_error"):
        click.echo(f"llm:    {manifest['llm_error']}")


@main.group()
def runs() -> None:
    """查看历史运行。"""


@runs.command("list")
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def runs_list(ctx: click.Context, as_json: bool) -> None:
    """列出历史运行。"""
    from .runner import list_runs

    settings = _settings(ctx)
    items = list_runs(settings)
    if as_json:
        click.echo(dump_json(items))
        return
    rows = [
        [
            item.get("run_id"),
            (item.get("tool") or {}).get("id"),
            item.get("status"),
            item.get("grade") or "-",
            item.get("sample"),
            item.get("started_at"),
            f"{item.get('duration_sec') or 0:.1f}s",
        ]
        for item in items
    ]
    _print_table(["Run ID", "工具", "状态", "质控", "样本", "开始", "耗时"], rows)


@runs.command("show")
@click.argument("run_id")
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def runs_show(ctx: click.Context, run_id: str, as_json: bool) -> None:
    """显示一次运行的 manifest。"""
    settings = _settings(ctx)
    run_dir = _find_run(settings, run_id)
    manifest = load_json(run_dir / "run.json")
    if as_json:
        click.echo(dump_json(manifest))
        return
    click.echo(f"run:    {manifest['run_id']}")
    click.echo(f"tool:   {manifest['tool']['name']} ({manifest['tool']['id']})")
    click.echo(f"status: {manifest['status']} · grade: {manifest.get('grade') or '-'}")
    click.echo(f"dir:    {run_dir}")
    click.echo(f"command:\n{manifest.get('command')}")
    click.echo(f"report: {(manifest.get('reports') or {}).get('markdown', '-')}")


@main.group()
def survey() -> None:
    """DeepSeek 驱动的工具调研管线。"""


def _survey_options(options: dict[str, Any]):
    from .survey.pipeline import SurveyOptions

    return SurveyOptions(**options)


@survey.command("plan")
@click.option("--domains", default=None, help="逗号分隔的领域 id")
@click.option("--limit", type=int, default=20, show_default=True)
@click.option("--no-verify", is_flag=True)
@click.option("--no-enrich", is_flag=True)
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def survey_plan(
    ctx: click.Context,
    domains: str | None,
    limit: int,
    no_verify: bool,
    no_enrich: bool,
    as_json: bool,
) -> None:
    """估算调研调用数与 token。"""
    from .survey.pipeline import plan_survey

    settings = _settings(ctx)
    options = _survey_options(
        {
            "domains": domains.split(",") if domains else None,
            "limit": limit,
            "verify": not no_verify,
            "enrich": not no_enrich,
        }
    )
    plan = plan_survey(settings, options)
    if as_json:
        click.echo(dump_json(plan))
        return
    click.echo(f"domains: {len(plan['domains'])}")
    click.echo(f"expected candidates: {plan['expected_candidates']}")
    click.echo(f"calls: {plan['calls']}")
    click.echo(f"models: {plan['models']}")
    click.echo(f"rough token estimate: {plan['rough_token_estimate']}")
    click.echo(plan["note"])


@survey.command("run")
@click.option("--domains", default=None, help="逗号分隔的领域 id")
@click.option("--limit", type=int, default=20, show_default=True)
@click.option("--no-verify", is_flag=True)
@click.option("--no-enrich", is_flag=True)
@click.option("--offline", is_flag=True, help="不调用 API，从人工目录生成基线")
@click.option("--dry-run", is_flag=True, help="只生成 plan")
@click.option("--concurrency", type=int, default=4, show_default=True)
@click.option("--no-cache", is_flag=True)
@click.option("--max-tools", type=int, default=None)
@click.option("--out", type=click.Path(file_okay=False), default=None)
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def survey_run(
    ctx: click.Context,
    domains: str | None,
    limit: int,
    no_verify: bool,
    no_enrich: bool,
    offline: bool,
    dry_run: bool,
    concurrency: int,
    no_cache: bool,
    max_tools: int | None,
    out: str | None,
    as_json: bool,
) -> None:
    """运行调研管线，结果写入 survey/out。"""
    from .survey.pipeline import run_survey

    settings = _settings(ctx)
    options = _survey_options(
        {
            "domains": domains.split(",") if domains else None,
            "limit": limit,
            "verify": not no_verify,
            "enrich": not no_enrich,
            "offline": offline,
            "dry_run": dry_run,
            "concurrency": concurrency,
            "use_cache": not no_cache,
            "max_tools": max_tools,
            "out_dir": Path(out) if out else None,
        }
    )
    result = run_survey(settings, options)
    if as_json:
        click.echo(
            dump_json(
                {
                    "out_dir": str(result.out_dir),
                    "count": len(result.candidates),
                    "usage": result.usage,
                    "plan": result.plan,
                    "warnings": result.warnings,
                    "report": str(result.report_path) if result.report_path else None,
                }
            )
        )
        return
    click.echo(f"mode:    {'dry-run' if dry_run else ('offline' if offline else 'deepseek')}")
    click.echo(f"out:     {result.out_dir}")
    click.echo(f"count:   {len(result.candidates)}")
    if result.plan:
        click.echo(f"plan:    {result.plan['calls']}")
    if result.usage:
        click.echo(f"usage:   {result.usage}")
    if result.report_path:
        click.echo(f"report:  {result.report_path}")
    if result.catalog_path:
        click.echo(f"draft:   {result.catalog_path}")
    for warning in result.warnings[:10]:
        click.echo(f"! {warning}")


@survey.command("status")
@click.option("--out", type=click.Path(file_okay=False), default="survey/out")
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def survey_status(ctx: click.Context, out: str, as_json: bool) -> None:
    """查看最近一次调研结果。"""
    path = Path(out) / "candidates.json"
    if not path.is_file():
        raise click.ClickException(f"no survey output: {path}")
    data = load_json(path)
    if as_json:
        click.echo(dump_json(data))
        return
    click.echo(f"generated: {data.get('generated_at')}")
    click.echo(f"mode:      {data.get('mode')}")
    click.echo(f"domains:   {', '.join(data.get('domains') or [])}")
    click.echo(f"count:     {data.get('count')}")
    click.echo(f"usage:     {data.get('usage')}")


@survey.command("promote")
@click.option("--draft", type=click.Path(exists=True, dir_okay=False), default="survey/out/catalog_draft.yaml", show_default=True)
@click.option("--ids", default=None, help="逗号分隔的工具 id；默认全部")
@click.option("--target-name", default="llm_survey.yaml", show_default=True)
@click.option("--yes", is_flag=True, help="跳过确认")
@click.pass_context
@guard
def survey_promote(ctx: click.Context, draft: str, ids: str | None, target_name: str, yes: bool) -> None:
    """将调研草案合并到正式 catalog。"""
    from .survey.pipeline import promote_candidates

    settings = _settings(ctx)
    if not yes:
        click.confirm(f"将 {draft} 合并到 {settings.catalog_dir / target_name}，继续？", abort=True)
    target = promote_candidates(
        settings,
        draft_path=Path(draft),
        ids=ids.split(",") if ids else None,
        target_name=target_name,
    )
    click.echo(f"promoted to {target}")


@main.group()
def backend() -> None:
    """执行后端检查。"""


@backend.command("check")
@click.argument("name", required=False)
@click.pass_context
@guard
def backend_check(ctx: click.Context, name: str | None) -> None:
    """检查 local/ssh/slurm/mock 后端可用性。"""
    from .runtime import make_backend

    settings = _settings(ctx)
    backend_name = name or settings.backends.default
    backend_obj = make_backend(backend_name, settings)
    if backend_name == "local":
        bash = backend_obj._bash()
        click.echo(f"local OK: {bash}")
    elif backend_name == "mock":
        click.echo("mock OK")
    elif backend_name in ("ssh", "slurm"):
        transport = backend_obj.transport
        click.echo(f"connecting {settings.backends.ssh.host or settings.backends.slurm.host} ...")
        transport._run("echo ok")
        click.echo("ssh OK")
        if backend_name == "slurm":
            out = transport._run("sinfo -h | head -n 1").stdout.strip()
            click.echo(f"slurm: {out or 'sinfo returned no rows'}")
    else:
        raise click.ClickException(f"unknown backend: {backend_name}")


@main.command()
@click.option("--outdir", type=click.Path(file_okay=False), default=None)
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def demo(ctx: click.Context, outdir: str | None, as_json: bool) -> None:
    """运行内置 mock 工具，验证完整链路。"""
    from .runner import Runner

    settings = _settings(ctx)
    spec_obj = _load_spec(settings, "demo_qc")
    demo_dir = (Path(outdir) if outdir else settings.runs_dir / "_demo_input").expanduser()
    demo_dir.mkdir(parents=True, exist_ok=True)
    reads = demo_dir / "demo.fastq"
    reads.write_text("@read1\nACGTACGTACGT\n+\nIIIIIIIIIIII\n", encoding="utf-8")
    result = Runner(settings).run(
        spec_obj,
        inputs={"reads": str(reads)},
        params={},
        backend_name="mock",
        outdir_root=outdir,
        sample="demo",
    )
    if as_json:
        click.echo(dump_json(result.manifest))
        return
    click.echo(f"demo run: {result.run_id}")
    click.echo(f"status:   {result.status} · grade: {result.manifest.get('grade')}")
    for metric in result.manifest.get("metrics", []):
        click.echo(f"  {metric['label']}: {metric['display']}")
    for rule in (result.manifest.get("rules") or {}).get("triggered", []):
        click.echo(f"  [{rule['level']}] {rule['title']}")
    click.echo(f"report:   {result.report_md}")
    click.echo(f"html:     {result.report_html}")


@main.group()
def portal() -> None:
    """静态门户生成与发布。"""


@portal.command("build")
@click.option("--out", type=click.Path(file_okay=False), default="site", show_default=True)
@click.option("--site-name", default=None)
@click.option("--repo-url", default=None)
@click.option("--base-url", default=None)
@click.option("--config", "config_path", type=click.Path(dir_okay=False), default="portal.yaml")
@click.pass_context
@guard
def portal_build(
    ctx: click.Context,
    out: str,
    site_name: str | None,
    repo_url: str | None,
    base_url: str | None,
    config_path: str,
) -> None:
    """生成多页门户：首页、目录、工具详情、矩阵、文档、API。"""
    from .portal.build import build_portal, load_portal_config

    settings = _settings(ctx)
    config = load_portal_config(config_path)
    if site_name:
        config.site_name = site_name
    if repo_url:
        config.repo_url = repo_url
    if base_url:
        config.base_url = base_url
    path = build_portal(settings, out, config)
    click.echo(f"portal written to {path.resolve()}")
    click.echo(f"  {path / 'index.html'}")
    click.echo(f"  {path / 'catalog' / 'index.html'}")
    click.echo(f"  {path / 'api' / 'tools.json'}")


@main.group()
def data() -> None:
    """真实公开练习数据。"""


@data.command("list")
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def data_list(ctx: click.Context, as_json: bool) -> None:
    """列出可用数据集。"""
    from .datasets.manager import load_datasets

    datasets = load_datasets(_settings(ctx))
    if as_json:
        click.echo(dump_json({key: item.model_dump() for key, item in datasets.items()}))
        return
    rows = [
        [
            item.id,
            item.format,
            ",".join(item.omics),
            f"{len(item.files)} files",
            f"{item.total_size / 1024 / 1024:.1f} MB",
            item.source.accession or "-",
        ]
        for item in sorted(datasets.values(), key=lambda x: x.id)
    ]
    _print_table(["ID", "格式", "组学", "文件", "大小", "来源"], rows)


@data.command("show")
@click.argument("dataset_id")
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def data_show(ctx: click.Context, dataset_id: str, as_json: bool) -> None:
    """查看数据集详情。"""
    from .datasets.manager import load_datasets

    datasets = load_datasets(_settings(ctx))
    item = datasets.get(dataset_id)
    if item is None:
        raise click.ClickException(f"unknown dataset: {dataset_id}")
    if as_json:
        click.echo(dump_json(item.model_dump()))
        return
    click.echo(f"{item.title} ({item.id})")
    click.echo(item.description)
    click.echo(f"format: {item.format} · omics: {', '.join(item.omics)}")
    click.echo(f"source: {item.source.provenance}")
    click.echo(f"license: {item.source.license}")
    click.echo(f"accession: {item.source.accession or '-'}")
    click.echo(f"files: {len(item.files)} · {item.total_size:,} bytes")
    for file in item.files:
        click.echo(f"  - {file.name}  {file.size_bytes:,} B  sha256:{file.sha256[:12]}…  unpack={file.unpack}")


@data.command("fetch")
@click.argument("dataset_id")
@click.option("--dest", type=click.Path(file_okay=False), default=None)
@click.option("--force", is_flag=True)
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def data_fetch(ctx: click.Context, dataset_id: str, dest: str | None, force: bool, as_json: bool) -> None:
    """下载并校验真实数据。"""
    from .datasets.manager import DatasetManager

    manager = DatasetManager(_settings(ctx))
    result = manager.fetch(dataset_id, force=force, dest=Path(dest) if dest else None)
    if as_json:
        click.echo(
            dump_json(
                {
                    "dataset": result.dataset.id,
                    "root": str(result.root),
                    "files": [file.__dict__ for file in result.files],
                    "unpacked": result.unpacked,
                }
            )
        )
        return
    click.echo(f"dataset: {result.dataset.id}")
    click.echo(f"root:    {result.root}")
    for file in result.files:
        click.echo(f"  {file.status:10s} {file.name} ({file.size:,} B)")
    for item in result.unpacked:
        click.echo(f"  unpacked   {item}")


@main.group()
def practice() -> None:
    """真实数据练习包。"""


@practice.command("list")
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def practice_list(ctx: click.Context, as_json: bool) -> None:
    """列出工具练习包。"""
    from .datasets.manager import load_practices

    practices = load_practices(_settings(ctx))
    if as_json:
        click.echo(dump_json({key: item.model_dump() for key, item in practices.items()}))
        return
    rows = [
        [
            item.tool,
            item.dataset,
            item.runtime,
            ",".join(item.cloud_targets) or "local-only",
            ", ".join(item.expect.metrics.keys()) or "-",
            item.title,
        ]
        for item in sorted(practices.values(), key=lambda x: x.tool)
    ]
    _print_table(["工具", "数据集", "耗时", "云端", "预期指标", "练习"], rows)


@practice.command("notebooks")
@click.option("--out", type=click.Path(file_okay=False), default="practice/notebooks", show_default=True)
@click.option("--tool", "tool_id", default=None, help="只生成一个工具")
@click.pass_context
@guard
def practice_notebooks(ctx: click.Context, out: str, tool_id: str | None) -> None:
    """生成 Colab/Binder notebook（云端 Linux，不占本地资源）。"""
    from .notebooks.generator import generate_notebooks

    written = generate_notebooks(_settings(ctx), out, tool_id=tool_id)
    click.echo(f"notebooks written: {len(written)}")
    for path in written:
        click.echo(f"  {path}")


@practice.command("coverage")
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def practice_coverage(ctx: click.Context, as_json: bool) -> None:
    """列出有/缺少真实练习包的可运行工具。"""
    from .datasets.manager import load_practices
    from .registry.loader import load_catalog, load_specs, load_taxonomy

    settings = _settings(ctx)
    catalog_obj = load_catalog(settings, load_taxonomy(settings))
    specs = load_specs(settings, catalog_obj)
    practices = load_practices(settings)
    real_specs = set(specs) - {"demo_qc"}
    covered = sorted(real_specs & set(practices))
    missing = sorted(real_specs - set(practices))
    payload = {
        "runnable": len(real_specs),
        "with_practice": covered,
        "missing_practice": missing,
        "coverage": round(len(covered) / len(real_specs), 4) if real_specs else 0,
    }
    if as_json:
        click.echo(dump_json(payload))
        return
    click.echo(f"runnable: {len(real_specs)} · practice: {len(covered)} · missing: {len(missing)}")
    click.echo("covered: " + ", ".join(covered))
    click.echo("missing: " + ", ".join(missing))


@practice.command("show")
@click.argument("tool_id")
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def practice_show(ctx: click.Context, tool_id: str, as_json: bool) -> None:
    """查看一个工具的练习包。"""
    from .datasets.manager import load_practices

    practices = load_practices(_settings(ctx))
    item = practices.get(tool_id)
    if item is None:
        raise click.ClickException(f"no practice kit for {tool_id}")
    if as_json:
        click.echo(dump_json(item.model_dump()))
        return
    click.echo(f"{item.title} ({item.tool})")
    click.echo(item.description)
    click.echo(f"dataset: {item.dataset} · runtime: {item.runtime}")
    click.echo(f"cloud:   {', '.join(item.cloud_targets) or 'local/HPC only'}")
    for slot in item.inputs:
        dataset_id = slot.dataset or item.dataset
        click.echo(f"  input {slot.name}: [{dataset_id}] {slot.path} ({slot.type})")
    for key, value in item.params.items():
        click.echo(f"  param {key}: {value}")
    for key, expression in item.expect.metrics.items():
        click.echo(f"  expect {key}: {expression}")
    if item.steps:
        click.echo("steps:")
        for index, step in enumerate(item.steps, 1):
            click.echo(f"  {index}. {step.title}: {step.text}")


@practice.command("prepare")
@click.argument("tool_id")
@click.option("--out", type=click.Path(file_okay=False), default=None)
@click.option("--force", is_flag=True)
@click.option("--no-fetch", is_flag=True)
@click.pass_context
@guard
def practice_prepare(
    ctx: click.Context,
    tool_id: str,
    out: str | None,
    force: bool,
    no_fetch: bool,
) -> None:
    """下载数据并生成练习 workspace。"""
    from .datasets.manager import DatasetManager

    workspace = DatasetManager(_settings(ctx)).prepare(
        tool_id,
        out_dir=Path(out) if out else None,
        force=force,
        fetch=not no_fetch,
    )
    click.echo(f"workspace: {workspace.path}")
    click.echo(f"dataset:   {workspace.dataset}")
    click.echo(f"readme:    {workspace.readme}")
    click.echo(f"run.sh:    {workspace.run_script}")
    click.echo(f"command:   {workspace.command}")


@practice.command("run")
@click.argument("tool_id")
@click.option("--out", type=click.Path(file_okay=False), default=None)
@click.option("--force", is_flag=True)
@click.option("--dry-run", is_flag=True)
@click.option("--no-fetch", is_flag=True)
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def practice_run(
    ctx: click.Context,
    tool_id: str,
    out: str | None,
    force: bool,
    dry_run: bool,
    no_fetch: bool,
    as_json: bool,
) -> None:
    """真实数据运行一个工具并检查预期指标。"""
    from .datasets.manager import DatasetManager

    result = DatasetManager(_settings(ctx)).run(
        tool_id,
        out_dir=Path(out) if out else None,
        force=force,
        dry_run=dry_run,
        fetch=not no_fetch,
    )
    manifest = result.run_result.manifest
    if as_json:
        click.echo(
            dump_json(
                {
                    "tool": tool_id,
                    "dataset": result.workspace.dataset,
                    "workspace": str(result.workspace.path),
                    "status": result.run_result.status,
                    "passed": result.passed,
                    "checks": result.checks,
                    "run": manifest,
                }
            )
        )
    else:
        click.echo(f"practice: {tool_id} on {result.workspace.dataset}")
        click.echo(f"workspace: {result.workspace.path}")
        click.echo(f"status:    {result.run_result.status} · checks: {'PASS' if result.passed else 'FAIL'}")
        for check in result.checks:
            click.echo(f"  {'OK' if check['ok'] else 'FAIL'} {check['check']}: {check['detail']}")
        for warning in manifest.get("warnings") or []:
            click.echo(f"  WARN {warning}")
        if result.run_result.report_md:
            click.echo(f"report:    {result.run_result.report_md}")
    if not result.passed:
        raise SystemExit(1)


@practice.command("publish")
@click.argument("tool_id")
@click.option("--run", "run_dir", type=click.Path(file_okay=False), default=None, help="指定已完成的 run 目录")
@click.option("--out", type=click.Path(file_okay=False), default=None, help="输出目录（默认 data/reports/<tool>）")
@click.option("--tool-url", default=None, help="工具二进制的官方下载地址")
@click.option("--tool-sha256", default=None, help="工具二进制 sha256")
@click.option("--tool-size", type=int, default=None, help="工具二进制大小（字节）")
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
@guard
def practice_publish(
    ctx: click.Context,
    tool_id: str,
    run_dir: str | None,
    out: str | None,
    tool_url: str | None,
    tool_sha256: str | None,
    tool_size: int | None,
    as_json: bool,
) -> None:
    """把真实练习运行的报告脱敏后发布到 data/reports/<tool>。"""
    from .reports import publish_practice_report

    settings = _settings(ctx)
    dest = publish_practice_report(
        settings,
        tool_id,
        run_dir=Path(run_dir) if run_dir else None,
        out_dir=Path(out) if out else None,
        tool_url=tool_url,
        tool_sha256=tool_sha256,
        tool_size_bytes=tool_size,
    )
    if as_json:
        click.echo(dump_json({"tool": tool_id, "output": str(dest)}))
    else:
        click.echo(f"published: {tool_id} → {dest}")
        click.echo("  report.md · report.html · run.json · manifest.json（已脱敏）")


@main.group()
def docs() -> None:
    """文档生成。"""


@docs.command("build")
@click.option("--out", type=click.Path(file_okay=False), default="docs", show_default=True)
@click.pass_context
@guard
def docs_build(ctx: click.Context, out: str) -> None:
    """生成目录、分类与 HTML 仪表盘。"""
    from .docs_gen import build_docs

    path = build_docs(_settings(ctx), out)
    click.echo(f"docs written to {path.resolve()}")


@main.group()
def package() -> None:
    """轻量级打包。"""


@package.command("build")
@click.option("--out", type=click.Path(file_okay=False), default="dist", show_default=True)
@click.pass_context
@guard
def package_build(ctx: click.Context, out: str) -> None:
    """构建 wheel（不包含运行时依赖）。"""
    project_root = Path.cwd()
    while project_root != project_root.parent and not (project_root / "pyproject.toml").is_file():
        project_root = project_root.parent
    if not (project_root / "pyproject.toml").is_file():
        raise click.ClickException("pyproject.toml not found; run from the project directory")
    target = Path(out)
    target.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, "-m", "pip", "wheel", str(project_root), "--no-deps", "-w", str(target)]
    click.echo("+ " + " ".join(command))
    proc = subprocess.run(command, cwd=str(project_root))
    if proc.returncode != 0:
        raise click.ClickException(f"wheel build failed with exit code {proc.returncode}")
    wheels = sorted(target.glob("biotools_hub-*.whl"))
    if wheels:
        click.echo(f"wheel: {wheels[-1]}")


if __name__ == "__main__":
    main()
