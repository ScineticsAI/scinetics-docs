# PubChemQC JCIM2017 B3LYP 原始归档回查

## 问题与判定方案

历史化学台账只登记 NAS5 的 PostgreSQL 解包目录，不能用目录存在证明原始归档仍在。只读检查数据文档、旧解包控制清单、各 NAS 可达目录和上传回执，以归档的**绝对路径、字节数、mtime、完整 SHA-256**冻结 G0；将接收的 tar.xz 与其解包视图分开。若哈希和回执不一致，保持原包身份未验收；即使一致，也只证明集群收到的历史原包字节未变，若没有发布方单独校验值，不能声称官方内容哈希已核。此项不启用原 PGDATA，不做分子记录 G1 或科学语义判定。

## 证据与结果

旧解包控制清单 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/control-v1/manifest.jsonl` 中，`dataset=pubchemqc` 恰有一个归档条目，源文件名 `postgrest-docker-compose-b3lyp_gin_and_ginp_index-20200725-230753.4168985229d8981ed5ed6c48ea92071c.tar.xz`，历史 `/data/jiaxianyan/RSI-BioMatrix-data/pubchemqc/b3lyp-jcim2017/` 下大小24,986,729,272 B、mtime_ns 1789202904246288271。`inventory.json` 也记录该来源1个tar归档、相同字节数；`jobs.sqlite` 该归档任务 `done`，产出1,432个解包文件。历史 `/data` 是当时节点的本地挂载路径，不是当前执行节点的稳定入口；按存储域映射，在 **NAS6** 找到文件：

`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/pubchemqc/b3lyp-jcim2017/postgrest-docker-compose-b3lyp_gin_and_ginp_index-20200725-230753.4168985229d8981ed5ed6c48ea92071c.tar.xz`

2026-10-24 当前普通账号可 `stat`/读，大小24,986,729,272 B，mtime_ns与旧manifest相同，NAS6 device 56、inode 13516467。旁边 `.transfer/completion.json` 记上传/核验字节均为24,986,729,272，预期和完成 SHA-256 同为 `aee32e5d4915e4ae47e1a972d367460fe0dc1e61c49a5c693f3d63bbe8b002d5`。本轮 `sha256sum` **完整重读25 GB**，得到同一个 SHA-256；`file` 识别为 XZ，`xz --list` 显示1 stream、2,985 blocks、CRC64、未压缩约70.0 GiB。字节级 G0 **PASS**。这不是对内部 PostgreSQL 数据记录的 G1 复核，亦非官方上游哈希复核。

[机器可读G0回执](/nas/nas1/shared/wzc-pubchemqc-archive-audit-20261024/g0-receipt.json)冻结了绝对路径、当前stat、历史manifest条目、传输SHA与本轮完整重哈希结果。

NAS5 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchemqc/` 是该tar的**解包视图**，不是原包。先前[来源卡片](../../../data_lake/01-source-records/datasets.md#pubchemqc-jcim2017-b3lyp)把NAS5位置当唯一来源路径是不完整的，应以NAS6 tar为原包路径、NAS5目录为派生视图分别展示。后续如要证明包内数据与发布版一致，仍需发布方公布的独立校验值或发布清单；如要作为训练数据，仍需原生记录G1、字段/版本和化学结构冲突验收。

## Attempt 02：原包成员对 NAS5 解包视图（执行前冻结）

先只读查看 tar.xz 前10个成员，记录实际内层前缀、文件/目录/链接类型、文件大小与旧解包 `members/67671e22fef4a65d19e135ea.jsonl` 的映射规则。固定前若干**真实文件成员**作 pilot：从 tar 流读原始内容算 SHA-256，同时独立读 NAS5 对应目标文件算 SHA-256，要求路径、字节、内容、旧回执三方一致；任何不支持的嵌套压缩、链接或路径穿越都停下分析，不能靠同名放行。

pilot 通过后全量顺序读 tar.xz 到压缩流 EOF（触发 XZ CRC 校验），逐个实际 regular member 计算内容 SHA-256，与按**实际 tar 成员路径和解包代码前缀**推导出的 NAS5 文件完整重读 SHA/字节对比，并核对旧 members ledger 的每条文件/链接及当前落盘类型。输出逐文件绝对路径、tar内原生路径、大小/哈希、NAS5落盘路径/哈希、状态与来源归档SHA；双向检查 tar regular member、旧ledger及落盘文件集合，不把目录、链接、文件混算。遇到大 PostgreSQL 文件仍流式读取，避免整体入内存，原 PGDATA 绝不启动。质量门槛为三方文件集合双向差集0、每文件字节和SHA一致、无重复成员、压缩流EOF及原包/落盘stat保持冻结；否则异常隔离并保留局部回执。完成后再作独立审计，不能以生产脚本自身成功代替验证。此 G1 只证明归档与解包文件字节映射，不宣称 PostgreSQL 表记录和化学计算值已验。

实际 tar 前15成员包含原生根目录 `postgrest-docker-compose`、`.env`、`docker-compose.yml`、`init-anon-user.sh`、PostgreSQL目录与 WAL 分段；旧解包回执恰有1,432条，全部是常规文件记录。前三个真实文件成员的 tar 流、NAS5独立回读和旧member回执 SHA/大小三方一致，pilot PASS。全量使用独立[流式校验脚本](../../../experiments/20261024-pubchemqc-archive-members.py)，输出到 NAS1 `wzc-pubchemqc-archive-audit-20261024/member-full-a2/`；最终 `summary.json` 出现且状态 PASS 前不宣告完成。

[全量文件映射回执](/nas/nas1/shared/wzc-pubchemqc-archive-audit-20261024/member-full-a2/summary.json) **PASS**：实际 tar 中1,432个regular file、30个目录、0链接/其他成员；1,432个文件共75,116,671,922未压缩字节逐块与 NAS5 对应落盘文件相同，归档成员集合、旧1,432条member ledger及当前NAS5的1,432个文件双向差集0，逐文件内容SHA/大小与旧回执一致，错误0。XZ解码流读到EOF并通过其校验；归档stat前后稳定。单次全量流式复核耗时2,003.82秒。逐成员绝对路径、原生tar路径、内容SHA及对应落盘路径保存在[成员账本](/nas/nas1/shared/wzc-pubchemqc-archive-audit-20261024/member-full-a2/members.jsonl)，账本SHA为`b6ee5385b1c67012db540b09981fb59dfd8180d23a0188cefe10bb635841001b`。

另由独立[终审脚本](../../../experiments/20261024-pubchemqc-member-finalizer.py)复核输出账本与历史ledger及生产摘要，[终审回执](/nas/nas1/shared/wzc-pubchemqc-archive-audit-20261024/member-full-a2/independent-finalizer.json) **PASS**：1,432/1,432行、75,116,671,922字节、输出SHA和状态一致，问题0。这使**原包→解包视图的文件级G1**闭合；它仍不是PostgreSQL内部3,982,415条表记录的独立解析验收，也不解除既有结构键冲突或官方上游校验缺口。

## 发布方独立校验值补证（2026-10-24）

[PubChemQC项目官方发布页](https://nakatamaho.riken.jp/pubchemqc.riken.jp/b3lyp_2017.html)的“Docker (Postgresql) database”条目列出与本地接收包完全相同的文件名、MD5 `4168985229d8981ed5ed6c48ea92071c`和SHA-256 `aee32e5d4915e4ae47e1a972d367460fe0dc1e61c49a5c693f3d63bbe8b002d5`。前述本地全文件重算SHA-256与发布页精确相同，故**该24,986,729,272 B PostgreSQL Docker原包的发布身份G0验收通过**。官方页面另列的2 TB input/output tar和24 GB JSON包是不同交付对象，不纳入本次分母。前段所说“官方上游校验缺口”至此关闭；PostgreSQL表的原生记录G1仍未完成。
