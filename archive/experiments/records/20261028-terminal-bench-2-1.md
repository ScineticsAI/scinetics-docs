# Qwen3.5-2B init 的 Terminal-Bench 2.1 基线

观察时间：2026-10-29 05:31 UTC。状态：**r9 已失败退出，暂无有效任务 reward；旧推理服务仍存活。** 官方 2.1 的 89 题源码已下载，原计划模型为 `scinetics-v0-2b-init`。本分支已接入 [AgentBench+FoldBench 统一记录](20261028-agent-full.md)，作为旧版本、不同模型的独立实验保留；当前主线是原版 Qwen3.5-2B 与 TB4，不合并版本或权重的分数。

## 问题与判定

核验当前 Scinetics 2B init 在 Terminal-Bench 2.1 上的端到端任务成功率。完整一次基线的分母为官方 89 题；只有 Harbor 为每题写出有效 reward、任务身份和官方 verifier 均可核验时，才报告全量准确率。模型有效失败计入分母；环境异常、缺失结果或无效 verifier 不计作模型 0 分，单独记录并在必要时单独续跑。此单次本地基线不等同 leaderboard 的多次重复结果。

## 冻结协议

| 项目 | 固定值 |
|---|---|
| 数据 | 官方 Terminal-Bench 2.1，`harbor-framework/terminal-bench-2-1`，89 题；源码提交 `7131e4375048a0e408a8fb404b5f499d726b695b` |
| 模型 | `scinetics-v0-2b-init`；权重 SHA256 `dfd174062af9218e1af80f98d8894a330c642c869c7f351f82a9954f8a4c880f`，4,614,351,440 bytes |
| Agent | Harbor 0.25.0 / Terminus-2；单次 attempt，每次并发 1，最多 200 轮 |
| 推理 | SGLang 0.5.22；non-thinking；temperature 1.0、top-p .95、top-k 20、presence penalty 1.5；context 32,768，输入预算 22,528，最大输出 8,192；固定 seed 42 |
| 容器 | 官方任务 Docker 环境与 verifier；H100 上独立 data-root/socket 的 rootful Docker daemon，任务容器不使用 GPU；镜像经节点代理和 registry mirror 拉取 |
| 判定 | 89/89 个有效 reward 后报告一次通过率；保留逐题轨迹、任务日志、官方测试报告和 Harbor 原始结果 |

## 资源与安全边界

2026-10-28 UTC 探测时，node-3 的 H100 GPU 7 已有进程、显存约占 57.4 GiB 且利用率 100%；因此推理服务放在 Pro5000-3 GPU 0，不在 yjx 的 H100 上加推理负载。启动前该卡有约 57.8 GiB 空闲显存；SGLang 权重载入后约用 11 GiB，静态显存比例限制为 .25，单请求并发。Pro5000-3 上服务只绑定回环地址；H100 通过 SSH 本地转发访问。H100 只运行 Harbor 和 CPU 容器任务。Pro5000-3 没有 Docker daemon，容器保留在 node-3 的私有 rootful Docker daemon，保留官方任务的容器资源限制。

跨池复制方案：从已校验的 H100-NAS 只读服务视图复制 2B init 权重及其 tokenizer/config 小文件到 `/nas/nas4/users/wzc/benchmarks/models/scinetics-v0-2b-init/`；启动前对权重和目录文件逐项重算 SHA256，并确认与 H100 源副本一致。Pro5000-NAS 与 H100-NAS 是独立存储域，路径相同不视为副本一致。

GPU 服务限制为一条在途请求、32K 总 token、静态显存比例 .25。任务 runner 要求 `/tmp` 留有至少 100 GiB；镜像下载前核对磁盘余量。所有服务只终止本实验创建的进程，不停止其他用户进程。

## 10 月 28 日执行过程

- Terminal-Bench 2.1 仓库已完整克隆到 `/nas/nas8/users/wzc/benchmarks/Terminal-Bench-2.1`；`tasks/` 下核得 89 个任务目录。
- 2B init 模型只读副本已复制至 Pro5000-NAS，权重 SHA256 与 H100 源一致；SGLang 0.5.22 / PyTorch 2.14.1+cu130 已安装，模型 `/v1/models` 健康检查通过，纯文本请求生成返回 HTTP 200。SGLang 0.5.22 的 Qwen3.5 纯文本预热触发多模态 offset 索引异常；在 Pro5000 环境的 `sglang/srt/multimodal/processors/qwen_vl.py` 加了 guard，让无效 offset 回退到通用 RoPE 路径，原文件备份为 `.py.wzc-orig`，补丁文件 SHA256 为 `d30d0921f9eac0554cc7f2687945e8efb71f24a6af7988c94e28127f3e96a7df`。
- 2.1 当前 run ID：`tb21-2binit-full-20261028-r9`（node-3 CPU runner，最大运行 64,800 秒；Pro5000-3 GPU0 SGLang 服务）。Harbor 每题并发为 1。r8 的 `fix-git:20260403` 镜像拉取进程长时间无进展，且各 layer 下载完成后镜像仍未注册；已仅停止自己的 r8，并将脚本改为每 240 秒超时后重试，保留已有 Docker layer 缓存，r9 已重启。镜像就绪后依次做 2.1 oracle smoke、2B smoke，再预取全套任务镜像并运行 89 题。全套预取最多 3 个镜像并行；Harbor 任务仍单并发。此前 Harbor smoke 因 Docker Hub 网络超时无效，已在 `runtime-cpu/` 和 Harbor `result.json` 保留异常记录；异常 trial 不算 0 分。Harbor 的 CLI 在 trial 异常时仍可能以 0 退出，所以 runner 显式检查 reward/error 计数后才进入后续阶段。
- 89 个任务使用 89 个镜像标签，manifest 压缩总量约 19.5 GiB，按 layer digest 去重后约 15.6 GiB。GPU guard 每分钟检查 Pro5000 GPU0 显存和服务健康；连续两次显存低于 10 GiB 或接口异常时，只停止本实验 runner 和本实验 SGLang PID。FoldBench 的 2B 结构预测适配不属于本实验；该模型结果不会填入 FoldBench。

## 运行结果

10 月 29 日重新检查原始回执：r9 于 10-28 16:21:10 UTC 结束，`state=FAILED`、exit code 1；任务日志为 `oracle smoke had invalid or missing trial result; refusing to continue`。`fix-git:20260403` 镜像拉取日志已记录成功及 digest `sha256:389b9c8247610c2c5be080b1ac00429007c2c69bf57f7f26c79f0f75ba2d5c74`，但 oracle 保留的 trial 仍为 Docker Hub 超时异常，`verifier_result=null`，不能据镜像完成推断 oracle 成功。

模型 smoke 只有 1 个异常 trial；此前误进入的全量 job 留下 3 个异常 trial、86 个 pending、0 个有效 reward。这些是无效基础设施尝试，不能将 Harbor 的 `mean=0.0` 当作模型成绩。完整分数为 `null`；未完成 89 题有效评测。

05:31 UTC，Pro5000-3 上 PID 2075386 的模型 API 仍健康，GPU0 利用率 0%、占用 11,097 MiB；guard 最后一条记录在 10-28 16:20:28 UTC，CPU runner 已不在运行。本次合并只读核验，未启动或停止服务。遗留服务处理与后续任务由统一记录接管。

## 产物与接续

原会话 `01a17b46-7e00-7751-8dfc-ad013d8067e0` 的请求、可见结论和产物索引已独立保存在 [接收目录](/nas/nas8/users/wzc/experiments/agent-full-20261028/merge-20261029)。原产物根为 `/nas/nas8/users/wzc/experiments/agent-benchmark-20261028/tb21-qwen2b-init-full1`，包括 `run-cpu.sh`、`harbor-{oracle-smoke,qwen-smoke,full}.json`、`pull-task-images.sh`、`gpu-guard.sh`、`model-identity.json` 和 Harbor 结果。

跨池复制凭证在 `/nas/nas8/users/wzc/experiments/agent-benchmark-20261028/tb21-qwen2b-init-pro5000-3/model-replica-receipt.json`。Pro5000 环境的 SGLang 补丁本次 SHA 核验通过，`.wzc-orig` 仍在；未重新计算整份 4.61 GB 权重，身份依据原复制校验回执。

若后续恢复该分支，应使用新 attempt 保留旧失败，确认 oracle 实际测试及 reward 通过后再启动模型任务。现有脚本仅检查 Harbor error/trial 计数，仍须补足 oracle 正确性校验；不能只凭 CLI 退出码或 job 目录存在放行。当前优先推进统一记录中用户已选定的 TB4。
