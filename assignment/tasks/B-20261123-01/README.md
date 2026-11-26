# 1123-01 benchmark整理：只读输入包

先读同级任务书，再按下表打开本包文件。完成首轮阅读后，直接在本人工作目录起草README和catalog.csv；新NAS发布入口未确认前，不向管理员挂载写入，不复制数据。入口确认后，由xux在独立新版本目录按benchmark组织已迁入副本的读取/访问布局，优先引用已有位置，不重复复制或移动原件。必要加载/adapter修复使用现有evalscope-scinetics及统一入口的本人工作区，不另建框架；本轮编写会话仅准备材料，不代为执行。

## 最少阅读顺序

| 顺序 | 输入 | 用途 |
|---|---|---|
| 1 | [全库目录](inputs/benchmark/README.md) | 看全模态、暂缓/历史项目与阶段选择的区别 |
| 2 | [任务指标CSV](inputs/benchmark/tasks.csv)及[任务说明](inputs/benchmark/tasks.md) | 当前149条指标记录；按具体benchmark/协议组织，不能将每指标当一个数据集 |
| 3 | [阶段候选](inputs/benchmark/phase1-benchmarks.md)及[RNA全端点](inputs/benchmark/rna.md) | 优先12月4日，但保留11当前＋2历史RNA端点，不只列4项阶段候选 |
| 4 | [既有资产索引](inputs/legacy-evalscope/assets.json)及[旧交接说明](inputs/legacy-evalscope/README.md) | 现用EvalScope fork、旧评分环境与数据位置；旧环境描述不是本次检查结果 |
| 5 | [catalog字段说明](catalog-columns.md) | 开始填写交付表；未知及缺项明确写出 |

## 按需读取的包内细节

- [科学输入索引](inputs/benchmark/scientific/inputs.csv)：123行输入端点登记，路径/版本/计数沿原快照。
- [通用输入索引](inputs/benchmark/general/catalog.csv)与[通用协议](inputs/benchmark/protocol.md)：现有split、quick/full关系与加载边界。
- [补充任务登记](inputs/benchmark/supplemental-tasks.csv)：FoldBench和Agent不同版本。
- [指标解释](inputs/benchmark/metrics.md)、[历史输入规模](inputs/benchmark/sizes.md)、[核心候选来源](inputs/benchmark/core-benchmark-v1.md)：指标、分母与未闭合项。
- 阶段机器字段：[CSV](inputs/benchmark/reference/phase1-benchmarks.csv)、[JSON](inputs/benchmark/reference/phase1-benchmarks.json)。

这些是有限选取的文档快照，不是benchmark数据副本。快照正文保留原来的证据/其他页引用；那些跨出本包的链接不是本任务必读输入，也未一并分发。首轮工作只需上面已打包的文件；实际数据与源码访问失败时记录缺项，由wzc协调，不要求打开私有docs或扫描个人目录。

## 发布位置与权限边界

本包由wzc经飞书发送，保留“任务书＋B-20261123-01附件目录”的相对结构。xux交付的README与catalog.csv归档在同级 `reports/`。

H池本人工作目录拟为 `/mnt/h100t-30t/users/xux/work/benchmark-catalog-20261123/`，这是旧H共享HOME内的个人起草位置，不是新NAS。父会话在h01于2026-11-23 18:46:23 JST只读验证xux HOME可读/写/进入；本工作子目录未宣称已创建。

新NAS相对发布目录建议为 `teams/scinetics/benchmarks/20261123-r1/`。管理员挂载 `/root/nfsdata` 对xux不可进入；`/mnt/scinetics-primary/data`既受外层0700限制又是只读bind。**唯一待协调项：wzc/Infra提供并确认xux可写的新NAS主机入口与独立版本目录。** 在确认前，可读包内材料并在本人HOME写草稿；不改权限/挂载、不执行NAS拷贝。

## 现有迁移材料怎样使用

2026-11-22 22:35 JST的既有映射记录包含77个已存在目的根（50登记源＋26结构分片＋1历史H L4），另有808个含重复/父目录的路径引用。这是训练资产映射，不是77个benchmark；该清单没有明确标为benchmark/EvalScope的条目，因此不能将N池general/scientific数据推定为新NAS已迁入。

先按已提供的source/version与既有目的映射复用确切副本，保留原N/H资产；无法对应时只在catalog中写“迁移映射待补/权限待确认”，不重传、不重新下载。这里没有提供完整训练迁移清单或其他用户资料。
