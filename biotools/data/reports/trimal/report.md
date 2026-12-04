# trimAl 分析报告

> **Run ID** `20261204_151614_trimal_trimal` · **状态** 成功 · **质控结论** 通过  
> 工具 `trimal` v1.5.1 · 后端 `local` · 样本 `trimal`  
> 生成时间 2026-12-04T07:16:26+00:00 · 耗时 11.5 秒 · 解释来源 rule_engine

多序列比对的自动修剪与质量过滤

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 通过 |
| 触发规则 | 0 条 |
| 核心指标 | 1 项 |

**关键指标**

- 修剪后比对：**1**（参考 >= 1）

未触发警告或严重规则；请结合核心指标与结果文件综合判断。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

多序列比对的自动修剪与质量过滤

### 1.2 解决什么问题

trimAl面向基因组学、evolution数据，用于质控与预处理、系统发育分析环节。多序列比对的自动修剪与质量过滤。

### 1.3 核心原理

以命令行调用方式运行，读取fasta，产出结果文件。结果由 修剪后比对 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：alignment（fasta）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：trimmed（file）
4. 结果文件：trimmed（修剪后多序列比对）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 基因组学、evolution |
| 分析阶段 | 质控与预处理、系统发育分析 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://github.com/inab/trimal
- 代码仓库：https://github.com/inab/trimal

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | trimAl (`trimal`) v1.5.1 |
| 运行 ID | `20261204_151614_trimal_trimal` |
| 样本 | trimal |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-04T07:16:14+00:00 |
| 结束时间 | 2026-12-04T07:16:26+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/trimal/runs/20261204_151614_trimal_trimal/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| alignment | `/mnt/d/1.WorkDir/biotools/practice_runs/trimal/inputs/alignment/protein_msa.fa` | fasta | 7.8 KB |

**参数**

| 参数 | 值 |
|---|---|

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 修剪后比对 (`trimmed_alignment`) | **1** | >= 1 | 修剪后的比对文件是否生成。 | - |

### 2.3 规则解读

所有内置规则均未触发。规则阈值是领域常用经验值，不应替代人工审查。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `trimmed` | `/mnt/d/1.WorkDir/biotools/practice_runs/trimal/runs/20261204_151614_trimal_trimal/outputs/trimal_trimmed.fa` | fasta | 1.9 KB | 修剪后多序列比对 |

### 2.5 数据预览

本次运行未配置表格预览，或结果文件为空。

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261204_151614_trimal_trimal --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- 多序列比对的自动修剪与质量过滤
- 适用组学：基因组学、evolution；适用分析阶段：质控与预处理、系统发育分析。
- 常见标签：msa、trimming。

### 3.2 使用边界

- automated1 适用于蛋白比对；核酸比对建议手动调参。
- 触发「未生成修剪比对」时需复核：检查输入是否为有效多序列比对。

### 3.3 上下游衔接

上游需提供fasta输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run trimal -i alignment=/mnt/d/1.WorkDir/biotools/practice_runs/trimal/inputs/alignment/protein_msa.fa --sample trimal --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/trimal/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/trimal/runs/20261204_151614_trimal_trimal:/mnt/d/1.WorkDir/biotools/practice_runs/trimal/runs/20261204_151614_trimal_trimal -v /mnt/d/1.WorkDir/biotools/practice_runs/trimal/runs/20261204_151614_trimal_trimal/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/trimal/runs/20261204_151614_trimal_trimal/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/trimal/inputs/alignment/protein_msa.fa:/mnt/d/1.WorkDir/biotools/practice_runs/trimal/inputs/alignment/protein_msa.fa -w /mnt/d/1.WorkDir/biotools/practice_runs/trimal/runs/20261204_151614_trimal_trimal quay.io/biocontainers/trimal:1.5.1--h9948957_0 bash -lc 'trimal -in /mnt/d/1.WorkDir/biotools/practice_runs/trimal/inputs/alignment/protein_msa.fa -out /mnt/d/1.WorkDir/biotools/practice_runs/trimal/runs/20261204_151614_trimal_trimal/outputs/trimal_trimmed.fa -automated1'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/trimal/runs/20261204_151614_trimal_trimal/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/trimal/runs/20261204_151614_trimal_trimal/stderr.log`

## 5. 说明与限制

automated1 适用于蛋白比对；核酸比对建议手动调参。

- 指标由 `trimal` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。