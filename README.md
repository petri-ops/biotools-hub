# biotools-hub

[![CI](https://github.com/petri-ops/biotools-hub/actions/workflows/ci.yml/badge.svg)](https://github.com/petri-ops/biotools-hub/actions/workflows/ci.yml)
[![Portal](https://github.com/petri-ops/biotools-hub/actions/workflows/pages.yml/badge.svg)](https://petri-ops.github.io/biotools-hub/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

面向生物信息学工程师的**工具全景目录 + 统一封装运行时 + 结果解读报告 + DeepSeek 调研管线**。

项目要解决的问题不是“再写一个流程”，而是把散落在各组学、各分析阶段的工具收敛到同一套可检索、可执行、可解释、可打包的规范里：

- **全景目录**：360+ 工具条目，覆盖 23 个组学维度、29 个分析阶段，以及研究设计、统计、可视化、流程编排、数据库等横向维度。
- **统一封装**：每个可运行工具使用同一份 YAML spec 描述输入、参数、命令、输出、指标和解读规则；命令可本地、SSH、SLURM 执行。
- **标准化结果**：每次运行生成 `run.json` 清单、`metrics`、触发规则、Markdown/HTML 解读报告、stdout/stderr 和可复现命令。
- **调研管线**：用 DeepSeek 的 flash/pro 模型做“发现 → 核验 → 封装草案”，结果先落到 `survey/out`，人工确认后再 promote 到正式目录。
- **轻量级打包**：纯 Python 包，`pip install` 即用；不依赖 Docker/Conda 才能启动（工具本身仍按各自方式安装）。

> 当前仓库自带 **50 个真实工具的可运行封装**（另有 1 个内置 mock demo），其余条目为目录级调研结果，可按同一规范逐步补齐。

---

## 1. 快速开始

### 1.1 安装

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
# source .venv/bin/activate

pip install -e .
biotools doctor
```

Windows 本地执行依赖 **Git Bash**（`bash` 在 PATH 中）；Linux/macOS 使用系统 bash。没有安装真实生信工具也可以先跑内置 demo。

### 1.2 30 秒验证

```bash
biotools demo
biotools catalog stats
biotools docs build
```

`biotools demo` 使用 mock 后端复制固定 fixture，完整走一遍“运行 → 指标提取 → 规则判断 → Markdown/HTML 报告”：

```text
status:   success · grade: warn
  过滤前 reads: 1,200,000
  过滤后 reads: 850,000
  过滤后 Q30: 94.00%
  重复率: 62.00%
  [warning] 有效数据量偏低
  [warning] 重复率偏高
report:   runs/<run_id>/report.md
html:     runs/<run_id>/report.html
```

### 1.3 运行真实工具（示例：fastp）

```bash
biotools run fastp \
  -i r1=reads/sample_R1.fastq.gz \
  -i r2=reads/sample_R2.fastq.gz \
  -p threads=8
```

先干跑看命令与路径：

```bash
biotools run fastp --dry-run -i r1=reads/sample_R1.fastq.gz
```

远程 Linux：

```bash
biotools run fastp -i r1=/data/R1.fq.gz -i r2=/data/R2.fq.gz \
  --backend ssh
```

SLURM：

```bash
biotools run fastp -i r1=/data/R1.fq.gz -i r2=/data/R2.fq.gz \
  --backend slurm
```

运行结果在 `runs/<timestamp>_<tool>_<sample>/`：

```text
runs/<run_id>/
  run.json          # 完整 manifest：输入、参数、命令、指标、规则、环境
  command.sh        # 实际执行的 shell 脚本
  analysis.R/.py    # 脚本型工具
  stdout.log
  stderr.log
  outputs/          # 工具输出
  report.md
  report.html
```

重新生成报告（可选择 LLM 辅助解读）：

```bash
biotools report <run_id>
biotools report <run_id> --llm
```

### 1.4 门户网站

无需 Node，纯 Python 生成静态多页门户：

```bash
biotools portal build --out site
python -m http.server -d site 8080
# 打开 http://localhost:8080
```

生成的页面：

```text
site/
  index.html                 首页：统计、搜索入口、可运行工具
  catalog/index.html         全部工具 + 组学/阶段/类型/封装筛选
  tools/<id>/index.html      单工具详情 + 安装 + 命令生成器 + 指标/规则
  matrix/index.html          组学 × 阶段覆盖矩阵
  docs/...                   规范、调研、真实数据测试、贡献指南
  api/tools.json             全量 JSON API
  api/tools/<id>.json        单工具 JSON
  search-index.json          客户端搜索索引
  sitemap.xml / robots.txt
```

GitHub Actions 会在 `main` 分支更新后自动构建并部署到 GitHub Pages：
`https://petri-ops.github.io/biotools-hub/`

**门户定位**：静态目录 + 命令生成器，**不在浏览器里执行生信工具**。实际执行通过本地/SSH/SLURM 后端完成；这样不需要云端计算、上传数据或维护执行服务。页面上的“生成运行命令”只输出可复制命令。

### 1.5 真实练习数据

工具练习**只允许真实公开小数据**，禁止自己合成 FASTQ/BAM/VCF/JSON 冒充工具输出。数据不进 Git，只保存可审计清单：

```bash
biotools data list
biotools data show fastq-pe-ecoli
biotools data fetch fastq-pe-ecoli

biotools practice list
biotools practice show fastp
biotools practice prepare fastp
biotools practice run fastp
```

当前内置：

- 8 个真实公开数据集：E. coli WGS/参考基因组、SARS-CoV-2 序列、spike 蛋白、酵母 GTF、10x PBMC3k、airway BAM+GTF、PDB 1CRN。
- 13 个工具练习包（覆盖 50 个真实可运行工具中的 13 个）：fastqc、fastp、seqkit、cutadapt、minimap2、quast、megahit、prokka、samtools、featurecounts、scanpy、mmseqs2、colabfold。
- 已用真实 E. coli 数据实际跑通 `seqkit`（`num_seqs > 0`、`sum_len > 0`）。
- 查看覆盖率：`biotools practice coverage`；剩余工具按数据依赖逐个补真实数据/数据库。

```bash
# 政策检查：URL、sha256、license、provenance、是否混入原始数据
python scripts/check_test_data_policy.py
```

数据集设计、云源策略与镜像方案见 [docs/DATA.md](docs/DATA.md)；测试规则见 [docs/TESTING.md](docs/TESTING.md)。

### 1.6 云端学习与本地部署

同一份练习单同时支持云端和本地：

```bash
# 生成 Colab/Binder notebook
biotools practice notebooks

# 本地 CLI（大数据/私有数据）
biotools practice run fastp

# 本地 Docker（跨平台固定环境）
docker compose build
docker compose run --rm biotools practice run fastp
```

- **Binder**：免账号，云端 Linux，临时会话，约 1–2 GB RAM；
- **Colab**：需要 Google 账号，资源更宽松但不保证；
- **本地 CLI**：Linux/macOS 原生，Windows 用 Git Bash/WSL2；
- **Docker Compose**：Win/Mac/Linux 通用，数据只读挂载；
- **SSH/SLURM**：大数据与生产分析。

详细选型、资源限制与数据挂载见 [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)。

### 1.7 开源协作

- 仓库：`https://github.com/petri-ops/biotools-hub`
- 许可证：MIT
- 贡献指南：[CONTRIBUTING.md](CONTRIBUTING.md)
- 行为准则：[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- 安全策略：[SECURITY.md](SECURITY.md)
- CI 覆盖：测试、目录/spec 校验、真实数据策略、demo、门户构建、wheel 构建
- 自动化：GitHub Pages 部署、Release、每周链接检查、真实数据策略检查

```bash
git clone https://github.com/petri-ops/biotools-hub.git
cd biotools-hub
pip install -e ".[dev]"
pytest
biotools portal build --out site
```

---

## 2. 目录规模

| 维度 | 数量 |
|---|---|
| 工具条目 | **363** |
| 组学维度 | **23** |
| 分析阶段 | **29** |
| 可运行封装 | **51**（50 个真实工具 + 1 个 demo） |
| 目录文件 | 18 个领域 YAML |

`docs/CATALOG.md` 是完整清单；运行 `biotools portal build --out site` 可生成多页静态门户（首页、目录、单工具页、矩阵、文档、API），部署地址为 <https://petri-ops.github.io/biotools-hub/>。组学覆盖包括基因组、转录组、单细胞、空间、表观、蛋白、代谢/脂质、宏基因组、微生物组、多组学、免疫、药物基因组、群体遗传、CRISPR、系统发育、结构生物学、临床、农业、表观转录、互作等。

### 已实现的 50 个真实工具

| 领域 | 工具 |
|---|---|
| QC/预处理 | fastqc, fastp, multiqc, nanoplot, seqkit, cutadapt |
| 比对/定量 | bwa, minimap2, star, hisat2, salmon, featurecounts, samtools, bedtools |
| 变异 | gatk, bcftools, vep, snpeff |
| 表观 | bismark, macs3, deeptools, methylkit |
| 差异/富集 | deseq2, edger, clusterprofiler, gseapy |
| 单细胞/空间 | cellranger, starsolo, scanpy, squidpy |
| 微生物/宏基因组 | kraken2, bracken, metaphlan, megahit, metabat2, checkm2, prokka, amrfinderplus, mmseqs2 |
| 组装/评估 | flye, hifiasm, busco, quast |
| 群体/筛选 | plink2, mageck |
| 系统发育/比较 | mafft, iqtree2, orthofinder |
| 结构 | colabfold |
| 代谢组 | xcms |

每个工具的指标、阈值和解读规则都写在对应 spec 中，不是模板套话；例如 fastp 解析 Q30/重复率/read 保留率，DESeq2 解析显著基因数与上下调比例，CheckM2 解析完整度/污染度，BUSCO 解析 C/S/D/F/M。

---

## 3. 架构

```text
biotools/
  cli.py                 # click CLI
  runner.py              # 运行编排 + manifest + 报告重建
  deepseek.py            # DeepSeek OpenAI-compatible client
  core/
    models.py            # ToolSpec / CatalogTool / Taxonomy / Metric / Rule
    render.py            # 模板渲染、参数校验、命令构造
    rules.py             # 安全表达式求值 + 规则引擎
    config.py            # .env / biotools.yaml / 后端配置
  registry/loader.py     # 目录、taxonomy、spec 加载与交叉校验
  runtime/
    local.py             # 本地 bash
    ssh.py               # tar-over-ssh 文件传输 + 远程执行
    slurm.py             # sbatch 提交、squeue/sacct 轮询
    mock.py              # demo/test fixture
  results/
    metrics.py           # JSON/regex/TSV/table/files/custom 指标提取
    report.py            # Markdown/HTML 渲染
  interpret/llm.py       # DeepSeek 辅助解读（严格 grounding）
  survey/
    pipeline.py          # 发现/核验/封装草案，带缓存与并发
    prompts.py           # 结构化调研 prompt
  portal/
    build.py             # 多页静态门户生成器
    templates/           # 首页/目录/工具/矩阵/文档
    assets/              # CSS + 原生 JS
  data/
    registry/taxonomy.yaml
    registry/catalog/*.yaml
    registry/specs/*.yaml
    scripts/*.R|*.py     # 复杂工具脚本
    datasets/*.yaml      # 真实公开数据清单（URL+sha256+license）
    practice/*.yaml      # 工具练习单（输入映射+预期指标+学习步骤）
    survey/domains.yaml
    demo/fastp/*
  templates/report.*.j2
tools/                   # 独立工具目录目标格式（模板 + 迁移目标）
  _template/
  <id>/tool.yaml
  <id>/tests/real_data.yaml
.github/workflows/       # CI / Pages / Release / Link check / Real data
docs/TESTING.md          # 真实公开小数据测试规范
```

设计原则：

1. **目录与执行分离**：`CatalogTool` 只回答“有哪些工具、属于哪个组学/阶段”；`ToolSpec` 才回答“怎么运行、产出什么、如何解读”。
2. **声明式优先**：常见 CLI 工具用 YAML 命令模板 + 指标源即可，不写 Python adapter。
3. **脚本型兜底**：R/Python 工具用 `script_file` + 环境变量 JSON 传参，避免在 YAML 中内联大段代码和花括号冲突。
4. **执行后端可插拔**：同一份 spec 在 local/ssh/slurm/mock 上复用；远程路径在渲染前完成映射。
5. **结果必须可解释**：指标提取失败在报告里显示 `N/A` 和错误原因；规则阈值明确标注为经验阈值。
6. **工具测试只用真实数据**：`tools/<id>/tests/real_data.yaml` 必须记录公开 URL、sha256、license、provenance；CI 拒绝合成数据和提交原始数据。

---

## 4. 统一封装规范（摘要）

完整规范见 [`docs/SPEC.md`](docs/SPEC.md)。最小 spec 示例：

```yaml
id: fastp
name: fastp
version: "0.23.4"
summary: 一体化 FASTQ 质控、接头修剪与报告
homepage: https://github.com/OpenGene/fastp
license: MIT
omics: [genomics, transcriptomics]
stages: [qc_preprocessing]
tool_type: cli

execution:
  mode: command
  command: >-
    fastp -i {inputs.r1} -I {inputs.r2} -o {outputs.r1}
    --json {outputs.json} --html {outputs.html} {flags}

inputs:
  - {name: r1, type: file, format: fastq, required: true}
  - {name: r2, type: file, format: fastq, required: false}

params:
  - {name: threads, type: int, default: 8, flag: "--thread"}

outputs:
  - {name: r1, type: file, path: "{sample}.clean.fastq.gz"}
  - {name: json, type: file, path: "{sample}.fastp.json"}

results:
  - {id: json, path: "{sample}.fastp.json", format: json, description: 运行指标}

metrics:
  - id: q30_after
    label: 过滤后 Q30
    type: percent
    scale: 100
    source: {kind: json, file: json, path: summary.after_filtering.q30_rate}
    reference: ">= 80%"

interpretation:
  rules:
    - id: low_q30
      when: q30_after < 80
      level: warning
      title: Q30 偏低
      message: 过滤后 Q30 为 {q30_after}%。
```

约定：

- `{inputs.x}`、`{outputs.x}`、`{params.x}`、`{flags}`、`{outdir}`、`{sample}`、`{run_id}` 是模板占位符。
- 输出路径相对于 `outdir`；渲染命令时会自动拼接为绝对路径。
- `{flags}` 自动展开所有带 `flag` 的参数；显式使用的参数可设 `exclude_from_flags: true`。
- 需要字面量花括号时写 `{{` / `}}`。
- 指标源支持 `json` / `json_count` / `regex` / `tsv` / `table` / `files` / `constant` / `custom`。
- 规则表达式只允许比较、布尔、算术和白名单函数（`abs/min/max/round/len/...`），不允许属性访问、导入或任意代码。
- 复杂 R/Python 工具使用 `execution.mode: script` + `script_file`；脚本从 `BIOTOOLS_INPUTS_JSON`、`BIOTOOLS_PARAMS_JSON`、`BIOTOOLS_OUTDIR` 读取参数，避免注入与转义问题。

---

## 5. 执行后端

在项目根目录或 `~/.config/biotools/config.yaml` 配置：

```yaml
default: local

backends:
  local:
    bash: bash

  ssh:
    host: hpc.example.org
    user: alice
    port: 22
    key: ~/.ssh/id_ed25519
    remote_root: ~/biotools_runs
    stage_inputs: true
    fetch_outputs: true
    options: ["-o", "ServerAliveInterval=30"]

  slurm:
    host: hpc.example.org
    user: alice
    remote_root: ~/biotools_runs
    partition: cpu
    account: mylab
    cpus: 16
    mem: 64G
    time: "24:00:00"
    poll_interval: 15
```

- `local`：按 POSIX 命令模板通过 bash 执行；Windows 路径会转换成 Git Bash 可识别的 `C:/...`。
- `ssh`：用 tar over ssh 上传输入/下载输出，无需 rsync；远程命令写入 `command.sh` 后执行。
- `slurm`：生成 `slurm.sh`，`sbatch --parsable` 提交，轮询 `squeue`/`sacct`，结束后回收日志与输出。
- `mock`：只复制 fixture，用于 demo 和测试。

检查后端：

```bash
biotools backend check local
biotools backend check ssh
biotools backend check slurm
```

---

## 6. DeepSeek 调研管线

### 6.1 配置

复制 `.env.example` 为 `.env`，填入：

```bash
DEEPSEEK_API_KEY=sk-...
DEEPSEEK_BASE_URL=https://api.deepseek.com

# 2026-07-24: deepseek-chat / deepseek-reasoner 已退役。
# 当前模型：deepseek-flash、deepseek-v4-pro；思考模式是请求参数，不是模型名。
DEEPSEEK_MODEL=deepseek-flash
DEEPSEEK_PRO_MODEL=deepseek-v4-pro

BIOTOOLS_MODEL_DISCOVER=deepseek-flash
BIOTOOLS_MODEL_VERIFY=deepseek-v4-pro
BIOTOOLS_MODEL_ENRICH=deepseek-flash
BIOTOOLS_DISCOVER_THINKING=disabled
BIOTOOLS_VERIFY_THINKING=enabled
BIOTOOLS_ENRICH_THINKING=disabled
BIOTOOLS_INTERPRET_THINKING=enabled
```

如果旧配置仍写 `deepseek-chat` / `deepseek-reasoner`，程序会自动映射为 `deepseek-flash` / `deepseek-v4-pro`，不会把已退役的模型名发给 API。

也支持 `DEEPSEEK_API_KEY` 直接放在系统环境变量中。不要在聊天/日志里粘贴 Key。

### 6.2 使用

```bash
# 估算调用数与 token
biotools survey plan --domains qc_preprocessing,genomics_variants

# 全量调研（21 个领域）
biotools survey run

# 只跑部分领域，关闭核验或封装草案
biotools survey run --domains singlecell,spatial --no-enrich
biotools survey run --domains qc_preprocessing --limit 10 --concurrency 4

# 不调用 API，从现有人工目录生成基线
biotools survey run --offline

# 查看结果
biotools survey status
# survey/out/candidates.json
# survey/out/catalog_draft.yaml
# survey/out/report.md
# survey/out/usage.json
```

三阶段：

1. **发现**：按 `data/survey/domains.yaml` 的 21 个领域，让 `deepseek-flash`（关闭 thinking）输出结构化工具候选。
2. **核验**：每 8 个候选一批，用 `deepseek-v4-pro`（开启 thinking）判断 confirmed/uncertain/reject 并给出修正。
3. **封装草案**：每 3 个工具一批，让 `deepseek-flash`（关闭 thinking）给出命令模板、输入输出、关键指标和解读规则；不确定字段留空。

所有请求按 `model + prompt + 参数` 哈希缓存到 `.cache/survey/`，可断点续跑。调研结果**不会自动写入正式目录**，需要人工抽查后 promote：

```bash
biotools survey promote --ids fastp,fastqc
# 默认追加到 biotools/data/registry/catalog/llm_survey.yaml
```

> LLM 输出可能包含过时版本、错误主页或不存在的参数。`catalog_draft.yaml` 会经过 Pydantic 目录模型校验，但**事实正确性仍需人工复核**；`review_status` 会标记为 `llm_draft`。

---

## 7. 结果解读报告

报告由两部分组成：

### 7.1 规则引擎（默认，离线可用）

- spec 中的 `metrics` 从结果文件提取指标；缺失指标显示 `N/A` 与错误原因。
- `interpretation.rules` 用安全表达式判断阈值，输出 `good/info/warning/critical`。
- 规则等级汇总为 `pass/warn/fail`；报告包含指标表、规则解读、结果文件、数据预览、复现命令和局限性说明。
- 阈值是领域经验值，spec 中可查看 `reference` 与 `disclaimer`。

### 7.2 DeepSeek 辅助解读（可选）

```bash
biotools run fastp ... --llm
biotools report <run_id> --llm
```

- 只把本次运行的指标、规则、参数和结果文件元数据发给模型。
- System prompt 明确要求“只使用提供的数值、不要编造、信息不足要说明”。
- 输出结构化 JSON：`summary`、`key_findings`（含 evidence/confidence）、`caveats`、`next_steps`、`quality_grade`。
- LLM 失败不会让运行失败；报告会记录 `llm_error`。

---

## 8. 添加一个新工具

1. 在 `biotools/data/registry/catalog/<domain>.yaml` 增加目录条目。
2. 在 `biotools/data/registry/specs/<id>.yaml` 写 spec：
   - 输入/输出/参数；
   - 命令模板或 `script_file`；
   - 结果文件与指标源；
   - 解读规则。
3. 校验并干跑：

```bash
biotools spec validate <id>
biotools spec render <id> -i r1=test.fq -p threads=4
biotools run <id> --dry-run -i r1=test.fq
```

4. 如果是 R/Python 复杂逻辑，把脚本放到 `biotools/data/scripts/`，脚本从环境变量 JSON 读取参数。
5. 真实运行一次，检查 `report.md` 和 `run.json`。
6. 重新生成文档与门户：

```bash
biotools docs build
biotools portal build --out site
```

---

## 9. 测试、门户与打包

```bash
.venv/Scripts/python -m pytest          # Windows
# .venv/bin/python -m pytest            # Linux/macOS

python scripts/check_test_data_policy.py
biotools portal build --out site
biotools package build                  # 生成 dist/biotools_hub-0.1.0-py3-none-any.whl
```

也可以直接：

```bash
python -m pip wheel . --no-deps -w dist
```

wheel 包含目录、spec、脚本、模板、门户模板与 demo fixture；安装后 `biotools` 命令即可使用。

### 真实数据测试

- 工具级测试清单：`tools/<id>/tests/real_data.yaml`
- 规范与示例：[docs/TESTING.md](docs/TESTING.md)
- 硬性要求：公开真实数据、sha256、size、license、provenance；不提交原始数据；没有真实数据时只做 dry-run
- CI：`.github/workflows/real-data.yml` 每周检查；PR 也会运行策略检查

---

## 10. 限制与声明

- **工具安装不在本项目的职责内**：spec 只负责“怎么调用”。真实执行前需自行安装工具、参考基因组、注释与数据库，并确保版本与参数匹配。
- **目录不是实时数据库**：工具版本、主页和维护状态会变化；`review_status` 与 `biotools survey` 用于持续更新，但正式使用前应核对官方文档。
- **阈值不是临床/生物学结论**：规则阈值是通用经验值；临床解读需 ACMG/AMP、指南与专业审阅，生物学结论需下游分析与实验验证。
- **LLM 输出需复核**：DeepSeek 调研和解读都可能产生错误；项目中保留了原始 candidates、usage 与 review 状态，便于审计。
- **数据安全**：SSH 使用系统 OpenSSH 与密钥/agent；不要在 spec 或配置中硬编码密码。上传到远程前确认数据合规与访问控制。
