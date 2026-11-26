# 版本登记

代码、词表、数据、模型四类版本的现行对照。新产物按 `data_lake/design/data-versions.md` 的“版本标识”命名；旧产物不改名，只在本页登记“旧名称 → 规范标识”。查不到的写“未知”，不推断。路径中 `H` 指 `/mnt/h100t-30t/users/wzc`，经 `ssh h01` 读取。

## 1. 代码（仓库 `/nas/nas8/users/wzc/code/scinetics`，main 上的 tag）

| 规范 tag | 提交 | 说明 | 依据 |
|---|---|---|---|
| `baseline-20261007-v1` | eb492f1 | 既有 tag，沿用原名 | `git tag -l` |
| `training-format-only-20261007-v1` | db7719b | 既有 tag，沿用原名 | `git tag -l` |
| `training-raw-baseline-20261007-v1` | d2a3415 | 既有 tag，沿用原名 | `git tag -l` |
| `code-20261125-v1` | 70dc075 | 首个按新规范的 tag；含 packed SFT 的逐组件行打乱 sidecar | `git tag -l`；`git log 70dc075` |

运行所用代码的识别方式：各 run 均未记录提交（`launch-rank-0.json` 的 `code_commit` 为 None），只有冻结的 `source/` 副本。把副本文件树哈希与各提交的 `git ls-tree` 比对：完全一致则确定提交，否则记为“最近提交 + 未提交改动”。

| 运行 | 代码 | 依据 |
|---|---|---|
| m95-9b-formal、m95-27b-formal-r1、m90-1123-sft-4n-r2 | d0ca081 + 未提交改动（不是干净提交） | H 池各 run 的 `source/` 与 d0ca081 树比对，有差异 |
| t72-21、t72-9b-r14-w2048-production-r1、t80-eff-main-e2e-199f869-r1、t80-minus-five-formal-20261122-r1 | 与某一提交文件树完全一致 | 同上；t72-9b production 另有 `supervision/source-commit`。具体哈希见“无法确定项” |

## 2. 词表

| 规范名 | 大小 | 与 v0 的关系 | 依据 |
|---|---|---|---|
| `v248320` | 248320 | Qwen3.5 原版（Qwen3.5-9B，hf_revision c202236…） | H/models/qwen3.5-9b-c2022362/config.json |
| `v264472` | 264472 | v0 扩表：在原版之上追加 SELFIES、分子 3D、蛋白残基、4096 个蛋白结构码 `<S n>`、边界 | H/models/t65-01-…-v264472-r1/tokenizer.json（ID 248077–264471 分段已核） |
| `v260376` | 260376 | 删去 `<S n>`（ID 260322–264417），其后 ID 整体 −4096；合同 `t65-1118-v260376-no-structure-codes-v1`，映射 `t65-drop-s4096-v1` | L4 snapshot.json 的 tokenizer_contract |
| `v260384` | 260384 | v260376 末尾补 8 个保留 token（ID 260376–260383），合同 `t72-1119-v260384-pad16-r3` | H/models/…-v260384-…-pad16-r3/config.json |
| `v260480` | 260480 | v260384 之上追加 73 个 SELFIES 符号（ID 260384–260456）＋23 保留填充（260457–260479），合同 `t72-1125-v260480-pad32-r1-ext73`；取代 65 符号版 | `/mnt/nfsdata/users/wzc/models/vocab-v260480-ext73/contract.json` |

v248077 范围另有 `m90-qwen35-official-v248077-v1` 合同（m90 的官方词表映射，`identity-official-qwen35-v1`），其与 `v248320` 的关系见“无法确定项”。

扩表区 248077–260383（共 12307 个）：蛋白残基 `<A X>` 26、SELFIES 955、分子 3D `[El n]` 11264、边界 12、DNA 17、RNA 17、pad 与保留 16。来源：`maps/M95-cpt-200b/tickets/12-candidate-200b/vocab-usage-inventory.md`。`compact-vocab` 是 L4 合同目录名，其 snapshot 的合同为 v260376，所以按 v260376 登记，不单列。

## 3. 数据

| 规范 data 标识 | 内容 | 词表 | 依据 |
|---|---|---|---|
| `cpt-v0` | v0 CPT 数据（唯一 CPT baseline） | v264472 | `models/milestone/v0/registry.json`，decisions 2026-11-23 |
| `sft-1009` | 1009 版 SFT（v0 SFT baseline 别名 1009） | v264472 | `scratch/agents/weekly-20261123/v0-baseline-identity.json` |
| `sft-1121` | 1121 版 SFT 数据（L4 目录名含 1121，v260376 编码） | v260376 | `data_lake/registry/l4.csv`（80 项含 1121 与 1123） |
| `sft-1123` | 1123 SFT，注册表 v5full 122 项；m95 与 m90 使用 v6h，109 个组件 | v260376 | `maps/M90-*/map.md`；H/runs/m95-9b-formal/inputs/launch.json |
| `sft-1125` | 在 1123 基础上重编 66 个组件，逐组件打乱 seed 42 | v260376 | `maps/M100-*/map.md` |
| CPT 候选 | m95 200B CPT 候选（词表定为 v260384，专用 token） | v260384 | `maps/M95-cpt-200b/map.md` |

L4 中另有按日期命名的 1117/1118/1119/1120 条目（分别 1/2/69/3 项，见 `l4.csv`），其与上列规范标识的归并关系需各条目 owner 确认，见“无法确定项”。

## 4. 模型

| 当前名称或路径 | 基座 | 数据 | 词表 | 代码 | 状态 | 规范标识 |
|---|---|---|---|---|---|---|
| H/models/qwen3.5-9b-c2022362 | 原版 | 无 | v248320 | 无 | 基座 | 基座，不适用 |
| H/models/t65-01-…-1118-v264472-r1 | 原版 9B | 无（仅扩表） | v264472 | 未知 | 基座 | 基座，不适用 |
| H/models/t65-01-…-1118-v260376-r1、…-mean-jitter-r2 | 原版 9B | 无 | v260376 | 未知 | 基座 | 基座，不适用 |
| H/models/t65-01-…-1118-v260384-mean-jitter-pad16-r3 | 原版 9B | 无 | v260384 | 未知 | 基座（m95 9B 的起点） | 基座，不适用 |
| H/models/t71-27b-bf16-v260376-mean-jitter-r1 | 原版 27B | 无 | v260376 | 未知 | 基座 | 基座，不适用 |
| H/models/t73-27b-bf16-v260384-mean-jitter-pad16-r1 | 原版 27B | 无 | v260384 | 未知 | 基座（m95 27B 的起点） | 基座，不适用 |
| H/runs/m95-9b-formal | v260384 9B 基座 | sft-1123（v6h，109 组件） | v260384 | d0ca081+未提交改动 | 运行中（step 10090，2026-11-25 07:17 UTC） | qwen3.5-9b-sft-1123-r1（代码为规则前例外：d0ca081+未提交改动，不补 tag） |
| H/runs/m95-27b-formal-r1 | v260384 27B 基座 | 同上 | v260384 | d0ca081+未提交改动 | 运行中（step 3570，07:16 UTC） | qwen3.5-27b-sft-1123-r1（代码同上；LoRA 记在 manifest） |
| H/runs/m90-1123-sft-4n-r2 | 未知 | sft-1123 | v260376 合同（m90-qwen35-official-v248077-v1 同目录） | d0ca081+未提交改动 | 已结束（step 428，11-23 18:19） | 未知 |
| H/runs/m95-9b-smoke | 未知 | 未知 | 未知 | 未知 | 已结束（step 42，冒烟） | 不登记为模型 |
| H/runs/m90-1123-accept-b | 未知 | 未知 | 未知 | 未知 | 停在 step 10（验收） | 不登记为模型 |
| H/runs/t80-minus-five-formal-20261122-r1 | pad16-r3 基座 | 未核 | v260384 | 树完全匹配某提交 | 已终止（step 15482，epoch 2，attempt 5） | 未知 |
| H/runs/t72-9b-r14-w2048-production-r1 | pad16-r3 基座 | 未核 | v260384 | 树完全匹配某提交 | 完成（COMPLETE.json） | 未知 |
| H/runs/t72-21-*、t72-16、t72-08-…-r4、t80-eff-main-e2e-199f869-r1、t80-1121-3d-firststep-r2/r3 | pad16-r3 基座（t72-16、t80-1121 已核） | 未核 | v260384 | 见第 1 节 | 吞吐与工程验证类 run，不作为发布模型 | 不登记为模型 |
| /mnt/nfsdata/users/wzc/runs/qwen3.5-9b-sft-ext73-8n-r2 | `qwen3.5-9b-base-v260480-ext73-r2` | 未核（运行目录与 launch 脚本无数据版本字段） | v260480-ext73 | 未打 tag 的 `source-opt1` 副本（该运行目录内） | 运行中（以运行目录为准，未在此核实） | **例外登记（用户 2026-11-26）**：缺数据版本和 code tag，规范标识待补；不据此例外为其他运行放宽“未打 tag 不得产生规范标识”。 |

H/runs 共 165 个目录，只核查了上表所列；其余未逐个登记，见“无法确定项”。

## 5. 旧名称 → 规范标识

| 旧名称 | 规范标识 | 依据 |
|---|---|---|
| 1009 版 / v0 baseline | `sft-1009`（v0 SFT） | v0-baseline-identity.json |
| 1123 v5full | `sft-1123` 的注册表版本（122 项） | decisions 2026-11-24 |
| 1123 v6h | `sft-1123` 的 m95/m90 实际读取版本（109 组件） | m95-9b-formal/inputs/launch.json |
| v7 / M100 重编版 | `sft-1125` | M100 map |
| compact-vocab | `v260376` | L4 snapshot 合同 |
| …-v260384-mean-jitter-pad16-r3 | `v260384` 基座 | 目录 config.json |
| t72-1119-v260384-pad16-r3（合同号） | `v260384` | 模型 contract.json |
| t65-1118-v260376-no-structure-codes-v1（合同号） | `v260376` | L4 snapshot.json |
| baseline-20261007-v1 等三个旧 tag | 原名保留 | git tag |

## 6. 无法确定项

1. t72-21、t72-9b production、t80-eff-main、t80-minus-five 四个 run 的具体提交哈希：已知与某提交树完全一致，本次汇总时未记录哈希，需重跑比对或读 `supervision/source-commit`。
2. m95 两个运行、m90-1123-sft-4n-r2 的未提交改动没有对应提交，也没有 tag，无法映射到任何 `code-*` tag。
3. m90-1123-sft-4n-r2、m90-1123-accept-b、m95-9b-smoke 的基座：未核。
4. t80-minus-five、t72-9b production 等的数据版本：未核（未读 `inputs/launch.json` 的 registry 字段）。
5. H/models/t28-20261114-v3、H/models 下 t17 相关目录、`/nas/nas*/users/wzc/` 下的模型目录：未盘点。
6. m94 各 run 的基座、v0 已发布 checkpoint 的数据版本名：未核。
7. `m90-qwen35-official-v248077-v1` 合同的词表大小与 v248320 的确切关系：未核。
8. L4 中 1117/1118/1119/1120 日期条目是否归入 `sft-MMDD`/`cpt-MMDD`：需条目 owner 确认；l4.csv 另有 21 项无日期、多项标“条目族待 owner 确认”。
9. H/runs 其余约 150 个目录：未逐个登记。
10. 所有模型的规范标识中的代码 tag 部分：m95 两个运行是规则前例外：标识不含代码 tag，不补 tag；有完整规范标识的模型一律来自 main 上的 tag。
