# 训练阶段、数据任务与统计口径

这里保留 2026-10-14 各阶段的冻结统计。计数是当时的库存口径，不应直接解释为模型已经消费的样本。

核验：2026-10-14 UTC。所有数字注明所属版本，不用计划、缓存容量或其他模型的旧训练记录代替实际消费回执。

## 模型链路

| 阶段 | 输入与目标 | 数据入口 | 模型/完成证据 |
| --- | --- | --- | --- |
| 五模态 CPT / Mid-Training | 科学模态基础能力；跨实体作为独立语料组登记 | Q2 完整 five-modality catalog；9B binding 绑定其 SHA256 | `$Q9/experiments/cpt-five-modality-fa3-v1`；`$Q9/control/sft-five-modality-v1/cpt-completion-acceptance.json` 确认 step21985、epoch1 |
| SFT Stage 1 | 既有多模态下游格式和能力对齐；已经包含一套 DNA/RNA 任务 | 既有 BioMatrix/MegaScience 编码源 + D01/D03/D04/R01/R02/R03；权重与顺序另由冻结配方指定 | `$S5/experiments/sft-token-budget-v5/checkpoint-87951`；Stage 2 `run-plan.json/original_parent_weights` 固定此路径；本次 v5 原完成回执读取超时 |
| SFT Stage 2 | 新 GUE/BEACON 任务适配 + 旧任务保留 | `$MIX/dataset-manifest.json` → source catalog、new-data manifest、mixture-order、编码物理行索引 | `$Q9/experiments/sft-gue-beacon-continuation-v2/checkpoint-11688`；对应 `completion-v1/acceptance.json` ready=true |

路径前缀见 [来源说明](SOURCES.md)。Stage 2 不是第一次加入所有 DNA/RNA 数据；它新增的是 GUE/BEACON 范围及其明文序列/JSON 输出协议。v1→v2 的续训过程中从 step500 恢复，完成回执包含 prefix+suffix 总消费，不可只加 v2 后半段的每 rank 数字。

## CPT：完整 catalog 的有效 train 统计

| 语料组 | 文档实例 | train tokens |
| --- | ---: | ---: |
| 文本 | 7,333,264 | 15,100,116,943 |
| 蛋白质 | 36,370,117 | 14,988,417,725 |
| 分子 | 113,359,664 | 14,957,776,699 |
| 跨实体（旧四类语料中的 Cross） | 11,503,183 | 8,961,811,438 |
| DNA | 2,874,227 | 3,699,231,435 |
| RNA | 19,035,988 | 10,942,165,755 |
| DNA–RNA 配对 | 293,669 | 499,998,988 |
| **合计** | **190,770,112** | **69,149,518,983** |

跨实体合并 DNA–RNA 后为 **9,461,810,426 train tokens**。DNA–RNA 不能再作为额外增量重复加到总量。

统计来自 catalog 的 `tokens_by_group_split` / `documents_by_group_split`，过滤按 effective counts。文档是训练实例；蛋白多视图、分子多表示和跨实体配对不等于独立生物实体数。完整 split 明细见 [cpt-groups.csv](snapshot-2026-10-14/cpt-groups.csv)。

9B `binding.json` 已核对 catalog SHA256：

```text
79a044134f2a96e6a32cfebc0a5466354daa9db78b2637f41b535ea522316ec4
```

完成回执确认一个 corpus epoch，但本次没有重算逐步 padding / packing / 最后块 / 重启重复曝光；69.1495B 应称“绑定的有效训练语料量”，而不是重新审计过的优化器实际 token 总量。

### 与用户图片的对账

| 口径 | tokens |
| --- | ---: |
| 图片：2026-09-23 编码库存 | 69,205,696,868 |
| 图片：已有类别归属 | 69,120,239,971 |
| 图片：未分配历史差额 | 85,456,897 |
| catalog：有效 train | 69,149,518,983 |
| catalog：旧语料 validation | 56,177,885 |
| catalog：DNA validation + test | 15,205,362 |
| catalog：全部可用 split | 69,220,902,230 |

已验证两个等式：

```text
69,205,696,868 − 69,149,518,983 = 56,177,885
69,220,902,230 − 69,205,696,868 = 15,205,362
```

图片总量在数值上对应旧语料全部 split + DNA/RNA/Cross 有效 train；不能把每个饼图标称15B原封不动贴到当前 train 分组上。不同 tokenizer 转换、完整文档预算边界和 holdout 口径必须保留。图片分子1D/3D/描述的6.5B/3.5B/5B是校准目标，外圈来源标签不是来源比例。

## SFT Stage 1：来源池与参考配方分开

| 层次 | 行数/统计 | 证据与含义 |
| --- | ---: | --- |
| 原始 BioMatrix-SFT + MegaScience | 24,845,272 | 历史来源手册的 Parquet 行数 |
| 删除270条空输出后的旧编码池 | 24,845,002 | 当前 source-catalog 的 old_rows |
| 核酸编码池 | 1,012,419 | 24个来源任务，其中R03分多个监督通道 |
| 合并无权重来源池 | 25,857,421 | 1,600个source entries；不是本次训练曝光量 |
| 既有 v2 参考训练配方 | 33,772,974 | old_train 32,585,472 + 核酸采样1,187,502；包含加权曝光 |
| 参考 validation | 123,163 | 不能计入训练 |
| 参考配方 input+answer tokens | 8,068,853,756 | 旧池7,381,646,841 + 核酸687,206,915 |

参考配方证据为 `$Q9/control/sft-task-balanced-v2/data-acceptance.json`，被 Stage 2 回放计划用于来源/权重参考。**尚未通过本轮读取 v5 完成回执证明该数字就是 v5 全部实际消费量**；不能将这里的 tokens 或1轮说明追溯覆盖 v5 的 token-budget / 恢复链。

待核对正本：`$S5/control/sft-token-budget-v5/` 的冻结配置、顺序、packing及完成回执。当前读取超时已记录，未尝试重跑或重建训练。

## SFT Stage 2：选择量与实际消费一致

| 组成 | 行数 | input+answer tokens | supervised tokens |
| --- | ---: | ---: | ---: |
| GUE 新数据：28端点 | 542,127 | 115,458,261 | 1,626,381 |
| BEACON 新数据：13端点 | 819,367 | 257,054,521 | 140,201,340 |
| 新数据合计 | 1,361,494 | 372,512,782 | 141,827,721 |
| 旧数据回放 | 3,126,584 | 745,025,565 | 282,186,022 |
| **总计** | **4,488,078** | **1,117,538,347** | **424,013,743** |

旧:新比例按 input+answer token 为2:1（旧数据多1 token）；不是按行数2:1。新数据完整1遍，旧回放池内无重复 source row，但不代表生物实体去重或新旧池互斥。

| 旧回放类别 | 行数 | input+answer tokens | supervised tokens |
| --- | ---: | ---: | ---: |
| protein_and_interactions | 579,605 | 314,034,466 | 88,942,928 |
| text | 106,704 | 81,441,570 | 71,438,983 |
| molecule | 2,336,206 | 288,445,335 | 118,625,204 |
| DNA | 89,138 | 55,520,278 | 856,405 |
| RNA | 14,931 | 5,583,916 | 2,322,502 |

采样覆盖1,440个非空指令/通道组，排除192个已知隔离行，validation选入0行。这1,440个组不是1,440项独立科学任务。新数据对 GUE/BEACON 非train split并集做规范化精确序列匹配排除，未重新证明历史 CPT/SFT 无污染或无同源重叠。

关键消费关系：

```text
source-catalog.json + replay-source-rows.npy
                      ↘
                       mixture-order.npy → mixed-physical-rows.npy → train
                      ↗
new-data-manifest.json → 新 Arrow shards
```

`dataset-manifest.json` 保留准备阶段的 `training_ready:false`；编码 acceptance 和最终 completion 是更晚阶段证据。不得用早期字段否定已完成训练，也不得改写旧元数据。本次检查最终 `consumption[0].global_combined_counts` 与准备统计完全相同；该字段是全局计数，不能再乘24。

## 评测拓扑与123指标目标

GUE/BEACON 冻结清单包含 **177,639 个 source cases、192,533 个 inference requests**；矩阵逐行请求会使请求数大于样本数。其他模态由14个推理family及后续专项评分覆盖，family数也不是任务数。

展示登记：用户目标123指标；现有项目表登记127个任务—指标项、86个显示任务名。已导出 [展示表](snapshot-2026-10-14/benchmark-display-registry.csv)，保留原指标字符串，不自行填入 CLEAN New Recall，也不将历史 CMP/DMP 恢复到精简目标。

当前缺口是“最终保留/排除 → 运行task_id → 数据split → metric → 聚合方式”的逐项映射。DNA显示分组可能对应多个GUE端点，蛋白任务可能有多个指标，SMILES/SELFIES只是表示变体，不能仅按CSV行数声称100+任务已全部接通。

VDP在这份冻结评测中仅有629条公开test序列，本地科学真值缺失，分数应保持blocked/null。GUE/BEACON采用冻结生成式train-exemplar协议，不等同官方逐任务监督模型复现；与SciReasoner、BioMatrix、LOGOS比较前须对齐模型版本、split、输入表示、few-shot、训练暴露和评分/聚合版本。
