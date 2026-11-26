# M84 整改合同：全局资源调度接口 + 通信去冗余（2026-11-23，用户直接要求）

派发人：OPS-REVIEW（审查），依据用户 15:37Z 指令："资源申请，由全局可访问的资源调度接口负责，不再依靠 infra 部门了"。
执行 owner：M84 现有唯一 driver（01a20235）；RESOURCE 原 worker `/root/vnext_resource` 的候选与 claim 保留，不新增 desk/writer。
本合同覆盖 M84 的"paused"状态：用户明确要求整改，M84 在本合同范围内恢复；不恢复其他静默业务。

## 目的
常规 CPU/GPU 申请由代码服务自动受理与分配，不经任何 agent 接单或人工登记授权；agent 只处理策略越界与冲突。

## 审查发现（证据均为本次实读）
1. 生产服务 `scinetics-resource-rules.service`（PID 1318607，02:42Z 起）未改；`resource_lease_service.py` mtime 02:41Z，`valid()` 对无逐 ID 授权文件返回 `WAITING_AUTHORIZATION`（:105）。`service-status.json` 15:57Z：4 个 WAITING_AUTHORIZATION（SFT-DOMAIN-EVAL-20261122-CPU、T70-73-INVERSE-CPU-1123、T70-74-UNDERSTANDING-CPU-1123、T72-21-THROUGHPUT-N04-20261123）、2 个 AUTH_REVISION_MISMATCH（EPOCH1-EVAL-20261123-GPU、T70-r5-paired-cpu）。
2. `scratch/infra/resource-intake-20261121/freeze.json`=FROZEN_BY_USER，无 `freeze_exception` 的授权一律不分配（:113）。即使授权自动继承，冻结不拆分也仍不分配。
3. 候选 `code/research-harness-worktrees/company-runtime-vnext/tools/resource_grants.py`（33 项隔离测试 PASS）仍需授权员为每任务手装 `grants/*.json`；未部署（`resource-deploy-20261124/` 只有 .before 备份）；不自动迁移旧 400GPUh 任务；旧申请需 `ready_to_launch`。
4. 文档仍写 Infra 受理：`development/reference/internal/agents/scope.md:19`、`project-team.md` 第11、29–30行、`decisions.md` 2026-11-21 条、`scratch/agents/resource-intake-20261121.md`。
5. 通信（`.codex/sessions` 11-21~23，正文加密只能计次数/目标）：send_message 1092、followup_task 105、wait_agent 388、spawn_agent 118；单 worker 被发 40–100 条（m84_managed_integration≈100、t72_08_formal_code_review 40、t72_09_online_saprot_worker 31、m86_handbook 32）；总裁办 395 条命令中 180（46%）为状态/herdr 查询，触及 13 张 map；TRAIN 01a1fef7 触及 10 张 map、17 条命令同时读多个 map；bus 11-22 起 166 条中 86 条（52%）与资源有关，TEAM-WATCH 同句重复 29 条。

## 验收条件（outcome）
A. 调度：
 - 项目级策略文件（owner、节点范围、CPU/GPU 上限、期限、25%/≥8 核保留）一次登记，其下子申请自动继承；申请→容量/锁检查→分配/排队全程零 agent、零人工登记。
 - 越界/冲突返回具体原因码（OVER_CAP、NODE_NOT_ALLOWED、FROZEN、CAPACITY 等），不再返回笼统 WAITING_AUTHORIZATION。
 - 冻结按范围/例外拆分，不用单一全局开关挡常规申请；冻结语义变更须经用户（freeze.json 恢复条件为用户新决策），先提方案，不自行解冻。
 - 用上述 6 个卡住申请（含 M70 两笔）做上线验收，证据为服务状态里的分配回执；并处理 EPOCH1-EVAL-GPU/T70-r5 的 REVISION_MISMATCH。
 - 保留 H admission/执行器锁为最终物理判定、既有预算、已有分配与 formal unlimited；不启动、停止业务作业；不绕过已有禁收设置。
 - 候选/隔离测试/生产上线分开记录；上线前先对比当前生产原件与候选差异并备份，遇原维护人并发修改先协商。
B. 文档：scope.md、project-team.md、decisions.md（一行）、resource-intake 页改为"全局调度接口受理，Infra 不在受理路径"；设计页不写日期/状态。
C. 通信（最高频三条移出 LLM）：(1) 资源状态零 agent 消息，监督器/面板读服务状态，仅超时/确定性错误/冲突通知；(2) TEAM-WATCH 同事件去重；(3) 跨 map 状态改读各 map 发布的结构化摘要，不读他人票据目录。给出前后同窗口计数，不以制度文字代替。
D. worker 协作：同一 worker 的小修改合并为一份修正清单一次下发。

## 边界与升级
一轮派发 → driver 自主实现与验证 → 一次整合回执。仅用户范围变更、冻结语义、新增预算、安全问题上报；常规失败自行处理。PROJECT/OPS-REVIEW 不轮询，只读最终回执。回执写入本目录 `resource-scheduler-receipt.json`（单一文件原地更新）：接受状态、当前进度、上线 commit/部署原件、前后计数、剩余限制、回滚入口。
