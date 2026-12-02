# 统一封装规范（ToolSpec v1.0）

一个工具 = 一份目录条目（`CatalogTool`）+ 一份可执行规范（`ToolSpec`）。目录条目回答“它是什么、属于哪个组学/阶段”，规范回答“如何运行、产出什么、如何提取指标和解读”。

- 目录：`biotools/data/registry/catalog/*.yaml`
- 规范：`biotools/data/registry/specs/<id>.yaml`
- 分类：`biotools/data/registry/taxonomy.yaml`
- 脚本：`biotools/data/scripts/*.R|*.py`

所有文件在加载时经过 Pydantic 严格校验（`extra="forbid"`），并做目录/分类交叉校验。

---

## 1. 顶层字段

```yaml
schema_version: "1.0"
id: fastp                 # 小写字母/数字/下划线/连字符，必须与文件名一致
name: fastp
version: "0.23.4"         # 用于报告与复现；未知写 "unknown"
summary: 一句话中文描述
homepage: https://...
repo: https://...
docs: https://...
license: MIT
citation: "..."           # 可选
omics: [transcriptomics, genomics]   # taxonomy.omics 的 id
stages: [qc_preprocessing]           # taxonomy.stages 的 id
tool_type: cli            # cli | library | web | workflow | resource
tags: [qc, trimming]
execution: {...}          # 必填
inputs: [...]
params: [...]
outputs: [...]            # 至少一个（python 模式除外）
results: [...]
metrics: [...]
interpretation: {...}
report: {...}
backend_defaults: {...}   # 例如 mock fixtures
notes: "..."
```

`id` 规则：`^[a-z0-9][a-z0-9_-]*$`。目录条目的 `wrapper.spec` 必须指向 `specs/<id>.yaml`，且 `status=runnable` 时文件必须存在。

---

## 2. execution

### 2.1 命令模式

```yaml
execution:
  mode: command
  command: >-
    bwa mem -t {params.threads} {flags} {inputs.reference}
    {inputs.r1} {q:inputs.r2}
    | samtools sort -@ {params.threads} -o {outputs.bam} -
  post_commands:
    - samtools index {outputs.bam}
    - samtools flagstat {outputs.bam} > {outdir}/flagstat.txt
  env: {OMP_NUM_THREADS: "8"}
  modules: [samtools/1.21, bwa/0.7.18]
  conda_env: bioinfo
  container: quay.io/biocontainers/fastp:0.23.4
  container_runtime: singularity   # singularity | apptainer | docker
  timeout_sec: 86400
  expected_exit_codes: [0]
  require_tools: [bwa, samtools]
```

- 命令通过 bash 执行；`post_commands` 在主命令成功后顺序执行（`&&`）。
- `env` 会 `export`；`modules` 通过 `module load`；`conda_env` 会尝试初始化 conda 后 activate。
- 容器模式把整条命令包进 `singularity exec` / `docker run`，并绑定 workdir。
- `expected_exit_codes` 决定 manifest 的 success/failed；默认 `[0]`。
- `timeout_sec` 同时用于 local subprocess 和 SSH 超时。

### 2.2 脚本模式

```yaml
execution:
  mode: script
  script_lang: R            # R | python | bash
  script_file: deseq2.R     # 相对于 biotools/data/scripts/
  # 或者内联：
  # script: |
  #   ...
```

脚本文件名在运行目录中统一为 `analysis.R` / `analysis.py` / `analysis.sh`，命令为 `Rscript analysis.R` 等。

复杂脚本强烈建议用 `script_file`，原因：

1. R/Python 代码里大量 `{}` 会被模板引擎误认为占位符；
2. 脚本可以独立测试；
3. 远程执行时只需上传一个文件。

脚本通过环境变量读取运行时上下文（由 wrapper 自动设置）：

| 环境变量 | 内容 |
|---|---|
| `BIOTOOLS_INPUTS_JSON` | `{"r1": "/path/R1.fq", "r2": null}` |
| `BIOTOOLS_PARAMS_JSON` | `{"threads": 8, ...}` |
| `BIOTOOLS_OUTDIR` | 输出目录 |
| `BIOTOOLS_WORKDIR` | 运行目录 |
| `BIOTOOLS_SAMPLE` | 样本名 |
| `BIOTOOLS_RUN_ID` | run id |

R 示例：

```r
inputs <- jsonlite::fromJSON(Sys.getenv("BIOTOOLS_INPUTS_JSON"))
params <- jsonlite::fromJSON(Sys.getenv("BIOTOOLS_PARAMS_JSON"))
outdir <- Sys.getenv("BIOTOOLS_OUTDIR")
```

Python 示例：

```python
inputs = json.loads(os.environ["BIOTOOLS_INPUTS_JSON"])
params = json.loads(os.environ["BIOTOOLS_PARAMS_JSON"])
```

### 2.3 模板占位符

| 占位符 | 含义 | 命令模式 | 脚本模式 |
|---|---|---|---|
| `{inputs.x}` | 输入槽位 | shell quote | R/Python/bash quote |
| `{outputs.x}` | 输出槽位（已拼成绝对路径） | shell quote | 按语言 quote |
| `{params.x}` | 参数值 | 数字/布尔裸值，字符串 quote | 按语言 quote |
| `{flags}` | 所有带 `flag` 的参数自动展开 | 是 | 不推荐 |
| `{outdir}` | 输出目录 | shell quote | 按语言 quote |
| `{workdir}` | 运行目录 | shell quote | 按语言 quote |
| `{sample}` | 样本名 | shell quote | 按语言 quote |
| `{run_id}` | 运行 ID | shell quote | 按语言 quote |
| `{raw:...}` | 不做任何 quote | 是 | 是 |
| `{q:...}` | 强制 quote（空值渲染为 `''`） | 是 | 是 |

字面量花括号写 `{{` / `}}`，例如 awk：

```yaml
post_commands:
  - awk '/^>/{{if(n>0)s+=l;n++;l=0;next}}{{l+=length($0)}}END{{if(n>0)s+=l;print s}}' {outputs.fasta} > {outdir}/size.txt
```

**路径注意事项**

- 输出路径模板相对于 `outdir`；`make_context` 会把 `{outputs.x}` 解析成绝对路径，避免命令在 run 目录里生成文件而收集器去 outdir 找不到。
- 本地 Windows 执行时，输入/输出/workdir 会转成 `C:/...` 形式以适配 Git Bash。
- 结果文件路径（`results[].path`）同样是模板，收集时会用 `{sample}`/`{params}` 渲染，但保持相对 outdir。

---

## 3. inputs

```yaml
inputs:
  - name: r1
    type: file            # file | files | dir | string | int | float | bool
    format: fastq
    required: true
    must_exist: true
    description: ...
  - name: r2
    type: file
    format: fastq
    required: false
  - name: bams
    type: files           # CLI 用逗号分隔，内部为 list
    format: bam
    required: true
  - name: bfile
    type: string          # PLINK 前缀等无法直接检查的路径
    required: true
```

- `file`/`dir` 在 local/mock 后端默认检查存在；SSH/SLURM 不检查（可能是远程路径）。
- `files` 在 CLI 中写 `-i bams=a.bam,b.bam`。
- `must_exist: false` 可用于允许后端自行解析的路径。

---

## 4. params

```yaml
params:
  - name: threads
    type: int             # string | int | float | bool | path | enum
    default: 8
    flag: "--thread"
    description: 线程数
    minimum: 1
    maximum: 256
  - name: strandedness
    type: enum
    choices: ["0", "1", "2"]
    default: "0"
    flag: "-s"
  - name: paired
    type: bool
    default: false
    flag: "-p"
  - name: extra
    type: string
    default: ""
    flag: null             # 不进入 {flags}，需要显式 {params.extra}
  - name: memory
    type: int
    default: 32
    flag: "-Xmx"           # 可被显式拼接：-Xmx{params.memory}g
    exclude_from_flags: true
```

- `{flags}` 展开规则：
  - `style: value`（默认）：`flag value`
  - `style: flag`：真值时只输出 `flag`
  - `style: repeat`：列表逐项 `flag value`
  - `style: raw`：只输出值
  - 值为 `None`/`""`/`False` 时跳过。
- 显式在命令里使用的参数设 `exclude_from_flags: true`，避免重复。
- 布尔参数会被严格转成 bool；字符串 `"false"` 不会变成真值。
- `required: true` 且 `default: null` 的参数必须由 CLI 提供；有默认值的参数不能设 required。

---

## 5. outputs 与 results

```yaml
outputs:
  - {name: bam, type: file, path: "{sample}.sorted.bam"}
  - {name: data, type: file, path: "*_fastqc/fastqc_data.txt", glob: true}

results:
  - id: bam
    path: "{sample}.sorted.bam"
    format: bam
    description: 排序后的比对文件
    primary: true
  - id: data
    path: "*_fastqc/fastqc_data.txt"
    format: txt
    description: FastQC 文本指标
    preview: false
    columns: []
```

- `outputs` 用于命令模板与路径解析；`results` 用于收集与报告展示。
- `results[].path` 支持 glob（`*`、`**`）；收集器取第一个匹配作为主文件。
- `preview: true` 会对 CSV/TSV 生成前 N 行预览（`report.preview_rows`）。
- `columns` 可限制预览列。

---

## 6. metrics

```yaml
metrics:
  - id: q30_after
    label: 过滤后 Q30
    type: percent         # int | float | percent | string | bool
    unit: "%"
    scale: 100            # 0.94 → 94
    round: 2
    required: false
    reference: ">= 80%"
    higher_is_better: true
    meaning: "过滤后质量值 ≥30 的碱基占比，反映清洗后 reads 的准确性。"  # 可选，覆盖自动生成的指标含义
    source:
      kind: json
      file: json          # results[].id，或相对 outdir 的 glob
      path: summary.after_filtering.q30_rate
```

### 6.1 source.kind

| kind | 参数 | 说明 |
|---|---|---|
| `json` | `file`, `path` | 按点号路径取 JSON；支持 `a.b[0].c` |
| `json_count` | `file`, `path` | 取 JSON 数组/对象的长度 |
| `regex` | `file`, `pattern`, `group` | 第一个匹配；group 可为数字或命名组 |
| `tsv` | `file`, `column`, `row`, `delimiter` | 按表头列名 + 0-based 行号取单元格 |
| `table` | `file`, `where`, `column`, `aggregate`, `delimiter` | CSV/TSV 过滤后聚合 |
| `files` | `file` (glob), `aggregate` | 文件数或文件总字节数 |
| `constant` | `value` | 常量 |
| `custom` | `handler`, `file`, `path` | 注册在 `results/metrics.py` 的 Python 解析器 |

`table` 的 `aggregate`：`count`、`fraction`、`sum`、`mean`、`min`、`max`。
`where` 使用安全的行级表达式，例如：

```yaml
source:
  kind: table
  file: gwas
  where: "P < 5e-8"
  aggregate: count
```

注意：列名含空格或 `|` 时可用于 `column`，但不能直接在 `where` 中作为标识符；需要更复杂条件时写自定义 parser。

### 6.2 类型与展示

- `percent` 显示为 `94.00%`；若原始值是 0-1 比例，用 `scale: 100`。
- `int` 显示千分位。
- `float` 使用 4 位有效数字，极端值转科学计数法。
- `string`/`bool` 直接展示（bool 为“是/否”）。
- 提取失败：值为 `None`，显示 `N/A`，报告中记录 `error`；`required: true` 会把 run 标为 `partial`。

---

## 7. interpretation

```yaml
interpretation:
  disclaimer: 本报告仅用于质控...
  rules:
    - id: low_q30
      when: q30_after < 80
      level: warning       # good | info | warning | critical
      title: Q30 偏低
      message: 过滤后 Q30 为 {q30_after}%。
      suggestion: 检查建库与测序质量。
  llm:
    enabled: false
    model: deepseek-v4-pro
    prompt_extra: ""
    max_tokens: 4096
```

- `when` 只允许：布尔运算、比较、算术、`abs/min/max/round/len/int/float/str/sum`、常量、指标名。
- 禁止属性访问、下标、推导式、lambda、导入、函数定义。
- `message` 用 `{metric_id}` 插值；缺失指标显示 `N/A`。
- 规则等级汇总：有 `critical` → `fail`；有 `warning` → `warn`；否则 `pass`。
- 规则表达式在加载时校验指标名；运行时会捕获求值错误并写入报告。
- `llm.enabled` 仅作为默认提示；实际是否调用由 CLI `--llm` 决定。

---

## 8. report 与三层报告格式

```yaml
report:
  title: 自定义标题
  include_previews: true
  preview_rows: 10
  language: zh
```

每次运行生成 `report.md` 与 `report.html`，统一采用**原理 → 结果 → 应用**三层结构：

```text
0. 一页速览      状态、质控结论、关键指标、主要规则结论
1. 原理层        工具定位 / 解决什么问题 / 核心原理 / 输入→处理→输出 / 适用组学与阶段
2. 结果层        运行信息 / 核心指标（含含义）/ 规则解读 / 结果文件 / 数据预览 / LLM 辅助解读
3. 应用层        适用场景 / 使用边界 / 上下游衔接 / 注意事项
4. 复现与追溯    命令、环境、stdout/stderr
5. 说明与限制    免责声明与阈值说明
```

**解释内容的来源**：默认由规则引擎从 spec 的 `summary`、`omics`、`stages`、
inputs/outputs、`params`、`metrics`、`rules`、`disclaimer` 确定性拼装，不调用 LLM，
也不编造生物学结论。需要更精确的表述时，可在 spec 中用 `explanation` 覆盖任意字段
（未覆盖的字段仍由规则引擎生成）：

```yaml
explanation:
  positioning: "fastp：一体化 FASTQ 质控与修剪工具。"
  problem: "解决接头污染、低质量碱基与重复读数问题。"
  mechanism: "单次扫描完成质量统计、接头识别、滑动窗口过滤与可选去重。"
  workflow: ["输入：原始 FASTQ", "处理：fastp 修剪与过滤", "输出：清洗后 FASTQ + JSON/HTML 报告"]
  use_cases: ["测序下机后的第一站质控与修剪。"]
  boundaries: ["阈值需按物种、文库类型与目标深度调整。"]
  upstream_downstream: "清洗后的 reads 可作为 bwa/STAR/salmon 的输入。"
  caveats: ["规则阈值是经验值，不构成生物学结论。"]
```

覆盖文本必须依据工具官方文档或论文人工审核；spec 中已有的 `homepage` / `docs` /
`citation` 会作为报告中的参考来源展示。门户工具页复用同一份三层解释，保证报告与目录一致。

---

## 9. 目录条目（CatalogTool）

```yaml
- id: fastp
  name: fastp
  summary: 一体化 FASTQ 质控与修剪
  aliases: []
  omics: [transcriptomics, genomics]
  stages: [qc_preprocessing]
  type: cli
  lang: C++
  license: MIT
  home: https://github.com/OpenGene/fastp
  repo: https://github.com/OpenGene/fastp
  docs: https://...
  publication: "..."
  install:
    bioconda: fastp
    pip: ...
    conda: ...
    container: quay.io/biocontainers/fastp
    url: ...
  io: {in: [fastq], out: [fastq, json, html]}
  platforms: [linux, macos]
  maturity: established      # emerging | established | legacy | unknown
  maintenance: active        # active | stable | dormant | unknown
  wrapper:
    status: runnable         # runnable | spec | planned | catalog_only
    spec: specs/fastp.yaml
  tags: [qc, trimming]
  review_status: curated     # curated | needs_review | llm_draft
```

- `omics`/`stages` 必须是 taxonomy 中存在的 id。
- `wrapper.status=runnable` 时必须有 `spec`，且 spec 文件必须存在；`catalog_only` 不应有 spec。
- 目录与 spec 的 `id` 必须一致；每个 spec 必须有对应目录条目。

---

## 10. 远程执行语义

SSH/SLURM 后端会在渲染前完成输入映射：

1. 在 `remote_root/<run_id>/` 下创建 `inputs/`、`outputs/`。
2. 本地存在的输入通过 tar-over-ssh 上传到 `inputs/<slot>/<basename>`；本地不存在的路径视为远程路径。
3. 命令/脚本中的 `{inputs.x}` 使用远程路径，`{outdir}` 使用 `remote_root/<run_id>/outputs`。
4. 执行完成后下载 `outputs/`、`stdout.log`、`stderr.log`、`exit_code`（SLURM 还会下载 `slurm.out/err`）。
5. 后续指标提取与报告生成始终在本地对下载后的输出执行。

约束：

- 需要系统 `ssh`/`scp` 可用；默认 `BatchMode=yes`，使用 key/agent，不支持密码交互。
- `remote_root` 中的 `~` 会先通过 `echo $HOME` 展开。
- 大输出全量下载可能很慢；可在配置中设 `fetch_outputs: false`，自行在远程分析结果。
- SLURM 运行时间超过 `timeout`/`max_wait` 会 `scancel` 并报错。

---

## 11. 校验与调试

```bash
biotools spec validate fastp
biotools spec validate --all
biotools spec render fastp -i r1=test.fq -p threads=4
biotools run fastp --dry-run -i r1=test.fq
biotools backend check local
```

常见错误：

| 错误 | 原因 |
|---|---|
| `unknown template reference` | 占位符引用了不存在的 input/output/param |
| `unknown placeholder` | 规则/spec 模板里有拼写错误 |
| `rule ... unknown metric` | 规则表达式引用了未定义指标 |
| `result file not found` | 输出路径与工具实际写出的文件名/目录不一致 |
| `value ... is not numeric` | 指标源抓到了字符串（例如带单位/百分比） |
| `input file not found` | local/mock 后端检查输入存在；远程路径请用 ssh/slurm |

---

## 12. 安全边界

- spec 是受信任的项目文件；**不要把不可信来源的 YAML 直接放进 `registry/specs`**。
- 命令模板只负责拼接受控参数；用户提供的参数会按类型校验并 shell quote。
- 规则表达式通过 AST 白名单求值，不能访问属性、导入模块或执行系统命令。
- 脚本型工具从环境变量 JSON 读取输入/参数，避免把用户值直接拼进 R/Python 代码。
- 远程后端使用系统 SSH 配置与密钥；项目不保存密码。
