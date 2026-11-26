> 2026-11-03/10-31 快照，现状见 [datasets.md](../../../../../data_lake/01-source-records/datasets.md)。

# 受保护数据盘点

路径检查时间：2026-10-31T18:39:58.674204+00:00。本轮仅整理目录元数据和文档，没有转换、删除、移动原件或修改权限。lsz 原件全部保留；同时列出原保护清单中其他所有者的实验依赖。

大小来自 2026-10-31 已有 H100 全盘扫描，各盘精确完成时间见 CSV。当前检查只确认路径可见性，并对每目录最多 200 个直属条目采样后缀；不是重新全量测量或内容完整性验收。逻辑大小包含后代和可能的硬链接别名，不等于物理占用或可释放空间。父子行不能相加。

原格式继续使用；本页的“已盘点”不表示已转换为 Parquet/ZSTD，也不表示训练用途已经核实。用途文本仅转录[保护清单](../../../../../server/storage/protected-data.md)，无明确依据的条目保留“待确认”。

## lsz 目录总览

| 路径 | 快照逻辑 GiB | 文件路径数 | 当前路径状态 |
|---|---:|---:|---|
| `/nas/nas2/lsz` | 2971.516 | 173,099 | PRESENT |
| `/nas/nas3/lsz` | 1928.619 | 68,425 | PRESENT |
| `/nas/nas4/lsz` | 1637.163 | 1,073,154 | PRESENT |
| `/nas/nas5/lsz` | 484.021 | 8,157 | PRESENT |
| `/nas/nas6/lsz` | 0.000 | 0 | PRESENT |
| `/nas/nas7/lsz` | 440.515 | 40,449 | PRESENT |
| `/nas/nas8/users/lsz` | 39.837 | 361,059 | PRESENT |

## 原保护清单逐项核对

下表存在父子重叠，仅逐项展示，禁止求和。通配规则标为 PATTERN_NOT_EXPANDED，尚未展开核验；缺失路径跳过，不解除保护；未获精确目录大小的条目标为未知。

| ID | 用途（清单声明） | 路径 | 快照逻辑 GiB | 当前状态 |
|---|---|---|---:|---|
| P001 | 214.7M AFDB v4 FoldComp；folding-screen-v1训练集、l1/l2 clusters | `/nas/nas2/lsz/external/foldcomp-afdb-v4-full` | 1077.640 | PRESENT |
| P002 | MSA/相似性检索数据库，含colabfold-uniref30-2302和colabfold-envdb-202108 | `/nas/nas2/lsz/external` | 1928.988 | PRESENT |
| P003 | AFDB50分配、Foldseek聚类，含raw/7-AFDB50-repId_memId.tsv.gz | `/nas/nas3/jiaxianyan/RSI-BioMatrix-dedup-v1/afdb-cluster-reuse-v1` | 15.206 | PRESENT |
| P004 | 已编码AFDB流，来信登记37.9M记录/GCP codes | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/afdb-v4-full/stream-v1/encoded` | 35.194 | PRESENT |
| P005 | UniRef90、MGnify、BFD、pdb_seqres、mmCIF | `/nas/nas7/jiaxianyan/alphafold3/public_databases` | 626.254 | PRESENT |
| P006 | wwPDB mmCIF镜像 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/wwpdb` | 361.747 | PRESENT |
| P007 | AFDB Swiss-Prot CIF | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/afdb-common/swissprot_cif_v4` | 165.363 | PRESENT |
| P008 | 恢复AFDB proteome tar，含坐标和pLDDT | `/nas/nas2/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1` | 未知 | NOT_FOUND |
| P009 | 恢复AFDB proteome tar，含坐标和pLDDT | `/nas/nas3/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1` | 未知 | NOT_FOUND |
| P010 | 恢复AFDB proteome tar，含坐标和pLDDT | `/nas/nas4/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1` | 未知 | NOT_FOUND |
| P011 | PDB编码片段与eligible chains | `/nas/nas3/jiaxianyan/RSI-BioMatrix-pdb-encode-v1` | 16.885 | PRESENT |
| P012 | 蛋白tokenize及selected依赖 | `/nas/nas2/jiaxianyan/RSI-BioMatrix-protein-tokenize-v1` | 387.325 | PRESENT |
| P013 | Proteina索引、foldcomp-afdb-v4-long-reps、foldcomp-afdb-v4-d21m-missing | `/nas/nas7/lsz/external` | 77.773 | PRESENT |
| P014 | AtlasFold teacher、AF2参数、mgnify30-c5-fl（若存在） | `/nas/nas4/lsz/external` | 11.734 | PRESENT |
| P015 | ADT family epochs v2 ep01..ep15，无过滤 | `/nas/nas4/lsz/scratch/T11-03-v2` | 138.809 | PRESENT |
| P016 | ADT family epochs v1 ep01..ep15，search-A过滤 | `/nas/nas4/lsz/scratch/T11-03` | 150.671 | PRESENT |
| P017 | ADT PDB pools v1，337137 chains及staged coordinates | `/nas/nas4/lsz/scratch/T11-pdb-handoff` | 72.860 | PRESENT |
| P018 | ADT PDB pools v2，477682 chains及staged coordinates | `/nas/nas4/lsz/scratch/T11-pdb-handoff-v2` | 28.213 | PRESENT |
| P019 | PB1-PB3、mix_epoch.py、pdb-val和exclude list | `/nas/nas4/lsz/scratch/T11-phase2` | 13.797 | PRESENT |
| P020 | 混合epochs ep09-PB2至ep15-PB3，训练流 | `/nas/nas8/users/yjx/repro-adt-fold-v1-stage/data/t11-phase2` | 93.222 | PRESENT |
| P021 | 数据版本、T10流、T11回执和pinned eval | `/nas/nas3/lsz/AI4AI-staging/data_versions/protein_folding` | 8.754 | PRESENT |
| P022 | 数据版本、T10流、T11回执和pinned eval | `/nas/nas3/lsz/AI4AI-staging/data_versions/protein_cpt` | 1823.992 | PRESENT |
| P023 | D21M/长链GCP tokens | `/nas/nas7/lsz/scratch/protbench/T7-02/out` | 14.515 | PRESENT |
| P024 | D21M/长链GCP tokens | `/nas/nas7/lsz/scratch/protbench/T7-04/out` | 0.006 | PRESENT |
| P025 | T8连续token store，暂停路线 | `/nas/nas4/lsz/scratch/T7-08-gcp/store-p16-v2` | 33.610 | PRESENT |
| P026 | 来信标作9B CPT corpus；路径位于2B项目根 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/data/cpt-selected-v1` | 205.457 | PRESENT |
| P027 | AtlasFold test-family relatives；97328 folds，82053 pLDDT≥70 | `/nas/nas4/lsz/scratch/T11-18/pivot` | 86.593 | PRESENT |
| P028 | AlphaFold2 relatives folds与MSA | `/nas/nas2/lsz/scratch/T11-33` | 0.655 | PRESENT |
| P029 | AlphaFold2 relatives folds与MSA | `/nas/nas2/lsz/scratch/T11-39` | 44.647 | PRESENT |
| P030 | Family views与混合流，其他流有软链引用 | `/nas/nas4/lsz/T11-adt-fold/T11-24` | 6.272 | PRESENT |
| P031 | Family views与混合流，其他流有软链引用 | `/nas/nas4/lsz/T11-adt-fold/T11-30` | 8.390 | PRESENT |
| P032 | Family views与混合流，其他流有软链引用 | `/nas/nas4/lsz/T11-adt-fold/T11-32` | 12.662 | PRESENT |
| P033 | 交付模型及扩展的data、gen*、af2与相关依赖 | `/nas/nas4/lsz/T11-adt-fold/T11-35` | 255.556 | PRESENT |
| P034 | GRPO hard-chain set | `/nas/nas4/lsz/scratch/T11-22/handoff-grpo-hard-v1` | 0.328 | PRESENT |
| P035 | 交付模型t11-combined-20261029及扩展 | `/nas/nas4/lsz/T11-adt-fold/T11-35/run-base/out` | 110.905 | PRESENT |
| P036 | 工作代码、环境和EMA u094000起点 | `/nas/nas4/lsz/T11-adt-fold/migrate-v1` | 231.220 | PRESENT |
| P037 | AtlasLM-3B、ADT codec checkpoint-340000、models/out及运行依赖 | `/nas/nas8/users/yjx/repro-adt-fold-v1-stage` | 725.631 | PRESENT |
| P038 | T7-03离散臂trunk；checkpoint-11706必须永久保留 | `/nas/nas7/lsz/scratch/protbench/T7-03/trunk_esmfold_v2` | 47.329 | PRESENT |
| P039 | GCP-VQVAE Large、ESMFold v1 | `/nas/nas8/users/yjx/archives/RSI-BioMatrix-node16-legacy/models` | 50.130 | PRESENT |
| P040 | Python环境，含AtlasFold | `/nas/nas8/users/lsz/envs` | 7.225 | PRESENT |
| P041 | 项目代码 | `/nas/nas8/users/lsz/code` | 2.800 | PRESENT |
| P042 | 模型权重；本机getent passwd lsz映射~/models | `/nas/nas8/users/lsz/models` | 0.801 | PRESENT |
| P043 | pLDDT≥70池的40%聚类；来信估计还需约2天 | `/nas/nas2/lsz/scratch/protbench/T7-11` | 150.926 | PRESENT |
| P044 | 数据库下载工作区 | `/nas/nas2/lsz/scratch/T11-41` | 21.809 | PRESENT |
| P045 | 训练/评测启动根，整树保护 | `/nas/nas4/lsz/T11-adt-fold` | 597.255 | PRESENT |
| P046 | CAMEO22/CASP14/CASP15 references | `/nas/nas4/lsz/T11-adt-fold/migrate-v1/stage/data/bench-af` | 0.099 | PRESENT |
| P047 | 固定蛋白评测集 | `/nas/nas3/lsz/AI4AI-staging/data_versions/protein_folding/*t10-03-pinned-eval-v1` | 未知 | PATTERN_NOT_EXPANDED |
| P048 | 固定蛋白评测集 | `/nas/nas3/lsz/AI4AI-staging/data_versions/protein_folding/*t10-cameo-2610.23265-v1` | 未知 | PATTERN_NOT_EXPANDED |

## 明细与尚未完成的核对

[完整目录表](protected-inventory.csv)含 257 行：lsz 根目录、其下两层目录和全部 48 条保护规则，列出精确逻辑字节数、采样后缀、路径状态、快照时间与保护标记。覆盖的是已知 NAS 路径，不声称覆盖节点本地盘或其他未知别名。

- 用途待确认目录仍需核对生产脚本、训练消费者与负责人记录，不能依据 scratch/cache 等名字判断无用。
- 直属后缀样本不是格式验收；大型混合目录尚未逐文件解析、哈希或验证恢复。
- 运行中的训练及下载会改变大小，本轮未冻结这些数据。
- 本轮没有产生新的压缩产物，新增转换文件数和原件删除数均为 0。

大小证据：`/nas/nas8/users/wzc/audits/full-storage-20261031/h100-nas/nas1..nas8/directories.csv` 和相邻 `status.json`；保护依据：[机器可读规则](../../../../../server/storage/protected-paths.json)。
