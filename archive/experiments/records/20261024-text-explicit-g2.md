# 六类文本与反应数据的显式字段关联

**状态（2026-10-24 05:35 UTC）：peS2o、PubChem 描述、FineWeb-Edu、FineFineWeb、USPTO 和 MolTextNet 的显式字段投影均已全量独立审计。** 从已独立通过 G1 的来源原生字段生成有原始记录定位的候选边；这些边不证明语义提及、化学反应角色或跨库实体同一性。PubMed/PMC/bioRxiv 另见[文献标识桥](20261024-text-identifier-bridge.md)。

| 来源 | 可靠字段与候选边 | 禁止推断 | 预期范围 |
|---|---|---|---|
| peS2o v3 S2AG + S2ORC | 逐条 `source` 分别映射 `document_id` → `s2ag_document_id` 或 `s2orc_document_id`；元数据 `sha1`、`oa_url` 只留作来源证据 | 两种 ID 不自动合并为同一论文；不从 URL 猜 DOI | 共用 196 G1 分片；S2AG 34,137,540 行 + S2ORC 11,063,281 行 |
| PubChem 描述 | `linked_records.CID[]` → PubChem CID，保留 ANID、页、annotation 序号、JSON Pointer；`RefChemID` 不按 CID 处理 | 描述来源的化学事实与属性质量未验证；不把不同 CID 合并 | 431 原始响应页、430,202 annotations |
| MolTextNet | `id` →来源记录 ID；`canonical_smiles` 用 RDKit 检查可解析性并生成候选标准结构键，保留原 SMILES 和版本 | 不把来源声称的 canonical 当成唯一实体身份；解析失败保留拒绝账本 | 2,474,584 JSONL 行 |
| USPTO RXN Interleaved | `pid` →反应来源 ID；`molecules.smiles[]` 按原列表槽位检查并指向候选分子结构 | 不指定反应物/产物/试剂角色，不从自由文本猜产率和步骤 | 4 Arrow、1,588,709 行 |
| FineWeb-Edu sample-10BT | `source_id` →来源文档 ID；`url`/WARC path 作为网页快照定位证据 | 相同 URL 不直接并为同一文档；仅覆盖 sample，不当作 FineWeb-Edu 全库 | 14 G1 Parquet、9,672,101 行 |
| FineFineWeb | `global_id` →来源文档 ID；`url`/WARC path 作为网页快照定位证据；重复 ID、跨域重叠建冲突账本 | 不静默去重 Health/Medical，不把相同 URL 当实体等价 | 5,220 G1 Parquet、521,777,947 行 |

产物的同一条来源记录可有多条有类型的候选边。以下为已提交 G2 Parquet 的真实首行例子，均保留 `source_file` 和 `source_ordinal`，因此可以回到原始记录核查：

| 原始定位 | 产物中的候选关系 | 含义边界 |
|---|---|---|
| peS2o `train-0000-of-0136.zst` 第 0 行 | `explicit_document_id → s2ag_document_id:25228287` | 由该行的 `source=pes2o/s2ag` 决定命名空间；不能当 S2ORC ID。 |
| PubChem 描述 `page-0001.json` 第 0 条注释 | `pubchem_anid:756184` 与 `explicit_linked_record → pubchem_cid:180` | ANID 是注释身份，CID 是发布方显式链接的化合物；描述内容未做事实核验。 |
| MolTextNet `moltextnet.jsonl` 第 0 行 | `moltextnet_id:1` 与 `parsed_structure_candidate → canonical_isomeric_smiles:Cc1cc(-n2ncc(=O)[nH]c2=O)ccc1C(=O)c1ccccc1Cl` | 只说明 RDKit 能解析并标准化来源 SMILES；不把文本描述判真。 |
| USPTO `data-00000-of-00004.arrow` 第 0 行 | `uspto_pid:US20070287696A1_22` 与第 0 个 `untyped_molecule_candidate → CO` | `CO` 是该反应记录中的一个 SMILES 槽，不标反应物/产物角色。 |
| FineFineWeb `biology/biology_000000.jsonl` 第 0 行 | 原生 ID `webtext-fineweb__CC-MAIN-2020-29__0__224148163`，并保留 URL、WARC path、文本 SHA | URL 与 WARC 是来源快照证据，尚未抽取网页内的分子或蛋白实体。 |

执行次序：先 peS2o、PubChem 描述、MolTextNet、USPTO 这四类科学/结构来源，各做含缺失/无效字段的固定试样、独立回源验收后，再全量；FineWeb-Edu 固定样本随后做；FineFineWeb 先测定固定四域文件吞吐与重复 ID 分布，再按真实有效吞吐和 NAS1 余量扩展 5,220 个互斥分片。每个分片必须保留输入文件 SHA/G1 行数、输出 SHA、有效/拒绝/空字段分母；每个来源要闭合 manifest 文件集合与总行数，独立复读与回源抽核通过后才可标记 G2 全量完成。意外多键、无效 SMILES、重复 ID 只形成证据或冲突，不能被自动抹去。

CPU 工作按 H100 存储域就近放置；NAS1 预留 2,500 GiB，若空间或吞吐门槛不符暂停扩展。需要语义判断的自由文本、文献实体提及与反应角色不纳入规则产物；豆包 PMC 队列在现有语义门槛未过之前保持暂停，不因算力闲置扩展。模型调用预算与质量结果独立记录。

FineFineWeb 的原生 ID 冲突对照在独立全量行审计通过后才启动：对全部 521,777,947 行按 `source_native_id` 做精确分组，仅输出重复 ID 账本，计数额外出现的行、跨领域 ID、相同 ID 下 URL 或文本 SHA 不一致的 ID。分组不删除、不合并任何源记录；固定试样四域 400,000 行的试验为 400,000 个不同 ID、0 个冲突，只证明实现可运行，不能外推全量冲突率。正式计算在 node3 限定 32 CPU 核与 400 GiB cgroup 内存，写盘前要求 NAS1 可用空间至少 2,500 GiB；回执包含全量行分母、重复账本 SHA、冲突计数和固定样本，失败则保留日志并从未提交的临时产物恢复。

## Attempt 与证据

- peS2o 原始分组修正：[全量 196 文件/45,200,821 行按 source 复算及 12 ZST/36 行分层原始回读回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-source-audit-v1.json)。原“仅 S2ORC，S2AG 缺路径”判断已隔离；规则 v2 在 `train-0000` S2AG 1,046,455 行及 `train-0030` S2ORC 5,029 行各产生同数文档 ID 候选边，0 拒绝，输出 `science-g2-pilot-pes2o-v2`；仍需独立逐行边复核后全量。
- 其余来源待填：固定试样、全量 run ID、代码/manifest 哈希、输出与独立审计回执。

- `science-g2-production-v1`：H100 node3 的 `pes2o-explicit-g2.service`（16 worker）和 `pubchem-description-explicit-g2.service`（8 worker）于 05:12:26 UTC 启动，代码 SHA-256 `d00dd5643bc14ce71dafdc943f86ea459dbf5ef862400ccc7858f5c9b1b8dc7a`，结束为成功退出。peS2o **196/196 分片、45,200,821/45,200,821 行、45,200,821 条按 S2AG/S2ORC 分命名空间的文档 ID 边、0 拒绝**；PubChem 描述 **431/431 页、430,202/430,202 annotations、835,698 条 ANID/CID 显式边、0 拒绝**。完整输入/输出 SHA 和行级边于 05:13:34 UTC 独立复读通过；[全量审计回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/science-g2-production-v1/independent-audit.json)。LinkedRecords 只表示发布方给出的 CID 引用，不证明描述事实的准确性。
- 网页 `web_g2.py` 固定试样：FineWeb-Edu 1 文件/726,000 行，FineFineWeb Biology/Chemistry/Health/Medical 各 100,000 行，均无空 ID/非法 URL；独立逐行字段回读 1,126,000/1,126,000 相同，[试样回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/web-g2-pilot-audit.json)。05:14:02 UTC 已启动 H100 node3 `fineweb-edu-explicit-g2.service`（8 worker）和 `finefineweb-explicit-g2.service`（24 worker）；代码 SHA-256 `57718813f4142c856aa1d95c07fdbe2b41cf6a257c78d0a867e7d91c88ff0a26`，NAS1 输出 `web-g2-production-v1`，每文件有源/输出 SHA 与失败恢复 receipt。FineFineWeb 于 05:17:25 UTC 闭合 5,220/5,220 文件、521,777,947/521,777,947 行，空 ID 与非法 URL 均为 0；`finefineweb-independent-audit.service` 自 05:17:20 持久运行，将全部 G1 输入与输出逐行和 SHA 复核，通过前不标记关联验收。网页身份只保留原生 ID 与 URL/WARC 字面证据。

- FineWeb-Edu sample-10BT 于 05:14:15 UTC 完成 14/14 分片、9,672,101/9,672,101 行；原生 ID/URL/WARC 字段可用行 9,672,101，空 ID 与非法 URL 0。05:15:11 UTC 独立重算 14 对源/输出 SHA，逐行对照 9,672,101/9,672,101 行相同，[全量审计回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/web-g2-production-v1/fineweb_edu-independent-audit.json)。仅限 sample；未把相同 URL 合并。
- USPTO 单 Arrow pilot 397,178 行、3,257,417 条 PID/SMILES 槽位候选边、0 拒绝；固定种子加首中末 128 条记录/949 个 SMILES 独立回算 RDKit canonical SMILES 相同，[pilot 审计](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/uspto-pilot-audit.json)。05:14:49 UTC 启动 `uspto-explicit-g2.service`，4 worker，同一 pilot 目录接续其余 3 个互斥 Arrow 文件；已闭合的第一个文件重启时会复核源/输出 SHA，不重算。05:17:44 UTC 正式产物闭合 4/4 文件、1,588,709 行、13,027,827 条 PID/SMILES 槽位边、0 拒绝；05:18:02 启动 `uspto-independent-g2-audit.service`，独立逐行 RDKit 重算和输入/输出 SHA 复核进行中，通过前不标记 G2 全量验收。
- MolTextNet 的 2,474,584 行单文件 pilot 实际覆盖全量，因每行 RDKit 解析而持续运行；`moltextnet-explicit-g2-finalize.service` 和 `moltextnet-independent-g2-audit.service` 于 05:18 UTC 持久托管 pilot 完成后的分母闭合和独立逐行复核，输出目录 `science-g2-pilot-moltextnet`。运行时没有调用 Codex 对单条数据清洗。
- FineFineWeb 的 5,220 文件/521,777,947 行于 05:20:42 UTC 完成独立逐行和输入/输出 SHA 复核，[全量审计回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/web-g2-production-v1/finefineweb-independent-audit.json) PASS，原生 ID 与 URL 可用行 521,777,947，非法/空值 0。不同领域可能包含同一原生 ID；`finefineweb-native-id-conflicts.service` 于 05:20 UTC 托管精确重复与跨域冲突账本任务，未用相同 ID 自动合并来源记录。
- USPTO 于 05:20:52 UTC 完成独立全量 RDKit 重算：4/4 Arrow、1,588,709/1,588,709 行、13,027,827/13,027,827 条 PID/SMILES 槽位边、0 拒绝；源/输出 SHA 和每条边精确相同，[全量审计回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/science-g2-pilot-uspto/uspto-independent-audit.json) PASS。边是无反应角色的参与候选，不产生反应物/产物裁决。
- MolTextNet 于 05:21:19 UTC 闭合 1/1 原始 G1 文件、2,474,584/2,474,584 行、4,949,154 来源 ID/可解析 SMILES 候选边。14 条 SMILES 不能被当前 RDKit 解析，保留原值和原始行定位于拒绝账本，不能据此直接认定源数据化学错误；`moltextnet-independent-g2-audit.service` 正逐行重算，完成前仍未验收。
- FineFineWeb 冲突账本第一次启动于 05:20:52 因 DuckDB `COPY` 参数绑定顺序反转而失败，未产生提交产物；日志保留。修正后代码 SHA-256 `7c0801be4109403759e2a61edface6cd8805981de75659ea187f6922ecc42a5c`，05:21:22 UTC 重启运行；内存上限 400 GiB，NAS1 剩余空间低于 2,500 GiB 会在开始前拒绝新任务。
- FineFineWeb 原生 ID 精确冲突账本于 05:28:44 UTC PASS：[全量计数、23 GiB 重复 ID 账本 SHA 与样例回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/finefineweb-conflict-audit-v1/summary.json)。521,777,947 行中有 **165,609,809 个出现超过一次的原生 ID、211,389,214 个额外出现行**；165,609,112 个重复 ID 横跨领域标签，同一 ID 下 URL 不一致数 **0**、文本 SHA 不一致数 **0**。由此可推断这些额外出现多为同一文本的多领域收录，D1 压缩可以比较“单份文本 + 多领域标签”的表示；该推断尚未证明网页内容的科学质量，本 G2 仍保留所有来源出现记录而没有删除行。另有 697 个重复 ID 未跨领域，也被账本保留。
- 05:29:59 UTC 从账本中重复次数最高的 20 个 ID 独立回查 5,220 个 G2 输出文件，合计 100 个来源出现；逐 ID 的出现数、领域最小/最大值、URL 最小/最大值与文本 SHA 最小/最大值都与账本一致，[样本回查回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/finefineweb-conflict-audit-v1/independent-sample-audit.json)。这只验证样本账本记录；全量计数由上方精确分组产生。

- MolTextNet 独立全量回放于 05:35:22 UTC PASS：1/1 G1 文件、2,474,584/2,474,584 行、4,949,154/4,949,154 条来源 ID/可解析 SMILES 边；14 条 RDKit 无法解析的 SMILES 与拒绝账本逐条一致，源/输出 SHA 相同。[审计回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/science-g2-pilot-moltextnet/moltextnet-independent-audit.json)。这仍不验证自然语言描述的化学准确性。
