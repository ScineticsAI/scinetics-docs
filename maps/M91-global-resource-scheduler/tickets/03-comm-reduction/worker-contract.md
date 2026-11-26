# M91-03 worker contract: move the three highest-frequency messages out of LLM sessions

Driver: M91 Claude session dbd4c2cb (pane wK:p32). Worker returns to the driver only. Acceptance C/D in [contract.md](../../contract.md).

## Baseline already measured by the driver (bus `scratch/bus/bulletin.csv`, ts ≥ 2026-11-22, 16:3xZ read)
166 posts; senders T80 33, TRAIN 30, TEAM-WATCH 29, RESOURCE 19, DATA 12, M84 10, T70 9 …; TEAM-WATCH top lines are the same "team-watch 放弃：gpu-idle-watch 已 tick wN:pE … 实测空闲 N 卡" repeated 4–5× each. Contract also cites `.codex/sessions` 11-21~23 counts (send_message 1092 etc.; bodies encrypted, count only).

## Write scope
- New/changed code only in: `/nas/nas8/users/wzc/docs/scratch/bus/bus.py` (dedupe), `/nas/nas8/users/wzc/code/research-harness-worktrees/company-runtime-vnext/tools/` (branch `codex/company-runtime-vnext`) for new scripts (`map_summary.py`, `resource_notify.py`), and their tests under that checkout's `scripts/test_*.py`. Back up `bus.py` to `bus.py.before-m91` before editing it.
- Result files in this ticket folder: `worker-result.md`, `counts-before.json`, `counts-replay.json`, test log.
- Never: edit map.md/ticket.md of any map, project-team/scope docs (driver does docs), send any message/bus post (except tests on temp copies), start/stop services or jobs, touch resource service files (another worker owns `tools/resource_*.py`), ssh, commit.

## Required
1. **Counts before** (`counts-before.json`): bus 11-21T00Z→11-23T16Z by sender/kind, resource-related share (state your keyword rule), exact-duplicate groups (same from/to/kind/line); find which process emits TEAM-WATCH lines (`gpu-idle-watch.py`? where, running or not, PID evidence) and its posting path.
2. **Dedupe at source**: `bus.py post` suppresses an identical (from, to, kind, line) already posted within a window (default 6 h, configurable) and prints the existing id; and the TEAM-WATCH emitter keys on event, not on each tick (if its code is in the write scope via its own folder `maps/M84-company-harness-audit/tickets/03-runtime-implementation/gpu-idle-watch.py`, propose the patch as a diff file instead of editing; it belongs to M84).
3. **Resource status, zero agent messages**: `resource_notify.py` reads `scratch/infra/resource-rules-20261121/service-status.json` + ledger and emits a notice only for: allocation start window expired, deterministic error codes (INVALID_*, *_MISMATCH, NO_POLICY, POLICY_*), conflict persisting > N cycles; normal WAITING/ALLOCATED/RELEASED states produce nothing. Output: one JSON line per event to a file the panel can read (`scratch/infra/resource-rules-20261121/notices.jsonl`), dedup by (request, revision, code). Do not wire it into systemd; the driver deploys.
4. **Cross-map structured summary**: `map_summary.py` writes `maps/<id>/summary.json` from map.md/ticket front matter (id, title, status, updated, open/claimed/resolved ticket ids, driver from roster, blockers) and `--all` prints a compact table, so a desk reads one file per map, not ticket directories. Run it in `--dry-run` only (print, no writes) against the live maps folder to prove it parses all maps; report failures.
5. **Replay** (`counts-replay.json`): apply rules 2 and 3 to the same bus window and report how many posts would have been suppressed/not needed, labelled as a counterfactual replay, not a live after-count.
6. **D (worker corrections batched)**: write a 5-line rule proposal in worker-result.md (driver puts it in docs); no tool needed.

## Done when
worker-result.md: files changed, tests run + PASS count, before counts, replay counts, emitter finding, residual limits. Report what you ran and saw.
