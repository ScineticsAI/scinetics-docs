# 已登记公开来源的发布原件核查

状态：执行中；2026-10-24。问题：`data_lake/raw` 已登记的对象中，哪些是数据库/档案原件、外部作者公开加工品、本项目派生项或同源视图？已有的G0/G1证据是否足以证明具体公开发布原件的身份与完整性？

## 冻结范围与规则

- 原件完成率分母按[`data_lake/01-source-records/datasets.md`](../../../data_lake/01-source-records/datasets.md)的登记交付范围，不用机器上所有目录或动态队列行数替代；[71行队列](../../data/d1-stage-status-20261025/g0-g1-source-queue.csv)用于分类索引，含不在raw原件分母中的项目派生候选，结果见[逐行CSV](../../data/d1-source-archive-20261025/20261024-source-classification.csv)。46个A、21个B、2个C、2个V；公开来源A+B共67个队列来源项，但同源和部分交付不据此算67套完整科学数据集。
- G0发布身份优先看官方URL/版本及发布方哈希；如无哈希，独立重取后逐字节比对可作为强证据；只有接收回执与当前文件哈希相等时，明确只证明本地接收内容保持一致。G1另须原生格式全量读取与独立回源；结构/实验语义属后续G2。
- 不更改原owner下载目录；所有额外重取文件写入独立审计目录。下游Parquet、候选关系和训练视图不列为公开原件。

对67个A/B公开来源逐行复核现有来源卡与回执，并把严格G0发布身份状态写入[分类CSV](../../data/d1-source-archive-20261025/20261024-source-classification.csv)：9项发布方校验值匹配（Ensembl四核心文件是BSD校验）、1项官方独立重取一致、19项固定发布版本但只有本地接收回执、30项仅本地哈希、5项版本/范围不清、3项部分交付或原件问题。原始只读[A类审计](/nas/nas8/users/wzc/audits/publisher-matrix-a-20261024.json)和[B类审计](/nas/nas8/users/wzc/audits/public-derivative-publisher-identity-20261024.json)保留；PMC/Common Pile在总CSV中从“发布方哈希匹配”保守降为“版本＋本地回执”，因为本地清单虽含`upstream_sha256`，尚无原始发布仓库metadata响应可证其出处。上述统计仅是G0发布身份，不能推断67项的G1/G2均已验收。

## 本轮观察

| 来源 | 独立动作与结果 | 边界 |
|---|---|
| SPICE 2.0.1 | 独立目录完整HDF5 37,479,271,148 B；本地重算MD5 `bfba2224b6540e1390a579569b475510`与[Zenodo发布页](https://zenodo.org/records/10975225)相同。全量G1与独立审计覆盖113,986组/2,008,126构象，固定数值样本3,255字段0差异。 | 发布原件G0和原生读取覆盖通过；113,864组接受、122组review、0读取失败。owner落点仍缺；MBIS缺字段和零构象组不自动接受。详见[W1实验](20261024-w1-raw-extension.md)。 |
| PubChemQC JCIM2017 | NAS6 24,986,729,272 B原包先前全文件SHA `aee32e5d4915e4ae47e1a972d367460fe0dc1e61c49a5c693f3d63bbe8b002d5`与[项目官方发布页](https://nakatamaho.riken.jp/pubchemqc.riken.jp/b3lyp_2017.html)同名包SHA相同。 | 发布原件G0通过；1,432文件解包视图已核，PostgreSQL表原生记录G1待做。详见[归档实验](20261024-pubchemqc-archive-audit.md)。 |
| AqSolDB | 从[Harvard Dataverse V1](https://doi.org/10.7910/DVN/OVHAW8)的datafile 3407241原始格式接口独立重取CSV，与W1登记文件`cmp`逐字节相同，3,750,208 B，SHA `7c47e021d03a5720f53cfddb7aef90c8911ea276a36306c839798733d8630332`。[回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/aqsoldb-dataverse-original-3407241-receipt.json)。 | 发布原件G0通过；9,982行原生G1此前通过，溶解度测量语义待核。 |
| AFDB50作者v3 | NAS3 `afdb-cluster-reuse-v1/raw/`三份`.tsv.gz`已定位，合计2,987,295,680 B；逐文件当前SHA重算与[历史下载回执](/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/cpt-dedup-v1/afdb-cluster-reuse-v1/download-complete.json)一致；来源URL在[Steinegger Lab发布目录](https://afdb-cluster.steineggerlab.workers.dev/)v3。[独立G1回执](/nas/nas8/users/wzc/audits/afdb50-20261024/receipt.json)三表逐行列宽/行数、gzip EOF/CRC通过。 | 原件位置、本地内容和原生表格式闭合；发布方未给SHA/MD5，不能说发布方哈希匹配。聚类键语义与v3/v4关联仍待核；同根Parquet是本地加工。 |
| bioRxiv官方API暂停页 | 第308页67,595 B、SHA与冻结清单一致；JSON含30条，3个DOI/version与同月前页重复且`authors/category/type`不同。[回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/biorxiv-abstracts/page-2016-10-210-independent-audit.json)。 | 第308页G0文件通过、3键G1保留review，原采集状态不改；307页正式G1的8,698记录分母不变。 |
| PubMed历史计数 | 从1,616份冻结G1文件回执按源目录重汇：baseline 1,334文件/39,994,988条，updatefiles 282文件/5,386,428条，合计45,381,416条，与独立G1审计总数一致。 | 历史登记41,088,825既非当前baseline数，也非总物理出现次数；仍需查登记时的发布版本/去重规则，不能推断多出的都是重复。 |
| ChEMBL 37 | 从[EBI固定release-37 checksums.txt](https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/releases/chembl_37/checksums.txt)独立读取同名`chembl_37_sqlite.tar.gz`的SHA-256 `33c203740555f96067710cdfc1c3c55d890660e5908ec5cbf5817492c290d281`，与W1[全文件复核回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/content-audit-a1/parts/3a1f0377647387520cb49a5be386b55e01e4388ffb959d2c2cae60c676a0847c.json)一致。固定发布清单另保存于[本轮只读证据](/nas/nas8/users/wzc/audits/chembl37-publisher-checksums.txt)，其SHA-256为`e949808982cc9f0d08fa16b42ebe75b4e04b511d8b96693c973890e6e024e62a`。 | 该5,764,252,857 B发布原包G0身份通过；SQLite原生G1另有专项审计，结构与实验终点语义仍待核。 |
| Ensembl 116 | 官网release-116的四份`CHECKSUMS`与本地副本逐字节相同；核心DNA、cDNA、ncRNA FASTA及GTF四文件的BSD `sum -r`值和KiB块数逐项匹配。[回执](/nas/nas8/users/wzc/audits/ensembl-116-official-checksums-20261024.json)。 | 只对四个核心数据文件取得官方校验值匹配，其他sidecar未核；BSD校验不具备SHA-256的抗碰撞强度，G1/实体关系另验。 |

## 判定与后续门槛

SPICE、PubChemQC、AqSolDB的**所述具体发布文件**已取得发布方独立身份依据；AFDB50有确切作者原表、本地接收证据及独立原生表G1，但无发布方哈希。SPICE全量原生G1分母已闭合，122组内容review仍未接受。其余公开来源沿用各来源专页的范围和回执，不因本轮归类自动升级为已验收。后续核对AlphaFold恢复计划、Expression Atlas四个损坏H5AD、STITCH/PubMed历史口径和缺发布方证据的来源。未完成项保留在[分类与优先清单](../../data/d1-source-archive-20261025/20261024-source-classification.md)。
