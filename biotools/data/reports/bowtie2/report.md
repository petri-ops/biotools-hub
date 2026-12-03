# Bowtie 2 分析报告

> **Run ID** `20261203_174214_bowtie2_bowtie2` · **状态** 成功 · **质控结论** 通过  
> 工具 `bowtie2` v2.5.5 · 后端 `local` · 样本 `bowtie2`  
> 生成时间 2026-12-03T09:42:18+00:00 · 耗时 3.8 秒 · 解释来源 rule_engine

短读序列到参考基因组的快速比对工具

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 通过 |
| 触发规则 | 0 条 |
| 核心指标 | 2 项 |

**关键指标**

- 比对 SAM：**1**（参考 >= 1）
- 比对 reads：**N/A**（参考 >= 0）

未触发警告或严重规则；请结合核心指标与结果文件综合判断。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

短读序列到参考基因组的快速比对工具

### 1.2 解决什么问题

Bowtie 2面向基因组学、转录组学数据，用于比对与组装环节。短读序列到参考基因组的快速比对工具。

### 1.3 核心原理

以命令行调用方式运行，读取fasta、fastq，产出结果文件；通过 threads 等参数控制处理行为。结果由 比对 SAM、比对 reads 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：reference（fasta）、r1（fastq）、r2（fastq）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：sam（file）、index_log（file）、bowtie2_log（file）
4. 结果文件：sam（比对结果 SAM）、bowtie2_log（比对统计日志）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 基因组学、转录组学 |
| 分析阶段 | 比对与组装 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://bowtie-bio.sourceforge.net/bowtie2/
- 代码仓库：https://github.com/BenLangmead/bowtie2

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | Bowtie 2 (`bowtie2`) v2.5.5 |
| 运行 ID | `20261203_174214_bowtie2_bowtie2` |
| 样本 | bowtie2 |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-03T09:42:14+00:00 |
| 结束时间 | 2026-12-03T09:42:18+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/runs/20261203_174214_bowtie2_bowtie2/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| reference | `/mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/inputs/reference/ecoli_ref.fna` | fasta | 4.5 MB |
| r1 | `/mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/inputs/r1/R1.fastq.gz` | fastq | 1.3 MB |
| r2 | `/mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/inputs/r2/R2.fastq.gz` | fastq | 1.6 MB |

**参数**

| 参数 | 值 |
|---|---|
| `threads` | 2 |

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 比对 SAM (`alignment_sam`) | **1** | >= 1 | 比对结果 SAM 是否生成。 | - |
| 比对 reads (`aligned_reads`) | **N/A** | >= 0 | bowtie2 日志中的总 reads 数。 | 未提取：pattern not found in bowtie2.log |

### 2.3 规则解读

所有内置规则均未触发。规则阈值是领域常用经验值，不应替代人工审查。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `sam` | `/mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/runs/20261203_174214_bowtie2_bowtie2/outputs/bowtie2.sam` | sam | 9.3 MB | 比对结果 SAM |
| `bowtie2_log` | `/mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/runs/20261203_174214_bowtie2_bowtie2/outputs/bowtie2.log` | log | 594 B | 比对统计日志 |

### 2.5 数据预览

本次运行未配置表格预览，或结果文件为空。

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261203_174214_bowtie2_bowtie2 --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- 短读序列到参考基因组的快速比对工具
- 适用组学：基因组学、转录组学；适用分析阶段：比对与组装。
- 常见标签：alignment、short-read。

### 3.2 使用边界

- 跨物种参考会导致低比对率；此处仅验证流程。
- 触发「未生成 SAM」时需复核：检查参考 FASTA 与 reads 格式。

### 3.3 上下游衔接

上游需提供fasta、fastq输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run bowtie2 -i reference=/mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/inputs/reference/ecoli_ref.fna -i r1=/mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/inputs/r1/R1.fastq.gz -i r2=/mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/inputs/r2/R2.fastq.gz -p threads=2 --sample bowtie2 --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/runs/20261203_174214_bowtie2_bowtie2:/mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/runs/20261203_174214_bowtie2_bowtie2 -v /mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/runs/20261203_174214_bowtie2_bowtie2/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/runs/20261203_174214_bowtie2_bowtie2/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/inputs/reference/ecoli_ref.fna:/mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/inputs/reference/ecoli_ref.fna -v /mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/inputs/r1/R1.fastq.gz:/mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/inputs/r1/R1.fastq.gz -v /mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/inputs/r2/R2.fastq.gz:/mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/inputs/r2/R2.fastq.gz -w /mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/runs/20261203_174214_bowtie2_bowtie2 quay.io/biocontainers/bowtie2:2.5.5--h63e9258_2 bash -lc 'bowtie2-build /mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/inputs/reference/ecoli_ref.fna /mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/runs/20261203_174214_bowtie2_bowtie2/outputs/ref_index > /mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/runs/20261203_174214_bowtie2_bowtie2/outputs/index.log 2>&1 && bowtie2 -x /mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/runs/20261203_174214_bowtie2_bowtie2/outputs/ref_index -1 /mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/inputs/r1/R1.fastq.gz -2 /mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/inputs/r2/R2.fastq.gz -p 2 -S /mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/runs/20261203_174214_bowtie2_bowtie2/outputs/bowtie2.sam > /mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/runs/20261203_174214_bowtie2_bowtie2/outputs/bowtie2.log 2>&1'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/runs/20261203_174214_bowtie2_bowtie2/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/bowtie2/runs/20261203_174214_bowtie2_bowtie2/stderr.log`

## 5. 说明与限制

跨物种参考会导致低比对率；此处仅验证流程。

- 指标由 `bowtie2` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。