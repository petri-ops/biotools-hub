# 部署方式：云端学习 vs 本地/HPC 生产

同一个项目支持两种使用方式，共用同一份 `tool spec`、`practice kit` 和 `dataset` 清单。

## 1. 云端学习（Binder / Colab）

适合：零安装、快速看报告、教学、公开真实小数据。

```bash
biotools practice notebooks      # 生成 practice/notebooks/*.ipynb
```

门户工具页提供：

- **Binder**：免账号，临时 Linux 容器，1–2 GB RAM，10 分钟空闲回收；
- **Colab**：需要 Google 账号，单次最多约 12 小时，免费 GPU 不保证。

Notebook 会自动：

1. 安装 `biotools-hub`（Colab）或使用 Binder 预装环境；
2. 用 micromamba 安装该工具；
3. `biotools data fetch` 下载并校验真实公开数据；
4. `biotools practice run` 运行并检查指标；
5. 展示 `report.html`，打包下载结果。

限制：云端会话临时、无持久化、资源有限；不要上传私有/临床数据；大数据和数据库型工具请本地/HPC。

## 2. 本地 CLI

适合：真实数据、私有数据、长任务、可重复环境。

```bash
pip install -e .
# 按工具安装 conda / pip / container
biotools run fastp \
  -i r1=/data/R1.fastq.gz -i r2=/data/R2.fastq.gz \
  -p threads=32 --backend local --outdir /data/runs
```

- Linux/macOS 原生；Windows 建议 Git Bash/WSL2；
- 输入原地读取，不复制大数据；
- 输出 `runs/<run_id>/report.md` / `report.html` / `run.json`。

## 3. Docker Compose

适合：跨平台、环境固定、数据挂载。

**方式 A：直接拉取已发布镜像（推荐）**

镜像由 CI 自动发布到 GHCR：`ghcr.io/petri-ops/biotools-hub:latest`，默认内置
`fastp seqkit samtools subread`。

```bash
docker pull ghcr.io/petri-ops/biotools-hub:latest
docker run --rm \
  -v $PWD/data:/data:ro \
  -v $PWD/runs:/runs \
  ghcr.io/petri-ops/biotools-hub:latest \
  practice run seqkit
```

Windows PowerShell 把 `$PWD` 换成 `${PWD}` 对应的绝对路径，例如
`-v D:/myproject/data:/data:ro`。

**方式 B：本地 compose 构建（自定义工具集）**

```bash
docker compose build
docker compose run --rm biotools run fastp \
  -i r1=/data/R1.fastq.gz -i r2=/data/R2.fastq.gz \
  -p threads=16 --outdir /runs
```

- `./data` 以只读方式挂载到 `/data`；
- `./runs` 挂载到 `/runs`（容器工作目录，输出写这里）；
- 默认镜像包含 `fastp seqkit samtools subread`，通过 `BIOTOOLS_TOOLS` 构建参数增加工具；
- Windows/macOS 需要 Docker Desktop，Linux 用 Docker Engine；Windows 也可在 WSL2 里直接使用 Linux Docker。
- `.github/workflows/docker.yml` 在每次 push/PR 上构建镜像并跑 `doctor` / `spec validate` / `catalog stats` 烟雾测试，确保 Dockerfile 不会悄悄失效。
- `.github/workflows/ghcr.yml` 在 main 分支 push、版本 tag 和 Release 时自动构建并推送镜像到 GHCR。

## 4. SSH / SLURM（HPC 生产）

```yaml
# biotools.yaml
default: slurm
backends:
  slurm:
    host: hpc.example.org
    user: alice
    remote_root: ~/biotools_runs
    stage_inputs: false       # 大数据不要上传，直接用远程路径
    partition: cpu
    cpus: 32
    mem: 128G
    time: "48:00:00"
```

```bash
biotools run fastp -i r1=/scratch/R1.fq.gz -i r2=/scratch/R2.fq.gz --backend slurm
```

- `stage_inputs: false` 时输入路径必须是远程可见路径；
- 结果下载到本地 `runs/`，报告在本地生成；
- 适合大规模样本、数据库型工具和长任务。

## 5. 选型建议

| 场景 | 推荐 |
|---|---|
| 第一次学习工具、看报告 | Binder/Colab |
| 本机小数据、隐私数据 | 本地 CLI |
| 跨平台固定环境 | Docker Compose / Dev Container |
| 大队列、WGS、单细胞大数据 | SLURM/SSH |
| 数据库型工具（Kraken2/MetaPhlAn/BUSCO） | 本地/HPC，预装数据库 |

## 6. 数据与安全

- 云端只使用公开真实小数据；不上传私有数据。
- 本地/Docker 用 volume 挂载数据，不复制进镜像。
- 网站是静态目录，不执行分析；执行只发生在 Binder/Colab、本地或 HPC。

## 7. 发布真实运行实例报告

工具页的「已有真实运行实例」入口指向**真实跑通**的报告，而不是模板或模拟结果。报告按工具存放在 `biotools/data/reports/<tool>/`，门户构建时复制到 `site/reports/<tool>/`，只从对应工具页链接过去。流程：

```bash
# 1. 本地安装工具（二进制放在 .local/bin，已 gitignore）
#    seqkit 示例：官方 GitHub Release 下载并校验 sha256
# 2. 用真实公开数据跑练习（数据自动下载到 .cache/datasets 并校验）
biotools practice run seqkit --force

# 3. 脱敏后发布到 biotools/data/reports/<tool>/
biotools practice publish seqkit \
  --tool-url https://github.com/shenwei356/seqkit/releases/download/v2.8.2/seqkit_windows_amd64.exe.tar.gz \
  --tool-sha256 980d7075a24cfb09da832d12b7bbc0901aba0343e774b08f4fa38412691cfc84 \
  --tool-size 8239190

# 4. 重建门户
biotools portal build --out site
```

`practice publish` 只复制 `report.md`、`report.html`、脱敏后的 `run.json` 与
`manifest.json`。所有本机绝对路径会被替换为 `<workspace>` / `<run_dir>` /
`<local>` 等占位符；原始数据与 `runs/` 目录不入库。发布前会要求运行状态为
`success`，并在 manifest 中记录数据集 ID、工具版本、发布时间与二进制来源。

这也同时验证了本地部署链路：CLI → PATH 上的真实工具 → Git Bash 执行后端 →
指标提取 → 三层报告 → 门户发布。
