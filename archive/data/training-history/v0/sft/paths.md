# SFT 路径索引

这里查历史 SFT 来源行、冻结编码和任务分片。路径是位置记录，不代表所有内容都被同一个模型阶段读取。

整理日期：2026-10-19。来源为同事 data-wrangle 的位置台账；经用途筛选后纳入。实际数据保持原位。

按 SFT 用途登记公开源行、冻结编码与明确的数据分片，源行即使尚未编码也归本目录。排除 checkpoint、训练日志、实验工作根，以及没有固定轮次/读取契约的旧采样工作区。

具体版本、模板、监督口径与消费统计见 [SFT 总览](README.md) 和 [处理流程](../../../../../models/v0/sft-preprocessing.md)。本表不是混合训练配方，历史 1.7B、2B、9B 数据不可仅凭目录名互换。

本表共 **9 个路径条目**，不是独立数据集数量。来源编号对应原台账；完整阅读版本、哈希和排除原因见 [导入记录](../../../README.md#2026-10-19-同事数据索引整合)。

状态中“来源可读”来自原台账，本次仅核对目标存在性并有限查看目录；未重新验收全量、权限覆盖、校验和或可训练性。PARTIAL/BLOCKED 保留，不计为全量可用。

## 2B 冻结编码

| 来源编号 / 数据 | 数据路径与范围 | 状态与说明 |
|---|---|---|
| #9 · SFT adaptation frozen | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/data/sft-adaptation-v1-frozen`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。沿用来源登记；未重新全量验收。 |
| #10 · SFT DNA/RNA v4 frozen | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/data/sft-dnarna-v4-frozen`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。沿用来源登记；未重新全量验收。 |

## 9B 数据

| 来源编号 / 数据 | 数据路径与范围 | 状态与说明 |
|---|---|---|
| #16 · task-balanced-shuffle | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-task-balanced-v2/task-balanced-shuffle.arrow`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。258M/33772974 行（文件链） |
| #16 · GUE-beacon continuation encode | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/gue-beacon-continuation-encode-v1/shards`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。仅 shards/；验收与行顺序依赖父目录 acceptance.json、mixed-physical-rows.npy，不能直接 glob 后开训。 |
| #16 · QM9/QM40/Alchemy full-3ep train | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-qm9-qm40-alchemy-full-3ep-v1/data/train.arrow`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。2.7G（文件链） |
| #16 · PDBbind 2020 dual-init-5ep | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-pdbbind2020-dual-init-5ep-v1/train-dataset/data-00000-of-00001.arrow`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。283M（文件链；另有 4 个 sft-pdbbind2020-* 运行目录） |

## 历史 1.7B 冻结编码

| 来源编号 / 数据 | 数据路径与范围 | 状态与说明 |
|---|---|---|
| #11 · unified-sft-1.7B v1 frozen | `/nas/nas8/users/yjx/code/RSI-BioMatrix-CPT/data/unified-sft-1p7b-v1-frozen`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。历史 1.7B 模型线，来源树 qwen35-1p7b 命名不作架构证明；tokenizer/模板不能与 Qwen3.5 自动互换。 |

## 公开 SFT 源行

| 来源编号 / 数据 | 数据路径与范围 | 状态与说明 |
|---|---|---|
| #12 · BioMatrix SFT public v1 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-CPT/data/biomatrix-sft-public-v1`<br>molecule_1d_smiles、molecule_1d_selfies、interaction_3d、interaction_1d、protein_3d、molecule_3d、protein_1d。 | 来源可读；本次路径存在。SFT 上游源行；即使原台账 layer=raw，也归 SFT。限七个模态子集，排除 .cache。 |
| #12 · MegaScience public v1 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-CPT/data/megascience-public-v1/data`<br>仅数据文件和对应 manifest；缓存、临时文件不计入数据。 | 来源可读；本次路径存在。SFT 上游源行；即使原台账 layer=raw，也归 SFT。仅 data/，不含下载缓存。 |
