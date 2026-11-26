# 1117-02｜RNA L1/L3 技术输入与验收细节

本附件给出 xux 开始工作的最短技术路径。当前行动范围与协作安排以任务书正本为准；这里的数量是已有回执或 2026-11-17 清单快照，不代表本附件重新扫描或新启动作业。

## 选定 benchmark 与能力分组

本任务暂按 RNA README 当前保留的 11 个 endpoint 执行；如果 DATA/wzc 后续缩小集合，保留未执行项为 `HOLD`，不删掉诊断行。

| endpoint | 阶段 | 指标 | 当前 train/L3 口径 | 原生目标字段（以实际来源为准） |
|---|---|---|---:|---|
| SSP | `structure_prediction` | F1 | 81,854 L3 candidate | sequence、dot-bracket/structure |
| SSI | `structure_prediction` | Pearson r² | 14,049 L3 candidate | sequence、struct、struct_true 或对应原生字段 |
| SPL | `direct_classification` | mean top-k accuracy | 144,628 L3 candidate | sequence、labels |
| APA | `direct_regression` | Pearson r² after logit | 145,463 L3 candidate | seq、proximal_isoform_proportion、library、library_index |
| ncRNA | `direct_classification` | Accuracy | 5,670 L3 candidate | sequence、label |
| Modif | `direct_classification` | mean AUROC across 12 labels | 304,661 L3 candidate | sequence、label |
| MRL | `direct_regression` | Pearson r² | 76,319 L3/L4 reported | sequence/raw sequence/target/metadata |
| VDP | `direct_regression` | MCRMSE | 1,920 L3 candidate | sequence/record fields、five-channel native target |
| PRS | `direct_regression` | mean Pearson r² across ON/OFF/ON_OFF | 73,227 L3 candidate | sequence、ON、OFF、ON_OFF |
| CRI-On | `direct_regression` | Global Spearman | 1,453 L3 candidate | seq、label |
| CRI-Off | `direct_regression` | Global Spearman | 14,223 L3/L4 reported | sgrna、target、label |

评测请求数另见 `benchmark/tasks.csv` 和 RNA README；它们不能替代 train 数。MRL、CRI-Off 已有交付只复用；SSP/SSI 仍属于结构预测；其余九项属于第一阶段直接分类/回归。机制推理和 RNA 生成不在 11 个 endpoint 内，不构造样本。

## 输入路径与观察边界

优先读取下列已有 train-only 输入，文件不存在或字段不足时写 `HOLD`，不以 test 替代：

| 输入 | 用途 | 权限 |
|---|---|---|
| `/nas/nas8/users/wzc/docs/scratch/desk/sft-12h-20261116/official-train-raw/` | SSI、SPL、APA、ncRNA、Modif、PRS、CRI-On 等官方 train-only 原件 | 只读 |
| `/nas/nas8/users/wzc/docs/scratch/desk/sft-12h-20261116/cri-off-source/train-only/train.csv` | CRI-Off 原生 `sgrna,target,label` | 只读 |
| `/nas/nas3/dongchuxie/downstream_tasks/p_a/bm_inherited_v1/data_versions/R02.mrl/p24_20260922T0955Z_8cb7ba143a7e/train.jsonl` | MRL 既有原生 train 参照；不重建已有 L3 | 只读 |
| `/nas/nas6/users/wzc/datasets/l3-t45-rna-rule-sft-20261116-r1-expansion/R01.ss/train/manifest.json` | SSP 既有 L3 candidate 回执 | 只读 |
| `/nas/nas6/users/wzc/datasets/l3-t45-rna-rule-sft-20261116-r1-expansion/R03.degradation/train/manifest.json` | VDP 既有 L3 candidate 回执 | 只读 |
| `/nas/nas6/users/wzc/datasets/l3-t45-rna-official-rule-sft-20261116-r2/delivery-manifest.json` | 七个官方 endpoint 的 L3 candidate 汇总 | 只读 |
| `/nas/nas6/users/wzc/datasets/l3-t45-rna-cri-off-rule-sft-20261116-r1/R-CRI-OFF/train/manifest.json` | CRI-Off 既有 L3 回执；L4 仅作参考 | 只读 |

不重新全库扫描；以这些路径、既有 manifest 和任务书中的数量单位为起点。来源版本、原生 split 或字段不明确时原样登记 `unknown/HOLD`。

## L1 构造合同

只有在对应来源尚无可复用 L1 单元时才新增。新单元建议按 `<output>/l1/<endpoint>/train/` 组织，写完不可变，至少包含：

- `records/part-*.parquet`：一条来源记录一行，保留来源内 ID、原生字段、原值和必要的来源行定位；不隐式去重、不换算单位、不推断跨库身份。
- `index.parquet`：来源记录 ID 到分片和行的定位。
- `manifest.json`：来源 URI/仓库 revision、`split=train`、原始文件清单、整文件 sha256、记录数、输出文件清单和构造版本。
- `verification.json`：记录数与冻结来源分母相等、整文件 sha256 与 manifest 一致的结果；失败项留在分母并写原因。
- `source.json` 或等价来源元信息：来源名称、版本/时点、许可证/使用边界（若输入已有）。

沿用放宽 L1 标准：记录数守恒和整文件 SHA 与 manifest 一致即可读取；catalog 登记、专用 reader、随机回读不作前置。L1 是原生来源底座，不把规则文本、模型改写或 benchmark test 混入。

## L3 构造合同

L3 以 L1 原生记录为输入；原生字段足够时不强造 L2。每条新增任务记录至少保留：`logical_id`、`source_l1_unit`、`source_l1_row` 或 `source_record_id`、`task_id/benchmark_task_id`、`modality=rna`、`stage`、`native_split` 原值、`native_input`、`native_target`、`target_origin`、`construction_method`、`recipe_id/recipe_version`、`rewrite_status` 和 `status`。

若当前 L3 接收格式需要 `messages`，规则只把 `native_input` 和 `native_target` 表达为指令/回答，不添加科学结论；原值另存为 native 字段。每个 L3 输出附 `manifest.json`，记录输入 L1 manifest、输出文件、行数、文件 SHA、recipe 版本和状态。`logical_id` 必须能逐条回到 L1 记录；同一来源的不同任务视图分别计数，但不把它们相加成新的独立 RNA 实体。

建议元数据取值：原生标签用 `target_origin=native_label`；确定性规则渲染用 `construction_method=rule_template`；本轮不做模型改写时用 `rewrite_status=not_requested`；未满足输入或字段条件用 `status=HOLD`，已有但尚未接收的候选用 `status=CANDIDATE`。

## 能力缺口与优先级

1. **P0：L1 底座和 L3 条目规范化**。先处理七个已有官方 train/L3 candidate endpoint，再处理 SSP/VDP；目标是把“已有 candidate”变成可回源、可重放、状态明确的 L1/L3 交付。
2. **P1：MRL/CRI-Off 复用关系**。只补现有原生来源与 L1/L3 的路径、版本和状态说明，不重建已有条目，不重新编码。
3. **P2：阶段 2 RNA 机制/证据推理**。缺问题、证据、答案和评分契约，当前只写 HOLD/next ticket。
4. **P2：RNA 生成**。缺 paired prompt/target、协议和约束评估，当前只写 HOLD/next ticket。

## 通过与反例

通过：APA train-only 原件成为一个 L1 单元，manifest/verification 的记录数和整文件 SHA 可核对；L3 记录保留 `seq`、`proximal_isoform_proportion`、`library`、`library_index`，标为 direct regression，并能定位回 L1 行。

反例：用 APA 的 49,755 个 benchmark 请求代替 train 分母；用 test 标签补 L3；把 SSP/SSI 的结构目标写成 reasoning；只生成 `records.jsonl` 却没有 L1 来源定位和 manifest；把 VDP 五通道乘五报告为独立记录。
