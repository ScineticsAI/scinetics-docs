# AFDB Swiss-Prot 文件 accession 到 UniProt 主 accession 的显式桥接

**状态（2026-10-23 08:45 UTC）：** 固定512样本、542,378文件全量桥接及独立审计均通过。全量输出逐文件闭合；source accession候选、来源记录ID、序列关系和序列指纹独立复算一致。上游 AlphaFold Swiss-Prot CIF v4 的542,378条结构文件已完成来源内解析与独立coverage/hash finalizer；UniProt Swiss-Prot DAT已有575,748条完整解析和独立语义核验。本实验不重新解析两个原始源，而是把结构文件名声明的accession与Swiss-Prot原生主/次accession和序列逐条对照。

## 问题与关系语义

对每个 `AF-...-model_v4.cif` 文件，确定其文件名中的accession token、可选isoform后缀及`F<n>` fragment标识，并查找Swiss-Prot记录的primary/secondary accession引用。输出保留结构source file、CIF entry/entity/chain、accession token、候选Swiss-Prot主accession、DAT `source_record_id`、序列摘要、isoform/fragment和冲突状态。一条结构文件最多可对应多个来源记录候选；不将多条记录合并，也不丢弃secondary accession的一对多歧义。

序列只核验accession候选：完整序列相同、结构序列为Swiss序列的精确连续片段、序列冲突或不可比较分别记账。不能仅凭相同序列建立accession边或全局实体。DAT中的SQ是该主记录保存的序列；若文件名标有isoform，而DAT输出未提供该isoform专属序列，保留isoform后缀并标明仅与主记录序列作对照，不把它称为isoform序列已验证。`F1`等fragment号与isoform分开保存。

## 冻结输入与规则

- AlphaFold输入清单：`/nas/nas7/AI4AI/experiments/20261023_afdb_swissprot_cif_v4_v1/input-inventory.jsonl`，542,378个CIF，SHA256 `c7a8dc894a7c5267682a18cc03d010e529b1b432cc62e2cb151bc9de8734f9bf`；已解析CIF行为`production-v1/part-*.jsonl.gz`，finalizer receipt在同一实验目录。
- Swiss-Prot输入是已语义验收的DAT输出：`/nas/nas7/AI4AI/experiments/data/20261022_raw_entity_foundation/uniprot-dat-streaming-v3/semantic-full/parts/*/records.parquet`，575,748条；semantic receipt SHA `7a1bae2de30e579361e350d6458709a6fe257c2f1b414f775c60185e69cee980`，底层DAT SHA `8f3ff5104b6e3396060689d2f7b5ec7b227fb3ba88e4ffe85ec083c4985980fa`。按`primary_accession`和完整`accessions`列表建查找，不重新读取原DAT。
- 文件名规则将 accession token、数字isoform与`F<n>`模型fragment分别捕获；不把model版本和fragment当成蛋白accession。
- 所有字段和候选边都带来源版本/记录ID；secondary accession多记录匹配保留全部候选。只用accession查找候选，不能用序列替代缺失accession或消歧。

## 固定试样与全量准入

固定试样从完整CIF清单按 `SHA256("20261023-afdb-swiss-bridge-pilot-v1" + NUL + relative_path)` 排序取前512个文件；范围与manifest SHA先固定。小样必须满足：512个文件每个恰有一条结果；文件名规则无解析崩溃；primary/secondary/未匹配/多匹配各类都保留；候选记录的source ID及原生accession字段可回查；序列比较保留原字符串和hash；isoform/fragment独立；无仅凭序列形成的accession边。

完成样本核验、吞吐和内存记录后才启动全量。全量预期542,378行，需闭合全部源文件集合、重复数、缺失/额外、accession词法失败、primary/secondary/未匹配/歧义分母、序列完全匹配/片段/冲突分母和isoform/fragment分母；随机复算结构与DAT序列摘要。全量`COMPLETE`只表示文件—来源accession候选桥可追溯，不能据此接受预测结构质量、全局分子身份或训练准入。

### 试样结果与全量运行

固定manifest按协议排序取512个文件，manifest SHA256为`892cbf0827d0bab5dd9a2a7944f89c5d441a349dc02de6244def8783ac24df42`。Pilot run `afdb-swiss-accession-bridge-pilot-v1` 于node-16完成，退出码0；512条输入对应512条唯一输出，missing/extra均为0，文件名词法解析失败0。512个token均命中primary accession；序列比较为510 exact、1 structure-is-subsequence、1 mismatch，后两类明确没有并入exact。结构清单扫描显示542,378个文件均无isoform后缀且均为F1，因此这两项的生产计数预期为零，不能从本pilot推断其他版本/切片情形。

全量托管任务 `afdb-swiss-accession-bridge-full-v1` 于node-16运行，CPU 4、GPU 0，executor状态COMPLETE、退出码0；应用处理542,378条结构文件行，实测约21,983行/秒。独立审计回读542,378条结构解析记录、542,378条桥接记录和575,748条Swiss-Prot DAT语义记录，输入与输出路径均唯一，missing/extra/duplicate均为0；542,378条结构SHA均与上游解析记录一致。542,195个token命中primary accession，65个仅命中secondary accession，118个未命中，17条结构记录具有多条Swiss-Prot记录候选；候选边source_record_id、accession role和序列指纹不一致均为0。

542,378是结构文件行分母，542,277是accession候选边分母：542,260个有候选结构行中，17行各多出一个候选边。序列关系按这542,277条边计数：540,393 exact、343 structure-is-subsequence、279 UniProt-is-subsequence、1,262 mismatch；118个未匹配结构没有序列桥。独立重算上述关系与输出完全一致（relation mismatch=0）。`isoform_present=0`、`fragment_non1=0`：原始清单542,378条均为无isoform后缀且F1；不是这些情况的验证样例。所有non-exact与未匹配都保留，不自动修复或合并。

结果和证据位于 `/nas/nas7/AI4AI/experiments/20261023_afdb_swiss_accession_bridge_v1/`：`full-v1/summary.json`、`full-v1/bridge.jsonl`、`independent-audit-v1.json`、`pilot-v1/summary.json`及两版脚本。全量桥接脚本SHA256为`6e671ae528a45152de4e967b0fa34d92b43f095699ddad180391ccc5d90e45b0`；独立审计脚本SHA256为`9ed0aadac0e858f6fb780cd54ffbed5b5f722f4b3a7567490d4c5d7ba93582f4`。全量桥接JSONL SHA256为`d1c9e8c076ab99d4e1c54c184e8c6a04ed6767353028be7e7582c66badc363de`；独立审计JSON SHA256为`f35d41353c2eb5baaba32190988e042df276fe286099691b9979bbc9c75056d1`；executor status SHA256为`537947bf9d75e0f72d931999abcadf314ce72ae008db175efc4ccfa41845bac5`。全量数据摘要：inventory SHA256 `c7a8dc894a7c5267682a18cc03d010e529b1b432cc62e2cb151bc9de8734f9bf`；Swiss-Prot semantic receipt SHA256 `7a1bae2de30e579361e350d6458709a6fe257c2f1b414f775c60185e69cee980`。

资源限定为H100 NAS存储域的CPU规则管线，0 GPU、0 LLM/VLM/API调用。输入和产物均在H100可读的NAS5/NAS7，不跨池搬运原始数据。所有试验、task JSON、任务回执与生产结果另存 `/nas/nas7/AI4AI/experiments/20261023_afdb_swiss_accession_bridge_v1/`。
