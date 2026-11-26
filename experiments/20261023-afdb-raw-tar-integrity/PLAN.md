# AlphaFold 原始归档 source.tar 内容完整性全量核验

## 问题与边界

已登记的 AlphaFold 原始归档三机对象视图共有 1,520 个 `download.json` / `source.tar`，合计 74,236,965,376 B；1,520 份下载清单均声明 SHA256，但现有记录仅对24个确定性样本重算内容SHA。本实验按冻结清单全量读取每个 `source.tar` 并重算SHA256，与对应 `download.json.sha256` 比较，检查读取前后stat稳定、完整读取到EOF并保留逐文件回执。

只闭合原始归档对象字节完整性/声明哈希；不解析tar内结构、不验证AFDB accession语义、不把原始归档与恢复视图重计为独立来源，也不推断实体身份、质量或训练准入。恢复视图不纳入本次重复读。

## 计划验收

- 冻结NAS2/3/4三个原始 `objects/` 根下全部complete对象清单：数量1,520、物理字节74,236,965,376；路径唯一，download.json SHA声明完整，源stat和声明字节逐项匹配。
- 每个source.tar完整流式读至EOF，重算SHA256；保留实际SHA、声明SHA、match、字节数、耗时和源前后stat。
- 以互斥文件清单分片托管CPU worker；断点续跑只接受文件stat、预期SHA与任务manifest均绑定且COMPLETE的回执。
- 独立抽核预先固定样本：独立重读样本source.tar复算SHA，与全量receipt及download.json声明三方一致；全量receipt分母、路径唯一和字节总数闭合。

## 实际执行与结果

冻结清单由node16读取三棵NAS2/3/4对象树完成：1,520条、74,236,965,376 B，manifest内部SHA256 `d7d7991131f3de819e770e66192dbb94ba58ecd955d575b1e811d9cd325dd2f5`，manifest文件SHA256 `211a175611cc0fb4e88137ab087179c838c983c904426749300b1e78c01f4316`。node3曾尝试同一只读冻结但在NFS目录遍历处等待（`nfs_wait_bit_killable`），无输出文件后终止；源数据未改。node16的固定6文件试读覆盖每机中位和最大文件，共4,349,128,704 B，4 CPU executor run `afdb-original-tar-sha-pilot-v1` COMPLETE，6/6哈希匹配，报告吞吐约1.744 GB/s（小样本与页缓存会影响，不能解释为稳定物理NAS带宽）。

全量任务由node16 4 CPU executor run `afdb-original-tar-full-sha-v1`托管，exit 0；1,520/1,520源文件完整读至EOF，所有SHA256与各自download.json声明一致，0 mismatch / 0 error；74,236,965,376 B，运行报告25.887秒。吞吐受数据页缓存影响，不以此估计冷缓存带宽。

独立审计run `afdb-original-tar-sha-audit-v1` COMPLETE，exit 0。独立回执[JSON](/nas/nas1/shared/wzc-afdb-raw-tar-integrity-20261023/independent-audit-v1.json)确认1,520唯一路径与receipt集合相同、全量源stat一致、1,520条声明哈希一致；每机分层抽取8个、共24个source.tar独立重读4,651,355,136 B，24/24再次匹配。普通托管输出和逐文件receipt位于`/nas/nas1/shared/wzc-afdb-raw-tar-integrity-20261023/production-v1/`。

**结论**：全量原始归档对象字节SHA验收通过。tar成员是否完整、是否含预期坐标记录、内部坐标是否可解析，以及其accession到实体的映射均未在本实验验收；恢复视图也未重复扫。
