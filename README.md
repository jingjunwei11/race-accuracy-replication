# 静态数据竞争检测复现实验

在三篇论文各自公开的测试集上运行四种分析方法。每个程序的标签与工具输出分开保存。论文原表的比较、三值验证、告警分类和无标签资源实验分别汇总。各自的输入分布不同，请在同一测试集内解释数字。

|研究与源码|实测范围|全量正确数与准确率|
|---|---|---|
|[Liew 等，OOPSLA 2024](https://doi.org/10.1145/3689797) · [Faial](https://gitlab.com/umb-svl/faial/)|全部 6 对真实修复，另跑 CAV'14 的 226 项和 2,770 条分类观测|告警 11/12，91.67%。双版本均正确 5/6|
|[Dacík 与 Vojnar，TACAS 2025](https://doi.org/10.1007/978-3-031-90660-2_20) · [RacerF](https://github.com/TDacik/RacerF/tree/svcomp25)|NoDataRace-Main 1,029 项，分别执行下近似、上近似、组合|下近似 778/1,029，75.61%。上近似 766/1,029，74.44%。原组合 772/1,029，75.02%|
|[Bund 等，APLAS 2026](https://doi.org/10.1007/978-981-92-8387-3_4) · [Goblint](https://github.com/goblint/analyzer/tree/svcomp27)|早期公开版 90 项同步测试，12 项双格式核对，9 个 Coreutils 程序各跑 4 个配置|竞争告警 63/63，100%。正式验证 27/63，42.86%。另列可达性 16/27，59.26%|

以上比例由本次日志计算。分母包含未决。对已有明确判定的传统二分类准确率见 [summary.csv](results/summary.csv) 中的 `decided_accuracy`。Goblint 的 36 条正例诊断都有相应的内存位置警告，形式验证均为 UNKNOWN。不要把 UNKNOWN 自动转换为竞争。详见[指标说明](docs/metrics.md)和[版本及许可证](docs/sources.md)。

## 从公开记录快速复算

只需 Python 3.9 或以上版本和 Bash。以下命令不需要网络下载实验包或启动 Docker，克隆后即可离线执行。它会检查任务集合、计分公式、逐项输出与分组，重新写入结果 CSV。若在干净检出中复算，最后一条命令预期无差异。

```bash
git clone https://github.com/jingjunwei11/race-accuracy-replication.git
cd race-accuracy-replication
bash run_all.sh --verify
git diff --exit-code -- results
```

## 在原始程序上重跑

需要可运行 AMD64 Linux 容器的 Docker Engine 或 Docker Desktop，推荐原生 Linux x86-64。实测 macOS 26.6、Apple M5、16 GiB 主机、Colima Linux 虚拟机 6 vCPU 与 9 GiB 内存、VZ + Rosetta。Docker 客户端 29.9.3、服务端 29.5.2。建议虚拟机至少 9 GiB 可用内存，磁盘预留 30 GB，宿主预留 6 GB。分析无需 GPU。宿主需 Bash、Python 3.9–3.12 及 venv、Git、curl、tar 和常用 Unix 工具。绘图使用 NumPy 2.0.2、Matplotlib 3.9.4、FontTools 4.60.2。

在 Debian 或 Ubuntu 主机可用 `sudo apt-get install bash git curl tar python3 python3-venv` 安装一般依赖。请先配置可用的 Docker daemon。Apple Silicon 需启用 AMD64 支持。所有容器通过输入流取得任务，无需映射主机目录。一次运行只使用当前 Docker context，默认不会创建或停止虚拟机。

```bash
docker info
bash run_all.sh --smoke
bash run_all.sh
```

`--smoke` 首次会下载并验证全部输入、加载或构建镜像，然后执行两个 Faial 示例、RacerF 每种配置六个样例、Goblint 十二个分层样例。正式执行不依赖先运行烟雾测试。`bash run_all.sh` 会自动调用 `setup.sh`，下载工具和数据，在项目内创建绘图虚拟环境，将已有 logs 和 results 移至 `.cache/previous.*`，逐篇执行、抽取诊断并生成结果与图。预运行不会移动正式结果。请勿设置 `PYTHONOPTIMIZE` 或加 `-O`，输入检查依赖 Python 断言。

第一次下载需要访问 Zenodo、GitHub、GitLab、SV-COMP、Docker Hub、Ubuntu、PyPI 和 CTAN。脚本会校验作者镜像、工具包、任务清单及程序哈希。Faial 镜像压缩包约 1.68 GB，加载后约 10.6 GB。SV-COMP 归档采用 HTTP Range 和 ZIP 校验按需读出相关目录，按 1,029 项分母逐一核对。Goblint 的 90 个 YAML、实际使用的输入及九个大型程序均有 SHA-256。

### 执行参数与时间

|脚本|工具设置|本地正式阶段实测|
|---|---|---|
|`scripts/faial.sh`|作者镜像 855，Ubuntu 22.04.4，Python 3.10.12，单核，`FAIAL_MEMORY=1400m`，单内核 300 秒|50 分 30 秒|
|`scripts/racer.sh`|竞赛版 2025，Ubuntu 24.04，GCC 13.3，Python 3.12.3，ILP32，900 秒，`MEMORY=7g`。默认 `JOBS=4`，本次 `JOBS=5`|三种合计 98 分 15 秒|
|`scripts/goblint.sh`|svcomp27，Ubuntu 26.04，GCC 15.2，Python 3.14.4，LP64，单核，300 秒，`GOB_MEMORY=4g`|3 分 13 秒，包括 12 项复核和 36 次计时|

以上记录为各阶段起止跨度。前两篇在这次数据采集中存在时间重叠。一键命令按论文串行，按这些阶段之和估计约 2.5 小时，另加下载、构建及检查。实际耗时随处理器和转译环境变化。用 `JOBS=5 bash run_all.sh` 复用本次 RacerF 并发数。内存紧张可用 `JOBS=1 MEMORY=4g bash run_all.sh`，任务集合保持不变。已缓存三个镜像时可设 `READY_IMAGES=1` 跳过镜像构建，`PLOT=0` 可跳过绘图安装与出图。

### 单独运行及重新绘图

在仓库根目录先运行 `bash setup.sh`。下列三行各自对应一次完整单篇执行，可按需选用。单篇脚本会写入相应 logs 子目录，建议使用干净工作副本。

```bash
bash scripts/faial.sh && python3 scripts/faial_data.py && python3 scripts/collect_results.py faial
SKIP_PREP=1 SKIP_BUILD=1 JOBS=5 bash scripts/racer.sh && python3 scripts/extract.py && python3 scripts/collect_results.py racer
SKIP_PREP=1 SKIP_BUILD=1 bash scripts/goblint.sh && python3 scripts/gob_data.py && python3 scripts/collect_results.py goblint
```

`bash run_all.sh --from-logs` 需要本机实际运行产生的三组完整日志。它从原始分析输出提取状态、校验并汇总。公开检出附带精简日志，可直接运行 `--verify`。只想画图时使用以下命令。

```bash
bash run_all.sh --verify
python3 -m venv .cache/figenv
.cache/figenv/bin/python -m pip install -r requirements.txt
.cache/figenv/bin/python scripts/plot.py
```

三图均用黑白印刷样式，输出为矢量 PDF 与 300 dpi PNG。图 1 的虚线给出中位数，图 2 的柱高表示组内百分比、数字表示程序数，图 3 在相同刻度下用空心点和实心点标记原文与复现值。原始计数、时间与分母均直接读取 CSV。

首次出图自动从 [CTAN](https://ctan.org/pkg/fandol) 获取约 4.7 MiB 的 Fandol 宋体。若需离线绘图，提前将同版本的 FandolSong-Regular.otf 放入项目的 .cache 目录，校验值见 [字体脚本](scripts/chart_font.py)。不需要安装系统字体。仅复算 CSV 时无需字体。

## 输出和核验

- [configs](configs) 存放输入及标签、原文摘要和程序校验值。首次运行将实际程序与工具下载至忽略目录 `.cache`。
- [logs](logs) 只发布输入标识、判定、状态、时间、散列和必要的运行记录。原始 JSON、文本、见证及上游代码只在重跑的机器保留。
- [comparison.csv](results/comparison.csv) 比较由原文计数换算的指标，百分数差为百分点。未公开独立结果的设置不补造原文数值。
- [FaialAA](results/faial) 含表 1–4、成对正确数、成本。[RacerF](results/racerf) 含逐任务结果、未决来源、18 项分歧及其交集。[Goblint](results/goblint) 含三值结论、告警、分组和表 2 的时间对照。[figures](results/figures) 含三张矢量 PDF 及 PNG。
- `--verify` 不重做第三方见证验证、编译器证明、竞赛排名或其他团队基线。`scripts/plot.py` 只读取实际结果和注明来源的原表基准值。

## 已知差异与故障处理

1. 原文各自的测试目标不同。FaialAA 使用版本真值。CAV'14 和 GH'22 无完整独立标签，单列原指标。RacerF 组合的三值判定与官方记录逐项一致，两种单策略相对组合的分歧并集为 18 项，原文提及 11 项。Goblint 的输入及配置属于公开版本重建，详见来源说明。
2. 拉取大文件中断可重新执行。若缓存校验失败，请先核查发布记录和网络代理，只移开报错文件再运行。若 Range 被代理丢弃，需要可正确返回 206 的网络连接。原始发布包发生变化时不要绕过断言。
3. `exec format error` 提示 Linux AMD64 支持缺失。`GLIBC` 版本不足时检查 Goblint 是否在指定的 Ubuntu 26.04 镜像中运行。Docker 空间不足时先核查磁盘。若内存不足，降低 RacerF 并发度，保留失败记录，检查容器状态后单篇重跑。
4. 作者驱动中其他工具的缓存可能显示 SKIP。目标工具的实际执行数、日志时戳和分类计数另行核对。主流程中断时，完整旧结果在 `.cache/previous.*`，已完成容器可用 `docker ps -a` 查看。恢复后请确认 12、1,029、63 和 27 的分母。
5. 绘图虚拟环境如无适用的二进制轮子，使用 Python 3.11 重建。所有统计支持无图模式。
