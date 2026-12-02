# tools/：独立工具目录

长期目标：每个工具一个自包含目录，可以单独复制、测试、打包、发版本。

```text
tools/<id>/
  tool.yaml          # 目录元数据 + 统一执行规范
  README.md          # 工具说明、安装、示例、限制
  examples/          # 可直接复制的命令/sample sheet
  scripts/           # 可选：R/Python 脚本
  tests/
    real_data.yaml   # 真实公开小数据清单（必须）
```

## 当前状态

Phase 1 仍从 `biotools/data/registry/catalog` + `specs` 加载；`tools/` 目录先提供模板和迁移目标。Phase 2 会把 51 个可运行工具迁移到 `tools/<id>/tool.yaml`，核心加载器同时兼容两种来源。

## 新增工具时

1. 复制 `tools/_template/` 为 `tools/<id>/`。
2. 填写 `tool.yaml`、`README.md`、`examples/`。
3. 在 `tests/real_data.yaml` 记录真实公开数据的 URL、sha256、license、provenance。
4. 运行：

```bash
biotools tool validate tools/<id>
biotools tool test <id> --dry-run
python scripts/check_test_data_policy.py
```

5. 不要让 `tests/` 里出现原始 FASTQ/BAM/VCF；CI 会拒绝。

## 真实数据规则

见 [docs/TESTING.md](../docs/TESTING.md)。核心要求：

- 只用真实公开小数据
- 必须记录 sha256 / license / provenance
- 不提交原始数据
- 没有真实数据时只做 dry-run，并明确标注

`_template/` 只是模板，不参与测试数据检查。
