# M91-01 worker result: policy inheritance and scoped freeze

**Outcome:** the merged lease service is implemented in the candidate checkout and all 48 tests pass.
- Checkout: `/nas/nas8/users/wzc/code/research-harness-worktrees/company-runtime-vnext`, branch `codex/company-runtime-vnext`, HEAD `52dc78f`. The resource files are untracked in that checkout, and nothing was committed.
- Requests now inherit `ROOT/policies/<policy_id>.json`, falling back to `default.json`.
- freeze.json can carry scoped `rules`.
- `status` shows the selected path and reason code, and there is a new `policy-status` command.
- Nothing was written to production `research-harness/tools`, the live root, freeze.json, systemd or any owner file. No SSH and no GPU were used.

## Files changed (candidate checkout)

| File | Lines | Summary |
|---|---|---|
| `tools/resource_policy.py` (new) | 255 | **Policy loading and validation.** `load_policy` and `policy_problem` handle approved, authority, revision, owners `*` or a list, allowed_nodes, the five `limits`, and optional gpu_hours_cap, hard_deadline and freeze_exception.<br>**Path (c):** `policy_authorization` returns reason codes or an auth in legacy shape, plus a `_reservation` of gpus × max_runtime / 3600.<br>**Freeze rules:** `freeze_scope` and `freeze_summary` implement the scoped `rules`.<br>**Status:** `policy_status` reports caps, reserved, settled and remaining GPU hours, and the children. |
| `tools/resource_lease_service.py` | 548 (prod 312) | **Merge base:** production behaviour, with the candidate's grants, cancel/supersede, fsync save, probes outside the lock, a 90 s probe age limit, and the ledger committed before receipts are published.<br>**Path selection:** `select()` picks the path in the order authorization → grant → policy and records `stale_authorization`.<br>**Planned probes:** `planned_probes` replays the decision on a copy, so frozen, unready or unauthorized requests trigger no SSH.<br>**service-status:** gains `details` (path, policy_id/revision, grant_id, stale_authorization, policy_error) and the freeze summary fields. |
| `tools/resource_request.py` | 365 | **Validation:** optional `policy_id` and `purpose` are checked as bounded identifiers, and `policies/` joins the protected paths.<br>**Status:** `status` adds `selected_path`, `reason_code`, `policy_id`, `grant_id` and `stale_authorization`, all gated by the existing freshness check.<br>**New command:** `policy-status POLICY_ID` runs under the lock. |
| `tools/resource_grants.py` | 140 | `accounting(..., key=)` now also sums rows by `policy_id`, and `settle` handles policy rows. |
| `scripts/test_resource_lease_service.py` | 184 | Production version, which is a superset of the candidate's 5 tests. One assertion changed (see merge choices). |
| `scripts/test_resource_request.py` | 154 | Production version, which is a superset of the candidate's 8 tests. Two assertions changed, and status-field checks were added. |
| `scripts/test_resource_policy.py` (new) | 370 | 10 policy tests plus the replay of the 6 stuck requests. |
| `scripts/test_resource_grants.py`, `test_resource_execution.py` | | Candidate versions, unchanged. |

Ticket folder files:
- `default-policy.json` and `freeze-after.json`, ready to deploy but **not** installed in the live root;
- `worker-tests.log`;
- this file.

## Merge choices

1. **Readiness.**
   - Legacy and policy requests: production wins. The ready file must exist, `ready` must not be False, and the identity must match. Live ready files use `ready`, not `ready_to_launch`.
   - Grant children: they keep the candidate rule (`ready_to_launch` True plus a matching revision).
   - Test fixtures: the candidate fixtures' `ready_to_launch` lines were dropped in favour of production's.
2. **Tests.** The production lease and request test files replace the candidate's. A recovered diff shows the candidate files differ only in the `ready_to_launch` fixture lines, and production adds 4 lease tests (owner not ready, per-node storage mount, unlimited formal lease, live renewal).
3. **Receipt and ledger fields.**
   - Production receipt fields are kept: `budget` with mode, `storage_mounts`, renewal and extension.
   - Candidate fields are added: owner_session and receipt in the row, and full-row history.
   - Policy and grant receipts additionally get `selected_path`, `stale_authorization`, `task_budget`, `max_runtime_seconds` and `task_hard_deadline`.
4. **Legacy path unchanged.**
   - `valid()` keeps production order and codes. The freeze still yields `WAITING_FREEZE_EXCEPTION`.
   - An unapproved or identity-mismatched auth still blocks with its old code; it never falls through to a policy.
5. **Stale authorization falls through to path (c).** "Stale" means approved, identity-matching, and either the revision mismatches (unless `allow_revisions`) or the deadline has passed.
6. **Three old assertions now expect `NO_POLICY`.** The contract replaces them.
   - lease `test_authorization_freeze_and_exact_receipt`: was `WAITING_AUTHORIZATION`;
   - request `test_direct_submit...`: was `WAITING_AUTHORIZATION`;
   - request `test_new_queued_revision...`: was `AUTH_REVISION_MISMATCH`; it now also asserts `stale_authorization`.
7. **Freeze exception on the policy path** comes from the policy file only (`freeze_exception: true`), never from the request.
8. **Unreadable or malformed freeze input fails closed** as `FROZEN:global`. Production crashed the pass instead.
9. **One `checked_now` per pass**, shared by planning and deciding. Planning applies lease updates first, so a release in the same pass frees capacity. This fixed `test_conflict_then_release...`.
10. **Reason-code field name.** The coordinator's note says `OVER_CAP:gpu_hours`; the code emits `OVER_CAP:gpu_hours_per_request`, following the contract's `OVER_CAP:<field>`. A total cap emits `OVER_CAP:gpu_hours_cap`.

## Tests

Command, run in the checkout:
```
for t in lease_service request grants execution policy; do python3 scripts/test_resource_$t.py -v; done
```

| File | Tests |
|---|---|
| lease | 9 |
| request | 8 |
| grants | 14 |
| execution | 6 |
| policy | 11 |
| **Total** | **48 PASS, 0 fail** |

- The 48 cover the candidate's 33, the 4 production-only lease tests and 11 new tests.
- py_compile passed on all four tools.
- Log: `worker-tests.log`.

## Replay of the 6 stuck requests

Setup:
- Source: `test_resource_policy.py::StuckReplayTest`.
- Copied from the live root into a temp root: the live request, auth, ready file, owner state and ledger row. Every owner path was rewritten.
- `policies/default.json` is this folder's `default-policy.json`.
- Clock fixed at now = 2026-11-23T16:40:00Z.
- Fake probe: cpu_total 128, all GPUs free.
- Results come from the log.

| Request | (i) live freeze (FROZEN_BY_USER) | (ii) rules: cpu_only open, gpu frozen | (iii) freeze-after + option B policy |
|---|---|---|---|
| SFT-DOMAIN-EVAL-20261122-CPU | FROZEN:global | WAITING_OWNER_READY (ready=false) | WAITING_OWNER_READY |
| T70-73-INVERSE-CPU-1123 | FROZEN:global | ALLOCATED_START_PENDING | ALLOCATED_START_PENDING |
| T70-74-UNDERSTANDING-CPU-1123 | FROZEN:global | ALLOCATED_START_PENDING | ALLOCATED_START_PENDING |
| T72-21-THROUGHPUT-N04-20261123 (8 GPU × 2 h = 16 GPUh) | FROZEN:global | FROZEN:gpu-frozen | OVER_CAP:gpu_hours_per_request |
| EPOCH1-EVAL-20261123-GPU (stale auth r1, AUTH_REVISION_MISMATCH) | FROZEN:global | FROZEN:gpu-frozen | OWNER_READY_IDENTITY_MISMATCH (ready file owner 01a1fd08… ≠ request 01a1f7bd…) |
| T70-r5-paired-cpu (stale auth r2, AUTH_REVISION_MISMATCH) | FROZEN:global | WAITING_CONFLICT:T70-73-INVERSE-CPU-1123@n04 (cpu 4-7 overlap) | WAITING_CONFLICT:T70-73-INVERSE-CPU-1123@n04 |

- Every request selected the policy path.
- Hosts probed: none in (i); n04 only in (ii) and (iii).

Under option B, the remaining blockers are owner-side:
- the SFT ready file is paused;
- the EPOCH1 ready file names another session;
- T72-21 needs a split to ≤5 GPUh or an explicit grant;
- T70-r5 waits for T70-73 to release cpu 4-7.

## Residual risks

1. **Deployment needs a service restart.**
   - Install `policies/default.json` and the new freeze.json in the live root.
   - Then restart the lease service: its pid 1318607 runs production code.
   - None of this was done here.
2. **Without `policies/default.json`, every request lacking an auth reports `NO_POLICY`.** The M91-03 notifier treats `NO_POLICY` and `POLICY_*` as deterministic errors and would notify. So deploy the policy before, or together with, the code. `FROZEN:*`, `OVER_CAP:*` and `NODE_NOT_ALLOWED:*` do not notify.
3. **Scoped rules default to unfrozen.** With `rules` present, a request matched by no frozen rule is **unfrozen**. An operator who wants a default hold must add a catch-all `{"gpu":"any","frozen":true}` rule last.
4. **GPU-hour accounting.**
   - Policy children reserve their whole window and settle only from final owner accounting.
   - This matters only when a policy sets `gpu_hours_cap`. The option B policy has no total cap, so `policy-status` shows reserved hours but no remaining hours.
5. **Fields the user did not set.** The policy limits other than gpu_hours_per_request were my choice and should be confirmed:
   - max_gpus 8;
   - cpu_logical_per_node 256;
   - ram_gib_per_node 2048;
   - max_runtime_seconds 86400.

   Also, `freeze-after.json` keeps `new_allocation_enabled: false` unchanged, as instructed. The service ignores that field, but readers of the panel may not.
6. **Split readiness rule.** Readiness semantics differ by path: `ready` for legacy and policy requests, `ready_to_launch` for grant children.
7. **Planning cost.** Planning deep-copies the ledger once per request each pass. That is cheap at the current 17 rows, but O(rows × requests).
8. **Tests and live consumers.** The tests use a fake probe. Live SSH probe output, systemd and consumers outside this checkout were not exercised. Those consumers include the T80 `control-attempt.py` and `lease_guard.py`, which read receipts; the receipts gained fields but lost none.
