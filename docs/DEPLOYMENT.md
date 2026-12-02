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

镜像由 CI 自动发布到 GHCR：`ghcr.io/petri-ops/biotools-hub:latest`。这是**瘦核心镜像**：
只含 Python、biotools CLI 和一个用于开箱演示的 `seqkit`，不会随工具数量增长。
其他工具通过 spec 的 `execution.container` 按需调用 biocontainers 镜像。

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

**这条命令只能跑核心镜像内置的 seqkit。** 其他工具不会自动安装进这个镜像；
它们的容器由 spec 声明，需要 CLI 在宿主机或有 Docker CLI 的容器里发起。

**方式 A2：纯 Docker 跑所有工具（高级，有安全权衡）**

若你希望仍然只用一个 `docker run` 就能跑所有工具，可用支持 docker-outside-of-docker 的镜像变体：

```bash
docker build --target dod -t biotools-hub-dod:local .
docker run --rm \
  -v $PWD/data:/data:ro \
  -v $PWD/runs:/runs \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -e BIOTOOLS_DISABLE_CONTAINER=0 \
  biotools-hub-dod:local \
  practice run fastp
```

`dod` 变体在瘦核心基础上加了 Docker CLI，会把 spec 声明的 biocontainers 镜像按需拉起。
**注意 1**：挂载 `/var/run/docker.sock` 等价于把宿主机 root 级权限交给容器，只建议在可信的本地环境使用；
生产/多用户环境请用方式 B（宿主机 CLI）。
**注意 2（实验性）**：嵌套 Docker 的卷路径会发生映射错位——外层容器里的 `/workspace/...` 在内层容器看来是宿主机路径 `/workspace/...`，
而实际文件位于宿主机的真实路径（如 `/mnt/d/...`）。因此 dod 变体目前只保证能构建、Docker CLI 可用，
端到端跑带输入的容器化工具会因路径映射失败。需要稳定使用时，请采用方式 B 并把数据放在宿主机与容器一致的绝对路径下，
或在外层容器用与宿主机相同的挂载路径（例如统一用 `/mnt/data`）。

**方式 B：宿主机 CLI + Docker（推荐用于所有工具）**

在宿主机安装 `biotools-hub` 并确保 `docker` 在 PATH：

```bash
pip install biotools-hub
biotools practice run fastp
```

CLI 读取 fastp spec 的 `container` 字段，自动生成 `docker run quay.io/biocontainers/fastp:...`
并挂载输入、输出与工作目录；工具镜像按版本精确匹配，不会撑大核心镜像。

**方式 B2：本地 compose 构建（自定义工具集）**

```bash
docker compose build
docker compose run --rm biotools run fastp \
  -i r1=/data/R1.fastq.gz -i r2=/data/R2.fastq.gz \
  -p threads=16 --outdir /runs
```

- `./data` 以只读方式挂载到 `/data`；
- `./runs` 挂载到 `/runs`（容器工作目录，输出写这里）；
- 默认镜像只含 `seqkit`，通过 `BIOTOOLS_TOOLS` 构建参数可增加内置工具（不建议，见下方分层策略）；
- Windows/macOS 需要 Docker Desktop，Linux 用 Docker Engine；Windows 也可在 WSL2 里直接使用 Linux Docker。
- `.github/workflows/docker.yml` 在每次 push/PR 上构建镜像并跑 `doctor` / `spec validate` / `catalog stats` 烟雾测试，确保 Dockerfile 不会悄悄失效。
- `.github/workflows/ghcr.yml` 在 main 分支 push、版本 tag 和 Release 时自动构建并推送镜像到 GHCR。

### 3.1 工具容器分层（为什么核心镜像不装所有工具）

把所有生信工具塞进一个镜像会导致体积膨胀、依赖冲突、构建缓慢，数据库型工具更是无法打包。
本项目采用四层策略：

| 层 | 内容 | 谁维护 | 例子 |
|---|---|---|---|
| 核心镜像 | Python + CLI + 演示工具 seqkit | 本项目（GHCR） | `ghcr.io/petri-ops/biotools-hub:latest` |
| 工具镜像 | 单个工具的 biocontainers 镜像 | 上游 biocontainers | `quay.io/biocontainers/fastp:0.23.4--h125f33a_5` |
| 领域 flavor（可选） | 按领域裁剪的工具组合 | 自行构建 | `BIOTOOLS_TOOLS="fastp samtools subread"` |
| 数据库 | 挂载卷，不进镜像 | 用户按 dataset 清单准备 | Kraken2/BUSCO 库 |

31 个工具的 spec 已声明 `execution.container` + `container_runtime: docker`，版本与镜像 tag 精确匹配。
运行这些工具时，CLI 会自动把命令包进 `docker run`，并挂载 workdir、outdir 和所有输入路径。
在 HPC 上把 `container_runtime` 改为 `singularity` 或 `apptainer` 即可复用同一套 spec。

镜像内部设置 `BIOTOOLS_DISABLE_CONTAINER=1`，避免在容器内嵌套 `docker run`；此时直接使用镜像预装的工具。
19 个未匹配到精确版本的工具（如 gatk、deseq2、scanpy）保持本地/Conda 安装；
用 `python scripts/sync_biocontainers.py` 可重新查询并补齐，脚本只做精确匹配，不会用近似版本冒充。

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
