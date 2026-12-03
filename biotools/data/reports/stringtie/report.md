# StringTie 分析报告

> **Run ID** `20261203_205516_stringtie_stringtie` · **状态** 成功 · **质控结论** 通过  
> 工具 `stringtie` v3.0.3 · 后端 `local` · 样本 `stringtie`  
> 生成时间 2026-12-03T12:55:17+00:00 · 耗时 0.7 秒 · 解释来源 rule_engine

从 RNA-seq 比对结果进行转录本组装与表达定量

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 通过 |
| 触发规则 | 0 条 |
| 核心指标 | 1 项 |

**关键指标**

- 转录本 GTF：**1**（参考 >= 1）

未触发警告或严重规则；请结合核心指标与结果文件综合判断。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

从 RNA-seq 比对结果进行转录本组装与表达定量

### 1.2 解决什么问题

StringTie面向转录组学数据，用于定量、比对与组装环节。从 RNA-seq 比对结果进行转录本组装与表达定量。

### 1.3 核心原理

以命令行调用方式运行，读取bam、gtf，产出结果文件；通过 threads 等参数控制处理行为。结果由 转录本 GTF 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：bam（bam）、gtf（gtf）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：gtf（file）、log（file）
4. 结果文件：gtf（组装转录本 GTF）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 转录组学 |
| 分析阶段 | 定量、比对与组装 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://ccb.jhu.edu/software/stringtie/
- 代码仓库：https://github.com/gpertea/stringtie

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | StringTie (`stringtie`) v3.0.3 |
| 运行 ID | `20261203_205516_stringtie_stringtie` |
| 样本 | stringtie |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-03T12:55:16+00:00 |
| 结束时间 | 2026-12-03T12:55:17+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/stringtie/runs/20261203_205516_stringtie_stringtie/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| bam | `/mnt/d/1.WorkDir/biotools/practice_runs/stringtie/inputs/bam/SRR1039508_subset.bam` | bam | 630.6 KB |
| gtf | `/mnt/d/1.WorkDir/biotools/practice_runs/stringtie/inputs/gtf/Homo_sapiens.GRCh37.75_subset.gtf` | gtf | 262.8 KB |

**参数**

| 参数 | 值 |
|---|---|
| `threads` | 2 |

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 转录本 GTF (`transcripts_gtf`) | **1** | >= 1 | 组装转录本文件是否生成。 | - |

### 2.3 规则解读

所有内置规则均未触发。规则阈值是领域常用经验值，不应替代人工审查。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `gtf` | `/mnt/d/1.WorkDir/biotools/practice_runs/stringtie/runs/20261203_205516_stringtie_stringtie/outputs/stringtie_transcripts.gtf` | gtf | 49.0 KB | 组装转录本 GTF |

### 2.5 数据预览

本次运行未配置表格预览，或结果文件为空。

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261203_205516_stringtie_stringtie --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- 从 RNA-seq 比对结果进行转录本组装与表达定量
- 适用组学：转录组学；适用分析阶段：定量、比对与组装。
- 常见标签：assembly、quantification、rna-seq。

### 3.2 使用边界

- 转录本组装依赖注释质量与测序深度。
- 触发「未生成转录本 GTF」时需复核：检查 BAM 与参考 GTF。

### 3.3 上下游衔接

上游需提供bam、gtf输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run stringtie -i bam=/mnt/d/1.WorkDir/biotools/practice_runs/stringtie/inputs/bam/SRR1039508_subset.bam -i gtf=/mnt/d/1.WorkDir/biotools/practice_runs/stringtie/inputs/gtf/Homo_sapiens.GRCh37.75_subset.gtf -p threads=2 --sample stringtie --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/stringtie/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/stringtie/runs/20261203_205516_stringtie_stringtie:/mnt/d/1.WorkDir/biotools/practice_runs/stringtie/runs/20261203_205516_stringtie_stringtie -v /mnt/d/1.WorkDir/biotools/practice_runs/stringtie/runs/20261203_205516_stringtie_stringtie/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/stringtie/runs/20261203_205516_stringtie_stringtie/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/stringtie/inputs/bam/SRR1039508_subset.bam:/mnt/d/1.WorkDir/biotools/practice_runs/stringtie/inputs/bam/SRR1039508_subset.bam -v /mnt/d/1.WorkDir/biotools/practice_runs/stringtie/inputs/bam/SRR1039508_subset.bam.bai:/mnt/d/1.WorkDir/biotools/practice_runs/stringtie/inputs/bam/SRR1039508_subset.bam.bai -v /mnt/d/1.WorkDir/biotools/practice_runs/stringtie/inputs/gtf/Homo_sapiens.GRCh37.75_subset.gtf:/mnt/d/1.WorkDir/biotools/practice_runs/stringtie/inputs/gtf/Homo_sapiens.GRCh37.75_subset.gtf -w /mnt/d/1.WorkDir/biotools/practice_runs/stringtie/runs/20261203_205516_stringtie_stringtie quay.io/biocontainers/stringtie:3.0.3--h29c0135_0 bash -lc 'stringtie /mnt/d/1.WorkDir/biotools/practice_runs/stringtie/inputs/bam/SRR1039508_subset.bam -G /mnt/d/1.WorkDir/biotools/practice_runs/stringtie/inputs/gtf/Homo_sapiens.GRCh37.75_subset.gtf -o /mnt/d/1.WorkDir/biotools/practice_runs/stringtie/runs/20261203_205516_stringtie_stringtie/outputs/stringtie_transcripts.gtf -p 2 -l stringtie > /mnt/d/1.WorkDir/biotools/practice_runs/stringtie/runs/20261203_205516_stringtie_stringtie/outputs/stringtie.log 2>&1'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/stringtie/runs/20261203_205516_stringtie_stringtie/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/stringtie/runs/20261203_205516_stringtie_stringtie/stderr.log`

## 5. 说明与限制

转录本组装依赖注释质量与测序深度。

- 指标由 `stringtie` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。