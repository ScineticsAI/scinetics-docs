# AgentBench+FoldBench：2B 评测与产物

本页是 AgentBench+FoldBench 的统一执行入口，承接搜索、终端和结构预测的结论与待办；各实验的详细协议和原始产物保留在其正本。2026-10-29 已吸收会话 `01a17b46-7e00-7751-8dfc-ad013d8067e0` 的产物与结论，继续推进不再依赖该会话。

2026-10-29 05:32 UTC 核验：**尚无完整 2B 基线。** BrowseComp 已完成并自评 26/1,266 题，因 Exa 配额停止；TB4 参考解单题通过，模型全量尚未启动；接入的 TB2.1 旧作业已失败退出；FoldBench 缺完整参考结构及模型适配。用户当前选定 BrowseComp 全量和 Terminal-Bench 4.0 全量，并指定 BrowseComp judge 同样使用 Qwen3.5-2B。该搜索分数属于同模型自评，不等同于独立强模型评分的公开榜单。上一轮[小规模验证](20261028-agent-benchmark.md)不能替代本次全量成绩。

## 合并后的评测边界

| 分支 | 模型与分母 | 已核验结论 | 详细正本 |
|---|---|---|---|
| 搜索主线 | 原版 Qwen3.5-2B；BrowseComp 1,266 题 | 26 题完成并自评，3 题判对；仅为已评分子集，完整分数 `null`；Exa `rate_limit` 停止 | 本页及 `browsecomp-v2/summary.json` |
| 终端主线 | 原版 Qwen3.5-2B；TB4 66 题 | `interleaved-vigenere` oracle 1/1 通过；这不是模型成绩。63 个 CPU 任务尚未开始，3 个 H100 任务按用户要求等待 node-3 空闲卡 | 本页及 `tb4-oracle-smoke2/summary.json` |
| 旧终端分支 | Scinetics `scinetics-v0-2b-init`；TB2.1 89 题 | 任务源码完整；r9 在 10-28 16:21 UTC 失败退出，0 个有效 reward；旧异常不可填为模型 0 分 | [TB2.1 实验](20261028-terminal-bench-2-1.md) |
| 结构预测 | FoldBench；9 类任务、1,522 个组装体 | 源码、目标清单与示例已下载；完整参考包和 2B 结构输出适配未就绪，无分数 | [FoldBench](../benchmark/scientific/foldbench.md) |

两个“2B”不是同一 checkpoint：本页主线权重 SHA256 为 `aa33250c4fc64891ddfaba3a314fd9542ea371843c387178b425fbcc5ed680b1`；旧 TB2.1 的 Scinetics init 为 `dfd174062af9218e1af80f98d8894a330c642c869c7f351f82a9954f8a4c880f`。模型身份、TB2.0/2.1/4.0 版本和采样协议分别保留，不能合并分数。TB2.1 作为已接收的旧分支保留，不替代用户后续选定的 TB4 主线。

## 目标与范围

搜索主基准采用 [BrowseComp](https://openai.com/index/browsecomp/) 官方 1,266 题；终端采用用户指定的 [Terminal-Bench 4.0](https://www.tbench.ai/news/terminal-bench-4-0)，不沿用旧 2.0 的 89 题分母。GAIA 是浏览、文件、多模态及工具的综合评测，本轮不扩展第三套基准。搜索轨迹完整保存，主指标仍是最终答案正确率。

## 预定协议

- 模型：原版 Qwen3.5-2B；权重及 tokenizer/template 身份沿用上一轮已对官方 revision 核验的文件，本轮启动前再次核对。主运行固定 non-thinking；不根据题目结果选择模式或重试直到通过。
- BrowseComp：官方加密 CSV 全部 1,266 题，按问题 SHA256 固定顺序；reference 仅进入独立评分请求，不进入解题消息。单次采样，32K context、每次最多 8K 输出，预留 2K token 计数余量；最多 25 次工具调用、40 次模型调用；temperature=1、top_p=1、top_k=20、presence_penalty=2、seed=42。Exa 匿名 MCP 搜索与网页读取，单并发；上下文超预算时丢弃最早完整工具交互，保留最初问题。工具预算耗尽后请求无工具最终回答。
- Judge：用户明确指定同一 Qwen3.5-2B，单独会话、non-thinking、temperature=0、最多2048输出；使用冻结官方 GRADER_TEMPLATE。先做6个已知正误的合成接入测试；该测试不证明困难问题的评分质量。解析 yes/no 值；无明确字段、异常或过期评分不记0分。
- Terminal-Bench 4.0：冻结 v4.0.0，任务与 verifier 不改；默认官方资源、独立 verifier 与8小时任务超时。需先核对完整任务集合、GPU和磁盘资源，以及 Harbor 版本的 schema 支持。资源不满足的任务不得降配后冒充正式成绩。
- 失败处理：完整轨迹与逐步断点保留；Exa配额或基础设施错误停止批次，剩余题目不计0；恢复同一未完成工具调用，已完成问题不重采样。完整分数要求官方全集均完成有效评分。原始失败回执保留。

## 资源与产物

授权 node-3 与 yjx 共卡；2B服务使用 GPU7，最多2个请求、32K KV池，沿用已验证的约9GB增量显存配置；yjx进程只读观察。2026-10-28 14:58 UTC，各卡约57.4GB已用、23.6GB空闲。TB4任务GPU需求另行核验，不能将模型服务能共卡推定为任务训练/性能测试能共卡。

产物根 `/nas/nas8/users/wzc/experiments/agent-full-20261028`；实现 worktree `/nas/nas8/users/wzc/code/AI4AI-worktrees/agent-full-20261028`，基于 `e8109f1`。数据、完整响应、judge输出、运行环境不入Git。大型下载从node-3直连官方资产CDN，未走集群代理；仅小型GitHub元数据使用代理/连接器。

## 当前证据

BrowseComp CSV 已直连下载（约1.2MB）；官方评分源码已归档。官方示例 `grade_sample` 返回 `match.group(0)`（`correct: yes`），下游却比较 `yes`，本地适配明确提取值，保留源码以便审计。新回归覆盖解密、标签解析、工具调用断点、金标隔离、上下文折叠、缺失分母及过期评分；连同原模块共16项通过。

TB4 官方预构建任务包已下载并核验：452,093,597 字节，SHA256 `6d2c57cbcb1a75b5cdc0b0f989747fa68cdc65df8ff0a6893045a70ced7e668e`，源码 commit `452bf305c6daa62fc59061d22133a7cbc7c1572e`。尚未启动 TB4 模型全量。

## 正式执行前的修正与进度

- v1 judge合成检查仅1/6得到可解析正确标签，且USA/United States等价判断错误，原始输出保留在 `browsecomp/preflight.json`。v2保留官方评分标准，增加语义等价说明及JSON schema格式约束；6/6检查通过，见 `browsecomp-v2/preflight.json`。这不是困难题评分可靠性的证明。
- v2全量数据与协议位于 `browsecomp-v2/`。第一次启动因独立环境缺少jinja2停止（尚无模型答案）；安装后第二次启动在真实工具交互的token计数处发现OpenAI字符串arguments与HF模板对象arguments的表示差异。计数时转换副本，线上请求保留原格式；已完成答案及成功工具调用均未重跑。两次失败日志、execution历史和调用断点保留。
- 15:20 UTC实测：8/1,266题完成并评分，15次工具调用、0工具错误；子集自评0个正确，完整分数为null。运行仍在继续，后续状态以 `browsecomp-v2/summary.json` 为准。
- TB4完整包SHA通过，实际66题（63 CPU / 3 H100），66题均使用独立verifier；Harbor0.25.0解析全部task.toml通过。GPU题为 `fp8-rmsnorm-gemm`、`jax-speedrun-gpu`、`math-eval-grader`。其中JAX任务要求H100、1000GiB存储并考核限时训练。用户已明确选择等待 node-3 空闲卡；任务性能评测不能与 yjx 满载共卡。空闲卡自动调度尚未验收，不能把等待计划写成已进入自动队列。
- `tb4-full/plan.json` 固定66题全部文件与资源、单次采样、串行任务、200轮、官方8小时任务timeout；执行器先处理CPU任务，GPU题保留在总分母，未运行题不计0分。`tb4-full-plan` 是早期prepare配置，仅作准备记录，不作为实际执行结果。
- 2B权重/config/tokenizer/template在本轮重新计算SHA，4/4与原官方校验身份一致；`runtime/model-verification.json`。增量显存约9.5GiB，GPU7仍余约14GiB，其余卡未新增进程。
- 实现worktree提交 `7b34b70`，合入AI4AI本地main `055dfbb`；18项针对性回归通过，工程文档检查通过，未推送。继承工作区的训练锁漂移不在本轮修改范围。

## 10 月 29 日接续核验

- BrowseComp 的 token 计数器曾把 Transformers 返回的映射长度当作 token 数。修复后逐轮审计，两个超出既定输入预算的结果移入 `browsecomp-v2/invalid-attempts/context-counter-v1/` 并按原协议重排；保留原答案、评分和原因，不按答对与否选择重试。修复提交 `2f9c29d` 已合入本地 main `c603dd2`，相关回归共 19 项通过。
- 10-29 配额恢复探测成功后曾续跑；03:29:59 UTC 再遇 Exa `rate_limit`，执行状态为 `STOPPED`。当时 26 题已完成并评分，3 题自评正确，88 次工具尝试含 2 次错误，另有 1 题断点；全量分数仍为 `null`。断点与全部成功工具回执保留。
- TB4 第一次 oracle 因 verifier 镜像启动超时无效；补齐镜像缓存后，第二次 `tb4-oracle-smoke2/summary.json` 记录 1 个有效 reward、accuracy 1.0。`tb4-full/` 仅有准备产物，未发现模型执行回执；其计划仍引用第一次 oracle，启动前须记录并绑定已通过的第二次验收。
- 接收的 TB2.1 r9 并未一直运行到早晨：资源执行器记录 `FAILED`、exit code 1，任务日志明确拒绝通过无效 oracle。`fix-git:20260403` 镜像后来拉取成功，但不能据此推断 oracle 或模型完成。此前误进入全量留下 3 个异常 trial，均无有效 verifier reward。
- 05:31 UTC 只读检查发现旧 Pro5000-3 GPU0 的 Scinetics 服务仍存活（PID 2075386，端口 18805），GPU 已用 11,097 MiB、空闲 61,735 MiB、利用率 0%；其 guard 最后回执在 10-28 16:20 UTC。合并没有启动、停止或迁移作业；该遗留服务的接管或回收须纳入后续资源处理，不能再称为有健康评测队列消费的服务。

## 原会话产物接收

来源会话：`01a17b46-7e00-7751-8dfc-ad013d8067e0`。源文件已逐项读取；保留 45 条用户请求及可见助手消息，并为 50 个脚本、配置、回执和日志登记 SHA256。接收目录为 [merge-20261029](/nas/nas8/users/wzc/experiments/agent-full-20261028/merge-20261029)，其中 [manifest.json](/nas/nas8/users/wzc/experiments/agent-full-20261028/merge-20261029/manifest.json) 记录来源指纹和产物位置，另有旧任务结果、r9 状态与本次只读核验快照。该目录独立于 Codex 会话存储；未复制凭据、系统指令或内部推理内容，未删除原会话。

| 接收产物 | 正本位置或复用入口 |
|---|---|
| FoldBench 源码、9 份 CSV、示例、评分脚本 | `/nas/nas8/users/wzc/benchmarks/FoldBench`，提交与缺失项见 [FoldBench](../benchmark/scientific/foldbench.md) |
| TB2.1 官方 89 题 | `/nas/nas8/users/wzc/benchmarks/Terminal-Bench-2.1`，提交 `7131e4375048a0e408a8fb404b5f499d726b695b` |
| TB2.1 runner、Harbor 配置、镜像预取、失败结果、GPU guard | `/nas/nas8/users/wzc/experiments/agent-benchmark-20261028/tb21-qwen2b-init-full1`；保持失败记录，恢复需新 attempt 并核验 oracle 实际 reward |
| Scinetics init 跨池副本凭证 | `agent-benchmark-20261028/tb21-qwen2b-init-pro5000-3/model-replica-receipt.json`；原权重在 H100-NAS，副本位于 Pro5000-NAS `/nas/nas4/users/wzc/benchmarks/models/scinetics-v0-2b-init` |
| SGLang 0.5.22 兼容补丁 | Pro5000 环境 `sglang/srt/multimodal/processors/qwen_vl.py`；本次重算 SHA 与旧记录一致，原件 `.wzc-orig` 存在；不能把此环境与当前原版 Qwen 服务混为一套 |
| Codex 会话 ID 显示设置 | `/nas/nas8/users/wzc/.codex/config.toml` 的 `[tui].status_line` 已含 `session-id`；当前顺序为 `thread-name, session-id, model-with-reasoning, context-used`。备份 `config.toml.before-session-id-statusline.bak` 存在；本次未覆盖之后对显示顺序的修改 |

## 接下来的工作

1. 以本页继续维护两个模型、各 benchmark 的身份和独立结果。原会话的“运行直到成功”理解为修复基础设施并完成有效评测，不重采样到模型答对。
2. BrowseComp 等 Exa 配额恢复后从断点续跑；免费入口的小规模成功不能视为全量配额保证，同模型 judge 限制始终标注。
3. TB4 把已通过的 oracle 接入全量计划，完善镜像预取、进程清理和资源等待，再跑 63 个 CPU 任务；3 个 GPU 任务等待 node-3 独占 H100，满足官方存储与性能要求后执行。
4. FoldBench 补齐官方 1,522 个参考结构及其校验，先判断选定 2B 是否具备结构输出能力，再实现适配并验收官方 scorer。没有兼容预测文件之前不填分数。
5. 旧 TB2.1 资源与当前主线统一核对后处理；不直接重启 r9，不扩大当前 node-3 授权。原 runner 的代理下载配置不作为新下载的授权，后续仍遵循当前的大流量下载规则。
