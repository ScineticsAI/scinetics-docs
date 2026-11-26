---
title: pcqm4mv2、lbdd 的 3D 文件和 SPICE 的构象，能否复用 T9-16 的构象刻面行格式并入化合物包或 ZINC 包，新增多少被表示的构象行？
type: task
blocked_by: []
status: DRAFT (T9-18, not published, not numbered; the driver approves)
---

## Question
T9-16 给出了构象刻面行格式（仅重原子、保留三位小数、上限 64 个重原子）并建成 pubchem-3d、zinc20-3d、pubchemqc 的补丁段。pcqm4mv2（3,378,606 条 3D 构象，无 CID，用 mol block 的 RDKit InChIKey 定身份）、lbdd 的 3D molblock+电荷文件（1,585,752 条）和 SPICE（113,986 条，同一 hdf5 文件在 `source-995e05b92c35` 与 `w1-nonprotein` 各摄入一次）能否沿用该格式，新增多少被表示的行，其中多少分子在包里没有任何构象？

## Expected yield (T9-18 probes)
- pcqm4mv2：平均原子数 29.48（n=881,582，约 26% 的记录，每第 4 个行组）；重原子占比 0.535 与每个重原子行 31.6 B 取自 T9-16 的 pubchem-3d 主段（`numbers.json`）→ 约 1.69 GB 构象文本、约 1.29 B token（T9-16 的 0.765 token/B，n=3,000 的估计）。T9-11 样本（n=30,000）里 55.0% 的键已在 PubChem 包，20.1% 两包都没有；评审抽样（n=4,000）显示后者里约 70% 与 PubChem 键在连接层匹配，所以真正的新分子约 6%。
- lbdd 3D 文件：分子多半已是 PubChem/ZINC 条目的别名，而这些条目会得到 T9-16 的构象：增量小（猜测 < 0.2 GB）。
- SPICE：113,986 条记录，存储 33 GB（T9-09）；有 CID 候选的路径 29,463 个（T9-01）；猜测 ≤ 80 MB。
- 与 T9-16 的额外哈希带（pubchem-3d 另 3 带、zinc 另 1 带，已建未挂接）的重叠必须先核对。

## Acceptance
- 组清单（记录、字节、锚点、桥状态）写在建造前；pcqm4mv2 的 InChIKey→条目命中率用全量而非 n=30,000 样本测出（执行器作业）。
- 账本差额 0；被引用 vs 被表示分列（重原子行数、占该组原子数的比）；所有划分的受保护 InChIKey 检查（对照有效）；许可标记与证据。
- 重放、同种子真重建、字节/token 比（计数或带 n 的估计）。
- 验证命令：账本求和；重放 0 不一致；pcqm4mv2 与已有构象段的条目交集为 0 或有说明。

## Assets
| name | what it is | where | result |
|---|---|---|---|
