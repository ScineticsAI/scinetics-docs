---
id: T79-09
title: h01新NAS训练数据主发布与消费入口
type: task
status: claimed (01a1ffa7-6631-77e3-9a03-977f927a5f5a, 2026-11-22T13:33:33.681414+00:00)
blocked_by: []
updated: 2026-11-22T13:33:33.681414+00:00
---

## 授权与目标

用户请求 T79-H01-DATASET-PRIMARY-20261122 已由原driver验证会话并通过 agent_delivery ack accepted。请求正本 `/nas/nas8/users/wzc/.hermes/workspace/h01-dataset-primary-20261122/request.md`。将h01正确新NAS（10.212.106.5:/nfs/2026-11-20-10T）发展为未来训练数据主发布/消费入口，原T79迁移owner不变。

沿原队列增量推进；50项登记源及26分片不重传。活训练冻结路径不切换；不删旧数据，不新增重复writer；nas5/6 hold保留不探测，个人/HR内容不入团队区。当前复制仍N-only；P/H其他训练资产先列覆盖缺口。对新NAS已存资产做路径映射，不作全内容hash扫描。主存储仍需保留独立备份/回滚策略。

## 实际下一动作

已读取原逐项队列，50/50 COMPLETE；两服务active，PID2652104/3282834保留。先由有界worker读取现有DATA登记与训练manifest，形成源→现有目标→覆盖/缺项表，实查h01–h08训练账号可达入口和mount身份，给出最小reader读取证据。未验收前不宣布新训练入口已切换。633/642批SSH断点保留，当前datasets写入继续，不并启重试writer。

## 实际交付与边界（2026-11-22T13:39:16.741443+00:00）

独立worker `/root/primary_entry`（gpt-6-astra/medium）完成登记路径映射与只读reader验收，driver实读原件并部署访问入口。原队列50/50完成、26结构分片均复用，未重传；77项已有备份目标（50登记源＋26结构分片＋历史H L4）77/77目录存在。另808条登记路径引用含重复和父目录，不是808项独立资产或训练全集分母。[覆盖清单](../../../../scratch/infra/t79-primary-entry/coverage-map.json)与[worker报告](worker-report.md)明确N/H/P未绑定训练包及sidecar缺口。

### 首个主入口

h01–h08统一 `/mnt/scinetics-primary/data`，只读bind新NAS `teams/scinetics/datasets/n-pool`。外层本机目录wzc:2100/0700，仅此用户可进入；各主机mount unit enabled/active，真实来源 `10.212.106.5:/nfs/2026-11-20-10T/teams/scinetics/datasets/n-pool`。没有修改/root、新NAS共享父目录或源发布物权限；没有暴露users私有区。部署脚本 [install_reader_mount.py](install_reader_mount.py)，各节点原件在 `scratch/infra/t79-primary-entry/hNN-reader-mount.json`。尚未做重启恢复实测。

[8机reader验收](../../../../scratch/infra/t79-primary-entry/h01-h08-reader-acceptance.json)：每台wzc UID2100无sudo实读shard01 manifest、sidecar首行、对应raw CIF前128字节，8/8通过。容器未验收，raw候选manifest明确training_ready=false；这不等于正式L4训练消费已通过。

版本化入口已发布为 `/mnt/scinetics-primary/data/.primary/t79-primary-raw-v1.json`，含26份精确源→存储目标→主机入口及旧H根→新根的相对后缀映射；[发布原件](../../../../scratch/infra/t79-primary-entry/primary-entry-publish.json)、[wzc实际读取](../../../../scratch/infra/t79-primary-entry/primary-entry-read.json)、[内容正本](../../../../scratch/infra/t79-primary-entry/primary-entry-v1.json)。原sidecar含旧H绝对引用，未原地重写；正式新发布层重定位待DATA绑定，不能把本映射视作所有loader已自动使用。原N/H副本保留供回滚及独立备份。

### 具体交接与下一动作

- DATA：`T79-PRIMARY-DATA-20261122 r1`，bus4716；补原版tokenizer正式冻结L4/索引/3D依赖及N/H/P资产范围，给可入原队列的缺失源和新发布映射。[合同](../../../../scratch/infra/t79-primary-entry/data-handoff.json)。工具返回REJECTED：recipient user disabled delivery，未送达/未接单；不绕过开关。交接工具的Infra升级同样被关闭，未送达。
- TRAIN：`T79-PRIMARY-TRAIN-20261122 r1`，bus4717；核容器只读bind、实际loader/sidecar读取，与DATA冻结版本绑定后再让未来训练使用新主入口。[合同](../../../../scratch/infra/t79-primary-entry/train-handoff.json)。工具已delivered/started，ACK尚未确认（UNCONFIRMED）；不能称已验收。
- 两合同均由原owner一次具体交接，无PROJECT转发。协调交付检查点为2026-11-23T01:38:13Z，不扩展训练预算。活训练冻结路径、默认训练配置均未改。下一程序盘点仍由08 timer于2026-11-23T00:00Z触发；这不代表已配置交接自动重试。
- 08当前datasets仍由唯一writer复制；633/642批失败目录保留断点，待唯一writer安全恢复窗口处理，未另启writer。nas5/6等待STORAGE且不重探。正式训练数据全量迁移、sidecar新发布、容器验收和默认入口切换均未完成。

### 管理恢复入口

新增mount仅是只读视图，不产生数据副本。若未来撤回，先由TRAIN确认无消费者，再停用这次各主机的mount unit；保留NAS源。不要修改/root权限或停用原NAS挂载。

- 2026-11-22T13:43:48.886679+00:00 TRAIN消费T79-PRIMARY-TRAIN r1接单：h03实际systemd/wzc host运行，新primary NFS ro，冻结生产KeyedJson loader读shard01/04各一条通过。发现shard04 old_h_root未含实际复制子树first100-raw-sa，按当前prefix规则会映到不存在的新子路径，需T79新版映射；DATA新冻结L4及容器场景尚待绑定。[TRAIN回执](../../../../scratch/agents/train-primary-entry-20261122/acceptance.md) · [实读原件](../../../../scratch/agents/train-primary-entry-20261122/host-production-loader.json)。未修改活训练路径。
