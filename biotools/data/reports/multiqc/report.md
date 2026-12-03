# MultiQC 分析报告

> **Run ID** `20261203_140150_multiqc_multiqc` · **状态** 成功 · **质控结论** 通过  
> 工具 `multiqc` v1.21 · 后端 `local` · 样本 `multiqc`  
> 生成时间 2026-12-03T06:01:52+00:00 · 耗时 2.3 秒 · 解释来源 rule_engine

汇总多个 QC/分析工具日志为统一交互式 HTML 报告

## 0. 一页速览

| 项目 | 内容 |
|---|---|
| 状态 | 成功 |
| 质控结论 | 通过 |
| 触发规则 | 0 条 |
| 核心指标 | 3 项 |

**关键指标**

- 纳入样本数：**2**（参考 >= 1）
- 检测到的模块数：**N/A**（参考 >= 1）
- 图表组数：**N/A**

未触发警告或严重规则；请结合核心指标与结果文件综合判断。

---

## 1. 原理层：这个工具是什么、怎么工作

### 1.1 工具定位

汇总多个 QC/分析工具日志为统一交互式 HTML 报告

### 1.2 解决什么问题

MultiQC面向基因组学、转录组学、表观组学、蛋白质组学、代谢组学、宏基因组学数据，用于质控与预处理、报告与交付、基准评测与质量控制环节。汇总多个 QC/分析工具日志为统一交互式 HTML 报告。

### 1.3 核心原理

以命令行调用方式运行，读取输入数据，产出结果文件；通过 filename、title、force、ignore_samples 等参数控制处理行为。结果由 纳入样本数、检测到的模块数、图表组数 等指标刻画，判定依据来自 spec 中声明的解读规则。

### 1.4 输入 → 处理 → 输出

1. 输入：analysis_dir（dir）
2. 处理：命令行调用，使用 spec 声明的命令模板
3. 输出：html（file）、data_json（file）、general_stats（file）
4. 结果文件：html（汇总 HTML 报告）、data_json（MultiQC 原始数据）、general_stats（通用统计表）

### 1.5 适用组学与分析阶段

| 维度 | 覆盖范围 |
|---|---|
| 组学 | 基因组学、转录组学、表观组学、蛋白质组学、代谢组学、宏基因组学 |
| 分析阶段 | 质控与预处理、报告与交付、基准评测与质量控制 |
| 工具类型 | 命令行工具 |

**参考来源**

- 项目主页：https://multiqc.info/

---

## 2. 结果层：本次运行得到了什么

### 2.1 运行信息

| 项目 | 内容 |
|---|---|
| 工具 | MultiQC (`multiqc`) v1.21 |
| 运行 ID | `20261203_140150_multiqc_multiqc` |
| 样本 | multiqc |
| 后端 | local |
| 状态 | 成功 |
| 开始时间 | 2026-12-03T06:01:50+00:00 |
| 结束时间 | 2026-12-03T06:01:52+00:00 |
| 退出码 | 0 |
| 输出目录 | `/mnt/d/1.WorkDir/biotools/practice_runs/multiqc/runs/20261203_140150_multiqc_multiqc/outputs` |

**输入**

| 名称 | 路径 | 格式 | 大小 |
|---|---|---|---|
| analysis_dir | `/mnt/d/1.WorkDir/biotools/practice_runs/multiqc/inputs/analysis_dir/quants` | - | - |

**参数**

| 参数 | 值 |
|---|---|
| `filename` | multiqc |
| `title` | - |
| `force` | True |
| `ignore_samples` | - |

### 2.2 核心指标

| 指标 | 数值 | 参考/阈值 | 含义 | 说明 |
|---|---|---|---|---|
| 纳入样本数 (`samples`) | **2** | >= 1 | 纳入样本数：从 general_stats 提取，参考阈值 >= 1，相关规则：未汇总到样本。 | - |
| 检测到的模块数 (`modules`) | **N/A** | >= 1 | 检测到的模块数：从 data_json 提取，参考阈值 >= 1，相关规则：未检测到通用统计模块。 | 未提取：'report_data.report_general_stats_data' |
| 图表组数 (`plot_groups`) | **N/A** | - | 图表组数：从 data_json 提取。 | 未提取：'report_data.report_plot_data' |

### 2.3 规则解读

所有内置规则均未触发。规则阈值是领域常用经验值，不应替代人工审查。

> 规则求值问题：few_modules: failed to evaluate 'modules < 1': '<' not supported between instances of 'NoneType' and 'int'

### 2.4 结果文件

| 结果 | 文件 | 格式 | 大小 | 说明 |
|---|---|---|---|---|
| `html` | 未找到 | html | - | 汇总 HTML 报告 |
| `data_json` | `/mnt/d/1.WorkDir/biotools/practice_runs/multiqc/runs/20261203_140150_multiqc_multiqc/outputs/multiqc_data/multiqc_data.json` | json | 188.1 KB | MultiQC 原始数据 |
| `general_stats` | `/mnt/d/1.WorkDir/biotools/practice_runs/multiqc/runs/20261203_140150_multiqc_multiqc/outputs/multiqc_data/multiqc_general_stats.txt` | tsv | 376 B | 通用统计表 |

### 2.5 数据预览

本次运行未配置表格预览，或结果文件为空。

### 2.6 LLM 辅助解读

未启用 LLM 辅助解读。可使用 `biotools report 20261203_140150_multiqc_multiqc --llm` 在已配置 `DEEPSEEK_API_KEY` 的情况下重新生成。

---

## 3. 应用层：什么时候用、边界在哪

### 3.1 适用场景

- 汇总多个 QC/分析工具日志为统一交互式 HTML 报告
- 适用组学：基因组学、转录组学、表观组学、蛋白质组学、代谢组学、宏基因组学；适用分析阶段：质控与预处理、报告与交付、基准评测与质量控制。

### 3.2 使用边界

- MultiQC 只负责聚合，阈值解释应回到各上游工具与实验设计。
- 触发「未汇总到样本」时需复核：确认上游工具日志已生成，并使用 `-o` 指向正确的分析目录。
- 触发「未检测到通用统计模块」时需复核：检查 FastQC/fastp/比对/定量等步骤是否都输出了 MultiQC 可识别文件。

### 3.3 上下游衔接

上游需提供相应格式输入；产出结果文件，可作为后续分析或报告的输入。

### 3.4 注意事项

- 解读规则中的阈值是领域经验值，不构成临床诊断或生物学结论。
- 指标从工具输出文件自动提取；工具版本、参考资源或参数变化可能导致提取失败，报告中会显示 N/A。
- 本报告用于质量控制与结果概览，不替代统计审阅、实验验证或专业判断。

---

## 4. 复现与追溯

```bash
biotools run multiqc -i analysis_dir=/mnt/d/1.WorkDir/biotools/practice_runs/multiqc/inputs/analysis_dir/quants -p filename=multiqc -p force=True --sample multiqc --backend local --outdir /mnt/d/1.WorkDir/biotools/practice_runs/multiqc/runs
```

原始执行命令：

```bash
docker run --rm -v /mnt/d/1.WorkDir/biotools/practice_runs/multiqc/runs/20261203_140150_multiqc_multiqc:/mnt/d/1.WorkDir/biotools/practice_runs/multiqc/runs/20261203_140150_multiqc_multiqc -v /mnt/d/1.WorkDir/biotools/practice_runs/multiqc/runs/20261203_140150_multiqc_multiqc/outputs:/mnt/d/1.WorkDir/biotools/practice_runs/multiqc/runs/20261203_140150_multiqc_multiqc/outputs -v /mnt/d/1.WorkDir/biotools/practice_runs/multiqc/inputs/analysis_dir/quants:/mnt/d/1.WorkDir/biotools/practice_runs/multiqc/inputs/analysis_dir/quants -w /mnt/d/1.WorkDir/biotools/practice_runs/multiqc/runs/20261203_140150_multiqc_multiqc quay.io/biocontainers/multiqc:1.21--pyhdfd78af_0 bash -lc 'multiqc /mnt/d/1.WorkDir/biotools/practice_runs/multiqc/inputs/analysis_dir/quants -o /mnt/d/1.WorkDir/biotools/practice_runs/multiqc/runs/20261203_140150_multiqc_multiqc/outputs -n multiqc --force'
```

标准输出：`/mnt/d/1.WorkDir/biotools/practice_runs/multiqc/runs/20261203_140150_multiqc_multiqc/stdout.log`  
标准错误：`/mnt/d/1.WorkDir/biotools/practice_runs/multiqc/runs/20261203_140150_multiqc_multiqc/stderr.log`

## 5. 说明与限制

MultiQC 只负责聚合，阈值解释应回到各上游工具与实验设计。

- 指标由 `multiqc` 的输出文件自动解析，若上游输入、参考版本或参数不同，阈值解释可能不适用。
- 原理、场景与边界部分由规则引擎从 spec 已有字段拼装，或采用人工审核的覆盖文本；不包含模型生成的生物学结论。
- 本报告是质量控制和结果概览，不替代统计审阅、实验验证或临床诊断。