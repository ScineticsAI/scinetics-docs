# USPTO RXN Interleaved

专利反应/交错语料。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 4 个 Arrow + 2 个元数据文件；1,588,709 条；物理文件合计 1,551,511,748 B（2026-10-23 stat）。 |
| 位置 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/uspto/USPTO_RXN_Interleaved/Interleaved` |
| 状态 | 上游交付 Arrow，不是本地 CPT token 产物或原始专利 XML。固定发布版本 `a5ac02b057eedda0cc786110863bb231d555c866` 的四件 Arrow LFS SHA-256、两件元数据 Git blob 身份及六件大小，与当前本地 1,551,511,748 B 全字节重读吻合；[版本绑定回执](/nas/nas8/users/wzc/audits/d1-uspto-l1-20261025/receipt.json)。本机直连 Hugging Face API 遇到 TLS EOF，固定版本元数据由 HF 镜像 API 重取，并与下载时冻结清单对账。原生G1全量解析及独立逐行字段审计通过，1,588,709/1,588,709行；原文中含长篇自由文本，反应角色/事实提取尚未进行。 |

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
