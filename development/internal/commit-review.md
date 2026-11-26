# 提交审查标准

每个提交由 `tools/git-hooks/` 的 post-commit 起一次独立审查；推送前 pre-push 要求每个新提交的审查最后一行是 `VERDICT: PASS`。本页回答：审查看什么、什么算 FAIL、什么只提醒、什么不审。审查者和提交者都按本页，规则不抄进脚本。

本页只规定审查。写作与事实规则的正本仍是 [CONTRIBUTING](../../CONTRIBUTING.md)、[文件类型与写法](document-types.md)、[目录职责](layout.md)、[命名规范](naming.md)；这里按编号引用它们，不另立标准。

## 判定

- **FAIL**：至少一条阻断（B 类）成立。每条阻断必须写规则编号、`文件:行`、一个具体的错误结果。
- **PASS**：没有阻断。提醒（W 类）照常列出，不影响通过；提交者看到后自行决定是否另提交修正。
- **ERROR**：审查没跑完或没有给出结论行；推送同样被拦，重跑即可。
- 审查者只能依据提交内容和仓库文件下结论。拿不准的写成提醒，不写成阻断。

## 适用范围

| 路径 | 适用 |
|---|---|
| `maps/` | 只审 B1、B3、B4、B5。项目约定 `maps/` 之外才须遵守 CONTRIBUTING 的页面规则 |
| `archive/` | 只审 B1、B4（冻结记录）。新增或整体移入不算改写 |
| `data_lake/design/`、各主题 `design/` | 全部规则，B7 只适用这里 |
| 其他文档页 | B1–B6 和全部 W 类 |
| `tools/`、`scripts/` | 只审 B1、B2，以及代码本身的正确性（评审者按普通代码审查处理） |

## 阻断（B）

| 编号 | 规则 | 依据 |
|---|---|---|
| B1 | 提交了不该入库的东西：whl、压缩包、检查点（`.pt`、`.safetensors`、`.bin`、`.ckpt`）、数据文件、大日志、单个超过 1 MB 的新增非文本文件，或凭据（令牌、密钥、口令、私钥、`.env`、实时配置）。`.csv`、`.json` 小结果文件允许 | AGENTS“never commit data, checkpoints, or large logs”；CONTRIBUTING“凭据留在文档树之外” |
| B2 | 手改生成页：`STATUS.md` 的内容与同提交里票或图的状态变化不对应，或出现手写说明 | AGENTS Records；CONTRIBUTING“动态状态” |
| B3 | 某个 `map.md` 超过 12000 个字符 | STYLE Docs upkeep；`research-status --check` |
| B4 | 改写或删除冻结记录而没有依据：`archive/` 下既有文件被修改或删除；`data_lake/registry/*.csv`、`decisions.md` 里的既有行被删除或改写；旧回执被改。依据 = 同一提交里写明被改对象、原因和证据路径。追加新行、新增文件、整体移入不算 | CONTRIBUTING“历史归档”“历史回执与快照保持冻结”；AGENTS“Never delete or overwrite L1, L2…” |
| B5 | 提交里新增或修改的相对链接指向提交后不存在的文件，或移动文件后入链没改 | CONTRIBUTING“移动文件时更新相对链接”；maintenance 第 2 步 |
| B6 | 把仍有效的当前契约写进了历史位置、或把历史快照写成当前正本，导致同一事实出现两份互相矛盾的“当前”说法 | CONTRIBUTING“一项事实，一个维护位置” |
| B7 | 设计页（`design/` 下）新增日期、版本号、状态行或进度声明 | AGENTS“Design pages state the current design only”；document-types |

## 提醒（W）

| 编号 | 规则 | 依据 |
|---|---|---|
| W1 | 动态数字或状态缺观察时间、来源路径或分母/单位 | CONTRIBUTING“事实更新需要什么依据” |
| W2 | 数字内部对不上（分项合计与总数不符、同一数在两处不同） | rigor：数字来自文件并带完整分母 |
| W3 | 同一事实写在两个页面，且不是“一行摘要加链接” | CONTRIBUTING“一项事实，一个维护位置” |
| W4 | 页面类型混杂，或开头没回答该类型的读者问题 | document-types“开头与阅读顺序” |
| W5 | 面向人的标题或摘要使用内部编号（map、票、run-id）而不是任务或资产名称 | document-types“对外编号与内部命名空间” |
| W6 | 新建的版本化产物名不符合 [naming](naming.md)（标记“提议”的条目不算违规） | naming |
| W7 | 新增页面没有从所属 README 或上级入口链接，或放在 [layout](layout.md) 没有登记的目录 | layout；CONTRIBUTING“新增文件前先找同主题正本” |
| W8 | 正文保留写作过程语言（“逐字抄自”“本轮补列”“已按要求”） | document-types“证据怎样保留” |
| W9 | 删除行没有 B4 级的依据，但删的是非冻结的普通内容 | CONTRIBUTING |

“缺证据路径”和“缺观察时间”是 W1，只提醒。它们只有在伴随 B4（删除或改写冻结记录）时才升为阻断。

## 不审

- 数据内容是否正确、科学结论是否成立、模型指标高低。
- 外部路径（NAS、H 池）是否真的存在；审查者没有这些存储的读取保证，只检查文档写法。
- 去重、划分、来源核验等数据检查：按 STYLE，没有用户明确要求就不提。
- 提交信息的措辞，除非它与 diff 明显矛盾。

## 分工：脚本先检、审查者判断

hook 先运行 `tools/git-hooks/commit-mech-check.py`，对 B1、B3、B4、B5、B7 和 `git show --check` 做机械检查，把候选清单交给审查者。机械结果是**候选**，审查者必须打开对应位置确认后才能写成阻断。B2、B6 和全部 W 类只由审查者判断。

## 审查输出格式

每条一行：`[编号] 文件:行 — 哪里不对 — 具体错误结果`。没有问题时写“未发现需要修的问题”。最后一行必须恰好是 `VERDICT: PASS` 或 `VERDICT: FAIL`。

## 处理 FAIL

- 提交者修正后另提交，新提交会重新审查；不改写已审查的提交。
- 审查意见涉及他人负责的 map 或盘点数据时，提交者不替对方改事实，交给对应负责人。
- 只有用户明确说了才用 `DOCS_REVIEW_OVERRIDE=1` 强推；单次临时跳过审查用 `DOCS_SKIP_REVIEW=1`。
