# NanoPlot 分析报告

> **Run ID** `20261203_113224_nanoplot_nanoplot` · **状态** 成功 · **质控结论** 需关注  
> 工具 `nanoplot` v1.42.0 · 后端 `local` · 样本 `nanoplot`  
> 生成时间 2026-12-03T03:35:25+00:00 · 耗时 181.0 秒 · 解释来源 rule_engine

Oxford Nanopore/PacBio 长读长数据质控与可视化

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 需关注 |
| 触发规则 | 2 条 |
| 核心指标 | 5 项 |

**关键指标**

- 读长数：**11,563**（参考 >= 10,000）
- 平均读长质量：**23.6**（参考 >= 8）
- 平均读长：**181.4 bp**
- 读长 N50：**222**（参考 >= 1,000 bp）

**主要结论**

- **读长 N50 偏短**（warning）：读长 N50 为 222 bp。
- **总碱基数偏低**（warning）：总碱基数约 2097127 bp。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

Oxford Nanopore/PacBio 长读长数据质控与可视化

### 1.2 解决什么问题

NanoPlot面向基因组学、转录组学数据，用于质控与预处理、可视化环节。Oxford Nanopore/PacBio 长读长数据质控与可视化。

### 1.3 核心原理

以命令行调用方式运行，读取fastq，产出结果文件；通过 threads、max_length、min_length、N50 等参数控制处理行为。结果由 读长数、平均读长质量、平均读长、读长 N50、总碱基数 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：reads（fastq）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：stats（file）、html（file）
4. 结果文件：stats（长读长汇总指标）、html（NanoPlot 可视化报告）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 基因组学、转录组学 |
| 分析阶段 | 质控与预处理、可视化 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://github.com/wdecoster/NanoPlot

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | NanoPlot (`nanoplot`) v1.42.0 |
| 运行 ID | `20261203_113224_nanoplot_nanoplot` |
| 样本 | nanoplot |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-03T03:32:24+00:00 |
| 结束时间 | 2026-12-03T03:35:25+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/runs/20261203_113224_nanoplot_nanoplot/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| reads | `/mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/inputs/reads/R1.fastq.gz` | fastq | 1.3 MB |

**参数**

| 参数 | 值 |
|---|---|
| `threads` | 2 |
| `max_length` | - |
| `min_length` | - |
| `N50` | False |

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 读长数 (`reads`) | **11,563** | >= 10,000 | 读长数：从 stats 提取，参考阈值 >= 10,000，相关规则：读长数量偏少。 | - |
| 平均读长质量 (`mean_quality`) | **23.6** | >= 8 | 平均读长质量：从 stats 提取，参考阈值 >= 8，相关规则：平均读长质量偏低。 | - |
| 平均读长 (`mean_length`) | **181.4 bp** | - | 平均读长：从 stats 提取。 | bp |
| 读长 N50 (`n50`) | **222** | >= 1,000 bp | 读长 N50：从 stats 提取，参考阈值 >= 1,000 bp，相关规则：读长 N50 偏短。 | bp |
| 总碱基数 (`total_bases`) | **2,097,127** | - | 总碱基数：从 stats 提取，相关规则：总碱基数偏低。 | bp |

### 2.3 规则解读

#### [warning] 读长 N50 偏短

读长 N50 为 222 bp。

**建议：** 评估文库片段化与测序时长；短读长不利于重复区与结构变异解析。
#### [warning] 总碱基数偏低

总碱基数约 2097127 bp。

**建议：** 结合基因组大小估算覆盖度，必要时补测。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `stats` | `/mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/runs/20261203_113224_nanoplot_nanoplot/outputs/nanoplotNanoStats.txt` | txt | 794 B | 长读长汇总指标 |
| `html` | `/mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/runs/20261203_113224_nanoplot_nanoplot/outputs/nanoplotLengthvsQualityScatterPlot_dot.html` | html | 441.5 KB | NanoPlot 可视化报告 |

### 2.5 数据预览

本次运行未配置表格预览，或结果文件为空。

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261203_113224_nanoplot_nanoplot --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- Oxford Nanopore/PacBio 长读长数据质控与可视化
- 适用组学：基因组学、转录组学；适用分析阶段：质控与预处理、可视化。

### 3.2 使用边界

- Nanopore 质量分数与平台/化学版本强相关，阈值应随建库和 basecaller 版本调整。
- 触发「平均读长质量偏低」时需复核：检查测序批次与 basecalling 设置；低质量读长会降低组装与 SV 检测可靠性。
- 触发「读长 N50 偏短」时需复核：评估文库片段化与测序时长；短读长不利于重复区与结构变异解析。
- 触发「读长数量偏少」时需复核：确认目标覆盖度；低覆盖会影响组装连续性。
- 触发「总碱基数偏低」时需复核：结合基因组大小估算覆盖度，必要时补测。

### 3.3 上下游衔接

上游需提供fastq输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run nanoplot -i reads=/mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/inputs/reads/R1.fastq.gz -p threads=2 -p N50=False --sample nanoplot --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/runs/20261203_113224_nanoplot_nanoplot:/mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/runs/20261203_113224_nanoplot_nanoplot -v /mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/runs/20261203_113224_nanoplot_nanoplot/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/runs/20261203_113224_nanoplot_nanoplot/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/inputs/reads/R1.fastq.gz:/mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/inputs/reads/R1.fastq.gz -w /mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/runs/20261203_113224_nanoplot_nanoplot quay.io/biocontainers/nanoplot:1.42.0--pyhdfd78af_0 bash -lc 'NanoPlot --fastq /mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/inputs/reads/R1.fastq.gz -o /mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/runs/20261203_113224_nanoplot_nanoplot/outputs -t 2 --prefix nanoplot '
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/runs/20261203_113224_nanoplot_nanoplot/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/nanoplot/runs/20261203_113224_nanoplot_nanoplot/stderr.log`

## 5. 说明与限制

Nanopore 质量分数与平台/化学版本强相关，阈值应随建库和 basecaller 版本调整。

- 指标由 `nanoplot` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。