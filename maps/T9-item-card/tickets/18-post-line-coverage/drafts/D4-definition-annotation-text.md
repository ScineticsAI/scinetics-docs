---
title: InterPro 条目摘要、Pfam 与 GO 的定义文本、PubChem 注释页的逐化合物文本，能否做成实体条目的定义/注释小节或独立的定义条目，实际新增多少文本？
type: task
blocked_by: []
status: DRAFT (T9-18, not published, not numbered; the driver approves)
---

## Question
T9-10 对 InterPro 的 interpro.xml（54,924 条）和 Pfam 的定义文件记为 `out_of_recipe`（Pfam 非 regions 文件共 150,673 条 = 120,540 `out_of_recipe` + 29,955 `lookup_referenced` + 178 `lookup_not_used`，T9-10 账本；后两者已作名称查找用过，表中未处理的是 120,540），go.owl 的定义/同义词/交叉引用没进正文（T9-17 比较：与 OBO 同一批 48,340 个词条，owl 另有 3,646 个别名类），pubchem-description-text（430,202 条）没有文本刻面。这些是真正的自然语言定义文本，规模不大。把它们做成（a）挂在蛋白条目上的定义小节，或（b）按登录号锚定的独立定义条目，哪一种在 token 上更划算，新增多少文本？

## Expected yield (T9-18 probes `vocab_text.json`, `pubchem_description_text.json`)
- InterPro 摘要：1,563 字符/条目（n=1,747，占 54,924 条的 3.2%）→ 约 86 MB。
- pubchem-description-text：逐化合物文本 112 字符/条（n=4,000，4 个单元）→ 约 48 MB；75% 的记录共用一条来源级说明（LOTUS 等），不得逐条重复。
- Pfam 与 GO 定义：每条原始字节 1,101 B（Pfam，n=24,882）与 718 B（go.owl，n=12,288），但多是标记或谱数据，**文本占比未测**（猜测各数十 MB）。
- 已测部分（只含 InterPro 摘要 86 MB 与 pubchem-description-text 48 MB）合计约 134 MB 文本，Pfam/GO 未计入；这是本包最小的一类（占 L1 的 0.002% 量级），价值在文本质量而非数量，所以只在驱动者要求“尽量多覆盖”时值得做。

## Acceptance
- 小样本先行（n 与耗时写明），测出 Pfam/GO 的真实文本占比，再定 (a) 或 (b)。
- 账本差额 0（四个来源各自的记录）；被引用 vs 被表示分列（进入正文的定义字符数）。
- 规则渲染，不用 LLM；许可字串从 T9-13 登记读取。
- 重放与同种子真重建；字节/token 比为计数或带 n 的估计。

## Assets
| name | what it is | where | result |
|---|---|---|---|
