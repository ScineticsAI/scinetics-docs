# jglaser/binding_affinity

结合亲和力。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 固定 revision 的 `data/all.parquet`；1,836,729 条。 |
| 位置 | H100-NAS1：`/nas/nas1/shared/wzc-missing-hf-raw-20261024/jglaser__binding_affinity/11e49b7ece33d62afd7f65bc05ce60ad37f9ba7b/data/all.parquet` |
| 状态 | 2026-10-24 新建的发布者固定版本原始快照；227,593,647 B、1,836,729 行。文件 SHA-256 与发布者 LFS 摘要 `d50f4cae794298f32c39f75a9e8603528d20e50e4fa757025def412f5b2a78d8` 一致；独立复读 Parquet 至 EOF，行数与 footer 相等。不是历史 D0 消费内容的同一性证明，也尚未验收配体/靶标的科学身份。 |

上游：[Hugging Face 固定 commit](https://huggingface.co/datasets/jglaser/binding_affinity/tree/11e49b7ece33d62afd7f65bc05ce60ad37f9ba7b/data)。逐文件 URL、大小和 LFS SHA 在 `/nas/nas1/shared/wzc-chem-bridge-20261024/missing-hf-source-manifest.json`；落地与独立内容审计在同目录 `missing-hf-download-complete.json`、`missing-hf-independent-audit.json`。2026-10-23 的本地旧副本搜索确实未定位原件，见[搜索记录](../reports/source-location-search-20261023.md)；本条是新快照，不能拿它倒推旧副本路径。仓库脚本声明 BSD two-clause，但数据卡没有单独的 license 字段；包含多上游预处理材料，训练用途与数据分割仍需单独核查。

**规则解析状态**：固定快照的 1,836,729 行配体字段已全部按来源行号解析并独立复核；1,836,713 行有计算 InChIKey 候选，16 行保留 review（6 条 RDKit 解析失败、10 条无键）。源 `smiles_can` 与当前计算表示有 37,920 行不同，原值与差异标志均保留。此处不处理蛋白序列身份、不证明多来源汇编后的实验独立性或训练准入。大规模候选键连接的状态以私有工作清单为准。
