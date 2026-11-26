# 通用 Web Search 后端调研与 Qwen3.5-2B 对照

状态：调研、实现与单题对照完成，2026-10-28 UTC。调研从 07:08:28 到 07:39:08，持续 30 分 40 秒，之后开始实现。18 个后端选项已接入，67 项本地测试通过；无需账户的 Exa MCP 曾真实检索成功，但模型运行时再次限额。模型自主调用臂未搜索；明确要求搜索时能合法调用；单独回放真实检索材料后答对阿司匹林。本文承接 [10 月 26 日的小测](20261026-qwen35-2b-toolcall.md)，单题结果不代表整体能力。

## 调研结论与实现选择

“Web Search”没有所有模型共用的一份标准后端配置。可以统一的是工具定义、调用循环和返回结构；搜索供应商、凭证、地域、内容提取和限额仍需单独配置。

本次采用：轻量 Python 执行器 + 可切换搜索适配器 + MCP 官方 SDK。模型侧支持本地 Transformers 和 OpenAI-compatible Chat Completions。统一工具也通过 MCP 暴露，便于接到 Qwen-Agent 等已有框架。单题测试无需完整 LangChain 或 GPU 推理服务。

| 层次 | 通用做法 | 本次设计 |
|---|---|---|
| 模型接口 | JSON Schema 描述函数，模型返回名称、参数和调用 ID | 对模型暴露较小的 `web_search` / `web_fetch` 工具集合；不把全部供应商名称塞进 2B 模型上下文 |
| 执行器 | 校验参数、执行工具、把结果按原调用 ID 回填，再生成下一轮 | 有界多轮；保存原始输出、有效调用、异常、耗时和截断状态 |
| 工具连接 | 直接 HTTP 或 MCP | HTTP 适配器保持轻量；MCP 使用官方 SDK，支持 Streamable HTTP 与 stdio |
| 搜索结果 | 标题、网址、摘要/正文、时间和来源信息 | 统一字段但保留原始响应；不把不同供应商的相关度分数直接横向比较 |
| 网页读取 | 搜索后按需提取正文 | 单独 `web_fetch`，限制内容大小，提供明确来源 |
| 可复现对照 | 同模型、问题、提示与生成设置，固定所选后端 | 不在失败时静默换后端；真实服务失败与模型失败分开报告 |

参考：[Qwen3.5-2B 模型卡](https://huggingface.co/Qwen/Qwen3.5-2B)、[LangChain 工具接口](https://docs.langchain.com/oss/python/langchain/tools)、[smolagents 工具接口](https://huggingface.co/docs/smolagents/tutorials/tools)、[MCP 2026-07-28 规范](https://modelcontextprotocol.io/specification/2026-07-28)。这些资料证明接口与集成方式，不能用于推断市场占有率。

### 后端覆盖矩阵

下表为已实现的后端范围；实际测试状态见后面的实现/验证记录。免费注册额度需要账户，不能等同于无需账户。需要凭证的接口仅完成契约测试，尚无真实服务验收。

| 后端 | 接口与鉴权 | 返回内容与选择理由 | 无账户可用性 |
|---|---|---|---|
| [Tavily](https://docs.tavily.com/documentation/api-reference/endpoint/search) | POST `/search`，Bearer | 返回 `results`；关闭 `include_answer`，避免另一个模型代答；另有 Extract 和官方 MCP | 需要密钥 |
| [Brave Web](https://api-dashboard.search.brave.com/documentation/services/web-search) | GET `/res/v1/web/search`，`X-Subscription-Token` | 独立索引；`web.results` 包含标题、链接与摘要 | 需要密钥 |
| [Brave LLM Context](https://api-dashboard.search.brave.com/documentation/services/llm-context) | GET/POST `/res/v1/llm/context`，同上 | 提取片段位于 `grounding.generic`；可限制 URL 和 token 数 | 需要密钥 |
| [Exa REST](https://exa.ai/docs/reference/search) | POST `/search`，`x-api-key` | 搜索与 highlights/text 提取；不使用生成答案接口 | 需要密钥 |
| [Exa MCP](https://exa.ai/docs/get-started/exa-mcp) | `https://mcp.exa.ai/mcp` | 官方远程搜索和网页读取；读取实际 tools/list schema | 有限免费入口；本次观测为限额、成功、再次限额 |
| [SerpAPI](https://serpapi.com/search-api) | GET `/search.json`，查询参数 `api_key` | 可选择搜索引擎，使用 `organic_results`；日志不得保留鉴权查询参数 | 需要密钥 |
| [Serper](https://serper.dev/) | POST Google 搜索结果 API，`X-API-KEY` | `organic` 中的 title/link/snippet；结合 LangChain 官方集成源码核对，真实服务未验证 | 需要密钥 |
| [Firecrawl](https://docs.firecrawl.dev/api-reference/endpoint/search) | POST `/v2/search`，Bearer | 搜索加可选 markdown 抓取；主要读取 `data.web` | 需要密钥 |
| [Jina Search/Reader](https://jina.ai/reader/) | `s.jina.ai` / `r.jina.ai` | Search 和 Reader 分开配置；Reader 提供页面文本 | Search 需要密钥；Reader 有无密钥额度 |
| [SearXNG](https://docs.searxng.org/dev/search_api.html) | GET/POST `/search?format=json` | 自建元搜索服务；格式需在服务端启用 | 自建不需要供应商账户；公共实例可能禁用 JSON |
| [Parallel](https://docs.parallel.ai/search/search-quickstart) | POST `/v1/search`，`x-api-key` | 返回 `results[].excerpts`；新接入使用 v1 | 需要密钥 |
| [Perplexity Search](https://docs.perplexity.ai/api-reference/search-post) | POST `/search`，Bearer | 返回原始 `results`，可用于任意模型；与 Agent API 分开 | API 需要密钥 |
| [You.com](https://you.com/docs/api-reference/search/v1-search) | POST `/v1/search`，`X-API-Key` | `results.web`；当前 extraction 配置支持 highlights | 需要密钥 |
| [Linkup](https://docs.linkup.so/pages/documentation/endpoints/search/overview) | POST `/v1/search`，Bearer | `outputType=searchResults`；优先 fast，避免把多轮代理研究算作 Qwen 自己的推理 | 需要密钥 |
| [博查](https://open.bochaai.com/) | POST `/v1/web-search`，Bearer | 中文搜索候选；使用网页 name/url/snippet | 需要密钥 |
| [百度千帆搜索](https://ai.baidu.com/ai-doc/AppBuilder/pmaxd1hvy) | POST `/v2/ai_search/web_search` | `references` 返回正文、标题和网址；单独的搜索接口 | 需要密钥；官方页的两种鉴权 header 示例不一致，保留配置并标注未实测 |
| [DDGS](https://pypi.org/project/ddgs/) | 社区维护的多搜索引擎适配库 | 选定单一引擎、记录版本；适合无账户试验，接口稳定性取决于上游网页 | 无密钥，但可能遇到限流/反爬 |
| 通用 MCP | 配置 HTTP 地址或 stdio 命令，发现 schema 后校验参数 | 对接供应商官方 MCP 或自己的工具服务 | 取决于远端服务 |

### 当前版本变化

- [Bing Search APIs](https://learn.microsoft.com/en-us/lifecycle/announcements/bing-search-api-retirement) 已于 2025-08-11 退役。旧脚本的 Bing RSS 不是可替代该商业 API 的稳定服务契约，本次不作为新的默认后端。
- [Google Custom Search JSON API](https://developers.google.com/custom-search/v1/overview) 已停止接受新客户，现有客户需在 2027-01-01 前迁移。它适用于已有账号迁移场景，不适合当前无账号的新试验。
- [MCP Python SDK](https://py.sdk.modelcontextprotocol.io/whats-new/) 当前稳定线是 v2；本次核查 PyPI 为 2.3.0。2026 版协议和旧版握手机制有变化，使用 SDK 自动协商，不手写不完整的 JSON-RPC 客户端。实际 Exa 服务协商到 2025-11-25。
- [You.com](https://you.com/docs/api-reference/search/v1-search) 当前推荐 POST 与 extraction 配置，旧 livecrawl 参数已弃用；Parallel 新接入推荐 v1。不能直接照搬旧教程的参数。

### 模型平台托管搜索

[OpenAI Web Search](https://developers.openai.com/api/docs/guides/tools-web-search)、[Claude Web Search](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool) 和 [Gemini Google Search Grounding](https://ai.google.dev/gemini-api/docs/google-search) 都把调用、检索和生成放在模型平台内，适合直接使用相应平台模型的应用。

本次需要测试 Qwen3.5-2B 自身的调用和回答，因此使用可独立返回检索材料的后端。若未来比较平台原生搜索，则作为另一种系统配置记录；平台模型生成的答案不能充当“只有搜索能力”的工具结果。Perplexity Search API 属于可独立检索接口，不能因为供应商也提供模型服务就把它排除。

## 旧脚本审计

直接检查旧脚本、原始轨迹和本地模型配置，发现两项会影响解释的问题：

1. 本地模型 `text_config.eos_token_id=248044` 对应 `<|endoftext|>`，tokenizer 的对话结束标记 `<|im_end|>` 为 248046；没有 generation_config.json。旧脚本只设置 pad_token_id，未补齐停止条件，可能在一轮完成后继续生成其他角色。旧轨迹里自造工具返回不能直接归因为模型不理解工具边界。
2. 旧记录 A 行写“中国民航航空器识别码”，但所链接 `attempt-strong-system.json` 的无工具答案实际是 Nivolumab/纳武利尤单抗。前者属于未保留独立 JSON 的早期尝试，不应混为同一轮证据。

旧原始文件保留；旧记录已追加日期明确的更正，并链接本次修复。

## 实现前冻结的验证协议

目的：确认轻量外壳能真实执行通用搜索，并在相同输入条件下观察 Qwen3.5-2B 是否使用及利用工具。单题已知答案用于工程诊断，不是未见测试集，也不能估计模型总体能力。

- 原问题保持 `CID 2244 是什么`。主对照为“无工具”和“可自主调用工具”；两臂相同中性系统提示、模型、权重、贪心设置与生成上限。不得在原问题或工具描述中注入 PubChem/aspirin 提示。
- 另加“明确要求先搜索”诊断臂，只改变系统中的搜索要求。该臂单独报告，不能与自主调用臂混算调用率。
- 模型沿用本地官方后训练 Qwen3.5-2B；CPU 16 线程，关闭 thinking，显式停止 token。每次生成最多 512 个新 token；最多 4 个工具调用、6 轮模型生成。达到上限须标为截断或预算耗尽。
- 搜索最多返回 5 项，工具上下文有固定字符上限；保存截断前原始回执。后端失败返回结构化错误，不替换成假结果，不静默切换服务。
- 先独立验证免费后端是否可用，再固定一个后端用于主对照。若都不可用，报告服务阻塞，不能把回放或单元测试伪装成真实搜索。
- 指标分别记录：有效调用数、工具执行成功数、来源是否包含目标实体、最终答复是否正确、来源支持情况、输入/输出 token、耗时、停止原因。
- 真值由独立 PubChem 页面/PUG API 核验，不能提前加入模型上下文。按 PubChem CID 解释应为阿司匹林/乙酰水杨酸；原问题存在缩写歧义，合理澄清应单独描述。
- 无重复贪心运行用于工程回归。若后续修改提示或处理方法，保留旧 attempt，标为探索性变更，不筛掉失败结果。

验证顺序：适配器契约与错误路径 → MCP 本地 stdio/HTTP 互通 → 真实免费搜索/读取 → 本地模型三臂运行 → 核对原始轨迹和最终答复。

## 调研阶段的只读探测

原始资料和回执位于 `/nas/nas8/users/wzc/experiments/websearch-backends-20261028/research/`。下载记录含观察时间、URL、HTTP 状态与 SHA256；网络获取失败保留失败类型。

- Exa MCP tools/list 成功：服务 `exa-search-server` 3.5.0，协议 2025-11-25。当前 `web_search_exa` 除 query 外还要求 objective；网页读取工具为 `web_fetch_exa`。这说明接入前确实需要发现工具 schema。
- 第一次 Exa 搜索使用原问题和中性的检索目标，耗时约 3.78 秒，返回免费额度耗尽。回执 `isError=false`，但 `_meta["ai.exa/rateLimited"]=true`；执行器需要按该标志判为失败。
- SDK 探测开始时缺 socksio，因环境使用代理而失败；在隔离 uv 环境加入该依赖后成功。没有修改原模型训练环境。
- 部分官方文档和免费入口经系统 requests 访问出现 TLS EOF；web 文档检索和 MCP 成功不代表同一网络路径上的所有服务可达。保留逐入口验证结果。

## 实现与运行结果

### 实现交付

- [代码与使用说明](/nas/nas8/users/wzc/code/websearch-lab/README.md)，[全部后端配置示例](/nas/nas8/users/wzc/code/websearch-lab/examples/backends.json)。15 个 HTTP 选项，加 Exa MCP、通用 MCP、DDGS，共 18 个选项；Brave 的两个接口单独计数，并非 18 家供应商。
- 模型始终看到 `web_search` / `web_fetch`。宿主完成参数校验、调用 ID 关联、执行、真实结果回填、去重和预算控制。工具材料标为不可信内容，原始回执与实际输入分别保存。
- MCP 使用官方 SDK 2.3.0，支持 stdio 与 Streamable HTTP、schema 发现、允许工具清单和参数检查。既可连接外部 MCP，也可将本执行器作为 MCP 服务。没有实现交互式 OAuth 或平台托管搜索。
- 网页读取支持直接 HTTP、Jina Reader、Exa MCP；直接读取限制响应大小，不执行 JavaScript、不自动重定向。DDGS 固定引擎，禁止未知引擎静默退回 auto。
- 新依赖放在代码目录的独立 `.venv`；模型复用原 PyTorch/Transformers 环境，没有修改训练环境。HTTP 适配器为契约验证，Chat Completions 为本地模拟协议验证；无密钥接口中的真实成功项为 Exa 搜索和直接网页读取。

### 本地测试与实时服务

测试前两次分别为 58 通过 / 5 失败、58 通过 / 6 失败。暴露出 MCP SDK 异常组包装及结构化返回类型要求，修复后第三次 64 项通过；补充非法结果项的错误处理后，最终 **67 项通过，8.77 秒**。包含 15 个 HTTP 请求/响应契约、脱敏、配额错误、参数验证、回合边界、循环预算、Chat 消息，以及实际本地 MCP stdio/HTTP 互通。合成服务的通过不能替代供应商真实验收。

| 真实调用 | UTC 时间 | 观察结果 |
|---|---|---|
| 调研阶段 Exa MCP | 见原始回执 | 工具发现成功，搜索返回免费限额；`isError=false` 但专用 metadata 指示限额 |
| 新代码 Exa 搜索原问题 | 07:56:02 | 成功，6.701 秒；包含 PubChem CID 2244、NCBI aspirin 等材料 |
| 新代码 DDGS / DuckDuckGo | 07:56:02 | 失败，5.127 秒；DDGSException，调研阶段多入口也出现 TLS 连接失败 |
| 新代码直接读取 PubChem PUG | 07:56:02 | HTTP 成功，1.235 秒；CID 2244、C9H8O4、2-acetyloxybenzoic acid |
| 模型明确要求搜索臂的 Exa 调用 | 08:01:00 | 失败，4.404 秒；免费限额耗尽 |

限额变化的原因未经确认；没有通过更换身份或网络来绕过配额，也没有在失败时静默更换后端。公共 SearXNG 探测也出现 429/TLS 失败；Jina Reader 本环境探测连接失败。无需账户的入口可以试用，但本次证据不足以保证稳定运行。

### Qwen3.5-2B 实时对照

运行时间 08:00:14–08:01:43 UTC。模型路径、torch 2.8.0+cu128、transformers 5.9.0、CPU BF16 / 16 线程、停止 ID `[248044,248045,248046]` 均写入 protocol.json。使用同一模型实例、相同原问题、关闭 thinking、贪心、每轮最多 512 新 token。无工具和自主工具臂系统提示相同；提供工具会自然改变模板及输入长度。

| 条件 | 调用数 / 执行成功数 | 实际回复要点 | 输入 / 输出 token（逐轮） | 用时 | 状态 |
|---|---:|---|---|---:|---|
| 无工具 | 0 / 0 | 错称中国民航分配的航空器或航班唯一识别代码 | 57 / 252 | 18.209 秒 | 正常结束，未答对 |
| 提供工具，自主决定 | 0 / 0 | 错称 C 语言 `int` 类型大小，并编造标准依据 | 499 / 324 | 24.353 秒 | 正常结束，未调用、未答对 |
| 系统明确要求先搜索 | 1 / 0 | 合法调用 `web_search("CID 2244 是什么")`；收到限额错误后臆测网络协议含义 | 519 / 32；689 / 512 | 46.016 秒 | 第二轮达到长度上限，未完成、未答对 |

模型在错误返回后仍写“根据目前的搜索结果”，还给出错误网络地址说明；这不构成来源支持。前两臂生成的网址也没有被工具核验。第三臂最后一轮是截断文本，不能标为完整最终答复。此次没有出现越过工具调用边界继续自造工具返回的现象。

### 缓存真实材料的补充诊断

实时运行发生限额后，单独冻结 `cached-diagnostic1/protocol.json`，以 07:56:02 的**真实成功回执**作为缓存。模型、问题、明确搜索提示、生成预算不变；只允许匹配原始查询的调用拿到该回执，其他调用返回 replay_miss。保留原回执 SHA256、检索时间、回放标记；本诊断没有进行新网络搜索，不计入实时成功率。

模型发出 1 次合法搜索调用，收到缓存材料后正常结束，回答“CID 2244 是阿司匹林（Aspirin）的 PubChem 化合物唯一标识符”，给出 C9H8O4、2-acetyloxybenzoic acid 和 CAS 50-78-2。运行从 08:05:11 UTC 开始，共 26.650 秒；两轮输入/输出 token 为 519/32、3736/217；送入的材料正文为 7,574 字符，未触发 12,000 字符截断。实体识别正确、材料中有相应依据；但它没有遵守系统要求引用来源网址，因此来源引用仍不合格。

这说明在本单题上，模型能够读取相关材料并给出正确实体；自主检索决策、服务可用性、错误后的谨慎回答和引用遵循仍各有问题。缓存诊断不能证明免费后端在模型使用时稳定，也不能据一题推断整体准确率提升。核心答案由独立 [PubChem CID 2244](https://pubchem.ncbi.nlm.nih.gov/compound/2244) 与 PUG 回执核对；本实验不评价额外治疗用途描述。

### 复现入口与证据

```bash
cd /nas/nas8/users/wzc/code/websearch-lab
.venv/bin/websearch-lab --backend exa_mcp search 'CID 2244 是什么'
.venv/bin/websearch-lab --backend exa_mcp compare 'CID 2244 是什么' \
  --model /nas/nas8/users/wzc/code/TechRound/artifacts/model/Qwen3.5-2B \
  --hf-python /nas/nas8/users/wzc/envs/scinetics-cpt-tf590/bin/python3
```

重新运行会产生新目录；免费服务结果可能变化。切换供应商、凭证和 MCP 的方法见代码 README。

- [30 分钟调研时间回执](/nas/nas8/users/wzc/experiments/websearch-backends-20261028/research/research-complete.json)
- [最终测试日志](/nas/nas8/users/wzc/experiments/websearch-backends-20261028/tests-final.log)
- [真实搜索成功回执](/nas/nas8/users/wzc/experiments/websearch-backends-20261028/live-exa.json)、[DDGS 失败回执](/nas/nas8/users/wzc/experiments/websearch-backends-20261028/live-ddgs.json)、[直接读取回执](/nas/nas8/users/wzc/experiments/websearch-backends-20261028/live-fetch.json)
- [实时冻结协议](/nas/nas8/users/wzc/experiments/websearch-backends-20261028/qwen-attempt1/protocol.json)、[实时三臂完整轨迹](/nas/nas8/users/wzc/experiments/websearch-backends-20261028/qwen-attempt1/result.json)
- [缓存诊断协议](/nas/nas8/users/wzc/experiments/websearch-backends-20261028/cached-diagnostic1/protocol.json)、[缓存诊断轨迹](/nas/nas8/users/wzc/experiments/websearch-backends-20261028/cached-diagnostic1/result.json)、[诊断脚本](/nas/nas8/users/wzc/experiments/websearch-backends-20261028/run_cached_diagnostic.py)
- [安装依赖版本](/nas/nas8/users/wzc/experiments/websearch-backends-20261028/dependencies.txt)、[实现文件 SHA256](/nas/nas8/users/wzc/experiments/websearch-backends-20261028/implementation-sha256.json)
