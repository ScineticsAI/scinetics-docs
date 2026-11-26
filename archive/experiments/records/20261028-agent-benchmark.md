# 通用 Agent benchmark 补全与 Qwen3.5-2B 基线

观察日期：2026-10-28 UTC。状态：**smoke 执行与分析完成；正式全量未完成**。已补上独立执行、冻结协议和结果审计，跑通官方参考解及一次 Qwen 单题成功。89题全量、Web独立语义及引用评分尚未完成，不能宣称整套 benchmark 正式 ready。来源调查见[公开轨迹 survey](../../data/data-lake-20261115/raw/reports/20261028-agent-trajectories.md)，稳定规则见[Agent 协议](../../../benchmark/agent.md)。

## 最终结果（11:47 UTC 汇总）

| 项目 | 结果 | 有效范围 |
|---|---|---|
| Terminal-Bench fix-git / oracle | 2/2测试通过，reward=1 | 官方任务/评分依赖已跑通 |
| fix-git / non-thinking v1 | 2/2测试通过，reward=1；27轮，约175秒 | 单题有效成功，不能外推89题 |
| fix-git / thinking v1 | 原始0分，最终audit判无效 | 输入+输出超context的400被900秒timeout包装，属于配置混杂 |
| fix-git / thinking v2 | 900秒超时，2/2测试失败，reward=0；110轮 | 有效单题失败；未再出现context 400，保留官方超时与测试 |
| fix-git / non-thinking v2 | 默认工作目录被模型操作破坏，后续exec失败；无reward | 运行中断，不能伪造正式0分 |
| WebWalkerQA 5题 / thinking | 9/9工具调用成功，2/5非空final，2个空final、1个长度耗尽；1题带URL | 答案正确率null，无独立judge |
| WebWalkerQA 同5题 / non-thinking | 7/7工具调用成功，5/5非空final；1题带URL | 答案正确率null；非空不代表正确 |

最终判读以 `terminal-audit.json` 及各尝试的 `audit-final.json` 为准，旧原始回执保留。v1与v2不合并，单次成功和失败不能构成模式优劣的统计结论。当前可以支持继续开发/小规模比较，尚不支持公开完整基准分数。模型卡公开的是 [BFCL-V4/TAU2 等成绩](https://huggingface.co/Qwen/Qwen3.5-2B)，本轮未定位该2B型号的官方Terminal-Bench分数。

代码已进入 AI4AI 本地 main，最终审计提交 `e8109f1`；11项回归测试通过，未推送。服务清理只针对本实验记录的进程与容器，回执为 `runtime/cleanup.json`。运行环境和模型仍可按冻结配置重建，但本次服务不继续占卡。

## 问题、范围与判定

用户授权补全 benchmark 并实际测试 Qwen3.5-2B，指定 node-3 与 yjx 共卡。本次检查固定模型能否完成真实 search/fetch 和官方 Terminal-Bench 任务，并区分模型失败、解析失败与基础设施失败。没有定位到 Qwen3.5-2B 官方模型卡公布的 Terminal-Bench 数字，因此结果是本地基线，不能宣称精确复现某个官方分数。

已发现 EvalScope 内含 Terminal-Bench/Harbor adapter；本次补的是运行依赖、固定协议和审计，不另写一套任务 scorer。Web search 复用现有 websearch-lab ToolHost。最小判定是 oracle 测试实际通过、模型完整轨迹与评分可审计；全量成绩须 89 题均完成有效评分。Web 语义成绩须独立 judge 覆盖，URL 存在仅作诊断。

## 身份与资源

- 实现：`/nas/nas8/users/wzc/code/AI4AI-worktrees/agent-benchmark-20261028/evaluation/agent`，分支 `agent-benchmark-20261028`，实现提交 `62d8eaf`（基于 `b64901e`）。已将相同入口接回 AI4AI 本地 main `69138b2`，随后 `b1152de` 复用既有公共哈希/原子写入函数；保留原有修改，未推送。
- 产物根：`/nas/nas8/users/wzc/experiments/agent-benchmark-20261028`，下文相对路径均指此处。
- 模型：`/nas/nas8/users/wzc/code/TechRound/artifacts/model/Qwen3.5-2B`，权重、config、tokenizer、template SHA 在 `model-identity.json`。四者与官方 HF revision `15852e8c16360a2fea060d615a32b45270f8a8fc` 的 LFS/Git blob 身份全部匹配，见 `runtime/qwen-official-verification.json`。
- 终端任务：官方 `laude-institute/terminal-bench-2`，commit `2fd12b88aafdd04a52c298e3940bcb189f9766d6`，89 个 task.toml。Harbor 0.25.0、LiteLLM 1.106.5；Docker 28.3.3，Compose 2.40.3。
- 推理：node-3 GPU 7，SGLang `0.0.0.dev1+gb4822bae0` / torch 2.14.1 / transformers 5.19.0。服务绑定 127.0.0.1:18803；CUDA graph 关闭，32K context、最多 2 并发、32K token pool、seed=42。
- 共卡方案：用户明确允许。yjx 每卡约 58GB；本次服务约 8.5GB，GPU 7 尚余约 14GB。`mem-fraction-static=.40` 是启动时可用显存的比例，不能理解成整卡 40%。不终止或修改 yjx 进程。
- 容器只用于 CPU 终端任务；rootless 无法执行 CPU 配额，已改实验独立 rootful daemon（独立 socket/data-root/address pool）。实际 inspect 确认 1 CPU、2 GiB 与官方 fix-git 资源相同；每个运行1并发，两个模式合计最多2个CPU任务。任务、模型输出与 runtime 留在 NAS/节点临时目录，数据不入 Git。

## 协议与尝试

Terminal 本地预算：Terminus-2，32K context，每次输出最多 8192、200 轮，temperature=1、top_p=.95、top_k=20、presence_penalty=1.5，各任务保留官方 timeout。每次尝试独立目录；配置与任务 SHA 冻结。先 `fix-git` oracle，再模型。thinking/non-thinking 独立记录，不混算。

Web 本地 v1：WebWalkerQA revision `c7ab3329a2a4a35ca569fdca369b61a3d1787e5b`，680 题，`webwalkerqa/source-receipt.json` 固定原包 SHA。选排序最前的 5 个问题 SHA；不给模型 answer/root_url，Exa MCP 免费入口，4 calls / 8 turns / 每次 2048 tokens；其余采样同上。同一5题的 non-thinking 后继属于探索性对照，不能称新 held-out 验证。judge 服务配置尚未提供，先验证真实执行。

| 尝试 | 实际观察 | 解释 |
|---|---|---|
| SGLang 1 | DeepGEMM JIT 需要 NVCC≥12.9，主机12.8 | 关闭该 JIT，保留失败日志；未修改共享包 |
| SGLang 2 | ninja 不在启动 PATH | 将已有环境 bin 加入 PATH |
| SGLang 3 | .15 可用显存比例不足 KV cache | .40 启动成功；未抢占其他任务 |
| SGLang 4 | 模型列表与推理请求通过 | 基础服务通过，不等于任务能力通过 |
| `webwalker-smoke1` | thinking=true；5题9次工具调用全部成功；2个非空 final，2个空 final，1个 length | `audit-v2.json` 纠正原始 summary 将空 stop 计为 completed 的诊断问题；原响应与旧回执保留 |
| `webwalker-nonthinking1` | 5题7次工具调用全部成功，5个非空final，1题附URL | 仍无独立语义/引用评分；采样固定为与thinking组相同，并非官方non-thinking推荐参数 |
| `tb2-oracle-smoke` | 容器创建时 NanoCPUs/cgroup 错误 | 未执行模型和 verifier；指标null，迁移独立daemon后重试 |
| `tb2-oracle-smoke2` | oracle执行；uv下载失败，脚本写reward=0但未执行pytest | `audit-v2.json` 将该次判为无效，不能视作参考解/模型失败 |
| `tb2-oracle-smoke3` | 参考解 reward=1，2/2 官方测试通过 | CTRF/pytest报告与reward一致；验证运行链路有效 |
| `tb2-qwen-thinking1` | 900秒超时、raw reward=0、2测试失败；trace发现context 400 | `audit-v2.json`标为无效：24,720输入+8192输出=32,912，超过服务32,768；不能作为纯模型0分 |
| `tb2-qwen-nonthinking1` | reward=1，2/2官方断言通过，27轮、174.72秒agent阶段 | 251,624 input / 6,739 output tokens（Harbor累计计数）；仅1题，不是全集成绩 |

环境准备：Docker Hub 直连失败、DaoCloud 对该镜像非白名单，改用直接镜像源，记录镜像 digest。系统安装 rootless 前置包时触发主机既有未完成的 Mellanox DKMS 配置失败；本次所需 uidmap/slirp/fuse 已装好，没有修复、卸载或重载共享 GPU/网络驱动。原日志位于 `/tmp/wzc-agent-benchmark-20261028/container-dependencies.log`。

## 证据与当前边界

11 项回归测试通过：任务身份/缺失分母、环境异常不计模型0分、任务变更检测、reference不进入模型、空最终答案、确定性选题、过期 judge 拒绝。代码测试不替代真实任务验收。

Web 首批 5题均搜索成功，只有1题最终答案带URL；独立语义与引用支持未评分，answer_accuracy=null。这能说明工具链可运行，不能说明答案正确率或全量稳定性。后续扩量应先固定搜索配额与独立 judge，再对正式 held-out 全量执行。

依赖修复只改变下载路径：`runtime/verifier-network.json` 将 `UV_DOWNLOAD_URL` 指向只读挂载的 uv 0.9.5（来自 PyPI wheel，二进制和重打包归档 SHA 在 `runtime/uv095/receipt.json`），并设置 Tsinghua PyPI index。官方测试脚本、题目、参考解、资源限制均未改。旧 raw reward 与原始 summary 保留，正确解释采用后继 audit。

工程检查：11项针对本模块的测试及 compileall、diff检查通过；项目文档检查通过。全工作区 verifier 检测到既有 scinetics 训练锁提交漂移，本次未改训练锁/训练源码，该检查未通过。两个模式运行共卡会改变延迟，未对 yjx 的训练吞吐影响作因果测量。89题的当前 `tb2-full-plan-v2` 已准备且有完整文件SHA，尚未执行全集；原 `tb2-full-plan` 为已被v2替代的冻结旧协议。

non-thinking Terminal 证据：`tb2-qwen-nonthinking1/summary.json`、`harbor/fix-git__EGnFT9N/result.json`、`agent/trajectory.json`、`verifier/ctrf.json`。执行 11:12:04–11:14:59 UTC，verifier 11:14:59–11:15:08 UTC；官方两项文件内容断言均通过。累计input包含重复上下文，不等于独立文本token数，不能用服务cache计数推断价格。

## v2：修正输入与输出预算

第一轮thinking长轨迹暴露运行配置缺陷：Harbor接收32768作为输入预算，同时请求8192输出；其token估算与Qwen实际计数还有偏差，触发context 400后反复压缩/重试，最终被外层AgentTimeout掩盖。虽然测试实际执行且失败，这一结果受到运行器错误混杂，不能直接归因模型能力。原始summary保留，后继audit将有效成绩设为null。

v2保留服务32768总context、8192最大输出，向Harbor声明22528输入预算，另预留2048计数/模板余量。scinetics-tb2-v2显式记录该变化；`tb2-qwen-thinking-v2` 和 `tb2-qwen-nonthinking-v2` 已在相同新协议下复跑，两者不与v1混算。新增测试验证配置预留，以及外层timeout包装内部context 400时拒绝记为有效模型失败。v1 non-thinking未遇到该错误且官方测试通过，仍作为v1单题结果保留。

v2 non-thinking 尝试在14个保存步骤后中断：轨迹中模型删除/移动了默认工作目录 `/app/personal-site`，后续 Docker exec 因默认cwd不存在而返回127，Harbor未产生 verifier reward。它与基础依赖故障不同，是模型操作触发的运行中断；仍不能在缺少官方评分时伪造0分。`tb2-qwen-nonthinking-v2/summary.json`保留valid_rewards=0、accuracy=null。不自动重试直到成功。

最终状态边界：survey与小规模实测完成；未执行89题全集及多随机重复，未对其他88题完成oracle/依赖验收，Web稳定配额与独立judge未配置。下一步应按固定协议完成这些验收后再宣告正式ready，不能把本次单题通过或代码测试数量当作全套能力成绩。
