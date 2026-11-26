# Scinetics / AI4AI 数据拓扑核验记录（2026-10-14）

这份 2026-10-14 快照回答当时有哪些来源、阶段和任务关系。下方 CSV 是冻结记录；当前状态应看[数据总览](../../training-history/README.md)。

本目录是 2026-10-14 冻结的数据来源与血缘证据，不是当前服务入口。已退役的全盘扫描器和数据前端不再运行；当前状态按核对时间见 [data_lake/pipeline.md](../../d1-stage-status-20261025/20261025-pipeline.md)。

核验日期：2026-10-14（UTC）。目标：训练 Scinetics v1.0 Models，覆盖科学文本、分子、蛋白质、DNA、RNA 及跨实体关系，在可比协议下与 SciReasoner、BioMatrix、LOGOS 比较。本页记录数据资产与血缘，不声明已超过这些模型。

历史快照：[snapshot-2026-10-14](snapshot-2026-10-14/summary.json)。本记录于 2026-10-19 冻结，现归档于 archive/data/v0；当前数据说明见 [数据总览](../../training-history/README.md)。这是跨 AI4AI、scinetics 和团队来源目录的只读索引；数据本体仍在原处。本次仅本地 Git 管理，不推送、不触发飞书同步。

## 从哪里开始

| 问题 | 入口 |
| --- | --- |
| 原始数据在哪里、来自哪个数据库/发布版本 | [来源与路径](SOURCES.md)；[原始 DNA/RNA 文件清单](snapshot-2026-10-14/cpt-raw-sources.csv) |
| 三阶段用了什么、多少数据 | [阶段与统计](STAGES.md) |
| 全部登记的数据资产 | [datasets.csv](snapshot-2026-10-14/datasets.csv)，233 行；不同层级不能直接求和 |
| 分片与派生血缘 | [lineage.csv](snapshot-2026-10-14/lineage.csv)，1,306 条边 |
| CPT 的完整可消费入口 | [CPT 分组](snapshot-2026-10-14/cpt-groups.csv)、[1,167 分片引用](snapshot-2026-10-14/cpt-shards.csv) |
| SFT 的原始 Parquet、编码路径和任务 | [来源池](snapshot-2026-10-14/sft-source-pools.csv)、[1,600 来源分片](snapshot-2026-10-14/sft-source-shards.csv)、[24 个既有核酸任务](snapshot-2026-10-14/sft-inherited-nucleic-tasks.csv) |
| 新增 GUE/BEACON 的原始、训练、评测路径 | [41 个端点](snapshot-2026-10-14/sft2-and-eval-tasks.csv) |
| 其他模态的评测来源复用 | [评测输入血缘](snapshot-2026-10-14/eval-input-lineage.csv) |
| AI4AI 后续研究数据版本 | [75 份 manifest 登记](snapshot-2026-10-14/ai4ai-data-versions.csv) |
| 证据和争议 | [证据哈希](snapshot-2026-10-14/evidence.csv)、[检查结果](snapshot-2026-10-14/verification.json) |

## 数据拓扑

```mermaid
flowchart TD
    R[原始数据库与公开数据快照] --> C[文本 / 分子 / 蛋白 / 跨实体的参考 token 缓存]
    C --> Q[Qwen3.5 兼容转换 cpt-selected-v1]
    N[Ensembl / RNAcentral / Rfam / SILVA / SCREEN / DeepSTARR 等] --> F[DNA/RNA 分片与强制排除过滤]
    Q --> CAT[完整 five-modality catalog]
    F --> CAT
    CAT --> CPT[9B CPT：step21985]
    S[BioMatrix-SFT + MegaScience] --> OLD[既有编码来源池与权重/顺序]
    NT[NT revised / DeepSTARR / MPRA / bpRNA / MRL / OpenVaccine] --> OLD
    CPT --> S1[SFT Stage 1：v5 step87951]
    OLD --> S1
    GB[GUE / BEACON 原始 train] --> GF[heldout 精确排除 + 完整样本长度筛选]
    GF --> NEW[新增 41 端点 / 1361494 行]
    OLD --> REPLAY[分层无放回回放 / 3126584 行]
    NEW --> MIX[固定 mixture-order 与 mixed-physical-rows]
    REPLAY --> MIX
    MIX --> S2[SFT Stage 2：step11688]
    S1 --> S2
    EV[冻结 benchmark 输入 / 任务指标协议] --> EVAL[step11688 专属结果目录]
    S2 --> EVAL
    OLD --> A[AI4AI 后续数据版本与父版本血缘]
    A --> EXP[后续独立实验；不计入 step11688 历史]
```

SFT v5 在 NAS3 的原始回执本次读取超时，图中 v5 身份由 Stage 2 冻结 `original_parent_weights` 和用户提供的链路确认；不得以参考 v2 配方代替 v5 的实际完整消费证据。

## 已确认的关键结论

- 9B CPT 绑定完整 catalog：**69,149,518,983 个 train tokens、190,770,112 个训练文档实例**；完成回执为 step21985。
- 用户图片库存 **69,205,696,868 tokens** 比上述 train 多 **56,177,885**，与 catalog 旧四类语料的 validation 合计完全一致。图片不是 9B 实际训练曝光量。
- Stage 2 为 **4,488,078 行、1,117,538,347 个 input+answer tokens、424,013,743 个监督 tokens**；完成回执与准备、编码、冻结计划相符。
- Stage 2 新数据是 **28 个 GUE DNA 端点 + 13 个 BEACON RNA 端点**。已有 SFT 核酸源是另一套协议，不能当成同一数据集别名。
- 目标评测范围是用户声明的 **123 个指标、100+ 任务**。现有登记文档记载 **127 个任务—指标项、86 个显示任务名**，本次尚未取得最终删减映射。CMP/DMP 的历史训练与评测数据存在，不因当前展示范围排除而删除。

## 范围与可信度

本次读取并计算了 **1,277 份元数据/源码/历史文档的 SHA256**，没有重扫原始语料、样本正文、预测或权重。哈希验证证明本次读取的元数据身份，不替代原始数据完整性、来源许可、去污染或训练可复现性审计。

已覆盖 step11688 的 CPT / SFT / 评测主链、可追溯的原始来源，以及 `/nas/nas7/AI4AI/data_versions/*/*/manifest.json` 与 AI4AI 本地同层级入口的当前登记。不是全 NAS 文件扫描；没有 manifest 的数据、其他团队未登记资产、后续所有实验的实际消费量均不冒充已覆盖。
