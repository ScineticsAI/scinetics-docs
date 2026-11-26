# 网关 · 使用说明

给在集群终端调用网关的人。管理员操作见[运维规范](gateway.admin.md)，原因见[设计说明](gateway.admin.md#网关--设计说明)。

命令状态标记：**已跑** = 在 n01、h01、p01 上只读执行并见到结果；**原稿已跑** = 来自原稿记录的普通用户实测，未重跑；**未执行** = 没跑。聊天请求的样本很小，只说明命令可用。

## 先决条件

1. 有账号。自助注册已关，找管理员（[建账号并给额度](gateway.admin.md#账号与额度)）。
2. 自己建令牌；不用管理员令牌，不把令牌写进代码或文件。
3. 令牌只从环境变量读。

## 选地址

| 你在哪 | 优先 | 备用 |
|---|---|---|
| n01–n04 | `http://127.0.0.1:13000` | `http://10.200.1.3:3000` |
| h01–h08 | `http://127.0.0.1:13000` | `http://172.16.0.4:13000` |
| p01–p04 | `http://127.0.0.1:13000` | `http://10.0.0.5:13000` |

```bash
B=http://127.0.0.1:13000     # 所有集群相同
curl -s --noproxy '*' -o /dev/null -w '%{http_code}\n' $B/api/status     # 应为 200
```

已跑：n01–n04 用 `examples/call.py` 默认地址各发一次真实请求，均成功；h01、p01 本机入口得 200。本机入口不通时先换备用地址，再看[故障判断](gateway.admin.md#故障判断)。

终端开了 `http_proxy` 时，内网地址要绕过代理：curl 加 `--noproxy '*'`，Python 里 `session.trust_env = False`。

## 建令牌

二选一。

- 浏览器：打开 `http://10.200.1.3:3000` 登录，在令牌页新建（界面操作未执行）。
- API（原稿已跑）：先登录取访问令牌和用户编号，再建令牌并取明文，用完删除。

```bash
read -rsp "密码: " PW; echo
LOGIN=$(jq -n --arg u "你的用户名" --arg p "$PW" '{username:$u,password:$p}' \
  | curl -s --noproxy '*' $B/api/user/login -H 'Content-Type: application/json' -d @-)
unset PW
AT=$(echo "$LOGIN" | jq -r .data.access_token); UID_=$(echo "$LOGIN" | jq -r .data.user.id)
H=(-H "Authorization: Bearer $AT" -H "New-Api-User: $UID_")
curl -s --noproxy '*' $B/api/token/ "${H[@]}" -H 'Content-Type: application/json' \
  -d '{"name":"my-token","remain_quota":0,"unlimited_quota":true,"expired_time":-1,"model_limits_enabled":false,"group":""}'
TID=$(curl -s --noproxy '*' "$B/api/token/?p=1&page_size=10" "${H[@]}" | jq -r '.data.items[] | select(.name=="my-token") | .id')
export GATEWAY_API_KEY=$(curl -s --noproxy '*' -X POST $B/api/token/$TID/key "${H[@]}" | jq -r .data.key)
# 不再使用时删除：curl -s --noproxy '*' -X DELETE $B/api/token/$TID "${H[@]}"
```

调用时令牌前加 `sk-`。控制台复制的令牌通常已带前缀；API 取回的明文不带。

## 查可用模型

```bash
curl -s --noproxy '*' $B/v1/models -H "Authorization: Bearer sk-$GATEWAY_API_KEY" | jq -r '.data[].id'
```

原稿已跑：输出 `deepseek-v4-1-flash-261017`。把请求里的 `model` 设成列表里的 id；传别的名字得 HTTP 503，错误码 `model_not_found`（原稿已跑）。

## 非流式调用

```bash
curl -s --noproxy '*' $B/v1/chat/completions \
  -H "Authorization: Bearer sk-$GATEWAY_API_KEY" -H "Content-Type: application/json" \
  -d '{"model":"deepseek-v4-1-flash-261017","messages":[{"role":"user","content":"用一句话说你好"}],"max_tokens":200}' \
  | jq '.choices[0].message.content, .choices[0].finish_reason, .usage'
```

原稿已跑（`max_tokens` 200）：HTTP 200，`finish_reason` 为 `stop`。该模型会输出推理内容，推理 token 计入 `completion_tokens`；`finish_reason` 是 `length` 或正文被截断时，调大 `max_tokens`。

## 流式调用

```bash
curl -sN --noproxy '*' $B/v1/chat/completions \
  -H "Authorization: Bearer sk-$GATEWAY_API_KEY" -H "Content-Type: application/json" \
  -d '{"model":"deepseek-v4-1-flash-261017","stream":true,"messages":[{"role":"user","content":"数到三"}],"max_tokens":300}'
```

原稿已跑（`max_tokens` 300）：返回 SSE 的 `data:` 行，拼接各块 `delta.content` 得到完整回答。`reasoning_content` 与 `content` 是两个字段，推理阶段 `content` 为空串。读不到逐块输出时检查 curl 是否加了 `-N`。

## Python 示例

只依赖 `requests`。地址用环境变量 `GATEWAY_BASE_URL` 改（默认 `http://127.0.0.1:13000/v1`，各集群相同）。未执行。

```python
import json, os, requests

BASE = os.environ.get("GATEWAY_BASE_URL", "http://127.0.0.1:13000/v1")
KEY = os.environ["GATEWAY_API_KEY"]          # 令牌只从环境变量读
MODEL = "deepseek-v4-1-flash-261017"

s = requests.Session()
s.trust_env = False                          # 内网地址必须直连
s.headers["Authorization"] = f"Bearer sk-{KEY}"

def chat(prompt, stream=False):
    return s.post(f"{BASE}/chat/completions", timeout=60, stream=stream,
                  json={"model": MODEL, "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": 128, "stream": stream})

r = chat("用一句话介绍上海"); r.raise_for_status()
print(r.json()["choices"][0]["message"]["content"])

with chat("从 1 数到 5，用逗号隔开", stream=True) as r:
    r.raise_for_status()
    for line in r.iter_lines(decode_unicode=True):
        if not line or not line.startswith("data:"):
            continue
        data = line[5:].strip()
        if data == "[DONE]":
            break
        print(json.loads(data)["choices"][0]["delta"].get("content") or "", end="", flush=True)
print()
```

认证头统一加 `sk-`；脚本本身没有重跑。

## 看自己的用量和额度

```bash
curl -s --noproxy '*' "$B/api/log/self?p=1&page_size=5&type=2" "${H[@]}" \
  | jq '.data.items[] | {token_name, model_name, prompt_tokens, completion_tokens, quota}'
```

原稿已跑。普通用户在日志里看不到渠道名（`channel_name` 为空串，只有数字 `channel`），这是预期。额度是 New API 的记账，不是火山的真实账单。

## 遇到错误

| 现象 | 处理 |
|---|---|
| 401 | 令牌错误或没读入；确认 `[ -n "$GATEWAY_API_KEY" ]` |
| 登录 429 | 登录类接口按来源地址限流，每 1200 s 最多 300 次；H 池、P 池经转发的人共用来源 `127.0.0.1`。登录一次，之后用令牌调 `/v1/...`（该接口不走此限流，来自对源码的阅读，未实测） |
| 503 `model_not_found` | 模型名不在 `/v1/models` 列表里，或网关故障；见[故障判断](gateway.admin.md#故障判断) |
| 其他 5xx | 通知管理员；容量边界见[容量实测](../../archive/server/reports/20261112-gateway-capacity.md) |
| 额度用完 | 找管理员加额度 |
| 浏览器开控制台 | 浏览器所在机器要能访问 `10.200.1.3:3000`，或自己 `ssh -L` 转发；未测 |

## AI 中转站（网关）

集群内网的统一模型入口：客户端只认一个地址和一种令牌，后面接火山方舟的 6 个 Key。本页与 gateway.admin.md、gateway.design.md 是它的维护正本。

### 相关页面

管理员：[运维规范](gateway.admin.md)；设计与安全边界：[设计说明](gateway.admin.md#网关--设计说明)；容量实测：[容量实测](../../archive/server/reports/20261112-gateway-capacity.md)。

### 一眼看懂

| 项 | 内容 |
|---|---|
| 对外模型 | `deepseek-v4-1-flash-261017`（火山方舟，6 个渠道）、`qwen3.8-flash`（阿里云百炼，1 个渠道）。接口兼容 OpenAI：`/v1/chat/completions`、`/v1/models` |
| 部署位置 | n01（执行器节点编号 node-3）上的 `/opt/ai-gateway/`，原生二进制加 systemd，无 Docker |
| 谁能用 | 集群内网用户。自助注册已关，账号由管理员建；令牌由用户自己在控制台建 |
| 凭据 | 不在文档树内。只记所在文件路径与变量名（见[运维规范](gateway.admin.md#密钥文件)） |

### 入口地址

**所有集群的默认地址都是本机 `http://127.0.0.1:13000/v1`**，在哪台机器上都一样。本机入口出问题时才用下面的备用地址。

| 你在哪 | 默认 | 备用 |
|---|---|---|
| H100 四节点 n01–n04 | `http://127.0.0.1:13000` | `http://10.200.1.3:3000`（直连） |
| H 池 h01–h08 | `http://127.0.0.1:13000` | `http://172.16.0.4:13000`（共享入口） |
| P 池 p01–p04 | `http://127.0.0.1:13000` | `http://10.0.0.5:13000`（共享入口） |

N 池的本机入口由 systemd 套接字转发到 `10.200.1.3:3000`；H 池、P 池连不上 `10.200.1.3:3000`，经 SSH 转发到 n01 的 `127.0.0.1:3000`。原因与取舍见[设计说明](gateway.admin.md#转发层)。

### 主机名对照

本目录使用新名字。旧名只在这张表里出现。

| 现名 | 旧名 | 地址 |
|---|---|---|
| n01 / n02 / n03 / n04 | node-3 / node-7 / node-12 / node-16 | 10.200.1.3 / .7 / .12 / .16 |
| h01…h08 | h100t-01…08（单机 h100-test 现为 h08） | 172.16.0.4 / .5 / .6 / .7 / .8 / .9 / .88 / .99 |
| p01…p04 | pro5000-1…4（主机名 VM-0-5/9/11/3-ubuntu） | 10.0.0.5 / .9 / .11 / .3 |

资源执行器 `cluster-resource-executor` 的节点编号没有改，仍是 node-3/7/12/16 与 pro5000-1…4；`run-id@node` 里写的是这些执行器节点编号。

### 范围

当前上游是火山和百炼两路，都由 New API 直连。Codex（Sub2API 渠道）没有实现；Sub2API、PostgreSQL、Redis 在运行但没有上游账号。详见[设计说明](gateway.admin.md#没有实现的部分)。
