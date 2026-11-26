# M91-03 worker result: move the three highest-frequency messages out of LLM sessions

Worker: Claude subagent of driver dbd4c2cb (wK:p32), 2026-11-23 16:3xZ. I sent no bus posts or agent messages, started or stopped no services or jobs, used no ssh and made no commit. All bus writes went to temp copies.

## Outcome
- **Bus dedupe is live in `bus.py`.** `post` no longer writes a notice whose (from, to, kind, line) matches one posted in the last 6 h. It prints `duplicate <id> (...; not posted)` and exits 0. The window is set by `--dedupe-hours` or `$BUS_DEDUPE_HOURS`; 0 turns it off. Backup: `scratch/bus/bus.py.before-m91`. To revert: `cp -p bus.py.before-m91 bus.py`.
- **`resource_notify.py` is written and tested, not deployed.** It reads service-status.json, ledger.json and requests/. It writes only three kinds of event to `notices.jsonl`: an expired start window, a deterministic error code, and a conflict that lasts more than N cycles. Each (request, revision, code) is written once. It sends no messages.
- **`map_summary.py` is written and tested.** It builds one `summary.json` per map from front matter plus the roster, and `--all` prints a table. A dry run against the live `maps/` folder parsed all 91 maps with 0 failures and wrote nothing.
- **The TEAM-WATCH emitter fix is proposed as two diff files, not applied.** Both files belong to other owners (M84 and the user config).

## Files changed
| file | change |
|---|---|
| `/nas/nas8/users/wzc/docs/scratch/bus/bus.py` | changed: `duplicate_of()` plus `--dedupe-hours`; the id numbering is unchanged (same line-count rule) |
| `/nas/nas8/users/wzc/docs/scratch/bus/bus.py.before-m91` | new: byte copy of the original (`cp -p`) |
| `/nas/nas8/users/wzc/code/research-harness-worktrees/company-runtime-vnext/tools/resource_notify.py` | new |
| `.../company-runtime-vnext/tools/map_summary.py` | new; reuses `status.py`'s `parse_front_matter` / `base` / `blocker_met` |
| `.../company-runtime-vnext/scripts/test_bus.py` | 5 dedupe tests added (the file was already untracked in the checkout) |
| `.../company-runtime-vnext/scripts/test_comm_reduction.py` | new; 9 tests for resource_notify and map_summary |
| this folder: `counts-before.json`, `counts-replay.json`, `replay_counts.py`, `tests.log`, `gpu-idle-watch.episode-key.diff`, `notify-hook.gave-up-only.diff` | results |

I did not touch any existing `tools/resource_*.py` or `scripts/test_resource_*.py` files. The contract asked for the name `resource_notify.py`, which matches the other worker's `resource_*` glob. I named its tests `test_comm_reduction.py` so they stay out of that worker's `test_resource_*` runs.

## Tests ([tests.log](tests.log))
- `scripts/test_bus.py`: 8/8 OK. That is 3 existing tests plus 5 new ones: suppress within the window and report the existing id, any field difference posts, a repeat after the window posts, window 0 disables dedupe, and a newline in the line is normalised before comparing.
- `scripts/test_comm_reduction.py`: 9/9 OK.
  - resource_notify: normal states give nothing; one notice per (request, revision, code), and a new revision gives a new notice; expiry from the ledger and from an overdue start_by; a conflict needs more than N distinct checked_at values; the count restarts when a conflict clears; dry run writes nothing.
  - map_summary: fields, latest roster line, blockers; dry run reports the broken map and writes nothing; the file is rewritten only when its content changes.
- **17/17 PASS in total.**
- Live read-only runs:
  - `map_summary.py --all --dry-run`: maps=91 parsed=91 failed=0 written=0.
  - `resource_notify.py --dry-run`: 3 notices would be written now (T70-r5-paired-cpu EXPIRED_UNSTARTED and AUTH_REVISION_MISMATCH; EPOCH1-EVAL-20261123-GPU AUTH_REVISION_MISMATCH). Afterwards there was no notices file and no new `maps/*/summary.json`.
- `bus.py post` latency on a scratch copy of the live 2.6 MB bulletin, n=3 each: new 0.08–0.09 s, old 0.05–0.06 s.

## Counts before ([counts-before.json](counts-before.json))
Window: bus `2026-11-21T00:00Z` ≤ ts < `2026-11-23T16:00Z`, ids 4183–4787 (the last post is 15:39Z).
- **605 posts.**
- By sender: T80 115, T70 101, DATA 99, TRAIN 77, RESOURCE 59, PROJECT 48, TEAM-WATCH 42, T72 31, others 33.
- By kind: artifact 239, request 97, finding 97, decision 89, blocker 83.
- Resource-related share:
  - From RESOURCE: 59/605.
  - Broad: 224/605 = 37.0%. A post counts when it is from RESOURCE or its line matches `RESOURCE-[A-Za-z0-9]|资源规则|规则服务|allocation|ALLOCATED|分配|lease|start_by|STARTED_ACTIVE|WAITING_[A-Z]|EXPIRED_UNSTARTED|GPUh|CPU\[|cpuset|资源申请|签卡|签发`.
- Exact-duplicate groups on (from, to, kind, line): 6 groups, 22 rows, 16 excess rows, all from TEAM-WATCH. The largest is 5 copies of the "实测空闲 12 卡" line (ids 4639…4697).
- TEAM-WATCH: 42 posts in the window, and all 42 are gpu-idle-watch tick relays. All time: 135, from #3562 (11-19 16:43Z) to #4745 (11-22 16:53Z).

## Replay ([counts-replay.json](counts-replay.json)): counterfactual, not a live after-count
| rule | effect on the 605 posts |
|---|---|
| 2a: `bus.py` 6 h exact dedupe | 15 suppressed (all TEAM-WATCH). Only 15 of 42 because the idle-card count in each line changes. |
| 2b: notify hook passes only `RH_EVENT=gave-up` to the bus | 42 → 0 TEAM-WATCH posts (the ticks stay in notify.log) |
| 2b alt: gpu-idle-watch keyed on idle episode only | 42 → 8. There are 12 capacity episodes in gpu-idle-watch.log, split on "no tick" lines and watcher restarts; key = (pane, map, episode). |
| 3: resource status read from service-status.json | 65 posts name one of the service's 18 tracked request ids. 1 is an error/expiry post (#4729, EXPIRED_UNSTARTED), which becomes 1 notices.jsonl line. Status echoes not needed: 12 strict (sender RESOURCE) or 25 broad (any sender). 39 kept (requests, blockers, budget/authorization content). |
| combined (2a ∪ hook ∪ 3) | strict: −54 → 551 (−8.9%); broad: −67 → 538 (−11.1%); plus 1 notice line outside the bus |

The rule-3 classification is a keyword heuristic. Every id is listed in counts-replay.json for audit. The manual RESOURCE allocations from 11-21 (T72-09 r4/r4b/r4c, DATA-1121-T44), made before the service existed, are not counted.

## TEAM-WATCH emitter finding
- **Emitter.** `/nas/nas8/users/wzc/docs/scratch/agents/operations-review/gpu-idle-watch.py`. On each tick (cooldown 1800 s, 4 h backoff after the driver answers) it runs `~/.config/research-harness/notify "gpu-idle-watch 已 tick <pane>（<map>），实测空闲 N 卡"` without setting `RH_EVENT`.
- **Posting path.** The hook (`~/.config/research-harness/notify`) appends to `scratch/agents/notify.log`. It then posts unconditionally with `bus.py post --from TEAM-WATCH --to OPS-REVIEW,PROJECT --kind blocker --line "team-watch 放弃：${msg}"`.
- **Mislabel.** A routine wake is therefore labelled as team-watch giving up, with kind blocker. `absence-watch.py:84` already filters these out as "not a blocker".
- **Evidence that it is one emitter.** The counts match one to one: 134 `ticked` lines in gpu-idle-watch.log, 134 gpu-idle bus posts (all time), and 135 notify.log lines.
- **Not running now.**
  - `pgrep -af gpu-idle` found no process.
  - The last log line is `2026-11-22T17:12:52Z backoff wK:p2D`.
  - The last tick was 16:53:45Z, which is bus #4745.
  - The only "team-watch" process on n01 is PID 2543821, `python3 /root/.local/bin/team-watch`, owned by root, cwd `/data0/shared/yjx-…`. Its source contains none of 放弃, gpu-idle, TEAM-WATCH or bus.py, so it is not our emitter.
- **The M84 candidate still keys on time.** `maps/M84-company-harness-audit/tickets/03-runtime-implementation/gpu-idle-watch.py` drops the hook, but its event id is `gpu-idle:<task>:<now//1800>`, which is still a tick key.
- **Patches proposed, not applied** (M84 and user-config owned):
  - [gpu-idle-watch.episode-key.diff](gpu-idle-watch.episode-key.diff): the event id becomes `gpu-idle:<task>:<episode start>`, persisted in `scratch/agents/gpu-idle-episodes.json`. An episode closes when capacity drops below the threshold or the task stops being eligible.
  - [notify-hook.gave-up-only.diff](notify-hook.gave-up-only.diff): the hook posts to the bus only when `RH_EVENT=gave-up`.

## D: worker corrections batched (rule proposal for the driver to place in docs)
1. The driver collects every correction for one worker against the same delivered revision into one numbered list, and sends it once at the delivery boundary.
2. Each item names the file and line, the defect, and the check that shows it is fixed. "Polish" or "consider" items go in a separate non-blocking section.
3. The worker fixes all items in one pass, re-runs only the affected checks, and returns one updated result that refers to each item number.
4. The driver sends something mid-task only for a safety issue, a scope change from the user, or a blocker it has to decide. Anything else waits for the next list.
5. A second list against the same worker is allowed only for a defect introduced by the fix. That list states that, and a third list goes to the user.

## Residual limits
- `bus.py` dedupe is exact-match. It does not catch near-duplicates such as the same event with a different card count; the emitter patch handles those. It is live for every poster as of this edit.
- Under dedupe, a deliberate identical repost inside 6 h needs `--dedupe-hours 0`.
- `resource_notify.py` is not wired into systemd or the panel; the driver deploys it.
  - It assumes a single runner, invoked once per service cycle. No lock is taken on notices-state.json.
  - Its first live run will emit the 3 backlog notices shown above.
- Codes outside the contract pattern stay silent: DUPLICATE_ID_CONFLICT, GRANT_NOT_FOUND, EXPIRED_GRANT, EXPIRED_AUTHORIZATION, SUPERSEDE_*, GPU_BUDGET_EXCEEDED, REJECTED and `WAITING_PROBE_OR_SCHEMA:*`. Whether to add them is the driver's call.
- Revision is taken from the ledger row first and from requests/<id>.json second. A request resubmitted at a newer revision while its ledger row is still at the old one is keyed by the ledger revision.
- `map_summary.py` was run only in dry-run mode, so no map has a `summary.json` yet. Blockers come from front matter (held/blocked/ask/failed, or an unresolved blocked_by), not from ticket bodies. Map-level `maps/<id>/summary.json` does not collide with the existing ticket-level `summary.json` files.
- The replay is approximate in two places: episodes are split on capacity only, and rule 3 uses keywords. The `.codex/sessions` counts cited in the contract were not recounted.
