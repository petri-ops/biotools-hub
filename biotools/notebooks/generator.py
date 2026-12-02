"""Generate cloud notebooks (Colab/Binder) from practice manifests."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..core.config import Settings
from ..core.errors import BioToolsError
from ..datasets.manager import load_datasets, load_practices
from ..datasets.models import PracticeSpec
from ..registry.loader import load_catalog, load_specs, load_taxonomy


def _cell(kind: str, source: str) -> dict[str, Any]:
    lines = source.strip("\n").splitlines(keepends=True)
    cell: dict[str, Any] = {
        "cell_type": kind,
        "metadata": {},
        "source": lines,
    }
    if kind == "code":
        cell["execution_count"] = None
        cell["outputs"] = []
    return cell


def _install_snippet(tool_id: str, package: str, manager: str) -> str:
    if manager == "pip":
        return f"""
import subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install", "-q", {package!r}], check=True)
"""
    return f"""
import os, shutil, subprocess
from pathlib import Path

TOOL = {tool_id!r}
PACKAGE = {package!r}
ENV = Path.home() / "biotools-envs" / TOOL
if not ENV.exists():
    if not shutil.which("micromamba"):
        subprocess.run(
            "curl -Ls https://micro.mamba.pm/api/micromamba/linux-64/latest "
            "| tar -xvj -C /usr/local bin/micromamba",
            shell=True,
            check=True,
        )
    subprocess.run(
        ["micromamba", "create", "-y", "-p", str(ENV),
         "-c", "conda-forge", "-c", "bioconda", PACKAGE],
        check=True,
    )
os.environ["PATH"] = str(ENV / "bin") + os.pathsep + os.environ["PATH"]
print("tool path:", shutil.which(TOOL) or (ENV / "bin"))
"""


def build_notebook(tool_id: str, settings: Settings) -> dict[str, Any]:
    practices = load_practices(settings)
    practice = practices.get(tool_id)
    if practice is None:
        raise BioToolsError(f"no practice kit for {tool_id}")
    if not practice.cloud_targets:
        raise BioToolsError(f"{tool_id} is marked local/HPC only (cloud_targets=[])")
    datasets = load_datasets(settings)
    dataset = datasets[practice.dataset]
    used_datasets = sorted(
        {slot.dataset or practice.dataset for slot in practice.inputs}
    )
    catalog = load_catalog(settings, load_taxonomy(settings))
    spec = load_specs(settings, catalog).get(tool_id)
    if spec is None:
        raise BioToolsError(f"{tool_id} has no runnable spec")

    install = catalog.tools[tool_id].install
    manager = "conda"
    package = install.bioconda or install.conda or tool_id
    if not (install.bioconda or install.conda) and install.pip:
        manager = "pip"
        package = install.pip

    expected = "\n".join(
        f"- `{metric}`: `{expression}`"
        for metric, expression in practice.expect.metrics.items()
    ) or "- status only"
    steps = "\n".join(
        f"{index}. **{step.title}** — {step.text}"
        for index, step in enumerate(practice.steps, 1)
    )
    cloud_note = (
        "这是云端 Linux 会话，不是你本机的系统。"
        "Binder 免账号但会话临时、内存约 1–2 GB；Colab 需要 Google 账号，资源不保证。"
    )

    intro = f"""# {practice.title}

{practice.description}

## 数据集

- **ID**: `{dataset.id}`
- **来源**: {dataset.source.provenance}
- **License**: {dataset.source.license}
- **格式**: `{dataset.format}`
- **大小**: {dataset.total_size:,} bytes
- **本次用到的数据集**: {", ".join(f"`{item}`" for item in used_datasets)}

> {cloud_note}
> 只使用公开真实小数据；不要在这里上传私有/临床数据。

## 预期检查

{expected}

## 步骤

{steps or "按下方 cell 顺序运行即可。"}
"""

    setup = f"""
# 1) 安装 biotools-hub（Binder 环境已预装；Colab 会从 GitHub 安装）
import subprocess, sys
try:
    import biotools  # noqa: F401
    print("biotools-hub already installed")
except ImportError:
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "-q",
         "git+https://github.com/petri-ops/biotools-hub.git"],
        check=True,
    )
    print("biotools-hub installed")
"""

    install_cell = f"""
# 2) 安装练习工具（云端会话内）
{_install_snippet(tool_id, package, manager)}
"""

    fetch_lines = "\n".join(
        f"!biotools data fetch {dataset_id}" for dataset_id in used_datasets
    )
    fetch = f"""
# 3) 下载并校验真实公开数据
{fetch_lines}
"""

    run = f"""
# 4) 运行真实练习并检查指标
!biotools practice run {tool_id} --out practice_runs/{tool_id} --force
"""

    show = f"""
# 5) 显示真实报告
from pathlib import Path
from IPython.display import HTML, display

reports = sorted(Path("practice_runs/{tool_id}/runs").glob("*/report.html"))
if not reports:
    raise RuntimeError("no report found; inspect the run cell output above")
display(HTML(reports[-1].read_text(encoding="utf-8")))
"""

    download = f"""
# 6) 打包下载本次练习结果
import shutil
from IPython.display import FileLink, display

archive = shutil.make_archive("practice_{tool_id}", "zip", "practice_runs/{tool_id}")
display(FileLink(archive))
try:
    from google.colab import files  # type: ignore
    files.download(archive)
except Exception:
    print("下载文件：", archive)
"""

    return {
        "cells": [
            _cell("markdown", intro),
            _cell("code", setup),
            _cell("code", install_cell),
            _cell("code", fetch),
            _cell("code", run),
            _cell("code", show),
            _cell("code", download),
            _cell(
                "markdown",
                "## 本地部署\n\n"
                "同样的练习单也可以在本机运行：\n\n"
                "```bash\n"
                f"biotools practice run {tool_id}\n"
                "```\n\n"
                "本地运行更适合大数据、私有数据和长任务；云端只用于学习与演示。",
            ),
        ],
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.12"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def generate_notebooks(
    settings: Settings,
    out_dir: str | Path = "practice/notebooks",
    *,
    tool_id: str | None = None,
) -> list[Path]:
    practices = load_practices(settings)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for tool, practice in sorted(practices.items()):
        if tool_id and tool != tool_id:
            continue
        if not practice.cloud_targets:
            continue
        notebook = build_notebook(tool, settings)
        path = out / f"{tool}.ipynb"
        path.write_text(
            json.dumps(notebook, ensure_ascii=False, indent=1) + "\n",
            encoding="utf-8",
        )
        written.append(path)
    return written
