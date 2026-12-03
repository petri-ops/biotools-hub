# Chromap 分析报告

> **Run ID** `20261203_175724_chromap_chromap` · **状态** 成功 · **质控结论** 通过  
> 工具 `chromap` v0.3.2 · 后端 `local` · 样本 `chromap`  
> 生成时间 2026-12-03T09:57:27+00:00 · 耗时 3.2 秒 · 解释来源 rule_engine

快速短读比对与染色质可及性/构象分析工具

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 通过 |
| 触发规则 | 0 条 |
| 核心指标 | 1 项 |

**关键指标**

- 比对 BAM：**1**（参考 >= 1）

未触发警告或严重规则；请结合核心指标与结果文件综合判断。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

快速短读比对与染色质可及性/构象分析工具

### 1.2 解决什么问题

Chromap面向基因组学、表观组学数据，用于比对与组装环节。快速短读比对与染色质可及性/构象分析工具。

### 1.3 核心原理

以命令行调用方式运行，读取fasta、fastq，产出结果文件；通过 threads 等参数控制处理行为。结果由 比对 BAM 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：reference（fasta）、r1（fastq）、r2（fastq）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：bam（file）、log（file）
4. 结果文件：bam（比对结果 BAM）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 基因组学、表观组学 |
| 分析阶段 | 比对与组装 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://github.com/haowenz/chromap
- 代码仓库：https://github.com/haowenz/chromap

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | Chromap (`chromap`) v0.3.2 |
| 运行 ID | `20261203_175724_chromap_chromap` |
| 样本 | chromap |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-03T09:57:24+00:00 |
| 结束时间 | 2026-12-03T09:57:27+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/chromap/runs/20261203_175724_chromap_chromap/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| reference | `/mnt/d/1.WorkDir/biotools/practice_runs/chromap/inputs/reference/ecoli_ref.fna` | fasta | 4.5 MB |
| r1 | `/mnt/d/1.WorkDir/biotools/practice_runs/chromap/inputs/r1/R1.fastq.gz` | fastq | 1.3 MB |
| r2 | `/mnt/d/1.WorkDir/biotools/practice_runs/chromap/inputs/r2/R2.fastq.gz` | fastq | 1.6 MB |

**参数**

| 参数 | 值 |
|---|---|
| `threads` | 2 |

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 比对 BAM (`alignment_bam`) | **1** | >= 1 | 比对结果 BAM 是否生成。 | - |

### 2.3 规则解读

所有内置规则均未触发。规则阈值是领域常用经验值，不应替代人工审查。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `bam` | `/mnt/d/1.WorkDir/biotools/practice_runs/chromap/runs/20261203_175724_chromap_chromap/outputs/chromap.bam` | bam | 49.9 KB | 比对结果 BAM |

### 2.5 数据预览

本次运行未配置表格预览，或结果文件为空。

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261203_175724_chromap_chromap --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- 快速短读比对与染色质可及性/构象分析工具
- 适用组学：基因组学、表观组学；适用分析阶段：比对与组装。
- 常见标签：alignment、chromatin。

### 3.2 使用边界

- Chromap 面向染色质数据；普通 DNA-seq 仅用于流程验证。
- 触发「未生成 BAM」时需复核：检查参考索引与 reads 格式。

### 3.3 上下游衔接

上游需提供fasta、fastq输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run chromap -i reference=/mnt/d/1.WorkDir/biotools/practice_runs/chromap/inputs/reference/ecoli_ref.fna -i r1=/mnt/d/1.WorkDir/biotools/practice_runs/chromap/inputs/r1/R1.fastq.gz -i r2=/mnt/d/1.WorkDir/biotools/practice_runs/chromap/inputs/r2/R2.fastq.gz -p threads=2 --sample chromap --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/chromap/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/chromap/runs/20261203_175724_chromap_chromap:/mnt/d/1.WorkDir/biotools/practice_runs/chromap/runs/20261203_175724_chromap_chromap -v /mnt/d/1.WorkDir/biotools/practice_runs/chromap/runs/20261203_175724_chromap_chromap/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/chromap/runs/20261203_175724_chromap_chromap/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/chromap/inputs/reference/ecoli_ref.fna:/mnt/d/1.WorkDir/biotools/practice_runs/chromap/inputs/reference/ecoli_ref.fna -v /mnt/d/1.WorkDir/biotools/practice_runs/chromap/inputs/r1/R1.fastq.gz:/mnt/d/1.WorkDir/biotools/practice_runs/chromap/inputs/r1/R1.fastq.gz -v /mnt/d/1.WorkDir/biotools/practice_runs/chromap/inputs/r2/R2.fastq.gz:/mnt/d/1.WorkDir/biotools/practice_runs/chromap/inputs/r2/R2.fastq.gz -w /mnt/d/1.WorkDir/biotools/practice_runs/chromap/runs/20261203_175724_chromap_chromap quay.io/biocontainers/chromap:0.3.2--h077b44d_0 bash -lc 'chromap -i -r /mnt/d/1.WorkDir/biotools/practice_runs/chromap/inputs/reference/ecoli_ref.fna -o /mnt/d/1.WorkDir/biotools/practice_runs/chromap/runs/20261203_175724_chromap_chromap/outputs/ref.index > /mnt/d/1.WorkDir/biotools/practice_runs/chromap/runs/20261203_175724_chromap_chromap/outputs/index.log 2>&1 && chromap -x /mnt/d/1.WorkDir/biotools/practice_runs/chromap/runs/20261203_175724_chromap_chromap/outputs/ref.index -r /mnt/d/1.WorkDir/biotools/practice_runs/chromap/inputs/reference/ecoli_ref.fna -1 /mnt/d/1.WorkDir/biotools/practice_runs/chromap/inputs/r1/R1.fastq.gz -2 /mnt/d/1.WorkDir/biotools/practice_runs/chromap/inputs/r2/R2.fastq.gz -o /mnt/d/1.WorkDir/biotools/practice_runs/chromap/runs/20261203_175724_chromap_chromap/outputs/chromap.bam -t 2 > /mnt/d/1.WorkDir/biotools/practice_runs/chromap/runs/20261203_175724_chromap_chromap/outputs/chromap.log 2>&1'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/chromap/runs/20261203_175724_chromap_chromap/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/chromap/runs/20261203_175724_chromap_chromap/stderr.log`

## 5. 说明与限制

Chromap 面向染色质数据；普通 DNA-seq 仅用于流程验证。

- 指标由 `chromap` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。