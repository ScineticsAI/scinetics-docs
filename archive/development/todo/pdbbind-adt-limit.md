# PDBBind 配体超出 ADT 范围,约 1.1 万行没有结构版本

登记:2026-11-24。状态:已决定,保留过滤,不改 ADT 和 tokenizer(用户 2026-11-24)。

## 问题
`pdbbind-pos-*`(7,237 行)只覆盖旧 PDBBind 12 个组件(19,005 行)的一部分。M93 渲染 18,934 个源行时,10,961 行因配体超出 ADT 编码器范围被标成 `hold_adt`,没有带位置的新版本。

ADT 限制:重原子数 1–27;重原子元素仅 C、N、O、F、S、Cl、Br。

| 原因 | 行数 |
|---|---|
| 只有重原子数超限 | 8,481 |
| 原子数和元素都超限 | 1,284 |
| 只有元素不支持 | 1,196 |

不支持的元素:P 2,048 次,B 243,I 128,另有 Fe、Se、Ru、Ir、Si 等金属和少见元素。重原子数 28–50 有 7,463 行,51–100 有 1,806 行,>100 有 496 行,最大 224。

## 现状
- 1123 注册表 v6 已去掉旧 12 个 PDBBind 组件(无逐残基载体 token,无法注入),只保留 `pdbbind-pos-*`。1123 不再严格包含 1121 的 PDBBind 文本行,缺口约 1.2 万行。
- 影响:PDBBind 类 benchmark(如 PEER/pdbbind)的训练覆盖变弱。

## 决定
保留 ADT 范围过滤(重原子 1–27;元素 C、N、O、F、S、Cl、Br),不扩元素表和原子数上限,不改 tokenizer。这 10,961 行不进结构版本,旧 12 个组件也不加回。若以后要补这批行,可选纯文本加回(新旧约 7,000 行源行重复,按源行去重需用户明确要求),或另开任务扩 ADT。

## 证据
- 逐行账本:`/nas/nas3/users/wzc/datasets/m93-1123-gap-fill-20261124/pdbbind-positions-v1/rows-ledger.jsonl`
- 判定代码:`maps/M93-1123-sft-benchmark-gap-fill/tickets/01-pdbbind-injection-fields/build.py`(第 70–79 行附近)
- 注册表:`maps/M93-1123-sft-benchmark-gap-fill/1123-superset-v6-registry-h.json`
- 决策记录:`development/internal/decisions.md`(2026-11-24 一行)
