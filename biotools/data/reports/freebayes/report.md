# FreeBayes 分析报告

> **Run ID** `20261204_131923_freebayes_freebayes` · **状态** 成功 · **质控结论** 通过  
> 工具 `freebayes` v1.3.10 · 后端 `local` · 样本 `freebayes`  
> 生成时间 2026-12-04T05:19:25+00:00 · 耗时 1.5 秒 · 解释来源 rule_engine

单倍型感知的贝叶斯变异检测工具

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 通过 |
| 触发规则 | 0 条 |
| 核心指标 | 1 项 |

**关键指标**

- 变异 VCF：**1**（参考 >= 1）

未触发警告或严重规则；请结合核心指标与结果文件综合判断。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

单倍型感知的贝叶斯变异检测工具

### 1.2 解决什么问题

FreeBayes面向基因组学数据，用于变异检测环节。单倍型感知的贝叶斯变异检测工具。

### 1.3 核心原理

以命令行调用方式运行，读取fasta、bam，产出结果文件。结果由 变异 VCF 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：reference（fasta）、bam（bam）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：vcf（file）、log（file）
4. 结果文件：vcf（变异检测结果 VCF）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 基因组学 |
| 分析阶段 | 变异检测 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://github.com/freebayes/freebayes
- 代码仓库：https://github.com/freebayes/freebayes

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | FreeBayes (`freebayes`) v1.3.10 |
| 运行 ID | `20261204_131923_freebayes_freebayes` |
| 样本 | freebayes |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-04T05:19:23+00:00 |
| 结束时间 | 2026-12-04T05:19:25+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/freebayes/runs/20261204_131923_freebayes_freebayes/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| reference | `/mnt/d/1.WorkDir/biotools/practice_runs/freebayes/inputs/reference/ecoli_ref.fna` | fasta | 4.5 MB |
| bam | `/mnt/d/1.WorkDir/biotools/practice_runs/freebayes/inputs/bam/ecoli_aligned.bam` | bam | 2.8 MB |

**参数**

| 参数 | 值 |
|---|---|

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 变异 VCF (`vcf_file`) | **1** | >= 1 | 变异检测结果 VCF 是否生成。 | - |

### 2.3 规则解读

所有内置规则均未触发。规则阈值是领域常用经验值，不应替代人工审查。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `vcf` | `/mnt/d/1.WorkDir/biotools/practice_runs/freebayes/runs/20261204_131923_freebayes_freebayes/outputs/freebayes.vcf` | vcf | 178.4 KB | 变异检测结果 VCF |

### 2.5 数据预览

#### `vcf`

不支持预览 .vcf

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261204_131923_freebayes_freebayes --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- 单倍型感知的贝叶斯变异检测工具
- 适用组学：基因组学；适用分析阶段：变异检测。
- 常见标签：variant、snp、haplotype。

### 3.2 使用边界

- 跨物种比对仅验证流程；真实变异检测需同源 BAM/参考。
- 触发「未生成 VCF」时需复核：检查 BAM 索引、参考 FASTA 与reads 格式。

### 3.3 上下游衔接

上游需提供fasta、bam输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run freebayes -i reference=/mnt/d/1.WorkDir/biotools/practice_runs/freebayes/inputs/reference/ecoli_ref.fna -i bam=/mnt/d/1.WorkDir/biotools/practice_runs/freebayes/inputs/bam/ecoli_aligned.bam --sample freebayes --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/freebayes/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/freebayes/runs/20261204_131923_freebayes_freebayes:/mnt/d/1.WorkDir/biotools/practice_runs/freebayes/runs/20261204_131923_freebayes_freebayes -v /mnt/d/1.WorkDir/biotools/practice_runs/freebayes/runs/20261204_131923_freebayes_freebayes/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/freebayes/runs/20261204_131923_freebayes_freebayes/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/freebayes/inputs/reference/ecoli_ref.fna:/mnt/d/1.WorkDir/biotools/practice_runs/freebayes/inputs/reference/ecoli_ref.fna -v /mnt/d/1.WorkDir/biotools/practice_runs/freebayes/inputs/bam/ecoli_aligned.bam:/mnt/d/1.WorkDir/biotools/practice_runs/freebayes/inputs/bam/ecoli_aligned.bam -v /mnt/d/1.WorkDir/biotools/practice_runs/freebayes/inputs/bam/ecoli_aligned.bam.bai:/mnt/d/1.WorkDir/biotools/practice_runs/freebayes/inputs/bam/ecoli_aligned.bam.bai -w /mnt/d/1.WorkDir/biotools/practice_runs/freebayes/runs/20261204_131923_freebayes_freebayes quay.io/biocontainers/freebayes:1.3.10--h3752d28_1 bash -lc 'samtools faidx /mnt/d/1.WorkDir/biotools/practice_runs/freebayes/inputs/reference/ecoli_ref.fna 2>> /mnt/d/1.WorkDir/biotools/practice_runs/freebayes/runs/20261204_131923_freebayes_freebayes/outputs/freebayes.log && freebayes -f /mnt/d/1.WorkDir/biotools/practice_runs/freebayes/inputs/reference/ecoli_ref.fna /mnt/d/1.WorkDir/biotools/practice_runs/freebayes/inputs/bam/ecoli_aligned.bam > /mnt/d/1.WorkDir/biotools/practice_runs/freebayes/runs/20261204_131923_freebayes_freebayes/outputs/freebayes.vcf 2>> /mnt/d/1.WorkDir/biotools/practice_runs/freebayes/runs/20261204_131923_freebayes_freebayes/outputs/freebayes.log'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/freebayes/runs/20261204_131923_freebayes_freebayes/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/freebayes/runs/20261204_131923_freebayes_freebayes/stderr.log`

## 5. 说明与限制

跨物种比对仅验证流程；真实变异检测需同源 BAM/参考。

- 指标由 `freebayes` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。