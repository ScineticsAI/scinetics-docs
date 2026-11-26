# PubChem CID 辅助表

SMILES、IUPAC、Title、Date、Synonym。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 5 张新快照表 + 1 张保留的 CID-PMID 表。 |
| 原件与工作视图 | NAS6 `foundation-v1/public-batch2/raw/pubchem-extras-20260912-v1` 的五件 gzip 加 `raw/pubchem-extras/CID-PMID.gz` 一件保留版，共 6,854,006,170 B；NAS5 `pubchem-cid-current` 五表及 `pubchem-cid-pmid-retained` 一表，共 42,122,853,656 B。 |
| 状态 | 第 01 层 `READY_LOCAL`：六件当前原件 SHA-256/MD5 与本地交付回执和采集时保存的上游 MD5 一致；五件 2026 current 与一件保留 2025 CID-PMID 不是共同发布快照，未做独立同版官网复取。[原件回执](/nas/nas8/users/wzc/audits/d1-l2-pubchem-cid-20261025/l1-recommendation.json)。第 02 层 `READY_VIEW`：六件 gzip 解码与六件 NAS5 视图全字节一致，独立 gzip CRC/双向清单复核通过。[视图终审](/nas/nas8/users/wzc/audits/d1-l2-pubchem-cid-20261025/finalizer.json)。已安装六表共 667,549,382 行的严格本地范围已独立审计。CID-Date 124,664,206、CID-IUPAC 123,762,515、CID-Title 124,664,206、CID-SMILES 124,664,206、CID-Synonym-filtered 117,915,648、保留版 CID-PMID 51,878,601。SMILES 有 124,621,704 条结构规则通过、42,502 条 review；Synonym 只代表一份本地过滤捕获，不能外推上游全部 synonym。 |

## 保留的 CID-PMID 表

`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-cid-pmid-retained/CID-PMID` 是压缩源展开后保留的视图；上游登记为 `public-batch2/raw/pubchem-extras/CID-PMID.gz`，两者是同一来源，不重复计数。冻结文件为 921,182,107 bytes，SHA-256 `45a245493f87a6fe7a678879ff72596c0d1c2963242ec65bf55d74970a7950a1`。

2026-10-23 UTC 的 G1 attempt `pubchem-cid-pmid-native-20261023-a1` 读到 51,878,601 行，结构有效 51,878,601 行，隔离 0 行；CID 与 PMID 字段均为正的规范整数。输出逐行保留原始 CID/PMID、第三字段原文、行序号、字节偏移和原行摘要，未去重。第三字段的含义尚未确认，因此这里只验收结构解析与字节/行数守恒，不把它解释为关系或实验属性。输出 519 个 Parquet 分片、51,878,601 行、2,431,950,083 bytes；独立审计复核全部分片元数据与摘要、schema 及行数守恒。机器回执与审计位于 `/nas/nas7/AI4AI/experiments/data/20261023_cid_pmid_native/`（`outcome.md`、`attempt01/receipt.json`、`attempt01/independent-output-audit.json`）。这不表示 CID 与 PMID 的科学身份或第三字段语义已验收。

Date/IUPAC/Title 三表的[独立回执](/nas/nas1/shared/wzc-chem-bridge-20261024/pubchem-cid-three-audit/report.json)、SMILES 的[全源 EOF 审计](/nas/nas1/shared/wzc-chem-bridge-20261024/pubchem-cid-smiles-independent-audit/report.json)和[六表限定范围目录](/nas/nas8/users/wzc/audits/d1-topology-pubchem-cid-six-20261025/six-source-catalog.json)可直接核验。SMILES 的 42,502 条 review 保留原始字节，不当作规范结构键；旧 `.partial` 留作历史，不是正式输出。CID-PMID 的第三字段保留原文，尚未解释；保留版与新快照不做无证据的身份合并。**下一步**：核对过滤捕获以外的上游 synonym 覆盖和跨来源 CID/结构身份。计划、分母与效率实测见[非 LLM 化学源规则解析实验](../../../experiments/records/20261023-non-llm-chemistry.md)。同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
