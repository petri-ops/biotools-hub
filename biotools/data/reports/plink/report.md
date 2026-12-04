# PLINK 分析报告

> **Run ID** `20261204_160034_plink_plink` · **状态** 成功 · **质控结论** 通过  
> 工具 `plink` v1.90 · 后端 `local` · 样本 `plink`  
> 生成时间 2026-12-04T08:00:35+00:00 · 耗时 0.8 秒 · 解释来源 rule_engine

全基因组关联与群体遗传分析经典工具（PLINK 1.9）

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 通过 |
| 触发规则 | 0 条 |
| 核心指标 | 1 项 |

**关键指标**

- 频率表：**1**（参考 >= 1）

未触发警告或严重规则；请结合核心指标与结果文件综合判断。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

全基因组关联与群体遗传分析经典工具（PLINK 1.9）

### 1.2 解决什么问题

PLINK面向基因组学、群体遗传学数据，用于GWAS 与多基因评分、质控与预处理环节。全基因组关联与群体遗传分析经典工具（PLINK 1.9）。

### 1.3 核心原理

以命令行调用方式运行，读取bed、bim、fam，产出结果文件。结果由 频率表 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：bed（bed）、bim（bim）、fam（fam）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：freq（file）、log（file）
4. 结果文件：freq（等位基因频率表）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 基因组学、群体遗传学 |
| 分析阶段 | GWAS 与多基因评分、质控与预处理 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://www.cog-genomics.org/plink/1.9/
- 代码仓库：https://github.com/chrchang/plink-ng

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | PLINK (`plink`) v1.90 |
| 运行 ID | `20261204_160034_plink_plink` |
| 样本 | plink |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-04T08:00:34+00:00 |
| 结束时间 | 2026-12-04T08:00:35+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/plink/runs/20261204_160034_plink_plink/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| bed | `/mnt/d/1.WorkDir/biotools/practice_runs/plink/inputs/bed/chr22.bed` | bed | 3.6 MB |
| bim | `/mnt/d/1.WorkDir/biotools/practice_runs/plink/inputs/bim/chr22.bim` | bim | 178.8 KB |
| fam | `/mnt/d/1.WorkDir/biotools/practice_runs/plink/inputs/fam/chr22.fam` | fam | 61.1 KB |

**参数**

| 参数 | 值 |
|---|---|

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 频率表 (`freq_table`) | **1** | >= 1 | 等位基因频率表是否生成。 | - |

### 2.3 规则解读

所有内置规则均未触发。规则阈值是领域常用经验值，不应替代人工审查。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `freq` | `/mnt/d/1.WorkDir/biotools/practice_runs/plink/runs/20261204_160034_plink_plink/outputs/plink_freq.frq` | tsv | 495.3 KB | 等位基因频率表 |

### 2.5 数据预览

#### `freq`

不支持预览 .frq

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261204_160034_plink_plink --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- 全基因组关联与群体遗传分析经典工具（PLINK 1.9）
- 适用组学：基因组学、群体遗传学；适用分析阶段：GWAS 与多基因评分、质控与预处理。
- 常见标签：gwas、genotypes、plink。

### 3.2 使用边界

- 频率基于所给样本，群体解释需考虑采样设计。
- 触发「未生成频率表」时需复核：检查 .bed/.bim/.fam 三件套是否完整且同名。

### 3.3 上下游衔接

上游需提供bed、bim、fam输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run plink -i bed=/mnt/d/1.WorkDir/biotools/practice_runs/plink/inputs/bed/chr22.bed -i bim=/mnt/d/1.WorkDir/biotools/practice_runs/plink/inputs/bim/chr22.bim -i fam=/mnt/d/1.WorkDir/biotools/practice_runs/plink/inputs/fam/chr22.fam --sample plink --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/plink/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/plink/runs/20261204_160034_plink_plink:/mnt/d/1.WorkDir/biotools/practice_runs/plink/runs/20261204_160034_plink_plink -v /mnt/d/1.WorkDir/biotools/practice_runs/plink/runs/20261204_160034_plink_plink/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/plink/runs/20261204_160034_plink_plink/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/plink/inputs/bed/chr22.bed:/mnt/d/1.WorkDir/biotools/practice_runs/plink/inputs/bed/chr22.bed -v /mnt/d/1.WorkDir/biotools/practice_runs/plink/inputs/bim/chr22.bim:/mnt/d/1.WorkDir/biotools/practice_runs/plink/inputs/bim/chr22.bim -v /mnt/d/1.WorkDir/biotools/practice_runs/plink/inputs/fam/chr22.fam:/mnt/d/1.WorkDir/biotools/practice_runs/plink/inputs/fam/chr22.fam -w /mnt/d/1.WorkDir/biotools/practice_runs/plink/runs/20261204_160034_plink_plink quay.io/biocontainers/plink:1.90--hb500b64_0 bash -lc 'cp /mnt/d/1.WorkDir/biotools/practice_runs/plink/inputs/bed/chr22.bed /mnt/d/1.WorkDir/biotools/practice_runs/plink/runs/20261204_160034_plink_plink/outputs/data.bed && cp /mnt/d/1.WorkDir/biotools/practice_runs/plink/inputs/bim/chr22.bim /mnt/d/1.WorkDir/biotools/practice_runs/plink/runs/20261204_160034_plink_plink/outputs/data.bim && cp /mnt/d/1.WorkDir/biotools/practice_runs/plink/inputs/fam/chr22.fam /mnt/d/1.WorkDir/biotools/practice_runs/plink/runs/20261204_160034_plink_plink/outputs/data.fam && plink --bfile /mnt/d/1.WorkDir/biotools/practice_runs/plink/runs/20261204_160034_plink_plink/outputs/data --freq --out /mnt/d/1.WorkDir/biotools/practice_runs/plink/runs/20261204_160034_plink_plink/outputs/plink_freq > /mnt/d/1.WorkDir/biotools/practice_runs/plink/runs/20261204_160034_plink_plink/outputs/plink.log 2>&1'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/plink/runs/20261204_160034_plink_plink/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/plink/runs/20261204_160034_plink_plink/stderr.log`

## 5. 说明与限制

频率基于所给样本，群体解释需考虑采样设计。

- 指标由 `plink` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。