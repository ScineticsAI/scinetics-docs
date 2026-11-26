# protbench 数据与实验依赖保护清单

**生效依据：用户于2026-10-30提供的“Do not delete or move: protbench training data”清单。H100池n01/n02/n03/n04（旧 node-3/7/12/16）的以下路径及所有后代禁止删除、移动、chmod；后续“删除原始数据，只保留整理数据”的授权明确排除了这些对象。**

这份清单不授予写权限。有疑问先通过用户与lsz核实；本轮未向他人发送消息。大小、训练用途及“正在运行”是来信时点声明，不冒充本轮全量大小/进程核验。Owner是目录归属，所有项目均被声明为训练或实验依赖。

[机器可读规则](../../server/storage/protected-paths.json)记录48项前缀/模式和未决路径，其中仍受保护的有 40 项：P004、P011、P023–P025 已删除，P008–P010 已清除；[全局数据台账](../../archive/data/l1-snapshots-20261103/20261030-data-inventory.md)将规则与已登记数据合并。

匹配时必须包含路径本身、子目录、实际路径及挂载别名；操作一个包含保护项的祖先目录同样被禁止。硬链接别名可能共享inode，尤其chmod不能只看路径。名单之外的对象也不是自动可删除；缺失路径或读权限不足不解除保护。

## 1. 来源与原始工作视图

| 编号 | 路径 | 用途 | 大小（来信约数） | Owner | 说明 |
|---|---|---|---|---|---|
| P001 | `/nas/nas2/lsz/external/foldcomp-afdb-v4-full` | 214.7M AFDB v4 FoldComp；folding-screen-v1训练集、l1/l2 clusters | 约1.1 TB | lsz | 禁止删除、移动、chmod |
| P002 | `/nas/nas2/lsz/external` | MSA/相似性检索数据库，含colabfold-uniref30-2302和colabfold-envdb-202108 | 相关数据库约0.6 TB | lsz | 父根保护；2026-10-30来信报告正在下载，不代表持续实时状态 |
| P003 | `/nas/nas3/jiaxianyan/RSI-BioMatrix-dedup-v1/afdb-cluster-reuse-v1` | AFDB50分配、Foldseek聚类，含raw/7-AFDB50-repId_memId.tsv.gz | 未提供 | jiaxianyan | 禁止删除、移动、chmod |
| P004 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/afdb-v4-full/stream-v1/encoded` | 已删除。原为已编码 AFDB 流（GCP codes） | 37,789,598,941 B，180,096 个文件 | jiaxianyan | 用户解除保护并要求删除（"P004明确可以删"；"我们不需要了,我们有 foldcomp"），2026-11-15T13:38Z 删除；清单 `scratch/protein-desk/p004-deletion/manifest.tsv.gz`。同级 `stream-v1/` 其余文件未动、未受保护 |
| P005 | `/nas/nas7/jiaxianyan/alphafold3/public_databases` | UniRef90、MGnify、BFD、pdb_seqres、mmCIF | 约627 GB | jiaxianyan | 禁止删除、移动、chmod |
| P006 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/wwpdb` | wwPDB mmCIF镜像 | 未提供 | jiaxianyan | 训练读取依赖，禁止作为普通展开副本清理 |
| P007 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/afdb-common/swissprot_cif_v4` | AFDB Swiss-Prot CIF | 未提供 | jiaxianyan | 训练读取依赖，禁止作为普通展开副本清理 |
| P008 | `/nas/nas2/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1` | 已清除。原为恢复的 AFDB proteome tar（含坐标和 pLDDT） | 原登记三盘合计约 3.0 TB | jiaxianyan | 不再受保护：用户 2026-11-15 确认已清掉（"有一些已经清掉了,请你更新一下保护清单"）。从 2026-10-30 06:13Z 起路径即为 ENOENT；2026-11-15 在 n01–n04 复核，三盘均不存在 |
| P009 | `/nas/nas3/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1` | 已清除。原为恢复的 AFDB proteome tar（含坐标和 pLDDT） | 原登记三盘合计约 3.0 TB | jiaxianyan | 不再受保护：用户 2026-11-15 确认已清掉（"有一些已经清掉了,请你更新一下保护清单"）。从 2026-10-30 06:13Z 起路径即为 ENOENT；2026-11-15 在 n01–n04 复核，三盘均不存在 |
| P010 | `/nas/nas4/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1` | 已清除。原为恢复的 AFDB proteome tar（含坐标和 pLDDT） | 原登记三盘合计约 3.0 TB | jiaxianyan | 不再受保护：用户 2026-11-15 确认已清掉（"有一些已经清掉了,请你更新一下保护清单"）。从 2026-10-30 06:13Z 起路径即为 ENOENT；2026-11-15 在 n01–n04 复核，三盘均不存在 |
| P011 | `/nas/nas3/jiaxianyan/RSI-BioMatrix-pdb-encode-v1` | 已删除。原为 PDB 链 GCP 编码片段与 eligible chains（pilot-v1、production-v1） | 18,196,908,535 B，64,860 个文件 | jiaxianyan | 用户解除保护并要求删除（"p011 也可以删了 gcp 相关的都不用了"），2026-11-15T15:24Z 删除；清单 `scratch/protein-desk/p011-deletion/manifest.tsv.gz` |
| P012 | `/nas/nas2/jiaxianyan/RSI-BioMatrix-protein-tokenize-v1` | 蛋白tokenize及selected依赖 | 未提供 | jiaxianyan | 包括cache等子目录，不能仅按名称判断无用 |
| P013 | `/nas/nas7/lsz/external` | Proteina索引、foldcomp-afdb-v4-long-reps、foldcomp-afdb-v4-d21m-missing | 列明来源约75 GB | lsz | 保守保护父根，不能据此认定根下只有这三项 |
| P014 | `/nas/nas4/lsz/external` | AtlasFold teacher、AF2参数、mgnify30-c5-fl（若存在） | 列明来源约3 GB | lsz | 保守保护父根 |

## 2. 编码训练集和历史SFT输入

| 编号 | 路径 | 用途 | 大小（来信约数） | Owner | 说明 |
|---|---|---|---|---|---|
| P015 | `/nas/nas4/lsz/scratch/T11-03-v2` | ADT family epochs v2 ep01..ep15，无过滤 | 未提供 | lsz | 保护整个工作根，包含交付清单 |
| P016 | `/nas/nas4/lsz/scratch/T11-03` | ADT family epochs v1 ep01..ep15，search-A过滤 | 未提供 | lsz | 保护整个工作根，包含交付清单 |
| P017 | `/nas/nas4/lsz/scratch/T11-pdb-handoff` | ADT PDB pools v1，337137 chains及staged coordinates | 未提供 | lsz | 保护整个工作根，包含交付清单 |
| P018 | `/nas/nas4/lsz/scratch/T11-pdb-handoff-v2` | ADT PDB pools v2，477682 chains及staged coordinates | 未提供 | lsz | 保护整个工作根，包含交付清单 |
| P019 | `/nas/nas4/lsz/scratch/T11-phase2` | PB1-PB3、mix_epoch.py、pdb-val和exclude list | 未提供 | lsz | 保护整个工作根，包含交付清单 |
| P020 | `/nas/nas8/users/yjx/repro-adt-fold-v1-stage/data/t11-phase2` | 混合epochs ep09-PB2至ep15-PB3，训练流 | 未提供 | yjx | 禁止删除、移动、chmod |
| P021 | `/nas/nas3/lsz/AI4AI-staging/data_versions/protein_folding` | 数据版本、T10流、T11回执和pinned eval | 未提供 | lsz | 评测子集另标禁止训练 |
| P022 | `/nas/nas3/lsz/AI4AI-staging/data_versions/protein_cpt` | 数据版本、T10流、T11回执和pinned eval | 未提供 | lsz | 评测子集另标禁止训练 |
| P023 | `/nas/nas7/lsz/scratch/protbench/T7-02/out` | 已删除。原为 D21M/长链GCP tokens | 15,585,917,820 B，1,040 个文件 | lsz | 用户要求删除（"删 P023、P024、P025（共 51.7 GB），P039 整个保留"），2026-11-15T15:36Z 删除；清单 `scratch/protein-desk/p023-deletion/manifest.tsv.gz`；`protbench/` 下其他目录未动 |
| P024 | `/nas/nas7/lsz/scratch/protbench/T7-04/out` | 已删除。原为 D21M/长链GCP tokens | 5,932,007 B，9 个文件 | lsz | 用户要求删除（同 P023），2026-11-15T15:36Z 删除；清单 `scratch/protein-desk/p024-deletion/manifest.tsv.gz` |
| P025 | `/nas/nas4/lsz/scratch/T7-08-gcp/store-p16-v2` | 已删除。原为 T8 连续 token store（暂停路线） | 36,088,518,266 B，5 个文件 | lsz | 用户要求删除（同 P023），2026-11-15T15:36Z 删除；清单 `scratch/protein-desk/p025-deletion/manifest.tsv.gz`；`T7-08-gcp/` 下其他文件未动 |
| P026 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/data/cpt-selected-v1` | 来信标作9B CPT corpus；路径位于2B项目根 | 未提供 | yjx | 项目目录名不证明消费模型，沿用来信用途并保留差异 |

## 3. 加工、生成与增强数据

| 编号 | 路径 | 用途 | 大小（来信约数） | Owner | 说明 |
|---|---|---|---|---|---|
| P027 | `/nas/nas4/lsz/scratch/T11-18/pivot` | AtlasFold test-family relatives；97328 folds，82053 pLDDT≥70 | 未提供 | lsz | test-family标识需要单独核split，不自动准入训练 |
| P028 | `/nas/nas2/lsz/scratch/T11-33` | AlphaFold2 relatives folds与MSA | 未提供 | lsz | 禁止删除、移动、chmod |
| P029 | `/nas/nas2/lsz/scratch/T11-39` | AlphaFold2 relatives folds与MSA | 未提供 | lsz | 禁止删除、移动、chmod |
| P030 | `/nas/nas4/lsz/T11-adt-fold/T11-24` | Family views与混合流，其他流有软链引用 | 未提供 | lsz | 禁止删除、移动、chmod |
| P031 | `/nas/nas4/lsz/T11-adt-fold/T11-30` | Family views与混合流，其他流有软链引用 | 未提供 | lsz | 禁止删除、移动、chmod |
| P032 | `/nas/nas4/lsz/T11-adt-fold/T11-32` | Family views与混合流，其他流有软链引用 | 未提供 | lsz | 禁止删除、移动、chmod |
| P033 | `/nas/nas4/lsz/T11-adt-fold/T11-35` | 交付模型及扩展的data、gen*、af2与相关依赖 | 未提供 | lsz | 保护父根，包含run-base/out |
| P034 | `/nas/nas4/lsz/scratch/T11-22/handoff-grpo-hard-v1` | GRPO hard-chain set | 未提供 | lsz | 禁止删除、移动、chmod |

## 4. 模型、检查点及工具依赖

| 编号 | 路径 | 用途 | 大小（来信约数） | Owner | 说明 |
|---|---|---|---|---|---|
| P035 | `/nas/nas4/lsz/T11-adt-fold/T11-35/run-base/out` | 交付模型t11-combined-20261029及扩展 | 未提供 | lsz | 禁止删除、移动、chmod |
| P036 | `/nas/nas4/lsz/T11-adt-fold/migrate-v1` | 工作代码、环境和EMA u094000起点 | 未提供 | lsz | 禁止删除、移动、chmod |
| P037 | `/nas/nas8/users/yjx/repro-adt-fold-v1-stage` | AtlasLM-3B、ADT codec checkpoint-340000、models/out及运行依赖 | 未提供 | yjx | 保守保护父根，也包含训练流 |
| P038 | `/nas/nas7/lsz/scratch/protbench/T7-03/trunk_esmfold_v2` | T7-03离散臂trunk；checkpoint-11706必须永久保留 | 未提供 | lsz | 禁止删除、移动、chmod |
| P039 | `/nas/nas8/users/yjx/archives/RSI-BioMatrix-node16-legacy/models` | GCP-VQVAE Large、ESMFold v1 | 未提供 | yjx | 禁止删除、移动、chmod |
| P040 | `/nas/nas8/users/lsz/envs` | Python环境，含AtlasFold | 未提供 | lsz | 禁止删除、移动、chmod |
| P041 | `/nas/nas8/users/lsz/code` | 项目代码 | 未提供 | lsz | 禁止删除、移动、chmod |
| P042 | `/nas/nas8/users/lsz/models` | 模型权重；本机getent passwd lsz映射~/models | 未提供 | lsz | models家目录映射需在其他节点核验，不默认为wzc的HOME |

## 5. 运行中依赖（来信时点）

| 编号 | 路径 | 用途 | 大小（来信约数） | Owner | 说明 |
|---|---|---|---|---|---|
| P043 | `/nas/nas2/lsz/scratch/protbench/T7-11` | pLDDT≥70池的40%聚类；来信估计还需约2天 | 未提供 | lsz | 运行状态为2026-10-30转述，本轮未查询所有节点进程 |
| P044 | `/nas/nas2/lsz/scratch/T11-41` | 数据库下载工作区 | 未提供 | lsz | 同时保护P002 external下载根 |
| P045 | `/nas/nas4/lsz/T11-adt-fold` | 训练/评测启动根，整树保护 | 未提供 | lsz | 所有子目录均禁止删除、移动、chmod，不受局部清单遗漏影响 |

## 6. 评测集（禁止混入训练）

| 编号 | 路径 | 用途 | 大小（来信约数） | Owner | 说明 |
|---|---|---|---|---|---|
| P046 | `/nas/nas4/lsz/T11-adt-fold/migrate-v1/stage/data/bench-af` | CAMEO22/CASP14/CASP15 references | 未提供 | lsz | 禁止训练；禁止删除、移动、chmod |
| P047 | `/nas/nas3/lsz/AI4AI-staging/data_versions/protein_folding/*t10-03-pinned-eval-v1` | 固定蛋白评测集 | 未提供 | lsz | 禁止训练；模式匹配项及其所有后代受保护 |
| P048 | `/nas/nas3/lsz/AI4AI-staging/data_versions/protein_folding/*t10-cameo-2610.23265-v1` | 固定蛋白评测集 | 未提供 | lsz | 禁止训练；模式匹配项及其所有后代受保护 |

## 待核实边界

**已解除的缺失项**：P008–P010（NAS2/3/4 的 AFDB restore-encoded 根）从 2026-10-30 06:13Z 起即为 ENOENT（[核验回执](/nas/nas8/users/wzc/audits/global-data-inventory-20261030/protected-missing.json)）。2026-11-15 用户确认已清掉，保护随之解除；同日在 n01–n04 复核，仍不存在。

- 本机`getent passwd lsz`给出家目录`/nas/nas8/users/lsz`，因此登记该根下`models`；其他节点未独立核验。
- 来信中的“his data/bench-af/”没有绝对路径，不能猜测其准确位置，也不能把未登记绝对路径当作未受保护。
- 此清单是约束登记，不是已经部署到所有清理工具的系统级拦截器；每次实际执行前仍须校验。
