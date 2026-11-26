# FineFineWeb

生物文本；化学文本；医学文本；健康文本。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | Biology：86,359,301 条；433.88 GB；Chemistry：34,015,312 条；142.96 GB；Medical：160,389,012 条；737.93 GB；Health：241,014,322 条；1,069.20 GB。当前五千余个 JSONL 物理文件合计 2,383,968,495,019 B（2026-10-23 stat）。 |
| 位置 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/finefineweb` |
| 状态 | 含四个领域子集；固定发布 revision `7fd92dc825a75cbff271a5a52eea0eda91a2c112` 的 5,220 件逐文件 LFS SHA-256 与大小均匹配冻结下载清单及独立全源 G1 审计；本次当前 stat 身份全匹配，并重哈希每域一件完整文件合计 1,866,493,314 B。[发布版本绑定回执](/nas/nas7/AI4AI/experiments/data/20261023_finefineweb_native_g1/publisher-binding-v1/receipt.json)。Health 与 Medical 有记录级重叠风险。四域全量原生G1索引完成：5,220/5,220 JSONL、2,383,968,495,019 B、521,777,947条有效记录，0失败/隔离；索引95,250,440,252 B。独立全源审计通过：重算每文件SHA、物理行/字节分母与EOF，核对隔离定位，并对每文件首/中/尾字段、文本哈希和locator回环；总计数与解析回执完全一致。保留global_id、URL、WARC路径、质量元数据、源文件SHA、原始行和字节区间及文本SHA，不复制原文。Health/Medical 重叠与重复ID后续单独统计，不在此处去重或合并。[实验计划、解析与审计记录](/nas/nas7/AI4AI/experiments/data/20261023_finefineweb_native_g1/record.md) |

**下一步**：四域已登记文件的来源版本已绑定；仍需核对记录质量、划分与污染隔离，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
