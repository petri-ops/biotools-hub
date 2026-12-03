# BWA-MEM2 分析报告

> **Run ID** `20261203_174219_bwa-mem2_bwa-mem2` · **状态** 成功 · **质控结论** 通过  
> 工具 `bwa-mem2` v2.3 · 后端 `local` · 样本 `bwa-mem2`  
> 生成时间 2026-12-03T09:42:24+00:00 · 耗时 4.8 秒 · 解释来源 rule_engine

BWA-MEM 的高速多线程实现，用于短读参考基因组比对

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 通过 |
| 触发规则 | 0 条 |
| 核心指标 | 1 项 |

**关键指标**

- 比对 SAM：**1**（参考 >= 1）

未触发警告或严重规则；请结合核心指标与结果文件综合判断。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

BWA-MEM 的高速多线程实现，用于短读参考基因组比对

### 1.2 解决什么问题

BWA-MEM2面向基因组学数据，用于比对与组装环节。BWA-MEM 的高速多线程实现，用于短读参考基因组比对。

### 1.3 核心原理

以命令行调用方式运行，读取fasta、fastq，产出结果文件；通过 threads 等参数控制处理行为。结果由 比对 SAM 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：reference（fasta）、r1（fastq）、r2（fastq）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：sam（file）、index_log（file）、mem_log（file）
4. 结果文件：sam（比对结果 SAM）、mem_log（比对日志）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 基因组学 |
| 分析阶段 | 比对与组装 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://github.com/bwa-mem2/bwa-mem2
- 代码仓库：https://github.com/bwa-mem2/bwa-mem2

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | BWA-MEM2 (`bwa-mem2`) v2.3 |
| 运行 ID | `20261203_174219_bwa-mem2_bwa-mem2` |
| 样本 | bwa-mem2 |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-03T09:42:19+00:00 |
| 结束时间 | 2026-12-03T09:42:24+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/runs/20261203_174219_bwa-mem2_bwa-mem2/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| reference | `/mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/inputs/reference/ecoli_ref.fna` | fasta | 4.5 MB |
| r1 | `/mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/inputs/r1/R1.fastq.gz` | fastq | 1.3 MB |
| r2 | `/mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/inputs/r2/R2.fastq.gz` | fastq | 1.6 MB |

**参数**

| 参数 | 值 |
|---|---|
| `threads` | 2 |

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 比对 SAM (`alignment_sam`) | **1** | >= 1 | 比对结果 SAM 是否生成。 | - |

### 2.3 规则解读

所有内置规则均未触发。规则阈值是领域常用经验值，不应替代人工审查。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `sam` | `/mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/runs/20261203_174219_bwa-mem2_bwa-mem2/outputs/bwa-mem2.sam` | sam | 9.4 MB | 比对结果 SAM |
| `mem_log` | `/mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/runs/20261203_174219_bwa-mem2_bwa-mem2/outputs/bwa-mem2.log` | log | 3.5 KB | 比对日志 |

### 2.5 数据预览

本次运行未配置表格预览，或结果文件为空。

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261203_174219_bwa-mem2_bwa-mem2 --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- BWA-MEM 的高速多线程实现，用于短读参考基因组比对
- 适用组学：基因组学；适用分析阶段：比对与组装。
- 常见标签：alignment、short-read。

### 3.2 使用边界

- 镜像 tag 为 2.3，binary 自报版本 2.2.1；以镜像 tag 作为可追溯版本。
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
biotools run bwa-mem2 -i reference=/mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/inputs/reference/ecoli_ref.fna -i r1=/mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/inputs/r1/R1.fastq.gz -i r2=/mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/inputs/r2/R2.fastq.gz -p threads=2 --sample bwa-mem2 --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/runs/20261203_174219_bwa-mem2_bwa-mem2:/mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/runs/20261203_174219_bwa-mem2_bwa-mem2 -v /mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/runs/20261203_174219_bwa-mem2_bwa-mem2/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/runs/20261203_174219_bwa-mem2_bwa-mem2/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/inputs/reference/ecoli_ref.fna:/mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/inputs/reference/ecoli_ref.fna -v /mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/inputs/r1/R1.fastq.gz:/mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/inputs/r1/R1.fastq.gz -v /mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/inputs/r2/R2.fastq.gz:/mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/inputs/r2/R2.fastq.gz -w /mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/runs/20261203_174219_bwa-mem2_bwa-mem2 quay.io/biocontainers/bwa-mem2:2.3--he70b90d_0 bash -lc 'bwa-mem2 index /mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/inputs/reference/ecoli_ref.fna > /mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/runs/20261203_174219_bwa-mem2_bwa-mem2/outputs/index.log 2>&1 && bwa-mem2 mem -t 2 /mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/inputs/reference/ecoli_ref.fna /mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/inputs/r1/R1.fastq.gz /mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/inputs/r2/R2.fastq.gz > /mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/runs/20261203_174219_bwa-mem2_bwa-mem2/outputs/bwa-mem2.sam 2> /mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/runs/20261203_174219_bwa-mem2_bwa-mem2/outputs/bwa-mem2.log'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/runs/20261203_174219_bwa-mem2_bwa-mem2/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/bwa-mem2/runs/20261203_174219_bwa-mem2_bwa-mem2/stderr.log`

## 5. 说明与限制

镜像 tag 为 2.3，binary 自报版本 2.2.1；以镜像 tag 作为可追溯版本。

- 指标由 `bwa-mem2` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。