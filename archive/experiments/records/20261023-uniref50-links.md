# UniRef50 代表 accession 关系的独立核验

截至 2026-10-23 08:28 UTC，历史原源解析产物已闭合 38,840,027 条 FASTA 记录、12,182,780,325 个残基，0 条 parser review；全源 SHA256 为 `4942c5c0d3e5eb239e9258b3593033fef9bf245064f54346ef7d4eeb361027ec`。产物语义是 UniRef cluster 记录及其代表序列引用，不表示 cluster 的全部成员，也不推断全局同一蛋白实体。

本次不重新解析或复制38.8M条记录，而是对原始FASTA和已登记Parquet按原始序号、字节偏移逐条对照，核实显式 `cluster_id → representative_id` 字段是否完整且忠实于原头部，同时核验原始记录哈希、序列哈希和长度。历史产物与原始源分别位于 `/nas/nas7/AI4AI/experiments/data/20261022_resource_expansion/uniref50/` 和 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/uniref50/uniref50.fasta`。

首个托管抽样审计 `uniref50-link-audit-sample-v1` 在 node-16 因系统 `python3` 缺少 PyArrow 而失败，没有处理记录。v2 抽样代码使用原始 header bytes 正则，把行尾换行误收入 `RepID`；10,000条输出显示 RepID 不一致，但 cluster id、偏移、raw hash、sequence hash及长度均一致。该差异来自审计实现错误，不能归为来源冲突。v3将正则限定为非空白 token 后，使用历史环境 `/nas/nas8/users/wzc/envs/scinetics-data/bin/python`（PyArrow 26.0.0）重跑，10,000/10,000条样本通过：RepID、cluster ID、source start/end byte、raw record SHA、sequence SHA、长度和 source_record_id 全部精确相等；缺失 RepID/TaxID/`n` 均为0。

全量 `uniref50-link-audit-full-v1` 已于 2026-10-23 08:28:33 UTC 在 node-16 / h100-nas COMPLETE。38,840,027/38,840,027条原始记录与Parquet行逐条吻合：cluster/代表accession差异、raw/sequence SHA差异、长度差异、偏移/覆盖错误均为0；RepID、TaxID、`n`缺失均为0。审计重算原始FASTA SHA为 `4942c5c0d3e5eb239e9258b3593033fef9bf245064f54346ef7d4eeb361027ec`，与历史receipt完全相同；3,885个Parquet part均已读取。全量结果 [`full-audit.json`](/nas/nas7/AI4AI/experiments/20261023_uniref50_link_audit_v1/full-audit.json)，脚本和计划在同目录。该结论验收来源声明的 cluster→代表accession 边，不代表cluster全体成员与代表序列相同。

即便全量逐行核验通过，`RepID` 也只建立来源声明的 cluster→代表accession 边。它不证明 cluster 的所有成员都等于该代表序列，不把相同序列升级为跨来源全局身份，也不自动给出 Swiss-Prot/TrEMBL reviewed 状态。
