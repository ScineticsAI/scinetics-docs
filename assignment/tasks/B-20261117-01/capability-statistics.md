# L3 按能力统计与过滤评审输入

整理时间：2026-11-17T04:10:08.260514+00:00。范围：已交接基础台账全部 62 行、近期任务清单全部16项，以及已有生产manifest可展开的任务。不是全库重新扫描；基础统计截至2026-11-13，近期构造回执截至2026-11-17。未登记新增资产与未测token不冒充已知。

## yjx先回答什么

逐能力判断：无需新增过滤 / 建议过滤 / 仅需预算采样 / 信息不足。每项写理由、可用字段、具体规则、可能误删什么、预计保留量（没有依据填未知）。先给结论，再提出必要的最小验证；不要求预先认定全库需要过滤，不要求压到70B，也不要求先做三个预算方案。

交付filter-review.md及filter-decisions.csv即可完成第一阶段；只有建议需要过滤的部分再给规则与实施建议，不启动全库处理或训练。

## 计量边界

- 条目数不是独立实体数；基础/关联CPT、任务SFT、替换项、附加视图及子项不可整表相加。
- 基础已计token项账面约1.2375T，混合估算及重叠，不是精确训练总量。
- T39分子/交互1D共18900448条、2187751651输入tokens、889932686监督tokens。其中未分类9573178条、方向待定45390条，不擅自分配给名称/性质/描述等能力。
- DNA SFT2061943条、592208919输入/35797608监督tokens；RNA863467条。T44规则SFT20000条、2133623输入/509738监督tokens。
- T46构象→MMFF94为17379884条、1043372466输入tokens，不等于3D结构生成能力。
- 本表完整保留既有统计条目，但不声称所有能力已有精确数量。能力级token未在已有回执拆出时填unknown，不按样本比例估分。
- 表中STAGING、结构接口待接和L4编码完成分别列出；未分类也不是低质量结论。

## 按能力与资产展开

机器可读表：capability-statistics.csv。基础包名称表示可支持的领域，不能由其数量推断具体任务覆盖。

### 基础/关联CPT及历史子项

| 能力/包 | 资产或表示 | 条目数 | 输入tokens | 状态 |
|---|---|---:|---:|---|
| 原生文本 A | A | 673544601 | 618431563997 | package |
| PMC-OA 文本子线 | PMC-OA | 159195 | unknown | package |
| 蛋白 B（含T10替换） | protein | 150006383 | 147519553080 | package |
| 化合物 B（含T15替换） | compound | 124637872 | 59932804628 | package |
| 基因/RNA B（合并后） | gene_rna | 38845693 | 16955849639.851234 | package |
| wwPDB 结构 B | structure | 257681 | 3945845288 | package |
| ZINC20 B | zinc | 1884016434 | 295600000000 | package |
| 小分子/数值刻面 T11 | small | 398296 | unknown | package |
| 细胞/实验/run 摘要 | cell | 71974 | 75525251 | package |
| STITCH 化合物替换 | stitch | 68671 | 84157420 | package |
| 结构/复合物/坐标 C 主带 | structure_facets | 62579913 | 31483753553 | package |
| 额外坐标 hash bands C | structure_bands | 103939389 | 59561685137 | package |
| 关系/测量 B+C | relations | 498764 | 3374929014 | package |
| QM 构象 C | qm | 1211861 | 474718346 | package |
| Reactome BioPAX/图扩展 | reactome | 0 | 0 | package |
| 定义 B / 注释 C | definitions | 132942 | unknown | package |
| BioLiP 来源链序列 B候选 | T28-BioLiP | 512082 | unknown | package |
| PDBbind 原文注释 C追加 | T28-PDBbind | 157597 | unknown | package |
| GO taxon C未附着候选 | T29-taxon | 790 | unknown | package |
| GO ECO（既有审计范围） C追加 | T29-ECO | 589513 | unknown | package |
| GO范围外固定64试验 C追加 | T30 | 64 | unknown | package |
| GO固定来源分片试验 C追加 | T33 | 4662 | unknown | package |
| GO 11分片追加 C追加 | T34 | 93190 | unknown | package |
| GO 新11分片追加 C追加 | T38 | 112613 | unknown | package |
| GO 首完整桶104追加 C追加 | T39 | 512423 | unknown | package |
| chebi20 | T24-chebi20 | 33008 | unknown | T24 dataset detail |
| pubmedqa_pqal | T24-pubmedqa_pqal | 3358 | unknown | T24 dataset detail |
| genomicbenchmarks_human_nontata_promoters_v0 | T24-genomicbenchmarks_human_nontata_promoters_v0 | 36131 | unknown | T24 dataset detail |
| matbench_expt_gap | T24-matbench_expt_gap | 4604 | unknown | T24 dataset detail |
| matbench_log_gvrh | T24-matbench_log_gvrh | 10987 | unknown | T24 dataset detail |
| matbench_log_kvrh | T24-matbench_log_kvrh | 10987 | unknown | T24 dataset detail |
| matbench_dielectric | T24-matbench_dielectric | 4764 | unknown | T24 dataset detail |
| matbench_jdft2d | T24-matbench_jdft2d | 636 | unknown | T24 dataset detail |
| matbench_perovskites | T24-matbench_perovskites | 18928 | unknown | T24 dataset detail |
| matbench_glass | T24-matbench_glass | 5680 | unknown | T24 dataset detail |
| matbench_expt_is_metal | T24-matbench_expt_is_metal | 4921 | unknown | T24 dataset detail |
| matbench_phonons | T24-matbench_phonons | 1265 | unknown | T24 dataset detail |
| matbench_mp_gap | T24-matbench_mp_gap | 106113 | unknown | T24 dataset detail |
| matbench_steels | T24-matbench_steels | 312 | unknown | T24 dataset detail |
| matbench_mp_is_metal | T24-matbench_mp_is_metal | 106113 | unknown | T24 dataset detail |
| matbench_mp_e_form | T24-matbench_mp_e_form | 132752 | unknown | T24 dataset detail |
| T43-D-PROMOTER | T43-D-PROMOTER | 27097 | unknown | package |
| T43-D-SPLICE | T43-D-SPLICE | 30000 | unknown | package |
| T43-deepfri_ec_202004 | T43-deepfri_ec_202004 | 15551 | unknown | package |
| T43-deepfri_go_20190618 | T43-deepfri_go_20190618 | 29902 | unknown | package |
| T43-deeploc1_original | T43-deeploc1_original | 11231 | unknown | package |
| T43-BH | T43-BH | 3955 | 430168.25 | package |
| T43-SM | T43-SM | 5760 | 605626.5 | package |
| T43-rmd17_2020 | T43-rmd17_2020 | 10000 | 2002730.25 | package |
| T44-splice_sites_all B | T44-splice_sites_all | 30000 | unknown | package |
| T44-splice_sites_donors B | T44-splice_sites_donors | 30000 | unknown | package |
| T44-pubmedqa_pqaa B | T44-pubmedqa_pqaa | 211269 | unknown | package |
| T44-deepsol B | T44-deepsol | 62478 | unknown | package |
| T44-EC_prior_scope_correction B | T44-EC_prior_scope_correction | 2 | unknown | package |
| T44-sifts C-bound | T44-sifts | 242723 | unknown | package |
| T44-rhea B | T44-rhea | 76020 | 4206430.0 | package |
| T44-chebi B | T44-chebi | 219121 | 68521333.5 | package |
| T44-ipr_go C-unbound | T44-ipr_go | 29991 | 1156003.0 | package |
| T44-ipr_tree C-unbound | T44-ipr_tree | 9677 | 351085.5 | package |
| T44-intact_negative C-unbound | T44-intact_negative | 930 | 1367595.0 | package |
| T44-go_gap B | T44-go_gap | 59 | 17006.25 | package |
| Ensembl97原生DNA分片 B | T45-ensembl97-native-fragments | 54640 | unknown | package |

### 任务SFT细项

| 能力/包 | 资产或表示 | 条目数 | 输入tokens | 状态 |
|---|---|---:|---:|---|
| 蛋白对亲和力 | T39/interaction_1d/protein_pair_affinity | 2421 | unknown | L4编码完成；loader待回执 |
| 分子—蛋白亲和力 | T39/interaction_1d/molecule_protein_affinity | 24334 | unknown | L4编码完成；loader待回执 |
| 蛋白—蛋白相互作用 | T39/interaction_1d/protein_pair_interaction | 40614 | unknown | L4编码完成；loader待回执 |
| 未分类 | T39/molecule_1d_selfies/unclassified | 4786095 | unknown | L4编码完成；loader待回执 |
| 方向待定 | T39/molecule_1d_selfies/unclassified_pending_direction | 22814 | unknown | L4编码完成；loader待回执 |
| 逆合成 | T39/molecule_1d_selfies/retrosynthesis | 112857 | unknown | L4编码完成；loader待回执 |
| 分子问答 | T39/molecule_1d_selfies/molecule_question_answering | 49993 | unknown | L4编码完成；loader待回执 |
| 无条件分子生成 | T39/molecule_1d_selfies/unconditional_molecule_generation | 3197470 | unknown | L4编码完成；loader待回执 |
| 分子优化 | T39/molecule_1d_selfies/molecule_optimization | 1181965 | unknown | L4编码完成；loader待回执 |
| 正向反应 | T39/molecule_1d_selfies/forward_reaction_prediction | 74703 | unknown | L4编码完成；loader待回执 |
| 未分类 | T39/molecule_1d_smiles/unclassified | 4787083 | unknown | L4编码完成；loader待回执 |
| 逆合成 | T39/molecule_1d_smiles/retrosynthesis | 93368 | unknown | L4编码完成；loader待回执 |
| 方向待定 | T39/molecule_1d_smiles/unclassified_pending_direction | 22576 | unknown | L4编码完成；loader待回执 |
| 分子问答 | T39/molecule_1d_smiles/molecule_question_answering | 49993 | unknown | L4编码完成；loader待回执 |
| 无条件分子生成 | T39/molecule_1d_smiles/unconditional_molecule_generation | 3197494 | unknown | L4编码完成；loader待回执 |
| 分子优化 | T39/molecule_1d_smiles/molecule_optimization | 1181965 | unknown | L4编码完成；loader待回执 |
| 正向反应 | T39/molecule_1d_smiles/forward_reaction_prediction | 74703 | unknown | L4编码完成；loader待回执 |
| DNA/promoter | T45/promoter-nt/promoter | 27097 | unknown | L4编码完成 |
| DNA/splice_sites_acceptors | T45/promoter-nt/splice_sites_acceptors | 30000 | unknown | L4编码完成 |
| DNA/splice_sites_all | T45/promoter-nt/splice_sites_all | 30000 | unknown | L4编码完成 |
| DNA/splice_sites_donors | T45/promoter-nt/splice_sites_donors | 30000 | unknown | L4编码完成 |
| DNA/sequence_classification | T45/finedna/sequence_classification | 16396 | unknown | L4编码完成 |
| DNA/EMP/H3 | T45/gue/EMP/H3 | 11971 | unknown | L4编码完成 |
| DNA/EMP/H3K14ac | T45/gue/EMP/H3K14ac | 26438 | unknown | L4编码完成 |
| DNA/EMP/H3K36me3 | T45/gue/EMP/H3K36me3 | 27904 | unknown | L4编码完成 |
| DNA/EMP/H3K4me1 | T45/gue/EMP/H3K4me1 | 25341 | unknown | L4编码完成 |
| DNA/EMP/H3K4me2 | T45/gue/EMP/H3K4me2 | 24545 | unknown | L4编码完成 |
| DNA/EMP/H3K4me3 | T45/gue/EMP/H3K4me3 | 29439 | unknown | L4编码完成 |
| DNA/EMP/H3K79me3 | T45/gue/EMP/H3K79me3 | 23069 | unknown | L4编码完成 |
| DNA/EMP/H3K9ac | T45/gue/EMP/H3K9ac | 22224 | unknown | L4编码完成 |
| DNA/EMP/H4 | T45/gue/EMP/H4 | 11679 | unknown | L4编码完成 |
| DNA/EMP/H4ac | T45/gue/EMP/H4ac | 27275 | unknown | L4编码完成 |
| DNA/mouse/0 | T45/gue/mouse/0 | 6478 | unknown | L4编码完成 |
| DNA/mouse/1 | T45/gue/mouse/1 | 53952 | unknown | L4编码完成 |
| DNA/mouse/2 | T45/gue/mouse/2 | 2620 | unknown | L4编码完成 |
| DNA/mouse/3 | T45/gue/mouse/3 | 1904 | unknown | L4编码完成 |
| DNA/mouse/4 | T45/gue/mouse/4 | 15064 | unknown | L4编码完成 |
| DNA/prom/prom_300_all | T45/gue/prom/prom_300_all | 47356 | unknown | L4编码完成 |
| DNA/prom/prom_300_notata | T45/gue/prom/prom_300_notata | 42452 | unknown | L4编码完成 |
| DNA/prom/prom_300_tata | T45/gue/prom/prom_300_tata | 4904 | unknown | L4编码完成 |
| DNA/prom/prom_core_all | T45/gue/prom/prom_core_all | 47356 | unknown | L4编码完成 |
| DNA/prom/prom_core_notata | T45/gue/prom/prom_core_notata | 42452 | unknown | L4编码完成 |
| DNA/prom/prom_core_tata | T45/gue/prom/prom_core_tata | 4904 | unknown | L4编码完成 |
| DNA/splice/reconstructed | T45/gue/splice/reconstructed | 36496 | unknown | L4编码完成 |
| DNA/tf/0 | T45/gue/tf/0 | 32378 | unknown | L4编码完成 |
| DNA/tf/1 | T45/gue/tf/1 | 30672 | unknown | L4编码完成 |
| DNA/tf/2 | T45/gue/tf/2 | 19000 | unknown | L4编码完成 |
| DNA/tf/3 | T45/gue/tf/3 | 27294 | unknown | L4编码完成 |
| DNA/tf/4 | T45/gue/tf/4 | 19000 | unknown | L4编码完成 |
| DNA/virus/covid | T45/gue/virus/covid | 73335 | unknown | L4编码完成 |
| DNA/NT_H3 | T45/chatnt/NT_H3 | 13468 | unknown | L4编码完成 |
| DNA/NT_H3K14ac | T45/chatnt/NT_H3K14ac | 29743 | unknown | L4编码完成 |
| DNA/NT_H3K36me3 | T45/chatnt/NT_H3K36me3 | 31392 | unknown | L4编码完成 |
| DNA/NT_H3K4me1 | T45/chatnt/NT_H3K4me1 | 28509 | unknown | L4编码完成 |
| DNA/NT_H3K4me2 | T45/chatnt/NT_H3K4me2 | 27614 | unknown | L4编码完成 |
| DNA/NT_H3K4me3 | T45/chatnt/NT_H3K4me3 | 33119 | unknown | L4编码完成 |
| DNA/NT_H3K79me3 | T45/chatnt/NT_H3K79me3 | 25953 | unknown | L4编码完成 |
| DNA/NT_H3K9ac | T45/chatnt/NT_H3K9ac | 25003 | unknown | L4编码完成 |
| DNA/NT_H4 | T45/chatnt/NT_H4 | 13140 | unknown | L4编码完成 |
| DNA/NT_H4ac | T45/chatnt/NT_H4ac | 30685 | unknown | L4编码完成 |
| DNA/NT_enhancers | T45/chatnt/NT_enhancers | 14968 | unknown | L4编码完成 |
| DNA/NT_enhancers_types | T45/chatnt/NT_enhancers_types | 14968 | unknown | L4编码完成 |
| DNA/NT_promoter_all | T45/chatnt/NT_promoter_all | 53276 | unknown | L4编码完成 |
| DNA/NT_promoter_no_tata | T45/chatnt/NT_promoter_no_tata | 47767 | unknown | L4编码完成 |
| DNA/NT_promoter_tata | T45/chatnt/NT_promoter_tata | 5509 | unknown | L4编码完成 |
| DNA/NT_splice_sites_acceptors | T45/chatnt/NT_splice_sites_acceptors | 19961 | unknown | L4编码完成 |
| DNA/NT_splice_sites_all | T45/chatnt/NT_splice_sites_all | 27000 | unknown | L4编码完成 |
| DNA/NT_splice_sites_donors | T45/chatnt/NT_splice_sites_donors | 19775 | unknown | L4编码完成 |
| DNA/human_chromatin_accessibility_HepG2 | T45/chatnt/human_chromatin_accessibility_HepG2 | 74673 | unknown | L4编码完成 |
| DNA/human_dna_methylation_HUES64 | T45/chatnt/human_dna_methylation_HUES64 | 192696 | unknown | L4编码完成 |
| DNA/human_histone_modifications_H3K27ac_K562 | T45/chatnt/human_histone_modifications_H3K27ac_K562 | 124766 | unknown | L4编码完成 |
| DNA/human_histone_modifications_H3K4me1_K562 | T45/chatnt/human_histone_modifications_H3K4me1_K562 | 264094 | unknown | L4编码完成 |
| DNA/human_histone_modifications_H3K4me3_K562 | T45/chatnt/human_histone_modifications_H3K4me3_K562 | 47363 | unknown | L4编码完成 |
| DNA/plant_lncrna_s_bicolor | T45/chatnt/plant_lncrna_s_bicolor | 8654 | unknown | L4编码完成 |
| DNA/plant_pro_seq_m_esculenta | T45/chatnt/plant_pro_seq_m_esculenta | 16852 | unknown | L4编码完成 |
| RNA/R-SSI | T45/R-SSI | 14049 | unknown | 已有L3 |
| RNA/R-SPL | T45/R-SPL | 144628 | unknown | 已有L3 |
| RNA/R-APA | T45/R-APA | 145463 | unknown | 已有L3 |
| RNA/R-NCRNA | T45/R-NCRNA | 5670 | unknown | 已有L3 |
| RNA/R-MODIF | T45/R-MODIF | 304661 | unknown | 已有L3 |
| RNA/R-PRS | T45/R-PRS | 73227 | unknown | 已有L3 |
| RNA/R-CRI-ON | T45/R-CRI-ON | 1453 | unknown | 已有L3 |

### 其余任务资产汇总

| 能力/包 | 资产或表示 | 条目数 | 输入tokens | 状态 |
|---|---|---:|---:|---|
| T36-protein-1d | T36-protein-1d | 3009742 | unknown | STAGING |
| T36-protein-3d | T36-protein-3d | 1272911 | unknown | STAGING_LEGACY_3D |
| T39-molecule-3d | T39-molecule-3d | 390928 | unknown | FIXED_ROW_REFERENCE |
| T39-interaction-3d | T39-interaction-3d | 18013 | unknown | FIXED_ROW_REFERENCE |
| T45-RNA-MRL | T45-RNA-MRL | 76319 | unknown | L3_CANDIDATE_L4_REPORTED |
| T45-RNA-structure | T45-RNA-structure | 81854 | unknown | L3_CANDIDATE |
| T45-RNA-degradation | T45-RNA-degradation | 1920 | unknown | L3_CANDIDATE |
| T45-CRI-Off | T45-CRI-Off | 14223 | unknown | L3_CANDIDATE_L4_REPORTED |
| T44-molecule-rule | T44-molecule-rule | 20000 | unknown | L3_CANDIDATE_L4_ENCODED |
| T43-protein-rule | T43-protein-rule | 51836 | unknown | STAGING_REVIEW_FAIL |
| T46-molecule-3d-MMFF94 | T46-molecule-3d-MMFF94 | 17379884 | unknown | EXISTING_TASK_DELIVERY |

### T44子项（不再加总）

| 能力/包 | 资产或表示 | 条目数 | 输入tokens | 状态 |
|---|---|---:|---:|---|
| 分子名称转换 | T44/分子名称转换 | 3000 | unknown | L4编码完成 |
| 分子性质-AQSOLDB | T44/分子性质-AQSOLDB | 3000 | unknown | L4编码完成 |
| 分子性质-MoleculeNet | T44/分子性质-MoleculeNet | 4000 | unknown | L4编码完成 |
| 反应关系-RHEA | T44/反应关系-RHEA | 3000 | unknown | L4编码完成 |
| 反应-ORD | T44/反应-ORD | 3000 | unknown | L4编码完成 |
| 结合测量-BindingDB | T44/结合测量-BindingDB | 4000 | unknown | L4编码完成 |

## 仍不能量化的覆盖

分子描述/文本条件设计/编辑/约束生成、蛋白细分功能与设计、结构输出等，不能从未分类记录或蛋白config总数推算。细胞/材料/工具等基础台账存在不等于已有对应任务SFT。请将这些列为信息不足或接口待接，不默认过滤掉，也不填零。
