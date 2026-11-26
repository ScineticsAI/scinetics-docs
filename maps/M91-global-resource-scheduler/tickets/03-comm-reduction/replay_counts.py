#!/usr/bin/env python3
"""M91-03 counts: bus window before-counts and the counterfactual replay of rules 2 and 3. Read-only.

  python3 replay_counts.py            writes counts-before.json and counts-replay.json next to this file
"""
import collections
import csv
import datetime as dt
import json
import os
import re
import sys

DOCS = "/nas/nas8/users/wzc/docs"
BUS = os.path.join(DOCS, "scratch/bus/bulletin.csv")
RES = os.path.join(DOCS, "scratch/infra/resource-rules-20261121")
IDLE_LOG = os.path.join(DOCS, "scratch/agents/gpu-idle-watch.log")
OUT = os.path.dirname(os.path.abspath(__file__))
START, END = "2026-11-21T00:00Z", "2026-11-23T16:00Z"
DEDUPE_HOURS = 6

sys.path.insert(0, "/nas/nas8/users/wzc/code/research-harness-worktrees/company-runtime-vnext/tools")
from resource_notify import DETERMINISTIC  # noqa: E402  same code rule as the tool

# Resource-related (broad) keyword rule, applied to the line; or sender RESOURCE.
RESOURCE_WORDS = re.compile(r"RESOURCE-[A-Za-z0-9]|资源规则|规则服务|allocation|ALLOCATED|分配|lease|start_by|"
                            r"STARTED_ACTIVE|WAITING_[A-Z]|EXPIRED_UNSTARTED|GPUh|CPU\[|cpuset|资源申请|签卡|签发")
# A post that only restates a service state (what service-status.json already holds).
STATE_WORDS = re.compile(r"ALLOCATED_START_PENDING|STARTED_ACTIVE|RELEASED|WAITING_[A-Z_]+|AWAITING_RELEASE_EVIDENCE|"
                         r"签发|已兑现|终态释放|status=|ALLOCATED|ACCEPTED|分配")
ERROR_WORDS = re.compile(r"\b(INVALID_[A-Z_]+|[A-Z_]+_MISMATCH|NO_POLICY|POLICY_[A-Z_]+|EXPIRED_UNSTARTED|"
                         r"EXPIRED_START_WINDOW|WAITING_CONFLICT)\b")


def ts(text):
    return dt.datetime.strptime(text, "%Y-%m-%dT%H:%MZ")


def tracked_ids():
    """Request ids the resource rules service knows: its request/submission/authorization files, ledger, status.
    Archived/withdrawn file names carry a `-rN-<note>` suffix after the request id; only those are stemmed."""
    ids = set()
    for sub in ("requests", "submissions", "authorizations"):
        ids |= {n[:-5] for n in os.listdir(os.path.join(RES, sub)) if n.endswith(".json")}
    for sub in ("archived-requests", "withdrawn"):
        ids |= {re.sub(r"-r\d+-[a-z-]+$", "", n[:-5]) for n in os.listdir(os.path.join(RES, sub)) if n.endswith(".json")}
    ids.update(json.load(open(os.path.join(RES, "ledger.json"))))
    ids.update(json.load(open(os.path.join(RES, "service-status.json")))["requests"])
    return sorted(ids, key=len, reverse=True)


def idle_episodes():
    """[(start, end)] capacity episodes from gpu-idle-watch.log: an episode closes on a 'free=N < T, no tick' line."""
    episodes, start = [], None
    for line in open(IDLE_LOG, errors="replace"):
        stamp = line[:20]
        if " no tick" in line:
            if start:
                episodes.append((start, stamp))
                start = None
        elif ("ticked " in line or "backoff " in line or "skip " in line) and start is None:
            start = stamp
        elif " start threshold" in line and start:
            episodes.append((start, stamp))     # watcher restart: the live code lost its memory here
            start = None
    if start:
        episodes.append((start, "9999"))
    return episodes


def main():
    rows = list(csv.DictReader(open(BUS, newline="")))
    window = [r for r in rows if START <= r["ts"] < END]
    by_sender = collections.Counter(r["from"] for r in window)
    by_kind = collections.Counter(r["kind"] for r in window)
    sender_kind = collections.Counter(f"{r['from']}/{r['kind']}" for r in window)
    groups = collections.defaultdict(list)
    for r in window:
        groups[(r["from"], r["to"], r["kind"], r["line"])].append(r["id"])
    dups = {k: v for k, v in groups.items() if len(v) > 1}
    resource_broad = [r for r in window if r["from"] == "RESOURCE" or RESOURCE_WORDS.search(r["line"])]
    tw = [r for r in window if r["from"] == "TEAM-WATCH"]
    before = dict(
        window=dict(start=START, end_exclusive=END, source=BUS, first_id=window[0]["id"], last_id=window[-1]["id"],
                    last_ts=window[-1]["ts"], note="bus ts has minute resolution; last post in file is the last row"),
        posts=len(window), by_sender=dict(by_sender.most_common()), by_kind=dict(by_kind.most_common()),
        by_sender_kind=dict(sender_kind.most_common()),
        resource_related=dict(
            rule="from==RESOURCE or line matches " + RESOURCE_WORDS.pattern,
            from_resource=by_sender.get("RESOURCE", 0), broad=len(resource_broad),
            broad_share=round(len(resource_broad) / len(window), 4),
            broad_by_sender=dict(collections.Counter(r["from"] for r in resource_broad).most_common())),
        exact_duplicates=dict(
            key="(from, to, kind, line), whole window, any time gap", groups=len(dups),
            rows_in_groups=sum(len(v) for v in dups.values()), excess_rows=sum(len(v) - 1 for v in dups.values()),
            by_sender=dict(collections.Counter(k[0] for k, v in dups.items() for _ in v[1:]).most_common()),
            largest=[dict(sender=k[0], to=k[1], kind=k[2], line=k[3][:120], ids=v)
                     for k, v in sorted(dups.items(), key=lambda kv: -len(kv[1]))[:8]]),
        team_watch=dict(posts=len(tw), gpu_idle_tick_posts=sum("gpu-idle-watch 已 tick" in r["line"] for r in tw),
                        all_time_posts=sum(r["from"] == "TEAM-WATCH" for r in rows),
                        first_all_time=next(r["id"] + "@" + r["ts"] for r in rows if r["from"] == "TEAM-WATCH"),
                        last_all_time=[r["id"] + "@" + r["ts"] for r in rows if r["from"] == "TEAM-WATCH"][-1]),
    )
    json.dump(before, open(os.path.join(OUT, "counts-before.json"), "w"), ensure_ascii=False, indent=1)

    # Rule 2a: bus.py post dedupe (6 h, identical from/to/kind/line), replayed in id order with look-back
    # into posts before the window.
    kept, suppressed = [], []
    recent = collections.defaultdict(list)
    for r in rows:
        if r["ts"] >= END:
            break
        key = (r["from"], r["to"], r["kind"], r["line"])
        now = ts(r["ts"])
        hit = any(now - t <= dt.timedelta(hours=DEDUPE_HOURS) for t in recent[key])
        if not hit:
            recent[key].append(now)       # only posted rows open a new window
        if r["ts"] >= START:
            (suppressed if hit else kept).append(r)
    # Rule 2b: emitter keyed on event. (i) notify hook gave-up-only: no gpu-idle tick reaches the bus.
    # (ii) episode key alone (bus still receives one post per (pane/map, idle episode)).
    episodes = idle_episodes()
    pane_map = re.compile(r"tick (\S+)（([^）]+)）")
    seen_events, episode_posts = set(), 0
    for r in tw:
        m = pane_map.search(r["line"])
        stamp = r["ts"].replace("Z", ":00Z")
        ep = next((i for i, (a, b) in enumerate(episodes) if a <= stamp <= b), None)
        key = (m.groups() if m else r["line"], ep)
        if key not in seen_events:
            seen_events.add(key)
            episode_posts += 1
    # Rule 3: resource status out of agent messages.
    ids = tracked_ids()
    status_echo, error_posts, other_resource = [], [], []
    notice_keys = set()
    for r in window:
        named = [i for i in ids if i.lower() in r["line"].lower()]
        if not named:
            continue
        errors = ERROR_WORDS.findall(r["line"])
        if errors:
            error_posts.append(r)
            notice_keys.update((named[0], code) for code in errors)
        elif r["kind"] in ("artifact", "decision", "finding") and STATE_WORDS.search(r["line"]):
            status_echo.append(r)
        else:
            other_resource.append(r)
    strict = [r for r in status_echo if r["from"] == "RESOURCE"]
    combined_ids = {}
    for name, echo in (("strict", strict), ("broad", status_echo)):
        ids_ = {r["id"] for r in suppressed} | {r["id"] for r in tw} | {r["id"] for r in echo}
        combined_ids[name] = dict(posts_removed=len(ids_), posts_after=len(window) - len(ids_),
                                  share_removed=round(len(ids_) / len(window), 4))
    replay = dict(
        label="COUNTERFACTUAL REPLAY of rules 2 and 3 over the same bus window; not a live after-count",
        window=before["window"], posts_before=len(window),
        rule2a_bus_dedupe=dict(rule=f"bus.py post: identical (from,to,kind,line) within {DEDUPE_HOURS}h suppressed",
                               suppressed=len(suppressed),
                               suppressed_by_sender=dict(collections.Counter(r["from"] for r in suppressed).most_common()),
                               ids=[r["id"] for r in suppressed]),
        rule2b_team_watch_event_key=dict(
            team_watch_posts=len(tw),
            with_notify_hook_gave_up_only=dict(posts=0, removed=len(tw),
                note="gpu-idle-watch calls the hook without RH_EVENT; patch keeps them in notify.log only"),
            with_episode_key_only=dict(posts=episode_posts, removed=len(tw) - episode_posts,
                note="episode = gpu-idle-watch.log span between 'no tick' lines or watcher restarts; key=(pane,map,episode)"),
            episodes_in_log=len(episodes)),
        rule3_resource_status=dict(
            tracked_request_ids=len(ids),
            rule=("post names a resource-service request id; ERROR_WORDS -> replaced by one notices.jsonl line per "
                  "(request, code); else artifact/decision/finding with a STATE_WORDS token -> not needed (panel "
                  "reads service-status.json); else kept"),
            posts_naming_tracked_ids=len(status_echo) + len(error_posts) + len(other_resource),
            status_echo_not_needed_broad=len(status_echo),
            status_echo_not_needed_strict=len(strict),
            strict_rule="broad status echo AND sender RESOURCE (the agent whose post relayed service state)",
            status_echo_by_sender=dict(
                collections.Counter(r["from"] for r in status_echo).most_common()),
            error_or_expiry_posts=len(error_posts), would_be_notices=len(notice_keys),
            kept_resource_posts=len(other_resource),
            ids=dict(status_echo_strict=[r["id"] for r in strict], status_echo=[r["id"] for r in status_echo], error=[r["id"] for r in error_posts],
                     kept=[r["id"] for r in other_resource]),
            state_words=STATE_WORDS.pattern, error_words=ERROR_WORDS.pattern),
        combined=dict(rule="union of 2a suppressed, all TEAM-WATCH gpu-idle posts (hook patch), rule-3 status echoes",
                      strict=combined_ids["strict"], broad=combined_ids["broad"],
                      plus_notice_lines_outside_bus=len(notice_keys)),
    )
    json.dump(replay, open(os.path.join(OUT, "counts-replay.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(dict(before=dict(posts=before["posts"], resource=before["resource_related"]["broad"],
                                      dups=before["exact_duplicates"]["excess_rows"], tw=len(tw)),
                          replay={k: v for k, v in replay["combined"].items() if k != "rule"},
                          r2a=len(suppressed), r2b_episode=episode_posts, r3_echo_strict=len(strict), r3_echo_broad=len(status_echo),
                          r3_err=len(error_posts), r3_notices=len(notice_keys), r3_kept=len(other_resource)),
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
