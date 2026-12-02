# DeepSeek 工具调研管线

目标：把“各组学有哪些工具、在哪个分析阶段、如何封装”的调研过程结构化、可复现、可审计，而不是一次性让模型胡编一张清单。

---

## 1. 输入

### 1.1 领域定义

`biotools/data/survey/domains.yaml` 定义 21 个调研领域：

| 领域 | 覆盖重点 |
|---|---|
| qc_preprocessing | 读长 QC、修剪、污染/宿主去除、长读长过滤 |
| genomics_variants | 比对、SNV/indel、CNV/SV/STR、注释、临床分级 |
| genomics_assembly | 短/长读组装、polishing、scaffolding、BUSCO/QUAST |
| gwas_population | 关联、精细定位、共定位、MR、PRS、群体结构 |
| crispr_screens | 文库设计、计数、必需性、药物协同 |
| transcriptomics | RNA-seq 比对/定量、isoform、剪接、融合、RNA 编辑、DE |
| singlecell | 10x/BD 定量、QC、整合、聚类、注释、轨迹、克隆 |
| spatial | Visium/Xenium、去卷积、邻域、空间域、分割 |
| epigenomics | 甲基化、ATAC/ChIP、motif、Hi-C |
| proteomics | DDA/DIA、PTM、FDR、互作、结构 |
| metabolomics | LC-MS/GC-MS 峰检测、注释、通路、脂质组 |
| microbiome_metagenomics | 分类、组装、binning、MAG、AMR、扩增子 |
| multiomics_integration | 因子分析、联合聚类、相似性网络、PPI |
| statistics_ml | 统计建模、生存、分类回归、可解释性 |
| visualization_workflow | 图表、报告、Nextflow/Snakemake、容器 |
| immunomics | TCR/BCR、HLA、新抗原、免疫浸润 |
| pharmacogenomics | 星号等位基因、CPIC、用药报告 |
| agricultural_genomics | 作物/畜禽 GWAS、基因组预测、育种 |
| structural_biology | 结构预测、比对、对接、MD、药物发现 |
| phylogenomics | MSA、树推断、分歧时间、泛基因组、选择压力 |
| databases_resources | 序列/变异/表达/结构/通路/药物数据库 |

每个领域包含 `omics`、`stages`、`focus`、`seed_tools`。`seed_tools` 用于提示模型补充替代/互补工具，而不是重复列举。

### 1.2 模型角色

| 环境变量 | 默认 | 作用 |
|---|---|---|
| `BIOTOOLS_MODEL_DISCOVER` | `deepseek-flash` | 按领域发现候选 |
| `BIOTOOLS_MODEL_VERIFY` | `deepseek-v4-pro` | 核验真实性、修正元数据 |
| `BIOTOOLS_MODEL_ENRICH` | `deepseek-flash` | 生成封装草案 |
| `BIOTOOLS_DISCOVER_THINKING` | `disabled` | 发现阶段思考模式 |
| `BIOTOOLS_VERIFY_THINKING` | `enabled` | 核验阶段思考模式 |
| `BIOTOOLS_ENRICH_THINKING` | `disabled` | 封装草案阶段思考模式 |

> **2026-07-24 起，`deepseek-chat` / `deepseek-reasoner` 已退役。** 当前官方 API ID 是 `deepseek-flash` 和 `deepseek-v4-pro`；思考模式通过请求体 `{"thinking":{"type":"enabled|disabled"}}` 控制，不再是独立模型。也支持 `DEEPSEEK_MODEL`、`DEEPSEEK_PRO_MODEL`（旧名 `DEEPSEEK_REASONER_MODEL` 仍作为兼容别名读取）。如果旧配置仍写 `deepseek-chat` / `deepseek-reasoner`，程序会自动映射到当前模型，不会发送已退役名称。API 为 OpenAI 兼容接口，默认 `https://api.deepseek.com`。

---

## 2. 三个阶段

### 2.1 发现（discover）

对每个领域调用一次 chat 模型，要求输出严格 JSON：

```json
{
  "tools": [
    {
      "id": "tool-id",
      "name": "Tool Name",
      "summary": "一句话",
      "omics": ["genomics"],
      "stages": ["variant_calling"],
      "type": "cli|library|web|workflow|resource",
      "language": "C++",
      "license": "MIT",
      "homepage": "https://...",
      "repo": "https://...",
      "install": {"bioconda": "...", "pip": "...", "container": "..."},
      "input_formats": ["fastq"],
      "output_formats": ["bam"],
      "maturity": "emerging|established|legacy|unknown",
      "maintenance": "active|stable|dormant|unknown",
      "why": "为什么值得纳入",
      "tags": ["..."]
    }
  ]
}
```

约束：

- 只列真实存在、可验证的工具；不确定字段省略。
- 优先近 5 年活跃、进入 Bioconda/nf-core 等生态的工具。
- `id` 只允许小写字母/数字/连字符。
- 每领域默认 20 个（`--limit` 可调）。

模型返回后会做规范化：

- `omics`/`stages` 别名映射到 taxonomy（如 `single-cell` → `single_cell`）。
- 非法/缺失组学与阶段回退到领域定义。
- URL 只保留 `http(s)`，过滤 `example.com` 等占位域名。
- 按 `id` 与 `name` 去重，合并 omics/stages/install。

### 2.2 核验（verify）

每 8 个候选一批，使用 reasoner：

```json
{
  "results": [
    {
      "id": "tool-id",
      "verdict": "confirmed|uncertain|reject",
      "reason": "...",
      "corrections": {"homepage": "...", "repo": "...", "summary": "..."}
    }
  ]
}
```

- `reject` 从候选中移除；
- `uncertain` 保留，标记待人工复核；
- `confirmed` 标记已核验；
- `corrections` 只允许修正 homepage/repo/summary/type/license，不能新增工具。

核验模型不做真实网络请求，因此仍可能出错；它的价值是排除明显不存在的名称、错误主页和用途错配。正式 promote 前必须人工抽查。

### 2.3 封装草案（enrich）

每 3 个工具一批，要求模型给出：

```json
{
  "tools": [
    {
      "id": "tool-id",
      "command_template": "tool ... {inputs.x} ...",
      "inputs": [{"name": "x", "type": "file", "format": "fastq", "required": true}],
      "outputs": [{"name": "y", "path": "{sample}.bam"}],
      "key_metrics": [{"id": "mapping_rate", "label": "比对率", "source_hint": "..."}],
      "interpretation_rules": [
        {"when": "mapping_rate < 90", "level": "warning", "message": "比对率偏低"}
      ],
      "notes": "..."
    }
  ]
}
```

草案只是**起点**，不是可直接运行的 spec。需要人工确认：

- 命令参数是否真实存在；
- 输出文件名/目录是否与工具版本一致；
- 指标从哪个文件、哪个字段提取；
- 阈值是否适合目标物种/实验。

---

## 3. 运行

```bash
# 估算调用数与 token
biotools survey plan --domains qc_preprocessing --json

# 全量
biotools survey run

# 指定领域
biotools survey run --domains singlecell,spatial --limit 15

# 关闭核验/封装（更快、更便宜）
biotools survey run --no-verify --no-enrich

# 离线基线：不调用 API
biotools survey run --offline

# 只看计划，不调用
biotools survey run --dry-run

# 查看状态
biotools survey status
```

无 Key 时 `run` 会报错并提示；`--offline` 始终可用。

---

## 4. 输出

```text
survey/out/
  candidates.json      # 全量候选 + verification + wrapper_draft + usage
  catalog_draft.yaml   # 经过 CatalogTool 校验的目录草案
  report.md            # 领域覆盖、候选表、核验/封装统计、警告
  usage.json           # token 用量
  plan.json            # dry-run 的计划
```

`candidates.json` 还包含：

- `source_domains`：该工具在哪些领域被发现；
- `verification`：`confirmed` / `uncertain` / `curated` / `unverified`；
- `verification_reason`；
- `enrichment_status`：`drafted` / `failed` / `not_run`；
- `wrapper_draft`：模型给出的封装草案；
- `invalid`：未通过目录模型校验的条目及原因。

---

## 5. 缓存、并发与成本

- 每个请求按 `model + messages + temperature + max_tokens + json_mode` 哈希，缓存到 `.cache/survey/<sha>.json`。
- `--no-cache` 可强制重跑；默认断点续跑。
- 并发默认 4（`--concurrency`），通过 semaphore 限制同时请求。
- 客户端对 429/5xx 做指数退避重试；401 直接报错。
- `survey plan` 给出粗略 token 估算，实际用量看 `usage.json`。
- 全量 21 领域 × 20 工具 ≈ 20 次发现 + 50 次核验 + 134 次封装；建议先用小领域试跑。

---

## 6. Promote

```bash
biotools survey promote --ids fastp,fastqc
biotools survey promote --ids fastp --target-name llm_survey.yaml
```

- 默认追加到 `biotools/data/registry/catalog/llm_survey.yaml`，保留已有条目；
- 重复 id 跳过；
- 新条目 `review_status=llm_draft`；
- promote 后重新运行 `biotools spec validate --all` 和 `biotools docs build`。

---

## 7. 人工复核清单

对每个 `confirmed/uncertain` 条目至少检查：

1. 主页/仓库是否真实可访问；
2. 工具是否仍在维护，版本是否与描述匹配；
3. omics/stages 是否合理（不要把所有工具都标成 genomics）；
4. 安装方式（Bioconda 包名、pip 包名、容器）是否存在；
5. 是否需要 license/注册（如 ANNOVAR、MaxQuant、AlphaFold3）；
6. 封装草案中的命令参数是否真实存在；
7. 指标文件/字段是否与当前版本一致；
8. 阈值是否有文献/指南依据，是否标注为经验值。

LLM 调研是“加速器”，不是“事实来源”。最终目录的可信度由人工复核和真实运行决定。
