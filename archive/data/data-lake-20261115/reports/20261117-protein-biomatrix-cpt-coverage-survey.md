# 蛋白数据相对 BioMatrix CPT 的完备性调查

观察日期：2026-11-17 UTC。类型：调查记录。范围是 BioMatrix 的蛋白 CPT/SFT 能力与本地蛋白数据底座、L3/L4 交付；不启动下载、编码或训练，也不新增去重、split、来源核验、内容校验、哈希扫描或独立对账。

## 结论

2026-11-17补充纠正：原文的“未登记／接口未闭合”不能解释为磁盘缺少数据。已定位 BioMatrix CPT 的 biomatrix-A 至 biomatrix-E 现成多视图，以及 BioMatrix-SFT 原生 L1 `source-2057c99a8d47`；具体来源与构造方式以[蛋白档案](../../../../data_lake/by-modality/protein.md)为准。下表的缺口描述登记或当前训练交付边界，不构成要求重新下载来源的依据；结构预测输出排除在当前任务范围外。

**目前不完备。** 本地已经具备蛋白能力的核心骨架：UniProt Swiss-Prot/TrEMBL、UniRef50、wwPDB，以及 BioLiP、蛋白测量、Proteina 等关联数据均已有 L1 登记；历史 CPT 记录也有约 **3,637 万文档、149.88 亿 train tokens**。但这只能说明“来源和规模基础较强”，不能证明已经覆盖 BioMatrix 的全部蛋白任务。

BioMatrix 的官方蛋白范围同时包含序列、功能注释、结构理解、折叠/逆折叠、序列—结构联合生成、分子—蛋白与蛋白—蛋白交互等方向；其 CPT 使用 UniRef50、PDB、Swiss-Prot/AFDB、TrEMBL 等多类来源，并报告 80 个 SFT 任务、6 类数据。见[BioMatrix论文](https://arxiv.org/html/2606.22138v1)。本地与其**来源家族相近，但不是已证明的同一版本或同等覆盖**。

## 能力级比较

| 能力 | BioMatrix 侧基线 | 本地现状 | 判断 |
|---|---|---|---|
| 蛋白序列 CPT | UniRef50、Swiss-Prot、TrEMBL 等 | 三类核心来源已入 L1；历史蛋白 CPT 约 14.99B tokens | **基础覆盖较强，但未证明与 BioMatrix 等量/同版本** |
| 实验结构 CPT | PDB/mmCIF 及结构视图 | wwPDB 已入 L1，已有结构 B/C 包 | **部分覆盖**；结构文本/坐标进入当前训练接口仍未闭合 |
| 预测结构 CPT | AFDB 及相关结构视图 | AFDB cluster mapping、Swiss-Prot CIF、FoldComp AFDB 仍在保护清单且未登记 | **明显缺口** |
| 功能/注释理解 | GO、EC、关键词、功能、结构域/基序、催化与生理作用等多任务 | DeepFRI EC/GO、DeepLoc、DeepSol、InterPro 等已有包；BioMatrix protein_1d 有 3,009,742 条源样本 | **部分覆盖**；尚无逐任务完整 L4 交付表 |
| 蛋白 3D 理解 | BioMatrix protein_3d 数据卡为 1,272,911 条，含结构理解与生成方向 | 本地仍以旧结构码 staging 为主；SaProt/ADT 当前消费接口未闭合 | **未完备** |
| 折叠/逆折叠/序列—结构生成 | 官方单列为能力方向 | 当前路线明确不把结构生成作为已交付目标 | **缺口** |
| 分子—蛋白/蛋白—蛋白交互 | BioMatrix 同时有 1D/3D interaction；数据卡为 67,369/18,013 条 | BindingDB、STITCH、BioLiP、PDBbind、PPRef、CrossDocked 等来源存在 | **来源部分齐全，任务级 L4 不完备** |
| 设计与序列生成 | 官方包含文本条件设计、序列生成等方向 | 有 protein_1d SFT 和 6,383 条 design staging，但来源绑定/任务路由未闭合 | **部分覆盖** |
| 残基级映射 | 结构/功能任务通常需要 residue/chain 对齐 | SIFTS chain-UniProt 与 idmapping 尚未登记为可用 L1；残基位置缺口仍在 | **缺口** |
| 抗体蛋白数据 | BioMatrix 不是抗体专项全集 | SAbDab/OAS paired 是独立接入线，当前调查未视为已纳入主覆盖 | **未完成** |

## 规模与交付现状

BioMatrix 公开 SFT 数据卡的七个配置及其数据卡规模见本地[覆盖记录](../../../../data_lake/assets.md#l3-按-biomatrix-能力覆盖整理)：protein_1d 3,009,742、protein_3d 1,272,911、interaction_1d 67,369、interaction_3d 18,013。当前 T48 已有四个 protein_1d text-only manifest，每个 200,650 条，合计 **802,600/3,009,742（约 26.7%）**；这不是全部蛋白能力，也不是结构 SFT 的完成证明。见[T48 map](../../../../archive/maps/T48-protein-capability-coverage-20261117/map.md)及[实验产物目录](/nas/nas7/users/wzc/experiments/t48-protein-capability-coverage-20261117)。

本地蛋白 L1 档案已经列出 Swiss-Prot、TrEMBL、UniRef50、wwPDB、BioLiP、protein-epistasis、Proteina training index 七类直接来源；因此“L1 太少”的问题主要是档案呈现和来源分层没有把已登记资产完整展开，不是核心序列来源完全缺失。另一方面，AFDB 三项仍明确是未登记保护来源，不能写成已完成。[蛋白数据档案](../../../../data_lake/by-modality/protein.md)保留了这一区分。

## 最终判断

若验收标准是“有没有蛋白序列和基础功能数据”，答案是：**基本具备**。

若验收标准是“相对 BioMatrix CPT 覆盖所有主要蛋白能力，并有可消费的 L4 条目”，答案是：**不完备，约处于核心序列覆盖已建立、能力交付尚未闭环的阶段**。当前最重要的不是继续扩大已有 UniProt/UniRef50 数量，而是补齐并登记以下能力链：

1. AFDB/FoldComp 预测结构来源的 L1 与结构表示接口；
2. protein_1d 的逐任务/逐监督路由与完整 L4 handoff；
3. protein_3d 的 SaProt/ADT 对照条目；
4. 残基级 SIFTS/UniProt 对齐；
5. interaction_1d/3d、抗体 SAbDab/OAS 的任务级覆盖表。

这些完成后，才能按“能力—来源—输入输出—条数—L4 manifest”逐项宣布完备；不能用 CPT 总 token 或 L1 字节数替代能力验收。
