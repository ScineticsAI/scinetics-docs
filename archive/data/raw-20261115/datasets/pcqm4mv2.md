# PCQM4Mv2

DFT 训练构象。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 仅 OGB 官方 3D train SDF：原 tar.gz 1,559,712,928 B，唯一成员及 NAS5 SDF 9,746,078,962 B、3,378,606 条；不含验证/测试坐标。 |
| 原件与视图 | NAS6 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/pcqm4mv2/pcqm4m-v2-train.sdf.tar.gz` → NAS5 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pcqm4mv2/pcqm4m-v2-train.sdf/pcqm4m-v2-train.sdf`。 |
| 状态 | 第 01 层 `READY_PUBLISHER`、第 02 层 `READY_VIEW`：原包现算 MD5 与 OGB 官网一致，唯一成员与当前 SDF 全字节一致，gzip EOF/CRC 和独立二次 SHA 复核通过。[终审](/nas/nas8/users/wzc/audits/d1-pcqm4mv2-l1-l2-20261025/finalization.json)。官方 train SDF 原始规则解析完成。EOF实测3,378,606条（3,378,550通过、56条RDKit parse/sanitize失败隔离），字节数和源SHA匹配冻结输入，输出SHA及行数已独立核对。这解决了登记3,378,606与3,378,006的差异；历史28条失败记录与当前严格解析口径不一致。解析闭合不代表全局身份关系或训练准入完成；不能把测试/验证集坐标补造进去。 |

**下一步**：复核56条隔离记录的原因分布，再核对PCQM与其他量化化学来源的原生身份和数据划分；由具体[数据版本](../../training-history/README.md)决定是否纳入训练。当前执行与边界见[非 LLM 化学源规则解析实验](../../../experiments/records/20261023-non-llm-chemistry.md)。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
