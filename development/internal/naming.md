# 命名规范

新建任何版本化产物（代码、数据、词表、模型、运行、环境、评测数据、地图）前读这页。回答一个问题：这个东西该叫什么、放哪里、怎么对上旧名字。

每条规则标注**现行**（已在别处定义并在用）或**提议**（本页首次提出，等用户确认后才生效）。现行规则的正本不搬到这里，只给指针，避免两处各改各的。

## 通用规则

- 小写英文、数字、连字符 `-`；点号只用于版本号内部（`qwen3.5`、`v1.1`）。路径里不放空格和中文。
- 名字里不放 map、ticket 编号（现行，见 [data-versions](../../data_lake/design/data-versions.md#版本标识)）。例外：运行目录可带 `m<NNN>-` 前缀，因为它本来就属于某张 map 的一次执行。
- 日期一律 `YYYYMMDD`；`MMDD` 只用于数据版本（`sft-1125`）。
- 重做同一对象用 `-r<N>` 递增。内容、代码或词表任一变化，换对应标识，不用 `-rN` 掩盖。
- 已有产物不改名。旧名到规范名的对照写进 [version-registry](version-registry.md)，查不到的写"未知"。
- 一个名字对应一个内容。冻结后不原地修改；要改就发新版本。

## 各类对象

| 对象 | 格式 | 例 | 状态 | 正本 |
|---|---|---|---|---|
| 代码 | main 上的 git tag `code-YYYYMMDD-vN` | `code-20261125-v2` | 现行 | [data-versions](../../data_lake/design/data-versions.md#版本标识) |
| 训练数据 | `<cpt\|sft>-<MMDD>`（冻结日） | `sft-1125` | 现行 | 同上 |
| 词表 | `v<词表大小>`；追加扩表的契约另写 `…-ext<N>` | `v260480`、`v260480-ext73` | 现行 | 同上、[version-registry](version-registry.md) |
| 词表契约 id | `t<工单>-<MMDD>-v<大小>-pad<N>-r<N>[-ext<N>]` | `t72-1125-v260480-pad32-r1-ext73` | 现行（历史形式，含工单号） | 模型目录 `contract.json` |
| 模型 | `<架构>-<规模>-<数据版本>[-<词表>]-<代码tag>-r<N>`；词表段只在词表相对基线有变化时出现，用原版词表则省略 | `qwen3.5-9b-sft-1125-v260480-ext73-code-20261125-v1-r1` | 用户已定（2026-11-26） | [data-versions](../../data_lake/design/data-versions.md#版本标识)（已同步） |
| 基座模型（含扩表，未训练） | `<架构>-<规模>-base-<词表>[-ext<N>]-r<N>` | `qwen3.5-9b-base-v260480-ext73-r2` | 现行（`/mnt/nfsdata/users/wzc/models/`） | 本页 |
| 运行 | `m<map号>-<模型或目的>-<YYYYMMDD>-r<N>` | `m104-v260480-ext73-chain` | 提议（现有目录风格不一，见下） | 本页 |
| 评测数据 | `scinetics-std-v<主>.<次>`；内容变了升次版本，schema 变了升主版本 | `scinetics-std-v1.1` | 现行（目录已存在） | `datasets/` 下对应 README |
| 地图 | `M<下一个未用编号>-<slug>`，编号不复用 | `M104-1121-sft-phase1-eval` | 现行 | [issue-tracker](../agents/issue-tracker.md) |
| L1/L2 数据层 id | `<层>/<域>/<数据集>/<日期或版本>`，登记在 `data_lake/registry/*.csv` | `L1,dna/deepstarr-native-v1/20261124-m95-09` | 现行 | [data_lake/registry](../../data_lake/registry/README.md) |
| L3/L4 目录 | 见下节“L3/L4 数据目录” | `level_3/protein/ca-radius-gyration/pdb-a` | 现行（用户 2026-11-26 确认正本在本页；范围限定词表待确认） | 本页；[storage-layout](../../data_lake/design/storage-layout.md#2-目录形状)只写目录形状 |

数据框架的目录：`datasets/level_1`…`level_4`、`raw`、`work`、`scinetics-std-*`。`work` 和 `_*` 开头的目录是工作区，不是发布。

## L3/L4 数据目录

适用于 `level_3`、`level_4` 下的新发布目录；`datasets/` 顶层的评测集和 `work`、`_*` 工作区不适用。`raw`、`level_1`、`level_2` 的版本后缀（如 `deepstarr-native-v1`、`20261103-v1`）是来源或层内版本，不受发布名的 `v<N>` 禁令约束。

- 每段目录名匹配 `^[a-z0-9]+(-[a-z0-9]+)*$`；上游名里的 `_` 和 `.` 写成连字符（`rnacentral-27.0` → `rnacentral-27-0`）；单段不超过 64 字符，超过说明切得过细，拆成条目族和发布两级。
- 目录名只表达内容，不表达构建过程。构建时间、运行号、提交、负责人进 manifest。
- 结构：`level_3/<模态>/<条目族>/<发布名>/`；`level_4/<tokenizer契约>/<模态>/<条目族>/<发布名>/`。
  - 模态固定词表：`protein`、`molecule`、`dna`、`rna`、`cell`、`material`、`text`、`interaction`、`mixed`。
  - 条目族取 manifest 的 `task_id`，写成“对象加任务”的名词短语。
- 发布名 `<内容>[-<范围限定>]`：范围限定只用 `first<N>`、`remaining`、`expansion`；同内容多个冻结发布靠内容差异区分，不用序号；日期只在内容本身是按日期取的快照时写，放末尾 `YYYYMMDD`。
- 不进名字：层级前缀（`l3-`）、任务与运行号（`t44`、`m90`、`r1`）、构建版本（`v1`）、状态词（`final`、`new`、`tmp`、`pilot`、`staging`）、分片范围、人名；试跑放 `_work/`。上游自带版本号属于内容，保留（`ensembl-116`）。判断办法：删掉这个词，内容是否还说得清。
- 分片是发布 `data/` 下的文件，不单设目录；同内容不同视图用 `index/` 选择表，不复制数据。每个任务在 registry 单独一行，id 沿用 `<模态>/<条目族>/<发布名>`。
- 既有目录不改名，在 [old-to-new.csv](../../data_lake/registry/old-to-new.csv) 备注“沿用旧名”；互相按路径引用的一族（如 `mixed/biomatrix/*`）整族不改；这些目录出新版本时按本规则命名。
- 发布前检查（只看名字结构）：每段匹配上面的正则；发布名不匹配 `(^|-)(l[1-4]|t[0-9]+|m[0-9]+|r[0-9]+|v[0-9]+|final|new|tmp|pilot|staging)(-|$)`。

**与上面通用规则的关系**：训练数据版本 `sft-1125` 是 `data-versions.md` 的版本标识，不是 L3/L4 发布名，不受发布名检查约束；词表 `v260480-ext73` 出现在 `level_4/<tokenizer契约>/` 这一级，受目录名正则约束（匹配），不受发布名检查约束。

## 环境（用户已同意，2026-11-26）

现状：环境散在 `/nas/nas8/users/wzc/envs/`（18 个）和 `/mnt/nfsdata/users/wzc/envs/`（4 个），名字有的带日期（`sglang-d2-b4822bae-20261013`）、有的带工单（`t50-sglang-n-20261126`）、有的只有用途（`llamafactory`），没有"项目→环境"的对应表。同一个 sglang 有三份来源，torch 有 2.8、2.14.0、2.14.1 三个版本。

规则：

1. **一个项目绑定一个主环境。** 项目指稳定的长期用途：`train`、`eval`、`data`、`cpt`、`tools`。临时试验环境放 `scratch/`，不进 `envs/`，用完删。
2. **命名**：`<项目>-<框架>-<yyyymmdd>-r<N>`，框架只写决定兼容性的那个，例：`eval-sglang-20261126-r1`、`train-ds-20261116-r1`。日期是环境冻结日。
3. **位置**：n/p 池都能读的 `/mnt/nfsdata/users/wzc/envs/<名字>/`（待用户确认：nas8 上现有环境是否迁移或留原地）。
4. **自描述**：每个环境根目录放 `ENV.md`，写项目、torch/transformers/框架版本、创建命令、创建者、用到它的 map，以及 `pip freeze` 的哈希。没有 `ENV.md` 的环境视为不规范。
5. **登记**：新建、废弃都在 [version-registry](version-registry.md) 增一节"环境"，与 `ENV.md` 一致。
6. **不复制 H 池环境**。H 池存储读取慢，实测约 27 KB/s；要用就在 nfsdata 里重建。

## 运行目录（提议）

现有名字：`m107-27b-lora-A2`、`qwen3.5-9b-sft-ext73-20h-r1`、`t72-05-9b-throughput-20261120-r1`、`obs-nccl-20261125`，混用 map 前缀、工单前缀和日期。提议统一为 `m<map号>-<模型或目的>-<YYYYMMDD>-r<N>`；训练产出的模型目录仍按上表"模型"命名，运行目录和模型目录分开。已有目录不改名，只登记对照。

## 待用户确认

1. 环境的提议：用户 2026-11-26 已同意（一项目一主环境、`ENV.md` 自描述、新环境放 nfsdata、不复制 H 池环境）；运行目录的提议仍待确认。
2. nas8 上现有环境：用户 2026-11-26 同意留原地，只补 `ENV.md` 和登记，不迁移。
3. 词表契约 id 含工单号（`t72-…`），与“名字不含工单号”冲突；是否从下一版起去掉。
4. 模型名词表段的基线：用户 2026-11-26 确认以架构原版词表（Qwen3.5 的 `v248320`）为基线，凡扩表模型都带词表段。
5. 当前运行 `qwen3.5-9b-sft-ext73-8n-r2` 无数据版本、无 code tag：用户 2026-11-26 决定登记为例外，已写入 [version-registry](version-registry.md) 第 4 节；补 tag 后再给规范标识。
6. CPT 数据现有 `cpt-v0` 与 `cpt-<MMDD>`：建议 v0 作特例登记，新 CPT 用 `cpt-<MMDD>`。
7. 检查点目录 `packed-epoch-{epoch}-step-{step}-attempt-{attempt}`：建议登记为运行内部命名，不进模型标识。
8. L3/L4 发布名禁止 `v<N>`：用户 2026-11-26 确认，只约束 `level_3`/`level_4` 新增发布名这一段，不追溯既有目录。范围限定词是否仅 `first<N>`、`remaining`、`expansion` 三个仍待确认。
9. `MMDD` 无年份，跨年会撞名；暂不处理，跨年前改 `YYMMDD`。
10. 评测集 `scinetics-std-v1.1` 含点号和 `v`，不符合 L3/L4 的目录正则；它在 `datasets/` 顶层，按本页“评测数据”一行命名，不受 L3/L4 规则约束。
