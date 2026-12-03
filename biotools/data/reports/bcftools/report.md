# BCFtools 分析报告

> **Run ID** `20261203_135502_bcftools_bcftools` · **状态** 成功 · **质控结论** 需关注  
> 工具 `bcftools` v1.21 · 后端 `local` · 样本 `bcftools`  
> 生成时间 2026-12-03T05:56:08+00:00 · 耗时 66.7 秒 · 解释来源 rule_engine

mpileup/call 变异检测，输出压缩 VCF、索引与 bcftools stats

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 需关注 |
| 触发规则 | 1 条 |
| 核心指标 | 3 项 |

**关键指标**

- 变异记录数：**0**（参考 >= 1）
- SNP 数：**0**
- Indel 数：**0**

**主要结论**

- **未检出变异**（warning）：bcftools 未输出任何变异记录。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

mpileup/call 变异检测，输出压缩 VCF、索引与 bcftools stats

### 1.2 解决什么问题

BCFtools面向基因组学、临床基因组学、群体遗传学数据，用于变异检测、变异注释与解读、质控与预处理环节。mpileup/call 变异检测，输出压缩 VCF、索引与 bcftools stats。

### 1.3 核心原理

以命令行调用方式运行，读取fasta、bam，产出结果文件；通过 threads、max_depth、min_mapping_quality、skip_indels 等参数控制处理行为。结果由 变异记录数、SNP 数、Indel 数 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：reference（fasta）、bam（bam）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：vcf（file）、index（file）、stats（file）
4. 结果文件：vcf（压缩 VCF）、index（VCF 索引）、stats（bcftools 统计）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 基因组学、临床基因组学、群体遗传学 |
| 分析阶段 | 变异检测、变异注释与解读、质控与预处理 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://samtools.github.io/bcftools/

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | BCFtools (`bcftools`) v1.21 |
| 运行 ID | `20261203_135502_bcftools_bcftools` |
| 样本 | bcftools |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-03T05:55:02+00:00 |
| 结束时间 | 2026-12-03T05:56:08+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/bcftools/runs/20261203_135502_bcftools_bcftools/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| reference | `/mnt/d/1.WorkDir/biotools/practice_runs/bcftools/inputs/reference/ecoli_ref.fna` | fasta | 4.5 MB |
| bam | `/mnt/d/1.WorkDir/biotools/practice_runs/bcftools/inputs/bam/SRR1039508_subset.bam` | bam | 630.6 KB |

**参数**

| 参数 | 值 |
|---|---|
| `threads` | 2 |
| `max_depth` | 100 |
| `min_mapping_quality` | 20 |
| `skip_indels` | False |

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 变异记录数 (`records`) | **0** | >= 1 | 变异记录数：从 stats 提取，参考阈值 >= 1，相关规则：未检出变异、仅检出 indel、变异数量异常偏多。 | - |
| SNP 数 (`snps`) | **0** | - | SNP 数：从 stats 提取，相关规则：仅检出 indel。 | - |
| Indel 数 (`indels`) | **0** | - | Indel 数：从 stats 提取。 | - |

### 2.3 规则解读

#### [warning] 未检出变异

bcftools 未输出任何变异记录。

**建议：** 检查覆盖度、比对质量、参考版本与 calling 参数。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `vcf` | `/mnt/d/1.WorkDir/biotools/practice_runs/bcftools/runs/20261203_135502_bcftools_bcftools/outputs/bcftools.bcf.vcf.gz` | vcf | 1.7 KB | 压缩 VCF |
| `index` | `/mnt/d/1.WorkDir/biotools/practice_runs/bcftools/runs/20261203_135502_bcftools_bcftools/outputs/bcftools.bcf.vcf.gz.tbi` | tbi | 72 B | VCF 索引 |
| `stats` | `/mnt/d/1.WorkDir/biotools/practice_runs/bcftools/runs/20261203_135502_bcftools_bcftools/outputs/bcftools_stats.txt` | txt | 3.4 KB | bcftools 统计 |

### 2.5 数据预览

本次运行未配置表格预览，或结果文件为空。

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261203_135502_bcftools_bcftools --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- mpileup/call 变异检测，输出压缩 VCF、索引与 bcftools stats
- 适用组学：基因组学、临床基因组学、群体遗传学；适用分析阶段：变异检测、变异注释与解读、质控与预处理。

### 3.2 使用边界

- bcftools stats 只汇总 VCF，不包含基因型质量、等位基因平衡与临床证据。
- 触发「未检出变异」时需复核：检查覆盖度、比对质量、参考版本与 calling 参数。
- 触发「变异数量异常偏多」时需复核：检查污染、重复区、比对质量与参考版本。

### 3.3 上下游衔接

上游需提供fasta、bam输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run bcftools -i reference=/mnt/d/1.WorkDir/biotools/practice_runs/bcftools/inputs/reference/ecoli_ref.fna -i bam=/mnt/d/1.WorkDir/biotools/practice_runs/bcftools/inputs/bam/SRR1039508_subset.bam -p threads=2 -p max_depth=100 -p min_mapping_quality=20 -p skip_indels=False --sample bcftools --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/bcftools/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/bcftools/runs/20261203_135502_bcftools_bcftools:/mnt/d/1.WorkDir/biotools/practice_runs/bcftools/runs/20261203_135502_bcftools_bcftools -v /mnt/d/1.WorkDir/biotools/practice_runs/bcftools/runs/20261203_135502_bcftools_bcftools/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/bcftools/runs/20261203_135502_bcftools_bcftools/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/bcftools/inputs/reference/ecoli_ref.fna:/mnt/d/1.WorkDir/biotools/practice_runs/bcftools/inputs/reference/ecoli_ref.fna -v /mnt/d/1.WorkDir/biotools/practice_runs/bcftools/inputs/bam/SRR1039508_subset.bam:/mnt/d/1.WorkDir/biotools/practice_runs/bcftools/inputs/bam/SRR1039508_subset.bam -w /mnt/d/1.WorkDir/biotools/practice_runs/bcftools/runs/20261203_135502_bcftools_bcftools quay.io/biocontainers/bcftools:1.21--h3a4d415_1 bash -lc 'bcftools mpileup -f /mnt/d/1.WorkDir/biotools/practice_runs/bcftools/inputs/reference/ecoli_ref.fna --threads 2 -d 100 -Q 20 -Ou /mnt/d/1.WorkDir/biotools/practice_runs/bcftools/inputs/bam/SRR1039508_subset.bam | bcftools call -mv -Oz --threads 2 -o /mnt/d/1.WorkDir/biotools/practice_runs/bcftools/runs/20261203_135502_bcftools_bcftools/outputs/bcftools.bcf.vcf.gz && bcftools index -t /mnt/d/1.WorkDir/biotools/practice_runs/bcftools/runs/20261203_135502_bcftools_bcftools/outputs/bcftools.bcf.vcf.gz && bcftools stats /mnt/d/1.WorkDir/biotools/practice_runs/bcftools/runs/20261203_135502_bcftools_bcftools/outputs/bcftools.bcf.vcf.gz > /mnt/d/1.WorkDir/biotools/practice_runs/bcftools/runs/20261203_135502_bcftools_bcftools/outputs/bcftools_stats.txt'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/bcftools/runs/20261203_135502_bcftools_bcftools/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/bcftools/runs/20261203_135502_bcftools_bcftools/stderr.log`

## 5. 说明与限制

bcftools stats 只汇总 VCF，不包含基因型质量、等位基因平衡与临床证据。

- 指标由 `bcftools` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。