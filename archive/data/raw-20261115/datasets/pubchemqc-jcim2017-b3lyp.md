# PubChemQC JCIM2017 B3LYP

量化化学数据库。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 24.99 GB 数据库包；导出 3,982,415 行。 |
| 接收原包 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/pubchemqc/b3lyp-jcim2017/postgrest-docker-compose-b3lyp_gin_and_ginp_index-20200725-230753.4168985229d8981ed5ed6c48ea92071c.tar.xz` |
| 原包 G0 | 24,986,729,272 B；已重算全文件 SHA-256 `aee32e5d4915e4ae47e1a972d367460fe0dc1e61c49a5c693f3d63bbe8b002d5`，同时与历史传输回执及[PubChemQC项目官方发布页](https://nakatamaho.riken.jp/pubchemqc.riken.jp/b3lyp_2017.html)列出的同名PostgreSQL Docker原包SHA-256一致；发布原件字节身份G0通过。 |
| 解包视图 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchemqc`；不是独立原始来源，也不包括后续导出的训练表。 |
| 状态 | 发布原件字节级G0及原包内1,432文件对NAS5解包视图的逐字节核验通过。PostgreSQL表记录与化学语义尚未全量验收。原始包为用户提供；3,982,415行仅为历史数据库解析范围，不把官方页面另列的2 TB原始输入/输出包算入此交付。 |

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

[原包回查证据与验收边界](../../../experiments/records/20261024-pubchemqc-archive-audit.md)。
