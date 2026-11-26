# 登记表

raw 与 L1 到 L4 每层一张机器可读登记表，每个发布目录一行。登记以存储盘点为准：每行的 `location` 是该目录在核心存储 `/mnt/nfsdata` 下的目标路径（相对存储根，形如 `users/wzc/datasets/level_4/<契约>/<模态>/<条目族>/<发布名>`），`scale` 是盘点读到的 `du` GB。迁移完成前，同样的层级路径可在 `users/wzc/datasets/_layout-preview/` 下作为软链接读取。旧登记的名称、manifest、上游与备注按路径对应后带入 `name`/`manifest`/`upstream`/`note`，`note` 起首的“旧登记 <id>”是原行 id。设计页只讲规则，每行数字和位置以其绑定来源为准；尚未登记的近期产物查各资产档案；每行的 `observed_at` 说明数字何时读到，空值表示没有统一观察时间。

需要直接查蛋白当前各层文件时，先用[蛋白四层路径速查](../by-modality/protein.md#四层本地路径速查)；本目录 CSV 含历史快照，近期产物以所引固定 manifest 为准。

| 文件 | 层 | 一行是 | 来源 |
|---|---|---|---|
| [raw.csv](raw.csv) | 来源原件 | 一个来源原件目录 | 存储盘点 |
| [l1.csv](l1.csv) | L1 来源记录 | 一个来源单元 | 存储盘点；名称与备注沿用[来源总表](../datasets.md)的旧登记 |
| [l2.csv](l2.csv) | L2 科学语义与证据 | 一个来源的 L2 覆盖 | 由 [l2-coverage.csv](../../archive/data/data-lake-20261115/l2-coverage.csv) 转换 |
| [l3.csv](l3.csv) | L3 训练条目 | 一个条目包或独立任务发布 | 历史包来自 T9 [包级汇总](../../archive/maps/T9-item-card/L3-asset-summary.csv)；近期任务行绑定各自发布 manifest／catalog |
| [l4.csv](l4.csv) | L4 训练交付 | 一个发布或交付副本 | 存储盘点；旧手工登记的依据写在 `note` |
| [old-to-new.csv](old-to-new.csv) | 路径对照 | 一个旧路径到新路径的对应 | 迁移清单；列为 `旧路径,新路径,状态,备注` |

L1 的层级归属覆盖所有原始来源。`class` 描述 raw／未转换／已转换等存储或转换形态；`status` 独立描述登记状态。旧行中的“未登记”只表示登记待补，不代表该来源不属于 L1。当前表是已有索引的快照，不能据缺行断言没有原始数据。

## 列

`layer, id, name, class, location, manifest, sha256, scale, scale_unit, observed_at, upstream, status, note`

- `id` 是该目录相对层目录的路径（如 `protein/ca-radius-gyration/<发布名>`）。非目录的历史行（L2 历史快照、L3 打包与明细行、L4 未建行）和路径未落入盘点清单的旧行放在 [ledger.csv](ledger.csv)，列同 l3.csv 并带 `layer`。
- `name` 优先使用中文内容名，并在括号内保留官方简称；`id` 是稳定标识，不随展示名改变。L1 页面使用相同中文名称，路径、规模和核验状态按原记录保留。

- `scale` 与 `scale_unit` 一起读。L3 的条目数不可相加；L1 的 `scale` 是 L1 字节。
- `status`：`active`、`unregistered`、`built`、`historical-snapshot`、`not-built`、`deletion-authorized-pending-receipt`、`deleted`。删除须有执行回执才记 `deleted`。
- 不知道的写空，不写 0；"未核"写进 `note`。

## 登记规则

**id 与 location。**
- raw、L1、L2 的 id 是 `<模态>/<来源或数据集>/<发布名>`；L3 是 `<模态>/<条目族>/<发布名>`；L4 是 `<tokenizer契约>/<模态>/<条目族>/<发布名>`。id 与 `location` 的层目录之后的部分一致，不随展示名改变。
- `location` 只写相对核心存储根的路径，不写绝对路径或某台机器的挂载点；`upstream` 记录登记时的原位置，可以是绝对路径。
- raw 的来源原件目录可以多于三段（如 `protein/biomatrix-unpacked/nas5/wwpdb`）；L1 中 `class` 为 `raw` 的行登记仅有原件的来源，`location` 在 `raw/` 下，`id` 末段可带运行号后缀（如 `20261125-m104-04`，目录名为 `20261125`），检查只比对前两段。
- 新增 L3/L4 行的发布名遵守[命名规范](../../development/internal/naming.md#l3l4-数据目录)；既有行不追溯改名。

**class 的现有取值**（盘点读到；新增取值先补到这里）。

| 表 | 取值 |
|---|---|
| raw | `raw` |
| L1 | `已转换`、`原生保留`、`raw` |
| L2 | `L2` |
| L3 | `L3发布`、`task release`、`task selection catalog` |
| L4 | `L4发布`、`SFT token export`、`NTP token export`、`NTP token release` |

**status** 取值见上节列表。`deleted` 必须附执行回执路径写进 `note`。

**可选列。** `manifest` 在有权威 manifest 时填，`sha256` 只在 manifest 或来源已给出哈希时抄录，不为填表而计算（哈希核对只在用户要求时做）。空值就是未登记，不是 0。

**ledger.csv 的定义。** 它放不能成为“一个发布目录一行”的登记：L2 历史覆盖快照、L3 打包与明细行、L4 未建行、路径未落入盘点的旧行。它含 L1–L4 四层的行，列同 l3.csv 并带 `layer`；它不并入任何一层的表，因为各层表的“一行是什么”不同。

**old-to-new.csv。** `旧路径` 是迁移前的绝对路径，`新路径` 是相对核心存储根的路径，与各层 CSV 的 `location` 一致；名字不合规范但沿用的，`备注` 写“沿用旧名”。当前 895 行，状态列 894 行为 `待迁`、1 行为 `软链指向L1`，这是 2026-11-24 编制时的值，迁移实况以各层 CSV 和迁移回执为准。被清理的可再生产物在状态列写“已清理”。只追加，已有行改动按下面的规则写明依据。

**怎样追加和修改。**
- 新增产物追加新行，写 `observed_at`、`scale_unit` 的口径和 `note` 里的依据。
- 既有行允许改（如迁移完成后更新 `status`、`location`），但要在同一提交的说明里写明被改的行、原因和证据路径（提交审查 B4）；不整表重写，不删行，退役的行改 `status`。
- [registry_sync.py](../../scripts/registry_sync.py) 对比存储与登记表，默认只打印未登记目录；`--apply` 才追加新行，`name` 取来源名（raw、L1、L2 为 id 第二段，L3、L4 为目录名）、`class` 取各层默认值，`note` 标明待 owner 确认，追加后补正。[check_registry.py](../../scripts/check_registry.py) 只读检查列、id、location、status 与 L3/L4 命名，退出码 1 表示结构错误，`--strict` 把命名警告也算失败。
- 机器生成登记前先和现有 CSV 对比，只把差异作为追加或有依据的修改提交；生成器不得覆盖人工写的 `note` 和 `status`。
- 消费者：[数据总览生成脚本](../../scripts/build_data_lake_overview.py)读取各层 CSV 的列，列名与顺序不随意改。

## 现状与缺口

- L1：位置和字节来自总表；验证结果不在表里，见各来源的 `verification.json`。
- L2：沿用 2026-11-04 的历史快照，实时覆盖未核。
- L3：另有 `admitted_items`、`admission_status` 两列（只此层有）；空值即未核，不是 0。历史包级汇总的观察时间是 2026-11-13T20:26:54Z；近期 T70 的 BioMatrix SFT 91 任务／25,647,945 选择行及 CPT 36 任务／190,980,176 选择行已按原 manifest 登记。T55 r5 原始 1,715,300 视图（`NOT_ENCODED`）与 T70 后继五任务正式 L3 1,715,300 行同源、分别登记而不相加；新版1121候选见[训练资产档案](../l3.md)。选择行、任务行、原始视图与历史包记录不是同一分母，不能相加为独立样本或训练准入数。
- L4：补入原版 Qwen 九路文本 SFT 整体发布，25,704,827 行；655 来源行 pending。文本消费接口已接收，3D 特征不在该范围。旧交付、T9 r2 和未建的新 10B 保留各自状态；其他历史发布未盘点。

[最新总览与统计图](../reports/20261118-data-overview.md)区分登记规模和近期交付量，登记行数不能作为四层转换率。
