# FoldComp AFDB-v4 D21M 当前可读性与清单复核

截至 2026-10-23 UTC，本机 `h100-nas` 上的登记目录 `/nas/nas7/lsz/external/foldcomp-afdb-v4-d21m-missing` 可读；原始页中此前的 `PermissionError/BLOCKED` 状态已过期。只读检查确认 `blobs/` 下 340 个 Parquet 文件均可打开 footer，合计 17,016,219 行、48,146,919,489 字节，空 shard 和 footer 错误均为 0。

| 对象 | 观察结果 | 边界 |
|---|---|---|
| `blobs/*.parquet` | 340 文件；17,016,219 Parquet 行；48,146,919,489 B | 只读取 Parquet metadata/footer；没有逐条读压缩载荷或解码 FoldComp 结构 |
| `receipt.json` | 声明 17,016,219 entries、unique，missing_vs_list=0、340 shards、blob_gb=47.925、691,523 requests | 上游目录内 receipt，非独立签名；本次仅对其行数、请求数与本地可读对象交叉核对 |
| `plan.parquet` | 691,523 行，列为 req/start/end/ids/offs/szs | Parquet metadata 可读；尚未验证每个计划项与结构 blob 的逐项映射 |
| `afdb_uniprot_v4.index` | 5,987,874,226 B；全文件 `wc -l` 为 214,683,829 | 行数不等同结构数；SHA256 `95c5faca748944fe9f6b64f6b548c672fa074d797eefe70c0f21ed86ac120796` |
| `afdb_uniprot_v4.lookup` | 9,071,590,993 B；全文件 `wc -l` 为 214,683,829 | 行数不等同结构数；SHA256 `d7e561a946cfd840a28710fe18e851b493e48effb6941c16d6cca64835156e00` |

明确验收边界：当前只闭合目录可读性、Parquet shard 数与 footer 记录总量，和 receipt 的相同分母一致。没有确认每个压缩坐标体都可解码，没有确认 lookup/index 的生物学 accession 唯一性或冲突，也没有把这些记录与 AFDB 原始归档逐一连接。它仍是登记的原始来源对象，不是已准入训练集。
