# 蛋白/结构原始对象发现与 G0 对账

## 当前观察

**状态更新（2026-10-23 UTC）**：原始归档 source.tar 全量内容SHA已在[独立实验正本](../../../experiments/20261023-afdb-raw-tar-integrity/PLAN.md)完成：1,520/1,520对象、74,236,965,376 B全部读取到EOF，实际SHA与download.json声明一致；独立receipt/stat复核及24个大小分层样本复读通过。该结论仅验收原始归档字节完整性；tar成员及坐标、跨原始/恢复对象内容重复验证仍按各自范围处理。

2026-10-23 UTC 在 H100 `h100-nas` 直接盘点 AFDB 原始归档对象树，未通过 D0/派生视图筛选。三棵原始对象树合计 1,520 个 `download.json` 清单，均声明 complete；对应 `source.tar` 均存在，物理字节与 manifest 声明字节一致，每条清单均有 SHA 字段，JSON 解析错误、缺失 tar 和字节不匹配均为 0。当前已核实三机分布：

| 来源视图 | manifest / tar 数 | `source.tar` 实际字节 | complete | 缺失 / 长度差 / manifest 错误 |
|---|---:|---:|---:|---:|
| 原始 AFDB NAS2 | 772 | 28,680,186,368 | 772 | 0 / 0 / 0 |
| 原始 AFDB NAS3 | 472 | 18,346,061,312 | 472 | 0 / 0 / 0 |
| 原始 AFDB NAS4 | 276 | 27,210,717,696 | 276 | 0 / 0 / 0 |
| **合计** | **1,520** | **74,236,965,376** | **1,520** | **0 / 0 / 0** |

上述是文件清单与文件长度对账；独立重读三份 original manifest 后确认 1,520 个路径唯一，SHA 声明 1,520 个且跨机重复 SHA 组为 0。全量 tar 内容 SHA 尚未重新读取，不能把“有 SHA 字段”解释为本轮重算内容 SHA。original 与 restore 之间的 cross-view SHA 重复对账仍待恢复视图闭合。

恢复编码对象作为原 AFDB 来源的恢复视图单列，不与原始归档当作新的上游来源重复相加。三棵恢复视图已全部闭合：NAS2 40,378条/1,272,693,367,296 B；NAS3 19,008条/637,208,997,888 B；NAS4 46,430条/1,274,184,879,104 B。105,816条均为`complete=true`，tar存在，声明和实际长度一致；缺失、长度差和manifest错误均为0。

独立跨视图审计共重新枚举 107,336 个原始/恢复对象路径，manifest与实时路径/状态/大小逐项一致，所有 SHA 字段存在；原始视图与恢复视图之间及各机之间 SHA 声明重复组为0。24个确定性样本（每视图4个）全内容重算 SHA 与 manifest 一致。当前三个恢复树 physical bytes 合计3,184,087,244,288 B；这比旧 heartbeat 所记2,918,244,763,648 B高265,842,480,640 B，尽管tar数量与历史的105,816条相同，故应保留字节差异并继续查计划版本/字节定义。旧文档中的“73,101 pending”是计划状态，不是这三棵树中已落盘tar的物理分母。本轮尝试读取控制面manifest所在 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/afdb-v4-full/restore-encoded-v1/` 被Permission denied，故pending任务ID清单及其分母仍待数据owner提供可读路径；不据此把AFDB恢复整体任务标成完成。

## 与历史登记差异

原始归档页历史登记“48 个公开包、122.78 GB”不是当前三机对象树的逐项文件分母。本次实际发现 1,520 个对象清单 / tar，当前字节合计 74,236,965,376 B。48 与 1,520 属不同的对象单位；在上游 package 级 manifest 未重新对齐前，不将它们视为互相矛盾的同一统计，也不沿用旧 122.78 GB 作为当下目录字节数。

## 托管任务与证据

- run ID：`afdb-objects-current-g0-v1`，executor node-3 / `h100-nas`，CPU 8，无 GPU。
- 固定输入为 NAS2–NAS4 的原始归档与恢复视图六个 `objects/` 根；脚本 SHA256 `5da72080cdbe716829ddcd2178b32312d5f34294a32618a05e11f427b28a80ff`。
- 输出/运行回执目录：`/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/afdb-objects-current-g0-v1/`。node-3 原任务在NAS3 restore manifest处理时陷入NFS wait，executor run按USER_STOP结束；其NAS2与original输出可用，NAS3/4恢复视图由新任务补全。补跑 `afdb-restore-views-34-g0-v1` 在node-16完成NAS3/4目录，CPU4、约21.2秒。独立审计 `afdb-object-views-independent-g0-v1` 在node-16 COMPLETE，CPU4、32.88秒；JSON SHA256 `00171de2f8bdf65ee345e0e9d36e22e0a421353aa3231cdcaf797bc1251b7229`，路径 `/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/afdb-object-views-independent-g0-v1/independent-afdb-g0-audit.json`。独立结果为107,336行、107,336个唯一路径、SHA字段107,336、跨视图重复SHA组0、24/24样本全内容哈希一致，pass=true。NAS3/NAS4补跑脚本SHA256 `f3b9f12846f419376d00b00be52ecf4951f65f13d2544a73f6a3d7e1c27298f0`。
- 旧来源登记位置见 [AlphaFold 原始归档分片](../../data/raw-20261115/datasets/alphafold-original-archives.md) 与 [AlphaFold 恢复原包](../../data/raw-20261115/datasets/alphafold-restored-archives.md)。AFDB50 三张原始表仍未定位；`afdb-cluster-reuse-v1` 等加工根不是原始三表替代物。

## 后续验收

1. 已闭合NAS2/NAS3/NAS4恢复视图对象清单、状态与文件长度；待数据owner开放控制面manifest，才能把105,816个现存完成对象与计划待办ID分母精确对账。
2. 原始视图的全量source.tar SHA声明核验已在[独立实验记录](../../../experiments/20261023-afdb-raw-tar-integrity/PLAN.md)通过。原始/恢复视图间内容SHA重复关系尚未全量重算；此前的SHA声明去重与24样本复核不是内容重复的全量证明。
3. 完成全量目录/manifest/receipt 分母对账后，更新原始页、任务清单及独立审计回执；仅标记来源解析阶段，不推断跨来源蛋白实体身份。
4. 另行定位 AFDB50 原始 v3 三表。只检查精确原始路径及上游清单，不用派生 cluster reuse 索引填补缺口。
