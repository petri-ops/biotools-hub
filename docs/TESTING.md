# 测试策略：真实公开小数据

## 1. 硬性规则

工具级测试**只能**使用真实、公开、可追溯的小数据。禁止使用自己合成的 FASTQ/BAM/VCF/表达矩阵/报告 JSON 作为工具测试输入。

每次工具测试必须在 `tools/<id>/tests/real_data.yaml` 中声明数据来源：

```yaml
tool: fastp
datasets:
  r1:
    url: https://ftp.sra.ebi.ac.uk/vol1/fastq/SRR.../SRR..._1.fastq.gz
    sha256: "64 位十六进制"
    size_bytes: 1234567
    license: "ENA terms / public domain"
    provenance: "ENA accession SRR..."
    notes: "只取一个 run 的一个 read 文件"
  r2:
    url: https://ftp.sra.ebi.ac.uk/vol1/fastq/SRR.../SRR..._2.fastq.gz
    sha256: "64 位十六进制"
    size_bytes: 1234567
    license: "ENA terms / public domain"
    provenance: "ENA accession SRR..."
params:
  threads: 2
expect:
  exit_code: 0
  metrics:
    after_reads: "> 0"
    q30_after: "> 0"
```

约束：

- `url` 必须是公开 `https://` 地址；不允许 `file://`、`localhost`、`example.com`。
- `sha256` 必填；下载后必须校验。
- `license` 和 `provenance`（accession/DOI/来源页面）必填。
- 单文件建议 ≤ 50 MB，整套 ≤ 200 MB；优先官方 test data、ENA/SRA 单 run、GIAB 小 BAM、工具仓库自带 testdata。
- 原始数据不入库；CI 下载到 `.cache/datasets/<dataset-id>/`。
- 敏感/受控数据（人类临床、受 GDPR/HIPAA 约束）不得作为公开测试数据。
- 没有可公开分发的真实数据时，只提交 `--dry-run`/命令渲染测试，并在 manifest 中明确 `execution: dry_run_only`，不得伪造数据。

### 1.1 当前实现：数据集 registry + 练习单

为了让“每个工具都有真实实践”可规模化，当前采用两层结构：

- `biotools/data/datasets/*.yaml`：数据集清单（URL、sha256、size、license、provenance）。
- `biotools/data/practice/*.yaml`：工具练习单（数据集 ID、输入映射、参数、预期指标、学习步骤）。

```bash
biotools data list
biotools data fetch fastq-pe-ecoli
biotools practice list
biotools practice run fastp
```

`tools/<id>/tests/real_data.yaml` 仍保留给未来完全独立的单工具测试；如果练习单已经覆盖，优先复用 `datasets/` 中的共享数据，避免重复存储同一份 FASTQ/BAM。

详细设计见 [docs/DATA.md](DATA.md)。

## 2. 什么算“真实数据”

可以：

- 公共测序数据库的单个小 run（ENA/SRA/DDBJ）
- 工具官方仓库的 `testdata/` 或文档示例数据
- GIAB/Genome in a Bottle 的公开小 BAM/VCF
- 公共参考数据库的一个小切片（记录来源与版本）
- 从真实运行中捕获的**工具输出**，用于解析器回归测试，并在文件名/注释中记录来源

不可以：

- `random_seq.py` 生成的 FASTQ
- 手写的 `fastp.json`、`multiqc_data.json`
- `example.com` 占位下载地址
- 只在本机存在的 `file://` 路径
- 用 `echo`/`printf` 拼出来的 BAM/VCF
- 把真实数据改几个字节后冒充新数据

> 说明：仓库内 `biotools/data/demo/fastp/*` 是**产品演示 fixture**，用于 `biotools demo` 展示 UI/流程，不作为任何工具的正确性测试。工具测试以 `tools/<id>/tests/real_data.yaml` 为准。

## 3. CI 如何执行

`.github/workflows/real-data.yml` 每周/手动运行：

1. `python scripts/check_test_data_policy.py` 检查所有 manifest。
2. 未来 `biotools tool test --real-data` 会：
   - 按 sha256 下载到 `.cache/testdata/`
   - 校验大小与哈希
   - 用 manifest 的 `datasets` 映射到工具 inputs
   - 运行工具并检查 `expect.exit_code` / `expect.metrics`
   - 上传 `run.json`、`report.md`、stdout/stderr 作为 artifact

真实执行需要工具已安装。CI 对没有安装工具的项目只做 dry-run；有容器镜像的工具可在后续接入容器化测试。

## 4. 本地运行

```bash
# 检查所有 manifest 是否符合真实数据规范
python scripts/check_test_data_policy.py

# 未来（Phase 2+）
biotools tool test fastp --real-data
biotools tool test fastp --real-data --keep
```

## 5. 审查清单

PR 新增/修改工具测试时，维护者检查：

- [ ] 数据来自公开来源，且 license/provenance 清楚
- [ ] sha256 与 size 已记录
- [ ] 没有提交原始数据文件
- [ ] 没有合成/随机数据
- [ ] 期望指标合理，不是“只要能跑就算过”
- [ ] 测试可在没有私有凭据的环境复现
