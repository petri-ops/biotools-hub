"""Generate catalog documentation, JSON index and a static HTML dashboard."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .core.config import Settings
from .core.util import atomic_write, dump_json, load_yaml
from .registry.loader import load_catalog, load_specs, load_taxonomy


def _tool_dict(tool: Any) -> dict[str, Any]:
    return tool.model_dump(by_alias=True, exclude_none=True)


def _html_dashboard(catalog: Any, specs: dict[str, Any], stats: dict[str, Any]) -> str:
    tools = [_tool_dict(tool) for tool in catalog.tools.values()]
    data = json.dumps(tools, ensure_ascii=False)
    omics = [
        {"id": item.id, "label": item.label}
        for item in sorted(catalog.taxonomy.omics, key=lambda x: x.order)
    ]
    stages = [
        {"id": item.id, "label": item.label}
        for item in sorted(catalog.taxonomy.stages, key=lambda x: x.order)
    ]
    type_options = sorted({tool["type"] for tool in tools})
    wrapper_options = sorted({tool["wrapper"]["status"] for tool in tools})
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>biotools-hub 工具全景目录</title>
<style>
  :root {{ --bg:#f4f7fb; --card:#fff; --ink:#17212b; --muted:#667085; --line:#e3e9f1; --accent:#1565c0; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink); font-family:-apple-system,"Segoe UI","Microsoft YaHei",sans-serif; }}
  .wrap {{ max-width:1500px; margin:0 auto; padding:28px 22px 60px; }}
  header {{ background:linear-gradient(135deg,#0d2b4e,#1565c0); color:#fff; border-radius:16px; padding:26px 30px; }}
  header h1 {{ margin:0 0 6px; font-size:28px; }}
  header p {{ margin:0; color:#d6e4f7; }}
  .stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:12px; margin:18px 0; }}
  .stat {{ background:var(--card); border:1px solid var(--line); border-radius:12px; padding:14px 16px; }}
  .stat .k {{ color:var(--muted); font-size:12px; }}
  .stat .v {{ font-size:23px; font-weight:700; margin-top:3px; }}
  .controls {{ display:flex; flex-wrap:wrap; gap:10px; margin:16px 0; }}
  input, select {{ padding:9px 11px; border:1px solid var(--line); border-radius:9px; background:#fff; font-size:13px; }}
  input[type=search] {{ min-width:260px; flex:1; }}
  .tablewrap {{ background:var(--card); border:1px solid var(--line); border-radius:14px; overflow:auto; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th {{ position:sticky; top:0; background:#fafbfc; text-align:left; color:var(--muted); font-weight:600; padding:10px 12px; border-bottom:1px solid var(--line); white-space:nowrap; }}
  td {{ padding:9px 12px; border-bottom:1px solid var(--line); vertical-align:top; }}
  tr:hover td {{ background:#f8fbff; }}
  code {{ background:#eef2f7; padding:1px 5px; border-radius:4px; }}
  .tag {{ display:inline-block; background:#eef2f7; color:#344054; border-radius:999px; padding:1px 8px; margin:1px 3px 1px 0; font-size:11.5px; white-space:nowrap; }}
  .tag.run {{ background:#e7f6ec; color:#1b7f4b; }}
  .tag.cat {{ background:#f2f4f7; color:#667085; }}
  a {{ color:var(--accent); text-decoration:none; }}
  .muted {{ color:var(--muted); }}
  .count {{ color:var(--muted); font-size:12px; margin:8px 2px; }}
  footer {{ color:var(--muted); font-size:12px; margin-top:22px; }}
</style>
</head>
<body>
<div class="wrap">
<header>
  <h1>biotools-hub 工具全景目录</h1>
  <p>统一封装规范 · 本地/SSH/SLURM 执行 · 指标提取与结果解读报告</p>
</header>
<div class="stats">
  <div class="stat"><div class="k">工具条目</div><div class="v">{stats['total']}</div></div>
  <div class="stat"><div class="k">可运行封装</div><div class="v">{stats['by_wrapper'].get('runnable', 0)}</div></div>
  <div class="stat"><div class="k">组学维度</div><div class="v">{len(catalog.taxonomy.omics)}</div></div>
  <div class="stat"><div class="k">分析阶段</div><div class="v">{len(catalog.taxonomy.stages)}</div></div>
</div>
<div class="controls">
  <input id="q" type="search" placeholder="搜索工具名、ID、用途、标签…">
  <select id="omics"><option value="">全部组学</option></select>
  <select id="stage"><option value="">全部阶段</option></select>
  <select id="type"><option value="">全部类型</option></select>
  <select id="wrapper"><option value="">全部封装状态</option></select>
</div>
<div class="count" id="count"></div>
<div class="tablewrap">
<table>
  <thead><tr><th>工具</th><th>用途</th><th>组学</th><th>阶段</th><th>类型</th><th>封装</th><th>主页</th></tr></thead>
  <tbody id="rows"></tbody>
</table>
</div>
<footer>由 <code>biotools docs build</code> 生成。目录是调研与封装入口，不替代工具官方文档。</footer>
</div>
<script>
const DATA = {data};
const OMICS = {json.dumps(omics, ensure_ascii=False)};
const STAGES = {json.dumps(stages, ensure_ascii=False)};
const TYPE_OPTIONS = {json.dumps(type_options, ensure_ascii=False)};
const WRAPPER_OPTIONS = {json.dumps(wrapper_options, ensure_ascii=False)};
const omicsLabel = Object.fromEntries(OMICS.map(x => [x.id, x.label]));
const stageLabel = Object.fromEntries(STAGES.map(x => [x.id, x.label]));
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;","\\"":"&quot;","'":"&#39;"}}[c]));
function fillSelect(id, items) {{
  const el = document.getElementById(id);
  items.forEach(x => {{
    const opt = document.createElement("option");
    opt.value = typeof x === "string" ? x : x.id;
    opt.textContent = typeof x === "string" ? x : x.label;
    el.appendChild(opt);
  }});
}}
fillSelect("omics", OMICS); fillSelect("stage", STAGES); fillSelect("type", TYPE_OPTIONS); fillSelect("wrapper", WRAPPER_OPTIONS);
const q = document.getElementById("q");
function render() {{
  const needle = q.value.trim().toLowerCase();
  const omics = document.getElementById("omics").value;
  const stage = document.getElementById("stage").value;
  const type = document.getElementById("type").value;
  const wrapper = document.getElementById("wrapper").value;
  const rows = DATA.filter(t => {{
    const text = [t.id, t.name, t.summary, ...(t.aliases||[]), ...(t.tags||[]), ...(t.omics||[]), ...(t.stages||[])].join(" ").toLowerCase();
    if (needle && !text.includes(needle)) return false;
    if (omics && !(t.omics||[]).includes(omics)) return false;
    if (stage && !(t.stages||[]).includes(stage)) return false;
    if (type && t.type !== type) return false;
    if (wrapper && t.wrapper.status !== wrapper) return false;
    return true;
  }}).sort((a,b) => a.name.localeCompare(b.name));
  document.getElementById("count").textContent = `显示 ${{rows.length}} / ${{DATA.length}} 个工具`;
  document.getElementById("rows").innerHTML = rows.map(t => `
    <tr>
      <td><strong>${{esc(t.name)}}</strong><br><code>${{esc(t.id)}}</code></td>
      <td>${{esc(t.summary)}}</td>
      <td>${{(t.omics||[]).map(x => `<span class="tag">${{esc(omicsLabel[x]||x)}}</span>`).join("")}}</td>
      <td>${{(t.stages||[]).map(x => `<span class="tag">${{esc(stageLabel[x]||x)}}</span>`).join("")}}</td>
      <td>${{esc(t.type)}}</td>
      <td><span class="tag ${{t.wrapper.status === "runnable" ? "run" : "cat"}}">${{esc(t.wrapper.status)}}</span></td>
      <td>${{t.home ? `<a href="${{esc(t.home)}}" target="_blank" rel="noopener">打开</a>` : (t.repo ? `<a href="${{esc(t.repo)}}" target="_blank" rel="noopener">仓库</a>` : '<span class="muted">-</span>')}}</td>
    </tr>`).join("");
}}
["q","omics","stage","type","wrapper"].forEach(id => document.getElementById(id).addEventListener("input", render));
render();
</script>
</body>
</html>"""


def build_docs(settings: Settings, out_dir: str | Path = "docs") -> Path:
    taxonomy = load_taxonomy(settings)
    catalog = load_catalog(settings, taxonomy)
    specs = load_specs(settings, catalog)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    stats = catalog.stats()

    atomic_write(
        out / "catalog.json",
        dump_json(
            {
                "schema_version": "1.0",
                "stats": stats,
                "taxonomy": taxonomy.model_dump(),
                "tools": [_tool_dict(tool) for tool in catalog.tools.values()],
                "runnable_specs": {
                    spec_id: {
                        "metrics": len(spec.metrics),
                        "rules": len(spec.interpretation.rules),
                        "mode": spec.execution.mode,
                    }
                    for spec_id, spec in sorted(specs.items())
                },
            }
        ),
    )

    matrix = catalog.coverage_matrix()
    matrix_lines = ["omics\t" + "\t".join(stage.id for stage in taxonomy.stages)]
    for omics in taxonomy.omics:
        matrix_lines.append(
            omics.id + "\t" + "\t".join(str(matrix[omics.id][stage.id]) for stage in taxonomy.stages)
        )
    atomic_write(out / "catalog_matrix.tsv", "\n".join(matrix_lines) + "\n")

    lines = [
        "# 生信工具全景目录",
        "",
        f"共 **{stats['total']}** 个工具条目，覆盖 **{len(taxonomy.omics)}** 个组学维度、"
        f"**{len(taxonomy.stages)}** 个分析阶段；其中 **{stats['by_wrapper'].get('runnable', 0)}** 个"
        "带有可运行的标准封装。",
        "",
        "> 本目录是调研与封装入口，不替代工具官方文档。`wrapper=runnable` 表示存在"
        " `registry/specs/<id>.yaml`，可在本地/SSH/SLURM 后端执行并生成解读报告。",
        "",
        "## 统计",
        "",
        "| 维度 | 数量 |",
        "|---|---|",
        f"| 工具总数 | {stats['total']} |",
        f"| 可运行封装 | {stats['by_wrapper'].get('runnable', 0)} |",
        f"| CLI / Library / Workflow / Web / Resource | "
        f"{stats['by_type'].get('cli', 0)} / {stats['by_type'].get('library', 0)} / "
        f"{stats['by_type'].get('workflow', 0)} / {stats['by_type'].get('web', 0)} / "
        f"{stats['by_type'].get('resource', 0)} |",
        "",
        "## 组学覆盖概览",
        "",
        "| 组学 | 工具数 | 覆盖阶段数 | 主要阶段 |",
        "|---|---|---|---|",
    ]
    for omics in taxonomy.omics:
        counts = matrix[omics.id]
        total = sum(1 for tool in catalog.tools.values() if omics.id in tool.omics)
        covered = sum(1 for value in counts.values() if value)
        top = sorted(
            ((stage.id, counts[stage.id]) for stage in taxonomy.stages if counts[stage.id]),
            key=lambda item: item[1],
            reverse=True,
        )[:5]
        top_text = "、".join(f"{taxonomy.stage_label(stage)} ({count})" for stage, count in top)
        lines.append(f"| {omics.label} (`{omics.id}`) | {total} | {covered} | {top_text or '-'} |")
    lines.extend(
        [
            "",
            "完整组学×阶段矩阵见 [`catalog_matrix.tsv`](catalog_matrix.tsv)。",
            "",
            "## 域清单",
            "",
        ]
    )
    for path in catalog.files:
        raw = load_yaml(path)
        domain = raw.get("domain", path.stem)
        tools = raw.get("tools") or []
        lines.extend(
            [
                f"### {domain}（{len(tools)}）",
                "",
                "| 工具 | 用途 | 组学 | 阶段 | 类型 | 封装 |",
                "|---|---|---|---|---|---|",
            ]
        )
        for item in sorted(tools, key=lambda x: str(x.get("name", "")).lower()):
            tool_id = item.get("id", "")
            wrapper = item.get("wrapper")
            if isinstance(wrapper, dict):
                wrapper = wrapper.get("status", "catalog_only")
            home = item.get("home") or item.get("repo") or ""
            name = item.get("name", tool_id)
            if home:
                name = f"[{name}]({home})"
            omics = "、".join(taxonomy.omics_label(x) for x in item.get("omics") or [])
            stages = "、".join(taxonomy.stage_label(x) for x in item.get("stages") or [])
            lines.append(
                f"| {name} (`{tool_id}`) | {item.get('summary', '')} | {omics} | {stages} | "
                f"{item.get('type', 'cli')} | {wrapper} |"
            )
        lines.append("")

    lines.extend(
        [
            "## 可运行封装",
            "",
            "| 工具 | 模式 | 指标数 | 规则数 | 说明 |",
            "|---|---|---|---|---|",
        ]
    )
    for spec_id, spec in sorted(specs.items()):
        lines.append(
            f"| `{spec_id}` | {spec.execution.mode} | {len(spec.metrics)} | "
            f"{len(spec.interpretation.rules)} | {spec.summary} |"
        )
    lines.extend(
        [
            "",
            "## 使用",
            "",
            "```bash",
            "biotools catalog list --stage variant_calling",
            "biotools catalog show fastp",
            "biotools run fastp -i r1=R1.fq.gz -i r2=R2.fq.gz -p threads=8",
            "biotools run fastp --dry-run -i r1=R1.fq.gz",
            "biotools docs build",
            "```",
        ]
    )
    atomic_write(out / "CATALOG.md", "\n".join(lines) + "\n")

    taxonomy_lines = ["# 组学与分析阶段分类", "", "## 组学维度", "", "| ID | 名称 | 说明 |", "|---|---|---|"]
    for item in sorted(taxonomy.omics, key=lambda x: x.order):
        taxonomy_lines.append(f"| `{item.id}` | {item.label} | {item.description} |")
    taxonomy_lines.extend(["", "## 分析阶段", "", "| ID | 名称 | 说明 |", "|---|---|---|"])
    for item in sorted(taxonomy.stages, key=lambda x: x.order):
        taxonomy_lines.append(f"| `{item.id}` | {item.label} | {item.description} |")
    taxonomy_lines.extend(["", "## 研究维度", "", "| ID | 名称 | 说明 |", "|---|---|---|"])
    for item in sorted(taxonomy.research_dimensions, key=lambda x: x.order):
        taxonomy_lines.append(f"| `{item.id}` | {item.label} | {item.description} |")
    atomic_write(out / "TAXONOMY.md", "\n".join(taxonomy_lines) + "\n")

    atomic_write(out / "catalog.html", _html_dashboard(catalog, specs, stats))
    return out
