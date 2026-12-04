# VCFtools 分析报告

> **Run ID** `20261204_131359_vcftools_vcftools` · **状态** 成功 · **质控结论** 通过  
> 工具 `vcftools` v0.1.17 · 后端 `local` · 样本 `vcftools`  
> 生成时间 2026-12-04T05:14:24+00:00 · 耗时 25.4 秒 · 解释来源 rule_engine

VCF 质控、过滤、统计与格式转换的经典工具

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 通过 |
| 触发规则 | 0 条 |
| 核心指标 | 1 项 |

**关键指标**

- 保留变异数：**1**（参考 >= 0）

未触发警告或严重规则；请结合核心指标与结果文件综合判断。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

VCF 质控、过滤、统计与格式转换的经典工具

### 1.2 解决什么问题

VCFtools面向基因组学数据，用于质控与预处理、变异检测环节。VCF 质控、过滤、统计与格式转换的经典工具。

### 1.3 核心原理

以命令行调用方式运行，读取vcf，产出结果文件；通过 min_qual、min_depth 等参数控制处理行为。结果由 保留变异数 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：vcf（vcf）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：filtered_vcf（file）、log（file）
4. 结果文件：filtered_vcf（过滤后 VCF）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 基因组学 |
| 分析阶段 | 质控与预处理、变异检测 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://vcftools.github.io/
- 代码仓库：https://github.com/vcftools/vcftools

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | VCFtools (`vcftools`) v0.1.17 |
| 运行 ID | `20261204_131359_vcftools_vcftools` |
| 样本 | vcftools |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-04T05:13:59+00:00 |
| 结束时间 | 2026-12-04T05:14:24+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/vcftools/runs/20261204_131359_vcftools_vcftools/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| vcf | `/mnt/d/1.WorkDir/biotools/practice_runs/vcftools/inputs/vcf/chr22.vcf` | vcf | 59.3 MB |

**参数**

| 参数 | 值 |
|---|---|
| `min_qual` | 20 |
| `min_depth` | 10 |

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 保留变异数 (`kept_variants`) | **1** | >= 0 | 过滤后 VCF 文件是否生成；实际位点数需从 VCF 正文统计。 | - |

### 2.3 规则解读

所有内置规则均未触发。规则阈值是领域常用经验值，不应替代人工审查。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `filtered_vcf` | `/mnt/d/1.WorkDir/biotools/practice_runs/vcftools/runs/20261204_131359_vcftools_vcftools/outputs/vcftools_filtered.recode.vcf` | vcf | 59.3 MB | 过滤后 VCF |

### 2.5 数据预览

本次运行未配置表格预览，或结果文件为空。

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261204_131359_vcftools_vcftools --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- VCF 质控、过滤、统计与格式转换的经典工具
- 适用组学：基因组学；适用分析阶段：质控与预处理、变异检测。
- 常见标签：vcf、filtering、qc。

### 3.2 使用边界

- 阈值需按测序深度与变异Calling流程调整。
- 触发「未生成过滤 VCF」时需复核：检查输入 VCF 格式与过滤阈值。

### 3.3 上下游衔接

上游需提供vcf输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run vcftools -i vcf=/mnt/d/1.WorkDir/biotools/practice_runs/vcftools/inputs/vcf/chr22.vcf -p min_qual=20 -p min_depth=10 --sample vcftools --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/vcftools/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/vcftools/runs/20261204_131359_vcftools_vcftools:/mnt/d/1.WorkDir/biotools/practice_runs/vcftools/runs/20261204_131359_vcftools_vcftools -v /mnt/d/1.WorkDir/biotools/practice_runs/vcftools/runs/20261204_131359_vcftools_vcftools/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/vcftools/runs/20261204_131359_vcftools_vcftools/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/vcftools/inputs/vcf/chr22.vcf:/mnt/d/1.WorkDir/biotools/practice_runs/vcftools/inputs/vcf/chr22.vcf -w /mnt/d/1.WorkDir/biotools/practice_runs/vcftools/runs/20261204_131359_vcftools_vcftools quay.io/biocontainers/vcftools:0.1.17--pl5321h077b44d_0 bash -lc 'vcftools --vcf /mnt/d/1.WorkDir/biotools/practice_runs/vcftools/inputs/vcf/chr22.vcf --minQ 20 --minDP 10 --recode --recode-INFO-all --out /mnt/d/1.WorkDir/biotools/practice_runs/vcftools/runs/20261204_131359_vcftools_vcftools/outputs/vcftools_filtered'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/vcftools/runs/20261204_131359_vcftools_vcftools/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/vcftools/runs/20261204_131359_vcftools_vcftools/stderr.log`

## 5. 说明与限制

阈值需按测序深度与变异Calling流程调整。

- 指标由 `vcftools` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。