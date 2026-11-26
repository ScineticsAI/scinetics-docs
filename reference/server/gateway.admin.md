# 网关 · 运维规范

给负责网关运行的人（`wzc` 账号；n01 上该账号有免密 sudo，运维约定是只用于网关的两个 system 单元与 `/opt/ai-gateway/`）。用户操作见[使用说明](gateway.user.md)，原因见[设计说明](#网关--设计说明)。

命令状态标记：**已跑** = 只读执行并见到结果；**原稿已跑** = 来自原稿记录，未重跑；**未执行** = 会改变服务或数据，没有跑，来自原稿与单元文件。改状态的命令使用前自己确认。

## 事实速查

### 四个服务

| 服务 | 单元 | 监听 | 备注 |
|---|---|---|---|
| New API | `new-api.service`（system，`User=wzc`，`Restart=always`，`RestartSec=3`，`MemoryMax=4G`） | `*:3000` | SQLite，直连火山，不设代理变量；程序 `/opt/ai-gateway/new-api/new-api --port 3000 --log-dir /opt/ai-gateway/new-api/logs` |
| Sub2API | `sub2api.service`（system，`User=wzc`） | `127.0.0.1:18081` | 当前没有上游账号；出站代理 `http://10.200.1.3:28647`，`NO_PROXY` 含本机 |
| PostgreSQL | `ai-gateway-pg.service`（user） | `127.0.0.1:15432` | 库 `sub2api`；私有解包实例 |
| Redis | `ai-gateway-redis.service`（user） | `127.0.0.1:16380` | AOF 开，`maxmemory 512mb`，`noeviction` |

已跑：`new-api`、`sub2api`、`ai-gateway-pg`、`ai-gateway-redis` 均为 `active`；`ss -ltn` 见 `*:3000`、`127.0.0.1:18081`、`15432`、`16380`。用户单元在 `wzc` 未登录时存活依赖 `Linger=yes`。各二进制的版本以 `--version` 输出为准，本页不记。

### 路径

| 项 | 路径 |
|---|---|
| 根目录 | `/opt/ai-gateway/`（属主 wzc） |
| New API 数据（SQLite，WAL） | `/opt/ai-gateway/new-api/data/new-api.db` |
| New API 日志 | `/opt/ai-gateway/new-api/logs/oneapi-<启动时间>.log`，每次启动一个文件 |
| New API 环境文件 | `/opt/ai-gateway/.env`（0600） |
| Sub2API 程序与数据 | `/opt/ai-gateway/sub2api/` |
| Sub2API 日志 | `/opt/ai-gateway/logs/sub2api.log`（无 logrotate）；应用日志 `/opt/ai-gateway/sub2api/data/logs` |
| 单元文件 | `/etc/systemd/system/new-api.service`、`sub2api.service`（后者 root 0600，wzc 读不到）；用户单元在 `~/.config/systemd/user/` |
| PG / Redis 程序 | `/opt/ai-gateway/pgdata-root/usr/...`（`dpkg -x` 解包，单元里设 `LD_LIBRARY_PATH=/opt/ai-gateway/pgdata-root/usr/lib/x86_64-linux-gnu`） |
| PG 数据 / Redis 配置与数据 | `/opt/ai-gateway/pg-data`；`/opt/ai-gateway/redis-conf/`、`/opt/ai-gateway/redis-data/` |
| 备份 | `/opt/ai-gateway/backups/`（0700，与线上同一块盘） |
| 下载包 | `/opt/ai-gateway/dl/` |

### 密钥文件

`/opt/ai-gateway/secrets/`（目录 0700，文件 0600）。下表只列文件名与变量名，不含值。

| 文件 | 变量名 | 用途 |
|---|---|---|
| `new-api-admin.env` | `NEWAPI_ADMIN_USER`（`root`）、`NEWAPI_ADMIN_PASSWORD` | New API 后台管理员；管理接口认证见[下节](#管理接口认证) |
| `new-api-token.env` | 无变量，只有说明 | 已停用：当前版本没有长期系统访问令牌（`root` 的 `access_token` 为空，`/api/user/token` 路由不存在） |
| `hermes-gateway-token.env` | `HERMES_GATEWAY_KEY` | `wzc` 账号下令牌 `hermes-feishu`（只允许 `qwen3.8-flash`），hermes 飞书网关经 `http://127.0.0.1:13000/v1` 调用；同值写在 `~/.hermes/config.yaml` 的 `model.api_key` |
| `bailian-keys.env` | `BAILIAN_KEY_1`、`BAILIAN_BASE`、`BAILIAN_MODEL` | 百炼工作空间 Key、工作空间基址、模型名 |
| `new-api-users.env` | `NEWAPI_PASSWORD_WHY`、`NEWAPI_PASSWORD_WZC` | 普通用户初始密码 |
| `volc-keys.env` | `VOLC_KEY_1`…`VOLC_KEY_6`、`VOLC_BASE`、`VOLC_MODEL` | 火山方舟 Key、上游基址、模型名 |
| `sub2api.env` | `AUTO_SETUP`、`RUN_MODE`、`SERVER_HOST`、`SERVER_PORT`、`DATA_DIR`、`DATABASE_*`、`REDIS_*`、`ADMIN_*`、`JWT_SECRET`、`TOTP_ENCRYPTION_KEY` 等 | Sub2API 单元的 `EnvironmentFile` |
| `sub2api-admin.env` | `ADMIN_EMAIL`、`ADMIN_PASSWORD` | Sub2API 后台 |
| `sub2api-db.env` | `DB_NAME`、`DB_USER`、`DB_PASSWORD`、`DB_HOST`、`DB_PORT` | Sub2API 连 PG（备份恢复也用） |
| `pg-admin.env` | `PG_ADMIN_USER`、`PG_ADMIN_PASSWORD` | PG 超级用户 |
| `redis.env`、`redis-auth.conf` | `REDIS_PASSWORD`、`REDIS_HOST`、`REDIS_PORT`；`requirepass` 指令 | Redis 客户端信息；被 `redis.conf` include |

已跑：`ls` 确认以上 10 个文件存在；`/opt/ai-gateway/.env` 的变量名为 `SESSION_SECRET`、`CRYPTO_SECRET`、`SQLITE_PATH`、`GIN_MODE`、`TZ`、`CRITICAL_RATE_LIMIT`、`CRITICAL_RATE_LIMIT_DURATION`（只读变量名，未读值）。

## 账号与额度

- 自助注册已关（`RegisterEnabled=false`）。账号只能由管理员建。
- `root` 登录：观察（UTC 2026-11-25）`root` 用密码登录不要求验证码；此前文档记录为已启用两步验证，两者不一致，原因未查。agent 不持有验证器，遇到验证码要求就停下，不绕过。
- 现有普通用户：`why`、`wzc`。普通用户登录、建删自己的令牌、读自己的用量日志，不需要验证码。
- 额度目标：每个账号 1000（控制台显示值）。它只是 New API 的记账，不是火山真实账单，挡不住真实花费；改额度要二次验证（`SECURITY_PROOF_REQUIRED`），需要有验证器的人在场。
- 控制台菜单名称来自对 New API 界面的印象，未在界面上核对，以实际界面为准。

| 操作 | 要验证码吗 |
|---|---|
| 以 `root` 登录控制台 | 2026-11-25 观察为不要；此前记录为要，见上文 |
| 修改用户额度 | 要 |
| 新建用户账号 | 未核实 |
| 普通用户登录、建令牌、调用 | 不要（原稿已跑，用户 `why`） |

建账号（未执行）：`root` 登录 `http://10.200.1.3:3000` → 用户管理 → 添加用户 → 保存；初始密码私下告知，提醒用户登录后自己改，保持默认角色，不选管理员。给额度（未执行）：编辑用户，额度设 1000，输入验证码；回读用 `GET /api/user/self`。原稿已跑的回读：`why` 的 `quota`+`used_quota` 合计 500000000，由此倒推 500000 单位对应显示值 1，这是推算，未查配置。`wzc` 的额度没有回读过。

令牌由用户自己建，管理员不代建，也不发管理员令牌。

## 限流与环境变量

| 项 | 值 |
|---|---|
| 按用户限速 | 不开：`ModelRequestRateLimitEnabled=false` |
| 登录类接口限流 | `.env` 里 `CRITICAL_RATE_LIMIT=300`、`CRITICAL_RATE_LIMIT_DURATION=1200`（每个来源地址 1200 s 内最多 300 次；原默认 20 次） |
| 共用桶 | 登录、`/auth/refresh`、注册等共用一个桶 |
| 转发带来的影响 | H 池、P 池经转发的请求在网关看来来源都是 `127.0.0.1`，共用一个桶 |

改 `.env` 后要重启 new-api 才生效（未执行）。原稿已跑：读进程环境确认两个值已生效。放宽后的效果没有实测。

## 服务启停与日志

查状态（已跑，四个均 `active`）：

```bash
systemctl is-active new-api sub2api
systemctl --user is-active ai-gateway-pg ai-gateway-redis
ss -ltnp | grep -E ':(3000|18081|15432|16380)\b'
```

逐个探活（原稿已跑，结果依次为 `200`、`200`、`accepting connections`、`PONG`）：

```bash
curl -s -o /dev/null -w '%{http_code}\n' -I http://127.0.0.1:3000/
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:18081/health
export LD_LIBRARY_PATH=/opt/ai-gateway/pgdata-root/usr/lib/x86_64-linux-gnu
/opt/ai-gateway/pgdata-root/usr/lib/postgresql/18/bin/pg_isready -h 127.0.0.1 -p 15432
( set -a; . /opt/ai-gateway/secrets/redis.env; set +a
  REDISCLI_AUTH="$REDIS_PASSWORD" /opt/ai-gateway/pgdata-root/usr/bin/redis-cli -h 127.0.0.1 -p 16380 ping )
```

日志（原稿已跑，各有输出）：

```bash
journalctl -u new-api -n 100 --no-pager
ls -t /opt/ai-gateway/new-api/logs/ | head
tail -n 50 /opt/ai-gateway/logs/sub2api.log
journalctl --user -u ai-gateway-pg -n 100 --no-pager
journalctl --user -u ai-gateway-redis -n 100 --no-pager
```

- `journalctl -u new-api` 开头可能提示看不到其他用户的消息（wzc 不在 `adm`/`systemd-journal` 组），new-api 的条目仍可见。
- `journalctl -u sub2api` 为空是正常的，输出在 `sub2api.log`。日志里反复出现 `SMTP is not configured` 是正常的。
- `pg_isready`、`psql`、`pg_dump`、`redis-cli` 都要先设 `LD_LIBRARY_PATH`。

启停（**未执行**）。启动顺序先 PG、Redis，后 Sub2API；new-api 与它们无依赖：

```bash
systemctl --user start ai-gateway-pg.service
systemctl --user start ai-gateway-redis.service
sudo systemctl start sub2api.service
sudo systemctl start new-api.service
```

停止顺序相反：先 `sudo systemctl stop sub2api.service`，再 `systemctl --user stop ai-gateway-redis.service ai-gateway-pg.service`。只改一个服务就只 `restart` 它；改了单元文件先 `daemon-reload`（system 单元加 `sudo`，用户单元加 `--user`）。重启 new-api 会中断 `:3000` 上正在进行的请求；重启 PG 会断开 Sub2API 的连接。没有 sudo 就请有权限的人代执行。约定上 sudo 只用于本项目两个服务与 `/opt/ai-gateway/`。

崩溃拉起（原稿记录，`kill -9` 主进程）：new-api 约 3.3 s（n=3），sub2api 3.8 s（n=1），PG 2.25 s、Redis 2.21 s（各 n=1）。手工 kill 过 PG 主进程后，用 `ps -u wzc -o pid,ppid,args | grep postgres` 确认只有一棵进程树。

## 备份与恢复

限定：备份与线上在同一块盘，磁盘损坏时备份同样丢失；没有定时备份、异机拷贝和保留策略；**没有做过恢复演练**。`.env` 含 `CRYPTO_SECRET`，丢了它库里的加密字段无法恢复，必须与 SQLite 备份一起保存。

准备（目标文件已存在时换一个 `TS`，不覆盖）：

```bash
umask 077
export TS=$(date -u +%Y%m%dT%H%M%SZ)
D=/opt/ai-gateway/backups
export LD_LIBRARY_PATH=/opt/ai-gateway/pgdata-root/usr/lib/x86_64-linux-gnu
```

| 对象 | 命令 | 状态 |
|---|---|---|
| New API 的 SQLite（WAL 模式，不要直接 `cp`） | `python3` 以只读 URI 打开源库，`sqlite3.Connection.backup()` 写到 `$D/new-api-$TS.db`（系统无 `sqlite3` 命令行） | 原稿已跑一次：1,130,496 B，`integrity_check` 为 `ok` |
| `.env` | `cp -n /opt/ai-gateway/.env $D/new-api-env-$TS.copy` | 原稿已跑：245 B |
| PostgreSQL | `pg_dump -h 127.0.0.1 -p 15432 -U "$DB_USER" -d "$DB_NAME" -Fc -f $D/sub2api-pg-$TS.dump`，先 `set -a; . secrets/sub2api-db.env; set +a`，密码走 `PGPASSWORD` | 原稿已跑：538,442 B，`pg_restore -l` 1250 行 |
| Redis | `redis-cli -h 127.0.0.1 -p 16380 --rdb $D/redis-$TS.rdb`，先读入 `secrets/redis.env`，密码走 `REDISCLI_AUTH` | 原稿已跑：4,854 B，文件头 `REDIS` |

不要直接复制 `redis-data/dump.rdb`：它未经 BGSAVE、不含 `appendonlydir`，不一致。

核对（已跑，只读）：`ls /opt/ai-gateway/backups` 见 `new-api`、`sub2api-pg`、`redis` 各一组备份与两份 `.env` 副本。原稿记录目录内文件均为 `-rw-------`，SQLite 备份 `integrity_check` 为 `ok`，dump 可被 `pg_restore -l` 读出，RDB 文件头为 `REDIS`。这只证明文件完整可读。

恢复（**未执行**，会覆盖现有数据，先征得负责人同意；`.env` 要与该备份配套）：

- SQLite：停 `new-api`，用备份文件替换 `new-api.db` 并删除旧的 `-wal`、`-shm`，再启动。
- PG：先停 `sub2api`；在新开的 shell 里先读入 `sub2api-db.env`，再用 `pg_restore -h 127.0.0.1 -p 15432 -U "$DB_USER" -d "$DB_NAME" --clean --if-exists <dump>`（`--clean --if-exists` 会先删除同名对象再重建）。
- Redis：停 `ai-gateway-redis`，替换 `redis-data` 内文件（含 `appendonlydir`，AOF 优先于 rdb），再启动。

## 新增火山 Key

全部步骤**未执行**，会改线上配置。做法来自原稿的建渠道脚本 `chan.py`（在 `/nas/nas8/users/wzc/code/ai-gateway/maps/T2-pool-routing/tickets/08-add-four-channels/`）。当前线上渠道：`volc-1`…`volc-6`，type 45、权重 1、优先级 0、状态 1、`auto_ban` 1、`group` 为 `default`、模型 `deepseek-v4-1-flash-261017`、`base_url` 为 `https://ark.cn-beijing.volces.com`，每渠道一个互不相同的 Key。

动手前确认没有压测在跑。新渠道会改变其余渠道的被选份额（[设计说明](#同权重渠道的选择)），[容量实测](../../archive/server/reports/20261112-gateway-capacity.md)不再对应新的渠道数。

1. 在 `/opt/ai-gateway/secrets/volc-keys.env` 追加 `VOLC_KEY_<n>=...`（`<n>` 取下一个未用数字），用编辑器写，不进命令行或 shell 历史。与已有 Key 相同就不要新增。
2. 按[管理接口认证](#管理接口认证)取得访问令牌。
3. 先 `GET /api/channel/?p=1&page_size=50` 看同名渠道是否存在；不存在再 `POST /api/channel/`：

   ```json
   {"mode": "single",
    "channel": {"type": 45, "name": "volc-<n>", "key": "<取自 VOLC_KEY_<n>>",
                "base_url": "https://ark.cn-beijing.volces.com",
                "models": "<取自 VOLC_MODEL>", "group": "default",
                "priority": 0, "weight": 1, "status": 1}}
   ```

   `success` 不是 `true` 时读 `message`，不要重试到成功。直接复用 `chan.py` 时注意：它的循环范围写死为 `range(3,7)`，末尾还会发 12 个聊天请求，复用前改掉。
4. 核对：再 GET 一次，新渠道 `status` 为 1，其余字段与旧渠道一致且旧渠道没变；快照里不存 Key 字段。少量聊天请求没出现新渠道不说明配置有误（6 渠道下 12 次请求覆盖全部渠道的概率约 0.44，推算），多发几次。
5. 撤回：在后台把新渠道禁用，不删旧渠道、不改权重。禁用接口未核实，用后台界面。

## 管理接口认证

已跑（UTC 2026-11-25，`root`，n=1 轮）：登录响应里没有 `access_token`，只有 `session`、`user`、`access_expires_at`，令牌在登录后的刷新里取。

```bash
B=http://127.0.0.1:3000; CJ=$(mktemp)
set -a; . /opt/ai-gateway/secrets/new-api-admin.env; set +a
jq -n --arg u "$NEWAPI_ADMIN_USER" --arg p "$NEWAPI_ADMIN_PASSWORD" '{username:$u,password:$p}' \
  | curl -s --noproxy '*' -c $CJ $B/api/user/login -H 'Content-Type: application/json' -d @- -o /dev/null
AT=$(curl -s --noproxy '*' -X POST -b $CJ -c $CJ $B/api/user/auth/refresh -H 'New-Api-User: 1' | jq -r .data.access_token); rm -f $CJ
H=(-H "Authorization: Bearer $AT" -H "New-Api-User: 1")
curl -s --noproxy '*' "$B/api/channel/?p=1&page_size=50" "${H[@]}" | jq '.data.items[]|{id,name,type,status}'
```

- 访问令牌有效期很短（`access_expires_at`），每次操作前重新取；不要把它写进文件。登录算一次登录类请求，占共用限流桶。
- `/api/auth/refresh`、`/api/user/refresh` 不是刷新路由，只有 `/api/user/auth/refresh` 返回令牌。
- 只带 Cookie 调管理接口得 `Unauthorized, invalid access token`。

## 新增百炼渠道

当前线上渠道除 `volc-1`…`volc-6` 外有 `bailian-1`（id 7）：type 1（OpenAI）、权重 1、优先级 0、状态 1、`group` 为 `default`、模型 `qwen3.8-flash`。Key 与基址在 `secrets/bailian-keys.env`。已跑（UTC 2026-11-25）：创建后读回字段一致；用临时令牌经网关测 `/v1/models`（两个模型）、非流式、流式加 `enable_thinking: true`（逐块返回 `reasoning_content`）均成功，各 1 次，只说明可用；火山模型同时仍返回 200。

- `sk-ws-` 开头的 Key 属于百炼工作空间，要用工作空间专属基址 `https://ws-<id>.cn-beijing.maas.aliyuncs.com`，不是通用的 `dashscope.aliyuncs.com`。
- 渠道 type 用 1（OpenAI），base_url 写到 `…/compatible-mode`，请求路径为 `…/compatible-mode/v1/chat/completions`。type 17（阿里通义）没有试。
- 新增模型：先用 `GET <基址>/compatible-mode/v1/models`（带 Key）核对 id，再把模型名追加到渠道的 `models`。同一 Key 的限流由百炼侧决定，直连时 `qwen-turbo` 曾返回 429。

创建请求体（Key 从文件读，不进命令行）：

```bash
set -a; . /opt/ai-gateway/secrets/bailian-keys.env; set +a
jq -n --arg k "$BAILIAN_KEY_1" --arg b "$BAILIAN_BASE/compatible-mode" --arg m "$BAILIAN_MODEL" \
 '{mode:"single",channel:{type:1,name:"bailian-1",key:$k,base_url:$b,models:$m,group:"default",priority:0,weight:1,status:1}}' \
 | curl -s --noproxy '*' -X POST $B/api/channel/ "${H[@]}" -H 'Content-Type: application/json' -d @-
```

## SSH 转发服务与共享入口

H 池、P 池连不上 n01 的 3000 端口，经 systemd 用户单元（属 `wzc`，文件在各集群共享 HOME 的 `~/.config/systemd/user/`）转发，`ssh -N -L …`，带 `ExitOnForwardFailure=yes`、`ServerAliveInterval=30`、`Restart=always`、`RestartSec=5`。`ConditionHost` 决定单元在哪些节点启动，其余节点显示 `inactive` 是预期的。

| 单元 | 监听 | 所在节点 | ssh 目标 |
|---|---|---|---|
| `ai-gateway-tunnel`（H 池） | `127.0.0.1:13000` | h01、h02、h07、h08 | n01 的 `127.0.0.1:3000` |
| `ai-gateway-tunnel-via-h01` | `127.0.0.1:13000` | h03、h04 | h01 的 `127.0.0.1:13000`（二级转发） |
| `ai-gateway-tunnel-via-h02` | `127.0.0.1:13000` | h05、h06 | h02 的 `127.0.0.1:13000`（二级转发） |
| `ai-gateway-local`（N 池，套接字 + `systemd-socket-proxyd`） | `127.0.0.1:13000` | n01–n04 | `10.200.1.3:3000` |
| `ai-gateway-shared`（H 池） | `172.16.0.4:13000` | h01 | n01 的 `127.0.0.1:3000` |
| `ai-gateway-tunnel`（P 池） | `127.0.0.1:13000` | p01–p04（无 `ConditionHost`，共享 HOME，登录时都会启动，预期如此） | n01 的 `127.0.0.1:3000` |
| `ai-gateway-shared`（P 池） | `10.0.0.5:13000` | p01 | n01 的 `127.0.0.1:3000` |

已跑（只读 ssh 到 h01、p01 查看）：

- h01 上 `ai-gateway-tunnel`、`ai-gateway-shared` 为 `active`，`via-h01`、`via-h02` 为 `inactive`；`ss` 见 `172.16.0.4:13000` 与 `127.0.0.1:13000`；本机 `/api/status` 得 200。
- p01 上 `ai-gateway-tunnel`、`ai-gateway-shared` 为 `active`；`ss` 见 `10.0.0.5:13000` 与 `127.0.0.1:13000`；本机 `/api/status` 得 200。
- 单元里的 `ConditionHost` 同时写了旧主机名和新主机名（如 `h100t-0[1278]` 与 `h0[1278]`），二级转发单元的 ssh 目标仍写旧别名 `h100t-01`、`h100t-02`。没有改它们。
- h02–h08 与 p02–p04 的单元状态未逐台核对。

状态检查（在对应节点上，换成本机对应的单元名）：

```bash
systemctl --user is-active ai-gateway-tunnel
systemctl --user is-enabled ai-gateway-tunnel
ss -ltn | grep ':13000'
```

重启（**未执行**，只有 `wzc` 或获授权的人做）：`systemctl --user restart ai-gateway-tunnel`；共享入口把单元名换成 `ai-gateway-shared`，只在 h01 或 p01 上。

原稿记录的转发实测：在 p03 对转发进程 `kill -9`，5.5 s 后被拉起，隧道恢复 200（n=1）。整机重启后自启，以及 H 池与两个共享入口的 kill 重连，没有测。

## 故障判断

在出问题的那台上按顺序查，停在第一个不对的地方。

1. 共享入口 `curl $B/api/status` 不是 200，但本机 `http://127.0.0.1:13000/api/status` 是 200：问题在共享入口所在节点（h01 或 p01）的 `ai-gateway-shared` 或集群内网。看该单元与 `ss -ltn | grep :13000`；用户暂时改用本机转发。
2. 本机转发也不是 200：看本机对应单元是否 `active`、是否有 `127.0.0.1:13000`。按上表确认单元名，别被其他节点的 `inactive` 单元误导。
3. h03–h06 的本机转发不通而本机单元 `active`：它们经 h01 或 h02 二级转发，先查 h01 或 h02 上的 `ai-gateway-tunnel`。
4. 转发 `active` 仍不通：转发走 `ssh n01`，依赖 n01 的 sshd 与 `wzc` 的免密。到 n01 查 `systemctl is-active new-api` 和 `curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000/api/status`。n01 或这条通路出问题时，h、p 两个集群同时不可用。
5. `/api/status` 是 200 但调用得 401：令牌问题。登录得 429：被限流。503 `model_not_found`：模型名不在列表里或网关问题，见[使用说明](gateway.user.md#遇到错误)。
6. 要确认某个渠道是否可用：用后台账号 `GET /api/channel/` 看 `status`；`auto_ban` 开启，满足禁用条件的渠道会被禁用，条件没有细读。

## 磁盘

已跑：`df -h /` 为总 877G、已用 271G、剩 562G。Sub2API 日志没有 logrotate，会一直增长。

## 网关 · 设计说明

为什么这样搭、监听范围、安全边界、同权重渠道怎么选、哪些没做。不含步骤和密钥值。数值与路径见[运维规范](gateway.admin.md)，使用见[使用说明](gateway.user.md)。凡工单没有记载理由、由写作者推出的原因标"推算"。

### 要解决的问题

客户端只认一个地址和一种令牌，后面接多个上游账号。当前只有火山方舟一路（6 个 Key，模型 `deepseek-v4-1-flash-261017`）。设计上留了 Codex（OAuth 账号号池）一路，没有实现。

### 请求怎么流动

```
 客户端 (Bearer 令牌)
      |  POST /v1/chat/completions
      v
 +--------------------+  *:3000
 | New API            |  令牌校验 -> 按模型+分组找渠道 -> 同优先级同权重内抽一个
 | (SQLite 存渠道/日志) |
 +----+----------+----+
      |          |
      | 当前     | 设计上留的位置，未实现
      v          v
 火山方舟 x6    Sub2API 127.0.0.1:18081 ---> 上游（经 http://10.200.1.3:28647 代理）
 (直连)              |        |
                     v        v
              PostgreSQL    Redis
          127.0.0.1:15432  127.0.0.1:16380
```

火山一路只经过 New API，直连方舟，不经代理，也不碰 Sub2API、PostgreSQL、Redis。Sub2API 那一支是设计上的位置，不是已验证的链路：没有账号，经代理的上游调用从未测过。

### 为什么是 New API 加 Sub2API

两者各管一类上游。New API 是通用的 OpenAI 兼容网关，按渠道（上游 Key）、模型名和分组分发，火山的 Key 直接配成渠道。Sub2API 把订阅类账号（这里指 Codex OAuth）变成号池，需要账号登录和会话管理，自带 PostgreSQL 与 Redis 依赖。并列而不合一，是因为上游性质不同：Key 直连与 OAuth 账号池。这段概括来自项目目标与 Sub2API 的依赖要求（PG 15+、Redis 7+），没有独立的产品调研，"为什么不用别的网关"没有讨论。

### 为什么是原生二进制加 systemd

- 范围里写明不做 Docker，n01 上也没有 docker/podman。
- 官方预编译二进制放进 `/opt/ai-gateway/`，用 SHA256 对 Release 校验和。
- systemd 提供开机自启和崩溃拉起（`Restart=always`，拉起耗时见[运维规范](gateway.admin.md#服务启停与日志)）。
- 共享主机上，原生部署让新增监听和进程可以逐项对账：部署前后 `ss -ltn` 的差异恰为本项目的四个端口（原稿记录）。

### 为什么 PostgreSQL 和 Redis 用私有实例、用户单元

- 系统自带版本不够：apt 里 PostgreSQL 14、Redis 6.0.16，而 Sub2API 要求 PG 15+、Redis 7+。
- 决定不装系统服务：用官方 apt 仓库的 .deb，`dpkg -x` 解包到 `/opt/ai-gateway/pgdata-root/`，不跑 postinst、不建系统用户、不改系统 apt。
- 因此用 `systemctl --user` 的用户单元托管，不需要 sudo；`wzc` 开了 `Linger=yes`。
- `wzc` 在 n01 有免密 sudo；运维约定是 sudo 只用于两个 system 单元（new-api、sub2api）与 `/opt/ai-gateway/`。用户单元不需要 sudo，这一对应是推算，不是工单明说的理由。
- 代价：Sub2API 是系统单元，无法在 unit 里声明依赖用户单元的 PG、Redis，只能靠启动顺序约定。

### 端口与监听范围

| 端口 | 绑定 | 持有者 | 为什么 |
|---|---|---|---|
| 3000 | `*` | new-api | New API 默认端口；没有找到只绑本机的选项 |
| 18081 | 127.0.0.1 | sub2api | 契约原写 8080，该端口被他人进程占用，8080 的进程不动 |
| 15432 / 16380 | 127.0.0.1 | postgres / redis-server | 避开 5432、6379（推算：工单只写"避开"，未写具体冲突对象） |
| 13000 | 127.0.0.1（各节点本机转发） | `ssh -L` 转发 | 见下节 |
| 13000 | 172.16.0.4（h01）/ 10.0.0.5（p01） | 共享入口 | 只绑所在集群内网地址 |

除 3000 外，网关自己的服务全部只绑 `127.0.0.1`。`*:3000` 的含义是"集群内网可达"，不做公网入口；是否再收窄到 `127.0.0.1` 或加防火墙，没有决定。同一端口承载 API 与控制台。集群里其他用户能连到 `*:3000` 是推算；能不能调用靠账号和令牌，网络层没有限制。

### 转发层

n01–n04 能直连网关地址 `10.200.1.3:3000`（n01–n04 均测过）。N 池另有一个本机入口 `127.0.0.1:13000`（套接字转发到该地址），让所有集群的默认地址一致。H 池、P 池连不上（从 p01 实测连接失败，n=1 节点；H 池未测直连），所以各加一层 SSH 转发，目标都是 n01 自己的 `127.0.0.1:3000`，走现成的 `ssh n01` 互信通路，不另建受限密钥，也不再部署第二套网关。具体单元见[运维规范](gateway.admin.md#ssh-转发服务与共享入口)。

- **共享入口加本机转发**：每个集群在一个节点上起绑内网地址的转发，其他节点直接用，避免每台各配一条隧道；每台另保留 `127.0.0.1:13000` 的本机转发作备用。取舍：共享入口是单点；备用只覆盖共享入口所在节点的故障，不覆盖 n01 或 `ssh n01` 通路的故障。
- **为什么只绑内网地址**：绑 `127.0.0.1` 其他节点连不上，绑 `0.0.0.0` 会连公网网卡也打开。绑所在集群的内网地址，本集群节点能访问，不对公网暴露。
- **h03–h06 为什么二级转发**：h01、h02、h07、h08 能 `ssh n01`，h03–h06 连 n01 的 ssh 端口超时。原因没有查（推测是 n01 一侧对来源地址有限制，未证实，没有去改）。所以 h03/h04 经 h01、h05/h06 经 h02，代价是多一跳，且依赖 h01/h02 的转发。
- **为什么用 `ConditionHost`**：同一集群各节点共享 `$HOME`，用户单元文件和 `enable` 链接是共享的；不加限制，每个节点登录时都会尝试启动全部转发单元，造成端口占用或误启动共享入口。`ConditionHost=` 让单元只在对应主机名上运行，其他节点上 `inactive` 是预期的。
- **转发的局限**：转发进程以 `wzc` 的完整身份运行；同集群所有节点与其上的容器都能连到端口，没有令牌不能使用；经转发的请求在网关看来来源都是 `127.0.0.1`，共用登录类限流桶。"公网不通"只从 n01 各测一次（约 6 秒无响应，属被过滤，不是被拒绝），不能证明任何来源都连不上。

### 安全边界

- **账号**：自助注册已关（`RegisterEnabled=false`）；`PasswordRegisterEnabled` 仍为真，但注册入口整体已关，不单独起作用（据原稿记录，未复核）。`root` 已启用两步验证，agent 不持有验证器；取舍：改额度需要有验证器的人在场，账号被盗用的风险更低。
- **额度**：每账号 1000（显示值），只是 New API 的记账，不是火山的真实账单；真实花费由火山 Key 决定，6 个渠道共用这批 Key。
- **限速**：不开按用户限速（用户明确决定），所以一个用户可以把渠道打满、影响其他人；容量见[容量实测](../../archive/server/reports/20261112-gateway-capacity.md)。登录类接口限流调为每 1200 s 300 次，取舍：暴力猜密码保护变弱，主要靠密码强度。
- **普通用户看不到渠道名**：用量日志里 `channel_name` 为空串，只有数字 `channel`。
- **代理只给 Sub2API**：集群代理规范是 opt-in 且不用于大文件下载（见[出站代理规范](outbound-proxy.user.md)）；火山一路直连即可，推算：经代理只多一跳。二进制与 .deb 的下载也是直连。
- **密钥存放**：凭据在 `/opt/ai-gateway/secrets/` 与 `/opt/ai-gateway/.env`，文档与工单只记路径和变量名；原稿记录用 secrets 里长度 ≥12 的值对工单、scratch、docs 做过 grep，0 命中。`CRYPTO_SECRET` 丢失则库里加密字段无法恢复。凭据与服务同机同盘，权限靠文件模式，没有密钥管理服务，也没有轮换流程。
- **sudo 约定**：账号本身有免密 sudo；约定只用于复制单元文件、`daemon-reload`、`enable --now`，范围限两个 system 服务与 `/opt/ai-gateway/`。这是约定，不是权限上的限制。

### 同权重渠道的选择

6 个配置完全相同的火山渠道，请求数不是各占 1/6。算法描述来自对 New API 源码（`QuantumNous/new-api`，与线上二进制同一发布标签；标签与提交号记在原稿 `ai-gateway-v1/archive/docs-20261112/explanation/channel-selection.md`）的转述；转述者之外没有人独立重读源码。已核对的只有网关一侧的条件：`.env` 没设 `MEMORY_CACHE_ENABLED`，New API 启动日志有 `REDIS_CONN_STRING not set, Redis is not enabled`。线上二进制是否由该标签构建没有核对，只有 `--version` 输出与标签一致。下面的份额都是推算，不是实测。

New API 有两条选渠道路径，取决于内存渠道缓存是否开启：

1. 内存缓存路径：同优先级渠道按权重随机，权重会乘以平滑因子，两个权重为 1 的渠道精确 50/50。
2. 数据库路径：每个渠道权重加常数 10，在 `[0, 总和)` 抽随机数，按数据库返回顺序逐个减去权重，判断条件 `<= 0`，比 `< 0` 多给第一行一个名额。数据库对并列行不保证顺序，推测多数是主键顺序（转述者的猜测，未验证）。

未开启 `MEMORY_CACHE_ENABLED` 且未启用 Redis 时走数据库路径；本网关两项都没设，所以按转述它走数据库路径。

推算份额：6 个权重为 1 的渠道，每个算 11，总和 66，份额为 18.2 / 16.7 / 16.7 / 16.7 / 16.7 / 15.2（%），首行略多、末行略少。2 渠道时是 54.5 / 45.5。因此不能称 6 个渠道"均衡"，也不能称"不均衡"：已知算法下首行略多，6 渠道的实测（n=60，计数 15 / 9 / 8 / 10 / 6 / 12）只证明每个渠道都被选到过，样本太小看不出这种差距。

2 渠道下的实测偏斜：n=900 里 volc-1 510 / volc-2 390（56.7%）。若真是 50/50，单侧 p 约 3.6e-5；若按 54.5%，期望 490.9，510 的单侧 p 约 0.107。所以数据库路径的转述若属实，偏斜可以由算法解释且方向一致；但"volc-1 就是数据库返回的第一行"和"测试期间没有渠道被自动禁用"都没有核对，只能说"可能解释"。p 值假设每次是独立单次抽样；重试和渠道亲和（默认规则只匹配 `gpt-*` 的 `/v1/responses` 与 `claude-*` 的 `/v1/messages`）若起作用会破坏该假设，与本网关模型名和端点是否匹配没有核对。

一个可检验的预测（未运行）：数据库路径成立时，2 渠道下一次 n≥2000 的新运行应得约 1091 / 909 ± 22。一种尚未试过的改法：据转述，把 `MEMORY_CACHE_ENABLED` 设为 `true` 后改走内存缓存路径，同权重渠道精确均分；它会改运行中服务的配置，需要用户批准。

重试与自动禁用：`RetryTimes` 默认 0（转述）；只有一个优先级层时，重试会在同层重新抽，失败渠道可能被再次选中。渠道开了 `auto_ban`，满足条件的会被禁用并在下次缓存同步后从候选里去掉；禁用条件没有细读。

### 数据放在哪里

New API 用 SQLite（WAL），Sub2API 用 PostgreSQL，Redis 开 AOF。SQLite 免去一个外部依赖，适合单机、写入量小的网关；代价是备份不能直接复制 `.db` 文件。程序、数据与备份同在 `/opt/ai-gateway/` 这块盘，磁盘损坏时备份同样丢失。

### 没有实现的部分

- **Codex / Sub2API 渠道**：没有做，也没有 `session_id` 粘性联调。集群的代理规范写明编码助手认证只属于本人账号、不共享令牌；公司共用号池是否在厂商条款与公司规定内，须用户本人确认，目前未决，也不是本项目能代答的。
- **火山真实配额**：账号的真实 RPM/TPM 没读取（需火山控制台）；`/responses` 与 `web_search` 没测。
- **备份**：没有定时备份、异机拷贝、保留策略，Sub2API 日志没有 logrotate；恢复步骤从未执行过。
- **转发**：整机重启后自启、H 池与共享入口的 kill 重连没测。
- **公网、全局 Nginx/TLS/域名、计费策略、多机高可用、Docker**：不在范围内。
