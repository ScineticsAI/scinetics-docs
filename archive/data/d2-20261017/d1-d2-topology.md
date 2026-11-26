# D1 / D2 对象层级与数据拓扑

本页保留 2026-10-17 生产版本的对象层级和拓扑。图示反映当时的 D1/D2 身份，不等于当前正在构造的 D1 数据底座。

构造约定为 `d2-six-layer-v1`；本文合并原六层金字塔与 D1/D2 拓扑说明。层级接口见[历史策略第 0 节](cpt-preprocessing.md#0-d2-七阶段主流程)中的 0.1–0.5 节，来源部分覆盖的分母与瓶颈见第 0.5 节。

**版本边界：下方 D1/D2 图、模态处理和读取链路保留 2026-10-17 早期静态准入版的状态。** 图中的“课程未准入”和 `evidence_curriculum_ready=false` 不代表后续四阶段课程的状态。后续归层、课程发布及读取方式统一见 [总说明第 17–18 节](cpt-preprocessing.md#184-产物与直接使用)；数据 READY 不等于模型训练或效果通过。

实体是 L1 的科学身份，实例是 L3 的具体卡片。同一实体可派生多张卡片，跨实体卡片可引用多个实体。D2 从已有 D1 实例反向提取身份和来源连接，再复用或替换正文，无需重新生成全部语料。

D1 图是对既有流程的框架映射，不表示已有统一六层数据库。箭头表示对象引用与派生，不要求后台任务严格串行。蓝色为沿用数据/组织方式，绿色为已生成结果，橙色为候选或部分覆盖，灰色为待完成；绿色不表示关系经过独立实验验证。

[纯文本图](d1-d2-topology.txt)与 [D1](topology/d1.mmd)、[D2](topology/d2.mmd)、[读取链路](topology/reader.mmd) Mermaid 附件用于独立查看；均属于同一历史图示，不另行维护发布状态。

## 六层对象与接口


```text
                         L6  D2 训练数据版本
                    读取 manifest · token 流 · 回执
                      L5  课程与曝光计划
                 阶段顺序 · 配额 · 实际消费账本
                    L4  候选池与选择结果
             分组 · 质量向量 · 去重 · 压缩 · split
                    L3  科学卡片及其物化
          视图定义 · 完整正文 · tokenizer · token 成本
                    L2  组合、观测与上下文
            成员角色 · 条件 · 结果 · 来源证据
                       L1  规范化实体
              分子 · 蛋白 · DNA · RNA 严格身份
```

`L0` 来源快照、原始记录、规范化规则版本及血缘贯穿所有层，作为侧面证据链；它不是可与实体相加的训练层。文献可作为有版本的来源/文本对象，与实体和观测相连。不能因文献中共现就生成实验关系。

各层是**数据对象的依赖层级**，不是六份互斥语料。上层引用下层；一张卡片可以引用两个实体和多个观测，但只按一篇训练文档计 token。L1–L3 组织科学对象与可读内容，L4–L6 决定模型具体读到什么、读几次、以什么顺序读。

| 层 | 主对象和建议主键 | 进入上一层的规则 |
|---|---|---|
| L1 实体 | `entity_id`，带模态及规范化版本的内容键；另存别名、来源记录和 occurrence | 身份相同必须核对规范化 payload；相似簇不替代严格身份 |
| L2 组合、观测、上下文 | `combination_id`、`observation_id`、`context_id` | 组合说明成员及角色；观测另说明端点、方法、条件、数值与证据；上下文保留位点、转录本、构象等限定 |
| L3 科学卡片及其物化 | `card_id` 指向父实体/组合/观测和所选块；物化记录另带 `document_id`、模板/tokenizer 版本、物理位置 | 同一层先定义可核验的 1D/3D/序列/注释/描述块，再序列化为含 EOS 的完整 CPT 实例，记录真实 token 成本；计算属性须标 `computed_rdkit`，不冒充实验值 |
| L4 候选池与选择 | `candidate_id`、分组标签、质量向量、`decision_id` | 先做精确去重，再按实体/观测/视图冗余、质量及预算选择；`retain`、`repair`、`quarantine`、`reject`、`not_selected` 分开记 |
| L5 课程与曝光 | `exposure_id = document_id + stage + occurrence` | 定义每阶段读哪些卡片、读几次、顺序和 token 预算；用实际读取回执核对计划 |
| L6 D2 训练数据版本 | `data_version_id`、冻结 manifest、分片/overlay 引用及校验值 | 只有通过 split、offset、EOS、token 守恒、读取器和样本审计，才标 `training_ready=true` |

L3 的“视图定义→序列化文档”是**同一层内的两种状态**，不必另占一层。仍要保存二者的键和映射：一套科学块可因块顺序、模板或 tokenizer 版本产生不同文档及 token 成本；选择阶段必须能判断它们共享了哪些信息。若未来引入同一视图对应大量独立训练目标，才考虑重新拆层。

## 四种模态怎样落在金字塔里

| 模态 | L1 严格实体 | L2 关系与上下文 | L3 科学卡片；L4 分组标签 | 压缩时保护什么 |
|---|---|---|---|
| 小分子 | 严格 canonical isomeric SMILES 对应的化学图；保留立体、电荷、同位素和片段 | 盐/互变异构/骨架是另外的关联键；构象和 pose 属于有来源的上下文；分子–蛋白 pair 是组合，活性值是观测 | `SMILES`、`SELFIES`、双 1D、无 1D × 已选 3D/属性/IUPAC 名/描述；属性分 `experimental`、`source_computed`、`computed_rdkit`、`text_claim` | 同一图的重复表示可限曝光；不同实验条件、不同可靠测量和独有描述不能因同分子而合并 |
| 蛋白质 | 实际存储的完整 AA 序列；物种、accession、isoform、片段状态另存 | 结构链及残基覆盖、同源簇、PPI 或分子–蛋白组合；功能注释和测量各有证据 | 来源可用性组 A（序列+结构+注释）、B（序列+结构）、C（序列+注释）、D（增量序列）、E（合格 PDB 链）；卡片视图是纯序列、纯结构、联合、注释复合 | A–E 是来源/可用视图分层，不是五种蛋白实体；三视图重叠时可降单视图曝光，但保护独有注释和纯视图能力 |
| DNA | 有方向的序列内容身份；基因组位点身份单独存 | assembly、坐标、链、母窗口及重叠关系；TSS/调控/实验活性是上下文或观测 | 背景窗口、TSS、调控区域、带实验活性窗口；DNA–RNA 来源配对进入组合视图 | 同一序列的不同位点不丢；重叠背景窗口受碱基曝光约束，真实实验窗口单独保护 |
| RNA | T→U 后有方向的序列内容身份；转录本/母体身份另存 | 母序列—片段区间、gene、species、biotype、转录本版本；DNA–RNA 关联须带来源和匹配证据 | 纯序列、可靠注释复合；可按来源、类型、长度、母体/片段分层 | 同内容片段可去重复曝光；不同转录本/物种上下文和有证据注释不自动迁移；共识结构不冒充单条实测结构 |

四模态的分组采用**正交标签**，避免用一棵树硬编码所有组合。建议共同标签为 `modality`、`identity_status`、`evidence_type`、`view_signature`、`quality_tier`、`split`、`selection_action`；模态专属标签如蛋白 A–E、分子 1D×3D×属性、DNA 窗口类型、RNA 母体/片段与 biotype 单列。一个分子可同时属于“双 1D、3D、有属性、无描述”；不能把这些边际数相加成实体数。

## 从实体到一条训练样本

以一个有实验亲和力的分子–蛋白样本为例：L1 是一个分子 ID 和一个蛋白 ID；L2 是带角色的 pair，以及带 assay、条件、单位和来源的亲和力观测；L3 选择双 1D 分子块、蛋白序列块和有证据的观测字段，并物化成一篇有 EOS 的文档；L4 检查是否与同一观测转载或低信息视图重复，并决定是否入选；L5 决定该文档在哪个阶段曝光；L6 的 manifest 指向其实际 token 流。只有来源 pair、没有亲和力数值时，L2 记录配对证据，L3 不能写成“已证实结合”。

单实体样本走同一条链：例如一个蛋白 A 组实体可派生序列、结构、联合、注释复合四张 L3 卡片，但 L1 只有一个实体；一个小分子补上 SELFIES 后仍是一个 L1 实体，变化发生在 L3 卡片和 token 成本。DNA 长窗口与 RNA 片段也要同时引用母体/区间，不能只留下孤立序列。


## D1：各模态分别构造，再按组件合并

```mermaid
flowchart BT
  subgraph D1L1["L1 实体：来源内身份"]
    d1m["小分子：严格分子键"]
    d1p["蛋白：序列 / 来源 ID"]
    d1d["DNA：序列 / 基因组位点"]
    d1r["RNA：母序列 / 转录本"]
  end
  subgraph D1L2["L2 组合、观测与上下文"]
    d1mc["构象、名称、属性、描述"]
    d1pc["结构、注释、簇与来源组 A–E"]
    d1dc["坐标、方向、窗口类型、活性"]
    d1rc["母体、片段、类型、注释"]
    d1x["来源配对：分子–蛋白 / PPI / DNA–RNA"]
  end
  subgraph D1L3["L3 科学卡片：视图与序列化"]
    d1mv["分子融合卡片<br/>SMILES / SELFIES / 双 1D<br/>可选 3D、属性、名称、描述"]
    d1pv["蛋白 bundle<br/>A=4，B=3，C=2，D=1，E=3 张"]
    d1dv["DNA 卡片<br/>背景 / TSS / 调控 / 实验活性"]
    d1rv["RNA 卡片<br/>纯序列 / 可靠注释；母体或片段"]
    d1xv["Cross 卡片<br/>1D 配对 / 3D 配对 / DNA–RNA / 文本交错"]
    d1tv["Text：Edu / 领域网页 / PMC 等"]
  end
  d1m --> d1mc --> d1mv
  d1p --> d1pc --> d1pv
  d1d --> d1dc --> d1dv
  d1r --> d1rc --> d1rv
  d1m --> d1x
  d1p --> d1x
  d1d --> d1x
  d1r --> d1x
  d1x --> d1xv
  d1tv -->|有来源的文本交错| d1xv
  d1mv & d1pv & d1dv & d1rv & d1xv & d1tv --> d1sel
  d1sel["L4 候选选择<br/>组件内过滤、去重、分层预算<br/>蛋白按 bundle；核酸按类型/来源"]
  d1sel --> d1exp["L5 曝光规则<br/>最终 catalog 每个有效文档每遍一次<br/>无新增全局课程权重"]
  d1exp --> d1out["L6 D1 有效 train catalog<br/>190,770,112 文档 · 69.1495B tokens"]
  classDef old fill:#edf4ff,stroke:#4a6fa5,color:#172b4d;
  class d1m,d1p,d1d,d1r,d1mc,d1pc,d1dc,d1rc,d1x,d1mv,d1pv,d1dv,d1rv,d1xv,d1tv,d1sel,d1exp,d1out old;
```

来源配对分支只引用真实来源已给出的成员，不从四类实体任意生成两两组合。D1 中存在分组件的身份与去重规则，但跨流统一曝光账本仍有缺口。D1 数字指有效 train 库存；最终 catalog 每遍一次也不等于优化器实际消费一次，后者另受 packing、窗口、训练轮数和重启影响。

## D2：统一身份和血缘，按分组治理卡片，再形成训练版本

```mermaid
flowchart BT
  subgraph D2L1["L1 全局规范化实体：已完成"]
    d2m["小分子<br/>111,431,577"]
    d2p["蛋白质<br/>17,565,109"]
    d2d["DNA<br/>6,219,721"]
    d2r["RNA<br/>19,068,809"]
  end
  subgraph D2L2["L2 组合、观测与上下文：部分覆盖"]
    d2mc["分子来源连接<br/>严格身份与已有科学字段"]
    d2pc["蛋白来源连接<br/>A–E、结构/注释、序列匹配"]
    d2nc["核酸来源上下文<br/>位点、母体/片段、类型与方向"]
    d2x["8,999,910 个共现组合<br/>293,669 条 DNA–RNA 来源注释<br/>部分来源测量已回连"]
  end
  subgraph D2L3["L3 科学卡片：复用正文或增量物化"]
    d2mv["小分子：定向双 1D 补全<br/>35,133,011 张成功<br/>3D / 属性 / 名称 / 描述交叉标签"]
    d2pv["蛋白：沿用 A–E 卡片<br/>纯序列 / 纯结构 / 联合 / 注释复合<br/>583,091 张来源描述已写回"]
    d2dv["DNA：沿用四类窗口卡片<br/>背景 / TSS / 调控 / 实验"]
    d2rv["RNA：沿用序列及注释卡片<br/>来源 × 类型 × 长度 × 母体/片段"]
    d2xv["Cross：保留已有配对/交错卡片<br/>256 张来源测量文本已准入<br/>其他组合索引未全量写回正文"]
    d2tv["Text：沿用有效正文<br/>纳入全局精确去重"]
  end
  subgraph D2L4["L4 分组、质量与选择：部分产物 / 候选"]
    d2mg["小分子分组已完成<br/>补全后 42 个非空交叉组<br/>增强配方独立于双表示删减候选"]
    d2pg["蛋白 pure50 已应用；pure25 独立候选<br/>保护联合、注释和至少一个单视图"]
    d2ng["DNA / RNA 沿用旧准入与过滤<br/>新增跨流曝光选择待完成"]
    d2sel["全局精确去重清单已生成<br/>B/E1/E2/U 逐卡证据准入已生成<br/>E3/E4 尚无审核通过库存"]
  end
  d2m --> d2mc --> d2mv --> d2mg
  d2p --> d2pc --> d2pv --> d2pg
  d2d --> d2nc
  d2r --> d2nc
  d2nc --> d2dv --> d2ng
  d2nc --> d2rv --> d2ng
  d2m & d2p & d2d & d2r -->|仅按已有文档和来源关联| d2x
  d2x --> d2xv
  d2mg & d2pg & d2ng & d2xv & d2tv --> d2sel
  d2sel --> d2exp["L5 静态曝光已冻结<br/>每遍一次；seed=42；分块 shuffle<br/>四阶段供给门槛未通过；未生成训练次序"]
  d2exp --> d2out["L6 D2 静态准入增量版已发布<br/>183,925,418 卡片 · 68.6650B tokens<br/>training_ready=true；evidence_curriculum_ready=false"]
  classDef done fill:#e8f5e9,stroke:#388e3c,color:#173b20;
  classDef partial fill:#fff3df,stroke:#bd7c20,color:#583b12;
  classDef old fill:#edf4ff,stroke:#4a6fa5,color:#172b4d;
  classDef pending fill:#f2f3f5,stroke:#7b8492,color:#404854,stroke-dasharray:5 4;
  class d2m,d2p,d2d,d2r,d2mc,d2pc,d2mv,d2mg done;
  class d2nc,d2x,d2pv,d2xv,d2pg,d2ng,d2sel partial;
  class d2dv,d2rv,d2tv old;
  class d2exp,d2out done;
```

L1 是对原 69.1495B 库存建立的全局身份目录，不是最终 D2 入选实体数。L2 中共现组合和 DNA–RNA 来源注释统计口径不同，不能直接相加为唯一科学关系数。已有来源测量是按文档回连的字段，也不等于已去重的独立实验数。L3 选哪些块与 L4 挑哪些卡片互相依赖，工程上允许先粗筛、再物化、再按真实 token 成本调整。

## 模态分组与 D1 → D2 的具体变化（早期静态版）

| 模态/组件 | D1 的分组与实例 | 当前 D2 处理 | 所在层 |
|---|---|---|---|
| 蛋白 A | 序列+结构+有效注释；4 张：序列、结构、联合、注释复合 | 保留来源组；对已核验三视图应用 pure50；注释复合保护 | A–E 是 L2 可用性/来源标签，卡片在 L3，选择在 L4 |
| 蛋白 B | 序列+结构；3 张：序列、结构、联合 | 同上，保留至少一个单视图 | 同上 |
| 蛋白 C | 序列+注释；2 张：序列、注释复合 | 不套用三视图去重；已向部分注释复合卡补入来源描述 | 同上 |
| 蛋白 D | 增量 UniRef 代表序列；1 张序列 | 保留；缺乏 joint 时不套用三视图去重 | 同上 |
| 蛋白 E | 合格 PDB 链；本轮 3 张：序列、结构、联合 | 对已核验三视图应用 pure50，保留结构来源 | 同上 |
| 小分子 | 一张融合卡片内抽选 SMILES / SELFIES / 双 1D，再选 3D/属性/名称/描述 | 有 3D、属性或描述的单表示卡片尝试补另一表示；无 1D 卡片按可靠来源修复。按四种 1D 状态×四个字段布尔值统计，补全后 42 个非空组 | 字段/视图在 L3，交叉分组和选择在 L4 |
| DNA | 背景、TSS、调控、带实验活性窗口 | 统一方向序列身份与已有来源关系；现有窗口类型及过滤继承；新增跨流曝光压缩待完成 | 位点/类型在 L2，卡片在 L3，分层选择在 L4 |
| RNA | 纯序列与可靠注释；跨来源、母体与片段 | 统一 T/U 身份；保留母体/片段和类型上下文；已纳入静态曝光；质量课程未执行 | 母体/类型在 L2，卡片在 L3，分层选择在 L4 |
| Cross | 1D pair、3D pair、DNA–RNA、文本交错 | 已生成共现组合、来源注释连接及部分测量回连；不自动把 pair 正文改为实验结论 | L2 证据、L3 卡片、L4 暂定质量分层 |
| Text | Edu、领域网页、PMC 等正文 | 全局精确去重清单已覆盖；文献可同时作为关系证据来源 | L0 来源及 L3 正文，L4 选择 |

小分子 1D×3D 等标签描述“实际卡片里选了什么”；蛋白 A–E 描述“来源允许构造什么”。因此不能把两套字母或分组直接对应成统一质量等级。分组是贯穿 L2–L4 的属性，L4 使用这些属性进行预算与选择，不另加一层。

## 实际读取拓扑（早期静态版）

```mermaid
flowchart LR
  base["D1 有效 train catalog<br/>segment / split / mandatory filter"] --> row["定位原始 document_id / 物理行"]
  row --> exclude{"D2 排除/pure50/隔离命中？"}
  exclude -->|是| skip["跳过；保留原因与血缘"]
  exclude -->|否| repl{"分子/蛋白 replacement 命中？"}
  repl -->|是| overlay["读取 overlay tokens / offsets"]
  repl -->|否| original["读取原始 tokens / offsets"]
  overlay --> resolved["当前可重放的逻辑卡片"]
  original --> resolved
  resolved --> selection["冻结入选行 + 静态曝光清单"]
  selection --> train["D2 loader / packing 已通过读取验收"]
```

统一全模态读取器已按此图验收；具体训练引擎需显式接入冻结的 dataset。不能把目录中全部候选 delta 自动叠加。尤其小分子的“补另一表示”和旧“双表示删减”是不同配方；蛋白 pure25 与 pure50 也是互斥实验档位。

仅按已核对的逻辑变换计算：D1 69,149,518,983 tokens → 精确去重逻辑视图 69,079,029,297 tokens → 叠加小分子定向补全 70,702,074,007 tokens。该数是中间逻辑量；再应用 pure50、1 张隔离和蛋白描述补全后，父 D2 v1 为 68,665,002,214 tokens；再增加本轮 256 张来源测量替换的 22,861 tokens，当时静态准入版为 68,665,025,075 tokens。当时尚未生成四阶段顺序；后续课程发布见本文开头，重复消费另计。

## 证据入口

- [D2 v1 发布验收与实际改写结果](/nas/nas8/users/wzc/code/AI4AI/experiments/plans/20261017T082918Z_d2-usable-release-v1.md)。

- [D1 生产、分组与读取约束](../../../models/v0/cpt-preprocessing.md)、[正文模板](../../../models/v0/cpt-preprocessing.md#正文模板与样例)。
- [全局规范化实体报告](/nas/nas7/AI4AI/experiments/cpt_data/20261016T125804Z_cpt_entity_normalization_v4/global/report.json)。
- [组合与暂定质量报告](/nas/nas7/AI4AI/experiments/cpt_data/20261017T004600Z_d2_combinations_quality_v1/global/report.json)：8,999,910 个共现组合；质量池为暂定代理分层，`stage5_selection_applied=false`。
- [一维来源测量与证据报告](/nas/nas7/AI4AI/experiments/cpt_data/20261017T011000Z_one_d_quality_v1/catalog/report.json)：2,533,719 篇文档回连来源报告测量，其中 1,307,284 篇含提取到的引用；不是独立实验数。
- [蛋白三视图与 pure25/pure50 实验记录](/nas/nas8/users/wzc/code/AI4AI/experiments/plans/20261017T043444Z_d2-protein-view-dedup-description-audit-v1.md)。
- [蛋白来源描述候选汇总](/nas/nas7/AI4AI/experiments/cpt_data/20261017T054402Z_protein_description_expansion_v1/summary.json)：444,798 条家族上下文候选与 21,507 条蛋白注释候选；这是历史候选口径；本次实际改写见交付记录。
- [小分子定向补全版本清单](/nas/nas7/AI4AI/experiments/cpt_data/20261017T062700Z_molecule_1d_completion_v2/catalog/data-version.json)、[补全报告](/nas/nas7/AI4AI/experiments/cpt_data/20261017T062700Z_molecule_1d_completion_v2/catalog/report.json)。

## 早期产物与对象层级的对应

以下为原金字塔文档中的历史产物映射，保留其证据与版本边界。

- 全量文档 hash 和规范化实体目录主要覆盖 L1、L3 的索引。L2 已有 8,999,910 个共现组合、293,669 条 DNA–RNA 来源注释和部分来源测量回连；这些统计口径不能相加为独立实验数，观测身份和上下文连接仍未全覆盖。证据见[组合报告](/nas/nas7/AI4AI/experiments/cpt_data/20261017T004600Z_d2_combinations_quality_v1/global/report.json)和[来源测量报告](/nas/nas7/AI4AI/experiments/cpt_data/20261017T011000Z_one_d_quality_v1/catalog/report.json)。
- 小分子视图分组及定向 1D 补全覆盖 L3 的部分生产，并生成稀疏 token overlay。补全成功 35,133,011 张目标卡片，增加 1,623,044,710 tokens；它不增加新的化学实体。详见[实验记录](/nas/nas8/users/wzc/code/AI4AI/experiments/plans/20261017T062700Z_d2-molecule-1d-completion-v2.md)。
- 蛋白 `pure50` 已进入 L4/L6，排除 6,781,435 张重复单视图；`pure25` 仍是独立候选。583,091 张注释复合卡片已补入来源核验的描述；见 [蛋白改写实验记录](/nas/nas8/users/wzc/code/AI4AI/experiments/plans/20261017T043444Z_d2-protein-view-dedup-description-audit-v1.md)，旧候选总量不等于最终改写量。
- 在该早期静态版记录时，L4 入选行、L5 静态一次曝光与 L6 读取版本已冻结并验收，质量课程和模型对照尚未执行；旧小分子 overlay 自身的 `training_ready=false` 保持不变，由新版本 manifest 组合并验收。

落地时可保持列式关系表：`entities`、`entity_aliases`、`combinations`、`combination_members`、`observations`、`views`、`documents`、`view_groups`、`decisions`、`exposures`、`data_versions`。其中 `views` 与 `documents` 是 L3 内的定义表和物化表，不代表两层金字塔。所有表用 `source_record_id`、规则版本及父对象 ID 追溯；训练入口只读 L6 冻结 manifest，不直接 glob 底层分片。处理顺序遵循[现行 D2 七阶段策略](../../models/v1/cpt-preprocessing.md)：来源校验→精确去重→实体→组合→质量→跨视图压缩→课程与发布。
