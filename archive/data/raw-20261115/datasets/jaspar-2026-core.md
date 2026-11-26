# JASPAR 2026 CORE

转录因子结合位点 motif 矩阵和 JASPAR SQL 数据库原始导出。这里记录来源字段与来源表之间的候选引用，不把 motif 或 accession 提升为已经验证的蛋白身份或结合事实。

| 项目 | 当前记录 |
|---|---|
| 范围 | NAS4 `jaspar-2026-core` 下 3 个原始文件：PFM 文本 817,525 B、SQL gzip 2,228,558 B、`CC-BY-4.0.txt` 许可文本 18,657 B；合计 3,064,740 B。许可文本列入 G0，G1解析对象为 PFM 和 SQL。 |
| 位置 | `/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw/jaspar-2026-core` |
| 状态 | G0 三文件 SHA/大小/mtime 已冻结并在执行前重核；规则 G1 与独立全量审计通过：2,633/2,633 PFM 矩阵、375,763/375,763 SQL `INSERT` 行、0隔离。SQL表分母和PFM原始偏移均通过逐记录独立核验。 |
| 关系边界 | 从 SQL `MATRIX_PROTEIN` 表按其 `ID` 与 `MATRIX.ID` 的来源键，并与 PFM `BASE_ID.VERSION` 精确匹配，投影出 2,564 条 motif—蛋白 accession 候选边；另有 262 条空 accession 行、3,715 条非空 accession 行无法匹配当前 CORE PFM 键。候选 accession 未向 UniProt 复核，保留来源表与字面值，不做跨源实体合并。 |
| 许可 | 本地包包含 `CC-BY-4.0.txt`；许可状态仍需按项目实际使用方式审查。G1通过不等于训练准入。 |

全量产物与独立回执：`/nas/nas7/AI4AI/experiments/data/20261023_jaspar_native_g1/full-v2/run0`；G0清单为同实验目录下 `source-manifest.json`。具体分母、审计方法、异常attempt及边界见[实验记录](../../../experiments/records/20261023-jaspar-native-g1.md)。
