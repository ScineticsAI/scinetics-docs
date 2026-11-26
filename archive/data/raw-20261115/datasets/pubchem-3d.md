# PubChem 3D 单构象

3D 分子构象。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 冻结原件 | NAS6 2026-09-12 `compound-3d-01conf` SDF gzip 7,127 件、178,380,513,687 B；按已登记 manifest，不加推算的 36 个文件名。 |
| 第 02 层选用视图 | 6,843 件 NAS4 原安装 SDF 与冻结 gzip 解码字节一致；另 284 件原安装文件是不同时间的内容，改用 NAS4 `d1-pubchem3d-sep2026-frozen-correction-20261025` 独立视图。选用视图共 7,127 件、738,654,151,798 B，合并独立终审 `READY_VIEW`。[合并终审](/nas/nas8/users/wzc/audits/d1-l2-pubchem3d-failures-20261025/combined-independent-finalizer.json)。 |
| 第 03–04 层选用范围 | 新 September 查询索引 7,127 分片、101,868,033 原生记录，101,865,197 accepted、2,836 review；284 件重解析的全部源偏移/长度/SHA/CID 经独立回读，6,843 件只在原包→旧安装视图等值时复用旧 G1。[独立拓扑回执](/nas/nas8/users/wzc/audits/d1-topology-pubchem3d-sep284-20261025/release-overlay-independent-audit.json)。旧 October 安装索引 101,868,439 行保留作历史，不是本次 September 统一入口。 |
| 身份与用途 | 2D–3D 化学身份、立体/构象语义、2,836 条 review 和训练准入继续按任务验收；此处只说明来源内原件、视图、记录和查询的技术回源。 |

2026-10-25 来源范围复核：按 25,000 CID 文件名网格推导出的 16 个区间、36 个 `.sdf` 路径，均不在冻结的 **7,127 件上游压缩包 manifest** 中；同名 `.sdf.gz` 在已安装归档及定向搜索范围内也未找到。因此 36 是**未登记的推导路径**，不是已登记原件缺失；900,000 是文件名覆盖的 CID 槽位，不是缺失分子数。[逐路径与检索边界回执](/nas/nas8/users/wzc/audits/d1-topology-pubchem3d-lazy-20261025/gap-extended-local-search.json)保留可复核清单。本次 September 7,127 件统一入口使用隔离 overlay：6,843 件等值旧视图与 284 件重建视图逐件绑定冻结 gzip；按 CID/来源记录延迟回读原 SDF 并逐次核 SHA。[查询回执](/nas/nas8/users/wzc/audits/d1-topology-pubchem3d-sep284-20261025/query-smoke.json)覆盖两组。旧安装索引的 613 条接受记录抽样均为 V2000，属于历史范围证据；新入口的 2,836 条 review 不升结构坐标 READY。

**下一步**：核验 2D/3D 发布版本关系、CID 跨源身份与训练隔离；September 冻结 7,127 项的原件→选用视图→G1→来源内拓扑已闭合，外部消费者必须显式采用新 overlay；回执见上表。抽样与 16-worker 基准、失败隔离和磁盘门槛见[非 LLM 化学源规则解析实验](../../../experiments/records/20261023-non-llm-chemistry.md)。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
