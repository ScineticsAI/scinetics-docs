#!/usr/bin/env python3
"""Serve static cluster dashboard and /api/status from node_exporter."""
from __future__ import annotations

import html
import hmac
import base64
import hashlib
import json
import mimetypes
import os
import re
import subprocess
import threading
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from http.cookies import SimpleCookie

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
DOCS_ROOT = Path(os.environ.get("CLUSTER_DOCS_ROOT", "/nas/nas8/users/wzc/docs")).resolve()
DOCS_BLOCK = {".git", ".env", ".feishu-user.json", "__pycache__"}

NODES = [
    ("node-3", "http://10.200.1.3:9100/metrics"),
    ("node-7", "http://10.200.1.7:9100/metrics"),
    ("node-12", "http://10.200.1.12:9100/metrics"),
    ("node-16", "http://10.200.1.16:9100/metrics"),
    ("pro5000-1", "ssh://cvm-1"),
    ("pro5000-2", "ssh://cvm-2"),
    ("pro5000-3", "ssh://cvm-3"),
    ("pro5000-4", "ssh://cvm-4"),
]

SAMPLE_RE = re.compile(
    r'^([a-zA-Z_:][a-zA-Z0-9_:]*)\{([^}]*)\}\s+([^\s]+)'
    r'|^([a-zA-Z_:][a-zA-Z0-9_:]*)\s+([^\s]+)'
)
LABEL_RE = re.compile(r'([a-zA-Z_][a-zA-Z0-9_]*)="([^"]*)"')


def parse_prom(text: str) -> list[tuple[str, dict[str, str], float]]:
    out: list[tuple[str, dict[str, str], float]] = []
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        m = SAMPLE_RE.match(line)
        if not m:
            continue
        try:
            if m.group(1):
                name, labels_s, val_s = m.group(1), m.group(2), m.group(3)
                labels = dict(LABEL_RE.findall(labels_s))
            else:
                name, labels, val_s = m.group(4), {}, m.group(5)
            out.append((name, labels, float(val_s)))
        except ValueError:
            continue
    return out


def fetch(url: str, timeout: float = 2.5, proxy: str | None = None) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "cluster-dash"})
    if proxy:
        opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({"http": proxy, "https": proxy})
        )
        with opener.open(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", "replace")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def pick(samples, name, **want) -> float | None:
    for n, labels, val in samples:
        if n != name:
            continue
        if all(labels.get(k) == v for k, v in want.items()):
            return val
    return None


SKIP_FS = {
    "tmpfs",
    "overlay",
    "squashfs",
    "autofs",
    "cgroup",
    "cgroup2",
    "proc",
    "sysfs",
    "devtmpfs",
    "ramfs",
    "nsfs",
    "rpc_pipefs",
    "iso9660",
    "devpts",
    "securityfs",
    "tracefs",
    "hugetlbfs",
    "mqueue",
    "debugfs",
    "pstore",
    "bpf",
    "configfs",
    "fusectl",
    "binfmt_misc",
}
NAS_MOUNTS = [f"/nas/nas{i}" for i in range(1, 9)]
NAS_POOLS = [
    {
        "id": "h100",
        "label": "H100 四节点池",
        "prefer": "node-3",
        "node_ids": ["node-3", "node-7", "node-12", "node-16"],
        "mounts": [f"/nas/nas{i}" for i in range(1, 9)],
        "shared": "/nas/nas1",
        "user": "/nas/nas8",
    },
    {
        "id": "pro5000",
        "label": "Pro5000 四节点池",
        "prefer": "pro5000-1",
        "node_ids": ["pro5000-1", "pro5000-2", "pro5000-3", "pro5000-4"],
        "mounts": [f"/nas/nas{i}" for i in range(1, 9)],
        "shared": "/nas/nas1",
        "user": "/nas/nas8",
    },
]
def filesystems(samples) -> list[dict]:
    by_mp: dict[str, dict] = {}
    for n, labels, val in samples:
        if n not in (
            "node_filesystem_size_bytes",
            "node_filesystem_avail_bytes",
        ):
            continue
        mp = labels.get("mountpoint", "")
        fstype = labels.get("fstype", "")
        if not mp or fstype in SKIP_FS:
            continue
        if mp.startswith(("/run", "/sys", "/dev", "/proc", "/snap", "/boot/efi", "/var/lib/kubelet")):
            continue
        rec = by_mp.setdefault(
            mp,
            {
                "mount": mp,
                "fstype": fstype,
                "device": labels.get("device", ""),
                "size": 0.0,
                "avail": 0.0,
            },
        )
        if n.endswith("size_bytes"):
            rec["size"] = val
        elif n.endswith("avail_bytes"):
            rec["avail"] = val
    return list(by_mp.values())


def nic_bytes(samples, direction: str) -> dict[str, float]:
    metric = (
        "node_network_receive_bytes_total"
        if direction == "rx"
        else "node_network_transmit_bytes_total"
    )
    out: dict[str, float] = {}
    for n, labels, val in samples:
        if n != metric:
            continue
        dev = labels.get("device", "")
        if not dev or dev.startswith("lo") or dev.startswith("veth") or dev.startswith("docker"):
            continue
        out[dev] = val
    return out


def nic_gauge(samples, metric: str) -> dict[str, float]:
    return {
        labels["device"]: val
        for n, labels, val in samples
        if n == metric and labels.get("device") and labels["device"] != "lo"
    }


def build_node(id_: str, samples: list, err: str | None) -> dict:
    if err:
        return {"id": id_, "ok": False, "error": err}
    mem_t = pick(samples, "node_memory_MemTotal_bytes") or 0
    mem_a = pick(samples, "node_memory_MemAvailable_bytes") or 0
    cpu_count = 0
    cpu_total = cpu_idle = cpu_iowait = 0.0
    for n, labels, val in samples:
        if n == "node_cpu_seconds_total":
            cpu_count = max(cpu_count, int(float(labels.get("cpu", "0"))) + 1)
            mode = labels.get("mode", "")
            # guest time is already included in user/nice by Linux /proc/stat.
            if mode not in {"guest", "guest_nice"}:
                cpu_total += val
                if mode == "idle":
                    cpu_idle += val
                elif mode == "iowait":
                    cpu_iowait += val
    load1 = pick(samples, "node_load1") or 0
    root_size = pick(samples, "node_filesystem_size_bytes", mountpoint="/", fstype="ext4")
    root_avail = pick(samples, "node_filesystem_avail_bytes", mountpoint="/", fstype="ext4")
    if root_size is None:
        root_size = pick(samples, "node_filesystem_size_bytes", mountpoint="/") or 0
        root_avail = pick(samples, "node_filesystem_avail_bytes", mountpoint="/") or 0

    gpus = []
    procs = []
    for n, labels, val in samples:
        if n == "cluster_gpu_info":
            gpus.append(
                {
                    "index": labels.get("gpu", ""),
                    "uuid": labels.get("uuid", ""),
                    "name": labels.get("name", ""),
                    "util": None,
                    "mem_used": None,
                    "mem_total": None,
                    "temp": None,
                    "power": None,
                    "dram_util": None,
                }
            )
        elif n == "cluster_gpu_process_memory_bytes":
            procs.append(
                {
                    "uuid": labels.get("uuid", ""),
                    "pid": labels.get("pid", ""),
                    "user": labels.get("user", ""),
                    "process": labels.get("process", ""),
                    "mem": val,
                }
            )

    by_uuid = {g["uuid"]: g for g in gpus}
    for n, labels, val in samples:
        g = by_uuid.get(labels.get("uuid", ""))
        if not g:
            continue
        if n == "cluster_gpu_utilization_ratio":
            g["util"] = val
        elif n == "cluster_gpu_memory_used_bytes":
            g["mem_used"] = val
        elif n == "cluster_gpu_memory_total_bytes":
            g["mem_total"] = val
        elif n == "cluster_gpu_temperature_celsius":
            g["temp"] = val
        elif n == "cluster_gpu_power_watts":
            g["power"] = val
        elif n == "cluster_gpu_dram_util_ratio":
            g["dram_util"] = val
    gpus.sort(key=lambda g: int(g["index"] or 0))
    for g in gpus:
        g["processes"] = [p for p in procs if p["uuid"] == g["uuid"]]

    fs = filesystems(samples)
    root = next((x for x in fs if x["mount"] == "/"), None)

    return {
        "id": id_,
        "ok": True,
        "load1": load1,
        "cpu_count": cpu_count,
        "cpu_total_seconds": cpu_total,
        "cpu_idle_seconds": cpu_idle,
        "cpu_iowait_seconds": cpu_iowait,
        "mem_total": mem_t,
        "mem_available": mem_a,
        "disk_root_size": (root or {}).get("size") or root_size or 0,
        "disk_root_avail": (root or {}).get("avail") or root_avail or 0,
        "fs": fs,
        "net_rx": nic_bytes(samples, "rx"),
        "net_tx": nic_bytes(samples, "tx"),
        "net_up": nic_gauge(samples, "node_network_up"),
        "gpus": gpus,
        "gpu_scrape_ok": pick(samples, "cluster_gpu_scrape_ok"),
    }


_cache = {"ts": 0.0, "payload": None}
_lock = threading.Lock()
_cpu_prev: dict[str, dict] = {}
_proxy_cache = {"ts": 0.0, "payload": None}
_proxy_lock = threading.Lock()
KIWIVM_CACHE_SEC = 300.0
KIWIVM_API = os.environ.get(
    "KIWIVM_API", "https://api.64clouds.com/v1/getServiceInfo"
)
KIWIVM_CONFIG = Path(os.environ.get("KIWIVM_CONFIG", "/etc/cluster-dash/kiwivm.json"))


def scrape_one(id_: str, url: str) -> dict:
    try:
        if url.startswith("ssh://"):
            host = url[len("ssh://") :]
            text = subprocess.check_output(
                [
                    "ssh",
                    "-o",
                    "BatchMode=yes",
                    "-o",
                    "ConnectTimeout=8",
                    host,
                    "curl -sS --max-time 4 http://127.0.0.1:9100/metrics",
                ],
                timeout=14,
                text=True,
            )
        else:
            text = fetch(url, timeout=4.0)
        return build_node(id_, parse_prom(text), None)
    except Exception as exc:
        return build_node(id_, [], str(exc))


def _kiwivm_targets() -> tuple[str, list[dict]]:
    proxy = os.environ.get("CLUSTER_KIWIVM_PROXY", "")
    nodes: list[dict] = []
    if KIWIVM_CONFIG.is_file():
        cfg = json.loads(KIWIVM_CONFIG.read_text(encoding="utf-8"))
        proxy = str(cfg.get("proxy") or proxy)
        for item in cfg.get("nodes") or []:
            label = str(item.get("label") or "").strip()
            veid = str(item.get("veid") or "").strip()
            key = str(item.get("api_key") or "").strip()
            if label and veid and key:
                nodes.append({"label": label, "veid": veid, "api_key": key})
    if not nodes:
        veid = os.environ.get("KIWIVM_VEID", "").strip()
        key = os.environ.get("KIWIVM_API_KEY", "").strip()
        label = os.environ.get("KIWIVM_LABEL", "bwg").strip() or "bwg"
        if veid and key:
            nodes.append({"label": label, "veid": veid, "api_key": key})
    return proxy, nodes


def _scrape_kiwivm(label: str, veid: str, key: str, proxy: str) -> dict:
    url = KIWIVM_API + "?" + urllib.parse.urlencode({"veid": veid, "api_key": key})
    try:
        last_exc: Exception | None = None
        data = None
        for _ in range(2):
            try:
                raw = fetch(url, timeout=25.0, proxy=proxy)
                data = json.loads(raw)
                last_exc = None
                break
            except Exception as exc:
                last_exc = exc
        if data is None:
            raise last_exc or RuntimeError("KiwiVM 请求失败")
        if int(data.get("error") or 0) != 0:
            raise RuntimeError(str(data.get("message") or data.get("error")))
        mult = float(data.get("monthly_data_multiplier") or 1.0)
        plan = float(data.get("plan_monthly_data") or 0.0) * mult
        used = float(data.get("data_counter") or 0.0) * mult
        ips = data.get("ip_addresses") or []
        ip = ips[0] if ips else ""
        return {
            "ok": True,
            "label": label,
            "ip": ip,
            "plan_name": data.get("plan") or "",
            "location": data.get("node_location") or "",
            "used": used,
            "plan": plan,
            "remain": max(0.0, plan - used),
            "reset": int(data.get("data_next_reset") or 0),
            "suspended": bool(data.get("suspended")),
        }
    except Exception as exc:
        return {"ok": False, "label": label, "error": str(exc)}


def collect_proxy() -> dict:
    now = time.time()
    with _proxy_lock:
        cached = _proxy_cache["payload"]
        if cached and now - _proxy_cache["ts"] < KIWIVM_CACHE_SEC:
            ttl = KIWIVM_CACHE_SEC if cached.get("ok") else 45.0
            if now - _proxy_cache["ts"] < ttl:
                return cached
    proxy, targets = _kiwivm_targets()
    if not targets:
        payload = {"ok": False, "error": "未配置 KiwiVM 节点", "nodes": []}
    else:
        nodes = [
            _scrape_kiwivm(t["label"], t["veid"], t["api_key"], proxy)
            for t in targets
        ]
        payload = {"ok": any(n.get("ok") for n in nodes), "nodes": nodes}
    with _proxy_lock:
        _proxy_cache["ts"] = now
        _proxy_cache["payload"] = payload
    return payload


def nas_kind(mp: str, shared: str, user: str) -> str:
    if mp == shared:
        return "shared"
    if mp == user:
        return "user"
    return "company"


def collect_nas(nodes: list[dict], pool: dict) -> list[dict]:
    found: dict[str, dict] = {}
    prefer = pool.get("prefer")
    allowed = set(pool.get("node_ids") or [])
    mounts = pool["mounts"]
    ordered = sorted(
        [n for n in nodes if not allowed or n.get("id") in allowed],
        key=lambda n: 0 if n.get("id") == prefer and n.get("ok") else 1,
    )
    for n in ordered:
        for fs in n.get("fs") or []:
            mp = fs.get("mount") or ""
            if mp in mounts and mp not in found and fs.get("size"):
                found[mp] = fs
    out = []
    for mp in mounts:
        rec = dict(found.get(mp) or {"mount": mp, "size": 0, "avail": 0, "missing": True})
        rec["kind"] = nas_kind(mp, pool["shared"], pool["user"])
        rec["kind_label"] = {"shared": "共享盘", "company": "公司专用盘", "user": "用户盘"}[rec["kind"]]
        out.append(rec)
    return out


def cpu_rates(previous: dict | None, current: dict) -> tuple[float | None, float | None]:
    if not previous or previous.get("cpu_count") != current.get("cpu_count"):
        return None, None
    total = current["cpu_total_seconds"] - previous["cpu_total_seconds"]
    idle = current["cpu_idle_seconds"] - previous["cpu_idle_seconds"]
    wait = current["cpu_iowait_seconds"] - previous["cpu_iowait_seconds"]
    if total <= 0 or idle < 0 or wait < 0 or idle + wait > total:
        return None, None
    return max(0.0, min(1.0, (total - idle - wait) / total)), max(0.0, min(1.0, wait / total))


def status_payload() -> dict:
    now = time.time()
    with _lock:
        if _cache["payload"] and now - _cache["ts"] < 4.0:
            return _cache["payload"]
    nodes: list[dict] = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        proxy_fut = pool.submit(collect_proxy)
        futs = {pool.submit(scrape_one, id_, url): id_ for id_, url in NODES}
        by_id = {}
        for fut in as_completed(futs):
            node = fut.result()
            by_id[node["id"]] = node
        nodes = [by_id[i] for i, _ in NODES]
        proxy = proxy_fut.result()
    nas_pools = [
        {
            "id": spec["id"],
            "label": spec["label"],
            "node_ids": spec["node_ids"],
            "disks": collect_nas(nodes, spec),
        }
        for spec in NAS_POOLS
    ]
    payload = {
        "ts": now,
        "nodes": nodes,
        "nas": nas_pools[0]["disks"] if nas_pools else [],
        "nas_pools": nas_pools,
        "proxy": proxy,
    }
    with _lock:
        for node in nodes:
            if not node.get("ok"):
                continue
            previous = _cpu_prev.get(node["id"])
            node["cpu_util_ratio"], node["cpu_iowait_ratio"] = cpu_rates(previous, node)
            _cpu_prev[node["id"]] = {
                key: node[key] for key in ("cpu_count", "cpu_total_seconds", "cpu_idle_seconds", "cpu_iowait_seconds")
            }
        _cache["ts"] = now
        _cache["payload"] = payload
    return payload


DOCS_HOME = "/docs/"
ADMIN_DOCS_HOME = "/admin/docs/"
SESSION_COOKIE = "__Host-scinetics_session"
SESSION_AGE = 12 * 60 * 60


def _auth_key() -> bytes:
    secret = os.environ.get("CLUSTER_DOCS_ADMIN_TOKEN", "")
    return hmac.new(secret.encode(), b"scinetics-session-v1", hashlib.sha256).digest() if secret else b""


def _session_cookie(user: str, now: int | None = None) -> str:
    issued = int(time.time()) if now is None else now
    payload = base64.urlsafe_b64encode(json.dumps({"u": user, "t": issued}, separators=(",", ":")).encode()).rstrip(b"=").decode()
    signature = hmac.new(_auth_key(), payload.encode(), hashlib.sha256).hexdigest()
    return f"{payload}.{signature}"


def _session_user(cookie_header: str, now: int | None = None) -> str:
    if not _auth_key():
        return ""
    cookies = SimpleCookie()
    try:
        cookies.load(cookie_header)
        value = cookies[SESSION_COOKIE].value
        payload, signature = value.rsplit(".", 1)
        expected = hmac.new(_auth_key(), payload.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, expected):
            return ""
        data = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
        user, issued = data["u"], data["t"]
        current = int(time.time()) if now is None else now
        if not isinstance(user, str) or not re.fullmatch(r"[a-zA-Z0-9_.-]{1,64}", user):
            return ""
        if type(issued) is not int or issued > current + 30 or current - issued > SESSION_AGE:
            return ""
        return user
    except (KeyError, ValueError, TypeError, base64.binascii.Error):
        return ""


def _login_page() -> bytes:
    return '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>登录 · Scinetics</title><style>
*{box-sizing:border-box}body{min-height:100vh;margin:0;display:grid;place-items:center;background:#f5f7fb;color:#17202a;font:15px/1.5 system-ui,sans-serif;padding:24px}main{width:min(100%,390px);background:white;border:1px solid #dbe2ed;border-radius:16px;padding:32px;box-shadow:0 14px 40px #24364b12}h1{font-size:26px;margin:0 0 5px}p{color:#64748b;margin:0 0 25px}label{display:block;font-weight:600;margin:15px 0 6px}input{width:100%;padding:11px 12px;border:1px solid #cbd5e1;border-radius:8px;font:inherit}input:focus{outline:2px solid #bfdbfe;border-color:#2563eb}button{width:100%;margin-top:24px;padding:11px;border:0;border-radius:8px;background:#2563eb;color:white;font:inherit;font-weight:700;cursor:pointer}button:disabled{opacity:.6}#error{min-height:22px;color:#b91c1c;font-size:13px;margin-top:13px}</style></head><body><main><h1>Scinetics</h1><p>登录后查看集群资源与文档。</p><form id="login"><label for="user">账号</label><input id="user" name="user" autocomplete="username" required><label for="password">密码</label><input id="password" type="password" name="password" autocomplete="current-password" required><button type="submit">登录</button><div id="error" role="alert"></div></form></main><script>
const form=document.getElementById('login'), error=document.getElementById('error');
form.addEventListener('submit',async e=>{e.preventDefault();error.textContent='';const user=form.elements.namedItem('user').value.trim(),password=form.elements.namedItem('password').value;const button=form.querySelector('button');button.disabled=true;try{const token=btoa(unescape(encodeURIComponent(user+':'+password)));const response=await fetch('/auth/login',{method:'POST',headers:{Authorization:'Basic '+token},credentials:'same-origin',cache:'no-store'});if(!response.ok){error.textContent=[401,403].includes(response.status)?'账号或密码错误':'登录失败，请稍后重试';return}const next=new URLSearchParams(location.search).get('next')||'/';const target=new URL(next,location.origin);location.replace(target.origin===location.origin?target.pathname+target.search+target.hash:'/')}catch(_){error.textContent='网络连接失败，请重试'}finally{form.elements.namedItem('password').value='';button.disabled=false}});
</script></body></html>'''.encode("utf-8")
USER_DOC_FILES = {
    "server/overview.md",
    "server/users/user.md",
    "server/storage/user.md",
    "server/network/outbound-proxy.user.md",
    "server/tools/user.md",
}


def _user_can_read(rel: str) -> bool:
    if rel.startswith("data/v1/") or rel == "data/data-versions.md":
        return False
    return rel.startswith(("benchmark/", "data/", "models/init/", "models/v0/")) or rel in USER_DOC_FILES


def _docs_prefix(admin: bool) -> str:
    return ADMIN_DOCS_HOME if admin else DOCS_HOME

# Index / guidance pages → first real article (HF-style: sidebar, no extra landing).
DOCS_INDEX_REDIRECT = {
    "data/biolip3": "/docs/data/raw/datasets/biolip3",
    "data/biolip3.md": "/docs/data/raw/datasets/biolip3",
    "data/raw/biolip3": "/docs/data/raw/datasets/biolip3",
    "data/raw/biolip3.md": "/docs/data/raw/datasets/biolip3",
    "data/status": "/docs/data/v1/pipeline",
    "data/status.md": "/docs/data/v1/pipeline",
    "data/cpt": "/docs/data/v0/cpt/README",
    "data/cpt/README.md": "/docs/data/v0/cpt/README",
    "data/cpt/paths.md": "/docs/data/v0/cpt/paths",
    "data/sft": "/docs/data/v0/sft/README",
    "data/sft/README.md": "/docs/data/v0/sft/README",
    "data/sft/paths.md": "/docs/data/v0/sft/paths",
    "server": "/docs/server/overview",
    "server/README.md": DOCS_HOME,
    "server/users": "/docs/server/users/user",
    "server/users/README.md": "/docs/server/users/user",
    "server/storage": "/docs/server/storage/user",
    "server/storage/README.md": "/docs/server/storage/user",
    "server/network": "/docs/server/network/outbound-proxy.user",
    "server/network/README.md": "/docs/server/network/outbound-proxy.user",
    "server/network/outbound-proxy.md": "/docs/server/network/outbound-proxy.user",
    "server/tools": "/docs/server/tools/user",
    "server/tools/README.md": "/docs/server/tools/user",
}

# Preserve bookmarks after the D1 documentation was grouped by processing stage.
DOCS_INDEX_REDIRECT.update({
    "models/versions.md": "/docs/models/README#版本与状态",
    "benchmark/status.md": "/docs/benchmark/README#状态含义",
    "data/v1/source-classification.md": "/docs/data/v1/01-source-archive/README#来源类别",
    "data/v1/source-classification.csv": "/docs/data/v1/01-source-archive/20261024-source-classification.csv",
    "data/v1/nonprotein-source-path-index.md": "/docs/data/v1/01-source-archive/README#2026-10-24-路径与回执索引",
    "data/v1/01-source-archive/20261024-source-classification.md": "/docs/data/v1/01-source-archive/README#来源类别",
    "data/v1/01-source-archive/20261024-nonprotein-source-path-index.md": "/docs/data/v1/01-source-archive/README#2026-10-24-路径与回执索引",
    "data/v1/01-source-archive/20261025-source-status.md": "/docs/data/v1/01-source-archive/README#逐数据集状态表",
    "data/v1/02-local-copies/20261025-copy-status.md": "/docs/data/v1/02-local-copies/README#逐数据集状态表",
    "data/v1/05-training-construction/20261025-sft-scope.md": "/docs/data/v1/05-training-construction/README#当前结论",
    "data/v1/05-training-construction/20261024-training-scope.md": "/docs/archive/data/d1-stage-status-20261025/20261024-training-scope",
    "data/v1/llm-routing.md": "/docs/data/v1/03-standardization/20261023-llm-routing",
    "data/v1/entity-examples.md": "/docs/data/v1/04-scientific-topology/20261024-entity-examples",
    "data/v1/training-scope.md": "/docs/data/v1/05-training-construction/20261024-training-scope",
    "data/v1/resource-execution-20261022.md": "/docs/data/v1/reports/20261022-resource-execution",
})

DOCS_INDEX_REDIRECT.update({'data/cpt/preprocessing.md': '/docs/models/v0/cpt-preprocessing', 'data/cpt/templates.md': '/docs/models/v0/cpt-preprocessing#%E6%AD%A3%E6%96%87%E6%A8%A1%E6%9D%BF%E4%B8%8E%E6%A0%B7%E4%BE%8B', 'data/sft/preprocessing.md': '/docs/models/v0/sft-preprocessing', 'data/cpt/20261017T095254Z_strategy-v2.md': '/docs/models/v1/cpt-preprocessing', 'data/cpt/d1-d2-topology.md': '/docs/archive/data/d2-20261017/d1-d2-topology', 'data/cpt/d2-history.md': '/docs/archive/data/d2-20261017/d2-history', 'training/engineering-decisions.md': '/docs/models/v1/training', 'training/README.md': '/docs/models/v0/training'})

DOCS_INDEX_REDIRECT.update({'models/training/README.md': '/docs/models/v0/training', 'models/training/engineering-decisions.md': '/docs/models/v1/training', 'models/recipes/README.md': '/docs/models/v1/README', 'models/v0/recipes/README.md': '/docs/models/v0/README#%E9%85%8D%E6%96%B9%E4%B8%8E%E9%A2%84%E5%A4%84%E7%90%86', 'models/v0/recipes/cpt/preprocessing.md': '/docs/models/v0/cpt-preprocessing', 'models/v0/recipes/cpt/templates.md': '/docs/models/v0/cpt-preprocessing#%E6%AD%A3%E6%96%87%E6%A8%A1%E6%9D%BF%E4%B8%8E%E6%A0%B7%E4%BE%8B', 'models/v0/recipes/sft/preprocessing.md': '/docs/models/v0/sft-preprocessing', 'models/recipes/d2/README.md': '/docs/models/v1/cpt-preprocessing', 'models/recipes/d2/d1-d2-topology.md': '/docs/archive/data/d2-20261017/d1-d2-topology', 'models/recipes/d2/d2-history.md': '/docs/archive/data/d2-20261017/d2-history'})

DOCS_INDEX_REDIRECT.update({'models/v0/9b-sft-step11688/architecture.md': '/docs/models/v0/architecture', 'models/v0/9b-sft-step11688/README.md': '/docs/models/v0/README#step11688-%E5%8E%86%E5%8F%B2%E8%B5%84%E6%96%99', 'models/v0/cpt.md': '/docs/models/v0/README#cpt-%E8%AE%AD%E7%BB%83%E7%8A%B6%E6%80%81'})

DOCS_INDEX_REDIRECT.update({'models/v0/recipe.md': '/docs/models/v0/README#%E9%85%8D%E6%96%B9%E4%B8%8E%E9%A2%84%E5%A4%84%E7%90%86', 'models/v0/cpt-templates.md': '/docs/models/v0/cpt-preprocessing#%E6%AD%A3%E6%96%87%E6%A8%A1%E6%9D%BF%E4%B8%8E%E6%A0%B7%E4%BE%8B'})

DOCS_INDEX_REDIRECT.update({'models/v1/d1/README.md': '/docs/models/v1/cpt-preprocessing', 'models/v1/d1/d1-d2-topology.md': '/docs/archive/data/d2-20261017/d1-d2-topology', 'models/v1/d1/d2-history.md': '/docs/archive/data/d2-20261017/d2-history'})

# Old v1/evidence pages now live with dated data history.
DOCS_INDEX_REDIRECT.update({
    "models/v1/evidence/d1/d1-d2-topology.md": "/docs/archive/data/d2-20261017/d1-d2-topology",
    "models/v1/evidence/d1/d2-history.md": "/docs/archive/data/d2-20261017/d2-history",
    "models/v1/evidence/d1/d1-d2-topology.txt": "/docs/archive/data/d2-20261017/d1-d2-topology.txt",
})

# Historical document URLs follow their model/version-owned locations.
DOCS_INDEX_REDIRECT.update({
    "models/init.md": "/docs/models/init/README",
    "models/cpt.md": "/docs/models/v0/README#cpt-%E8%AE%AD%E7%BB%83%E7%8A%B6%E6%80%81",
    "models/step11688.md": "/docs/models/v0/README#step11688-%E5%8E%86%E5%8F%B2%E8%B5%84%E6%96%99",
    "models/archi_20261016T043632Z.md": "/docs/models/v0/architecture",
    "benchmark/results/init.md": "/docs/models/init/results",
    "benchmark/results/v0.md": "/docs/models/v0/results",
    "benchmark/general/results.md": "/docs/benchmark/general",
    "benchmark/general/preparation.md": "/docs/benchmark/general",
    "benchmark/general/suites.md": "/docs/benchmark/general/protocol",
    "benchmark/general/benchmarks/mmlu-pro.md": "/docs/benchmark/general/mmlu-pro",
    "benchmark/general/benchmarks/ifeval.md": "/docs/benchmark/general/ifeval",
    "benchmark/general/benchmarks/math-500.md": "/docs/benchmark/general/math-500",
    "benchmark/general/benchmarks/gpqa.md": "/docs/benchmark/general/gpqa",
    "benchmark/general/benchmarks/evalplus.md": "/docs/benchmark/general/evalplus",
    "benchmark/general/benchmarks/bigcodebench.md": "/docs/benchmark/general/bigcodebench",
    "benchmark/general/benchmarks/bfcl.md": "/docs/benchmark/general/bfcl",
    "benchmark/scientific/rna/initial-findings.md": "/docs/benchmark/scientific/rna/findings",
    "benchmark/rna-initial-findings": "/docs/benchmark/scientific/rna/findings",
    "benchmark/rna-initial-findings.md": "/docs/benchmark/scientific/rna/findings",
})


def _docs_url(rel_md: str, admin: bool = False) -> str:
    rel = rel_md.replace("\\", "/").lstrip("/")
    if rel.endswith(".md"):
        rel = rel[:-3]
    if rel.endswith("/README"):
        rel = rel[:-6]
    return _docs_prefix(admin) + rel


def _docs_rel_key(url_path: str, admin: bool = False) -> str:
    raw = urllib.parse.unquote(url_path.split("?", 1)[0])
    rel = raw[len("/admin/docs" if admin else "/docs") :].lstrip("/")
    return rel.rstrip("/")


def _safe_docs_path(url_path: str, admin: bool = False) -> Path | None:
    raw = urllib.parse.unquote(url_path.split("?", 1)[0])
    rel = raw[len("/admin/docs" if admin else "/docs") :].lstrip("/")
    parts = Path(rel).parts if rel else ()
    if any(p in DOCS_BLOCK or p.startswith(".") or p.endswith(".env") for p in parts):
        return None
    if not rel or rel.endswith("/"):
        rel = f"{rel}README.md" if rel else "README.md"
    candidate = (DOCS_ROOT / rel).resolve()
    try:
        candidate.relative_to(DOCS_ROOT)
    except ValueError:
        return None
    if candidate.is_dir():
        candidate = (candidate / "README.md").resolve()
        try:
            candidate.relative_to(DOCS_ROOT)
        except ValueError:
            return None
    elif not candidate.exists() and not str(rel).endswith(".md"):
        md = (DOCS_ROOT / f"{rel}.md").resolve()
        try:
            md.relative_to(DOCS_ROOT)
        except ValueError:
            return None
        candidate = md
    if candidate.name in DOCS_BLOCK or candidate.suffix.lower() not in {".md", ".json", ".csv", ".txt", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}:
        return None
    if not admin and not _user_can_read(candidate.relative_to(DOCS_ROOT).as_posix()):
        return None
    return candidate if candidate.is_file() else None


def _rewrite_md_href(href: str, current: Path, admin: bool = False) -> str | None:
    if not href or href.startswith(("#", "http://", "https://", "mailto:")):
        return href
    if href.startswith("/"):
        try:
            rel = Path(href.split("#", 1)[0]).resolve().relative_to(DOCS_ROOT).as_posix()
        except ValueError:
            return href
        if not admin and not _user_can_read(rel):
            return None
        return href
    base = current.parent
    target = (base / href.split("#")[0]).resolve()
    frag = ""
    if "#" in href:
        frag = "#" + href.split("#", 1)[1]
    try:
        rel = target.relative_to(DOCS_ROOT).as_posix()
    except ValueError:
        return href
    if not admin and not _user_can_read(rel):
        return None
    if rel.endswith(".md"):
        rel = rel[: -3]
    if rel.endswith("/README"):
        rel = rel[: -7] or ""
    href = _docs_prefix(admin) + rel + frag if rel else _docs_prefix(admin) + frag
    dest = DOCS_INDEX_REDIRECT.get(rel + ".md") or DOCS_INDEX_REDIRECT.get(rel)
    if dest and not target.is_file():
        if admin:
            return dest.replace("/docs/", ADMIN_DOCS_HOME, 1) + frag
        return dest + frag
    return href


def render_markdown(src: str, current: Path, admin: bool = False) -> str:
    def sub_inline(text: str) -> str:
        def link(m: re.Match[str]) -> str:
            label, href = m.group(1), _rewrite_md_href(m.group(2), current, admin)
            if href is None:
                return f'<span class="restricted-link">{html.escape(label)}（管理员文档）</span>'
            return f'<a href="{html.escape(href, quote=True)}">{html.escape(label)}</a>'

        text = re.sub(r"`([^`]+)`", lambda m: f"<code>{html.escape(m.group(1))}</code>", text)
        text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, text)
        text = re.sub(r"\*\*([^*]+)\*\*", lambda m: f"<strong>{m.group(1)}</strong>", text)
        return text

    lines = src.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    i = 0
    in_code = False
    code_buf: list[str] = []
    heading_ids: dict[str, int] = {}
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            if in_code:
                out.append("<pre><code>" + html.escape("\n".join(code_buf)) + "</code></pre>")
                code_buf = []
                in_code = False
            else:
                in_code = True
            i += 1
            continue
        if in_code:
            code_buf.append(line)
            i += 1
            continue
        if re.match(r"^\|.*\|$", line) and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1]):
            rows = []
            while i < len(lines) and re.match(r"^\|.*\|$", lines[i]):
                if re.match(r"^\|[\s:|-]+\|$", lines[i]):
                    i += 1
                    continue
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows.append(cells)
                i += 1
            if rows:
                head, body = rows[0], rows[1:]
                th = "".join(f"<th>{sub_inline(c)}</th>" for c in head)
                trs = "".join("<tr>" + "".join(f"<td>{sub_inline(c)}</td>" for c in r) + "</tr>" for r in body)
                out.append(f'<div class="table-scroll" role="region" aria-label="可横向滚动的表格" tabindex="0"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            n = len(m.group(1))
            title = m.group(2)
            slug = re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", title.lower())).strip("-") or "section"
            count = heading_ids.get(slug, 0)
            heading_ids[slug] = count + 1
            if count:
                slug += f"-{count}"
            out.append(f'<h{n} id="{html.escape(slug, quote=True)}">{sub_inline(title)}</h{n}>')
            i += 1
            continue
        if re.match(r"^[-*]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^[-*]\s+", lines[i]):
                items.append("<li>" + sub_inline(re.sub(r"^[-*]\s+", "", lines[i])) + "</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue
        if not line.strip():
            i += 1
            continue
        para = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith("#") and not lines[i].startswith("```") and not re.match(r"^\|", lines[i]) and not re.match(r"^[-*]\s+", lines[i]):
            para.append(lines[i])
            i += 1
        out.append("<p>" + sub_inline(" ".join(para)) + "</p>")
    if in_code:
        out.append("<pre><code>" + html.escape("\n".join(code_buf)) + "</code></pre>")
    return "\n".join(out)


def _folder_label(name: str) -> str:
    return name


def _doc_label(rel: Path) -> str:
    return rel.name


def _nav_html(current: Path, admin: bool = False) -> str:
    try:
        cur = current.resolve().relative_to(DOCS_ROOT).as_posix()
    except ValueError:
        cur = ""
    files = [p.relative_to(DOCS_ROOT) for p in DOCS_ROOT.rglob("*.md")
             if p.is_file() and p.resolve().is_relative_to(DOCS_ROOT)
             and not any(part.startswith(".") for part in p.relative_to(DOCS_ROOT).parts)
             and (admin or _user_can_read(p.relative_to(DOCS_ROOT).as_posix()))
             and p.relative_to(DOCS_ROOT).as_posix() != "data/v1/pipeline-methods.md"]

    def link(rel: Path) -> str:
        href = _docs_prefix(admin) if rel.as_posix() == "README.md" else _docs_url(rel.as_posix(), admin)
        active = ' class="active"' if cur == rel.as_posix() else ""
        label = _doc_label(rel)
        return (f'<a{active} href="{html.escape(href, quote=True)}" '
                f'title="{html.escape(label, quote=True)}" data-path="{html.escape(rel.as_posix(), quote=True)}">'
                f'{html.escape(label)}</a>')

    def tree(folder: Path) -> str:
        direct = sorted((p for p in files if p.parent == folder),
                        key=lambda p: (p.name != "README.md", p.name.lower()))
        children = sorted({p.parts[len(folder.parts)] for p in files
                           if len(p.parts) > len(folder.parts) + 1
                           and p.parts[:len(folder.parts)] == folder.parts})
        links = [link(p) for p in direct]
        for name in children:
            child = folder / name
            opened = " open" if cur.startswith(child.as_posix() + "/") else ""
            links.append(f'<details{opened}><summary>{html.escape(_folder_label(name))}</summary>{tree(child)}</details>')
        return "".join(links)

    return tree(Path("."))


def _breadcrumb_html(current: Path, admin: bool) -> str:
    try:
        parts = current.relative_to(DOCS_ROOT).parts[:-1]
    except ValueError:
        parts = ()
    crumbs = [f'<a href="{_docs_prefix(admin)}">文档</a>']
    crumbs.extend(f'<span>{html.escape(_folder_label(part))}</span>' for part in parts)
    return '<div class="breadcrumbs" aria-label="当前位置">' + '<span class="crumb-sep">/</span>'.join(crumbs) + '</div>'


def _toc_html(body: str) -> str:
    headings = re.findall(r'<h([23]) id="([^"]+)">(.*?)</h[23]>', body, re.S)
    if not headings:
        return ""
    items = []
    for level, anchor, content in headings:
        label = html.escape(html.unescape(re.sub(r"<[^>]+>", "", content)))
        items.append(f'<a class="toc-h{level}" href="#{html.escape(anchor, quote=True)}">{label}</a>')
    return '<aside class="toc" aria-label="本页目录"><div class="toc-label">本页目录</div>' + ''.join(items) + '</aside>'


def docs_page(body: str, title: str, current: Path, admin: bool = False, user: str = "") -> bytes:
    page = f"""<!DOCTYPE html>
<html lang="zh-CN"><head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>{html.escape(title)} · Scinetics Docs</title>
<style>
:root {{ --accent:#2563eb; --line:#e5e7eb; --muted:#64748b; --bg:#fff; --surface:#f8fafc; }}
* {{ box-sizing:border-box; }}
html {{ scroll-behavior:smooth; }}
body {{ margin:0; background:var(--bg); color:#17202a; font:15px/1.7 ui-sans-serif,system-ui,sans-serif; overflow-x:hidden; }}
.topbar {{
  position:sticky; top:0; z-index:20;
  background:#fff; border-bottom:1px solid var(--line);
}}
.topbar-inner {{
  display:flex; align-items:center; justify-content:space-between;
  padding:8px 22px; gap:16px; flex-wrap:wrap;
}}
.tabs {{ display:flex; gap:4px; flex-wrap:wrap; }}
.tab {{
  display:inline-block; padding:7px 12px; border-radius:8px;
  color:var(--muted); font-weight:600; text-decoration:none; font-size:14px;
}}
.tab:hover {{ background:#f1f5f9; color:#17202a; }}
.tab.active {{ color:var(--accent); background:#eff6ff; }}
.account {{ display:flex; align-items:center; gap:12px; color:var(--muted); font-size:13px; }}
.account form {{ margin:0; }}
.account button {{ border:1px solid var(--line); border-radius:7px; background:#fff; padding:5px 10px; color:#334155; cursor:pointer; font:inherit; }}
.account button:hover {{ background:#f1f5f9; }}
.layout {{ display:flex; align-items:stretch; min-height:calc(100vh - 52px); }}
.sidebar {{
  width:280px; flex-shrink:0; position:sticky; top:52px;
  height:calc(100vh - 52px); overflow:auto;
  background:var(--surface); border-right:1px solid var(--line);
  padding:22px 14px 40px 18px;
}}
.sidebar-brand {{ font-size:18px; font-weight:760; letter-spacing:-.025em; margin:0 0 20px 8px; }}
.sidebar-brand span {{ color:var(--accent); }}
.side-search-label {{ display:block; margin:0 0 7px 8px; color:var(--muted); font-size:11px; font-weight:700; letter-spacing:.08em; }}
.sidebar a {{ display:block; padding:6px 10px; border-radius:7px; color:#475569; text-decoration:none; font-size:13px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.sidebar a:hover {{ background:#eaf0fa; color:#0f172a; }}
.sidebar a.active {{ background:#e8f0ff; color:#1d4ed8; font-weight:700; box-shadow:inset 3px 0 #3b82f6; }}
.sidebar a[hidden], .sidebar details[hidden] {{ display:none; }}
.sidebar details {{ margin:2px 0 2px 8px; }}
.sidebar summary {{ display:flex; align-items:center; justify-content:space-between; gap:8px; cursor:pointer; padding:7px 10px; color:#334155; font-size:13px; font-weight:650; list-style:none; border-radius:7px; }}
.sidebar summary::-webkit-details-marker {{ display:none; }}
.sidebar summary::after {{ content:''; flex:none; width:6px; height:6px; border-right:1.5px solid #94a3b8; border-bottom:1.5px solid #94a3b8; transform:rotate(45deg); transition:transform .16s ease, border-color .16s ease; margin-right:3px; }}
.sidebar details[open] > summary::after {{ transform:rotate(225deg); }}
.sidebar summary:hover, .sidebar details[open] > summary {{ color:var(--accent); background:#f3f7fd; }}
.sidebar summary:hover::after, .sidebar details[open] > summary::after {{ border-color:var(--accent); }}
.side-search {{ width:100%; margin:0 0 18px; padding:9px 11px; border:1px solid #d9e1eb; border-radius:9px; background:#fff; font:inherit; font-size:13px; outline:none; }}
.side-search:focus {{ border-color:var(--accent); box-shadow:0 0 0 3px #dbeafe; }}
.content-shell {{ display:flex; flex:1; min-width:0; max-width:1710px; margin:0 auto; align-items:flex-start; }}
article {{ flex:1; min-width:0; width:100%; max-width:1160px; margin:0 auto; padding:36px 44px 100px; overflow-wrap:anywhere; }}
article > p, article > ul {{ max-width:90ch; }}
article h1 {{ font-size:32px; margin:6px 0 20px; letter-spacing:-.035em; line-height:1.25; }}
article h2 {{ font-size:21px; margin-top:2.2em; padding-top:.5em; border-top:1px solid var(--line); }}
article h3 {{ font-size:17px; margin-top:1.7em; }}
article h1,article h2,article h3 {{ scroll-margin-top:76px; }}
article a {{ color:#1d4ed8; text-decoration:none; }}
article a:hover {{ text-decoration:underline; }}
.restricted-link {{ color:#64748b; }}
.breadcrumbs {{ display:flex; flex-wrap:wrap; gap:8px; color:var(--muted); font-size:12px; margin-bottom:10px; }}
.crumb-sep {{ color:#cbd5e1; }}
.toc {{ width:216px; flex:none; position:sticky; top:76px; max-height:calc(100vh - 98px); overflow:auto; padding:32px 18px 24px 0; }}
.toc-label {{ color:#334155; font-size:12px; font-weight:700; margin-bottom:10px; }}
.toc a {{ display:block; padding:5px 9px; border-left:2px solid #e2e8f0; color:#64748b; text-decoration:none; font-size:12px; line-height:1.45; }}
.toc a:hover {{ color:var(--accent); border-color:var(--accent); }}
.toc .toc-h3 {{ padding-left:21px; }}
code {{ background:#f1f5f9; padding:0.1em 0.35em; border-radius:4px; font-size:0.9em; }}
pre {{ background:#f8fafc; border:1px solid var(--line); padding:16px; overflow:auto; border-radius:9px; }}
pre code {{ background:none; padding:0; }}
.table-scroll {{ max-width:100%; overflow-x:auto; overscroll-behavior-inline:contain; margin:12px 0; }}
.table-scroll:focus-visible {{ outline:2px solid var(--accent); outline-offset:2px; }}
table {{ border-collapse:collapse; width:100%; min-width:680px; background:#fff; font-size:13px; }}
th,td {{ border:1px solid var(--line); padding:8px 10px; text-align:left; vertical-align:top; overflow-wrap:anywhere; }}
th {{ background:#f8fafc; color:#334155; font-weight:700; }}
@media (max-width: 1250px) {{ .toc {{ display:none; }} }}
@media (max-width: 860px) {{
  .layout {{ display:block; }}
  .sidebar {{ position:relative; top:0; width:auto; height:auto; max-height:42vh; border-right:0; border-bottom:1px solid var(--line); }}
  article {{ padding:24px 24px 64px; }}
}}
@media (max-width: 480px) {{
  .topbar-inner {{ padding:8px 12px; }}
  .tab {{ padding:7px 10px; }}
  .sidebar {{ padding:12px; }}
  article {{ padding:18px 12px 48px; }}
  article h1 {{ font-size:23px; }}
}}
</style></head>
<body>
<div class="topbar"><div class="topbar-inner">
  <nav class="tabs">
    <a class="tab active" href="{html.escape(_docs_prefix(admin), quote=True)}">文档</a>
    <a class="tab" href="/">集群资源</a>
  </nav>
  <div class="account"><span>{html.escape(user)}</span><form method="post" action="/auth/logout"><button type="submit">退出登录</button></form></div>
</div></div>
<div class="layout">
<aside class="sidebar"><div class="sidebar-brand">Scinetics <span>Docs</span></div><label class="side-search-label" for="doc-search">目录</label><input class="side-search" id="doc-search" type="search" placeholder="搜索文档" aria-label="搜索文档"/><nav class="sidebar-tree" aria-label="文档目录">{_nav_html(current, admin)}</nav></aside>
<div class="content-shell"><article>
{_breadcrumb_html(current, admin)}
{body}
</article>
{_toc_html(body)}
</div>
</div>
<script>window.addEventListener('pageshow', e => {{ if (e.persisted) location.reload(); }});
document.getElementById('doc-search').addEventListener('input', function() {{
  const q = this.value.trim().toLocaleLowerCase();
  document.querySelectorAll('.sidebar a').forEach(a => {{
    a.hidden = !!q && !(a.textContent + ' ' + a.dataset.path).toLocaleLowerCase().includes(q);
  }});
  Array.from(document.querySelectorAll('.sidebar details')).reverse().forEach(folder => {{
    const shown = Array.from(folder.querySelectorAll('a')).some(a => !a.hidden);
    folder.hidden = !!q && !shown;
    if (q && shown) folder.open = true;
  }});
}});</script>
</body></html>"""
    return page.encode("utf-8")


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        path = self.path.split("?", 1)[0]
        if path.startswith(("/docs", "/admin/docs")):
            self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_POST(self):
        path = self.path.split("?", 1)[0]
        if path == "/auth/login":
            token = os.environ.get("CLUSTER_DOCS_ADMIN_TOKEN", "")
            supplied = self.headers.get("X-Docs-Admin-Token", "")
            user = self.headers.get("X-Verified-User", "")
            if not token or not hmac.compare_digest(supplied, token) or not re.fullmatch(r"[a-zA-Z0-9_.-]{1,64}", user):
                self.send_error(403)
                return
            self.send_response(204)
            self.send_header("Set-Cookie", f"{SESSION_COOKIE}={_session_cookie(user)}; Path=/; Max-Age={SESSION_AGE}; Secure; HttpOnly; SameSite=Lax")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if path == "/auth/logout":
            self.send_response(303)
            self.send_header("Set-Cookie", f"{SESSION_COOKIE}=; Path=/; Max-Age=0; Secure; HttpOnly; SameSite=Lax")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Location", "/login")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send_error(404)

    def do_GET(self):
        raw_path = self.path.split("?", 1)[0]
        if raw_path in ("/auth/session", "/auth/admin-session"):
            user = _session_user(self.headers.get("Cookie", ""))
            if not user:
                self.send_response(401)
            elif raw_path == "/auth/admin-session" and user != "root":
                self.send_response(403)
            else:
                self.send_response(204)
                self.send_header("X-Authenticated-User", user)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if raw_path == "/login":
            body = _login_page()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path.split("?", 1)[0] in ("/api/status", "/api/status.json"):
            raw = json.dumps(status_payload(), ensure_ascii=False).replace("<", "\\u003c")
            body = raw.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path.split("?", 1)[0] in ("/", "/index.html"):
            html_page = (ROOT / "index.html").read_text(encoding="utf-8")
            html_page = html_page.replace("<!--ACCOUNT-->", html.escape(self.headers.get("X-Verified-User", "")))
            boot = json.dumps(status_payload(), ensure_ascii=False).replace("<", "\\u003c")
            html_page = html_page.replace("<!--BOOTSTRAP-->", f"<script>window.BOOTSTRAP={boot};</script>")
            body = html_page.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        admin = raw_path == "/admin/docs" or raw_path.startswith("/admin/docs/")
        if admin:
            token = os.environ.get("CLUSTER_DOCS_ADMIN_TOKEN", "")
            supplied = self.headers.get("X-Docs-Admin-Token", "")
            if not token or not hmac.compare_digest(supplied, token):
                self.send_error(404, "Not found")
                return
        if admin or raw_path == "/docs" or raw_path.startswith("/docs/"):
            if not admin:
                token = os.environ.get("CLUSTER_DOCS_ADMIN_TOKEN", "")
                supplied = self.headers.get("X-Docs-Admin-Token", "")
                if (token and hmac.compare_digest(supplied, token)
                        and self.headers.get("X-Verified-User") == "root"):
                    location = "/admin" + self.path
                    self.send_response(302)
                    self.send_header("Location", location)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
            # Keep existing bookmarks working after flattening the document tree.
            for old, new in (() if admin else (
                ("/docs/server-usage-guide", "/docs/server"),
                ("/docs/scinetics", "/docs"),
            )):
                parsed = urllib.parse.urlsplit(self.path)
                if parsed.path == old or parsed.path.startswith(old + "/"):
                    loc = new + parsed.path[len(old):]
                    if parsed.query:
                        loc += "?" + parsed.query
                    self.send_response(302)
                    self.send_header("Location", loc)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
            key = _docs_rel_key(raw_path, admin)
            if not admin and not key:
                landing = '<h1>文档</h1><p>按目录浏览：</p><ul><li><a href="/docs/benchmark/">benchmark</a></li><li><a href="/docs/data/">data</a></li><li><a href="/docs/models/init/">模型 init</a></li><li><a href="/docs/models/v0/">模型 v0</a></li><li><a href="/docs/server/overview">服务器使用指南</a></li></ul>'
                body = docs_page(landing, "文档", DOCS_ROOT / "README.md", user=self.headers.get("X-Verified-User", ""))
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            loc = DOCS_INDEX_REDIRECT.get(key) or DOCS_INDEX_REDIRECT.get(key + ".md")
            path = _safe_docs_path(self.path, admin)
            if loc and path is None and (admin or _safe_docs_path(loc.split("#", 1)[0]) is not None):
                if admin:
                    loc = loc.replace("/docs/", ADMIN_DOCS_HOME, 1)
                self.send_response(302)
                self.send_header("Location", loc)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            if path is None:
                self.send_error(404, "Not found")
                return
            if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}:
                data = path.read_bytes()
                mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
                self.send_response(200)
                self.send_header("Content-Type", mime)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            text = path.read_text(encoding="utf-8")
            title = path.stem if path.name != "README.md" else str(path.parent.relative_to(DOCS_ROOT) or "文档")
            mtitle = re.search(r"^#\s+(.+)$", text, re.M)
            if mtitle:
                title = mtitle.group(1).strip()
            if path.suffix.lower() == ".md":
                body = docs_page(render_markdown(text, path, admin), title, path, admin, self.headers.get("X-Verified-User", ""))
                ctype = "text/html; charset=utf-8"
            else:
                body = docs_page(f"<pre>{html.escape(text)}</pre>", title, path, admin, self.headers.get("X-Verified-User", ""))
                ctype = "text/html; charset=utf-8"
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_error(404, "Not found")

    def log_message(self, fmt, *args):
        return


def main() -> None:
    port = int(os.environ.get("CLUSTER_DASH_PORT", "18080"))
    host = os.environ.get("CLUSTER_DASH_BIND", "127.0.0.1")
    httpd = ThreadingHTTPServer((host, port), Handler)
    print(f"cluster-dash http://{host}:{port}/", flush=True)
    httpd.serve_forever()


if __name__ == "__main__":
    main()
