# 服务器新人手册：从公钥登录到日常工具

本页供第一次使用集群的同学照着操作：先在自己电脑生成SSH密钥，再以本人账号登录，确认资源池和目录，最后配置Python、编码助手与网页转发。示例中的 `wzc` 只是说明路径；登录时必须换成本人账号。wzc有管理员sudo权限，不代表新账号也有；下面的操作都不要求sudo。

## 1. 在自己电脑准备公钥

先向管理员取得：本人Linux账号、获准登录的资源池、SSH入口和端口、是否需要跳板，以及入口主机的SSH指纹。Linux的SSH登录与网页登录是两套身份；开通其中一个不会自动开通另一个。

在**本人电脑**的终端执行。先检查文件，已有同名密钥就继续用它或选择新文件名；生成器问是否覆盖时不要覆盖原密钥。

```bash
mkdir -p "$HOME/.ssh"
chmod 700 "$HOME/.ssh"
ls -l "$HOME/.ssh/scinetics_ed25519" "$HOME/.ssh/scinetics_ed25519.pub"
```

只有确认这两个文件不存在时，才生成新密钥。口令由本人设置，不写入命令：

```bash
ssh-keygen -t ed25519 -f "$HOME/.ssh/scinetics_ed25519" -C '<本人账号>@scinetics'
cat "$HOME/.ssh/scinetics_ed25519.pub"
ssh-keygen -lf "$HOME/.ssh/scinetics_ed25519.pub"
```

把以 `ssh-ed25519` 开头的**公钥一整行**交给管理员，请其确认已为本人账号开通指定资源池。没有 `.pub` 后缀的文件是私钥，只留在本人电脑，不上传服务器、不发聊天、不放公共目录。第三条命令显示的是你的公钥指纹，不是下一步需要核对的服务器主机指纹。

## 2. 第一次登录与确认身份

以下尖括号都必须替换成管理员确认的值。在本人电脑执行：

```bash
ssh -i "$HOME/.ssh/scinetics_ed25519" -p '<SSH端口>' '<本人账号>@<SSH入口地址>'
```

首次连接时，将SSH显示的**服务器主机指纹**与管理员给出的指纹核对，一致才输入 `yes`。若指纹不一致或出现 `REMOTE HOST IDENTIFICATION HAS CHANGED`，先停止并联系管理员，不直接删除旧记录绕过提示。

进入服务器后执行：

```bash
whoami
hostname
printf 'HOME=%s\n' "$HOME"
id
getent passwd "$(whoami)"
```

账号必须是本人，主机须属于获准资源池，HOME须与下表匹配。以wzc为例，N/P池都是 `/nas/nas8/users/wzc`，H池是 `/mnt/h100t-30t/users/wzc`；其他用户替换最后一段。发现不符就退出并报告，不借用他人账号继续操作。

## 3. 认识N、P、H三个资源池

| 池 | 节点与网络 | 本人HOME | 本池公共存储 |
|---|---|---|---|
| N：4台H100 | n01–n04；内网10.200.1.3、.7、.12、.16 | `/nas/nas8/users/<本人账号>` | `/nas/nas1/shared` |
| P：4台PRO5000 | p01–p04；内网10.0.0.5、.9、.11、.3 | `/nas/nas8/users/<本人账号>` | `/nas/nas1/shared` |
| H：8台H100 | h01–h08；内网172.16.0.4–.9、.88、.99 | `/mnt/h100t-30t/users/<本人账号>` | `/mnt/h100t-30t/shared` |

**同池共享HOME，不等于跨池共享数据。** N和P的路径虽然同名，实际是不同存储；H还有独立共享卷。在n01创建 `/mnt/h100t-30t/...` 不会把文件写进H池，可能只会写满n01系统盘。`/data`、`/data0`、本地NVMe与 `/tmp` 也不能当作跨节点共享目录。

N池的外部登录入口由管理员提供；内网地址不保证能从你的电脑直接连接。P池已登记的公网主机为p01 `42.192.205.139`、p02 `124.221.97.180`、p03 `111.229.7.78`、p04 `124.222.176.200`，端口与账号开通范围仍须按管理员给的信息使用。

H池的公网SSH映射如下；同一个公网IP对应不同端口，不能漏掉 `-p`：

| 节点 | SSH公网地址 | 端口 |
|---|---|---:|
| h01 | 221.237.209.240 | 1604 |
| h02 | 221.237.209.240 | 1605 |
| h03 | 221.237.209.241 | 1606 |
| h04 | 221.237.209.241 | 1607 |
| h05 | 221.237.209.242 | 1608 |
| h06 | 221.237.209.242 | 1609 |
| h07 | 221.237.209.176 | 16088 |
| h08 | 221.237.209.176 | 16089 |

例如获准使用h01后，从本人电脑执行：

```bash
ssh -i "$HOME/.ssh/scinetics_ed25519" -p 1604 '<本人账号>@221.237.209.240'
```

登录后可用下面两条只读命令确认当前HOME实际所在挂载，不能只看目录名：

```bash
findmnt -T "$HOME"
df -h "$HOME"
```

## 4. 服务器之间登录：公钥、agent与跳板

“节点互信”需要同时满足网络可达、目标节点开通本人账号/公钥、客户端持有可用认证。共享HOME里的 `authorized_keys` 是服务器允许谁登录的清单，**它不会让服务器自动拥有你的私钥**。N/P/H分别开通，不能从同池共享HOME推导跨池已经授权。

优先在自己电脑直接连接目标，或使用管理员确认的跳板。以下均在**本人电脑**执行：

```bash
# 电脑上的ssh-agent暂存本人密钥；不要把私钥复制到跳板机
eval "$(ssh-agent -s)"
ssh-add "$HOME/.ssh/scinetics_ed25519"
ssh-add -l

# 跳板与目标账号、端口均须已开通，且跳板能访问目标
ssh -J '<本人账号>@<跳板地址>:<跳板SSH端口>' \
    -i "$HOME/.ssh/scinetics_ed25519" -p '<目标SSH端口>' \
    '<本人账号>@<目标地址>'
```

ProxyJump让本地SSH通过跳板到目标认证，不要求把私钥放在跳板上。H池与N池内网并未直接互通，不能把 `172.16...` 地址随意填到N池跳板后面。

只有确需在可信服务器上再发起SSH、且管理员允许时，才在本地用 `ssh -A` 转发agent；远端的管理员或被入侵进程可能借用这个认证通道，所以不要向不可信主机转发，不在全局配置启用 `ForwardAgent yes`。

```bash
# 本人电脑：已有ssh-agent且ssh-add -l能列出本人密钥
ssh -A -i "$HOME/.ssh/scinetics_ed25519" -p '<SSH端口>' '<本人账号>@<可信入口>'

# 登录服务器后：检查转发是否存在，再连接已授权的同池节点
ssh-add -l
ssh '<本人账号>@<同池目标节点名>'
```

第二跳仍须核对目标主机指纹。若 `ssh-add -l` 显示无agent，退回电脑使用ProxyJump；不要为图方便拷贝私钥。`exit` 退出服务器；本人电脑可用 `ssh-add -d "$HOME/.ssh/scinetics_ed25519"` 从agent移除这把密钥。

## 5. 个人目录、共享存储与权限

在服务器上建立自己的目录：

```bash
mkdir -p "$HOME"/code "$HOME"/envs "$HOME"/docs "$HOME"/tmp
cd "$HOME/code"
ls -ld "$HOME"
```

`code`放源代码，`envs`放Python环境，`docs`放笔记，`tmp`放可重建临时文件。唯一原件、重要数据和模型不放临时区。大文件先确认实际存储池、可写目录与空间；可见路径不等于获准覆盖内容。

公共缓存放本池 `shared`，个人令牌和编码助手登录态留在本人HOME。普通账号通常能写本人HOME和本池公共共享区，其他公司数据盘按单独授权使用；不要依照wzc的管理员权限尝试sudo，也不要删除公共目录中他人的文件。

```bash
printf 'HOME=%s\nSHARED=%s\nHF_HOME=%s\n' "$HOME" "$PATH_SHARED" "$HF_HOME"
test -w "$HOME" && printf '本人HOME可写\n'
findmnt -T "$HOME"
df -h "$HOME"
```

共享缓存变量为空时先重新登录；仍为空就联系管理员，别把N池路径硬填到H池。共享HOME下的配置对同池多节点可见，避免同时修改同一配置或同一个 `authorized_keys`。机器本地临时状态不手动迁到共享盘。

## 6. 用uv创建独立Python环境

在服务器检查工具：

```bash
command -v uv python3 git
uv --version
```

缺少uv时联系管理员补入口，不使用sudo安装，不另启一套conda。以下在本人HOME创建一个练习环境；Python版本须是本机可用或已获准下载的版本：

```bash
uv venv "$HOME/envs/learning" --python 3.11
source "$HOME/envs/learning/bin/activate"
python -c 'import sys; print(sys.executable); print(sys.version)'
```

路径应位于本人 `envs/learning`。在已准备好的软件代码目录安装其依赖，例如该目录确有 `requirements.txt` 时：

```bash
uv pip install -r requirements.txt
```

装依赖需要网络；代理的流量边界见本页下文。退出环境用 `deactivate`，下次用同一条 `source` 命令进入。不要把虚拟环境与系统Python混用，也不要对系统Python执行 `sudo pip`。

## 7. Codex、Claude、Herdr与Glow

先检查本机入口；版本以实际输出为准：

```bash
command -v codex claude herdr glow
codex --version
claude --version
herdr --version
glow --version
```

Codex与Claude是终端编码助手，选择一个本人已开通的服务使用即可。先进入自己的代码目录，再启动，按提示登录**本人的服务账号**：

```bash
cd "$HOME/code/<自己的代码目录>"
codex
# 或者使用：claude
```

CLI能启动不代表模型服务已登录。不要复制他人的API key、token或登录目录。系统包装器可能要求目录登记，或在代理故障时拒绝启动；记录错误请管理员处理，不直接绕过包装器调用内部二进制。工具修改文件后仍要阅读差异；它的成功提示不代替本人检查。

Herdr管理终端工作区与持久会话。在支持交互终端的本人环境中执行：

```bash
herdr --help
herdr --session learning
```

在自己的会话里打开终端和编码助手，通过界面查看会话与面板。再次运行同一会话名可接续；不要停止别人的Herdr服务，也不要用管理命令批量关闭未知面板。若当前终端嵌套导致按键冲突，退出内层后从普通SSH终端重进。

Glow用于阅读本地Markdown：

```bash
glow "$HOME/docs/<文件名>.md"
glow "$HOME/docs"
```

文件模式用方向键或空格翻页，`q`退出；目录模式用方向键或 `j/k`选择、Enter打开、`q`退出。纯文本可用 `less`，不要把二进制当文档打开。需要保存非交互渲染时用 `glow --pager=false '<Markdown文件>'`。

### 推荐组合与日常顺序

推荐 **Herdr＋Codex或Claude Code＋一套适用的skills**。Herdr负责保存和组织终端工作区；编码助手负责读代码、修改和运行检查；skills提供提问、实施、验证与复核的方法，不是模型账号或额外算力。

长期研究可以了解 [sliu-skill](https://github.com/Steven51516/sliu-skill)，日常软件开发可以了解 [mattpocock/skills](https://github.com/mattpocock/skills)。按实际工作选择一套已批准、已配置的流程即可，不需要同时安装两套。本页给出操作顺序，打开项目链接不是开始工作的前置条件；这里不执行任何安装。

1．在本人的Herdr会话中打开终端，进入要修改的代码仓库，先看分支与现有改动：

```bash
cd "$HOME/code/<自己的代码目录>"
git status --short
git branch --show-current
```

2．在同一目录启动Codex或Claude Code，先说清楚目标、允许修改的范围与完成标准。已有skills时让助手按适用流程工作；没有时也能直接使用下面的说明。

```text
先阅读这个仓库的说明和现有改动。我要完成：<一个具体目标>。
允许修改：<文件或模块范围>；完成标准：<可观察行为>。
先指出缺失信息，给出一个小步骤，再实施并运行与改动相关的检查。
保留现有他人改动，说明实际结果和未验证项；不要自动提交或推送。
```

3．一次做一个可检查的小改动。让助手说明运行了什么测试、成功或失败的结果；命令失败时先理解原因，不把“文件已生成”当成功。依赖和测试命令以该仓库现有配置为准。

4．本人复核代码及测试证据。让助手解释每个变更为何需要，再看真实差异：

```bash
git diff --stat
git diff
git status --short
```

已暂存的改动另看 `git diff --cached`；新文件不会显示在普通 `git diff` 中，需要打开阅读。确认范围和行为正确后，再按仓库约定决定是否提交。Herdr会话可保留供下次继续，但不会替你保证代码正确。

## 8. 出站代理：按资源池选择

普通终端默认直连；代理变量只影响当前shell及其后继进程，不会替SSH建立跨池网络，也不会赋予网页访问权限。HTTP代理不是SSH端口，不能拿它做 `ssh -p`。

| 池 | 普通终端入口 | 编码助手边界 |
|---|---|---|
| N | 内网mixed代理 `10.200.1.3:28647`；须在授权集群网络内 | 系统Codex/Claude使用受管专用代理，失败时拒绝启动 |
| H | 每节点本机回环 `127.0.0.1:28647`；agent专用 `127.0.0.1:52947` | 52947由系统包装器管理，不作为通用下载口；不套N池地址 |
| P | p01实查普通 `cluster-proxy-on` 已停用，提示编码助手和Git使用系统配置 | 不提供或猜测通用代理IP/端口；p02–p04的当前开关未实查，按所在节点提示处理 |

N/H在当前服务器终端使用已安装开关：

```bash
command -v cluster-proxy-on cluster-proxy-off
if proxy_settings="$(cluster-proxy-on)"; then
  eval "$proxy_settings"
fi
unset proxy_settings
# 仅查看端点，不输出用户名、密码或完整环境
python3 - <<'PY'
import os
from urllib.parse import urlsplit
for key in ('http_proxy', 'https_proxy', 'all_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY'):
    value = os.environ.get(key)
    if value:
        u = urlsplit(value)
        print(key, u.scheme, u.hostname, u.port)
PY
```

若开关返回“已停用”或失败，不手工填一个旧地址强行开启。检查开关本身是否成功时，可先单独运行 `cluster-proxy-on` 看非凭据错误提示；不要把输出贴入公共记录。P池实查停用即按上表处理。

完成后关闭；关闭动作只作用于当前终端，已经启动的进程可能仍保留启动时环境：

```bash
eval "$(cluster-proxy-off)"
unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY
```

Git HTTPS与Git SSH不是同一网络路径。编码助手使用专用包装器，不因清除普通shell代理就改为直连。权重、数据集、镜像和批量传输默认直连或使用批准镜像；确需代理进行大流量下载，先向管理员说明目标、体量、时段与落盘位置，不能把代理分享给其他机器。

## 9. 用SSH端口转发访问服务器网页

服务器上的 `127.0.0.1` 指服务器本机，你电脑浏览器里的 `127.0.0.1` 指电脑。要访问仅监听服务器回环的网页服务，保持一个SSH隧道，再用电脑浏览器访问本地端口。

先确认本人有权访问目标服务，并取得服务所在节点及端口。以下在**本人电脑**执行；本地8888空闲，远端端口替换成已知服务端口：

```bash
ssh -N -o ExitOnForwardFailure=yes \
  -L '127.0.0.1:8888:127.0.0.1:<服务器服务端口>' \
  -i "$HOME/.ssh/scinetics_ed25519" -p '<SSH端口>' \
  '<本人账号>@<服务所在节点入口>'
```

保持该终端开启，在本人电脑浏览器输入 `http://127.0.0.1:8888`；目标若使用HTTPS，按其原协议用 `https://127.0.0.1:8888`。服务自身的认证仍需完成。按 `Ctrl-C` 只关闭这条本人隧道，不会停止远端服务。

需要跳板时在同一命令中加 `-J '<本人账号>@<跳板地址>:<跳板端口>'`，最终SSH目标仍是服务所在节点。服务在h02而SSH登录h01时，转发目标的 `127.0.0.1` 是h01，不会自动找到h02。

本地8888已占用就改8889，并同步浏览器地址。保持本地绑定 `127.0.0.1`，不使用 `0.0.0.0` 或 `-g` 暴露给旁人。端口转发用于已授权服务，不把集群代理转为公共代理。

## 10. 使用个人模型网关

需要程序调用模型时，先向 **wzc申请本人完整SK**，并确认可用模型和额度。SK只用于本人调用，不能写入文档、代码、Git、聊天或命令行参数，也不要发给编码助手。不要使用管理员令牌或自行创建无限额度令牌。

集群终端默认API地址是 `http://127.0.0.1:13000/v1`，走本机内网入口，必须绕过普通HTTP/SOCKS代理。已有核验覆盖DeepSeek的OpenAI兼容API；这不是承诺网关提供所有OpenAI模型。**网关SK不是Codex或Claude Code的登录凭据**；那两个工具仍使用各自本人服务账号，不能把此SK当通用登录方式。

### 先列模型，再由本人选一个

以下示例只依赖Python标准库。先在服务器终端关闭shell命令追踪，再隐藏输入wzc提供的**完整SK**；它已含所需前缀，脚本不再拼接 `sk-`：

```bash
set +x
read -rsp '本人完整网关SK（不回显）: ' GATEWAY_API_KEY
printf '\n'
export GATEWAY_API_KEY
```

接着把以下无密钥脚本保存到自己的练习目录。脚本从环境变量读取SK，明确禁用环境代理；错误时只输出状态与处理建议，不打印Authorization、SK或服务端错误正文。

```bash
mkdir -p "$HOME/code/learning"
cat > "$HOME/code/learning/gateway_demo.py" <<'PY_GATEWAY'
import json
import os
import sys
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:13000/v1"


def main():
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode not in ("models", "chat"):
        print("用法：python gateway_demo.py models 或 chat")
        return 2
    key = os.environ.get("GATEWAY_API_KEY", "")
    if not key.startswith("sk-") or key != key.strip() or any(c.isspace() for c in key):
        print("请重新输入本人完整SK；不加第二个sk-前缀，不输出密钥检查。")
        return 2
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def request(path, payload=None):
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            BASE + path, data=data,
            headers={"Authorization": "Bearer " + key,
                     "Content-Type": "application/json"},
        )
        with opener.open(req, timeout=60) as response:
            return json.load(response)

    try:
        available = request("/models")
        ids = [row["id"] for row in available["data"]
               if isinstance(row.get("id"), str)]
        if mode == "models":
            print("可见模型ID（可见不等于已获准消费，先确认额度）：")
            for model_id in ids:
                print(model_id)
            if not ids:
                print("列表为空；联系wzc确认权限。")
            return 0
        model = os.environ.get("GATEWAY_MODEL", "")
        if not model or model not in ids:
            print("GATEWAY_MODEL须是本次列表中的完整ID；未发送聊天请求。")
            return 2
        result = request("/chat/completions", {
            "model": model,
            "messages": [{"role": "user", "content": "用一句话说你好。"}],
            "max_tokens": 64, "stream": False,
        })
        choice = result["choices"][0]
        print(choice["message"].get("content") or "正文为空；可能输出预算不足。")
        print("结束原因：", choice.get("finish_reason", "未知"))
        return 0
    except urllib.error.HTTPError as error:
        code = error.code
        error.close()
        if code == 401:
            print("HTTP 401：确认完整SK已export且没有重复sk-前缀；仍失败联系wzc。")
        elif code == 429:
            print("HTTP 429：暂停，稍后有限重试；持续限流或额度不足联系wzc。")
        elif 500 <= code <= 599:
            print("HTTP 5xx：核对模型ID与上游状态，联系wzc；不连续重试。")
        else:
            print("HTTP请求失败，状态码：", code)
        return 1
    except (urllib.error.URLError, TimeoutError):
        print("无法连接本机网关或请求超时；确认所在节点入口，联系wzc。")
        return 1
    except (ValueError, KeyError, TypeError, IndexError):
        print("返回结构不符合预期；不打印响应原文，联系wzc。")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
PY_GATEWAY
python3 "$HOME/code/learning/gateway_demo.py" models
```

读到实际模型ID后，确认本人获准使用它及相关额度，再输入完整ID；不自动选择列表第一项，也不照抄过期型号：

```bash
read -rp '从刚才列表选择已获准使用的完整模型ID: ' GATEWAY_MODEL
export GATEWAY_MODEL
python3 "$HOME/code/learning/gateway_demo.py" chat
unset GATEWAY_API_KEY GATEWAY_MODEL
```

`chat`会重读模型列表并校验选择，然后只发**一个**最小非流式聊天请求，不自动重试。64 token是小额演示上限；推理模型可能把预算用于推理而没有正文，这不等于完整功能故障。提高预算前先确认额度。模型回复仍须当作未验证内容阅读。

### 从自己电脑打开网关控制台

电脑无法直接访问服务器回环。用本人的已授权SSH账号连接一个可用的集群节点，在**本人电脑**运行：

```bash
ssh -N -o ExitOnForwardFailure=yes \
  -L '127.0.0.1:13000:127.0.0.1:13000' \
  -i "$HOME/.ssh/scinetics_ed25519" -p '<SSH端口>' \
  '<本人账号>@<已授权服务器入口>'
```

保持隧道终端，在电脑浏览器输入 `http://127.0.0.1:13000`。控制台仍需本人获准的网页登录；SSH隧道不绕过认证，也不代表SK可以当网页登录密码。若本地13000被占用，把 `-L` 的第一个端口改成13001，浏览器也改用13001；远端端口仍为13000。用完按Ctrl-C关闭本人隧道。

401先检查完整密钥、环境变量与是否重复前缀，不打印密钥；429先等待并有限退避重试，再找wzc核额度；5xx核实际模型ID和上游状态后联系wzc。报告节点、时间和状态码即可，不转发密钥、认证头或服务端错误正文。

## 11. 常见问题与最小排查

| 现象 | 先检查什么 | 怎样处理 |
|---|---|---|
| SSH超时/无法解析主机名 | 入口公网/内网、端口、是否需跳板；别名是否只在服务器配置 | 用管理员确认的完整入口，不猜跨池内网路由 |
| `Permission denied (publickey)` | 本人账号、`-i`文件、公钥是否已开通指定池 | 用 `ssh -v`观察认证阶段；只报脱敏错误，不发私钥 |
| 主机指纹变化 | 是否入口/端口填错，管理员是否更换主机 | 核验前停止，不自动清除known_hosts |
| 第二跳无法认证 | 本地agent是否加载、远端是否收到agent、目标账号权限 | 优先从电脑ProxyJump，不复制私钥到服务器 |
| HOME可见但内容不同 | 当前到底是N、P还是H；实际挂载是什么 | `hostname`、`printf '%s\n' "$HOME"`、`findmnt -T "$HOME"` |
| 写文件失败/空间不足 | 本人路径、权限、磁盘空间 | `ls -ld '<目录>'`、`df -h '<目录>'`；不sudo抢写或删除他人数据 |
| uv/python指向错误 | 是否激活正确环境 | `command -v python`及 `python -c 'import sys; print(sys.executable)'` |
| Codex/Claude退出78或代理失败 | 所在池、系统包装器、当前代理状态 | 报节点、时间与脱敏错误；不绕过防直连保护 |
| 工具要求登录或返回401 | 本人服务账号是否已开通，登录是否过期 | 按工具提示重新登录本人账号，不借凭据 |
| 浏览器拒绝连接 | 隧道终端是否还在、本地端口是否一致、SSH目标是否服务节点 | 检查SSH错误及服务实际监听端口；无权限时找管理员 |
| 网页能开但拒绝访问 | 服务自身认证与授权 | SSH成功不等于网页授权，使用本人获准身份 |

报告故障时给出资源池、节点、本人账号、发生时间、执行到哪一步和脱敏错误文字。密码、私钥、API token、订阅地址及完整认证日志都不随报告发送。
