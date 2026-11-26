---
id: T9-02
title: 训练条目的字段表、ID 规则、刻面上限、A 类切块长度和覆盖率验收线应怎样定？
type: task
status: resolved
blocked_by: []
updated: 2026-11-11T17:01Z
---

## Question
条目 = 锚点 + 刻面清单 + 渲染配方与版本 + `content_sha256` + 规模控制。需要定下：条目 ID 与 `logical_id` 的关系、刻面上限 N 及枢纽实体的确定性截断规则、A 类切块长度、字段表（每个字段谁用、怎么填）、覆盖率验收线。

## Acceptance
- 规格页写成新页（不改旧设计页；对旧页的改动写成 diff 存 `scratch/desk/` 并同时应用），遵守 CONTRIBUTING.md 与“设计页只写当前设计”。
- 字段表每行：字段、类型、谁用、怎么填、缺失时的值。
- 渲染配方有版本号，规则渲染可逐字节重放；写明受保护记录的刻面不渲染、许可取最严的实现方式。
- **覆盖率验收线（预登记，2026-11-11T16:54Z，driver）**：分母为 T9-01 的 L1 记录总数；验收条件是 100% 记录“被某条目引用或有排除原因”（可核算），不设“被引用”的最低百分比，被引用比例照实报告。此行写好后不再改，只能带日期追加修订。
- 同目录给出 3 个手写样例条目（A、蛋白、化合物各一），用于建造线对齐。
- 验证：样例条目按配方渲染两次，字节一致。

## Assets
| name | what it is | where | result |
|---|---|---|---|
| spec page | 新规格页 | `data/v1/03-tasks-samples/training-item.md` | 字段表（条目表 21 行、刻面表 10 行）、ID 规则、上限、切块、配方、覆盖账、检查 |
| renderer | 配方 1 的参考实现 | `render_items.py` | 三个配方，无时钟与随机数 |
| samples | 3 个样例条目：A（PMID 14633814）、蛋白（Q6GZX3）、化合物（CID 49000587），输入取自 L1 真实记录 | `samples/in/`、`samples/out/`、`samples/SHA256SUMS` | 渲染两次，`diff -r` 无差异（字节一致） |
| old-page diff | 对旧页的三处改动，已应用 | `scratch/desk/T9-02-old-page-changes.diff` | README 增一行入口；content-store.md、pools.md 各加一句指向新页 |

## Answer

规格已写成新页 `data/v1/03-tasks-samples/training-item.md`，要点：

- ID：A 类 `A:<数据集>:<L1 record_id>#<块号>`，B 类 `B:<命名空间>:<锚点值>`；`logical_id` = `item_id`，`content_sha256` = 渲染正文字节哈希。
- 刻面上限按类型设（蛋白包 13 类、化合物包 9 类，上限 1–64）；枢纽截断按 `(证据级别, sha256(种子|item_id|类型|刻面键))` 确定性取前 N，另有非序列片段共 24,576 字符预算；截断只记计数。
- A 类切块：每块 ≤16,384 字符，段落优先，末块不足 2,048 并入前块（≤18,432）；不足 64 字符的文献排除。
- 划分：锚点哈希，万分位 <50 test、<100 dev；`exposure_group` 为记录或锚点级。受保护刻面不渲染，底线为行级和整段哈希精确匹配；许可取最严，不允许的刻面去掉。
- 覆盖验收线沿用预登记（分母为 T9-01 的 L1 记录总数，100% 有去向或原因，不设被引用比例下限），未改。
- 验证：三个样例渲染两次，输出字节一致（`SHA256SUMS`）。

标注为设定而非实测：各类型上限、16,384 字符块长、24,576 字符预算、0.5% 的 dev/test 比例，都是配方参数，来自设计判断，没有计时或计数样本支撑；T9-03/04/05 实测枢纽度分布与 token 比后若要改，走新配方版本。尚未定的：`interaction`、`reaction`、`structure`、`ligand`、`cluster_member`、`activity` 等小节的行格式（页中已写明随首次建造补入样例后启用）；UniRef 逐成员清单缺失，TrEMBL 非代表成员暂记 `cluster_member_unlisted`；许可登记表与受保护登记表需建造线提供。

未评审：本票未经 `review`；`map.md` 由 driver 写，未改。

PASS Fair: 重渲染两次（`python3 -I render_items.py samples/in`）输出互相一致，也与 `samples/out` 和 `SHA256SUMS` 的四个哈希字节一致；设定值已标注为设定而非实测。样例输入取自 L1 的说法本审未对照 L1 核验。
FAIL Spec (2026-11-11 初审，已由复核更新): 规格页 `training-item.md` 含进度和未来状态措辞，违反验收和“设计页只写当前设计”：“随首次建造补进配方版本 1 的样例；在补入之前这些类型不渲染”（蛋白包模板节）、“随首次建造补进样例后启用”（化合物包模板节）、`gene-pack` 版本“按需”、`out_of_recipe`“随首次建造登记配方后消除”。次要：核心刻面被许可规则去掉时整条不建（隔离一节），与 Contract“不整条丢弃”不完全一致，应写明；页内未写 LLM 规则（Contract 要求只在规则渲染做不到时用，不得用 Claude 打标）。覆盖验收线与预登记一致，未改。
PASS Spec 复核 (2026-11-11，只查修改处): (1) 四处进度/未来措辞已不在页中，对“首次建造/按需/随/之前/之后/暂/尚未”等检索无残留；`gene-pack` 现为版本 1，`out_of_recipe` 为“数据集没有配方”，未建模板的刻面类型写成“配方里没有行格式则不渲染”（现在时规则）。(2) 被去掉的刻面只从渲染中删除，条目保留其余刻面（179、181 行）；`core_withheld` 改为“全部刻面都被去掉”才不建行。(3) “模型改写与生成”节与 Contract 一致：规则做不到才用、只用火山方舟接口、写成脚本、不用 Claude Code 或子代理逐条打标/改写、`generated`/`rewritten` 新段共享 `exposure_group`、HOLD/REJECT 不送出。未覆盖但不致 FAIL：Contract 的“先小样本并记录调用数与 token”“密钥不入文件”两条页中没写；`gene-pack` 版本 1 无参考实现与样例，而页称参考实现是配方 1 的定义。
PASS Code: `render_items.py` 无时钟、无随机数、排序键固定；三个配方只渲染 `state == rendered` 的刻面，输出与页中模板一致。说明：渲染器不实现截断、许可、划分，样例也没有 withheld 刻面或截断，这些规则尚无字节级样例覆盖。
PASS Diff: `scratch/desk/T9-02-old-page-changes.diff` 三处改动均已在 README.md、content-store.md、pools.md 中；`patch -R --dry-run` 可干净反向应用。


2026-11-11 review fix: 改 `training-item.md` 四处进度/未来措辞（gene-pack 版本、两处模板句、`out_of_recipe`）为现行设计；隔离与许可节写明去掉的刻面只从渲染删除、条目保留（仅无可渲染刻面时不建行，`core_withheld`）；新增“模型改写与生成”一节（火山方舟、不用 Claude Code、共享 `exposure_group`）。旧页 diff 未受影响。渲染器在必需类型被去掉时会报错，未改，因其不实现隔离规则。

2026-11-11 sample fix: B_protein_Q6GZX3 的输入序列是手工抄写时漏了 3 个残基（317 对 L1 的 320，`TPPTPPTPPTPRPVHN` 处少一段 `TPP`）；渲染器和 L1 都没错。已从 L1 记录重取序列写回 `samples/in/B_protein_Q6GZX3.json`，渲染器加了序列长度等于声明长度的断言，重新生成 `samples/out` 与 `SHA256SUMS`，渲染两次字节一致。规格页不引用该样例的序列，未改。
