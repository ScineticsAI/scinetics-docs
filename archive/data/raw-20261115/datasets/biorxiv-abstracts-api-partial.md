# bioRxiv 官方 API 摘要采集快照

这是 bioRxiv 官方 API 的月窗原始响应视图，用来建立可回源的预印本摘要和 DOI/version 候选记录。它与 [bioRxiv / Europe PMC](biorxiv-europe-pmc.md) 分开保留来源定位。**当前 READY 只对本次捕获的 API 响应快照成立，不等于发布方不可变全集、全文或可直接用于 SFT。**

| 项目 | 当前核验结论（2026-10-25 UTC） |
|---|---|
| 登记范围 | 2013-11-01 至 2026-09-10 的 155/155 个计划月窗；16,095 个原始 JSON 响应页，共 1,081,549,562 B。旧 308 页保留在原始目录，新采 15,787 页另存，不将旧 308 页再相加一次。 |
| 原件位置 | 旧页：`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/biorxiv-abstracts-v1/raw`；新页：`/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/increment-pages`。冻结 SQLite `pages.source_path` 逐页记录绝对路径、字节、SHA-256、窗口、游标和行数。 |
| 第 01 层 | `READY_LOCAL`，限上述捕获快照。原始页逐页字节/SHA 与 155 个窗口的分页分母均有[固定回执](/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/checkpoints/windows-155-pages-016095-rows-000480700-verified-v2/checkpoint-receipt.json)及[独立审计](/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/checkpoints/windows-155-pages-016095-rows-000480700-verified-v2/independent-audit.json)；API 动态响应没有发布方不可变包哈希。 |
| 第 02 层 | `DIRECT_INPUT`。G1 构建器直接打开上述两处原始 JSON；独立审计重新读取原始页。SQLite 是原生字段/locator 加工侧表，不是原件副本。[构建器](/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/build_sidecar.py)、[独立审计器](/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/independent_audit.py)。 |
| 第 03 层 | `READY_SCOPE`，限本次 16,095 页：480,700 次原生记录出现，480,603 个 DOI+version 字面键；92 个重复键组、97 次超额出现，189 次重复组中的出现都保留原件 locator 并标 review。82 组字段相同、10 组字段有差异；`source_path + row_ordinal` 可直接回查原始 JSON。 |
| 第 04 层边界 | DOI/version 只是本来源的候选身份。与 Europe PMC、期刊版之间的 `same_as`、摘要文本/版本科学身份和 SFT 准入仍需分别验收。 |

旧 308 页原采集 `status.json` 曾因第 308 页重复 DOI/version 而暂停；该目录及其历史回执不变。[旧页路径和 SHA 冻结清单](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/biorxiv-abstracts/absolute-source-paths.jsonl)仍可追溯。新快照已把旧页与新增页一并审计，重复字段差异没有被去重覆盖。

本次各月 API 响应采集时间不相同，因此“155/155”只表示**登记计划窗口已捕获并核验**，不能推断某一时刻 bioRxiv 全库的不可变镜像。[最终交接回执](/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/final-handoff.json)记录捕获与语义边界；HTTP 短暂重试只从 2026-10-25 15:41 UTC 的观测重启后记录，不据此宣称此前无重试。
