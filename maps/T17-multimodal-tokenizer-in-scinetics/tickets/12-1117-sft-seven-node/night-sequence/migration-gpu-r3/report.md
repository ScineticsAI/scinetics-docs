# R102 native 48-rank validation

**Engineering PASS; numerical stability unresolved.** Six nodes h03–h08 independently released: no owned run processes, no GPU applications, all16CPU+8GPU locks per node free. This is a bounded migration validation, not long training or an optimization benchmark.

Actual run `t17-48rank-native-gate-20261118-r2401` under allocationR102/userbus2401. Unified window07:17:17.556165–07:47:17.556165 UTC; last cleanup07:38:21.781173. Wall time from clock to last cleanup1264.225s (21m04s). Conservative sum of six lease durations×8 is **16.4899622202GPUh**, within24. Earlier R0746.6244186323 plus this run =23.1143808525GPUh across both windows. Clock never reset; one CPU coordinator path error before any supervisor cost about25s and is preserved.

The actual chain passed on48/48 ranks: native checkpoint104 restore → optimizer105/106 → complete checkpoint106 → native same48 restore106 → optimizer107/108 → complete checkpoint108 → six successful exits and fresh release. Saves contain48 optimizer files and48 RNG files. Restore checks cover first64 sampled FP32 masters/Adam moments per group, frozen partition samples, scalar optimizer step, scheduler, full CPU/CUDA RNG and explicit next-batch cursor assertions. They are not whole-tensor equality checks.

Final checkpoint: `/mnt/h100t-30t/users/wzc/runs/t17-48rank-native-gate-20261118-r2401/model/checkpoint-108`. Cursor23296→23680→24064; global192, micro4×48, GA1. Four actual updates consumed768rows,159354input tokens,57927supervised tokens. Original56-rank checkpoint104 and converted48-rank checkpoint104 were preserved. Prior failed R074's uncheckpointed105 exposure was explicitly replayed from104 in this validation; it is not hidden continuous-training progress.

|Step|Loss|Pre-clip grad norm|
|---|---:|---:|
|105|1.0935800|10.5818879|
|106|0.9394487|13.9276576|
|107|0.8924503|8.6236691|
|108|1.0562437|23906212.5156759|

The108 spike remains unexplained. Existing first64 FP32-master samples/group and stored optimizer samples are finite on48 ranks; this does not establish full-tensor finiteness or stable numerics. Comparing only existing consumption logs, new108's192 row IDs have zero overlap with old104's224 rows. New migration logs omit lane IDs, so lane attribution is unavailable without additional work; no source scan was performed.

Runtime uses the preserved original27B r2 `source/src` snapshot and new immutable run packet/config, BF16 full language-model ZeRO3, fastpath/Liger, LR1e-5 constant, preserved Adam settings; global batch intentionally224→192, not trajectory-equivalent to56 ranks. Timing fix derives from commit`5c2f96f`; current code/config/evidence are committed separately with no push. No source commit hash is inferred for the copied runtime snapshot. End-of-train top-level model export also ran in both phases and is included in timing. HF's max_steps-based printed throughput is not a valid measurement here; no B0/B1 claim.

Evidence: `native104-acceptance.json`, `save106-acceptance.json`, `native106-acceptance.json`, `save108-acceptance.json`, `consumption-summary.json`, `numerical-note.json`, `budget-final.json`, `release-all.json`. Original read-only watchPID2319004 reached completed and exited (final ps has no process row), retaining state/deadline; its adapter now reads small JSON onh03 over the approved SSH chain to avoid n01 directory-cache lag. No business restart occurred.
