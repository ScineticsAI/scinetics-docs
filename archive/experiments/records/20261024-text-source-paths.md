# 文本与反应文本原始来源路径及校验矩阵

**状态（2026-10-24 05:41 UTC）**：9 个登记来源的冻结 manifest 合计 8,204 个原始对象；全部逐路径 `stat` 可读、字节数一致，各原始根中按来源格式列举的文件与 manifest 集合无差集。每个现有视图的 G1 全量解析和独立审计已有回执。2026-10-24 另发现 peS2o 的 S2AG 与 S2ORC 同在这 196 个 ZST 中：分别 34,137,540 与 11,063,281 行，历史分母精确闭合；此前“S2AG 原始路径未定位”已纠正。本文只盘点路径和来源完整性，不把实体关联或科学质量算作完成。

[8,204 条逐文件绝对路径与本次存在性/大小检查账本](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-v3/absolute-source-paths.jsonl)和[逐来源差集与 manifest SHA 回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-v3/summary.json)是本次路径核对的正本。来源内容 SHA/EOF 验收依据仍是各自 G1 独立审计，不由本次 `stat` 检查替代。

| 来源 | 精确原始路径（H100 存储域） | G0/G1 验收边界 | 关联缺口 |
|---|---|---|---|
| FineWeb-Edu sample-10BT | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/fineweb-edu-10bt` | 14/14 Parquet、9,672,101 行、28,518,193,415 B；源 SHA、行数和定位独立审计通过；仅该 sample | URL/WARC 和正文提及到实体仍未全量验收 |
| FineFineWeb | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/finefineweb` | 5,220/5,220 JSONL、521,777,947 行、2,383,968,495,019 B；源 SHA/EOF/定位独立审计通过 | Health/Medical 重叠与重复 ID、实体提及待查 |
| PMC Common Pile | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pmc-commonpile` | 17/17 JSONL、4,068,867 行、165,123,099,723 B；源 SHA/EOF 和定位独立审计通过 | PMCID 显式证据边已逐行核验；豆包语义门槛未通过，提及队列暂停 |
| peS2o v3 S2AG + S2ORC | `/nas/nas3/jiaxianyan/RSI-BioMatrix-data/pes2o-v3` | 196/196 ZST、45,200,821 行、119,877,529,563 压缩 B；G1 SHA/EOF 与定位独立审计通过；全量 `source` 分组为 S2AG 34,137,540/S2ORC 11,063,281，12 原始 ZST/36 行分层回读通过 | 两类文档 ID 需分命名空间；跨视图同一论文与语义质量未验收，[修正回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-source-audit-v1.json) |
| PubMed baseline/update | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubmed` | 1,616/1,616 XML、45,381,416 条、502,949,121,207 B；源 SHA/EOF 与记录回环独立审计通过 | 历史 41,088,825 条计数差异待对账；PMID/PMCID/DOI 证据边正在规则投影，更新/删除语义未合并 |
| bioRxiv / Europe PMC | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/europepmc-biorxiv-v1/pages` | 350 页、700/700 响应/回执、349,072 条、1,371,938,313 B；全记录字段回环审计通过；仅摘要页视图 | DOI/来源 ID 证据边已逐行核验；全文未登记在该视图 |
| PubChem 描述文本 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pubchem-descriptions-v1/raw` | 431/431 JSON 页、430,202 annotations、833,034,315 B；本地响应 SHA 与采集回执、逐条回环通过；live API 快照 | linked CID 显式关系虽保留在 G1，跨源分子身份与描述质量待验收 |
| MolTextNet | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/moltextnet/moltextnet.jsonl` | 2,474,584/2,474,584 行、5,415,147,110 B；源 SHA 与 HF revision/LFS 一致，逐行回读通过 | 原始 ID/SMILES 到分子身份及描述质量未验收 |
| USPTO RXN Interleaved | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/uspto/USPTO_RXN_Interleaved/Interleaved` | 4/4 Arrow、1,588,709 行、1,550,850,304 Arrow B；源 SHA 与逐行字段回读通过 | 原始 SMILES 列表可规则投影为参与证据；文本中的反应角色/事实仍需语义判定 |

逐文件路径回执展开下列冻结 manifest：FineWeb-Edu 14，FineFineWeb 5,220，PMC 17，peS2o S2AG+S2ORC 共用 196，PubMed 1,616，bioRxiv 响应/回执 700，PubChem 描述 431，MolTextNet 4（含 README/元数据及主 JSONL），USPTO 6（含 4 个 Arrow 和 2 个元数据）。前七项各自的 `source-manifest.json` 在对应 G1 实验目录；PubChem 和 MolTextNet 同在 `/nas/nas7/AI4AI/experiments/data/20261023_text-source-discovery/g0-manifest.json`，准确绝对路径、manifest SHA、缺失/多余差集均在上方回执。文件级内容完整性结论继承各来源已完成的独立 G1 审计，具体原始回执见[工作清单](../../data/d1-stage-status-20261025/20261025-work-checklist.md)和各[来源页](../../../data_lake/01-source-records/datasets.md)。路径与大小一致不等于原始科学事实或实体关联通过。

原先按目录名查找而误判 S2AG 未定位；现已按原始记录 `source` 字段修正，过程见[原始来源定位记录](20261023-text-source-discovery.md)。

## 当前关联阶段（2026-10-24 05:35 UTC）

| 来源 | G2 显式关联状态 | 下一门槛 |
|---|---|---|
| PMC Common Pile | 4,068,867/4,068,867 行的 PMCID 候选边，16/16 源分片和 bioRxiv 4/4 分片合计 20/20；输入/输出 SHA 与逐行独立审计通过 | 文本提及的豆包语义闸门仍暂停；PMCID 候选不等于论文同一性裁决 |
| bioRxiv / Europe PMC | 349,072/349,072 行的来源 ID/DOI 候选边，4/4 分片；1 个无效 DOI，逐行独立审计通过 | 与 PubMed DOI 的精确键候选连接待 PubMed 全量闭合 |
| PubMed | 直接原始 XML 的文章自身 PMID/DOI/PMCID 与删除目标分型投影 1,616/1,616 文件、45,381,416 行、140,659,802 边生产闭合；旧 G1 列误收参考文献 ID 的 pilot 已隔离 | 全量独立原始 XML 回读进行中；不能先做跨库论文身份合并 |
| peS2o S2AG/S2ORC | 196/196 分片、45,200,821 行按两个来源命名空间投影；输入/输出 SHA 与逐行独立审计通过 | 跨视图同一论文的冲突裁决未做 |
| PubChem 描述 | 431/431 页、430,202 注释、835,698 ANID/CID 边；输入/输出 SHA 与逐行独立审计通过 | ANID/CID 跨源身份与科学描述质量未验收 |
| MolTextNet | 1/1 文件、2,474,584 行、4,949,154 ID/可解析 SMILES 边；14 个 RDKit 无法解析的 SMILES 保留在拒绝账本，独立全量回放和源/输出 SHA 已通过 | 原始描述科学质量仍未判定 |
| USPTO RXN | 4/4 Arrow、1,588,709 行、13,027,827 PID/SMILES 槽边、0 拒绝；独立全量 RDKit 回放与 SHA 验收通过 | 分子在反应中的角色和产物事实仍需人工定义规则/语义验收 |
| FineWeb-Edu sample-10BT | 14/14 G2 分片、9,672,101 行的原生 ID/URL/WARC 证据已逐行独立审计通过 | 仅固定样本；正文实体提及和语义质量仍未验收 |
| FineFineWeb | 5,220/5,220 文件、521,777,947 行 ID/URL/WARC 原生证据；全量输入/输出 SHA 与逐行独立审计通过；重复 ID 165,609,809、额外出现行 211,389,214，同 ID URL/文本 SHA 冲突均为 0 | D1 是否以单份文本保留多领域标签待实验；G2 不自动去重、URL 不直接合并文档 |

2026-10-24 05:41 UTC 对原九来源路径/大小及相关文件集合重跑检查，8,204/8,204 路径可读、大小一致、九源额外相关文件均 0；将 peS2o 来源标签更正为共同含 S2AG/S2ORC，旧 v1/v2 路径回执留证。[v3 逐来源回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-v3/summary.json)。此外邻近目录发现两个独立但部分落地的采集视图，已另列入 66 行主队列，不改变原九来源的 8,204 分母，见[周边原始视图复查](20261024-text-adjacent-views.md)。

## PubMed 压缩原包同源表示补充（执行前方案，05:57 UTC）

九来源当前8,204路径索引以 NAS5 展开的1,616 XML 为 G1 输入，但相邻 NAS6 `foundation-v1/public-batch2/raw/pubmed` 另有1,616个官方 `.xml.gz`，baseline 1,334、updatefiles 282，stat合计70,859,131,199 B。它们是同一 PubMed 来源的压缩交付包，不能再增加一条科学来源队列或与解包XML条数相加。先冻结压缩包逐文件绝对路径、大小与相对 stem，并按 baseline/updatefiles 与 NAS5 XML 做1:1名字配对；独立抽取各分组首/中/尾共6个压缩包，流式解压计算内容SHA与相应已冻结展开XML源SHA比较。若样本通过，只把压缩原包作为原始物理表示补入路径索引，正式全量G0仍需既有下载SHA回执或分批流式解压hash，不以抽样证明1616对内容相同；不为填目录重扫已经全量审计的500GB XML。

05:58 UTC 结果：NAS6 压缩原包 1,616/1,616 文件、70,859,131,199 B，baseline 1,334、updatefiles 282；每一相对文件名均与 NAS5 展开 XML 和已独立验收的 PubMed 原始 XML 生产 receipt 1:1 对应，缺口0。[逐文件压缩路径/展开路径/receipt三元清单](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pubmed-gzip-v1/absolute-source-paths.jsonl)。两分组首/中/尾共6个压缩包流式解压后，字节数与SHA均等于对应展开XML receipt（6/6 PASS），见[抽核回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pubmed-gzip-v1/summary.json)。这证实物理表示存在与样本配对，不证明剩余1,610包内容完全相同；后续可用交付方原始SHA清单或独立后台逐包流式复算做全量配对。已补原始PubMed页和非蛋白路径索引，不新增科学来源队列行。

## PubMed gzip全量同一性试验（执行前方案，05:59 UTC）

问题：NAS6压缩交付包能否逐包无损解压为 NAS5 已独立审计的1,616个XML？判定对每包均要求 gzip 流读至 EOF 且CRC/ISIZE校验无异常、解压字节数等于对应生产 receipt `source_bytes`、解压SHA-256等于对应 receipt `source_sha256`；再以已有 PubMed 原始 XML 全量独立审计PASS为右侧身份依据。任一失败写独立reject，不覆盖原件，不把该包标PASS。全量1616/1616包和baseline/update分母闭合才更新原始来源页。

资源预算：H100 node3有192逻辑CPU，当前系统load约28/192、可用内存约1.8TiB；NAS6为只读网络源（该挂载剩余769G，本任务不向其写入），总压缩输入70.86GB、预计流式解压输出约502.95GB但只计算哈希不落盘，NAS1仅保存每包小回执。先16个互斥worker、CPUQuota1600%、MemoryMax32GiB，按前100包的有效MB/s与NAS6读取/其它任务状况评估；若吞吐退化或共享盘受到影响，降低并发至8而不改变分母。样本6包已通过，仅用作实现pilot。由user systemd持久托管，代码/单元SHA、启动时间、PID写本记录；每包原子写回执，恢复时核对压缩文件大小/mtime_ns、右侧receipt SHA和已产生回执，未闭合或来源改变的包重做。最终独立finalizer枚举1616包回执及其压缩SHA/解压SHA、分组和reject差集；本轮不新增科学来源行。

05:59:45 UTC 正式服务 `pubmed-gzip-full-identity-audit.service` 已启动（H100 node3，PID 2539323，16 worker，CPUQuota1600%、MemoryMax32GiB、nice5，user systemd/linger，失败最多每小时重启3次）。规则代码 SHA-256 `382779e97fbb122eb5779ec8aadba3712866f7c40f6899e211840a979b56b53d`，unit SHA-256 `624e3334136035f34d8bea0ea2a9d374cc055726487af2a64416f6d636f18e1c`。首包 `baseline/pubmed26n0001.xml.gz` 单独pilot已读gzip EOF且解压SHA/字节与展开receipt一致；正式运行逐包原子回执写入 `path-audit-pubmed-gzip-v1/full-audit/receipts`，异常隔离在同目录`rejects`。每100包进度从journal观察，完成前原始页只保持“6包抽样通过”表述。

06:01:33 UTC worker全量完成：1,616/1,616包中正式执行1,615、复用启动前已验过且stat/右侧receipt未变的pilot回执1，reject0，108.6秒；每包完整读取gzip流至EOF并检查CRC/ISIZE，记录压缩SHA、解压字节和SHA，与 NAS5 原始 XML 独立审计来源回执逐包等值。[工作汇总](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pubmed-gzip-v1/full-audit/worker-summary.json)。06:01:55 UTC 独立finalizer枚举1,616/1,616回执，复核压缩stat、展开receipt文件SHA、相对名与解压SHA/字节、reject差集0：baseline1,334、updatefiles282；压缩70,859,131,199 B→解压502,949,121,207 B，全部闭合，[独立最终回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pubmed-gzip-v1/full-audit/independent-finalizer.json)。finalizer代码 SHA-256 `4ffbb0bc1f17d5a2b7f2f710c3bde2aab46650e5f10e7abc2e61aa12616c14ee`。因此压缩原包与展开XML在此次冻结快照中全量内容同一性PASS，仍只计一个PubMed科学来源。原始PubMed页和路径索引已由“6包抽样”改为全量闭合。

## PMC CommonPile 压缩交付包与展开JSONL（执行前方案，06:02 UTC）

邻近目录 NAS6 `foundation-v1/pmc-commonpile-v1/raw/data` 有17个 `.jsonl.gz`（既有仓库 revision `648b8cfc93953ca0663a9c96a8d842a91b98fb64`），而九来源路径账本仅列NAS5展开的17个 `.jsonl`。交付方 `audit.json` 已声明17包上游SHA与gzip CRC/所有JSONL行检查PASS，G1独立审计已对NAS5展开JSONL做源SHA。先冻结17个压缩包绝对路径、上游SHA/字节及展开配对，从既有G1 receipts提取17个右侧SHA/字节；再由独立流式程序逐包读 gzip 至EOF，计算压缩SHA和解压SHA/字节，同时与两侧既有审计账本核对。17/17且无错误后，将它作为同一PMC来源的另一物理表示补路径索引/原始来源页，不新增队列行或论文数量。任务只读约45.31GB压缩输入、解压约165.12GB进入哈希不落盘；node3当前其它PubMed任务已完结，先8个互斥worker、CPUQuota800%、MemoryMax24GiB，避免NAS6与其他任务竞争，监测首8包有效吞吐与错误。结果保留逐包回执，失败不覆盖原件。

06:03:16 UTC 已启动持久服务 `pmc-commonpile-gzip-identity-audit.service`，node3 PID2549740，8 worker、CPUQuota800%、MemoryMax24GiB、nice5；代码 SHA-256 `e9941a7868056f860c3fca2e364001264ec0bb40545a40323afdc8563d6b7775`，unit SHA-256 `e0e634ea9098f2d71fe17c9118a919f9b9e817abae285eb037c44a5aa9d9b3a5`。每包独立原子回执与reject位于 `path-audit-pmc-gzip-v1`；失败至多每小时重启3次，完成前不改原始来源同一性结论。

06:05:32 UTC PMC压缩表示全量worker完成17/17、0 reject，压缩45,310,660,997 B→展开165,123,099,723 B，135.8秒；17包各自上游SHA与原 `audit.json` 一致、gzip EOF/CRC通过，解压SHA/字节等于已独立审计G1展开来源receipt，[工作汇总](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pmc-gzip-v1/worker-summary.json)。06:05:38 UTC 独立finalizer枚举17/17原子回执、上游audit、G1展开receipt、路径与总字节，差集0，[最终回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pmc-gzip-v1/independent-finalizer.json)；finalizer代码SHA-256 `018f5e24cac9c088b9e697c63be11865d65245e1bd91db18efe39b0ef892e6ef`。路径索引和PMC raw来源页已补压缩同源表示；67行队列分母不变。
