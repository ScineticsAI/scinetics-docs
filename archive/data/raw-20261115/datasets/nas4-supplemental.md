# NAS4 核酸目录中新增识别的原始来源

这页登记2026-10-23对 `/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw/` 做实际目录与交付manifest对账时，发现**未在原42项清单单列**的来源。文件数和字节数是物理路径清单或交付manifest范围，不是生物样本数；部分来源已有原生记录分母，其余仍待解析。19,509个落盘文件已完成本地SHA256读取及独立清单对账，其中1,000项带上游MD5且全部匹配；其他本地SHA不能替代上游完整性证明。[固定物理清单](../nas4-inventory-20261023.json)提供目录计数及对账结果。

| 来源 | 当前落盘范围 | 原生解析入口与边界 |
|---|---:|---|
| EPDnew human release 006 | `raw/epdnew-human/Hs_EPDnew.dat`，1文件、18,358,983 B；也在`human-dna`交付视图内 | DAT分隔29,598条启动子原生记录，0解析隔离；源内基因引用与坐标仍待科学核验。来源registry为`license_review`，存在不代表训练准入。 |
| DeepSTARR Zenodo 5502060 | `raw/deepstarr-zenodo-5502060`，12文件、195,874,757 B | Train/Val/Test FASTA与activity文本分别有402,296/40,570/41,186条，按原始行序配对共484,052条，首轮规则解析0隔离；活性表无独立ID，行序仍需来源核验。目录另含模型、元数据和下载日志，不能全算训练样本。2026-10-24 对照落盘 Zenodo 记录的8个文件，路径、大小、MD5 全部匹配，下载退出码文件内容为`0`（此前误将其2字节大小当退出码2）；[核验回执](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/deepstarr-zenodo-upstream-audit-a1.json)。FASTA header 含`chr2L`，不得并入human ENA来源。 |
| Azimuth git 84eb013 | `raw/azimuth`，69文件、18,608,568 B | 源码/模型/数据混合包；V1、V2 Excel分别有1,843与17,236个工作表行，两份预测CSV各5,310行、逐字段相同而文件哈希不同，故属同一逻辑表的两个序列化视图。Excel跨表去重/字段含义尚待核验；代码、模型和tests夹具不计科学样本。来源许可仍需复核。 |
| Change-seq PRJNA625995 | `human-dna`交付manifest下997文件、742,887,111,132 B | 996个FASTQ与1个GEO tar均完成逐文件原生解析，FASTQ共10,958,894,998条读段、0格式隔离；冻结manifest与997个回执的独立账本核对通过。另对490/490个双端run的5,274,443,711对读段独立复读两侧ID至gzip EOF，0不匹配；两侧逐run记录数均与生产回执相符。审核不含未配对FASTQ与GEO tar，也未完成读段到科学实体的关联。交付是硬链接视图，不重复计为新的下载。 |
| ENA DeepSTARR PRJNA762359 human | `human-dna`交付manifest下4文件、6,651,000,696 B | 4文件原生解析72,960,228条读段、0格式隔离；两条run共36,480,114对读段的ID逐对独立核对通过。与Zenodo模型训练包不是同一文件视图。 |
| Expression Atlas human | `human-rna`交付manifest下18,354文件、461,222,218,544 B；NAS4冻结G0子清单SHA齐全 | 已分1,810实验视图；G0格式计划与SHA台账闭合。扩展pilot覆盖76文件及小/中/最大文件层；识别 h5ad↔MatrixMarket 仅是同实验候选视图，shape/nnz相同不能证明数值相同；E-ANND-5保留未验值候选，E-MTAB-2983和E-MTAB-6524展示标签/数值不一致。串行前缀及node3/node16的8-worker分片已聚合为18,354条唯一回执，覆盖源字节461,222,218,544 B；5条旧h5ad解析错误已由成功修复记录替换，另4个原始h5ad对象物理EOF小于HDF5 stored_eof而保留ERROR。全量529个MatrixMarket回执均记录到EOF且entries=declared nnz；独立审计的coverage/账本一致性通过，18,354文件与461,222,218,544 B闭合，442,376,123条native-ID gzip行与独立计数相符，55个固定样本通过。4个原始h5ad因stored_eof超过物理EOF保留ERROR，clean_parse=false；未作全部成功解析或生物身份验收。详见[Expression Atlas G1方案与回执](../../../../experiments/20261023-expression-atlas-g1/PLAN.md)。 |
| RNAGenesis UTR GSM3130435 | `human-rna`交付manifest下1文件、63,726,742 B | CSV.gz原生行326,033条，0格式隔离，保留UTR哈希、源行号与原文件定位。 |
| RNAGenesis UTR GSM3130443 | `human-rna`交付manifest下1文件、17,332,142 B | CSV.gz原生行100,017条，0格式隔离；第一列原索引重复46,988次，不能当唯一记录ID。 |
| RNAGenesis UTR GSM4084997 | `human-rna`交付manifest下1文件、15,437,518 B | CSV.gz原生行106,530条，0格式隔离；与其他GSM分开登记。 |

`human-dna`（1,023文件、751,632,909,084 B）和`human-rna`（18,359文件、461,543,627,385 B）是上述来源与已登记来源的**聚合交付视图**。两份manifest与NAS4新根下实际路径、字节数逐项一致，缺失、额外、大小不符均0；现有目录内24组硬链接让独立来源与交付视图复用同一文件。全目录本地内容SHA已闭合，但不能把聚合交付视图重复算为新样本；后续仍需按来源给出原生记录分母、解析失败账本和可复查定位。
