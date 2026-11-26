# BioLiP3 全量成员坐标/链原生解析：pilot 与 G1

## 问题与决策

已闭合的 1,225,093 条 tar member 清单中，1,223,117 条是 PDB/ENT 候选成员。现在要验证标准库规则解析器是否能对这些成员稳定提取坐标记录、chain、残基及基础异常，再决定是否运行全量 G1。解析事实只绑定到原 tar archive 与 member 路径，不作蛋白同一性、PDB链映射正确性或结构科学质量结论。

## 固定 pilot 协议（2026-10-23）

- 输入存储域：Pro5000-NAS；只读根 `/nas/nas5/yjx/scinetics-unified-tokenizer/data/biolip3/raw-20261021/files`。member 清单为 `/nas/nas8/users/wzc/experiments/20261023_biolip3_member_full_v1/full-v1/members.jsonl.gz`，预期 SHA256 `b41941922a8b7fbfcde2e51fb4072cc0825cb8d5cb92466a02449000bf00a0ce`；原始 archive manifest 和 summary 绑定已审计通过的工作器回执。
- 固定 32 包：按 `SHA256("20261023-biolip3-coordinate-pilot-v1" + NUL + archive_filename)` 排序，receptor 与 ligand 各选前16包。只解析这些包中 member 清单登记为 PDB 的全部成员；记录被选包的清单/头部 member 集合差异。
- 用 Python 标准库 `tarfile`/`gzip` 流式读 `.pdb`、`.ent`、`.pdb.gz`、`.ent.gz`。对 ATOM/HETATM 固定列解析：坐标数值、记录数、model 数、chain 与残基键；保存空坐标、截断行、坏XYZ、gzip/tar错误为显式状态。
- 输出每个候选 member 的源包、路径、原大小/头校验、解析状态、坐标/链/残基统计。绝不以chain名相同断言实体相同；PDB链与注释字段的重编码只作为候选匹配信号并保留原值。

## 判据与范围

pilot通过标准：32/32 tar可读；tar实际PDB member集合与已审计清单完全一致；解析覆盖所有候选成员、错误率和失败类型有精确分母；对固定样本重复运行的输出键/摘要一致。记录压缩字节吞吐、member/秒及各类坐标解析结果。若发现不可忽略的格式变化或解析丢失，先修复规则后重跑pilot，不启动全量。

pilot通过后，在同一Pro存储域、CPU规则管线启动全量1,976 tar/1,223,117候选成员 G1；将上一步解析器逐archive分片、可恢复checkpoint、每分片输入和EOF/输出摘要、停机/失败账本纳入全量任务。独立finalizer重扫分片覆盖并固定样本重解析。全量G1通过仅表示成员级坐标语法、chain/residue事实可读取和账本闭合，不表示注释链语义或科学身份验收。

## 计划的资源与停止条件

先以Pro5000-4 CPU8/32 GiB跑pilot；GPU不需要。保留NAS吞吐；若pilot有效解析吞吐低于100 member/s或出现archive/member覆盖差异，暂停并诊断；若通过则以同池托管全量。输出写到Pro NAS8实验根，最低预留10 GiB。输入目录原件不改写。

## 实际 pilot 结果与全量决定（2026-10-23）

- Pilot v1 读32包334,323,296压缩 bytes，检查并解析19,827/19,827个PDB候选member；坐标语法状态全部通过，archive读取错误0，tar member集合与G0清单差异0。串行CPU基准69.561秒（285 member/s，4.584 MiB/s）。
- 相同固定cohort、同样的member事实，在8进程版本15.746秒完成（1,259.172 member/s、20.249 MiB/s），加速4.42倍；两个版本的所有member事实字节级结构比较一致。
- 独立finalizer重新读取同32个完整tar及G0成员清单：32/32包全SHA与G0一致，19,827个成员键和坐标字段重算差异0。回执 `receipts/independent-pilot-audit-v1.json`。
- 决定启动8进程全量G1，覆盖1,976 tar与1,223,117候选PDB/ENT成员。以pilot压缩吞吐估算约15分钟，最长运行8小时；失败类型隔离成成员状态，不静默丢行。

## 全量 G1 与独立审计结果（2026-10-23）

- 托管任务 `biolip3-coordinate-g1-full-v1` 于10:38:36 UTC在Pro5000-4完成，8 CPU worker，墙钟671.509秒；全量实测1,821.445个成员/秒。1,976/1,976个tar均读至EOF，1,223,117/1,223,117个PDB/ENT候选成员均输出；归档错误、SHA差异、tar成员集合差异均为0，坐标状态全为`coordinate_syntax_ok`。
- 工作者摘要路径 `/nas/nas8/users/wzc/experiments/20261023_biolip3_coordinate_g1_v1/full-v1/summary.json`，SHA256 `54f21f6537ac33314a3b9c7b981199d146150748c30ce4ff8d6c321f3b1e147b`。16个分片输出均按摘要中的字节数和SHA绑定。
- 独立审计任务 `biolip3-coordinate-g1-independent-full-audit-v1` 于10:40:58 UTC完成，exit 0。独立核对G0全量候选键与G1全量输出：1,976个归档、1,223,117行全部覆盖，缺失/重复/键差异均为0，16/16输出哈希通过。另从32个固定原始归档抽取并重新计算122个成员，32/32归档完整SHA及122/122坐标事实一致。回执 `receipts/independent-full-audit-v1.json`，SHA256 `ac65d51aa8b2289ad7f522a1a49defd3d160b3c99afcdc351b11a21411013447`。
- **验收边界：** BioLiP3原始注释→归档member名称的精确键覆盖已闭合；现在全量PDB坐标字段语法、模型、链与残基事实也已解析闭合。这没有验证BioLiP链字段对PDB坐标链的科学语义、结构生物学正确性或跨来源蛋白身份；此前固定join样本发现的6/64多字符到单字符链重编码仍待定向复核。该产物是可读性与原生解析层，不等于关系图全验收或训练准入。
