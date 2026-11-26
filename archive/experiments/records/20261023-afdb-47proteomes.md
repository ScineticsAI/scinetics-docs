# AlphaFold 47 proteomes v4 的多格式结构映射

截至 2026-10-23 09:36 UTC，47个 `UP*_v4` 子目录的全量来源解析及独立coverage finalizer通过：1,107,224/1,107,224文件，CIF/PDB各553,612对；状态全部complete，missing/extra/duplicate、元数据差异和无效哈希均为0。确定性128源文件独立重读哈希与大小/mtime逐一吻合。此结论验收源文件解析覆盖，不代表结构科学质量或全局身份。

原始登记 553,612 对 CIF+PDB 已由当前 inventory 核对：`.cif` 221,540,829,846 B，`.pdb` 154,181,853,212 B，合计 375,722,683,058 B；inventory SHA256 `0bbd68b1c5a7c4a9eba404c4cad8b38e989cdf0c426d1d9cc36b09cc1f99a2fe`。父目录占用 515 GiB 包含另一个独立登记的 Swiss-Prot CIF v4，不作为47组来源的物理字节统计。按完整模型 stem 比较47组与 Swiss-Prot CIF v4，有111,417个候选重合 stem；47组 only=442,195，Swiss-Prot-v4 only=430,961，union=984,573。该重合目前仅是文件名来源键对应，未做内容哈希或生物身份判断。详细映射在 NAS7 的 `cross-afdb-model-key-overlap-v1.jsonl.gz`，SHA256 `46eb87844d8191e107417ef3e1b5eae693fa68b7a7b9352f7894258adaf1414a`。

后续规则解析计划用 Gemmi 提取每份 CIF/PDB 的来源文件事实，并比对相同 stem 两种表示的链 ID、序列与残基数；AFDB 文件名里的 accession/isoform 仅作为来源声明。不会凭文件名把不同源中的记录直接升级为全局实体身份。预测结构不等于实验观测结构，也不在此验收结构质量或训练准入。

固定配对样本由 executor run `afdb-47proteomes-paired-sample-v2` 在 node-3 / `h100-nas` 完成：按47个proteome分层选择256个model stem及其两种格式（512文件），512 complete、0 needs_review、0 failed；去空白CIF canonical sequence与PDB observed protein sequence在256/256对中精确相等。解析器将CIF序列规范为去空白字符串，代码SHA256 `af13f6e8a8aee5645d986caf06661b51faf45badf0dd3612dd5b2fdd760ea3ec`。

失败尝试保留：v1将512行sample清单误传作全量membership清单，发现expected=512而actual=1,107,224后停止；paired-sample-v3重新绑定输入参数，512/512样本通过。全量托管任务 `afdb-47proteomes-full-v1` 在node-3完成，源inventory SHA256 `0bbd68b1c5a7a4c9eba404c4cad8b38e989cdf0c426d1d9cc36b09cc1f99a2fe`，输出目录 `production-v1/`。独立 finalizer v2 于09:38 UTC核验：inventory与产物均1,107,224行、路径唯一，missing/extra/duplicate=0，全部complete，元数据差异和无效哈希=0；47个proteome目录、553,612个CIF/PDB模型stem配对；128个原始文件独立哈希、大小和mtime抽核全部一致。finalizer JSON SHA256 `573ab28b2514aedccd6409264d012d03a4f3fc3789762e537df64405c58f97e1`，路径 `/nas/nas7/AI4AI/experiments/20261023_afdb_47proteomes_v1/independent-finalizer-v2.json`。finalizer v1有一处只影响回执打印的字典键错误，失败回执保留；修正后的v2已独立完成。全量来源解析验收不代表结构科学质量或全局身份。
