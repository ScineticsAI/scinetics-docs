# 集群资源与文档入口

持续的每用户 GPU 用量、空置率与项目小时摘要见 [GPU 用量与项目小时报告](#gpu-用量与项目小时报告)。

公网入口 `https://cluster.scinetics.ai/`：资源监控、普通文档、管理员文档同域。**人机校验只有一个位置——Cloudflare Access**。应用层不再有登录页、账号密码和会话 Cookie（2026-11-08 切换 Access 直连，2026-11-10 清除残留代码）。

## 现役链路

```
浏览器 → Cloudflare Access（唯一认证点）
        → cloudflared-cluster-panel.service（QUIC + token file，metrics 回环 20242）
        → 127.0.0.1:18080  server.py
```

- `server.py` 只监听回环地址，不直接暴露公网；端口 18080 由 `cluster-dash.service` 拉起。
- `EnvironmentFile=/etc/cluster-dash/admin.env`，其中 `CLUSTER_DOCS_ADMIN_TOKEN` 是管理员文档的独立令牌（`/admin/docs/*` 需带 `X-Docs-Admin-Token`，否则 404）。
- 数据站 `data.scinetics.ai` 走另一条链路：Caddy `127.0.0.1:18844`（`scinetics-data-origin.service`），静态正本 `~/workspace/sites/scinetics-data-dash/dist`。

## 路由与权限

| 路径 | 行为 |
| --- | --- |
| `/`、`/index.html` | 资源看板（含 `window.BOOTSTRAP` 首屏数据） |
| `/api/status` | 集群状态 JSON，`Cache-Control: no-store` |
| `/docs/*` | 普通文档：benchmark、data、models/init、models/milestone/v0、服务器用户指南 |
| `/admin/docs/*` | 管理员文档：需 `X-Docs-Admin-Token`，缺失即 404 |
| `/login`、`/auth/*` | 已下线，返回 404 |

文档响应一律 `no-store`；查看器只渲染 Markdown，不提供原始数据、权重或日志下载。侧栏显示真实英文目录名与 `.md` 后缀，正文用中文。

## 部署

```bash
cd ~/docs/server/dashboard
python3 -m py_compile server.py
sudo systemctl restart cluster-dash
sudo systemctl status cluster-dash --no-pager
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:18080/api/status
```

- Python 改动需重启服务；HTML/Markdown 改动刷新页面即生效。
- cloudflared 侧改动：`sudo systemctl restart cloudflared-cluster-panel`，token 在 `/etc/cloudflared/`。
- 上传/下载受限的节点数据仍只走 node_exporter，不经过本服务。

## 资源池

| 池 | 节点 | 存储 | 采集方式 |
| --- | --- | --- | --- |
| N 池（H100 四节点） | n01 / n02 / n03 / n04 | `/nas/nas8` | 本机 node_exporter |
| P 池（Pro5000 四节点） | p01…p04 | `/nas/nas8` | 本机 node_exporter |
| H 池（H100 八节点） | h01…h08 | 30T，`/mnt/h100t-30t` | 逐台走 `h100t-0N-metrics` 受限密钥 |

H 池说明见 [h01 集群](overview.md#h01-集群h01h08-八节点池)。n01 以 root 通过 `/root/.ssh/config` 里的 `h100t-0N-metrics`（SSH 别名沿用旧名，对应 h0N）（公网入口见池文档）用同一把受限密钥连接各节点的 `cluster-monitor` 系统账号，只允许运行固定的只读 `/mnt/h100t-30t/services/monitor/metrics.py`，不允许 shell、端口转发、代理转发。密钥与固定的 known_hosts 存于 n01 `/etc/cluster-dash/h100t-metrics`（600）、`h100t.known_hosts`；公钥在共享盘 `services/monitor/.ssh/authorized_keys`，八台共用。每台节点另需 `node_exporter`（`nodeexp` 用户，监听 9104）。

节点标识与存储池定义在 `server.py` 的 `NODES` / `NAS_POOLS` 常量中；新增节点同步改这两处，不要只改前端。

## 计算指标口径

- **CPU 忙碌率**：两次 `node_cpu_seconds_total` 采样的总时间扣掉 idle 与 iowait 后除以总时间；I/O 等待单列。首次采样显示“采样中”。`load` 是排队/运行负载，不等于 CPU 忙碌率。
- **网络**：每个节点卡片列出 node_exporter 发现的非回环、非容器虚拟接口及 UP/DOWN、收发速率（累计计数器按相邻采样求差），每 3 秒刷新。bond 与物理成员会重复计数，接口流量无法按应用拆分。
- **GPU**：显存占用、计算活跃（`utilization.gpu`，采样窗口内有内核运行的时间比例）、DRAM 活跃。三者都不是有效 FLOP/s。
- **MFU** 是训练任务指标，需结合模型有效 FLOPs、实测 token/step 吞吐、GPU 数与对应精度峰值算力；共享集群不能从设备层 GPU util 推出 MFU，需比较时在实验记录中登记口径与时间窗口。

带日期的记录已移到[报告](../../archive/server/reports/20261110-ops-change-records.md)，本页只写现状。

## GPU 用量与项目小时报告

`cluster-gpu-monitor.service` 在 n01 的 wzc 用户级 systemd 中持续运行，复用现有看板的回环 `/api/status`。每 60 秒保存 N、H、P 三池 16 个节点、128 张 GPU 的状态，每个 UTC 小时结束后输出该小时报告。用户已启用 linger，退出登录后服务继续运行；异常退出由 systemd 重启。

### 查看报告

- [当前统计窗口](../../../.local/state/cluster-gpu-monitor/reports/latest.md) 的实际路径为 `/nas/nas8/users/wzc/.local/state/cluster-gpu-monitor/reports/latest.md`；这是私有本地文件，不是网站公开路由。
- 每小时 Markdown 和 JSON：`/nas/nas8/users/wzc/.local/state/cluster-gpu-monitor/reports/YYYY-MM-DDTHH00Z.*`。
- 项目代码摘要：`/nas/nas8/users/wzc/.local/state/cluster-gpu-monitor/projects-latest.md`；历史保存在同目录的 `project-reports/`。
- SQLite 采样账本：`/nas/nas8/users/wzc/.local/state/cluster-gpu-monitor/usage.sqlite3`。
- [部署与验证记录](../../archive/experiments/maps/T53-gpu-monitor/tickets/01-monitor/ticket.md) 的仓库路径为 `archive/maps/T53-gpu-monitor/tickets/01-monitor/ticket.md`。

以上产物以 0700 目录、0077 umask 保存，不新增公开路由。代码位于 `/nas/nas8/users/wzc/code/gpu-monitor/`。

### 如何理解数字

- GPU-hours 是采样估算的用卡时长，按资源池和 GPU 型号分列；不是 FLOPs，不把 H100 与 Pro5000 当作等价算力。
- 卡上有进程、有显存占用或 util 大于零，均记为占用。三者均为零才记空置。因此占卡等待也属于占用，但实际活跃率可以为零。
- 每个系统用户的参与时长可以在共享卡上重复；分摊时长按同卡用户数均分，是记账约定，不是测得的计算份额。
- 空置率以有效观测时间为分母，同时显示完整容量、未知时间和覆盖率。离线、指标缺失、过期数据及超过两次采样间隔的空档不记为空置；服务启动前没有数据的时段也记未知。
- `root` 是系统账号。代码路径推断的负责人单独列在项目摘要中，不将推断当作确认身份。
- API 时间及 scrape 状态用于判断新鲜度；上游没有提供设备采集时间，不能识别 exporter 内部指标冻结。

### 项目摘要

`gpu-project-summary.timer` 每个 UTC 小时的 `00:10` 触发一次。固定只读程序通过已配置的集群账号读取正在使用 GPU 的进程入口、最多五层同用户父进程、有限长度的源码和 README，提取模块说明、入口与顶层符号。不会执行被读取的项目代码，也不读取环境变量或保存完整命令行。

摘要是静态代码说明，不能证明模型效果、任务成功或实际训练吞吐。没有说明或无法访问时明确标为未知；短于扫描周期的任务可能没有代码摘要。GPU 账本采样独立运行，不等待代码读取。

### 管理

在 n01 的 wzc 宿主机终端执行：

```bash
systemctl --user status cluster-gpu-monitor.service
systemctl --user list-timers gpu-project-summary.timer
journalctl --user -u cluster-gpu-monitor.service -n 30
systemctl --user restart cluster-gpu-monitor.service
```

停止监控与小时摘要：

```bash
systemctl --user disable --now cluster-gpu-monitor.service gpu-project-summary.timer
```

停止不会删除账本或报告。重启后追加采样，缺失时段保持未知。首次运行只有部分小时的数据，应结合覆盖率阅读。
