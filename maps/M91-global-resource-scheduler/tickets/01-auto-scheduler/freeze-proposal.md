# 冻结拆分与项目默认策略：待用户决定

现状（实读 2026-11-23 16:20Z）：`scratch/infra/resource-intake-20261121/freeze.json` = `FROZEN_BY_USER`（11-21 15:57Z，bus4453），恢复条件"代码审查/重构后用户新决策"。今天已分配的申请（M90 等）都靠 Infra 为每笔手写 `freeze_exception: true` 才通过。改成策略自动继承后，若冻结仍是单一全局开关，**所有常规申请都会停在 `FROZEN:global`**，自动调度等于没有上线。

新代码支持 `freeze.json` 增加 `rules`（按 cpu_only / gpu / 节点 / 用途匹配）；不加 `rules` 时行为与现在完全相同。部署代码不改冻结；改 `freeze.json` 只按你的选择做。

## 选项

| | 冻结 | 默认策略（`policies/default.json`，子申请自动继承） | 6 个卡住申请预期 |
|---|---|---|---|
| **A（推荐）** | CPU-only 常规申请解冻；GPU 申请仍冻结，除非已有用户授权的 grant/authorization；备份/迁移派发与 21 个 timer 维持冻结（不在本服务内） | n02–n04、h01–h08、p01–p04（n01 是 shell 主机，排除）；每节点 CPU/RAM 不超过空闲且保留 25%/≥8 核；GPU 自动额度 0 | T70-73、T70-74 分配；T70-r5 与 T70-73 抢同一 n04 CPU 4–7，先到先得、另一笔 `WAITING_CONFLICT`；SFT-DOMAIN `WAITING_OWNER_READY`（你暂停了，ready=false）；T72-21 `FROZEN:gpu`（另缺 readiness 文件）；EPOCH1-GPU `FROZEN:gpu`（另 readiness 的 owner_session 与申请不一致） |
| B | 全部解冻 | 同 A，另加 GPU 单笔自动 ≤5 GPUh（STYLE 的单票需先问阈值）；超出 `OVER_CAP:gpu_hours` | 同 A；EPOCH1-GPU（2 GPUh）可分配（readiness 身份修正后）；T72-21（16 GPUh）`OVER_CAP` |
| C | 保持全局冻结 | 同 A | 全部 `FROZEN:global`，原因码具体化但无新分配 |

B 的 5 GPUh 自动额度属于新增预算，需你明确同意；A 不新增任何 GPU 预算。

## 决定
(human, 2026-11-23T16:26:54Z: "B") — 资源服务内全部解冻；默认策略 GPU 单笔自动 ≤5 GPUh，超出 OVER_CAP:gpu_hours。执行：新代码部署时同一步改 freeze.json（备份原件）。解读边界：B 作用于本资源服务的分配；freeze.json 记录的 21 个停用 timer 与备份/迁移派发不在 M91 范围，不重启，最终回执单列。
