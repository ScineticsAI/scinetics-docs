# FoldComp AFDB-v4 D21M

**存储保护（2026-10-30）**：依赖方lsz已声明本页登记路径为现有实验输入，禁止删除、移动或修改权限；重新封装为Parquet不解除此约束。

压缩蛋白预测结构。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | G1 已逐行读取 340 个 Parquet shard 共 17,016,219 行至 EOF；全部 17,016,219 行都有冻结来源定位、blob SHA256、原生模型 ID 与结构摘要，累计 blob 字节 47,925,494,371 B。早期 G1 抽样审计之后已完成全量原生解码及独立逐行复读。`.index` 与 `.lookup` 各 214,683,829 行已全读、全 SHA 复核，并与已安装载荷全量联查；不得与已安装结构行数混淆。 |
| 位置 | `/nas/nas7/lsz/external/foldcomp-afdb-v4-d21m-missing` |
| 状态 | 已安装限定范围 `READY_SCOPE`：340/340 个 Parquet 分片、17,016,219/17,016,219 个 FCMP 载荷完成 G1、规则解码和独立逐行复读；214,683,829 行的 index 与 lookup 全量独立读取，已安装载荷的源内键直接联查缺失和不符均为 0；官网原生数据库按 340 个分片各取一处 HTTP 206 原字节比对通过。发布方约 1.101 TB 数据库主体未落盘/全量校验，其余 lookup 行不能算作已安装结构，跨源 AFDB/UniProt 身份与 SFT 准入仍 HOLD。 |

**下一步**：如需扩大到发布方完整 214,683,829 行范围，先取得并全量核验约 1.101 TB 的 `afdb_uniprot_v4` 原生主体；跨源 accession→AFDB/UniProt 科学身份、划分和污染隔离独立验收后，再由具体[数据版本](../../training-history/README.md)决定训练准入。[限定范围终审](/nas/nas8/users/wzc/audits/d1-foldcomp-l3-scope-20261025/scope-recommendation-v2.json)、[全量载荷解码](/nas/nas8/users/wzc/audits/d1-topology-foldcomp-native-20261025/independent-full-audit.json)和[官网逐分片定位](/nas/nas8/users/wzc/audits/d1-foldcomp-l3-scope-20261025/per-shard-range-audit.json)保留回执；此前的[原生载荷 G1 实验记录](../../../../experiments/20261023-foldcomp-g1/PLAN.md)与[早期清单复核](../../../experiments/records/20261023-foldcomp-audit.md)保留历史口径。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
