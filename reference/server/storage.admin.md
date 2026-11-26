# 存储 · 运维规范

这页记录共享存储的挂载、权限与维护方法。普通用户选路径和检查环境时，直接看[存储与路径](storage.user.md)。

普通用户说明：[存储与路径](storage.user.md)。

---

## h08（原 h100-test） 独立共享卷

2026-11-05 已将该机账号 HOME、公共缓存、工具与代理服务数据放在其现有 NFS 卷，具体路径见 [h08](overview.md#文件放在哪里)。`/mnt/1102-5t/admin/h100-test` 为 root-only 部署备份与验收位置；服务凭据保存在 `/mnt/1102-5t/services/mihomo` 的受限配置中，不进入 docs。该卷不支持 POSIX ACL，使用组权限与 setgid。系统账号库、系统包、Codex SQLite 和临时可执行状态保留本地。不得把此卷伪装成原集群 NAS。

## 1. 磁盘组织

| 层级 | 规定 |
|------|------|
| 节点本地 | `/data`、`/data0` |
| 集群名 | `/nas/nasN` → 对应导出盘 |
| 对外路径 | 仅使用 `/nas/nasN/...` |
| **默认共享根** | **`/nas/nas1/shared`**（本机 `/data0/shared`） |

共享根树：

```text
/nas/nas1/shared/
├── huggingface/
├── modelscope/
├── torch/
├── models/
├── datasets/
└── tools/          # 可选
```

本机运维可进入 `/data0/shared`。**profile 与对外文档必须写 `/nas/nas1/shared`。**
**禁止**在 `/data`（`/nas/nas2`）下再挂 `shared` 软链冒充共享根。

**`/nas` 写权限：** 默认可读、不可写。普通账号仅可写 `/nas/nas1/shared` 与 `/nas/nas8/users/<本人>`。`/nas/nas1` 根、`/nas/nas8` 根、他人家目录、以及 nas2–nas7，普通账号只读。
**白名单：** 额外对 `/nas/nas2` … `/nas/nas7` 可读写。当前：`wzc`、`yjx`、`xdc`（谢东初）。增删后同步 [storage.user.md](storage.user.md) 与本文。实现：各**导出节点**盘根 POSIX ACL（`setfacl -m u:<name>:rwx`），不递归已有子目录；普通账号仍为 `755` 只读。不要改 nas8（`10.10.10.16:/data`）盘根。
**`shared` 形态：** 目录 `1777`（sticky），文件 `666`。属组可为 `lab`。
**家目录形态：** `/nas/nas8/users/<name>` 为 `755`，属主本人，他人可读不可写。

家目录根：`/nas/nas8/users/<name>`。各节点须能挂载 `/nas/nas8`。

轻度使用（代码、uv 环境、公共缓存）只写入用户盘家目录与共享盘的 `shared`。避免非白名单把作业输出写到 `/data`（本枢纽即 nas2，公司专用盘）。

---

## 2. 环境变量导出值

| 变量 | 值 |
|------|-----|
| `PATH_SHARED` | `/nas/nas1/shared` |
| `PATH_SHARED_MODELS` / `PATH_SHARED_DATASETS` | `/nas/nas1/shared/models`、`.../datasets` |
| `HF_HOME` 及 HF_* | `/nas/nas1/shared/huggingface` 及子路径 |
| `MODELSCOPE_CACHE` / `TORCH_HOME` | `/nas/nas1/shared/modelscope`、`.../torch` |
| `PATH_USERS` | `/nas/nas8/users` |
| `HF_TOKEN_PATH` | `$HOME/.config/huggingface/token` |

个人 XDG / PATH：仅当 `HOME` 匹配约定前缀。
变更脚本后同步本文档与用户规范。禁止将 token 写入 profile。

---

## 3. NAS 映射（本枢纽）

主机：`host-10-200-1-3`。

| NAS | 来源 | 类型 |
|-----|------|------|
| `/nas/nas1` | 本机 `/data0` | 共享盘（`shared`） |
| `/nas/nas2` | 本机 `/data` | 公司专用盘 |
| `/nas/nas3` | `10.10.10.7:/data0` | 公司专用盘 |
| `/nas/nas4` | `10.10.10.7:/data` | 公司专用盘 |
| `/nas/nas5` | `10.10.10.12:/data0` | 公司专用盘 |
| `/nas/nas6` | `10.10.10.12:/data` | 公司专用盘 |
| `/nas/nas7` | `10.10.10.16:/data0` | 公司专用盘 |
| `/nas/nas8` | `10.10.10.16:/data` | 用户盘 |

作业与文档只使用 `/nas/nasN`。共享根换盘时：先定新路径，再改 profile 与文档，后搬数据。

### nas2–nas7 写白名单（POSIX ACL）

在**导出该卷的节点**上对盘根授权（枢纽 NFS 客户端上 `getfacl` 可能看不到 named user，以 `sudo -u <name> touch` 为准）。各节点需已安装 `acl`。

| NAS | 导出节点与路径 |
|-----|----------------|
| nas2 | n01 `/data` |
| nas3 | n02 `/data0` |
| nas4 | n02 `/data` |
| nas5 | n03 `/data0` |
| nas6 | n03 `/data` |
| nas7 | n04 `/data0` |

```bash
# 例：给当前白名单开 nas2（在 n01）
setfacl -m u:wzc:rwx -m u:yjx:rwx -m u:xdc:rwx /data
# 收回某人：setfacl -x u:<name> <盘根>
# 核对：getfacl -p <盘根>；枢纽上 sudo -u xdc touch /nas/nas2/.t && rm /nas/nas2/.t
```

白名单只获得**盘根创建目录/文件**的权限。他人已有子目录仍按其属主权限，不会因本 ACL 被整树改写。

---

## 4. 禁止非法软链（强制）

在 **`/data`、`/data0`、任意 `/nas/nasN` 的直接子级**：

| 允许 | 禁止 |
|------|------|
| `/nas/nas8/users/...`、`/data/<人名或项目>/...` | `/data/data`、`/data/data0` |
| `/nas/nas1/shared/...`（约定共享根，实目录） | `/nas/nas2/shared -> …`、其它 `nasN` 根下伪造 `shared` |
| `/nas/nas2/wzc/...` | `/nas/nas2/data -> …`、跨卷伪装路径的软链 |

**必须：** 发现盘根下非法 `data` / `data0` / 非约定 `shared` 软链时删除，改为文档与脚本引用真实 `/nas/nasN/...` 路径。清理前确认无作业依赖该短路径。

**为什么：** 与盘名或默认共享根同名的软链会造成路径歧义与错卷读写。

---

## 5. 边界

- 开户 → [../users/admin.md](account.admin.md)
- 代理 → [outbound-proxy.user.md](outbound-proxy.user.md#出站代理--运维规范)
- 不写节点密钥与订阅 URL

带日期的记录已移到[报告](../../archive/server/reports/20261110-ops-change-records.md)，本页只写现状。

## 新 NAS 归集与迁移方案

[框架概览](../../development/framework.md#存储与数据接口)定义分布式存储到 NAS 主存储的目标关系。本页负责资产版本、挂载与消费者逐项切换的实施条件。

本轮先把 Scinetics 和 wzc 名下、由 owner 确认的长期资产备份到新 NAS。每项资产实读和恢复通过后，可把冻结发布物切为新正本。持续写入的训练、数据构造和服务先沿原路径运行，等 TOS 备份可用后再切换。其他成员的个人资产由本人决定是否加入。

### 一个目录方案

以下路径均相对新 NAS 导出根，执行阶段再创建。用户和项目各有 owner，发布版本不原地覆盖。

| 目录 | 用途与权限 |
| --- | --- |
| `users/<用户名>/` | 个人资产，本人与授权管理员访问 |
| `teams/scinetics/` | 团队发布的数据 L1–L4、特征、模型、代码运行包和实验结果；原 owner 写入，明确发布的版本供项目消费者只读 |
| `services/<服务名>/` | 服务专用产物，由对应服务账号访问 |
| `admin/` | 资产清单、迁移记录和 NAS 快照，由 Infra / STORAGE 管理 |

现有挂载位于 `/root/nfsdata`，普通用户不能直接访问，NAS 根目录当前为 `777`。多用户上线前先提供稳定的普通用户挂载点、收紧根目录写权限，并在 N/H/P 所需节点验证 UID/GID、项目组、服务账号和实际读写权限。个人区默认私有，HR 等受限资料由所属部门单独定权限。额度按个人、项目、服务的实际占用和增长确定，不平均分配容量。

### 迁移主线

1. **列清单。** DATA、TRAIN、Infra 只登记本轮各自拥有的资产。每项写源存储域与路径、owner、大小、当前消费者、是否仍写入、目标目录和恢复入口。优先 L1/L2、冻结发布、模型交付与必要检查点。可重建缓存排后。
2. **打通入口。** STORAGE 配置重启后仍可用的挂载与账号权限。N 池八卷当前总占用约 45.08 TiB，含所有用户，实际应迁量要按 owner 清单确定。n01–n04 到新 NAS 的 NFS 端口均超时，经 H 的转发也很慢，N 池迁移前须先解决直连路由和存储端放行，再测并发。P 池接入和普通用户权限仍需实测。新 NAS 实测 50 TiB，初步留 10 TiB 空余，按清单总量调整。[挂载与测速记录](../../maps/T75-nas10t-benchmark/tickets/01-mount-throughput/report.md) · [迁移瓶颈实测](../../maps/T77-nas-migration-throughput/tickets/02-n-pool-path/report.md)
3. **试点并分批复制。** 先取一份冻结数据、一份模型包和一组小文件。每批独立目录，记录实际字节、耗时和失败项。原消费者在目标节点实读或恢复后，由资产 owner 决定该批是否发布。失败批可重试，旧路径是回退入口。
4. **逐项切换。** 冻结发布物验收后可切新读取路径。持续写入作业保持原路径，待 TOS 备份可用后，由原 owner 按资产逐项切换。旧盘关键副本保留到 TOS 备份及恢复验收通过，再按原保护与删除流程处理。

复制完成、消费者切换和旧盘释放分别记数。容量与小文件性能随批次观察，不能用一次短测承诺长期吞吐。

### TOS 后续验收

关键资产至少每天形成一个 TOS 可恢复点，目标最多丢失 24 小时新增内容。NAS 快照与 TOS 历史版本先按 30 天规划，按实际容量和费用调整。首次接入时恢复一份冻结数据和一个模型包，此后每月做一次恢复演练。TOS 尚未接入时，旧盘副本承接恢复需要。[备份原则参考](https://www.cisa.gov/sites/default/files/publications/data_backup_options.pdf)

当前方案只覆盖方案与分批验收顺序。新 NAS 的容量、挂载和性能是时点观察，原始记录见[测速票](../../maps/T75-nas10t-benchmark/tickets/01-mount-throughput/ticket.md)。

首批真实备份及后续批次状态见 [T79 新 NAS 备份 map](../../maps/T79-nas-backup/map.md)。
