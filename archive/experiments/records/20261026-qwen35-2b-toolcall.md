# Qwen3.5-2B 的 web_search 工具调用小测

状态：探索性对照完成，2026-10-26 UTC。该模型在显式要求下能发出工具调用，但本次搜索结果没有帮助它给出实体名称；没有工具的同题回答在其中一轮反而更准确。样本只有一个问题，不据此推断整体工具调用率或知识能力。

**2026-10-28 更正**：审计发现旧脚本未补齐对话结束 token，且此前 A 行摘要与所链接原始轨迹不一致。下文对应两处已按代码和轨迹更正；原始文件不变。调用后续写其他角色受停止配置混杂，不能仅归为模型能力。修复及新后端对照见[后继实验](20261028-websearch-backends.md)。

## 问题与协议

问题：对“CID 2244 是什么”，提供 web search 后，Qwen3.5-2B 是否会调用工具，并据搜索结果给出比无工具更准确的回答？按 PubChem CID 理解该问题。

- 模型：本地官方后训练 `Qwen/Qwen3.5-2B` 权重副本 `/nas/nas8/users/wzc/code/TechRound/artifacts/model/Qwen3.5-2B`。TechRound 记录的发布 revision 为 `15852e8c16360a2fea060d615a32b45270f8a8fc`；权重文件 SHA256：`aa33250c4fc64891ddfaba3a314fd9542ea371843c387178b425fbcc5ed680b1`。
- 单机 CPU 推理，PyTorch 2.8.0+cu128、Transformers 5.9.0，16 线程，贪心解码，最多192个新 token，关闭 thinking。未启动服务、未占用 GPU。为绕过环境中优先加载的 CUDA-only 可选算子，运行脚本将 Qwen3.5 线性注意力切换到 Transformers 自带 PyTorch 实现；这会影响速度，不改变权重或提示词。
- 每轮固定中文系统提示：“请用中文简洁、准确地回答。若当前对话提供 web_search 工具，必须先调用 web_search 获取资料，再依据搜索结果回答。”工具臂获得 `web_search(query)`。两臂均贪心解码。
- 两个输入条件：A. 用户只问“CID 2244 是什么？”；B. 用户追加“请先调用 web_search 搜索 PubChem CID 2244，再依据搜索结果用中文简洁回答。”每条件各有有工具/无工具一臂；无重复，仅作小测。
- `web_search` 使用必应 RSS。旧脚本先生成最多 192 个 token，再按 `<|im_end|>` 分割和解析调用，并执行真实搜索、回填结果；并未在生成到 `</tool_call>` 的瞬间停止。模型自行续写的假 `tool_response` 不作为搜索证据。

## 结果

| 输入条件 | 无工具 | 提供 web_search | 工具调用 |
|---|---|---|---:|
| A：只问 CID 2244 | 所链接 attempt-strong-system.json 中实际错答 Nivolumab / 纳武利尤单抗 | 未调用，错称为 Cisco IOS 配置命令 | 0/1 |
| B：用户明确要求搜索 | 正确回答阿司匹林（乙酰水杨酸），并给出分子式 C9H8O4 | 调用 `web_search("PubChem CID 2244")`；真实必应结果没有出现该 CID 的化合物名称。模型随后只解释 CID 是数据库编号，没有回答实体名称 | 1/1 |

B 条件中，模型在生成的调用标记后还继续生成一段伪造的工具返回，声称 CID 2244 是 2,4-二氯酚。该段不是网络检索结果，执行器按协议丢弃；真实必应 RSS 的五条结果只有 PubChem 首页、数据库介绍和无关页面。接到真实结果后，模型没有第二次搜索，而是给出含糊回答。

更正依据：此前 A 行写“中国民航航空器识别码”，对应未独立保留 JSON 的早期尝试，不能与当前链接轨迹混用。旧模型配置 EOS 为 `<|endoftext|>`（248044），tokenizer 对话结束为 `<|im_end|>`（248046）；旧脚本只设 pad token，未显式增加停止 ID。[停止 token 审计回执](/nas/nas8/users/wzc/experiments/websearch-backends-20261028/research/stop-token-audit.json)。

独立核验：PubChem PUG API 返回 CID 2244、IUPAC 名称 `2-acetyloxybenzoic acid`、分子式 `C9H8O4`；PubChem 页面将其列为 aspirin（阿司匹林，乙酰水杨酸），分子量 180.16 g/mol。[PubChem CID 2244](https://pubchem.ncbi.nlm.nih.gov/compound/2244)。因此 B 条件无工具回复答对；工具臂虽在显式要求下发出了调用，但本轮工具结果及后续推理都没有完成问题。

## 判断与边界

- 本次证据支持：Qwen3.5-2B 可以在用户明确要求时生成 `web_search` 调用，但在普通提问和系统级要求下没有主动调用。
- 本次证据不支持工具搜索改善回答：搜索结果相关性差，模型没有判断证据不足并继续检索；直接基线一次答对。这个结果只适用于当前问题、提示、解码和必应 RSS 搜索实现。
- 工具宿主需要在检测到调用标记时立即结束模型生成、只信任真实工具返回，并允许在结果不含答案时继续检索。本次模型调用后的自造工具文本不能作为证据。
- 对更可靠的 web search 能力判断，下一步最小测试是冻结一组 CID 查询，采用能返回 PubChem 详情页或 PUG 结果的检索接口，记录工具调用、检索相关性、最终事实准确率，并与无工具臂逐题比较。

## 证据

- [可复现实验脚本](/nas/nas8/users/wzc/experiments/qwen35-2b-cid2244-20261026/run.py)
- [显式系统要求的原始轨迹](/nas/nas8/users/wzc/experiments/qwen35-2b-cid2244-20261026/attempt-strong-system.json)
- [用户明确要求搜索的原始轨迹](/nas/nas8/users/wzc/experiments/qwen35-2b-cid2244-20261026/result.json)
- 本地 PubChem PUG API 复核：`https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/2244/property/IUPACName,MolecularFormula/JSON`，HTTP 200；观察时间约 2026-10-26 08:54 UTC。
