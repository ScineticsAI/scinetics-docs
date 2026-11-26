# 原始来源规则解析的 H100 CPU 效率

**状态（2026-10-23 18:58 UTC）：** ZINC20 3D NAS1两片仍以32 worker运行，18:54合计50,116,636行/4,902包闭合、0文件失败；2D NAS1两片RUNNING但尚无首个闭合receipt，各有32个活动partial。NAS1保留线3,000 GiB不变。固定177文件尾部样本32-worker对照已完成：301,210 records，0失败，80.71 s、3,732 records/s；样本记录稀疏且总量小，不代表生产大包稳态，不能据此比较资源效率。相同样本64-worker在node-3的新probe显示空闲CPU不足，plan `NO_PLACEMENT`，未启动；因此暂不切换生产worker数。

## 问题与判据

用户要求提高 node-3、node-7、node-12、node-16 的 CPU 使用效率。主指标是**通过相同质量门槛的原生记录/秒**及源文件/输出回执守恒；辅助检查 CPU 实占、NAS 读取、NFS 延迟、iowait、内存和输出空间。只有固定输入下有效吞吐提高、错误未增加、共享任务没有明显回退，才增加并发。NAS7 始终保留 151 GiB；ZINC20 2D 所在 NAS6 仍须遵守原 1,100 GiB 保护线。GPU 不适用于这些规则格式解析。

## 资源快照与任务分配

[13:26 UTC 探测](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/cpu-efficiency-probe-20261023.json)显示 node-3 CPU idle 86.95%、node-7 52.75%但load1 414.3、node-12 68.87%但load1 462.1、node-16 90.48%。该快照仅是短窗口，不能解释他人进程或保证长期占用权。Atlas的单进程约满1核，NAS4当时读取39–44 MB/s，平均RPC约0.8 ms、零重传；优先测文件级并发。ZINC20 3D 已用 node-3/node-12 各12个CPU worker，另测24/32 worker与同输入质量。PubChem3D已恢复的284包在node-16用16 worker独立处理。未定位源的盲目全NAS搜索受元数据遍历约束，不为占核启动。

## Attempt 1：Expression Atlas 固定矩阵前缀吞吐

同一来源格式、每文件3,000万MatrixMarket条目的固定样本，2 worker读取4文件1.2亿条，用113.60秒，约105.6万条/秒；4 worker读取另四个同尺寸样本1.2亿条，用57.37秒，约209.2万条/秒，0格式异常。两次与原node-16单核生产重叠，生产矩阵约在每分钟4,000–6,000万条区间持续前进；没有发现明显停顿，但不同文件与共享负载使这不是严格的单变量线性扩展证明。原串行run正在处理大矩阵，必须等该文件EOF提交，再冻结前缀与哈希并停止旧run，按未完成文件生成互斥分片和独立检查点；已发现的h5ad布局错误用独立修复版先核固定四文件。正式4 worker起步，稳定后再比较8 worker。完整协议与回执见[Expression Atlas G1记录](../../../experiments/20261023-expression-atlas-g1/PLAN.md)。

13:39 UTC执行切换：原串行run `expression-atlas-human-g1-full-v1`已按最后提交边界停止，冻结13,863/18,354文件、116,263,623,841 B及5条原始h5ad错误；未提交partial不计完成。修复版对这5文件的pilot通过，共418,524条native ID。剩余4,496个唯一文件、354,746,105,716 B含5文件重试，被固定分成2,247/2,249文件的互斥shard。新run `expression-atlas-human-g1-parallel-v1-s0`在node-16、`...-s1`在node-3，各有2个真实解析进程、各2 CPU，均RUNNING并写入checkpoint。首批通过回执尚以h5ad元数据为主，不能从初始物理字节速率外推整个矩阵阶段。

## Attempt 2：Change-seq 全读段配对ID独立审计

此前生产解析997/997文件、10,958,894,998条FASTQ读段，回执级490个双端run的计数与首尾ID相符，但没有全读段双端ID核验。使用[只读审计脚本](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/audit_change_fastq_pairs.py)，每对双端文件独立完整解压至EOF，比对每条ID及生产记录数，逐run回执可续跑，不复制序列。首次2-run pilot因脚本把元组与JSON列表比较而假报源stat变化；保留失败run `change-fastq-pair-audit-pilot2-v1`，修复后`pilot2-v2`的两run、57,815,145对读段全部ID相同、0异常。[通过回执](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/change-fastq-pair-audit-pilot2-v2/receipt.json)。正式`change-fastq-pair-audit-full-v1`已在node-16以8 CPU启动，复用已审计两run的原回执，剩余488对逐文件写新回执；仍在运行，尚不声明全量通过。任务不覆盖16个单端FASTQ或GEO tar，它们已有生产格式解析但不需要mate-ID检查。

## Attempt 3：ZINC20 3D 与文本原件

ZINC20 3D原始49,799包旧NAS7分片已在硬保留线附近按确切run ID停止；新NAS1余项43,734包分成互斥两片，各21,867包，在node-3/node-16分别32 worker运行。固定48文件对照中24 worker为24,360条/秒、32 worker为24,983条/秒（+2.6%）；48不能被32整除，窗口有16文件尾波，故另按要求冻结96文件（可同时整除24和32）复测。96文件、9,600,000条的24-worker试验在node-3耗时486.84秒、19,719条/秒；32-worker在同节点耗时380.34秒、25,240条/秒，提升28.0%。两次均96/96文件闭合、9,599,410 accepted、590 review、失败0；对96文件分别与生产receipt以及彼此核对记录数、分类、序列哈希和解压后的index/review内容，0差异。w32的32、64、84文件短窗口分别约26.3k、27.3k、25.0k条/秒，说明短段波动存在，最终墙钟吞吐才用于比较。w32期间CPU PSI较低、I/O PSI为0；node3 NFS6 mountstats从13:41基线到13:57后快照累计READ增加4,044次/2.289 GB，平均READ RTT与执行时间约0.269/0.301 ms；这段同时有两路生产读取，且可能命中页缓存，不能把增量归因于benchmark。NAS7随后逼近151 GiB线并停止；NAS1目标由node3/node12/node16跨节点读写SHA探针确认一致。节点同时有生产解析，且两次顺序运行，故这是节点级任务吞吐证据，不是无干扰的单机极限测量。96样本清单SHA `8f667b5df36428d2490a477c6556ec56e1073ab2e84822088aca4f0846f2ec39`；样本、逐文件receipt、质量比对及NFS mountstats基线/末快照留在`/nas/nas7/AI4AI/experiments/data/20261023_zinc20_3d_rules/cpu-scaling-96-*`及`cpu-scaling-96-attempt01-w{24,32}/`。24/32对照的28%增益已作为新NAS1 pilot与32-worker生产的依据；后续是否提至64 worker须由同一未处理样本有效吞吐、产物内容一致性、CPU/I/O和保留线共同判断，不能只看CPU占用。PubChem描述文本与MolTextNet原件已定位，G0源SHA与原生G1分别完成；S2AG仍缺精确原始路径。

## 当前决定与边界

扩大CPU的对象是确有待处理记录、可分片且试验有增益的任务。集群中的Codex子agent只有3个可同时与主agent并发，这是会话席位限制，与服务器CPU worker数量无关；普通任务由资源执行器监督，不逐条使用Codex额度。ZINC20 3D的w32基准收益明确，新NAS1生产当前两分片各32 worker；若64-worker增益足够，须在安全停点冻结当前NAS1闭合receipt/partial、重算并证明已完成∪待办恰为43,734且互斥，再用新唯一attempt接续，不覆盖任何旧输出。用户级`zinc20-3d-nas1-resume-controller.service`监控精确RUNTIME_LIMIT续跑。后续记录并行Atlas稳定矩阵吞吐、Change-seq全490对回执和节点I/O。


## ZINC20 3D NAS1 w32 pilot 与迁移状态（18:58 UTC）

node-3 96个冻结样本文件、32 worker在NAS1输出目录完成，9,600,000行、9,599,410通过、590 review、0失败，409.14 s / 23,464 records/s。旧NAS7正式receipt对照96/96计数与ID/record-block序列hash一致，逐文件解压index/review内容字节一致；输出index+review为273,261,058 B。其余43,734余项按等源字节（各21,867包/61,398,412,000 B）互斥切分，新node-3与node-16生产分片各32 worker已RUNNING。18:47:57 metrics分别为9,600,800和9,997,376条，0失败。NAS1空余约3,534 GiB、保留3,000 GiB；NAS7已降至约159 GB（低于151 GiB旧线），但无新ZINC run写NAS7。controller由systemd user service托管，逐30秒核run身份、状态与心跳；只在RUNTIME_LIMIT且旧supervisor退出后做闭合receipt/输出hash、partial hash、磁盘、source分母和新placement校验，其他状态HOLD。对应计划、分片、pilot独立审计、测试和部署hash见`/nas/nas7/AI4AI/experiments/data/20261023_zinc20_3d_rules/`。

相同工作集补测：固定177个尚未闭合的尾部包（287,750,136 B，manifest SHA `5e19bf4af6c790ff45f4819315913a315ed9831227b7e1aa769a54c3fb0b9ed0`）在node-3以32 worker解析完成，177/177 closed、301,210条（300,111 accepted、1,099 review）、0失败，80.71 s、3,732条/s。每包平均记录很少、单任务短且尾部样本偏小，短样本吞吐明显受文件调度与初始化影响，不能外推生产吞吐。64-worker新鲜probe检测node-3空闲CPU不足，plan为`NO_PLACEMENT`，没有启动。w32输出在NAS1独立benchmark目录，未进入生产完成分母；运行时生产仍在CD路径区间，该177包的KK范围样本未与已闭合receipt重叠。新attempt的逐包receipt和metrics在`bench-w32-same177-attempt01/`，拒绝计划在`cpu-scaling-w64-plan-a2.json`。
