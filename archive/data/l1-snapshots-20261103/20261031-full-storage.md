# 2026-10-31 全盘占用与raw覆盖核对

> 后续：Pro5000的root访问已验证，八盘重新枚举完成且读取错误为0；见[两池正本补齐记录](20261031-pro-h100.md)。下文保留原盘点时点的权限限制。

本次从两套存储域的16块NAS根目录枚举，而不是从旧raw清单出发。H100八块全部使用root权限，枚举完成、读取错误0；Pro5000八块已遍历当前账号可读范围，但有235,975条错误，不能称为权限完整盘点。汇总时间：2026-10-31T04:08:46.281308+00:00。

H100扫描时磁盘已用约 **40.19 TB（36.55 TiB）**，不是此前归档的6.75 TiB。后者只是已经完成转换的原始逻辑字节。此前“仅剩1.135 TiB未整理”的结论只适用于旧清单，不能代表全局。

已明确发现漏登的ZINC20-3D展开目录：`/nas/nas3/jiaxianyan/RSI-BioMatrix-unpacked/data/zinc20-3d/`，2,982个文件，约1.31 TiB实际文件块占用；抽查为SDF文件，未被旧处理清单覆盖。另列1,840个H100候选目录，共1.765 TiB文件块占用，包含此ZINC目录。候选包括原始来源、实验/评测输入、展开视图和待核实资源，不能全部解释成可删除的独立原件。仍有用途待核实的大目录，因此候选总量不是全局未整理raw的上限。

## 范围与计量

- 每个NAS在各自存储域只扫描一次；不跟随软链接、不跨不同设备的嵌套挂载，根目录下的隐藏目录同样枚举。H100与Pro5000同名路径互不混算。操作系统根分区不属于本次16块NAS范围。
- 文件逻辑字节逐路径累计；实际块占用按每块NAS的inode去重。硬链接唯一占用记在首次遍历路径，其余路径不重复计空间；不是按文件内容做SHA去重。
- 扫描仅读取目录和stat元数据，没有读取凭据或数据文件内容，没有删除、移动或修改源数据权限。状态与逐文件清单保存在审计目录。
- 活跃文件系统没有冻结快照；不同磁盘完成时间不同，df与逐文件统计可因并行写入、删除、缓存、打开未关闭文件及文件系统开销产生差额，不能把差额直接叫作未发现raw。
- 保护规则取2026-10-30冻结清单；另外发现的lsz目录单独保留，不自动扩入删除范围。Pro5000当前账号的sudo要求密码，因此所有权限错误明示保留；不会把不可读目录记为完整或空目录。

## 逐盘对账

| 存储域 | NAS | df已用TiB | 已枚举实际块TiB | 逻辑TiB（按路径） | 文件数 | 读取错误 |
|---|---:|---:|---:|---:|---:|---:|
| h100-nas | 1 | 4.361 | 4.361 | 4.796 | 1,992,861 | 0 |
| h100-nas | 2 | 5.148 | 5.158 | 5.173 | 2,420,029 | 0 |
| h100-nas | 3 | 4.841 | 4.862 | 5.896 | 5,432,739 | 0 |
| h100-nas | 4 | 4.608 | 4.619 | 5.828 | 2,460,323 | 0 |
| h100-nas | 5 | 2.515 | 2.518 | 2.512 | 829,095 | 0 |
| h100-nas | 6 | 3.636 | 3.614 | 3.616 | 1,589,737 | 0 |
| h100-nas | 7 | 5.332 | 5.337 | 5.592 | 1,313,611 | 0 |
| h100-nas | 8 | 6.111 | 6.110 | 6.243 | 8,625,341 | 0 |
| pro5000-nas | 1 | 3.004 | 3.004 | 3.003 | 278,884 | 1 |
| pro5000-nas | 2 | 3.269 | 3.296 | 3.314 | 7,428,749 | 10 |
| pro5000-nas | 3 | 3.402 | 3.403 | 3.402 | 47,480 | 0 |
| pro5000-nas | 4 | 1.129 | 1.131 | 1.127 | 2,729,878 | 69 |
| pro5000-nas | 5 | 2.657 | 2.664 | 2.652 | 1,658,809 | 0 |
| pro5000-nas | 6 | 1.509 | 1.510 | 1.538 | 98,025 | 0 |
| pro5000-nas | 7 | 3.033 | 3.034 | 3.038 | 335,355 | 0 |
| pro5000-nas | 8 | 3.183 | 3.062 | 3.120 | 9,789,127 | 235,895 |

完整字节数、唯一inode计数、扫描时段和df差额见[逐盘CSV](/nas/nas8/users/wzc/audits/full-storage-20261031/disks.csv)。

## H100空间用途初步归类

以下为文件及链接的唯一块占用，目录自身块开销另计，H100约23.25 GiB。分类依据路径、旧台账和已核对目录，不等于科学内容验收；“用途待核实”保持单列，不能据目录名推断成raw。

| 分类 | 唯一文件块占用TiB |
|---|---:|
| 训练、评测及派生产物 | 8.853 |
| 保护清单内 | 6.615 |
| 用途待核实 | 4.947 |
| 模型和检查点 | 4.706 |
| 整理产物、副本及相关暂存 | 4.086 |
| 其他lsz目录（保留） | 2.116 |
| staging工作副本待核实 | 1.472 |
| 已确认漏登的展开来源 | 1.310 |
| 旧清单内剩余raw | 1.150 |
| 软件环境 | 0.457 |
| 未登记raw候选 | 0.385 |
| 其他缓存和归档 | 0.329 |
| 审计及工作输出 | 0.131 |

NAS4有19,358个旧raw文件与staging路径指向同一inode，涉及约1.101 TiB逻辑字节。这部分不能在raw与staging两边重复算作可释放空间。staging和processed仍需按用途与恢复依赖核实，不因重复路径而删除。

## 新发现的来源及raw候选

下表按实际唯一文件块排序；完整清单包含两池，并保留逻辑大小和条目数。审计目录、已整理副本、软件环境下载目录和lsz目录已从候选展示中排除。父目录含已覆盖子目录时，候选大小只计未覆盖条目，不表示整个父目录都未整理或可删除。

| 存储域 | 路径 | 实际文件块GiB | 条目数 | 判定 |
|---|---|---:|---:|---|
| H100 | `/nas/nas3/jiaxianyan/RSI-BioMatrix-unpacked/data/zinc20-3d` | 1341.79 | 2,982 | EXPANDED_DATA_REVIEW |
| H100 | `/nas/nas6/fin-autoresearch/datasets/minute/raw` | 63.56 | 34 | RAW_NAME_CANDIDATE |
| H100 | `/nas/nas3/jiaxianyan/Scinetics-ADT-v1/data/nablaDFT-v2/raw` | 52.96 | 4 | RAW_NAME_CANDIDATE |
| H100 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/bern2-resources` | 46.50 | 1,064 | EXPANDED_DATA_REVIEW |
| H100 | `/nas/nas8/users/yjx/mirror-node3/shared/yjx-adt-research-v1/molecule-joint-v1/data/nablaDFT-v2/raw` | 36.71 | 1 | RAW_NAME_CANDIDATE |
| H100 | `/nas/nas1/shared/yjx-adt-research-v1/molecule-joint-v1/data/nablaDFT-v2/raw` | 36.71 | 1 | RAW_NAME_CANDIDATE |
| H100 | `/nas/nas3/dongchuxie/downstream_tasks/p_a/bm_inherited_v1/raw` | 34.69 | 21,835 | RAW_NAME_CANDIDATE |
| H100 | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go` | 29.58 | 6 | RAW_NAME_CANDIDATE |
| H100 | `/nas/nas4/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-3d-recovery-20261023` | 25.37 | 284 | EXPANDED_DATA_REVIEW |
| H100 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/bern2/raw` | 22.28 | 1 | RAW_NAME_CANDIDATE |
| H100 | `/nas/nas8/users/xdc/code/Complex/BioMatrix-main/experiments/apct/apct_external_fullscan23/inputs/raw_mmcif` | 13.34 | 13,134 | RAW_NAME_CANDIDATE |
| H100 | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_interpro` | 12.48 | 7 | RAW_NAME_CANDIDATE |
| H100 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw` | 8.73 | 73 | RAW_NAME_CANDIDATE |
| H100 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw` | 6.72 | 270 | RAW_NAME_CANDIDATE |
| H100 | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S08_proteingym` | 6.53 | 43 | RAW_NAME_CANDIDATE |
| H100 | `/nas/nas8/users/xdc/code/Complex/step4_parallel/w1_data/pairwise_v2_diverse3100_run01/raw` | 6.28 | 39,393 | RAW_NAME_CANDIDATE |
| H100 | `/nas/nas8/users/xdc/code/Complex/step4_parallel/w1_data/three_run_retention01/raw` | 5.50 | 93,355 | RAW_NAME_CANDIDATE |
| H100 | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam` | 5.29 | 8 | RAW_NAME_CANDIDATE |
| H100 | `/nas/nas3/jiaxianyan/RSI-BioMatrix-dedup-v1/doi-raw-verification-v1/raw` | 5.16 | 1,589 | RAW_NAME_CANDIDATE |
| H100 | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder` | 4.82 | 2,892 | RAW_NAME_CANDIDATE |

完整[候选CSV](/nas/nas8/users/wzc/audits/full-storage-20261031/raw-candidates.csv)、[目录分类CSV](/nas/nas8/users/wzc/audits/full-storage-20261031/classified-directories.csv)、[用途待核实CSV](/nas/nas8/users/wzc/audits/full-storage-20261031/unclassified.csv)。盘点完成时新候选尚未接入48小时删除队列；随后已启动部分明确漏项，见[补充整理记录](20261031-raw-continuation.md)。

## 仍需确认的大目录

| 路径 | 文件块GiB | 说明 |
|---|---:|---|
| `/nas/nas8/users/cqr/projects/enzymecot_unindexed_20260913` | 532.53 | 命名不足以确定原始/加工/模型用途 |
| `/nas/nas8/users/xdc/code/Complex_Token_ligand_expand` | 479.17 | 命名不足以确定原始/加工/模型用途 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1` | 477.30 | 命名不足以确定原始/加工/模型用途 |
| `/nas/nas6/fin-autoresearch/QuantaAlpha/data/results` | 215.05 | 命名不足以确定原始/加工/模型用途 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-CPT` | 180.94 | 命名不足以确定原始/加工/模型用途 |
| `/nas/nas3/dongchuxie/downstream_tasks/baseline/predictions` | 123.80 | 命名不足以确定原始/加工/模型用途 |
| `/nas/nas3/jiaxianyan/RSI-BioMatrix-dedup-v1/protein-intersections-v1/recovery-v3` | 82.53 | 命名不足以确定原始/加工/模型用途 |
| `/nas/nas3/jiaxianyan/RSI-BioMatrix-molecule-presence-v1/recovery-v2/qc-work` | 69.96 | 命名不足以确定原始/加工/模型用途 |
| `/nas/nas3/jiaxianyan/RSI-BioMatrix-molecule-overlap-v1/qc-work/pgdata` | 69.96 | 命名不足以确定原始/加工/模型用途 |
| `/nas/nas1/jiaxianyan/RSI-BioMatrix-molecule-cpt-15b-v1/qc-work/pgdata` | 69.96 | 命名不足以确定原始/加工/模型用途 |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1` | 69.61 | 命名不足以确定原始/加工/模型用途 |
| `/nas/nas1/shared/yjx-unified-ar-eight-task-v1/repro-adt-fold-v1/data` | 69.58 | 命名不足以确定原始/加工/模型用途 |

## 证据与限制

主审计目录：`/nas/nas8/users/wzc/audits/full-storage-20261031`。各池各NAS包含`status.json`、`directories.csv`、`errors.jsonl`；原生存储域内另有逐文件`files.jsonl.gz`和`hardlinks.jsonl`。Pro5000只复制汇总和错误清单至H100，不搬运原数据。

[汇总JSON](/nas/nas8/users/wzc/audits/full-storage-20261031/summary.json)、[全部扫描错误](/nas/nas8/users/wzc/audits/full-storage-20261031/scan-errors.csv)。H100元数据枚举覆盖已完成，不代表所有未登记目录都已经完成语义分类或迁移。Pro5000权限缺口尚未解除，不能宣称两池全量核对均已无遗漏。
