# JASPAR 2026 CORE 原生 G1 与独立全量审计

**状态：通过（原生字段定位与来源键候选边）。**本轮仅处理 NAS4 `raw/jaspar-2026-core` 真实原件；不从 D0 或派生训练数据回推。G1 记录源文件中的 PFM 矩阵与 SQL `INSERT` 原生行，并以 SQL 来源键构造 motif—蛋白 accession 候选边。未调用 LLM/API/GPU，不对 accession 做 UniProt 验证，不作实体合并或训练准入判断。

## 冻结范围与已有回执

本轮 G0 清单位于 `/nas/nas7/AI4AI/experiments/data/20261023_jaspar_native_g1/source-manifest.json`，SHA-256 为 `7b84f461500e7990f881f73bd418aa269d637126af32376941e318079ea67739`。清单冻结了 source path、大小、mtime、device、inode 和 SHA-256；解析前运行程序再哈希全部文件，路径元信息和摘要均匹配清单。

| 原始文件 | 字节 | SHA-256 | 作用 |
|---|---:|---|---|
| `JASPAR2026_CORE_non-redundant_pfms_jaspar.txt` | 817,525 | `0dc9b7f9e159a8376c2e52edf373863ae21518bb760ceeea494ad6b746092e53` | CORE PFM矩阵记录 |
| `JASPAR2026.sql.gz` | 2,228,558 | `c3d5836ed2d1bbd4f60bf0fb34a6ba4fe89eaa70f35cb45e96649ffa5cfd6455` | 完整SQL表导出 |
| `CC-BY-4.0.txt` | 18,657 | `9ba9550ad48438d0836ddab3da480b3b69ffa0aac7b7878b5a0039e7ab429411` | 许可元数据，G0纳入，非科学行解析输入 |

旧核酸任务的首轮 G1 回执已存在：`nucleic-native-v1/jaspar_pfms.receipt.json`（2,633 accepted）及 `nucleic-native-v1/jaspar_sql.receipt.json`（375,763 accepted、40 metadata lines）；两份记录的源SHA与本次重新冻结值一致。由于此前没有逐记录独立审计，本轮仍在新的隔离目录重做解析和审计，不覆盖旧输出。

## 试跑、托管与结果

先在 node-3 使用单核做定界pilot：顺序扫描 SQL 前 20,000 条 INSERT 及 PFM 前 50 个矩阵头；20,050 个样本单位耗时 5.90 秒，所选字段/偏移样例符合格式。node-3 的计划仅用于pilot。

正式任务首次在 node-3 的 executor preflight 阶段进入 NFS `D` 状态，worker 尚未启动；该 run 已显式请求停止并以 `USER_STOP/-15` 结束，未生成分片或改动旧产物。保留失败attempt和日志。之后重新探测，node-16 CPU空闲约94%、输入哈希与容量门槛均通过，改在node-16单核托管实际全量任务。

生产输出：`/nas/nas7/AI4AI/experiments/data/20261023_jaspar_native_g1/full-v2/run0`。托管run `jaspar-g1-full-node16-v2-20261023` 正常完成，worker解析阶段约5.17秒、73,219条native记录/秒；输出包含两个gzip JSONL定位视图、各自source/output SHA回执和候选边文件。

| 格式 | 源分母 | 接受 | 隔离 | 规则定位内容 |
|---|---:|---:|---:|---|
| CORE PFM | 817,525 B；2,633个矩阵 | 2,633 | 0 | 每个 `MA...version` 的头部、矩阵宽度、原始行起始字节偏移与终止行 |
| JASPAR SQL | 2,228,558 B；40条DDL/控制等metadata行 | 375,763条 `INSERT` | 0 | 表名、表内原生ID/主键线索、gzip解压后的行号与字节偏移 |

## 来源内候选关系

使用标准 SQLite 解析同一冻结 SQL dump，在来源 SQL 内依据 `MATRIX_PROTEIN.ID` 与 `MATRIX.ID` 的精确键建立候选桥；再将 CORE `BASE_ID.VERSION` 与 PFM 文件中的 `MA...version` 完全匹配。导出 2,564 条指向 PFM 记录的非空蛋白 accession 候选边；另有 262 条 `MATRIX_PROTEIN` 行的 accession 为空，3,715 条非空 accession 行无法匹配本次 CORE PFM 键。SQL列名/键和值均保留；没有把名字或 accession 跨来源归并为已确认身份，accession 也没有在本轮向 UniProt 复核。

候选边位于 `matrix-protein-candidates.jsonl`，SHA-256 `5a5ae50bc5ae2c6ef9f4a4b226a3fa9bd4dc086c7576e57591ae9337fe4d5aca`，2,564行。边字段把 `MATRIX_PROTEIN` 来源表、SQL matrix ID、PFM source ID 和原始 accession 字面值连在一起，并明确标为 candidate。

## 独立审计

独立脚本位于本实验目录 `src/audit_jaspar.py`，运行在 node-16，独立重新读取全部 G0 原件及全部 G1 输出，不以生产 metrics 代替检查。审计逐条重建 PFM header/矩阵边界和 SQL INSERT 行号/解压字节偏移，逐条比较输出记录；独立重建来源内 candidate bridge；重算3个原件及两个G1输出SHA。

独立托管run `jaspar-g1-independent-audit-v2-20261023` **通过**：3/3 原件的 G0 SHA/大小/mtime 匹配；PFM 2,633/2,633、唯一ID 2,633；SQL 375,763/375,763，表计数分别为 MATRIX 5,935、MATRIX_ANNOTATION 42,610、MATRIX_DATA 271,636、MATRIX_HISTORY 21,173、MATRIX_PROTEIN 6,541、MATRIX_SPECIES 5,977、MATRIX_VERSION 20,641、TAX 59、TAX_EXT 35、TFFM 1,156；两个原生输出摘要与回执一致；2,564候选边逐条重建一致；`bad_count=0`。

审计回执 `/nas/nas7/AI4AI/experiments/data/20261023_jaspar_native_g1/audit-v1/run0/independent-audit.json`。第一次审计代码 attempt 因文件迭代器在关闭后继续读取而退出；已保留旧run `jaspar-g1-independent-audit-20261023` 及日志，修复审计器后以新run ID 重启并通过。此代码缺陷没有修改任何来源或生产输出。

## 当前边界

本结果闭合的是登记 JASPAR 三文件的G0和两种科学视图的原生G1。PFM/SQL的键匹配和accession候选映射不等于 motif 实验有效性、蛋白身份、物种相容性、真实DNA结合关系或数据许可判断；JASPAR许可仍需按目标使用方式审查。Rfam其他视图和Ensembl原件不在本次运行范围内。
