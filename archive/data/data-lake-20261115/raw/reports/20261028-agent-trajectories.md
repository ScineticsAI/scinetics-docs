# 通用 Agent 轨迹数据调查：以 Web Search 为主

观察日期：2026-10-28 UTC。**已有足够的公开搜索轨迹支持一轮训练数据试选；优先看 OpenSeeker、OpenResearcher、DeepDive、REDSearcher、S1-DeepResearch 和 Nemotron search。** 对当前 Qwen3.5-2B，建议先验证短轨迹、工具调用及引用，再逐步增加长程搜索。下面是来源调查，不表示这些数据已经下载、清洗或进入 Scinetics 训练集。

本次核对了原作者数据卡、公开文件目录及部分预览；实际流式读取 OpenSeeker、Nemotron v2 search、S1 各一条原生 JSONL，分别确认 11、29、17 条消息。OpenSeeker 的工具观察编码在 user 消息中，适配时不能只按 role=tool 抽取；单条结构检查不代表全库通过。13 个主要来源另通过 HF 镜像保存了 revision 和文件清单。没有做全量记录审计，因此公开计数、许可与质量声明仍属于来源方口径。动态网页、正文提取及教师生成方法会影响实际可复现性。

## 优先候选

完整搜索轨迹应至少包含问题、assistant 动作/调用参数、真实或明确标注为模拟的 observation、后续决策与最终回答。**QA 数、轨迹数、对话轮数和切片训练行数分别计数**；一个问题可能有多次 rollout。

| 来源 | 可获取规模与格式 | 搜索适配及边界 | 数据卡许可 / 建议 |
|---|---|---|---|
| [OpenSeeker v1](https://huggingface.co/datasets/PolarSeeker/OpenSeeker-v1-Data) | **11,677 行**；JSONL，`trajectory`、工具调用数、正确性标签 | 多跳搜索完整对话；预览同时出现 Correct 和 Incorrect，不能全部当成功 SFT | MIT；高优先级，成功与失败分开保留，按调用数分层 |
| [OpenResearcher](https://huggingface.co/datasets/OpenResearcher/OpenResearcher-Dataset) | 卡片称约 96K，当前页面计 **97,630 行**，16 个配置；Parquet，`messages` | reasoning、工具调用、observations 齐备；GPT-OSS-120B 在自建语料搜索环境生成。长轨迹不能假定可无损映射到实时搜索 | MIT；适合作为主力扩充。按 `qid`/问题分组去重及划分，核清配置间同题 rollout |
| [DeepDive](https://huggingface.co/datasets/zai-org/DeepDive) | **858 条 `trajectories_sft`**；另有 1,016 条 `qa_sft`、2,234 条 `qa_rl` | 真正轨迹只有 858；QA 两个 split 的 conversation 为空；实际文件字段以 Parquet schema 为准 | Apache-2.0；规模小、边界清楚，适合首轮适配 |
| [REDSearcher SFT](https://huggingface.co/datasets/Zchu/REDSearcher_SFT_10K) | **10K 行**；Parquet，`messages`、`meta`、`system_prompt` | 中英文长程搜索；预览消息数 24–358；RL-1K 是另一份数据，不与 SFT 计数混合 | MIT；适合补长程与中文，需要核完整 observation 和成功筛选 |
| [S1-DeepResearch-15k](https://huggingface.co/datasets/ScienceOne-AI/S1-DeepResearch-15k) | **约 15K**；JSONL，`messages` + `meta` | 中英文；可验证的多跳问题和开放研究报告两类，部分任务涉及附件/图像；两类不能共用简单 EM 指标 | Apache-2.0；优先选纯文本部分，补研究报告及引用能力 |
| [Nemotron-SFT-Agentic-v2 / search](https://huggingface.co/datasets/nvidia/Nemotron-SFT-Agentic-v2) | 发布文件为 **`data/search.jsonl`**；卡片叙述 6,977，统计表 `search_graph_walk` 为 5,968，**数量冲突未全量核清** | Wikidata 派生问题、通常 10–30 次搜索；messages、tools 和 metadata。网页 viewer 有 schema CastError，应按独立 JSONL 加载 | CC-BY-4.0，另列 Apache/MIT 来源许可；高优先级候选，先做全量行数/schema核验 |
| [EntiWeave](https://huggingface.co/datasets/jxg25/EntiWeave) | **6,018 条 `train_sft`**；另有 4,486 train QA、100 eval；trajectory 是 JSON 字符串 | search/click/visit/retrieve/finish；约 42 轮。卡片总数 10,635 与三 split 相加 10,604 不一致；版本工具不同 | CC-BY-4.0；次优先，保留版本字段，eval 严格隔离 |
| [SimpleDeepSearcher](https://huggingface.co/datasets/RUC-AIBOX/0.5k-data-SimpleDeepSearcher) | 仓库名 0.5K，文件名 `0.8k_train_data.json`，viewer **871 行** | `output`、`output_text` 保留搜索过程，使用特殊搜索标记；不是标准 function-calling JSON | 未见数据专属许可字段；适合方法/格式研究，许可确认后才准入 |

OpenSeeker v2 论文报告 10.6K 训练数据，但本轮没有核实对应独立公开数据包，不能用论文训练量替代已确认的 v1 数据。OpenResearcher 的 corpus 是检索环境语料，不是另一批轨迹，不能与轨迹行数累加。

## 通用工具与浏览器补充

| 来源 | 能补什么 | 使用边界 |
|---|---|---|
| [Toucan-1.5M](https://huggingface.co/datasets/Agent-Ark/Toucan-1.5M) | 发布方称 150 万以上轨迹、495 个 MCP、2,000+ 工具；包含真实执行、多轮及并行调用；Apache-2.0 | 泛工具主力候选；须筛出搜索/读取任务。不同教师配置及精选 SFT 可能重叠，不能简单累加；教师质量标签需独立验收 |
| [Nemotron-SFT-Agentic-v4](https://huggingface.co/datasets/nvidia/Nemotron-SFT-Agentic-v4) | 2026-10 新版 tool_calling、knowledge_agent，调用和返回均在对话；OpenMDW-1.1 | 数据卡说明 v4 更新工具调用并增加知识代理；当前文件没有独立 search 包，因此 v2 search 仍需单独看。知识工具材料不等于真实网页搜索 |
| [WebChain v2](https://huggingface.co/datasets/webagentlab/webchain) | **31,675** 条清洗后人类浏览轨迹、317,682 步；截图、动作、页面结构；CC-BY-4.0 | UI/浏览器导航，不直接等于文本 web search。31,675 trace-SFT 与 39,332 sliding-window 行是同源视图，不能相加；trace 约 193GB |
| [AgentTrek](https://huggingface.co/datasets/xlangai/AgentTrek) | Web 教程驱动的 GUI 轨迹；公开 JSON 为 **52,594 个对话训练行/轮** | 不把 52,594 宣称为完整独立任务轨迹数；适合 DOM/页面动作，不是最直接的 search/fetch 冷启动来源 |
| [xLAM function-calling 60K](https://huggingface.co/datasets/Salesforce/xlam-function-calling-60k) | 工具选择/参数生成；CC-BY-4.0，访问需接受条件 | 主要是 query/tools/answers 监督，不当作完整多轮搜索轨迹；可补格式训练 |
| [Assayo web-research-trajectories](https://huggingface.co/datasets/Assayo/web-research-trajectories) | 30 条手工研究轨迹与质量 rubric，web_search/open_url | 小规模审计参考，不是大规模训练主料 |

Mind2Web、WebLINX、WebArena 等也是浏览器任务的重要入口，但应单列 UI 动作赛道，不能把 benchmark 题集大小当成已开放的成功训练轨迹量。

## 与 Terminal-Bench 对应的轨迹补充

这组用于终端/代码 agent，不替代上面的搜索数据。训练时仍需排除相同评测任务及其变体。

| 来源 | 发布范围 | 适配判断 |
|---|---|---|
| [AgentTrove](https://huggingface.co/datasets/open-thoughts/AgentTrove) | 卡片 **1,696,847 行**，来自219个来源；Apache-2.0；Harbor / Terminus-2 | 覆盖shell、修复、数学、竞赛与通用计算机任务。卡片schema写messages，实际viewer为conversations；来源异构且reward可能缺失，不能全当成功SFT，也不能与其组成源累加 |
| [OpenThoughts-Agent-SFT-100K](https://huggingface.co/datasets/open-thoughts/OpenThoughts-Agent-SFT-100K) | 卡片称100K，当前viewer约94.3K；另有[1K子集](https://huggingface.co/datasets/open-thoughts/OpenThoughts-Agent-SFT-1K)及316/3.16K/10K/31.6K规模阶梯；Apache-2.0 | GLM-4.7-AWQ教师、Terminus-2，至少5模型轮；viewer包含timeout及summarization片段。先核分母、成功标签与同trial切片，不将各规模相加 |
| [SWE-smith trajectories](https://huggingface.co/datasets/SWE-bench/SWE-smith-trajectories) | 官方[资产页](https://swesmith.com/getting_started/assets/)明确发布5K专家轨迹；50K+是任务实例量 | 适合代码仓库修复训练；5K轨迹与任务库严格分开。环境、工具格式及所用训练子集以固定版本核验 |
| [SWE-Gym OpenHands SFT](https://huggingface.co/datasets/SWE-Gym/OpenHands-SFT-Trajectories) | **491行**，train.success.oss，messages；MIT | 规模小，可做OpenHands/CodeAct格式适配；SWE-Gym任务、sampled trajectories与verifier数据另计，不混成491个独立问题 |

## 容易误计的项目

- [WebShaper 当前公开包](https://huggingface.co/datasets/Alibaba-NLP/WebShaper)：500 行字段为 question、answer、formalization、urls，未见完整 tool-observation 对话。适合作为 QA 种子；第三方生成的同题 rollout 是另一项来源。
- [WebDancer 模型卡](https://huggingface.co/Alibaba-NLP/WebDancer-32B)、[WebThinker collection](https://huggingface.co/collections/lixiaoxi45/webthinker)：论文、模型和推理代码公开不自动说明完整训练轨迹公开。本轮未确认可直接下载的作者全量训练轨迹包。
- [Search-R1](https://arxiv.org/abs/2503.09516) 类搜索 RL 项目应区分 QA/reward 输入、检索语料、运行时 rollout 与作者实际发布的轨迹。不能把 HotpotQA/NQ 等 QA 数写成 trajectory 数。
- [WebGPT comparisons](https://huggingface.co/datasets/openai/webgpt_comparisons) 约 19.6K 行是成对答案、引用摘录和偏好分数，不是完整浏览动作轨迹，可用于答案/引用偏好研究。
- [AgentInstruct](https://huggingface.co/datasets/microsoft/orca-agentinstruct-1M-v1) 的约百万条是由 agent 系统生成的 instruction-response 对；生成方法使用 agent 不意味着样本本身是 agent 轨迹。
- GAIA、BrowseComp、xbench-DeepSearch、WebWalkerQA 属于评测输入。公开评测日志可用于分析，但纳入训练会污染相同 benchmark；加密/canary 字段应保留，解密题目不公开重分发。

## 给当前 2B 模型的落地顺序

1. **小规模格式验收。** 先从 DeepDive 与 OpenSeeker 的短成功轨迹开始；完整保留工具 schema、参数、调用 ID、observation 和 final，确认 Qwen chat template/停止标记正确。不能以截断长轨迹制造没有答案或 observation 的残缺样本。
2. **按能力扩充。** OpenResearcher/REDSearcher 补搜索链与失败恢复，S1 补中文和开放研究，Nemotron search 补工具使用决策，Toucan 的搜索子集补真实 MCP 组合。这里不预先给混合比例，比例需由实际长度、唯一问题数及小试结果决定。
3. **隔离训练与评测。** 至少按规范化问题、源题 ID、同题 rollout、题目变体分组，核查来源和 benchmark 的关系；测试问题不能用于调提示。网页结果命中 benchmark 答案页另记污染事件。
4. **区分质量维度。** 格式有效、调用执行、最终答案正确、来源支持、引用完整、工具失败后的行为分别验收；Correct 标签或工具 HTTP 200 都不足以独立判定好轨迹。
5. **固定训练 mask。** 默认仅监督 assistant 内容/调用，不监督 user/tool observation；是否监督教师 reasoning 单列实验。错误轨迹保留给偏好/恢复研究，不与正确 SFT 无差别混合。

这份推荐针对数据适配成本和当前模型的已知单题问题，尚无本地训练效果对比。benchmark 接入范围见 [Agent 评测协议](../../../../../benchmark/agent.md)。

## 核验依据

正文链接指向原作者/发布者页面。镜像元数据回执保存在 `/nas/nas8/users/wzc/experiments/agent-benchmark-20261028/research/metadata-receipt.json`，包含 revision 与文件目录；它不证明全量字节已下载或许可已完成训练准入。网页 preview 与论文口径有差异时已在表中保留，后续下载应按固定 revision 重算分母。
