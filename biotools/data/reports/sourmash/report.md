# sourmash 分析报告

> **Run ID** `20261204_164439_sourmash_sourmash` · **状态** 成功 · **质控结论** 通过  
> 工具 `sourmash` v4.9.4 · 后端 `local` · 样本 `sourmash`  
> 生成时间 2026-12-04T08:44:41+00:00 · 耗时 1.9 秒 · 解释来源 rule_engine

快速 k-mer 签名计算、比较与基因组相似性检索

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 通过 |
| 触发规则 | 0 条 |
| 核心指标 | 1 项 |

**关键指标**

- 签名文件：**1**（参考 >= 1）

未触发警告或严重规则；请结合核心指标与结果文件综合判断。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

快速 k-mer 签名计算、比较与基因组相似性检索

### 1.2 解决什么问题

sourmash面向基因组学、微生物组学数据，用于质控与预处理、基准评测与质量控制环节。快速 k-mer 签名计算、比较与基因组相似性检索。

### 1.3 核心原理

以命令行调用方式运行，读取fasta，产出结果文件。结果由 签名文件 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：sequence（fasta）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：signature（file）、log（file）
4. 结果文件：signature（sourmash 签名文件）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 基因组学、微生物组学 |
| 分析阶段 | 质控与预处理、基准评测与质量控制 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://sourmash.readthedocs.io/
- 代码仓库：https://github.com/dib-lab/sourmash

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | sourmash (`sourmash`) v4.9.4 |
| 运行 ID | `20261204_164439_sourmash_sourmash` |
| 样本 | sourmash |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-04T08:44:39+00:00 |
| 结束时间 | 2026-12-04T08:44:41+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/sourmash/runs/20261204_164439_sourmash_sourmash/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| sequence | `/mnt/d/1.WorkDir/biotools/practice_runs/sourmash/inputs/sequence/ecoli_ref.fna` | fasta | 4.5 MB |

**参数**

| 参数 | 值 |
|---|---|

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 签名文件 (`signature_file`) | **1** | >= 1 | sourmash 签名文件是否生成。 | - |

### 2.3 规则解读

所有内置规则均未触发。规则阈值是领域常用经验值，不应替代人工审查。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `signature` | `/mnt/d/1.WorkDir/biotools/practice_runs/sourmash/runs/20261204_164439_sourmash_sourmash/outputs/sourmash.sig` | sig | 16.7 KB | sourmash 签名文件 |

### 2.5 数据预览

本次运行未配置表格预览，或结果文件为空。

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261204_164439_sourmash_sourmash --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- 快速 k-mer 签名计算、比较与基因组相似性检索
- 适用组学：基因组学、微生物组学；适用分析阶段：质控与预处理、基准评测与质量控制。
- 常见标签：kmer、sketch、similarity。

### 3.2 使用边界

- 签名比较需同类 k-mer 参数与合适的规模。
- 触发「未生成签名」时需复核：检查 FASTA 格式与 k-mer 参数。

### 3.3 上下游衔接

上游需提供fasta输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run sourmash -i sequence=/mnt/d/1.WorkDir/biotools/practice_runs/sourmash/inputs/sequence/ecoli_ref.fna --sample sourmash --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/sourmash/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/sourmash/runs/20261204_164439_sourmash_sourmash:/mnt/d/1.WorkDir/biotools/practice_runs/sourmash/runs/20261204_164439_sourmash_sourmash -v /mnt/d/1.WorkDir/biotools/practice_runs/sourmash/runs/20261204_164439_sourmash_sourmash/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/sourmash/runs/20261204_164439_sourmash_sourmash/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/sourmash/inputs/sequence/ecoli_ref.fna:/mnt/d/1.WorkDir/biotools/practice_runs/sourmash/inputs/sequence/ecoli_ref.fna -w /mnt/d/1.WorkDir/biotools/practice_runs/sourmash/runs/20261204_164439_sourmash_sourmash quay.io/biocontainers/sourmash:4.9.4--hdfd78af_0 bash -lc 'sourmash sketch dna -p k=21,num=1000 --name sourmash -o /mnt/d/1.WorkDir/biotools/practice_runs/sourmash/runs/20261204_164439_sourmash_sourmash/outputs/sourmash.sig /mnt/d/1.WorkDir/biotools/practice_runs/sourmash/inputs/sequence/ecoli_ref.fna > /mnt/d/1.WorkDir/biotools/practice_runs/sourmash/runs/20261204_164439_sourmash_sourmash/outputs/sourmash.log 2>&1'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/sourmash/runs/20261204_164439_sourmash_sourmash/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/sourmash/runs/20261204_164439_sourmash_sourmash/stderr.log`

## 5. 说明与限制

签名比较需同类 k-mer 参数与合适的规模。

- 指标由 `sourmash` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。