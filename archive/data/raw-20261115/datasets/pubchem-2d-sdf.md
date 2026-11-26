# PubChem 全量 2D SDF

化合物结构/属性。当前范围是 2026-09-11 从 PubChem Compound `CURRENT-Full/SDF` 动态目录取得的本地冻结集合；它不是已证实的原子发布快照，也不是可直接训练的数据。

| 项目 | 当前记录 |
|---|---|
| 原件 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/pubchem/compound-full-2026-09-11`：359 件 gzip，116,564,471,565 B；359/359 当前 SHA-256 与下载回执一致。[第 01 层回执](/nas/nas8/users/wzc/audits/d1-l1-pubchem2d-20261025/final-receipt.json) |
| 工作视图 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-2d`：359 件 SDF，955,007,325,198 B；359 件 gzip 均完整读取至 EOF，CRC 与展开内容逐字节核对通过；逐件展开 SHA 与 G1 输入一致。[第 02 层独立验收](/nas/nas8/users/wzc/audits/d1-l2-pubchem2d-20261025/acceptance.json) |
| 第 01 层状态 | `READY_LOCAL`，仅证明已下载原件的本地完整性。官网当前同名文件有更新；未留存 9 月 11 日官网 MD5 清单，不能称为 `READY_PUBLISHER`。 |
| 原生记录 | 当前 G1 已对 359 件展开 SDF 做全量核对，得到 124,664,206 个记录定位；42,525 条仍需结构审查。 |

旧 `354/359` 是 v9 解析进度，v10 完成剩余五件；它不是官网交付分母。第 02 层仅对这 359 件已登记本地 gzip 到当前展开 SDF 的字节映射记为 `READY_VIEW`。2026-10-25 22:38 UTC 独立终审核对 359 件双向清单与 955,007,325,198 B 展开内容；GNU gzip 另重放首、中、末 3 件、7,168,944,970 B。9 月 11 日官网 MD5 清单、42,525 条结构待审记录、跨快照化学身份和 SFT 准入仍分别待验。
