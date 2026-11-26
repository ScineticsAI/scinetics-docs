# wwPDB mmCIF

**存储保护（2026-10-30）**：依赖方lsz已声明本页登记路径为现有实验输入，禁止删除、移动或修改权限；重新封装为Parquet不解除此约束。

实验结构。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 冻结 mmCIF 清单 259,351 个文件；91.57 GB 压缩。 |
| 原件与工作视图 | NAS6 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pdb-mmcif` 中 259,351 件 gzip → NAS5 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/wwpdb` 中 259,351 件 mmCIF。 |
| 状态 | 第 02 层 `READY_VIEW`：91,572,552,170 B 压缩原件与 388,422,808,614 B 展开文件全量逐件同字节、gzip EOF/CRC、反向清单和独立账本终审均通过。[原件映射终审](/nas/nas8/users/wzc/audits/d1-l2-wwpdb-20261025/independent-finalizer.json)。259,351/259,351 mmCIF来源解析及coverage finalizer已通过，32个源文件/entry/entity/chain抽核一致； `_struct_ref*` 显式数据库accession→entity/chain投影已全量完成：259,351/259,351文件；独立全量计数复算及128个原始CIF reparse通过。128处accession值冲突与45处无效对齐区间保留复核；跨条目蛋白身份与结构质量仍待验收，不包含AlphaFold预测结构。 |

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。


全量投影独立审计：259,351/259,351路径唯一闭合，1,198,605条struct_ref_seq、621,287条struct_ref及3,972,837条seq_dif计数复算与工作器summary一致；ref孤儿、缺失entity和重复ref_id为0，accession值冲突128、无效区间45。另有两份独立全量finalizer报告（64文件和128文件固定CIF抽核）均通过；参见[wwPDB投影实验](../../../experiments/records/20261023-wwpdb-explicit-accessions.md)。来源字段不证明外部accession有效，也不作为跨来源同一性结论。
