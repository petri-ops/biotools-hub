# 贡献指南

感谢你帮助 biotools-hub 成为可检索、可运行、可解释的生信工具目录。

## 1. 开发环境

```bash
git clone https://github.com/petri-ops/biotools-hub.git
cd biotools-hub
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
pytest
biotools demo
biotools portal build --out site
```

要求：

- Python 3.10+
- 本地执行需要 bash（Windows 用 Git Bash）
- 不要提交 `.env`、运行结果、下载的测试数据或密钥

## 2. 新增一个工具（目录条目）

> 项目内已固化 `add-biotools-tool` skill：`.codebuddy/skills/add-biotools-tool/SKILL.md`。
> 新增/迁移/批量补工具时，优先按该 skill 的流程和规则执行；它汇总了 ToolSpec、真实数据、容器、练习包、说明型工具、报告/notebook 与站点发布的现行标准。

1. 在 `biotools/data/registry/catalog/<domain>.yaml` 增加条目。
2. 在 `biotools/data/registry/specs/<id>.yaml` 增加可运行规范（如果已有真实命令/参数）。
3. 确认 `omics`、`stages` 使用 `biotools/data/registry/taxonomy.yaml` 中的 ID。
4. 运行：

```bash
biotools catalog validate
biotools spec validate <id>
biotools spec render <id> -i <input>=<path>
biotools run <id> --dry-run -i <input>=<path>
```

5. 更新文档/门户：

```bash
biotools docs build
biotools portal build --out site
```

## 3. 工具独立目录（目标格式）

长期目标是每个工具自包含在 `tools/<id>/`：

```text
tools/<id>/
  tool.yaml          # 目录元数据 + 执行规范
  README.md
  examples/
  scripts/           # 可选
  tests/
    real_data.yaml   # 真实公开小数据清单
```

在迁移完成前，`biotools/data/registry/` 仍是唯一加载源；新增工具优先按现有 catalog/spec 结构提交，避免同时引入两套格式。

## 4. 测试数据：只能用真实公开小数据

这是硬性要求，不接受“随便生成一个 FASTQ/BAM/VCF 跑通”的测试。

- 必须来自公开数据库/官方测试集/公开仓库，并在 `tests/real_data.yaml` 记录：
  - 下载 URL
  - sha256
  - 文件大小
  - 许可证/使用条款
  - accession、DOI 或数据来源页面
- 单个文件建议 < 50 MB，整套测试数据 < 200 MB。
- 不得提交原始测试数据到 Git；CI 下载到 `.cache/testdata/` 并校验 sha256。
- 不得使用随机序列、手工拼接的 JSON、`example.com` 占位 URL 或本地 `file://` 路径。
- 如果工具没有可公开分发的测试数据，只提交 dry-run/命令渲染测试，并明确标注“未执行真实数据测试”。

测试数据清单示例：

```yaml
tool: fastp
datasets:
  r1:
    url: https://ftp.sra.ebi.ac.uk/vol1/fastq/SRR.../SRR..._1.fastq.gz
    sha256: "0123...（64 位）"
    size_bytes: 1234567
    license: "Public domain / ENA terms"
    provenance: "ENA accession SRR..."
params:
  threads: 2
expect:
  exit_code: 0
  metrics:
    after_reads: "> 0"
```

CI 会运行 `python scripts/check_test_data_policy.py` 检查这些字段；缺少 sha256、使用合成数据或提交原始数据都会失败。

## 5. 提交规范

- 一个 PR 只做一件事：新增工具、修复 spec、门户/文档、运行时。
- 提交信息建议：
  - `feat(tool): add fastp wrapper`
  - `fix(spec): correct bwa read group flag`
  - `docs: add real-data testing policy`
- PR 描述请包含：
  - 工具真实主页/论文
  - 测试数据来源与 sha256
  - 实际运行命令与结果（至少 dry-run；有真实数据时附 report）
  - 已知限制（license、平台、数据库依赖）

## 6. 代码风格

- Python 3.10+，类型标注优先。
- 保持核心依赖轻量：新增依赖需说明理由。
- 模板/命令中的路径一律通过占位符，不硬编码本机路径。
- spec 是受信任文件；不要执行来自不可信来源的 YAML。

## 7. 行为准则

参与本项目即表示同意遵守 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。
