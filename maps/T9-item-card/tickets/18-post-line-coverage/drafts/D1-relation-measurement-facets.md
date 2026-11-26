---
title: jglaser、open-alphaseq、protein-epistasis 的蛋白-配体/突变测量行和 BindingDB 余量，怎样做成蛋白包、化合物包的类 C 刻面补丁，实际被表示多少？
type: task
blocked_by: []
status: DRAFT (T9-18, not published, not numbered; the driver approves)
---

## Question
T9-11 把 jglaser-binding-affinity（3,673,458 条，两份相同，实际 1,836,729 行）、open-alphaseq（3,411,816，实际 1,705,908 行）、protein-epistasis（3,971,087）排除，理由是没有刻面类型和行格式（`results/parts.csv` 中 owner T9-11）；BindingDB 另有 1,683,206 条记录未并入 T9-05 的活性刻面（约 1M 行因立体层不一致被 desk 决定搁置，其余为歧义匹配）。这四组的测量行能否做成实体包的类 C 刻面补丁（新配方版本，主表不改），被表示的行占多少，受保护部分怎样扣除？

## Expected yield (T9-18 probes, `results/probes/relation_rows.json`, `groups.csv` column expected_yield) - one basis: JSON bytes of the row WITHOUT sequences, protected share deducted, all upper bounds
- jglaser：行至多 1,385,580（1,836,729 减去序列命中 ProteinGym 登记的 451,149 行，T9-11 计数）× 300 B（n=16,384，随机无关的首个行组）≈ 415 MB；配体 InChIKey 在 PubChem 包的占 931,237 / 977,540 个不同键（95%，T9-11）。
- open-alphaseq：1,705,908 行 × 322 B（n=16,384）≈ 549 MB；登记命中 0（T9-11）；无登录号，挂到蛋白条目的序列哈希命中率**未测**，否则做成自有关系条目。
- protein-epistasis：(3,971,087 − 4,451 个仓库文件/日志) 行 × 822 B；822 B 只来自 **40 个最大单元中 3 个的首个行组（n=8,489，有偏样本，不是随机抽样）**，应在本票开头换成随机抽样；扣除 25.7%（T9-11 的“带序列行中命中登记”的比例，这里**假设**对全部行适用）后至多约 2.42 GB（不扣除为 3.26 GB）。
- BindingDB 余量：1,683,206 行，每行字节**未采样**，猜测约 150 B/行 ≈ 250 MB，未扣除受保护部分。
- 合计：415 + 549 + 2,420 + 250 ≈ 3.6 GB 上界（原稿 4.5 GB 混用了未扣除的 epistasis）。序列本身不在这些字节里；若刻面行要带序列，字节会增加，应在设计时决定（序列哈希引用 vs 全序列）。

## Acceptance
- 先写一页组清单（记录数、字节、锚点、桥状态、建/排除+原因），再建；行格式与上限写在规格页（当前设计语句，diff 存 scratch/desk/）。
- 账本：每条 L1 记录一个状态，差额 0；分别报告被引用与被表示的行（行文本进入正文的数、字节、token 的计数或带 n 的估计）。
- 隔离：protein-epistasis 与 jglaser 的序列命中 ProteinGym 登记的行不渲染（所有划分，对照有效）；jglaser 配体和 BindingDB 行对全 InChIKey 登记检查。
- 许可：按用户 2026-11-12 的决定打 `CLEAN_ALLOW` / `INTERNAL_RESEARCH_USER_APPROVED`，附字串与证据指针。
- 重放（独立读取路径）、同种子重建（真重建）、catalog 记录在 Assets。
- 验证命令：账本求和等于四组分母；重放抽样 0 不一致；对照检查。

## Assets
| name | what it is | where | result |
|---|---|---|---|
