# BEDTools 分析报告

> **Run ID** `20261203_135850_bedtools_bedtools` · **状态** 成功 · **质控结论** 需关注  
> 工具 `bedtools` v2.31.1 · 后端 `local` · 样本 `bedtools`  
> 生成时间 2026-12-03T05:58:51+00:00 · 耗时 0.6 秒 · 解释来源 rule_engine

基因组区间交集、合并与覆盖统计；本封装运行 intersect

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 需关注 |
| 触发规则 | 2 条 |
| 核心指标 | 1 项 |

**关键指标**

- 交集记录数：**0**（参考 >= 1）

**主要结论**

- **未发现交集**（warning）：A 与 B 区间没有交集记录。
- **交集记录较少**（info）：仅 0 条交集记录。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

基因组区间交集、合并与覆盖统计；本封装运行 intersect

### 1.2 解决什么问题

BEDTools面向基因组学、表观组学、转录组学数据，用于比对与组装、表观遗传分析、变异注释与解读环节。基因组区间交集、合并与覆盖统计；本封装运行 intersect。

### 1.3 核心原理

以命令行调用方式运行，读取bed，产出结果文件；通过 wa、wb、fraction、sorted 等参数控制处理行为。结果由 交集记录数 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：a（bed）、b（bed）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：intersect（file）
4. 结果文件：intersect（交集区间表）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 基因组学、表观组学、转录组学 |
| 分析阶段 | 比对与组装、表观遗传分析、变异注释与解读 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://bedtools.readthedocs.io/

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | BEDTools (`bedtools`) v2.31.1 |
| 运行 ID | `20261203_135850_bedtools_bedtools` |
| 样本 | bedtools |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-03T05:58:50+00:00 |
| 结束时间 | 2026-12-03T05:58:51+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/bedtools/runs/20261203_135850_bedtools_bedtools/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| a | `/mnt/d/1.WorkDir/biotools/practice_runs/bedtools/inputs/a/bed_chrI.bed` | bed | 2.6 KB |
| b | `/mnt/d/1.WorkDir/biotools/practice_runs/bedtools/inputs/b/bed_chrII.bed` | bed | 2.5 KB |

**参数**

| 参数 | 值 |
|---|---|
| `wa` | True |
| `wb` | True |
| `fraction` | - |
| `sorted` | False |

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 交集记录数 (`hits`) | **0** | >= 1 | 交集记录数：从 intersect 提取，参考阈值 >= 1，相关规则：未发现交集、交集记录较少。 | - |

### 2.3 规则解读

#### [warning] 未发现交集

A 与 B 区间没有交集记录。

**建议：** 检查染色体命名（chr1 vs 1）、坐标体系（0-based/1-based）与排序状态。
#### [info] 交集记录较少

仅 0 条交集记录。

**建议：** 结合预期的 peak/区间数量判断是否正常；少量交集可能是生物学信号，也可能是格式问题。


### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `intersect` | `/mnt/d/1.WorkDir/biotools/practice_runs/bedtools/runs/20261203_135850_bedtools_bedtools/outputs/intersect.tsv` | tsv | 0 B | 交集区间表 |

### 2.5 数据预览

#### `intersect`

暂无可预览的数据行。

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261203_135850_bedtools_bedtools --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- 基因组区间交集、合并与覆盖统计；本封装运行 intersect
- 适用组学：基因组学、表观组学、转录组学；适用分析阶段：比对与组装、表观遗传分析、变异注释与解读。

### 3.2 使用边界

- 区间交集结果高度依赖染色体命名与坐标体系；跨来源 BED 文件必须先统一。
- 触发「未发现交集」时需复核：检查染色体命名（chr1 vs 1）、坐标体系（0-based/1-based）与排序状态。

### 3.3 上下游衔接

上游需提供bed输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run bedtools -i a=/mnt/d/1.WorkDir/biotools/practice_runs/bedtools/inputs/a/bed_chrI.bed -i b=/mnt/d/1.WorkDir/biotools/practice_runs/bedtools/inputs/b/bed_chrII.bed -p wa=True -p wb=True -p sorted=False --sample bedtools --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/bedtools/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/bedtools/runs/20261203_135850_bedtools_bedtools:/mnt/d/1.WorkDir/biotools/practice_runs/bedtools/runs/20261203_135850_bedtools_bedtools -v /mnt/d/1.WorkDir/biotools/practice_runs/bedtools/runs/20261203_135850_bedtools_bedtools/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/bedtools/runs/20261203_135850_bedtools_bedtools/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/bedtools/inputs/a/bed_chrI.bed:/mnt/d/1.WorkDir/biotools/practice_runs/bedtools/inputs/a/bed_chrI.bed -v /mnt/d/1.WorkDir/biotools/practice_runs/bedtools/inputs/b/bed_chrII.bed:/mnt/d/1.WorkDir/biotools/practice_runs/bedtools/inputs/b/bed_chrII.bed -w /mnt/d/1.WorkDir/biotools/practice_runs/bedtools/runs/20261203_135850_bedtools_bedtools quay.io/biocontainers/bedtools:2.31.1--h13024bc_3 bash -lc 'bedtools intersect -a /mnt/d/1.WorkDir/biotools/practice_runs/bedtools/inputs/a/bed_chrI.bed -b /mnt/d/1.WorkDir/biotools/practice_runs/bedtools/inputs/b/bed_chrII.bed -wa -wb > /mnt/d/1.WorkDir/biotools/practice_runs/bedtools/runs/20261203_135850_bedtools_bedtools/outputs/intersect.tsv'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/bedtools/runs/20261203_135850_bedtools_bedtools/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/bedtools/runs/20261203_135850_bedtools_bedtools/stderr.log`

## 5. 说明与限制

区间交集结果高度依赖染色体命名与坐标体系；跨来源 BED 文件必须先统一。

- 指标由 `bedtools` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。