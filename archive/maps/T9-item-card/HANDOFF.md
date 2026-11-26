# T9 driver handoff (updated 2026-11-13T05:22:27Z)

## Current state
Execution now: USER removed deadlines; T35 source-comparator optimization, fullGO storage/sharding plan and admission-input assessment are active. All51 verified intake rows remain accounted. Idlewatcher t932-watch51-20261113T0058@node-12 remains USER_STOP perdesk; no leased idlewatcher restart. Existing quality/resource/deletion/push/finalmix rules unchanged.
0. T27 F1 COMPLETE15groups/8227units/11203456380rows,scoped consumers PASS,newitems/coverage0. T28 F3/F4:13groups/14126units/4330690816rows;F3 350+30 consumers PASS,PubMed630fileoverlay PASS;BioLiP512082candidates allHOLD (174488 distinct sequences),PDBbind157597Csegments/254323refs allHOLD COMPLETE. T29 decimalMTX2 COMPLETE (600source+600ordinal+12000s5,2bodyreplays,new2rowoverlay); GO supplement560383847rows projected scan complete,790 Ctaxon candidates/2016refs PASS allHOLD,ECO589513append candidates/1449517GPArefs COMPLETE, allHOLD,current handoff51rows;T31CSV19/FASTQ5 andT32MolTextNet migration checks COMPLETE,newitems/coverage0;T30/T33/T34 added64/4662/93190 allHOLD GO C segments withfinalconsumerPASS. Watcher must key by(dataset,path) becauseGO has two batches.
1. T9-24 built 480,559 candidate items from 478,201 source rows across 16 verified datasets; source consumers 672/672 and item checks 746/746 PASS. T9-26 admitted6,407 scoped ChEBI train and held474,152 after480,559 consumer joins,672 body samples,21 file hashes PASS; no L2.
2. T9-18 regenerated and verify.sh ALL PASS: represented 4,453,935,501; including bands 4,557,874,890; original denominator 75,613,866,371. Cited-only 54,568,871,137; excluded 16,546,199,470; unaddressed 45,167,251. +306,988 reconciliation unchanged.
3. Item-referenced headline 4,679,242,602 (including bands 4,783,181,991); gap from represented remains 225,307,101. The +914,298 comes from T9-19 released patch, not MTX migration or T14 new denominator.
4. Current live default is candidate5-core46-20261113, published manifest545241e2..., reader690c8c0c.... Slot4 fresh default/shared-runtime replay270original ledger +96payload/ordinal reads across46newunits PASS,0contentfail/diff;75raw comparisons/25units,3Molt bodies;prior21source+3PDBbind bodies retainedPASS. No privatepreloads/sharedwrites. T23/slot4-live-report.md and results/slot4-live-summary.json are current; first preview-baseline harness failure retained and closed against full original coverage hashes. Slot2/3 evidence is historical.
5. Published manifest c286f05b… differs from prepublish 790a8384… because desk confirmed switch script sets published fields. ALERT closed; no rollback needed.
6. T9-25 reconciles MTX527 with existing T9-12 aggregates and monitors T2-36 handoff-items.csv (initial17 rows:16 datasets+MTX subset;later batches T27–29); no duplicate construction for storage migration. T9-26 completed external/near audit; consume only `t9-26-leakage-20261112/review3/selection.parquet` (sha dd565db2…), filter ADMIT_SCOPED_TRAIN then join item_id+content_sha256 with pinned base,source_split=train. Earlier selection attempts are unpublished; reference scope is bounded.
7. T9-23 bounded pass2 MTX,A61,and1,004 excluded-alias overlays passed:1,581 MTX ordinal samples,610 A source-reader serialization hashes,and3,012 canonical-source/alias-consumer comparisons equal. Original alias fresh byte samples0 (dirs gone); SHA-pinned full dedup receipts supply the bridge. Original excluded/no-item disposition stays,coverage gain0. Later private F1/F4 catalogs resolve634 as630PubMed+4USPTO, exactpartition. New overlays oldcolumns/exclusions unchanged;2505source/ordinal+1200savedbody checks PASS. Not default-catalog compatibility. RNA54 keys remain32v2+22aliases-to-v2,0effectivev3. Other registrations must be assessed against the concrete catalog before claiming resolution.
8. No commits/push without explicit user request. Old ledgers, item bases, L1/L2/catalogs, R6 and pinned readers stay immutable. New revisions only.
9. Progress/blockers: scratch/desk/t9-codex-status.md. Only NEEDS USER stops autonomous work. N pool only; resource leases can be scarce despite fleet-level CPU headroom.
10. Outputs nas6 only; keep disk floors and single-threaded readers per worker. Do not manually set CLUSTER_SSH_RELAY; executor discovers real socket.
11. DuckDB1.5.6 import opens defaultpool and AUTO pinning can escape executor affinity. Future tasks set SLURM_CPUS_ON_NODE=1 in task env BEFORE imports; default and explicit connections use threads1/pin_threads=off; assert every TID affinity is subset of pre-import lease across fork/connect/query/close. T29 bounded4files×2passes gate passed. Do not modify shared packages/executor. Historical DuckDB busy-core values are not proved lease-confined; content gates remain valid.

## Active work and retained artifacts
Use executor status and each ticket's `jobs:` for actual state; launch names may contain planning times and are not clock evidence. Released consumer replay passed1,200 samples/15,594 source lines with0 differences;aseq is explicitly ledger-proven0. Failed early attempts and schema-zero controls are retained in ticket19; report5→7 generation and final template checks passed; report6 unchanged. MTX and A61 bounded overlays/byte gates have completed (ticket23). Watchers record and exit on events; they do not build unknown inputs. Baseline45 finished; T29 owns composite(dataset,path) baseline47 successor and current receipt. Root/worker must consume events. Stop only owned exact run ids.

MTX intake verified:527 units/1,581 source-reader serialized byte comparisons,0 differences;71,974 existing body hashes valid; new items0, coverage delta0. Evidence ticket25/results/{mtx-summary,byte-gate-summary}.json. New mapping sidecar `/nas/nas6/users/wzc/datasets/training-items-v1/t9-25-mtx-intake-20261112-r2` preserves old records; no duplicate L3 content.

Released artifact `/nas/nas6/users/wzc/datasets/training-items-v1/t9-19-relmeas-20261112-released`: ledger14,293,413, represented7,527,608 (+914,298),12/12 rebuild tables equal. Earlier released replay failed on an empty aseq schema; retry only accepts the zero-row case when both item and facet metadata are zero. BindingDB stereo_layer_held stays1,091,343 in this ledger; full-key rules unchanged. Consumer replay now PASS:1,200 samples/15,594 source lines,0 differences;aseq0 is a proved empty additive group,not sampled success. Use ticket19/results/replay_released_n400_zeroledger.json.

Historical interim deletions are recorded in scratch/desk/t9-deletion-reference-check.md and ticket reports; those checks cannot be rerun against deleted paths. No further deletion authorized by this handoff.

## Next steps
1. T25 MTX527 byte/ordinal replay complete; T29 handles newly delivereddecimal tail2. Continue every verified handoff batch without L2.
2. T9-26 is complete; preserve the bounded reference manifest and use ticket26/handoff.md for consumption. New protected references require re-audit; other15 datasets remain HOLD for documented reasons.
3. Released replay and T9-06 report5→7 refresh are complete; T9-18 verify.sh ALL PASS. Do not repeat completed checks without changed inputs or a new concern.
4. Bounded slot2 pass2 complete forMTX527,A61,and1004aliases;later private F1/F4 overlays resolve634 A files(PubMed630+USPTO4). Preserve catalog/helper pins and ordinal limits. T27/T28 validate existing nonMTX consumers; no duplicate migration coverage.
5. Answer desk catalog-window acknowledgements with actual running run-id@node and concrete catalog; no catalog or L1 writes.

## Files and shas that must not change
- L1, L2, catalogs, T1-19 registry, R6; old ledger revisions and pack main tables under /nas/nas6/users/wzc/datasets/training-items-v1/ and /nas/nas3/users/wzc/datasets/training-items-v1/ (new revisions go in NEW directories, e.g. t9-23-repoint-rev1/).
- Reader trees and shas used in reports: live f17da37d380c085a062c43e8cd08705f78d5d38b18fc00d58d8cbed05aab7c33; slot-2 cd736e4b… (T2-l1-all-v3/tickets/35-slot2/ops).
- Reviewed ticket Answers and review.md files (append a dated correction line instead of editing).
- t9-23-repoint-rev1 manifests pin catalog dir + members sha256 (candidate 2443733d…0f77, candidate2 13a63f33…9797).

## User decisions 2026-11-12 ~17:4xZ (via desk, his words: "放开隔离登记,不需要保护这么严格,以后也是除非我强调,不用管隔离登记这个事情. 1 3 按照推荐来. 4 直接删除 5 直接移除")
- Isolation register is no longer a gate or a time sink (until the user stresses it again): accept the 372,900 epistasis rows as rendered; spend no effort on isolation checks; optional additive patch releasing isolation-held sets (jglaser 451,149, epistasis 467,332 ...) with coverage numbers; R6 untouched.
- Keep the BindingDB stereo_layer_held hold (1,063,289) and the full-key-only connectivity rule.
- Delete the 28.4 GiB logged-only set and 51.7 GiB referenced intermediate set (nas6 only): list paths + references first, then delete, log bytes and df before/after in the tickets; those cited checks cannot be re-run afterwards.
- '5 直接移除' (probably the pubchemqc credentials record removal) is NOT assigned to T9: do nothing until the desk assigns it.

## Needs the user
(Decided: stereo hold kept, epistasis rows accepted, full-key rule kept.) PDBbind is completed inT28 as HOLD append candidates; credential removal is outsideT9, do not read the record. No current NEEDS USER blocker.

## Codex must NOT
- Edit maps/T9-item-card/map.md (driver role only), STATUS.md (generated by research-status), R6/T1-19 files, other maps' files.
- Put or read the Ark key (~/.config/scinetics/ark.env) anywhere; read or copy the pubchemqc credentials record.
- Push, `git add -A`, delete data (a `trash` move is fine; real deletes only for a T2-announced batch with a reference scan and desk approval).
- Start a reader process without an explicit catalog during a T2 window; read the live link heavily; run heavy work on node-3 (light inspection only); use `catalog_dir=None` in v2_resolver.
- Run readers multi-threaded (T2-28 defect): one single-threaded process per worker.

## Rules that stay
Licence rule (tags CLEAN_ALLOW / INTERNAL_RESEARCH_USER_APPROVED, licence_use 'internal non-commercial research only'); lean-dev (docs/agents/lean-dev.md); cited != represented; every number from a saved file; use `date -u` for times; builders keep an explicit L1_V3_CATALOG.

## Current continuation — 2026-11-12T23:35:01Z
- Receiver verified_intake monitors composite47 baseline through02:30Z; next9 metadata recipes at scratch/agents/20261112-t9-codex-driver/next-intake-recipes.md, no unverified builds.
- leakage_admission: T29 ECO enrichment of full savedT10 renderedGO scope (1450076facets/589526items/2130679refs); contained398-unit recovery2130679refs PASS;1450076oldfragmenthashes and589526oldbasebindings PASS; ECO fullmatching+589513append candidates/1449517refs andindependentconsumer COMPLETE; allHOLD.
- T23 nonMTX bounded routing COMPLETE:1322/1387patternkeys,643/675globalkeys;new private index preserves513079sampledrows (466039routed/47040outside),0ambiguous. Report nonmtx-private-report.md; no fullproductionledger/ordinal/default claim. coverage_refresh idle for nextbatch.

## Candidate4 preflight — 2026-11-12T23:52:03Z
Concrete merged candidate:116296units/7911439members; accepteddiff preservesbase93944units/7866671members exactly. T9 bounded21source/raw/ordinal+3savedPDBbindbody checks PASS;147runtimepins. Publication stillproducer-owned: statusnot switchallowlist and records_readable is mixedsemantics. T23 candidate4-count-reconciliation.md proves member-backed70510653355=old54169460684+added16341192671; reported70559681823 is49028468higher, frominheritedunmappedunits(BioLiP607988,CrossDocked48356431,PDBbind64049). Uniformall-unit sum70559907708 isanothermetric. No basekeyloss orrollbackclaim; no globaldefaultreadiness untilproducer correction/clarification. T9nevermutatesmanifest/packet.

## Slot3 active window — 2026-11-13T00:21:14Z
Deskrequestedack; filteredRUNNINGdefault/importops jobs=[]; onlyCSVwatch47node12 RUNNING. Receiver instructed: read/recordevents only, no catalog/L1writes ornewdefault/sharedreaderjobs until deskcloseswindow. T29content COMPLETE:790taxon+589513ECO candidates,1451533disjointGPArefs,allHOLD;go-handoff.json/go-manifest.json/go-run-card.md final. Resume verifiedintake andboundedlivepostcheck afterclosure;no sharedchanges.

## Slot3 window CLOSED / live replay complete — 2026-11-13T00:34:37Z
Actualshareddefault candidate4-complete/manifest51c5766e/reader690c8c0c passed270oldledger+21newsource+3savedbody,0differences. Initialharness mountspelling/commonmodule/structfilename/seed failures preserved andclosed; no sharedfix/preload. Receiver maycreateNEWprivatecatalogs forfreshverifiedevents again; watcher47 remainsactive through02:30Z. Prior publication-status blocker is historical; published aggregate mixedsemantics remain separately documented in count-reconciliation,nottrainingcoverage.

## Active after slot3 — 2026-11-13T00:44:44Z
T30 go-outside-audit-pilot is claimed byleakage_admission: fixed64TrEMBL targets across8shards, outsideexistingfac| audit; reconstructoldrecipe/source lineage beforeanyfullscope estimate/build. Existingpublished60,432,965 outside-audit GOtargets are NOT eligiblecandidatecount. T29finalandT26selectionunchanged. verified_intake continueswatch47 to02:30Z; coverage_refresh idle afterlivepostcheckPASS.

## Storage steering — 2026-11-13T00:50:14Z
USER reports nas3 free316GiB, floor300:NAS3READONLY. NewL3/privatecatalog/data-spill/cache/temp goNAS6 only,retain500GiBfloor; smallcode/evidence inNAS8docs. T31 candidate5-csv-fastq-intake handlesnew47→50event:CSV15/763520+CSV4/4363,FASTQ5/1742295424;watchbaseline50 beingstarted. T30pilot64oldbodyrebuildsPASS,source/GPA gatesnext.

## Current frontier — 2026-11-13T01:05:25Z
T29/T30/T31 content complete. T31 CSV19+FASTQ5 gates PASS, no new items/coverage/admission. T30 adds64 HOLD pilot appends, not a full-scope estimate. T32 MolTextNet consumer gate active, composite51 watcher replaces prior47/50 watchers through02:30Z. T33 exact128-shard GO metadata census and fixed3-sourcepart cost pilot active; no full expansion before measured evidence. All new data/temp/cache/spill NAS6; NAS3 read-only (reported316GiB, floor300). Earlier active-window and watcher statements are historical.

## Current verified intake — 2026-11-13T01:18:14Z
T32 MolTextNet600 actual-source/raw/payload/ordinal/savedbody checks PASS; existing2474586 A items over2474584 records preserved, new5623-row locator overlay onNAS6 old columns equal, no newitems/coverage. T32/results/receiver-summary.json pins the overlay. Composite51 watcher remains active through02:30Z. T33 exact census60432965 potential GOtargets is not eligibility; fixedpilot4662 oldbodyhashes PASS, sources/append gates underway. coverage_refresh runs a separately preregistered deterministic cost sample of metadata extremes, old-body reconstruction only; no fullscope build approved.

## L3 inventory and admission summary — 2026-11-13T01:45:01Z
User-requested [one-page package inventory](L3-asset-summary.md) and [CSV](L3-asset-summary.csv) now summarize saved counts only. Whole-library training admission is not inventoried by these stats; unknown is not zero. T24 scoped ChEBItrain6407/HOLD474152 remains the new16-group gate result. T34 in-progress candidates excluded pending source/append/finalconsumer. All new artifacts/tmpNAS6; NAS3readonly.

## T34 complete — 2026-11-13T02:05:28Z
T34/results/consumer.json PASS:93190 allHOLD C appends,327989 includedGPArefs,107658233UTF8bytes. Full93190oldbindings/bodyhashes,655988typed/raw,327994independentGAF replays and4negativecontrols pass;5budgetomissions retained. PriorT29/T30/T33 candidateID/sourceoverlap0; no newprotein population or trainingadmission. L3-asset-summary.md/CSV updated39rows. This supersedes earlier T34inprogress statements. Composite51 intake watcher continues to02:30; no fullGO expansion authorized.

## Current receiver after priority window — 2026-11-13T02:31:22Z
Slot4 postcheck complete, no content difference; verified_intake retains existing baseline51 composite watcher.02:30 was the priority-project deadline, not user cancellation of continuous intake. Earlier planned02:30 watcher shutdown is superseded: continue within existing authorized lease, report newevents and do not autoextend a lease beyondits maximum. All current51rows accounted; newinputs require verifiedhandoff. [L3 summary](L3-asset-summary.md) and [CSV](L3-asset-summary.csv) contain39rows withT34 finalPASS, trainingadmission unchanged.

## Desk idle-resource audit — 2026-11-13T05:22:27Z
No new verified rows: CSV51, SHA58da2e2589a1cf418fd55b297885a4fde4e944d160eff4b53076164a373f45c3. T32/source600+body/ordinal PASS andslot4 live checks complete; T26 new16 external/near audit complete with6407 scopedtrain/474152HOLD. Remaining admission holds need unresolved inputs/protocol evidence, not a rerun of completed checks. Exactwatcher stopped viaexecutor; local supervision ended. No work currently runnable; no new CPU job launched merely to fill utilization.

## No deadline — 2026-11-13T07:26:13Z
User explicitly cancels old12hour/deadline limits and requests fullspeed understanding CPU/RAM/diskscope. Historical T34 deadline-basedDEFER no longerblocks work; measuredcost, disk anddata gates stillapply. T35 first validates a private batchedoriginal-rowgroup comparator against unchanged sourcebytes andsavedT34proofs. Separate planning covers fullGO checkpoints/locality/peakdisk. New16 admission assessment seeks existingvalidated inputs andprotocol, never relabelingtest as train toincreasecounts. No fullpopulation launch claimed yet.

## Validated acceleration frontier — 2026-11-13T07:43:42Z
T35final raw comparator+savedproof auditPASS655988,code/manifest pinned inT35/results/handoff.json;allT35jobscomplete. T37 owns fixedT34baseline actualbody/provenance parity withoutpersistentduplicatebody; T38 end-to-end new11parts waitsT37PASS. Exactremainingpotentialscope60335049targets/147290482GOslots/6927parts, noteligibility. Newplan caps320GiB retained+64GiBactive+32GiBretry andoperatingreserve700; nofull128bucketlaunch yet. T36PQAall10foldprotocolPASS changesadmission0; exactEnsembl97publicreference download ongoing/networklimited, checksum andcoordinatecontract gates beforeextraction.

## Streaming/batching pilot frontier — 2026-11-13T08:10:07.552276+00:00
T37 full93,190body parity PASS. T38 new112,613target build completed with737,664typed/raw comparisons,368,825includedGPArefs/7budget omissions; independent every-state ledger and finalconsumer still pending, not a committed asset or admission. Build70.488s/6,894.869childCPU (97.82average busycores),parent3.75GiB/worker3.14GiB; payload reads dominate95.28% taskCPU. Firstbucket104 prereg fixes provisional512,423targets/1,173,287GOslots/53parts; launch depends on T38 finalPASS, exact processed-target anti-join and fresh resources. No old deadline applies; NAS6 output only,700GiB operatingreserve,all data gates unchanged.

## T38 committed — 2026-11-13T08:13:51.897215+00:00
Final consumer and atomic wave-pass PASS:112613 processedtargets/candidates,368832GOslots,368825includedGPArefs,7budgetomissions,121281449appendbytes,allHOLD/admission0. Every ledger disposition independently checked; original fullbody/currentbinding/737664typed-raw/368832GAF replays and negative controls PASS. PriorID/source overlaps0. Manifest40ca1093b70b23425339f658de34029a67161f6cc23c5a7e40f59e1f52becea3 verified; exact next sourceunion2159182. Summary now40rows. Firstbucket104 authorized under prereg, exact COMPLETE processed-target anti-join and freshresources beforelaunch; no full128bucket launch yet. Failedconsumer publication binding attempt retained; namedparameter retry passed, no contentdifference.

## BioLiP/PDBbind authorized admission — 2026-11-13T16:19:35.869100+00:00
[T40](../../archive/experiments/maps/T9-item-card/tickets/40-structure-candidate-admission/report.md) policy release applies to512082BioLiP candidates/157597PDBbind append segments. Consumer+supplement PASS: actual training admission502445/155997, remainingHOLD9637/1600 under originalsplit/protection or unresolvedparent rules; old invalid19BioLiP and1160held-base PDBbind source rows remain excluded. All669679selection joins/protection replays0diff;252BioLiPbody/200PDBfacet/84raw samples PASS. Root verified admission-pass chain to manifest14479e3f1deaebea6cfccbaeab0a2670be7ef07f6fbc8e62c6baa6d38d546321 and both consumer/supplement. NAS6 selection full/ only, join package+item_id+content/base/append SHA then filter training_admitted=true AND effective_split=train. External review NOT_REVIEWED; userpolicy authorization is not external leak-clearance. Original manifests/rawHOLD/data remain immutable; no delete/commit. L3summary/CSV updated41rows; PDBbind appends are not new baseentities.

## Relax-admission revision complete — 2026-11-13T18:37:33.860520+00:00
用户明确新政策由[T41](../../archive/experiments/maps/T9-item-card/tickets/41-relax-admission/report.md)执行：仅source明确heldout split、registered benchmark同表示exacthash、禁止内部研究标签三门。NAS6 `t9-41-relax-admission-20261113-r1/PASS.json`绑定根manifest d5b05f2ee1fbd5e5b0ee8cec19810d8f329266c59b3b9ae14a64f7e5294120b5。25类默认视图选择行664849→2236016，释放1589227、撤回18060，净增1571167；不是全库去重实体数。T24 defaultfold0准入272389（Chebi26347/promoter27097/PQA1661/Matbench217284），GO7批1313255，BioLiP492775/PDBbind157597。BioLiP的18,060旧准入因新的registered heldout exacthash撤回；域审计无误挡。ChEBI旧26601HOLD释放19940，已含T24总数，不重复相加。Matbench其他fold只作替换视图，不能并集。所有25类各≥30真实样本、共1227；T24保存2520869行及65task-fold全检查，原source/body/label回放480559零差异。根receipt/pins与L3汇总25类计数root复核PASS。旧数据/R6/catalog不改，无删除/commit/push；所有本次作业terminal，旧失败保留。

## T42完成与新来源接收 — 2026-11-13T19:22:36.057831+00:00
[T42报告](../../archive/experiments/maps/T9-item-card/tickets/42-heldout-registry-expansion/report.md)：NAS6 t9-42-heldout-registry-20261113-r1/PASS.json，根manifest SHA22b6996077d0978426647c3f12eccc9c41af4dfeb854f8235fd87b75c56f0ed6。25类默认准入2236016→2225708，撤回10308（BioLiP10218/ChEBI90），释放0。162端点2496831typedhash记录，core51中4完整/40部分/7blocked；全部93来源组有结果或缺口。不把别名/fold/字段当独立实体相加。1510默认决定真实样本、全部保存消费者及域审计PASS，旧登记/items/L1/L2/冻结发布不改。消费T24 t42_admission、GO training_admitted、结构t42_training_admitted；Matbench替代fold不可并集。
[T43](../../archive/experiments/maps/T9-item-card/tickets/43-new-source-intake/ticket.md)现运行：T24-05交来50配方行，其中9行有可核验输入（非payloadPASS）；启动子/剪接、蛋白、反应三路新NAS6条目构建。T2仍51行已处理，不重复构建。

## T43完成；T44新8来源 — 2026-11-13T19:40:58.021527+00:00
[T43报告](../../archive/experiments/maps/T9-item-card/tickets/43-new-source-intake/report.md)新NAS6 t9-43-new-source-items-20261113-r1/PASS.json，根SHAb8e669cf0cd9d936b52b52408ac518d55de42f58fe784751801d518f58d2440b；133496候选正文/视图、123443准入，a3057/b6996/c0，81159567逻辑UTF8bytes。17来源/分子明细与50行处置完成，全部消费者PASS。Promoter27097必须替换旧坐标视图，NT30000源行只有29858不同序列/正文；蛋白EC/GO等跨包重叠明确，不能直接加作全库新增实体。原始来源直接绑定，本批不声称L1覆盖增长。
[T44](../../archive/experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/ticket.md)接收T2新8行（51→59，SHA3140ec48653d67f3a3fdbb4eaf1fb0f6898b6c4beade82c2027f5c47ce8428a3）：NT/PQA-A、DeepSol/SIFTS/UniProtIDmapping、Rhea/ChEBIontology/source885tail三路。NTacceptor仅增加L1provenance，不重复T43正文。大桥数据先字段/锚点与计时sample，不猜连接；NAS6 reserve700、长作业watchdog。

## T44完成；T45参考序列分片 — 2026-11-13T20:14:38.391057+00:00
[T44报告](../../archive/experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md)：NAS6 t9-44-verified-eight-source-items-20261113-r1/PASS.json，根SHAe1ff60bc256f97f9c929aa2079256db49925639be04b0c00ecc6dc324f07fd93；912270候选正文/C追加、899702准入，a0/b12568/c0；920923826逻辑UTF8bytes。30000旧NT定位补充和154222205查找记录不作新正文；SIFTS不是新PDB实体，GO只补59缺卡。全部消费者及根pins复核PASS。L3汇总61行；旧revision不改。T2第60行Ensembl97交T45，先核原始参考/54640分片及593序列一致性，不声称全基因组唯一性或benchmark窗口隔离。

## T45完成；当前交接已处理 — 2026-11-13T20:27:18.782788+00:00
[T45报告](../../archive/experiments/maps/T9-item-card/tickets/45-ensembl-reference-fragments/report.md)：NAS6 t9-45-ensembl-fragments-20261113-r1/PASS.json，根SHAa2933a94184941b9d897a0cd6fefc24c5c5fa3b1e08523b6b1345d32de49ec22；54640原生分片准入，a/b/c0，51105全N、3535含非N、3910不同正文hash。56917651860逻辑字节主要填充，非科学信息/token增量。593源序列与T2完整源SHA相等；全保存消费者、71真实样本、36131promoter拼接/strand定位PASS，旧27097正文/准入与9034heldout参考不改。精确整段门不证明benchmark子窗口隔离。64workers全量122.137s、49.755忙核、447.37分片/s；4jobsCOMPLETE/currentjobs[]。L3汇总62行。T2仍60行SHA278b73dd986504dde95ca0b3f3e5caf13b2c8897377916fb42a71c3a4db2c829；T24仍50行原SHA，当前无新交付，不租闲置watcher。

## T46约10B两类3D已交H — 2026-11-15T18:53:52.179811+00:00
[报告](../../archive/experiments/maps/T9-item-card/tickets/46-balanced-100b-3d-plan/report.md)：9980737153含EOS输入tokens，text8750024842/molecule1043372466/protein187339845；新结构监督181209505。8180数据文件＋3metadata H全SHA通过，FINAL_H_DELIVERY=/nas/nas6/users/wzc/datasets/training-items-v1/t9-46-10b-3d-20261115-r2-h01-delivery/FINAL_H_DELIVERY.json；H统一manifest /mnt/h100t-30t/users/wzc/t9-46/release-r2-20261115/manifest.json SHA72a00dec0a171e8e2e864844e795535988c894ced3c99c164c19997424b32197。18:50Z完成，早于21:30Z。蛋白407160样本max2048；r1超长230整体容量排除新r2，不截断/不撤来源准入。旧Qwen预计算IDs、EOS248044，不H重分词；实际H freshpipeline不同已单列。文本原有70文件复用，分子新1723/蛋白新6387。独立源重生成/消费者/实际collator/边界与硬排除负控均PASS，metadata组合两次独立生成相等。H执行经TRAIN审、DESK桥代跑；bus921/922已交TRAIN/T17。实际mixed loader/gate3未由T9宣告。100B提案已更新实测量但未构造；无删除/commit/push；所有本地与传输作业已终态，无闲置租约。
