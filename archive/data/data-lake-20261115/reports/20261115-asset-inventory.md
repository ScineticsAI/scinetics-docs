# 数据湖资产盘点记录

保存日期：2026-11-15 UTC。以下保留来源总表、分模态盘点和各层入口在本次档案整理前的正文；保存日期不替代各来源的观察时间。本记录未重新查询生产目录或重算统计，保留原有失败、未知项与核验边界。

当前阅读入口：[数据资产档案](../../../../data_lake/README.md)。来源位置与字节、历史 L2 统计、删除约束和工作交接仅在其原声明范围内有效。


<a id="source-inventory"></a>

原页面：`data_lake/01-source-records/datasets.md`。


## L1 数据集清单

> 快照：L1-storage-base.md、L1-name-map.csv、逐目录 JSON；2026-11-15 UTC。

原件指底座表的保留来源/历史来源，并非一律为最初下载压缩包。字节是既有盘点值，不是当前占用；已删不改写历史字节。多目录只列一个明确目录及其范围，完整候选见展开。未登记的 L1 位置记未核。

路径只在 H100 本机用 os.path.exists 核对；存在不证明内容完整。聚合来源可能重叠，行字节合计不是去重容量。

| 数据集 | 类别 | 原件位置 | L1 位置 | 原件字节 | L1 字节 | 可否删原件 |
|---|---|---|---|---|---|---|
| <a id="HuggingFaceH4--no_robots"></a>`HuggingFaceH4--no_robots` | 已转换 | H100：`/nas/nas3/users/wzc/datasets/retention-v1/20261107/HuggingFaceH4--no_robots/e6f9a4ac5c37faeb744ba9ecf0473184d7f8105b/l1/a07dc2775e2289e2` | H100：`/nas/nas3/users/wzc/datasets/l1-v3-general/HuggingFaceH4--no_robots/l1/e6f9a4ac5c37faeb744ba9ecf0473184d7f8105b-v3/input-8eae04fa182de7e4` | 6306475 | 6173402 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="SWE-bench--SWE-smith-py"></a>`SWE-bench--SWE-smith-py` | 已转换 | H100：`/nas/nas3/users/wzc/datasets/retention-v1/20261107/SWE-bench--SWE-smith-py/77cab9055d42ab4a5c25c89a8f937096db13558e/l1` | H100：`/nas/nas3/users/wzc/datasets/l1-v3-general/SWE-bench--SWE-smith-py/l1/77cab9055d42ab4a5c25c89a8f937096db13558e-v3` | 77855448 | 153245917 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="SWE-bench--SWE-smith-trajectories"></a>`SWE-bench--SWE-smith-trajectories` | 已转换 | H100：`/nas/nas3/users/wzc/datasets/retention-v1/20261107/SWE-bench--SWE-smith-trajectories/08e109b4a59eaeebf80e4675cd125d42e7ac99a4/l1` | H100：`/nas/nas3/users/wzc/datasets/l1-v3-general/SWE-bench--SWE-smith-trajectories/l1/08e109b4a59eaeebf80e4675cd125d42e7ac99a4-v3` | 441395470 | 456077431 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="allenai--Dolci-Instruct-SFT"></a>`allenai--Dolci-Instruct-SFT` | 已转换 | H100：`/nas/nas3/users/wzc/datasets/retention-v1/20261107/allenai--Dolci-Instruct-SFT/bd3c8f3a9b2cc5a9682e44b96ddd0bb2ff027221/l1` | H100：`/nas/nas3/users/wzc/datasets/l1-v3-general/allenai--Dolci-Instruct-SFT/l1/bd3c8f3a9b2cc5a9682e44b96ddd0bb2ff027221-v3` | 1731243472 | 1707344520 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="allenai--tulu-3-sft-mixture"></a>`allenai--tulu-3-sft-mixture` | 已转换 | H100：`/nas/nas3/users/wzc/datasets/retention-v1/20261107/allenai--tulu-3-sft-mixture/b14afda60f1bbebe55d5d2fa1e4df5042f97f8be/l1` | H100：`/nas/nas3/users/wzc/datasets/l1-v3-general/allenai--tulu-3-sft-mixture/l1/b14afda60f1bbebe55d5d2fa1e4df5042f97f8be-v3` | 810831428 | 801445138 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="bern2"></a>`bern2` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/bern2/l1` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f3/bern2` | 41344665220 | 630164600 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="bindingdb"></a>`bindingdb` | 已转换 | H100：`/nas/nas5/users/wzc/datasets/bindingdb/l1/20261102-schema-v2-scale-slim-v1/input-dd2f84a99f8e94f5b248` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f1/bindingdb` | 530118972 | 426150176 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="biolip3"></a>`biolip3` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/biolip3/l1` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f4/biolip3` | 208765777 | 51161917 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="biorxiv-abstracts-api-partial"></a>`biorxiv-abstracts-api-partial` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/biorxiv-abstracts-api-partial/l1/20261103-private-increment` | H100：`/nas/nas3/users/wzc/datasets/_pilot-docblock-t2/batch1/biorxiv-abstracts-api-partial/l1/pilot-v3/input-pack-all` | 591918726 | 387215801 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="biorxiv-europe-pmc"></a>`biorxiv-europe-pmc` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/biorxiv-europe-pmc/l1/20261102-targeted` | H100：`/nas/nas3/users/wzc/datasets/_pilot-docblock-t2/batch1/biorxiv-europe-pmc/l1/pilot-v3/input-pack-all` | 513496638 | 357533028 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="biorxiv-europepmc-benchmark-probe"></a>`biorxiv-europepmc-benchmark-probe` | 已转换 | H100：`/nas/nas8/users/wzc/audits/l1-text-adapt-20261103/private-output/biorxiv-europepmc-benchmark-probe` | H100：`/nas/nas3/users/wzc/datasets/_pilot-docblock-t2/batch1/biorxiv-europepmc-benchmark-probe/l1/pilot-v3/input-pack-all` | 15889969 | 10615674 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="chebi20"></a>`chebi20` | 已转换 | 未核 | H100：`/nas/nas6/users/wzc/datasets/chebi20/l1/20261112-t14` | 未核 | 2443021 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="crossdocked2020-v1-3"></a>`crossdocked2020-v1-3` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/crossdocked2020-v1-3/l1` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f4/crossdocked2020-v1-3` | 88496273783 | 32302269287 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="crossdocked2020-v1-3--ppiref"></a>`crossdocked2020-v1-3--ppiref` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/crossdocked2020-v1-3--ppiref/l1` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f4/crossdocked2020-v1-3--ppiref` | 373414968 | 153797077 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="finefineweb"></a>`finefineweb` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/finefineweb/l1/20261101/input-b01ce00dc33763ca/members/7aaf25678d439284ff26` | H100：`/nas/nas5/users/wzc/datasets/_pilot-docblock-t2/finefineweb/finefineweb/l1/pilot-v3` | 20575929 | 908007871626 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="fineweb-edu-sample-10bt"></a>`fineweb-edu-sample-10bt` | 已转换 | H100：`/nas/nas5/users/wzc/datasets/fineweb-edu-sample-10bt/l1/20261101` | H100：`/nas/nas3/users/wzc/datasets/l1-v3-general/fineweb-edu-sample-10bt/l1/20261101-v3` | 16631208766 | 16291049114 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="genomicbenchmarks_human_nontata_promoters_v0"></a>`genomicbenchmarks_human_nontata_promoters_v0` | 已转换 | 未核 | H100：`/nas/nas6/users/wzc/datasets/genomicbenchmarks_human_nontata_promoters_v0/l1/20261112-t14` | 未核 | 914367 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="google-research-datasets--mbpp"></a>`google-research-datasets--mbpp` | 已转换 | H100：`/nas/nas3/users/wzc/datasets/retention-v1/20261107/google-research-datasets--mbpp/4bb6404fdc6cacfda99d4ac4205087b89d32030c/l1` | H100：`/nas/nas3/users/wzc/datasets/l1-v3-general/google-research-datasets--mbpp/l1/4bb6404fdc6cacfda99d4ac4205087b89d32030c-v3` | 119221 | 125993 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="jglaser-binding-affinity"></a>`jglaser-binding-affinity` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/jglaser-binding-affinity/l1/20261101/input-8240136a1342cb65` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f1/jglaser-binding-affinity` | 90179024 | 118276588 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="lbdd"></a>`lbdd` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/lbdd/l1/20261103-molecule-charges` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f3/lbdd` | 2529455312 | 772726652 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="matbench_dielectric"></a>`matbench_dielectric` | 已转换 | 未核 | H100：`/nas/nas6/users/wzc/datasets/matbench_dielectric/l1/20261112-t14` | 未核 | 6954561 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="matbench_expt_gap"></a>`matbench_expt_gap` | 已转换 | 未核 | H100：`/nas/nas6/users/wzc/datasets/matbench_expt_gap/l1/20261112-t14` | 未核 | 70474 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="matbench_expt_is_metal"></a>`matbench_expt_is_metal` | 已转换 | 未核 | H100：`/nas/nas6/users/wzc/datasets/matbench_expt_is_metal/l1/20261112-t14` | 未核 | 64139 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="matbench_glass"></a>`matbench_glass` | 已转换 | 未核 | H100：`/nas/nas6/users/wzc/datasets/matbench_glass/l1/20261112-t14` | 未核 | 71406 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="matbench_jdft2d"></a>`matbench_jdft2d` | 已转换 | 未核 | H100：`/nas/nas6/users/wzc/datasets/matbench_jdft2d/l1/20261112-t14` | 未核 | 521660 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="matbench_log_gvrh"></a>`matbench_log_gvrh` | 已转换 | 未核 | H100：`/nas/nas6/users/wzc/datasets/matbench_log_gvrh/l1/20261112-t14` | 未核 | 7857423 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="matbench_log_kvrh"></a>`matbench_log_kvrh` | 已转换 | 未核 | H100：`/nas/nas6/users/wzc/datasets/matbench_log_kvrh/l1/20261112-t14` | 未核 | 7871531 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="matbench_mp_e_form"></a>`matbench_mp_e_form` | 已转换 | 未核 | H100：`/nas/nas6/users/wzc/datasets/matbench_mp_e_form/l1/20261112-t14` | 未核 | 323936694 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="matbench_mp_gap"></a>`matbench_mp_gap` | 已转换 | 未核 | H100：`/nas/nas6/users/wzc/datasets/matbench_mp_gap/l1/20261112-t14` | 未核 | 266445854 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="matbench_mp_is_metal"></a>`matbench_mp_is_metal` | 已转换 | 未核 | H100：`/nas/nas6/users/wzc/datasets/matbench_mp_is_metal/l1/20261112-t14` | 未核 | 265708154 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="matbench_perovskites"></a>`matbench_perovskites` | 已转换 | 未核 | H100：`/nas/nas6/users/wzc/datasets/matbench_perovskites/l1/20261112-t14` | 未核 | 7910912 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="matbench_phonons"></a>`matbench_phonons` | 已转换 | 未核 | H100：`/nas/nas6/users/wzc/datasets/matbench_phonons/l1/20261112-t14` | 未核 | 881702 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="matbench_steels"></a>`matbench_steels` | 已转换 | 未核 | H100：`/nas/nas6/users/wzc/datasets/matbench_steels/l1/20261112-t14` | 未核 | 25262 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="moltextnet"></a>`moltextnet` | 已转换 | H100：`/nas/nas5/users/wzc/datasets/moltextnet/l1/v1/input-913d9bccdf014544` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f4/moltextnet/moltextnet-input-913d9bccdf014544` | 1595541178 | 1052918417 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="nas4-supplemental"></a>`nas4-supplemental` | 原生保留 | 未核 | 未核 | 未核 | 未核 | 不可删：本身是 L1，保留原件。 |
| <a id="nvidia--Nemotron-Agentic-v1"></a>`nvidia--Nemotron-Agentic-v1` | 已转换 | H100：`/nas/nas3/users/wzc/datasets/retention-v1/20261107/nvidia--Nemotron-Agentic-v1/650d590978ca35c8f1ecea2faf136e5fac421b62/l1` | H100：`/nas/nas3/users/wzc/datasets/l1-v3-general/nvidia--Nemotron-Agentic-v1/l1/650d590978ca35c8f1ecea2faf136e5fac421b62-v3` | 1230342969 | 1251755648 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="open-alphaseq"></a>`open-alphaseq` | 原生保留 | H100：`/nas/nas2/users/wzc/datasets/open-alphaseq/l1/20261101` | H100：`/nas/nas2/users/wzc/datasets/open-alphaseq/l1/20261101` | 83068585 | 83068585 | 不可删：本身是 L1，保留原件。 |
| <a id="open-r1--OpenR1-Math-220k"></a>`open-r1--OpenR1-Math-220k` | 已转换 | H100：`/nas/nas3/users/wzc/datasets/retention-v1/20261107/open-r1--OpenR1-Math-220k/e4e141ec9dea9f8326f4d347be56105859b2bd68/l1/survey-c3851fffe89675e6` | H100：`/nas/nas3/users/wzc/datasets/l1-v3-general/open-r1--OpenR1-Math-220k/l1/e4e141ec9dea9f8326f4d347be56105859b2bd68-v3/input-2c8605b6c8d2c42d` | 182891 | 190314 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="open-thoughts--OpenThoughts-Agent-RL-5K"></a>`open-thoughts--OpenThoughts-Agent-RL-5K` | 已转换 | H100：`/nas/nas3/users/wzc/datasets/retention-v1/20261107/open-thoughts--OpenThoughts-Agent-RL-5K/409012538183a68a19c5432f88ba0791a824c657/l1/survey-98c4da1c8062637b` | H100：`/nas/nas3/users/wzc/datasets/l1-v3-general/open-thoughts--OpenThoughts-Agent-RL-5K/l1/409012538183a68a19c5432f88ba0791a824c657-v3/input-b064af82fb98ff6f` | 12033 | 17523 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="open-thoughts--OpenThoughts-Agent-SFT-100K"></a>`open-thoughts--OpenThoughts-Agent-SFT-100K` | 已转换 | H100：`/nas/nas3/users/wzc/datasets/retention-v1/20261107/open-thoughts--OpenThoughts-Agent-SFT-100K/45fb28fcc38d352133cb28a1c8a43a2f14fea97b/l1/survey-1775697b1c393ad2` | H100：`/nas/nas3/users/wzc/datasets/l1-v3-general/open-thoughts--OpenThoughts-Agent-SFT-100K/l1/45fb28fcc38d352133cb28a1c8a43a2f14fea97b-v3/input-1faf08cbd132e6bd` | 175114 | 182594 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="open-thoughts--OpenThoughts-Agent-SFT-ColdStartForRL-10K"></a>`open-thoughts--OpenThoughts-Agent-SFT-ColdStartForRL-10K` | 已转换 | H100：`/nas/nas3/users/wzc/datasets/retention-v1/20261107/open-thoughts--OpenThoughts-Agent-SFT-ColdStartForRL-10K/261a70c35c0b16327c01a745ab65cc5651fb00d9/l1/survey-ba224fbf1ab801fa` | H100：`/nas/nas3/users/wzc/datasets/l1-v3-general/open-thoughts--OpenThoughts-Agent-SFT-ColdStartForRL-10K/l1/261a70c35c0b16327c01a745ab65cc5651fb00d9-v3/input-5e719c4de7018a9f` | 196366 | 203835 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="open-thoughts--OpenThoughts3-1.2M"></a>`open-thoughts--OpenThoughts3-1.2M` | 已转换 | H100：`/nas/nas3/users/wzc/datasets/retention-v1/20261107/open-thoughts--OpenThoughts3-1.2M/61bcf9d4eb38b30295efc2021227a63cc5bb34c8/l1/survey-4bcf560c7dc42072` | H100：`/nas/nas3/users/wzc/datasets/l1-v3-general/open-thoughts--OpenThoughts3-1.2M/l1/61bcf9d4eb38b30295efc2021227a63cc5bb34c8-v3/input-9c23dc8a5aff8c02` | 2732884 | 2768013 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="openai--grade-school-math"></a>`openai--grade-school-math` | 已转换 | H100：`/nas/nas3/users/wzc/datasets/retention-v1/20261107/openai--grade-school-math/3101c7d5072418e28b9008a6636bde82a006892c/l1/dd6af178f8256d01` | H100：`/nas/nas3/users/wzc/datasets/l1-v3-general/openai--grade-school-math/l1/3101c7d5072418e28b9008a6636bde82a006892c-v3/input-7a55c794554b65b1` | 1643448 | 1341035 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="pcqm4mv2"></a>`pcqm4mv2` | 已转换 | 未核 | H100：`/nas/nas5/users/wzc/datasets/pcqm4mv2/l1/20261102-schema-v2-scale-v3/input-b99cf19974229d8d6cce/members/f9a5cda936297aad567b` | 未核 | 1033774001 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="pdbbind"></a>`pdbbind` | 已转换 | H100：`/nas/nas3/users/wzc/datasets/pdbbind/l1/20261102-index` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f4/pdbbind` | 13385028 | 3707034 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="pes2o-v3"></a>`pes2o-v3` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/pes2o-v3/l1/20261102-schema-v2-scale` | H100：`/nas/nas3/users/wzc/datasets/_pilot-docblock-t2/pes2o/pes2o-v3/l1/pilot-v3` | 1670856639 | 120850334601 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="pmc-common-pile"></a>`pmc-common-pile` | 已转换 | 未核 | H100：`/nas/nas3/users/wzc/datasets/_pilot-docblock-t2/text3/pmc-common-pile/l1/pilot-v3` | 未核 | 43561909804 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="pmc-oa-xml-txt-partial"></a>`pmc-oa-xml-txt-partial` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/pmc-oa-xml-txt-partial/l1` | H100：`/nas/nas3/users/wzc/datasets/_pilot-docblock-t2/batch1/pmc-oa-xml-txt-partial/l1/pilot-v3` | 2956170849 | 1463241130 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="ppiref"></a>`ppiref` | 已转换 | 未核 | H100：`/nas/nas2/users/wzc/datasets/ppiref/l1` | 未核 | 12854597229 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="protein-epistasis"></a>`protein-epistasis` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/protein-epistasis/l1/20261103-import-closure` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f3/protein-epistasis` | 1975439037 | 1014256762 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="proteina-training-index"></a>`proteina-training-index` | 已转换 | H100：`/nas/nas5/users/wzc/datasets/proteina-training-index/l1/20261102-schema-v2-scale/input-eed23075a2fae968b0fa/members` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f1/proteina-training-index` | 3962816295 | 1741704327 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="pubchem-2d-sdf"></a>`pubchem-2d-sdf` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/pubchem-2d-sdf/l1/20261103-source-events/input-9739101a559f735c0041` | H100：`/nas/nas2/users/wzc/datasets/pubchem-2d-sdf/l1` | 308043 | 1592607138 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="pubchem-3d"></a>`pubchem-3d` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/pubchem-3d/l1/20261103-source-events/input-13a03d2b6baaec8ffd2b` | H100：`/nas/nas2/users/wzc/datasets/pubchem-3d/l1/20261101-v3` | 5472508 | 48733940571 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="pubchem-cid"></a>`pubchem-cid` | 已转换 | H100：`/nas/nas5/users/wzc/datasets/pubchem-cid/l1/20261102-schema-v2-scale-slim-v1` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f1/pubchem-cid` | 13765380966 | 5618999232 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="pubchem-description-text"></a>`pubchem-description-text` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/pubchem-description-text/l1/20261102-targeted` | H100：`/nas/nas3/users/wzc/datasets/_pilot-docblock-t2/batch1/pubchem-description-text/l1/pilot-v3/input-pack-all` | 79326532 | 65458003 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="pubchem-monthly-sdf"></a>`pubchem-monthly-sdf` | 已转换 | 未核 | H100：`/nas/nas2/users/wzc/datasets/pubchem-monthly-sdf/l1/20261101-v3/input-1e1ce6d588d109ce/packed/cd135b9aa66a8152de0b` | 未核 | 2228678 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="pubchemqc-jcim2017-b3lyp"></a>`pubchemqc-jcim2017-b3lyp` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/pubchemqc-jcim2017-b3lyp/l1/20261103-source-evidence` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f3/pubchemqc-jcim2017-b3lyp` | 154053 | 未核 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="pubmed"></a>`pubmed` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/pubmed/l1/20261101` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f4/pubmed` | 14856724189 | 12273765082 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="pubmedqa_pqal"></a>`pubmedqa_pqal` | 已转换 | 未核 | H100：`/nas/nas6/users/wzc/datasets/pubmedqa_pqal/l1/20261112-t14` | 未核 | 1699046 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="rna-ensembles"></a>`rna-ensembles` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/rna-ensembles/l1/20261103-import-closure` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f3/rna-ensembles` | 1008802762 | 233971548 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="source-0975d15c28a0"></a>`source-0975d15c28a0` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/source-0975d15c28a0/l1` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f1/source-0975d15c28a0` | 7532106026 | 5654254835 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="source-10e11a844d41"></a>`source-10e11a844d41` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/source-10e11a844d41/l1/20261102-mitab-slim-v1/input-eea05802691766028319/members/f94b15c019f161593d67` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f1/source-10e11a844d41` | 138456535 | 112823826 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="source-1b5a15586ce7"></a>`source-1b5a15586ce7` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/source-1b5a15586ce7/l1` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f1/source-1b5a15586ce7` | 20799125773 | 13541876052 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="source-1fd0ec1af2eb"></a>`source-1fd0ec1af2eb` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/source-1fd0ec1af2eb/l1/20261103-intact-slim-v1` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f1/source-1fd0ec1af2eb` | 1249151940 | 1215600020 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="source-2057c99a8d47"></a>`source-2057c99a8d47` | 原生保留 | H100：`/nas/nas5/users/wzc/datasets/source-2057c99a8d47/l1/20261101` | H100：`/nas/nas5/users/wzc/datasets/source-2057c99a8d47/l1/20261101` | 4019188704 | 4019188704 | 不可删：本身是 L1，保留原件。 |
| <a id="source-3361f6950cf1"></a>`source-3361f6950cf1` | 原生保留 | H100：`/nas/nas2/users/wzc/datasets/source-3361f6950cf1/l1/20261101` | H100：`/nas/nas2/users/wzc/datasets/source-3361f6950cf1/l1/20261101` | 24760131210 | 24760131210 | 不可删：本身是 L1，保留原件。 |
| <a id="source-42887feb0c12"></a>`source-42887feb0c12` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/source-42887feb0c12/l1` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f1/source-42887feb0c12` | 85600524 | 57790526 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="source-541cbb704438"></a>`source-541cbb704438` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/source-541cbb704438/l1` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f1/source-541cbb704438` | 17825433781 | 8881590659 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="source-545bc49813eb"></a>`source-545bc49813eb` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/source-545bc49813eb/l1` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f1/source-545bc49813eb` | 44740614180 | 未核 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="source-88504af8f2ce"></a>`source-88504af8f2ce` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/source-88504af8f2ce/l1` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f1/source-88504af8f2ce` | 30163569 | 655598 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="source-995e05b92c35"></a>`source-995e05b92c35` | 原生保留 | H100：`/nas/nas2/users/wzc/datasets/spice-2.0.1/l1/20261103-native` | H100：`/nas/nas2/users/wzc/datasets/spice-2.0.1/l1/20261103-native` | 34134531811 | 34134531811 | 不可删：本身是 L1，保留原件。 |
| <a id="source-ccf889fe6089"></a>`source-ccf889fe6089` | 原生保留 | H100：`/nas/nas5/users/wzc/datasets/source-ccf889fe6089/l1/20261101/input-fecc91a335117170` | H100：`/nas/nas5/users/wzc/datasets/source-ccf889fe6089/l1/20261101/input-fecc91a335117170` | 1076647531 | 1076647531 | 不可删：本身是 L1，保留原件。 |
| <a id="source-d5915ab673d7"></a>`source-d5915ab673d7` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/source-d5915ab673d7/l1/20261103-native` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f3/source-d5915ab673d7` | 1423715812 | 479351078 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="stitch"></a>`stitch` | 已转换 | H100：`/nas/nas3/users/wzc/datasets/stitch/l1/20261103-links-sharded-slim-v1` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f1/stitch` | 83309296683 | 22636929375 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="uniprot-swiss-prot"></a>`uniprot-swiss-prot` | 已转换 | 未核 | H100：`/nas/nas5/users/wzc/datasets/uniprot-swiss-prot/l1/20261101-v3/input-6e3bca6ea9b6f35d` | 未核 | 505071636 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="uniprot-trembl"></a>`uniprot-trembl` | 已转换 | 未核 | H100：`/nas/nas2/users/wzc/datasets/uniprot-trembl/l1/20261101-v3/input-d6e24485f23b2109/members/3e388d6e5f73ace76d44` | 未核 | 1342483 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="uniref50"></a>`uniref50` | 已转换 | 未核 | H100：`/nas/nas5/users/wzc/datasets/uniref50/l1/20261101-v3/input-b2e3371407c99baa` | 未核 | 8593790966 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="uspto-rxn-interleaved"></a>`uspto-rxn-interleaved` | 未登记 | H100：`/nas/nas5/users/wzc/datasets/uspto-rxn-interleaved/l1/20261101` | 未核 | 404946933 | 未核 | 不可删：尚未登记，保留来源。 |
| <a id="w1-nonprotein"></a>`w1-nonprotein` | 原生保留 | H100：`/nas/nas2/users/wzc/datasets` | H100：`/nas/nas2/users/wzc/datasets` | 78351187491 | 78351187491 | 不可删：本身是 L1，保留原件。 |
| <a id="wwpdb-mmcif"></a>`wwpdb-mmcif` | 已转换 | 未核 | H100：`/nas/nas2/users/wzc/datasets/wwpdb-mmcif/l1/20261101-v3` | 未核 | 43773926799 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="zinc20-2d"></a>`zinc20-2d` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/zinc20-2d/l1/20261102-schema-v2-scale-slim-v1` | H100：`/nas/nas6/users/wzc/datasets/l1-v3/f3/zinc20-2d` | 9003271334 | 92992020122 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="zinc20-3d"></a>`zinc20-3d` | 已转换 | H100：`/nas/nas2/users/wzc/datasets/zinc20-3d/l1/20261103-source-events/input-61731f55ad6b3d50a406` | H100：`/nas/nas2/users/wzc/datasets/zinc20-3d/l1/20261101-v3` | 16006 | 49986509469 | 未核：verify-then-delete，仅已被替代部分；本行未获删除放行。 |
| <a id="deepsol_original"></a>`deepsol_original` | 未登记 | 未核 | 未核 | 未核 | 未核 | 不可删：尚未登记，保留来源。 |
| <a id="nt_revised_splice"></a>`nt_revised_splice` | 未登记 | 未核 | 未核 | 未核 | 未核 | 不可删：尚未登记，保留来源。 |
| <a id="pubmedqa_pqaa"></a>`pubmedqa_pqaa` | 未登记 | 未核 | 未核 | 未核 | 未核 | 不可删：尚未登记，保留来源。 |
| <a id="rhea_reactions_20261113"></a>`rhea_reactions_20261113` | 未登记 | 未核 | 未核 | 未核 | 未核 | 不可删：尚未登记，保留来源。 |
| <a id="chebi_ontology_257"></a>`chebi_ontology_257` | 未登记 | 未核 | 未核 | 未核 | 未核 | 不可删：尚未登记，保留来源。 |
| <a id="sifts_chain_uniprot_20261108"></a>`sifts_chain_uniprot_20261108` | 未登记 | 未核 | 未核 | 未核 | 未核 | 不可删：尚未登记，保留来源。 |
| <a id="uniprot_idmapping_20261113"></a>`uniprot_idmapping_20261113` | 未登记 | 未核 | 未核 | 未核 | 未核 | 不可删：尚未登记，保留来源。 |
| <a id="ensembl_grch38_release97_sharded"></a>`ensembl_grch38_release97_sharded` | 未登记 | 未核 | 未核 | 未核 | 未核 | 不可删：尚未登记，保留来源。 |
| <a id="afdb50-v3-cluster-mapping"></a>`afdb50-v3-cluster-mapping` | 未登记 | H100：`/nas/nas3/jiaxianyan/RSI-BioMatrix-dedup-v1/afdb-cluster-reuse-v1/raw/` | 未核 | 未核 | 未核 | 不可删：未入 L1，保留来源。 |
| <a id="alphafold-swiss-prot-cif-v4"></a>`alphafold-swiss-prot-cif-v4` | 未登记 | H100：`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/afdb-common/swissprot_cif_v4` | 未核 | 未核 | 未核 | 不可删：未入 L1，保留来源。 |
| <a id="foldcomp-afdb-v4-d21m"></a>`foldcomp-afdb-v4-d21m` | 未登记 | H100：`/nas/nas7/lsz/external/foldcomp-afdb-v4-d21m-missing` | 未核 | 未核 | 未核 | 不可删：未入 L1，保留来源。 |
| <a id="jaspar-2026-core"></a>`jaspar-2026-core` | 未登记 | H100：`/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw/jaspar-2026-core` | 未核 | 未核 | 未核 | 不可删：未入 L1，保留来源。 |

<details>
<summary>HuggingFaceH4--no_robots：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/l1-v3-general/HuggingFaceH4--no_robots/l1/e6f9a4ac5c37faeb744ba9ecf0473184d7f8105b-v3/input-8eae04fa182de7e4</code>：存在；<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/HuggingFaceH4--no_robots/e6f9a4ac5c37faeb744ba9ecf0473184d7f8105b/l1/a07dc2775e2289e2</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/HuggingFaceH4--no_robots/e6f9a4ac5c37faeb744ba9ecf0473184d7f8105b/l1/a07dc2775e2289e2</code>：6,306,475 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>SWE-bench--SWE-smith-py：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/l1-v3-general/SWE-bench--SWE-smith-py/l1/77cab9055d42ab4a5c25c89a8f937096db13558e-v3</code>：存在；<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/SWE-bench--SWE-smith-py/77cab9055d42ab4a5c25c89a8f937096db13558e/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/SWE-bench--SWE-smith-py/77cab9055d42ab4a5c25c89a8f937096db13558e/l1</code>：77,855,448 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>SWE-bench--SWE-smith-trajectories：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/l1-v3-general/SWE-bench--SWE-smith-trajectories/l1/08e109b4a59eaeebf80e4675cd125d42e7ac99a4-v3</code>：存在；<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/SWE-bench--SWE-smith-trajectories/08e109b4a59eaeebf80e4675cd125d42e7ac99a4/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/SWE-bench--SWE-smith-trajectories/08e109b4a59eaeebf80e4675cd125d42e7ac99a4/l1</code>：441,395,470 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>allenai--Dolci-Instruct-SFT：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/l1-v3-general/allenai--Dolci-Instruct-SFT/l1/bd3c8f3a9b2cc5a9682e44b96ddd0bb2ff027221-v3</code>：存在；<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/allenai--Dolci-Instruct-SFT/bd3c8f3a9b2cc5a9682e44b96ddd0bb2ff027221/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/allenai--Dolci-Instruct-SFT/bd3c8f3a9b2cc5a9682e44b96ddd0bb2ff027221/l1</code>：1,731,243,472 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>allenai--tulu-3-sft-mixture：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/l1-v3-general/allenai--tulu-3-sft-mixture/l1/b14afda60f1bbebe55d5d2fa1e4df5042f97f8be-v3</code>：存在；<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/allenai--tulu-3-sft-mixture/b14afda60f1bbebe55d5d2fa1e4df5042f97f8be/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/allenai--tulu-3-sft-mixture/b14afda60f1bbebe55d5d2fa1e4df5042f97f8be/l1</code>：810,831,428 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>bern2：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>resources/normalization/rawdata/Chebi_names_20210801.tsv ; resources/GNormPlusJava/Dictionary/CTDStopWord.tsv ; resources/normalization/normalizers/gene/Dictionary/CTDAddWord.tsv ; resources/GNormPlusJava/Dictionary/CTDAddWord.tsv ; resources/normalization/normalizers/gene/Dictionary/CTDStopWord.tsv ; resources/tmVarJava/corpus/mutation_annotation_guidelines.txt ; resources/tmVarJava/corpus/test.txt ; resources/tmVarJava/corpus/train.txt</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f3/bern2</code>：存在；<code>/nas/nas2/users/wzc/datasets/bern2/l1</code>：存在；<code>/nas/nas5/users/wzc/datasets/bern2/l1/20261101/input-9357b9a0aca6d94c</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/bern2/l1</code>；候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/bern2/l1/20261101/input-9357b9a0aca6d94c</code>：41,361,339,688 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/l1-v3-scale/f3-staging/units/l1/engine-v3</code>: 630,164,600 B

</details>

<details>
<summary>bindingdb：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/bindingdb/BindingDB_All_202609_tsv/BindingDB_All.tsv</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/bindingdb</code>：存在；<code>/nas/nas5/users/wzc/datasets/bindingdb/l1/20261102-schema-v2-scale-slim-v1/input-dd2f84a99f8e94f5b248</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/bindingdb/l1/20261102-schema-v2-scale-slim-v1/input-dd2f84a99f8e94f5b248</code>：530,118,972 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f1-tables-staging</code>，426,150,176 B（source/target copy proof）

</details>

<details>
<summary>biolip3：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas5/users/wzc/pro5000-imports-20261031/biolip3/raw-20261021/files/receptor_01.tar.bz2 ; /nas/nas5/users/wzc/pro5000-imports-20261031/biolip3/raw-20261021/files/ligand_01.tar.bz2 ; /nas/nas5/users/wzc/pro5000-imports-20261031/biolip3/raw-20261021/files/receptor_02.tar.bz2 ; /nas/nas5/users/wzc/pro5000-imports-20261031/biolip3/raw-20261021/files/ligand_02.tar.bz2 ; /nas/nas5/users/wzc/pro5000-imports-20261031/biolip3/raw-20261021/files/receptor_03.tar.bz2 ; /nas/nas5/users/wzc/pro5000-imports-20261031/biolip3/raw-20261021/files/ligand_03.tar.bz2 ; /nas/nas5/users/wzc/pro5000-imports-20261031/biolip3/raw-20261021/files/receptor_04.tar.bz2 ; /nas/nas5/users/wzc/pro5000-imports-20261031/biolip3/raw-20261021/files/ligand_04.tar.bz2</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas2/users/wzc/datasets/biolip3/l1</code>：存在；<code>/nas/nas6/users/wzc/datasets/l1-v3/f4/biolip3</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/biolip3/l1</code>：208,765,777 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/l1-v3-scale/f4-staging/units/l1/f4-v3</code>: 51,161,917 B

</details>

<details>
<summary>biorxiv-abstracts-api-partial：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas1/shared/wzc-raw-migration-20261030/organized-v1</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/_pilot-docblock-t2/batch1/biorxiv-abstracts-api-partial/l1/pilot-v3/input-pack-all</code>：存在；<code>/nas/nas2/users/wzc/datasets/biorxiv-abstracts-api-partial/l1/20261103-private-increment</code>：存在；<code>/nas/nas8/users/wzc/audits/l1-text-adapt-20261103/biorxiv-api/private-legacy/input-54c5637e6791f4727c92</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/biorxiv-abstracts-api-partial/l1/20261103-private-increment</code>；候选路径（存在）：<code>/nas/nas8/users/wzc/audits/l1-text-adapt-20261103/biorxiv-api/private-legacy/input-54c5637e6791f4727c92</code>：600,936,602 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>biorxiv-europe-pmc：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/europepmc-biorxiv-v1/pages/000070/response.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/europepmc-biorxiv-v1/pages/000070/receipt.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/europepmc-biorxiv-v1/pages/000173/response.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/europepmc-biorxiv-v1/pages/000173/receipt.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/europepmc-biorxiv-v1/pages/000036/response.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/europepmc-biorxiv-v1/pages/000036/receipt.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/europepmc-biorxiv-v1/pages/000303/response.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/europepmc-biorxiv-v1/pages/000303/receipt.json</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/_pilot-docblock-t2/batch1/biorxiv-europe-pmc/l1/pilot-v3/input-pack-all</code>：存在；<code>/nas/nas2/users/wzc/datasets/biorxiv-europe-pmc/l1/20261102-targeted</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/biorxiv-europe-pmc/l1/20261102-targeted</code>：513,496,638 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>biorxiv-europepmc-benchmark-probe：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/benchmarks/europepmc-biorxiv-20260911-v1/single-04.body.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/benchmarks/europepmc-biorxiv-20260911-v1/single-03.body.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/benchmarks/europepmc-biorxiv-20260911-v1/single-07.body.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/benchmarks/europepmc-biorxiv-20260911-v1/doi-batch-30.body.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/benchmarks/europepmc-biorxiv-20260911-v1/bulk-01.body.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/benchmarks/europepmc-biorxiv-20260911-v1/requests.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/benchmarks/europepmc-biorxiv-20260911-v1/single-05.body.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/benchmarks/europepmc-biorxiv-20260911-v1/single-09.body.json</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/_pilot-docblock-t2/batch1/biorxiv-europepmc-benchmark-probe/l1/pilot-v3/input-pack-all</code>：存在；<code>/nas/nas8/users/wzc/audits/l1-text-adapt-20261103/private-output/biorxiv-europepmc-benchmark-probe</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas8/users/wzc/audits/l1-text-adapt-20261103/private-output/biorxiv-europepmc-benchmark-probe</code>：15,889,969 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>chebi20：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/chebi20/l1/20261112-t14</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载与规范化中间文件保留，逐文件字节见 intake 证据

</details>

<details>
<summary>crossdocked2020-v1-3：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas2/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked/CrossDocked2020_v1.3/DPO4_SULSO_1_347_0/4gc6_A_rec_2c2d_dtp_lig_it2_tt_docked.sdf ; /nas/nas2/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked/CrossDocked2020_v1.3/DPO4_SULSO_1_347_0/2rdj_A_rec_3khh_dgt_lig_tt_min.sdf ; /nas/nas2/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked/CrossDocked2020_v1.3/DPO4_SULSO_1_347_0/1jx4_A_rec_4qwe_ftd_lig_it2_tt_docked.sdf ; /nas/nas2/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked/CrossDocked2020_v1.3/DPO4_SULSO_1_347_0/3pw2_A_rec_4ruc_dtp_lig_tt_min.sdf ; /nas/nas2/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked/CrossDocked2020_v1.3/DPO4_SULSO_1_347_0/4ruc_A_rec_2w9a_dgt_lig_it2_tt_docked.sdf ; /nas/nas2/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked/CrossDocked2020_v1.3/DPO4_SULSO_1_347_0/3pw2_A_rec_4tqr_doc_lig_it2_tt_docked.sdf ; /nas/nas2/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked/CrossDocked2020_v1.3/DPO4_SULSO_1_347_0/1s0n_A_rec_3gij_dgt_lig_tt_docked.sdf ; /nas/nas2/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked/CrossDocked2020_v1.3/DPO4_SULSO_1_347_0/4gc6_A_rec_1jxl_dg3_lig_it1_tt_docked.sdf</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas2/users/wzc/datasets/crossdocked2020-v1-3/l1</code>：存在；<code>/nas/nas3/users/wzc/datasets/crossdocked2020-v1-3/l1/20261101-v3/packs</code>：存在；<code>/nas/nas5/users/wzc/datasets/crossdocked2020-v1-3/l1/20261101-v3</code>：存在；<code>/nas/nas6/users/wzc/datasets/l1-v3/f4/crossdocked2020-v1-3</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/crossdocked2020-v1-3/l1</code>：88,496,273,783 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/l1-v3-scale/f4-staging/units/l1/f4-v3</code>: 32,302,269,287 B

</details>

<details>
<summary>crossdocked2020-v1-3--ppiref：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/x1/4x17-final-tot_A_D.pdb ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/f1/3f1i-final-tot_C_S.pdb ; /nas/nas2/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked/CrossDocked2020_v1.3/DPOG1_HUMAN_70_1239_0/4ztz_A_rec_4ztz_dcp_lig_it2_tt_docked.sdf ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/g7/1g7y-final-tot_A_B.pdb ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/sj/5sja-final-tot_A_B.pdb ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/jl/6jla-final-tot_A_D.pdb ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/jl/6jll-final-tot_D_O.pdb ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/ew/2ewc-final-tot_A_J.pdb</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas2/users/wzc/datasets/crossdocked2020-v1-3--ppiref/l1/20261101-v3</code>：存在；<code>/nas/nas6/users/wzc/datasets/l1-v3/f4/crossdocked2020-v1-3--ppiref</code>：存在；<code>/nas/nas2/users/wzc/datasets/crossdocked2020-v1-3--ppiref/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/crossdocked2020-v1-3--ppiref/l1</code>：373,414,968 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/l1-v3-scale/f4-staging/units/l1/f4-v3</code>；候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale</code>: 153,797,077 B

</details>

<details>
<summary>finefineweb：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/finefineweb/biology/biology_000796.jsonl ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/finefineweb/health/health_001056.jsonl ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/finefineweb/medical/medical_000219.jsonl ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/finefineweb/health/health_001449.jsonl ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/finefineweb/health/health_001089.jsonl ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/finefineweb/health/health_000339.jsonl ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/finefineweb/biology/biology_000800.jsonl ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/finefineweb/health/health_001967.jsonl</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas5/users/wzc/datasets/_pilot-docblock-t2/finefineweb/finefineweb/l1/pilot-v3</code>：存在；<code>/nas/nas2/users/wzc/datasets/finefineweb/l1/20261101/input-b01ce00dc33763ca/members/7aaf25678d439284ff26</code>：存在；<code>/nas/nas5/users/wzc/datasets/finefineweb/l1/v1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/finefineweb/l1/20261101/input-b01ce00dc33763ca/members/7aaf25678d439284ff26</code>；候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/finefineweb/l1/v1</code>：1,500,782,563,553 B；仅已被替代部分可作为冗余，不能据此整批删除  ；2026-11-13所选文件样本已发现元数据SHA不一致，按规则整组跳过，新增释放0 B；[反例](../../../../scratch/agents/20261113-t2-t14-10/retirement-metadata-closure.json)

</details>

<details>
<summary>fineweb-edu-sample-10bt：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/fineweb-edu-10bt/sample/10BT/009_00000.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/fineweb-edu-10bt/sample/10BT/008_00000.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/fineweb-edu-10bt/sample/10BT/012_00000.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/fineweb-edu-10bt/sample/10BT/004_00000.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/fineweb-edu-10bt/sample/10BT/000_00000.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/fineweb-edu-10bt/sample/10BT/013_00000.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/fineweb-edu-10bt/sample/10BT/003_00000.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/fineweb-edu-10bt/sample/10BT/002_00000.parquet</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/l1-v3-general/fineweb-edu-sample-10bt/l1/20261101-v3</code>：存在；<code>/nas/nas5/users/wzc/datasets/fineweb-edu-sample-10bt/l1/20261101</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/fineweb-edu-sample-10bt/l1/20261101</code>：16,631,208,766 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>genomicbenchmarks_human_nontata_promoters_v0：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/genomicbenchmarks_human_nontata_promoters_v0/l1/20261112-t14</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载与规范化中间文件保留，逐文件字节见 intake 证据

</details>

<details>
<summary>google-research-datasets--mbpp：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/l1-v3-general/google-research-datasets--mbpp/l1/4bb6404fdc6cacfda99d4ac4205087b89d32030c-v3</code>：存在；<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/google-research-datasets--mbpp/4bb6404fdc6cacfda99d4ac4205087b89d32030c/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/google-research-datasets--mbpp/4bb6404fdc6cacfda99d4ac4205087b89d32030c/l1</code>：119,221 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>jglaser-binding-affinity：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas1/shared/wzc-missing-hf-raw-20261024/jglaser__binding_affinity/11e49b7ece33d62afd7f65bc05ce60ad37f9ba7b/data/all.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/jglaser-binding-affinity/data/all.parquet</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/jglaser-binding-affinity</code>：存在；<code>/nas/nas2/users/wzc/datasets/jglaser-binding-affinity/l1/20261101/input-8240136a1342cb65</code>：存在；<code>/nas/nas5/users/wzc/datasets/jglaser-binding-affinity/l1/20261101/input-78b3f5130c31e001</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/jglaser-binding-affinity/l1/20261101/input-8240136a1342cb65</code>；候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/jglaser-binding-affinity/l1/20261101/input-78b3f5130c31e001</code>：180,326,367 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f1-tables-staging</code>，118,276,588 B（source/target copy proof）

</details>

<details>
<summary>lbdd：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/example_molblock_charges.pkl ; /nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses-test-scaffolds.csv.gz ; /nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses-test.csv.gz ; /nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses-train.csv.gz.lfs-pointer ; /nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses_test_scaffold_molblock_charges.pkl ; /nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses_aq_hdf5/molblock_charges_0.h5 ; /nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses_aq_hdf5/molblock_charges_1.h5 ; /nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses_aq_hdf5/molblock_charges_2.h5</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f3/lbdd</code>：存在；<code>/nas/nas2/users/wzc/datasets/lbdd/l1/20261103-molecule-charges</code>：存在；<code>/nas/nas5/users/wzc/datasets/lbdd/l1/20261102-schema-v2</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/lbdd/l1/20261103-molecule-charges</code>；候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/lbdd/l1/20261102-schema-v2</code>：2,540,094,798 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/l1-v3-scale/f3-staging/units/l1/engine-v3</code>: 772,726,652 B

</details>

<details>
<summary>matbench_dielectric：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/matbench_dielectric/l1/20261112-t14</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载与规范化中间文件保留，逐文件字节见 intake 证据

</details>

<details>
<summary>matbench_expt_gap：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/matbench_expt_gap/l1/20261112-t14</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载与规范化中间文件保留，逐文件字节见 intake 证据

</details>

<details>
<summary>matbench_expt_is_metal：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/matbench_expt_is_metal/l1/20261112-t14</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载与规范化中间文件保留，逐文件字节见 intake 证据

</details>

<details>
<summary>matbench_glass：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/matbench_glass/l1/20261112-t14</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载与规范化中间文件保留，逐文件字节见 intake 证据

</details>

<details>
<summary>matbench_jdft2d：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/matbench_jdft2d/l1/20261112-t14</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载与规范化中间文件保留，逐文件字节见 intake 证据

</details>

<details>
<summary>matbench_log_gvrh：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/matbench_log_gvrh/l1/20261112-t14</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载与规范化中间文件保留，逐文件字节见 intake 证据

</details>

<details>
<summary>matbench_log_kvrh：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/matbench_log_kvrh/l1/20261112-t14</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载与规范化中间文件保留，逐文件字节见 intake 证据

</details>

<details>
<summary>matbench_mp_e_form：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/matbench_mp_e_form/l1/20261112-t14</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载与规范化中间文件保留，逐文件字节见 intake 证据

</details>

<details>
<summary>matbench_mp_gap：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/matbench_mp_gap/l1/20261112-t14</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载与规范化中间文件保留，逐文件字节见 intake 证据

</details>

<details>
<summary>matbench_mp_is_metal：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/matbench_mp_is_metal/l1/20261112-t14</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载与规范化中间文件保留，逐文件字节见 intake 证据

</details>

<details>
<summary>matbench_perovskites：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/matbench_perovskites/l1/20261112-t14</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载与规范化中间文件保留，逐文件字节见 intake 证据

</details>

<details>
<summary>matbench_phonons：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/matbench_phonons/l1/20261112-t14</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载与规范化中间文件保留，逐文件字节见 intake 证据

</details>

<details>
<summary>matbench_steels：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/matbench_steels/l1/20261112-t14</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载与规范化中间文件保留，逐文件字节见 intake 证据

</details>

<details>
<summary>moltextnet：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/moltextnet/moltextnet.jsonl</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas5/users/wzc/datasets/moltextnet/l1/v1/input-913d9bccdf014544</code>：存在；<code>/nas/nas6/users/wzc/datasets/l1-v3/f4/moltextnet/moltextnet-input-913d9bccdf014544</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/moltextnet/l1/v1/input-913d9bccdf014544</code>：1,595,541,178 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>nas4-supplemental：来源与范围</summary>

native 优先；只列可明确定位的保留目录，混合来源无法分离时记未核。

来源字段：<code>/nas/nas4/xdc/dna&amp;rna_data/xdc-cpt-v1/raw/human-rna/expression-atlas-human/bulk/E-GEOD-59294/E-GEOD-59294_A-AFFY-44-analytics.tsv.unrounded ; /nas/nas4/xdc/dna&amp;rna_data/xdc-cpt-v1/raw/human-rna/expression-atlas-human/bulk/E-GEOD-13987/E-GEOD-13987_A-AFFY-44-analytics.tsv ; /nas/nas4/xdc/dna&amp;rna_data/xdc-cpt-v1/raw/human-rna/expression-atlas-human/bulk/E-GEOD-63452/E-GEOD-63452-analytics.tsv ; /nas/nas4/xdc/dna&amp;rna_data/xdc-cpt-v1/raw/human-rna/expression-atlas-human/bulk/E-GEOD-57728/E-GEOD-57728-analysis-methods.tsv ; /nas/nas4/xdc/dna&amp;rna_data/xdc-cpt-v1/raw/human-rna/expression-atlas-human/bulk/E-GEOD-39733/E-GEOD-39733_A-AFFY-44-analytics.tsv ; /nas/nas4/xdc/dna&amp;rna_data/xdc-cpt-v1/raw/human-rna/expression-atlas-human/bulk/E-GEOD-5109/E-GEOD-5109_A-AFFY-44-analytics.tsv.undecorated.unrounded ; /nas/nas4/xdc/dna&amp;rna_data/xdc-cpt-v1/raw/human-rna/expression-atlas-human/bulk/E-GEOD-49958/E-GEOD-49958_A-AFFY-44-analytics.tsv.undecorated ; /nas/nas4/xdc/dna&amp;rna_data/xdc-cpt-v1/raw/human-rna/expression-atlas-human/single_cell/E-HCAD-13/E-HCAD-13.marker_genes_11.tsv</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/nas4-supplemental/l1/20261103-night-v3</code>：存在；<code>/nas/nas6/users/wzc/datasets/nas4-supplemental/l1/20261103-night-v3/input-51e865b43630f9371719</code>：存在；<code>/nas/nas6/users/wzc/datasets/nas4-supplemental/l1/20261103-night-v3/input-f49f1c79fb7a731b2ab0</code>：存在；<code>/nas/nas2/users/wzc/datasets/nas4-supplemental/l1</code>：存在；<code>/nas/nas3/users/wzc/datasets/nas4-supplemental/l1</code>：存在；<code>/nas/nas6/users/wzc/datasets/nas4-supplemental/l1/20261103-night</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/nas4-supplemental/l1</code>；候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/nas4-supplemental/l1</code>；候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/nas4-supplemental/l1/20261103-night</code>：1,091,034,730,803 B；仅已被替代部分可作为冗余，不能据此整批删除；尾部2标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f2-mtx-decimal-20261112/units/l1/engine-v3</code>：398,281,402 B ；2026-11-13重测：live对应旧单元995个已不存在，不重复计入本轮；剩余534个旧单元803,150,540,644 B，仅盘点未删除（不含未映射历史范围）。  ；2026-11-13所选文件样本已发现元数据SHA不一致，按规则整组跳过，新增释放0 B；[反例](../../../../scratch/agents/20261113-t2-t14-10/retirement-metadata-closure.json)

</details>

<details>
<summary>nvidia--Nemotron-Agentic-v1：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/l1-v3-general/nvidia--Nemotron-Agentic-v1/l1/650d590978ca35c8f1ecea2faf136e5fac421b62-v3</code>：存在；<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/nvidia--Nemotron-Agentic-v1/650d590978ca35c8f1ecea2faf136e5fac421b62/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/nvidia--Nemotron-Agentic-v1/650d590978ca35c8f1ecea2faf136e5fac421b62/l1</code>：1,230,342,969 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>open-alphaseq：来源与范围</summary>

native 优先；只列可明确定位的保留目录，混合来源无法分离时记未核。

来源字段：<code>/nas/nas1/shared/wzc-missing-hf-raw-20261024/aalphabio__open-alphaseq/3fb6b28b3ee758a7dfeaca5f14949dc505e90fda/data/YM_0989/data.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/open-alphaseq/data/YM_0852/data.parquet ; /nas/nas1/shared/wzc-missing-hf-raw-20261024/aalphabio__open-alphaseq/3fb6b28b3ee758a7dfeaca5f14949dc505e90fda/data/YM_0549/data.parquet ; /nas/nas1/shared/wzc-missing-hf-raw-20261024/aalphabio__open-alphaseq/3fb6b28b3ee758a7dfeaca5f14949dc505e90fda/data/YM_0985/data.parquet ; /nas/nas1/shared/wzc-missing-hf-raw-20261024/aalphabio__open-alphaseq/3fb6b28b3ee758a7dfeaca5f14949dc505e90fda/data/YM_0990/data.parquet ; /nas/nas1/shared/wzc-missing-hf-raw-20261024/aalphabio__open-alphaseq/3fb6b28b3ee758a7dfeaca5f14949dc505e90fda/data/YM_0693/data.parquet ; /nas/nas1/shared/wzc-missing-hf-raw-20261024/aalphabio__open-alphaseq/3fb6b28b3ee758a7dfeaca5f14949dc505e90fda/data/YM_1068/data.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/open-alphaseq/data/YM_0005/data.parquet</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas2/users/wzc/datasets/open-alphaseq/l1/20261101</code>：存在；<code>/nas/nas5/users/wzc/datasets/open-alphaseq/l1/20261101</code>：存在；<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/open-alphaseq</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：native 原件不计冗余；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f1-tables-staging</code>，91,922,039 B（source/target copy proof）

</details>

<details>
<summary>open-r1--OpenR1-Math-220k：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/l1-v3-general/open-r1--OpenR1-Math-220k/l1/e4e141ec9dea9f8326f4d347be56105859b2bd68-v3/input-2c8605b6c8d2c42d</code>：存在；<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/open-r1--OpenR1-Math-220k/e4e141ec9dea9f8326f4d347be56105859b2bd68/l1/survey-c3851fffe89675e6</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/open-r1--OpenR1-Math-220k/e4e141ec9dea9f8326f4d347be56105859b2bd68/l1/survey-c3851fffe89675e6</code>：182,891 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>open-thoughts--OpenThoughts-Agent-RL-5K：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/l1-v3-general/open-thoughts--OpenThoughts-Agent-RL-5K/l1/409012538183a68a19c5432f88ba0791a824c657-v3/input-b064af82fb98ff6f</code>：存在；<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/open-thoughts--OpenThoughts-Agent-RL-5K/409012538183a68a19c5432f88ba0791a824c657/l1/survey-98c4da1c8062637b</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/open-thoughts--OpenThoughts-Agent-RL-5K/409012538183a68a19c5432f88ba0791a824c657/l1/survey-98c4da1c8062637b</code>：12,033 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>open-thoughts--OpenThoughts-Agent-SFT-100K：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/l1-v3-general/open-thoughts--OpenThoughts-Agent-SFT-100K/l1/45fb28fcc38d352133cb28a1c8a43a2f14fea97b-v3/input-1faf08cbd132e6bd</code>：存在；<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/open-thoughts--OpenThoughts-Agent-SFT-100K/45fb28fcc38d352133cb28a1c8a43a2f14fea97b/l1/survey-1775697b1c393ad2</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/open-thoughts--OpenThoughts-Agent-SFT-100K/45fb28fcc38d352133cb28a1c8a43a2f14fea97b/l1/survey-1775697b1c393ad2</code>：175,114 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>open-thoughts--OpenThoughts-Agent-SFT-ColdStartForRL-10K：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/l1-v3-general/open-thoughts--OpenThoughts-Agent-SFT-ColdStartForRL-10K/l1/261a70c35c0b16327c01a745ab65cc5651fb00d9-v3/input-5e719c4de7018a9f</code>：存在；<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/open-thoughts--OpenThoughts-Agent-SFT-ColdStartForRL-10K/261a70c35c0b16327c01a745ab65cc5651fb00d9/l1/survey-ba224fbf1ab801fa</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/open-thoughts--OpenThoughts-Agent-SFT-ColdStartForRL-10K/261a70c35c0b16327c01a745ab65cc5651fb00d9/l1/survey-ba224fbf1ab801fa</code>：196,366 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>open-thoughts--OpenThoughts3-1.2M：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/l1-v3-general/open-thoughts--OpenThoughts3-1.2M/l1/61bcf9d4eb38b30295efc2021227a63cc5bb34c8-v3/input-9c23dc8a5aff8c02</code>：存在；<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/open-thoughts--OpenThoughts3-1.2M/61bcf9d4eb38b30295efc2021227a63cc5bb34c8/l1/survey-4bcf560c7dc42072</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/open-thoughts--OpenThoughts3-1.2M/61bcf9d4eb38b30295efc2021227a63cc5bb34c8/l1/survey-4bcf560c7dc42072</code>：2,732,884 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>openai--grade-school-math：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/l1-v3-general/openai--grade-school-math/l1/3101c7d5072418e28b9008a6636bde82a006892c-v3/input-7a55c794554b65b1</code>：存在；<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/openai--grade-school-math/3101c7d5072418e28b9008a6636bde82a006892c/l1/dd6af178f8256d01</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/retention-v1/20261107/openai--grade-school-math/3101c7d5072418e28b9008a6636bde82a006892c/l1/dd6af178f8256d01</code>：1,643,448 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>pcqm4mv2：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>pcqm4m-v2-train.sdf</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas5/users/wzc/datasets/pcqm4mv2/l1/20261102-schema-v2-scale-v3/input-b99cf19974229d8d6cce/members/f9a5cda936297aad567b</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：—

</details>

<details>
<summary>pdbbind：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/v2020-other-PL/1rbo/1rbo_protein.pdb ; /nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/refined-set/2f2h/2f2h_protein.pdb ; /nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/v2020-other-PL/3axm/3axm_protein.pdb ; /nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/v2020-other-PL/3axk/3axk_protein.pdb ; /nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/refined-set/3f33/3f33_protein.pdb ; /nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/refined-set/3f37/3f37_protein.pdb ; /nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/v2020-other-PL/2wik/2wik_protein.pdb ; /nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/v2020-other-PL/2wig/2wig_protein.pdb</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/pdbbind/l1</code>：存在；<code>/nas/nas5/users/wzc/datasets/pdbbind/l1</code>：存在；<code>/nas/nas6/users/wzc/datasets/l1-v3/f4/pdbbind</code>：存在；<code>/nas/nas3/users/wzc/datasets/pdbbind/l1/20261102-index</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/pdbbind/l1/20261102-index</code>：13,385,028 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/l1-v3-scale/f4-staging/units/l1/f4-v3</code>: 3,707,034 B

</details>

<details>
<summary>pes2o-v3：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas3/jiaxianyan/RSI-BioMatrix-data/pes2o-v3/train-0037-of-0136.zst ; /nas/nas3/jiaxianyan/RSI-BioMatrix-data/pes2o-v3/train-0048-of-0136.zst ; /nas/nas3/jiaxianyan/RSI-BioMatrix-data/pes2o-v3/train-0098-of-0136.zst ; /nas/nas3/jiaxianyan/RSI-BioMatrix-data/pes2o-v3/train-0036-of-0136.zst ; /nas/nas3/jiaxianyan/RSI-BioMatrix-data/pes2o-v3/train-0077-of-0136.zst ; /nas/nas3/jiaxianyan/RSI-BioMatrix-data/pes2o-v3/train-0052-of-0136.zst ; /nas/nas3/jiaxianyan/RSI-BioMatrix-data/pes2o-v3/train-0060-of-0136.zst ; /nas/nas3/jiaxianyan/RSI-BioMatrix-data/pes2o-v3/train-0093-of-0136.zst</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/_pilot-docblock-t2/pes2o/pes2o-v3/l1/pilot-v3</code>：存在；<code>/nas/nas2/users/wzc/datasets/pes2o-v3/l1/20261102-schema-v2-scale</code>：存在；<code>/nas/nas3/users/wzc/datasets/pes2o-v3/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/pes2o-v3/l1/20261102-schema-v2-scale</code>；候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/pes2o-v3/l1</code>：234,032,984,324 B；仅已被替代部分可作为冗余，不能据此整批删除 ；2026-11-13重测：nas3 232,362,127,685 B；nas2根1,712,379,578 B（含未映射单元及包级元数据，保留）。本轮删除0 B。

</details>

<details>
<summary>pmc-common-pile：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pmc-commonpile-v1/raw/data/00002_pubmedcentral.jsonl.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pmc-commonpile-v1/raw/data/00007_pubmedcentral.jsonl.gz ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pmc-commonpile/data/00015_pubmedcentral.jsonl ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pmc-commonpile-v1/raw/data/00009_pubmedcentral.jsonl.gz ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pmc-commonpile/data/00016_pubmedcentral.jsonl ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pmc-commonpile-v1/raw/data/00006_pubmedcentral.jsonl.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pmc-commonpile-v1/raw/data/00014_pubmedcentral.jsonl.gz ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pmc-commonpile/data/00003_pubmedcentral.jsonl</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/_pilot-docblock-t2/text3/pmc-common-pile/l1/pilot-v3</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：无（所列旧副本17目录已于2026-11-13删除，80,288,927,184 B；随机30/1,236文件含最大，102,544条完整内容一致；[结果](../../../../scratch/agents/20261113-t2-sampled-retirement/pmc-removal-result.json)）

</details>

<details>
<summary>pmc-oa-xml-txt-partial：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>冻结小文件批次 ; PMC OA re-acquired replacements for registered .part members ; PMC OA re-acquired substitute (current publisher content) for registered .part member</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/_pilot-docblock-t2/batch1/pmc-oa-xml-txt-partial/l1/pilot-v3</code>：存在；<code>/nas/nas2/users/wzc/datasets/pmc-oa-xml-txt-partial/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/pmc-oa-xml-txt-partial/l1</code>：2,956,170,849 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>ppiref：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/ppi_6A/i9/6i9e_I_J.pdb ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/ppi_6A/lv/5lv2_A_B.pdb ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/ppi_6A/zd/7zd6_l_q.pdb ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/ppi_6A/wh/4wh0_F_G.pdb ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/ppi_6A/qa/1qab_B_F.pdb ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/ppi_6A/qa/7qav_A_B.pdb ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/ppi_6A/ww/7wwl_C_N.pdb ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/ppi_6A/fw/8fwz_A_B.pdb</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas2/users/wzc/datasets/ppiref/l1</code>：存在；<code>/nas/nas5/users/wzc/datasets/ppiref/l1/20261101-v3</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：—

</details>

<details>
<summary>protein-epistasis：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/Processed_K50_dG_datasets.zip.lock ; /nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/SOURCE_NOTES.md ; /nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/autonomous_finisher.log ; /nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/WATCHDOG_DONE ; /nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/download_log.txt ; /nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/autonomous_finisher.nohup ; /nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/manifest_p0.1.json ; /nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/manifest_p0.2.json</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f3/protein-epistasis</code>：存在；<code>/nas/nas2/users/wzc/datasets/protein-epistasis/l1/20261103-import-closure</code>：存在；<code>/nas/nas5/users/wzc/datasets/protein-epistasis/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/protein-epistasis/l1/20261103-import-closure</code>；候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/protein-epistasis/l1</code>：2,131,235,865 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/l1-v3-scale/f3-staging/units/l1/engine-v3</code>: 1,014,256,762 B

</details>

<details>
<summary>proteina-training-index：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>d_21M_index.txt ; d_FS_index.txt ; seq_d_21M.fasta ; cluster_seqid_0.5_d_21M.tsv ; cluster_seqid_0.5_d_21M.fasta</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/proteina-training-index</code>：存在；<code>/nas/nas5/users/wzc/datasets/proteina-training-index/l1/20261102-schema-v2-scale/input-eed23075a2fae968b0fa/members</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/proteina-training-index/l1/20261102-schema-v2-scale/input-eed23075a2fae968b0fa/members</code>：3,962,816,295 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f1-tables-staging</code>，1,741,704,327 B（source/target copy proof）

</details>

<details>
<summary>pubchem-2d-sdf：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-2d/Compound_006500001_007000000.sdf ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-2d/Compound_059000001_059500000.sdf ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-2d/Compound_104000001_104500000.sdf ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-2d/Compound_032000001_032500000.sdf ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-2d/Compound_039000001_039500000.sdf ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-2d/Compound_043000001_043500000.sdf ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-2d/Compound_052000001_052500000.sdf ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-2d/Compound_146500001_147000000.sdf</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas2/users/wzc/datasets/pubchem-2d-sdf/l1</code>：存在；<code>/nas/nas5/users/wzc/datasets/pubchem-2d-sdf/l1/v1-v3</code>：存在；<code>/nas/nas2/users/wzc/datasets/pubchem-2d-sdf/l1/20261103-source-events/input-9739101a559f735c0041</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/pubchem-2d-sdf/l1/20261103-source-events/input-9739101a559f735c0041</code>：308,043 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>pubchem-3d：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas4/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-3d-installed/158950001_158975000.sdf ; /nas/nas4/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-3d-installed/123775001_123800000.sdf ; /nas/nas4/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-3d-installed/72050001_72075000.sdf ; /nas/nas4/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-3d-installed/163875001_163900000.sdf ; /nas/nas4/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-3d-installed/86950001_86975000.sdf ; /nas/nas4/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-3d-installed/165100001_165125000.sdf ; /nas/nas4/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-3d-installed/25075001_25100000.sdf ; /nas/nas4/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-3d-installed/03575001_03600000.sdf</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas2/users/wzc/datasets/pubchem-3d/l1/20261101-v3</code>：存在；<code>/nas/nas3/users/wzc/datasets/pubchem-3d/l1</code>：存在；<code>/nas/nas5/users/wzc/datasets/pubchem-3d/l1/20261101-v3</code>：存在；<code>/nas/nas2/users/wzc/datasets/pubchem-3d/l1/20261103-source-events/input-13a03d2b6baaec8ffd2b</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/pubchem-3d/l1/20261103-source-events/input-13a03d2b6baaec8ffd2b</code>：5,472,508 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>pubchem-cid：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubchem-extras/CID-PMID.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubchem-extras-20260912-v1/CID-SMILES.gz ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-cid-pmid-retained/CID-PMID ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-cid-current/CID-IUPAC ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubchem-extras-20260912-v1/CID-Date.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubchem-extras-20260912-v1/CID-IUPAC.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubchem-extras-20260912-v1/CID-Synonym-filtered.gz ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-cid-current/CID-Date</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/pubchem-cid</code>：存在；<code>/nas/nas5/users/wzc/datasets/pubchem-cid/l1/20261102-schema-v2-scale-slim-v1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/pubchem-cid/l1/20261102-schema-v2-scale-slim-v1</code>：13,765,380,966 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f1-tables-staging</code>，5,618,999,232 B（source/target copy proof）

</details>

<details>
<summary>pubchem-description-text：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pubchem-descriptions-v1/raw/page-0295.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pubchem-descriptions-v1/raw/page-0345.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pubchem-descriptions-v1/raw/page-0359.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pubchem-descriptions-v1/raw/page-0224.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pubchem-descriptions-v1/raw/page-0355.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pubchem-descriptions-v1/raw/page-0212.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pubchem-descriptions-v1/raw/page-0034.json ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pubchem-descriptions-v1/raw/page-0102.json</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/_pilot-docblock-t2/batch1/pubchem-description-text/l1/pilot-v3/input-pack-all</code>：存在；<code>/nas/nas2/users/wzc/datasets/pubchem-description-text/l1/20261102-targeted</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/pubchem-description-text/l1/20261102-targeted</code>：79,326,532 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>pubchem-monthly-sdf：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubchem-sdf-2026-09/Compound_086000001_086500000.sdf.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubchem-sdf-2026-09/Compound_141000001_141500000.sdf.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubchem-sdf-2026-09/Compound_076500001_077000000.sdf.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubchem-sdf-2026-09/Compound_132000001_132500000.sdf.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubchem-sdf-2026-09/Compound_100500001_101000000.sdf.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubchem-sdf-2026-09/Compound_165000001_165500000.sdf.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubchem-sdf-2026-09/Compound_039000001_039500000.sdf.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubchem-sdf-2026-09/Compound_134000001_134500000.sdf.gz</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas2/users/wzc/datasets/pubchem-monthly-sdf/l1/20261101-v3/input-1e1ce6d588d109ce/packed/cd135b9aa66a8152de0b</code>：存在；<code>/nas/nas3/users/wzc/datasets/pubchem-monthly-sdf/l1/20261101-v3/packs</code>：存在；<code>/nas/nas5/users/wzc/datasets/pubchem-monthly-sdf/l1/20261101-v3</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：—

</details>

<details>
<summary>pubchemqc-jcim2017-b3lyp：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchemqc/postgrest-docker-compose-b3lyp_gin_and_ginp_index-20200725-230753.4168985229d8981ed5ed6c48ea92071c/postgrest-docker-compose/docker-compose.yml ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchemqc/postgrest-docker-compose-b3lyp_gin_and_ginp_index-20200725-230753.4168985229d8981ed5ed6c48ea92071c/postgrest-docker-compose/data/postgresql/init-anon-user.sh ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchemqc/postgrest-docker-compose-b3lyp_gin_and_ginp_index-20200725-230753.4168985229d8981ed5ed6c48ea92071c/postgrest-docker-compose/data/postgresql/lib/pg_ident.conf ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchemqc/postgrest-docker-compose-b3lyp_gin_and_ginp_index-20200725-230753.4168985229d8981ed5ed6c48ea92071c/postgrest-docker-compose/data/postgresql/lib/pg_hba.conf ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchemqc/postgrest-docker-compose-b3lyp_gin_and_ginp_index-20200725-230753.4168985229d8981ed5ed6c48ea92071c/postgrest-docker-compose/data/postgresql/lib/postmaster.opts ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchemqc/postgrest-docker-compose-b3lyp_gin_and_ginp_index-20200725-230753.4168985229d8981ed5ed6c48ea92071c/postgrest-docker-compose/data/postgresql/lib/postgresql.auto.conf ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchemqc/postgrest-docker-compose-b3lyp_gin_and_ginp_index-20200725-230753.4168985229d8981ed5ed6c48ea92071c/postgrest-docker-compose/data/postgresql/lib/postgresql.conf ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchemqc/postgrest-docker-compose-b3lyp_gin_and_ginp_index-20200725-230753.4168985229d8981ed5ed6c48ea92071c/postgrest-docker-compose/data/postgresql/lib/PG_VERSION</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f3/pubchemqc-jcim2017-b3lyp</code>：存在；<code>/nas/nas2/users/wzc/datasets/pubchemqc-jcim2017-b3lyp/l1/20261103-source-evidence</code>：存在；<code>/nas/nas6/users/wzc/datasets/pubchemqc-jcim2017-b3lyp/l1/20261103-pg12-logical</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/pubchemqc-jcim2017-b3lyp/l1/20261103-source-evidence</code>；候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/pubchemqc-jcim2017-b3lyp/l1/20261103-pg12-logical</code>：20,697,289,337 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/l1-v3-scale/f3-staging/units/l1/engine-v3</code>: 8,188,113,307 B

</details>

<details>
<summary>pubmed：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubmed/baseline/pubmed26n0479.xml ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubmed/baseline/pubmed26n0116.xml ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubmed/baseline/pubmed26n0762.xml.gz ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubmed/baseline/pubmed26n0511.xml ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubmed/baseline/pubmed26n0717.xml ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubmed/baseline/pubmed26n0180.xml.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubmed/baseline/pubmed26n0107.xml.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubmed/baseline/pubmed26n0142.xml.gz</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/users/wzc/datasets/_pilot-docblock-t2/text3/pubmed/l1/pilot-v3</code>：存在；<code>/nas/nas6/users/wzc/datasets/l1-v3/f4/pubmed</code>：存在；<code>/nas/nas2/users/wzc/datasets/pubmed/l1/20261101</code>：存在；<code>/nas/nas5/users/wzc/datasets/pubmed/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/pubmed/l1/20261101</code>；候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/pubmed/l1</code>：89,432,163,150 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale</code>: 12,273,765,082 B

</details>

<details>
<summary>pubmedqa_pqal：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/pubmedqa_pqal/l1/20261112-t14</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载与规范化中间文件保留，逐文件字节见 intake 证据

</details>

<details>
<summary>rna-ensembles：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-1-allcorrs.txt ; /nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-0-allcorrs.txt ; /nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-1-pairmap.bp ; /nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-0-rings.txt ; /nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-1-rings.txt ; /nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1.bm ; /nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-0-pairmap.txt ; /nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-1-pairmap.txt</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f3/rna-ensembles</code>：存在；<code>/nas/nas2/users/wzc/datasets/rna-ensembles/l1/20261103-import-closure</code>：存在；<code>/nas/nas5/users/wzc/datasets/rna-ensembles/l1/20261102-schema-v2-scale/input-1dcd9f7768a503102ecb/members</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/rna-ensembles/l1/20261103-import-closure</code>；候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/rna-ensembles/l1/20261102-schema-v2-scale/input-1dcd9f7768a503102ecb/members</code>：1,009,393,541 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/l1-v3-scale/f3-staging/units/l1/engine-v3</code>: 233,971,548 B

</details>

<details>
<summary>source-0975d15c28a0：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam-A.clans.tsv.gz ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam-A.regions.tsv.gz ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/pfamA.txt.gz ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam-A.hmm.gz ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam.version.gz ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam-A.hmm.dat.gz ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam-A.seed.gz</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/source-0975d15c28a0</code>：存在；<code>/nas/nas2/users/wzc/datasets/source-0975d15c28a0/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/source-0975d15c28a0/l1</code>：7,532,106,026 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f1-tables-staging</code>，5,654,254,835 B（source/target copy proof）

</details>

<details>
<summary>source-10e11a844d41：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>BIOGRID-ALL-5.0.262.mitab.txt</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/source-10e11a844d41</code>：存在；<code>/nas/nas2/users/wzc/datasets/source-10e11a844d41/l1/20261102-mitab-slim-v1/input-eea05802691766028319/members/f94b15c019f161593d67</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/source-10e11a844d41/l1/20261102-mitab-slim-v1/input-eea05802691766028319/members/f94b15c019f161593d67</code>：138,456,535 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f1-tables-staging</code>，112,823,826 B（source/target copy proof）

</details>

<details>
<summary>source-1b5a15586ce7：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_interpro/interpro110.0/interpro.xml.gz ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_interpro/interpro110.0/protein2ipr.dat.gz</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/source-1b5a15586ce7</code>：存在；<code>/nas/nas2/users/wzc/datasets/source-1b5a15586ce7/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/source-1b5a15586ce7/l1</code>：20,799,125,773 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f1-tables-staging-2</code>，13,541,876,052 B（source/target copy proof）

</details>

<details>
<summary>source-1fd0ec1af2eb：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S35_intact/2026-01-09/intact.zip!/intact.txt ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S35_intact/2026-01-09/intact.zip!/intact_negative.txt ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S35_intact/2026-01-09/intact-micluster.zip!/intact-micluster.txt ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S35_intact/2026-01-09/intact-micluster.zip!/intact-micluster_negative.txt</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/source-1fd0ec1af2eb</code>：存在；<code>/nas/nas2/users/wzc/datasets/source-1fd0ec1af2eb/l1/20261103-intact-slim-v1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/source-1fd0ec1af2eb/l1/20261103-intact-slim-v1</code>：1,249,151,940 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f1-tables-staging</code>，1,215,600,020 B（source/target copy proof）

</details>

<details>
<summary>source-2057c99a8d47：来源与范围</summary>

native 优先；只列可明确定位的保留目录，混合来源无法分离时记未核。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/protein_3d/train-00005-of-00011.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/molecule_1d_selfies/train-00007-of-00011.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/protein_1d/train-00008-of-00015.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/molecule_1d_smiles/train-00000-of-00007.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/protein_1d/train-00011-of-00015.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/protein_1d/train-00006-of-00015.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/molecule_1d_smiles/train-00005-of-00007.parquet ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/protein_1d/train-00005-of-00015.parquet</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas5/users/wzc/datasets/source-2057c99a8d47/l1/20261101</code>：存在；<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/source-2057c99a8d47</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：native 原件不计冗余；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f1-tables-staging</code>，3,513,508,436 B（source/target copy proof）

</details>

<details>
<summary>source-3361f6950cf1：来源与范围</summary>

native 优先；只列可明确定位的保留目录，混合来源无法分离时记未核。

来源字段：<code>/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_sampling/directed_set_cover/reductions/metric=sucos_shape_pocket_qcov/source=a623536ae6eff281/directed=false/threshold=100.parquet ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/interface_sampling/directed_set_cover/reductions/metric=interface_qcov/source=63a0a1f72bda2f93/directed=false/threshold=70.parquet ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/interface_sampling/directed_set_cover/reductions/metric=interface_side_qcov/source=1a9ef9a241a3fabd/directed=false/threshold=30.parquet ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_archives/xx.parquet ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_archives/m8.parquet ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_sampling/directed_set_cover/reductions/metric=pocket_qcov/source=22361aa63a3f88f8/directed=false/threshold=50.parquet ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_archives/57.parquet ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_sampling/directed_set_cover/reductions/metric=pli_qcov/source=76485f505b55cdf6/directed=false/threshold=90.parquet</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas2/users/wzc/datasets/source-3361f6950cf1/l1/20261101</code>：存在；<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/source-3361f6950cf1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：native 原件不计冗余；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f1-tables-staging-2</code>，2,969,196,361 B（source/target copy proof）

</details>

<details>
<summary>source-42887feb0c12：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/SAMPL.csv ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/bace.csv ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/toxcast_data.csv.gz ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/BBBP.csv ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/tox21.csv.gz ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/qm7.csv ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/delaney-processed.csv ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/Lipophilicity.csv</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas2/users/wzc/datasets/source-42887feb0c12/l1</code>：存在；<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/source-42887feb0c12</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/source-42887feb0c12/l1</code>：85,600,524 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>source-541cbb704438：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>DMS_supervised_substitutions_scores/fold_modulo_5/ADRB2_HUMAN_Jones_2020.csv ; DMS_supervised_substitutions_scores/fold_modulo_5/SCIN_STAAR_Tsuboyama_2023_2QFF.csv ; DMS_supervised_substitutions_scores/fold_contiguous_5/ENV_HV1BR_Haddox_2016.csv ; DMS_supervised_substitutions_scores/fold_random_5/NKX31_HUMAN_Tsuboyama_2023_2L9R.csv ; DMS_supervised_substitutions_scores/fold_random_5/Q837P5_ENTFA_Meier_2023.csv ; DMS_supervised_substitutions_scores/fold_random_5/SRC_HUMAN_Nguyen_2022.csv ; DMS_supervised_substitutions_scores/fold_random_5/CUE1_YEAST_Tsuboyama_2023_2MYX.csv ; DMS_supervised_substitutions_scores/fold_modulo_5/ILF3_HUMAN_Tsuboyama_2023_2L33.csv</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/source-541cbb704438</code>：存在；<code>/nas/nas2/users/wzc/datasets/source-541cbb704438/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/source-541cbb704438/l1</code>：17,825,433,781 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f1-tables-staging-2</code>，8,881,590,659 B（source/target copy proof）

</details>

<details>
<summary>source-545bc49813eb：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/go-2026-08-05/go.obo ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/go-2026-08-05/go.owl ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/goa-gcrp-20261011/goa_uniprot_gcrp.gpi.gz ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/goa-gcrp-20261011/goa_uniprot_gcrp.gpa.gz ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/goa-gcrp-20261011/goa_uniprot_gcrp.gaf.gz</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/source-545bc49813eb</code>：存在；<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/source-545bc49813eb/166b91acaf18da17aaf5</code>：存在；<code>/nas/nas2/users/wzc/datasets/source-545bc49813eb/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/source-545bc49813eb/l1</code>：44,740,614,180 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f1-tables-staging</code>，27,404,696,449 B（source/target copy proof）；GO补充标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f1-slot3-go-20261112/units/l1/engine-v3/input-166b91acaf18da17aaf5</code>：4,505,937,904 B

</details>

<details>
<summary>source-88504af8f2ce：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S08_proteingym/v1.3/DMS_substitutions.csv ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S08_proteingym/v1.3/DMS_indels.csv ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S08_proteingym/v1.3/clinical_indels.csv ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S08_proteingym/v1.3/clinical_substitutions.csv ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S20_spice/2.0.1/SPICE-2.0.1.hdf5.segs/.meta ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/HOLDOUT.txt ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_interpro/interpro110.0/ParentChildTreeFile.txt ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_interpro/interpro110.0/interpro2go</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas2/users/wzc/datasets/source-88504af8f2ce/l1</code>：存在；<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/source-88504af8f2ce</code>：存在；<code>/nas/nas6/users/wzc/datasets/source-88504af8f2ce/l1/20261113-tail</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/source-88504af8f2ce/l1</code>：30,163,569 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>source-995e05b92c35：来源与范围</summary>

native 优先；只列可明确定位的保留目录，混合来源无法分离时记未核。

来源字段：<code>/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/SPICE-2.0.1.hdf5</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f3/source-995e05b92c35</code>：存在；<code>/nas/nas2/users/wzc/datasets/spice-2.0.1/l1/20261103-native</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/spice-2.0.1/l1/20261103-native</code>：34,134,531,811 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/l1-v3-scale/f3-staging/units/l1/engine-v3</code>: 18,919,658,360 B

</details>

<details>
<summary>source-ccf889fe6089：来源与范围</summary>

native 优先；只列可明确定位的保留目录，混合来源无法分离时记未核。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/megascience/data/train-00000-of-00001.parquet</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas5/users/wzc/datasets/source-ccf889fe6089/l1/20261101/input-fecc91a335117170</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：native 原件不计冗余

</details>

<details>
<summary>source-d5915ab673d7：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/all_species.3.1.sbml.tgz ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Mus_musculus.owl ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Xenopus_tropicalis.owl ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Bos_taurus.owl ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Gallus_gallus.owl ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Canis_familiaris.owl ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Dictyostelium_discoideum.owl ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Caenorhabditis_elegans.owl</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f3/source-d5915ab673d7</code>：存在；<code>/nas/nas2/users/wzc/datasets/source-d5915ab673d7/l1/20261103-native</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/source-d5915ab673d7/l1/20261103-native</code>：1,423,715,812 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/l1-v3-scale/f3-staging/units/l1/engine-v3</code>: 479,351,078 B

</details>

<details>
<summary>stitch：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/stitch/chemicals.v5.0.tsv.gz ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/stitch/chemicals.inchikeys.v5.0.tsv ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/stitch/chemicals.v5.0.tsv ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/stitch/chemicals.inchikeys.v5.0.tsv.gz ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/stitch/chemical.aliases.v5.0.tsv ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/stitch/chemical.aliases.v5.0.tsv.gz ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/stitch/protein_chemical.links.v5.0.tsv</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/stitch</code>：存在；<code>/nas/nas3/users/wzc/datasets/stitch/l1/20261103-links-sharded-slim-v1</code>：存在；<code>/nas/nas5/users/wzc/datasets/stitch/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas3/users/wzc/datasets/stitch/l1/20261103-links-sharded-slim-v1</code>；候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/stitch/l1</code>：93,232,320,979 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f1-tables-staging</code>，22,636,929,375 B（source/target copy proof）  ；2026-11-13所选文件样本已发现元数据SHA不一致，按规则整组跳过，新增释放0 B；[反例](../../../../scratch/agents/20261113-t2-t14-10/retirement-metadata-closure.json)

</details>

<details>
<summary>uniprot-swiss-prot：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/swissprot/uniprot_sprot.dat.gz ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/swissprot/uniprot_sprot.dat</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas5/users/wzc/datasets/uniprot-swiss-prot/l1/20261101-v3/input-6e3bca6ea9b6f35d</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：—

</details>

<details>
<summary>uniprot-trembl：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/trembl-taxonomic-2026_03-v1/raw/uniprot_trembl_human.dat.gz ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/trembl/uniprot_trembl_rodents.dat ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/trembl/uniprot_trembl_unclassified.dat ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/trembl-taxonomic-2026_03-v1/raw/uniprot_trembl_unclassified.dat.gz ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/trembl/uniprot_trembl_viruses.dat ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/trembl/uniprot_trembl_fungi.dat ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/trembl/uniprot_trembl_archaea.dat ; /nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/trembl/uniprot_trembl_human.dat</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas2/users/wzc/datasets/uniprot-trembl/l1/20261101-v3/input-d6e24485f23b2109/members/3e388d6e5f73ace76d44</code>：存在；<code>/nas/nas5/users/wzc/datasets/uniprot-trembl/l1/20261101-v3</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：—

</details>

<details>
<summary>uniref50：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/uniref50/uniref50.fasta ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/uniref50/uniref50.fasta.gz</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas5/users/wzc/datasets/uniref50/l1/20261101-v3/input-b2e3371407c99baa</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：—

</details>

<details>
<summary>uspto-rxn-interleaved：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/uspto/USPTO_RXN_Interleaved/Interleaved/data-00001-of-00004.arrow ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/uspto/USPTO_RXN_Interleaved/Interleaved/data-00000-of-00004.arrow ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/uspto/USPTO_RXN_Interleaved/Interleaved/data-00003-of-00004.arrow ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/uspto/USPTO_RXN_Interleaved/Interleaved/data-00002-of-00004.arrow</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f1/uspto-rxn-interleaved</code>：存在；<code>/nas/nas5/users/wzc/datasets/uspto-rxn-interleaved/l1/20261101</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/uspto-rxn-interleaved/l1/20261101</code>：404,946,933 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas6/users/wzc/datasets/l1-v3-scale/f1-tables-staging</code>，357,148,994 B（source/target copy proof）

</details>

<details>
<summary>w1-nonprotein：来源与范围</summary>

native 优先；只列可明确定位的保留目录，混合来源无法分离时记未核。

来源字段：<code>/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S30_ord/ord-data-46980f8c/data/ed/ord_dataset-ed85599810a968b103e70c8b6f0aa3b0.parquet ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S30_ord/ord-data-46980f8c/data/e4/ord_dataset-e4994f55eb1de3d4e9f35f0c5160f213.parquet ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S30_ord/ord-data-46980f8c/data/d3/ord_dataset-d319c2a22ecf4ce59db1a18ae71d529c.parquet ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S30_ord/ord-data-46980f8c/retired_datasets.csv ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S30_ord/ord-data-46980f8c/data/75/ord_dataset-758207d0e333f96f6342bad3dfddf1e2.parquet ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S30_ord/ord-data-46980f8c/data/fc/ord_dataset-fc83743b978f4deea7d6856deacbfe53.parquet ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S30_ord/ord-data-46980f8c/data/f8/ord_dataset-f89bba9745e12c2116a5b6be9b2873ad.parquet ; /nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S30_ord/ord-data-46980f8c/data/3d/ord_dataset-3d996df040a270112aabe120c3727a51.parquet</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas2/users/wzc/datasets</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets</code>：78,351,187,491 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>wwpdb-mmcif：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pdb-mmcif/vk/6vka.cif.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pdb-mmcif/xh/6xhh.cif.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pdb-mmcif/o9/4o97.cif.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pdb-mmcif/xf/4xf2.cif.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pdb-mmcif/ll/1ll8.cif.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pdb-mmcif/xf/6xfa.cif.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pdb-mmcif/o9/9o9b.cif.gz ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pdb-mmcif/vk/3vk5.cif.gz</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas2/users/wzc/datasets/wwpdb-mmcif/l1/20261101-v3</code>：存在；<code>/nas/nas3/users/wzc/datasets/wwpdb-mmcif/l1/20261102-targeted-v3</code>：存在；<code>/nas/nas5/users/wzc/datasets/wwpdb-mmcif/l1/20261102-schema-v2-scale-v3</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：—

</details>

<details>
<summary>zinc20-2d：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/2D/HF/HFEE.smi ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/2D/II/IIED.smi ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/2D/HF/HFED.smi ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/2D/HI/HIED.smi ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/2D/HE/HEED.smi ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/2D/CI/CIGE.smi ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/2D/JE/JEED.smi ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/2D/HG/HGEE.smi</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/l1-v3/f3/zinc20-2d</code>：存在；<code>/nas/nas2/users/wzc/datasets/zinc20-2d/l1/20261102-schema-v2-scale-slim-v1</code>：存在；<code>/nas/nas5/users/wzc/datasets/zinc20-2d/l1</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/zinc20-2d/l1/20261102-schema-v2-scale-slim-v1</code>；候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/zinc20-2d/l1</code>：199,416,884,123 B；仅已被替代部分可作为冗余，不能据此整批删除；标准底座 staging 副本 候选路径（存在）：<code>/nas/nas5/users/wzc/datasets/l1-v3-scale/f3-staging/units/l1/engine-v3</code>: 92,992,020,122 B  ；2026-11-13所选文件样本已发现元数据SHA不一致，按规则整组跳过，新增释放0 B；[反例](../../../../scratch/agents/20261113-t2-t14-10/retirement-metadata-closure.json)

</details>

<details>
<summary>zinc20-3d：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/3D/BD/ADRN/BDADRN.xad.sdf.gz ; /nas/nas3/jiaxianyan/RSI-BioMatrix-unpacked/data/zinc20-3d/EE/AERN/EEAERN.xam.sdf ; /nas/nas3/jiaxianyan/RSI-BioMatrix-unpacked/data/zinc20-3d/EF/AELO/EFAELO.xad.sdf ; /nas/nas3/jiaxianyan/RSI-BioMatrix-unpacked/data/zinc20-3d/EF/AEMN/EFAEMN.xag.sdf ; /nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/3D/EE/EERO/EEEERO.xab.sdf.gz ; /nas/nas3/jiaxianyan/RSI-BioMatrix-unpacked/data/zinc20-3d/GC/ADRO/GCADRO.xac.sdf ; /nas/nas3/jiaxianyan/RSI-BioMatrix-unpacked/data/zinc20-3d/GH/ADRN/GHADRN.xeu.sdf ; /nas/nas3/jiaxianyan/RSI-BioMatrix-unpacked/data/zinc20-3d/EE/ADRN/EEADRN.xeq.sdf</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas2/users/wzc/datasets/zinc20-3d/l1/20261101-v3</code>：存在；<code>/nas/nas5/users/wzc/datasets/zinc20-3d/l1/20261101-v3</code>：存在；<code>/nas/nas2/users/wzc/datasets/zinc20-3d/l1/20261103-source-events/input-61731f55ad6b3d50a406</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：现存历史来源 候选路径（存在）：<code>/nas/nas2/users/wzc/datasets/zinc20-3d/l1/20261103-source-events/input-61731f55ad6b3d50a406</code>：16,006 B；仅已被替代部分可作为冗余，不能据此整批删除

</details>

<details>
<summary>deepsol_original：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/deepsol_original/l1/20261113-t14-10</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载保留；逐文件path/bytes/SHA见底座source-provenance.json；登记及消费者检查前不删

</details>

<details>
<summary>nt_revised_splice：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/nt_revised_splice/l1/20261113-t14-10</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载保留；逐文件path/bytes/SHA见底座source-provenance.json；登记及消费者检查前不删

</details>

<details>
<summary>pubmedqa_pqaa：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/pubmedqa_pqaa/l1/20261113-t14-10</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载保留；逐文件path/bytes/SHA见底座source-provenance.json；登记及消费者检查前不删

</details>

<details>
<summary>rhea_reactions_20261113：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/rhea_reactions_20261113/l1/20261113-t14-10</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载保留；逐文件path/bytes/SHA见底座source-provenance.json；登记及消费者检查前不删

</details>

<details>
<summary>chebi_ontology_257：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/chebi_ontology_257/l1/20261113-t14-10</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载保留；逐文件path/bytes/SHA见底座source-provenance.json；登记及消费者检查前不删

</details>

<details>
<summary>sifts_chain_uniprot_20261108：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/sifts_chain_uniprot_20261108/l1/20261113-t14-10</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始下载保留；逐文件path/bytes/SHA见底座source-provenance.json；登记及消费者检查前不删

</details>

<details>
<summary>uniprot_idmapping_20261113：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/uniprot_idmapping_20261113/l1/20261113-t14-10</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：原始压缩文件保留6,273,418,743 B，path/SHA见source-provenance.json；正本登记/消费者门前不删

</details>

<details>
<summary>ensembl_grch38_release97_sharded：来源与范围</summary>

原件沿用底座表的历史来源口径；多目录仅展示首个明确目录，字节只计该目录的实测条目，不代表整个数据集。

来源字段：<code>未核</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas6/users/wzc/datasets/ensembl_grch38_release97_sharded/l1/20261113-t14-10</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-storage-base.md)

删除门控原文：T9 reference原件1,084,698,847 B保留；是当前依赖，不是冗余输入

</details>

<details>
<summary>afdb50-v3-cluster-mapping：来源与范围</summary>

额外未入 L1 来源，路径沿用原清单；指定字节证据无对应条目。

来源字段：<code>`/nas/nas3/jiaxianyan/RSI-BioMatrix-dedup-v1/afdb-cluster-reuse-v1/raw/` 下 `2-repId_isDark_nMem_repLen_avgLen_repPlddt_avgPlddt_LCAtaxId.tsv.gz`、`5-allmembers-repId-entryId-cluFlag-taxId.tsv.gz`、`7-AFDB50-repId_memId.tsv.gz`；同目录后续Parquet不在原件范围。</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas3/jiaxianyan/RSI-BioMatrix-dedup-v1/afdb-cluster-reuse-v1/raw/</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-name-map.csv)

</details>

<details>
<summary>alphafold-swiss-prot-cif-v4：来源与范围</summary>

额外未入 L1 来源，路径沿用原清单；指定字节证据无对应条目。

来源字段：<code>`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/afdb-common/swissprot_cif_v4`</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/afdb-common/swissprot_cif_v4</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-name-map.csv)

</details>

<details>
<summary>foldcomp-afdb-v4-d21m：来源与范围</summary>

额外未入 L1 来源，路径沿用原清单；指定字节证据无对应条目。

来源字段：<code>`/nas/nas7/lsz/external/foldcomp-afdb-v4-d21m-missing`</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas7/lsz/external/foldcomp-afdb-v4-d21m-missing</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-name-map.csv)

</details>

<details>
<summary>jaspar-2026-core：来源与范围</summary>

额外未入 L1 来源，路径沿用原清单；指定字节证据无对应条目。

来源字段：<code>`/nas/nas4/xdc/dna&amp;rna_data/xdc-cpt-v1/raw/jaspar-2026-core`</code>

候选位置（H100，stat 返回或超时未核）：<code>/nas/nas4/xdc/dna&amp;rna_data/xdc-cpt-v1/raw/jaspar-2026-core</code>：存在

[底表依据](../../../../maps/T2-l1-all-v3/L1-name-map.csv)

</details>

<a id="afdb50-作者-v3-聚类映射"></a>
<a id="biorxiv--europe-pmc"></a>
<a id="biorxiv-官方-api-摘要采集快照"></a>
<a id="crossdocked2020-v13"></a>
<a id="europe-pmc-biorxiv-有界-api-基准探针"></a>
<a id="jglaserbinding_affinity"></a>
<a id="l1-数据集总表"></a>
<a id="nas4-核酸目录中新增识别的原始来源"></a>
<a id="notes-afdb50-v3-cluster-mapping"></a>
<a id="notes-alphafold-swiss-prot-cif-v4"></a>
<a id="notes-bindingdb"></a>
<a id="notes-biolip3"></a>
<a id="notes-biorxiv-abstracts-api-partial"></a>
<a id="notes-biorxiv-europe-pmc"></a>
<a id="notes-biorxiv-europepmc-benchmark-probe"></a>
<a id="notes-crossdocked2020-v1-3"></a>
<a id="notes-finefineweb"></a>
<a id="notes-fineweb-edu-sample-10bt"></a>
<a id="notes-foldcomp-afdb-v4-d21m"></a>
<a id="notes-jaspar-2026-core"></a>
<a id="notes-jglaser-binding-affinity"></a>
<a id="notes-moltextnet"></a>
<a id="notes-nas4-supplemental"></a>
<a id="notes-open-alphaseq"></a>
<a id="notes-pcqm4mv2"></a>
<a id="notes-pes2o-v3"></a>
<a id="notes-pmc-common-pile"></a>
<a id="notes-pmc-oa-xml-txt-partial"></a>
<a id="notes-ppiref"></a>
<a id="notes-proteina-training-index"></a>
<a id="notes-pubchem-2d-sdf"></a>
<a id="notes-pubchem-3d"></a>
<a id="notes-pubchem-cid"></a>
<a id="notes-pubchem-description-text"></a>
<a id="notes-pubchem-monthly-sdf"></a>
<a id="notes-pubchemqc-jcim2017-b3lyp"></a>
<a id="notes-pubmed"></a>
<a id="notes-stitch"></a>
<a id="notes-uniprot-swiss-prot"></a>
<a id="notes-uniprot-trembl"></a>
<a id="notes-uniref50"></a>
<a id="notes-uspto-rxn-interleaved"></a>
<a id="notes-w1-nonprotein"></a>
<a id="notes-wwpdb-mmcif"></a>
<a id="notes-zinc20-2d"></a>
<a id="notes-zinc20-3d"></a>
<a id="pmc--common-pile"></a>
<a id="pmc-oa-官方-xmltxt部分采集"></a>
<a id="proteina-官方训练索引"></a>
<a id="pubchem-3d-单构象"></a>
<a id="pubchem-cid-辅助表"></a>
<a id="pubchem-全量-2d-sdf"></a>
<a id="pubchem-描述文本"></a>
<a id="pubchem-月度-sdf"></a>
<a id="w1-新落地的非蛋白原始来源"></a>
<a id="已退出来源"></a>
<a id="磁盘大小统计"></a>


<a id="cell"></a>

原页面：`data_lake/by-modality/cell.md`。


> 快照整理：2026-11-15 UTC；上游：[L1 存储底座](../../../../maps/T2-l1-all-v3/L1-storage-base.md)、[名称表](../../../../maps/T2-l1-all-v3/L1-name-map.csv)、[模态表](../../../../maps/T2-l1-all-v3/L1-by-modality.md)；[L2 表](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)；[L3 汇总](../../../../maps/T9-item-card/L3-asset-summary.md)、[T9](../../../../maps/T9-item-card/map.md)；[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)。仅转录既有证据，各层日期与分母见正文；未重算全量。

## 细胞与组学：L1→L4 状态

快照整理日期：2026-11-15 UTC。仅转录文件已有数字；来源观察日各自保留，不重算全量或跨层总数。

### L1 来源记录

模态归类来自 [L1-by-modality.md](../../../../maps/T2-l1-all-v3/L1-by-modality.md)（2026-11-14），逐来源记录数来自 [L1-storage-base.md](../../../../maps/T2-l1-all-v3/L1-storage-base.md)（2026-11-12 快照、在线核对至 2026-11-13）。登记量不是训练准入量。

独立模态 L1 条目数：未核。nas4-supplemental 是混合来源，不能把整组数量当作细胞数。

### L2 科学语义与证据

历史来源：[l2-coverage.csv](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)（任务书注明更新至 2026-11-04，原 CSV 无日期字段）。**最新 L2 条目数、覆盖与训练可用范围：未核。** 下表仅为历史证据，不能用来判断当前 live 覆盖；后续依据见 [L2 现状](../../../../data_lake/02-scientific-evidence/README.md#现状)。表中读取量可能包含多规则重复读取，证据行不是独立对象数；COVERED 不表示所有 L1 记录都逐条抽取。补充来源不改变 L1 原归类。

| 来源 | 读取 L1 条数 | 证据行数 | 文件原状态 |
|---|---|---|---|
| nas4-supplemental | 54719050045 | 371108012 | COVERED |

### L3 训练条目

来源：[L3-asset-summary.md](../../../../maps/T9-item-card/L3-asset-summary.md)（页首观察时间 2026-11-13T20:26:54Z，含后续条目但未逐行标注统一快照时间；本次按现存文件转录，T9 map 更新至 2026-11-15）。B 为正文、C 为追加段；以下保持各行分母，不能相加。

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---|---|---|
| 细胞/实验/run 摘要 | 71,974 | 未核 | 506 run-QC未进默认混合；无逐细胞正文 |

### L4 训练交付

来源：[delivery-100b-p3/coverage-source.csv](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/coverage-source.csv) 与 [README.md](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/README.md)。p3 仅用于稳定性及基础设施测试；表中 rows 为交付文档行，token 含 EOS。

无该模态独立 coverage 行；独立交付条目数未核。明确未导出的表示见下方差距，不把来源缺行推成全库为零。

交付边界：[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)（T10/T29 map 更新至 2026-11-15）确认 p2/p3 已交付，p4 尚未完成；T29 候选验证不等于 T9 准入或 L4 导出。逐来源表沿用 p3 冻结交付，不能与 p2 相加为独立库存。

### 与目标的差距

目标依据：[training-map.md](../../../../data_lake/design/training-map.md)。跨研究类型、状态与表达证据；L3 仅摘要，p3 细胞矩阵未导出。 尚无同一分母的目标条目数与逐层缺口量，数量差距未核。

### 未核项

- 各来源之间的实体重叠、全模态独立总数与最新生产进度未核。
- L2 读取量与 L1 快照口径不同的原因、L3 未列准入项未核。
- L4 p3 之外的交付、SFT 覆盖及目标能力实测未核。


<a id="material"></a>

原页面：`data_lake/by-modality/material.md`。


> 快照整理：2026-11-15 UTC；上游：[L1 存储底座](../../../../maps/T2-l1-all-v3/L1-storage-base.md)、[名称表](../../../../maps/T2-l1-all-v3/L1-name-map.csv)、[模态表](../../../../maps/T2-l1-all-v3/L1-by-modality.md)；[L2 表](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)；[L3 汇总](../../../../maps/T9-item-card/L3-asset-summary.md)、[T9](../../../../maps/T9-item-card/map.md)；[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)。仅转录既有证据，各层日期与分母见正文；未重算全量。

## 材料：L1→L4 状态

快照整理日期：2026-11-15 UTC。仅转录文件已有数字；来源观察日各自保留，不重算全量或跨层总数。

### L1 来源记录

模态归类来自 [L1-by-modality.md](../../../../maps/T2-l1-all-v3/L1-by-modality.md)（2026-11-14），逐来源记录数来自 [L1-storage-base.md](../../../../maps/T2-l1-all-v3/L1-storage-base.md)（2026-11-12 快照、在线核对至 2026-11-13）。登记量不是训练准入量。

| 来源 | 条目数（沿用原单位） | 登记状态 |
|---|---|---|
| matbench_dielectric | 底座 4,764 | Y |
| matbench_expt_gap | 底座 4,604 | Y |
| matbench_expt_is_metal | 底座 4,921 | Y |
| matbench_glass | 底座 5,680 | Y |
| matbench_jdft2d | 底座 636 | Y |
| matbench_log_gvrh | 底座 10,987 | Y |
| matbench_log_kvrh | 底座 10,987 | Y |
| matbench_mp_e_form | 底座 132,752 | Y |
| matbench_mp_gap | 底座 106,113 | Y |
| matbench_mp_is_metal | 底座 106,113 | Y |
| matbench_perovskites | 底座 18,928 | Y |
| matbench_phonons | 底座 1,265 | Y |
| matbench_steels | 底座 312 | Y |

### L2 科学语义与证据

历史来源：[l2-coverage.csv](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)（任务书注明更新至 2026-11-04，原 CSV 无日期字段）。**最新 L2 条目数、覆盖与训练可用范围：未核。** 下表仅为历史证据，不能用来判断当前 live 覆盖；后续依据见 [L2 现状](../../../../data_lake/02-scientific-evidence/README.md#现状)。表中读取量可能包含多规则重复读取，证据行不是独立对象数；COVERED 不表示所有 L1 记录都逐条抽取。补充来源不改变 L1 原归类。

该模态可直接转录的逐来源条目数：未核；文件未列明不能记作 0。

### L3 训练条目

来源：[L3-asset-summary.md](../../../../maps/T9-item-card/L3-asset-summary.md)（页首观察时间 2026-11-13T20:26:54Z，含后续条目但未逐行标注统一快照时间；本次按现存文件转录，T9 map 更新至 2026-11-15）。B 为正文、C 为追加段；以下保持各行分母，不能相加。

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---|---|---|
| Matbench 默认 fold0 | 未核（构建量） | 217,284 | 各 fold 为替换视图，不取 train 并集；数量来自该文件正文 |

### L4 训练交付

来源：[delivery-100b-p3/coverage-source.csv](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/coverage-source.csv) 与 [README.md](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/README.md)。p3 仅用于稳定性及基础设施测试；表中 rows 为交付文档行，token 含 EOS。

| 交付模态 | 来源 | 文档行数 | 含 EOS token |
|---|---|---|---|
| material | matbench_dielectric | 1766 | 3935007 |
| material | matbench_expt_gap | 2916 | 114855 |
| material | matbench_expt_is_metal | 3182 | 120803 |
| material | matbench_glass | 4544 | 162981 |
| material | matbench_jdft2d | 508 | 662120 |
| material | matbench_log_gvrh | 4326 | 4969498 |
| material | matbench_log_kvrh | 4326 | 4969839 |
| material | matbench_mp_e_form | 74090 | 266831092 |
| material | matbench_mp_gap | 52692 | 197630959 |
| material | matbench_mp_is_metal | 52692 | 197294295 |
| material | matbench_perovskites | 15142 | 12590252 |
| material | matbench_phonons | 851 | 886001 |
| material | matbench_steels | 249 | 31670 |

交付边界：[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)（T10/T29 map 更新至 2026-11-15）确认 p2/p3 已交付，p4 尚未完成；T29 候选验证不等于 T9 准入或 L4 导出。逐来源表沿用 p3 冻结交付，不能与 p2 相加为独立库存。

### 与目标的差距

目标依据：[training-map.md](../../../../data_lake/design/training-map.md)。能量与成相、电子与光学、力学与热学；p3 材料是文本化结构/组成 JSON，非 ADT 张量。 尚无同一分母的目标条目数与逐层缺口量，数量差距未核。

### 未核项

- 各来源之间的实体重叠、全模态独立总数与最新生产进度未核。
- L2 读取量与 L1 快照口径不同的原因、L3 未列准入项未核。
- L4 p3 之外的交付、SFT 覆盖及目标能力实测未核。


<a id="mixed"></a>

原页面：`data_lake/by-modality/mixed.md`。


> 快照整理：2026-11-15 UTC；上游：[L1 存储底座](../../../../maps/T2-l1-all-v3/L1-storage-base.md)、[名称表](../../../../maps/T2-l1-all-v3/L1-name-map.csv)、[模态表](../../../../maps/T2-l1-all-v3/L1-by-modality.md)；[L2 表](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)；[L3 汇总](../../../../maps/T9-item-card/L3-asset-summary.md)、[T9](../../../../maps/T9-item-card/map.md)；[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)。仅转录既有证据，各层日期与分母见正文；未重算全量。

## 混合来源：L1→L4 状态

快照整理日期：2026-11-15 UTC。仅转录文件已有数字；来源观察日各自保留，不重算全量或跨层总数。

### L1 来源记录

模态归类来自 [L1-by-modality.md](../../../../maps/T2-l1-all-v3/L1-by-modality.md)（2026-11-14），逐来源记录数来自 [L1-storage-base.md](../../../../maps/T2-l1-all-v3/L1-storage-base.md)（2026-11-12 快照、在线核对至 2026-11-13）。登记量不是训练准入量。

| 来源 | 条目数（沿用原单位） | 登记状态 |
|---|---|---|
| nas4-supplemental | 来源目录逻辑总数 54,676,100,523<br>已登记 52,207,043,781<br>尾部2 248,250,337<br>FASTQ5已登记 candidate5-core46 1,742,295,424 | Y（candidate5-core46 已上线所列 FASTQ5；MTX 尾部2 已随 slot3 上线） |
| w1-nonprotein | 来源目录逻辑总数 391,908,165 | N |

### L2 科学语义与证据

历史来源：[l2-coverage.csv](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)（任务书注明更新至 2026-11-04，原 CSV 无日期字段）。**最新 L2 条目数、覆盖与训练可用范围：未核。** 下表仅为历史证据，不能用来判断当前 live 覆盖；后续依据见 [L2 现状](../../../../data_lake/02-scientific-evidence/README.md#现状)。表中读取量可能包含多规则重复读取，证据行不是独立对象数；COVERED 不表示所有 L1 记录都逐条抽取。补充来源不改变 L1 原归类。

| 来源 | 读取 L1 条数 | 证据行数 | 文件原状态 |
|---|---|---|---|
| nas4-supplemental | 54719050045 | 371108012 | COVERED |
| w1-nonprotein | 399485013 | 1655797511 | COVERED |
| source-2057c99a8d47 | 23592042 | 47184084 | COVERED |
| source-88504af8f2ce | 261412 | 824859 | COVERED |

### L3 训练条目

来源：[L3-asset-summary.md](../../../../maps/T9-item-card/L3-asset-summary.md)（页首观察时间 2026-11-13T20:26:54Z，含后续条目但未逐行标注统一快照时间；本次按现存文件转录，T9 map 更新至 2026-11-15）。B 为正文、C 为追加段；以下保持各行分母，不能相加。

独立模态包的条目数及准入数：未核；混合来源需按视图区分，不能把来源表整组数当作条目数。

### L4 训练交付

来源：[delivery-100b-p3/coverage-source.csv](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/coverage-source.csv) 与 [README.md](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/README.md)。p3 仅用于稳定性及基础设施测试；表中 rows 为交付文档行，token 含 EOS。

无该模态独立 coverage 行；独立交付条目数未核。明确未导出的表示见下方差距，不把来源缺行推成全库为零。

交付边界：[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)（T10/T29 map 更新至 2026-11-15）确认 p2/p3 已交付，p4 尚未完成；T29 候选验证不等于 T9 准入或 L4 导出。逐来源表沿用 p3 冻结交付，不能与 p2 相加为独立库存。

### 与目标的差距

目标依据：[training-map.md](../../../../data_lake/design/training-map.md)。逐来源拆清表示、条件及模态配对；聚合组物理重叠，不能跨行求和。 尚无同一分母的目标条目数与逐层缺口量，数量差距未核。

### 未核项

- 各来源之间的实体重叠、全模态独立总数与最新生产进度未核。
- L2 读取量与 L1 快照口径不同的原因、L3 未列准入项未核。
- L4 p3 之外的交付、SFT 覆盖及目标能力实测未核。


<a id="molecule"></a>

原页面：`data_lake/by-modality/molecule.md`。


> 快照整理：2026-11-15 UTC；上游：[L1 存储底座](../../../../maps/T2-l1-all-v3/L1-storage-base.md)、[名称表](../../../../maps/T2-l1-all-v3/L1-name-map.csv)、[模态表](../../../../maps/T2-l1-all-v3/L1-by-modality.md)；[L2 表](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)；[L3 汇总](../../../../maps/T9-item-card/L3-asset-summary.md)、[T9](../../../../maps/T9-item-card/map.md)；[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)。仅转录既有证据，各层日期与分母见正文；未重算全量。

## 分子：L1→L4 状态

快照整理日期：2026-11-15 UTC。仅转录文件已有数字；来源观察日各自保留，不重算全量或跨层总数。

### L1 来源记录

模态归类来自 [L1-by-modality.md](../../../../maps/T2-l1-all-v3/L1-by-modality.md)（2026-11-14），逐来源记录数来自 [L1-storage-base.md](../../../../maps/T2-l1-all-v3/L1-storage-base.md)（2026-11-12 快照、在线核对至 2026-11-13）。登记量不是训练准入量。

| 来源 | 条目数（沿用原单位） | 登记状态 |
|---|---|---|
| pcqm4mv2 | 来源目录逻辑总数 3,378,606<br>已登记 3,378,606 | Y |
| pubchem-2d-sdf | 来源目录逻辑总数 125,235,284<br>已登记 125,234,916 | Y |
| pubchem-3d | 来源目录逻辑总数 147,096,740<br>已登记 147,089,609 | Y |
| pubchem-monthly-sdf | 来源目录逻辑总数 162,624<br>已登记 169,344 | Y |
| zinc20-3d | 来源目录逻辑总数 810,395,544<br>已登记 810,395,542 | Y |

### L2 科学语义与证据

历史来源：[l2-coverage.csv](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)（任务书注明更新至 2026-11-04，原 CSV 无日期字段）。**最新 L2 条目数、覆盖与训练可用范围：未核。** 下表仅为历史证据，不能用来判断当前 live 覆盖；后续依据见 [L2 现状](../../../../data_lake/02-scientific-evidence/README.md#现状)。表中读取量可能包含多规则重复读取，证据行不是独立对象数；COVERED 不表示所有 L1 记录都逐条抽取。补充来源不改变 L1 原归类。

| 来源 | 读取 L1 条数 | 证据行数 | 文件原状态 |
|---|---|---|---|
| pcqm4mv2 | 3378606 | 13514416 | COVERED |
| pubchem-2d-sdf | 124664574 | 495023865 | COVERED |
| pubchem-3d | 101868439 | 305605317 | COVERED |
| pubchem-monthly-sdf | 159264 | 637056 | COVERED |
| zinc20-3d | 810395542 | 774777185 | COVERED |
| zinc20-2d | 1930310026 | 3860619985 | COVERED |
| pubchem-cid | 667549382 | 792213588 | COVERED |
| pubchemqc-jcim2017-b3lyp | 3982424 | 63176898 | COVERED |
| uspto-rxn-interleaved | 1588709 | 27644363 | COVERED |
| moltextnet | 2474584 | 4949168 | COVERED |
| source-995e05b92c35 | 113986 | 9513838 | COVERED |

### L3 训练条目

来源：[L3-asset-summary.md](../../../../maps/T9-item-card/L3-asset-summary.md)（页首观察时间 2026-11-13T20:26:54Z，含后续条目但未逐行标注统一快照时间；本次按现存文件转录，T9 map 更新至 2026-11-15）。B 为正文、C 为追加段；以下保持各行分母，不能相加。

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---|---|---|
| 化合物 B（含T15替换） | 124,637,872 | 未核 | 12187旧条目保留；T15替换不是新增1.246亿实体 |
| ZINC20 B | 1,884,016,434 | 未核 | 跨PubChem/旧ZINC别名已排除；不是原始行总量 |
| 小分子/数值刻面 T11 | 398,296 | 未核 | 主304039；QM补丁94257待协议核验 |
| STITCH 化合物替换 | 68,671 | 未核 | 替换化合物正文，不能再加实体数 |
| QM 构象 C | 1,211,861 | 未核 | 附着旧化合物；只含重原子坐标 |
| 定义 B / 注释 C | 132,942 B + 322,308 C | 未核 | 注释C复用既有CID；不可算新化合物 |


同一资产汇总的后续包（沿用该文件时间边界，逐包列示）：

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---:|---:|---|
| [T43-BH](../../../experiments/maps/T9-item-card/tickets/43-new-source-intake/report.md) | 3,955 | 2,702 | 新来源配方/反应或坐标视图；与旧实体重叠未核，不合计 |
| [T43-SM](../../../experiments/maps/T9-item-card/tickets/43-new-source-intake/report.md) | 5,760 | 3,956 | 新来源配方/反应或坐标视图；与旧实体重叠未核，不合计 |
| [T43-rmd17_2020](../../../experiments/maps/T9-item-card/tickets/43-new-source-intake/report.md) | 10,000 | 10,000 | 新来源配方/反应或坐标视图；与旧实体重叠未核，不合计 |
| [T44-rhea B](../../../experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 76,020 | 75,978 | 新来源配方/反应或坐标视图；与旧实体重叠未核，不合计 |
| [T44-chebi B](../../../experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 219,121 | 209,845 | 新来源配方/反应或坐标视图；与旧实体重叠未核，不合计 |

### L4 训练交付

来源：[delivery-100b-p3/coverage-source.csv](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/coverage-source.csv) 与 [README.md](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/README.md)。p3 仅用于稳定性及基础设施测试；表中 rows 为交付文档行，token 含 EOS。

| 交付模态 | 来源 | 文档行数 | 含 EOS token |
|---|---|---|---|
| small_molecule | chebi20 | 26257 | 4721227 |
| small_molecule | zinc20-2d | 18140432 | 2848269794 |

交付边界：[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)（T10/T29 map 更新至 2026-11-15）确认 p2/p3 已交付，p4 尚未完成；T29 候选验证不等于 T9 准入或 L4 导出。逐来源表沿用 p3 冻结交付，不能与 p2 相加为独立库存。

### 与目标的差距

目标依据：[training-map.md](../../../../data_lake/design/training-map.md)。物化性质、毒性与活性、反应条件与产率；分子3D、反应在 p3 明确未导出。 尚无同一分母的目标条目数与逐层缺口量，数量差距未核。

### 未核项

- 各来源之间的实体重叠、全模态独立总数与最新生产进度未核。
- L2 读取量与 L1 快照口径不同的原因、L3 未列准入项未核。
- L4 p3 之外的交付、SFT 覆盖及目标能力实测未核。


<a id="nucleic-acid"></a>

原页面：`data_lake/by-modality/nucleic-acid.md`。


> 快照整理：2026-11-15 UTC；上游：[L1 存储底座](../../../../maps/T2-l1-all-v3/L1-storage-base.md)、[名称表](../../../../maps/T2-l1-all-v3/L1-name-map.csv)、[模态表](../../../../maps/T2-l1-all-v3/L1-by-modality.md)；[L2 表](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)；[L3 汇总](../../../../maps/T9-item-card/L3-asset-summary.md)、[T9](../../../../maps/T9-item-card/map.md)；[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)。仅转录既有证据，各层日期与分母见正文；未重算全量。

## 核酸序列：L1→L4 状态

快照整理日期：2026-11-15 UTC。仅转录文件已有数字；来源观察日各自保留，不重算全量或跨层总数。

### L1 来源记录

模态归类来自 [L1-by-modality.md](../../../../maps/T2-l1-all-v3/L1-by-modality.md)（2026-11-14），逐来源记录数来自 [L1-storage-base.md](../../../../maps/T2-l1-all-v3/L1-storage-base.md)（2026-11-12 快照、在线核对至 2026-11-13）。登记量不是训练准入量。

| 来源 | 条目数（沿用原单位） | 登记状态 |
|---|---|---|
| genomicbenchmarks_human_nontata_promoters_v0 | 底座 36,131 | Y |
| nt_revised_splice | 90,000 | N |
| ensembl_grch38_release97_sharded | 54,640物理片段（593序列） | N |

### L2 科学语义与证据

历史来源：[l2-coverage.csv](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)（任务书注明更新至 2026-11-04，原 CSV 无日期字段）。**最新 L2 条目数、覆盖与训练可用范围：未核。** 下表仅为历史证据，不能用来判断当前 live 覆盖；后续依据见 [L2 现状](../../../../data_lake/02-scientific-evidence/README.md#现状)。表中读取量可能包含多规则重复读取，证据行不是独立对象数；COVERED 不表示所有 L1 记录都逐条抽取。补充来源不改变 L1 原归类。

| 来源 | 读取 L1 条数 | 证据行数 | 文件原状态 |
|---|---|---|---|
| rna-ensembles | 37888389 | 100794 | COVERED |
| nas4-supplemental | 54719050045 | 371108012 | COVERED |

### L3 训练条目

来源：[L3-asset-summary.md](../../../../maps/T9-item-card/L3-asset-summary.md)（页首观察时间 2026-11-13T20:26:54Z，含后续条目但未逐行标注统一快照时间；本次按现存文件转录，T9 map 更新至 2026-11-15）。B 为正文、C 为追加段；以下保持各行分母，不能相加。

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---|---|---|
| 基因/RNA B（合并后） | 38,845,693 | 未核 | 替换旧包；8058824合并成员无独立正文 |
| T43-D-PROMOTER | 27,097 | 27,097 | 本组HOLD 0；"27097 existing promoter logical IDs; alternative body view, never add to old coordinate view" |
| T43-D-SPLICE | 30,000 | 30,000 | 本组HOLD 0；"30000 row identities;29862 native names;29858 distinct sequence/body hashes" |
| Ensembl97原生DNA分片 B | 54,640 | 54,640 | a/b/c=0；全N不是新增硬排除；51105全N分片；3535含非N；3910不同正文hash、50730重复超额；593来源序列非独立基因组；包含benchmark子窗口可能，未证明窗口隔离；promoter定位附件不算新正文 |


同一资产汇总的后续包（沿用该文件时间边界，逐包列示）：

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---:|---:|---|
| [T44-splice_sites_all B](../../../experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 30,000 | 30,000 | 来源行身份与序列/正文唯一性不同，不与旧剪接视图相加 |
| [T44-splice_sites_donors B](../../../experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 30,000 | 30,000 | 来源行身份与序列/正文唯一性不同，不与旧剪接视图相加 |

### L4 训练交付

来源：[delivery-100b-p3/coverage-source.csv](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/coverage-source.csv) 与 [README.md](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/README.md)。p3 仅用于稳定性及基础设施测试；表中 rows 为交付文档行，token 含 EOS。

| 交付模态 | 来源 | 文档行数 | 含 EOS token |
|---|---|---|---|
| dna_coordinate_annotation | genomicbenchmarks_human_nontata_promoters_v0 | 27097 | 2593097 |
| rna | nas4-supplemental | 6499801 | 2649278305 |

交付边界：[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)（T10/T29 map 更新至 2026-11-15）确认 p2/p3 已交付，p4 尚未完成；T29 候选验证不等于 T9 准入或 L4 导出。逐来源表沿用 p3 冻结交付，不能与 p2 相加为独立库存。

### 与目标的差距

目标依据：[training-map.md](../../../../data_lake/design/training-map.md)。调控元件、剪接、结合与翻译调控；p3 的 DNA 坐标注释不是 DNA 序列，DNA 序列未导出。 尚无同一分母的目标条目数与逐层缺口量，数量差距未核。

### 未核项

- 各来源之间的实体重叠、全模态独立总数与最新生产进度未核。
- L2 读取量与 L1 快照口径不同的原因、L3 未列准入项未核。
- L4 p3 之外的交付、SFT 覆盖及目标能力实测未核。


<a id="protein"></a>

原页面：`data_lake/by-modality/protein.md`。


> 快照整理：2026-11-15 UTC；上游：[L1 存储底座](../../../../maps/T2-l1-all-v3/L1-storage-base.md)、[名称表](../../../../maps/T2-l1-all-v3/L1-name-map.csv)、[模态表](../../../../maps/T2-l1-all-v3/L1-by-modality.md)；[L3 汇总](../../../../maps/T9-item-card/L3-asset-summary.md)、[T9](../../../../maps/T9-item-card/map.md)；[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)；[T31](../../../../maps/T31-pdb-verifiable-spatial-tasks/map.md)。仅转录既有证据，各层日期与分母见正文；未重算全量。

## 蛋白：L1→L4 状态

目标是序列、功能、结构及相互作用理解；来源登记、正文构建、训练准入和编码交付分别计量。

### L1 来源记录

[L1 模态表](../../../../maps/T2-l1-all-v3/L1-by-modality.md)（2026-11-14）在90个字面标识中列蛋白序列3行、已登记3行；这不包含全部蛋白关联混合来源。[存储底座](../../../../maps/T2-l1-all-v3/L1-storage-base.md)盘点为2026-11-12，在线核对至11-13，逐来源数如下；不可跨来源相加。

| 来源 | 底座表条数 | 口径 |
|---|---:|---|
| uniprot-swiss-prot | 575,748 | 来源记录 |
| uniprot-trembl | 149,430,635 | 来源记录 |
| uniref50 | 38,840,027 | 代表序列记录；与UniProt重叠 |
| wwpdb-mmcif | 268,332 | 底座逻辑记录；不是实验结构条目数 |

[结构页](../../../../data_lake/by-modality/structure.md)保留结构/复合物登记；[数据集总表](../../../../data_lake/01-source-records/datasets.md)保留其他关联来源。[T31](../../../../maps/T31-pdb-verifiable-spatial-tasks/map.md)的11-15盘点另报259,346个wwPDB原子级条目、93.6%有SIFTS映射，与268,332逻辑记录不是同一分母。

### L2 科学语义与证据

最新证据行数、独立蛋白数及当前live覆盖：**未核**。[l2-coverage.csv](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)仅为任务书指定的11-04历史范围（CSV原文无日期）；不能据COVERED断言全部L1已处理。来源内字段、跨源候选和查询副本分别看[L2现状](../../../../data_lake/02-scientific-evidence/README.md#现状)，不以旧读取量计算当前覆盖率。

### L3 训练条目

来源：[L3资产汇总](../../../../maps/T9-item-card/L3-asset-summary.md)，页首观察时间2026-11-13T20:26:54Z，包含未单列统一日期的后续准入修订；[T9 map](../../../../maps/T9-item-card/map.md)更新至11-15。旧HANDOFF的GO全部HOLD及早期BioLiP/PDBbind数已被汇总中的准入修订替代。

| 包/视图 | 已建条目或追加段 | 当前汇总准入 | 边界 |
|---|---:|---:|---|
| 蛋白 B | 150,006,383 | 未核（整包） | 替换既有ID；不是新增蛋白并集 |
| wwPDB结构 B | 257,681 | 未核（整包） | 文本正文/坐标，不代表已编码进p3 |
| BioLiP | 512,082 | 482,557 | 准入追加撤回后数，余29,525 |
| PDBbind原文注释 C | 157,597 | 157,597 | 追加到既有结构B，不能算新增结构 |
| GO七批追加候选 | 1,313,255 | 1,313,255 | 790条taxon未附着；不是新增基础蛋白 |

关系/测量页与基础蛋白重叠未核；没有全模态可相加的唯一条目总数。


同一资产汇总的后续包（沿用该文件时间边界，逐包列示）：

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---:|---:|---|
| [T43-deepfri_ec_202004](../../../experiments/maps/T9-item-card/tickets/43-new-source-intake/report.md) | 15,551 | 12,689 | 来源标签/注释或追加视图；与基础蛋白并集未核；C未附着不等于新增蛋白 |
| [T43-deepfri_go_20190618](../../../experiments/maps/T9-item-card/tickets/43-new-source-intake/report.md) | 29,902 | 26,497 | 来源标签/注释或追加视图；与基础蛋白并集未核；C未附着不等于新增蛋白 |
| [T43-deeploc1_original](../../../experiments/maps/T9-item-card/tickets/43-new-source-intake/report.md) | 11,231 | 10,502 | 来源标签/注释或追加视图；与基础蛋白并集未核；C未附着不等于新增蛋白 |
| [T44-deepsol B](../../../experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 62,478 | 60,363 | 来源标签/注释或追加视图；与基础蛋白并集未核；C未附着不等于新增蛋白 |
| [T44-EC_prior_scope_correction B](../../../experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 2 | 1 | 来源标签/注释或追加视图；与基础蛋白并集未核；C未附着不等于新增蛋白 |
| [T44-ipr_go C-unbound](../../../experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 29,991 | 29,991 | 来源标签/注释或追加视图；与基础蛋白并集未核；C未附着不等于新增蛋白 |
| [T44-ipr_tree C-unbound](../../../experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 9,677 | 9,677 | 来源标签/注释或追加视图；与基础蛋白并集未核；C未附着不等于新增蛋白 |
| [T44-intact_negative C-unbound](../../../experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 930 | 930 | 来源标签/注释或追加视图；与基础蛋白并集未核；C未附着不等于新增蛋白 |
| [T44-go_gap B](../../../experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 59 | 59 | 来源标签/注释或追加视图；与基础蛋白并集未核；C未附着不等于新增蛋白 |

### L4 训练交付

[T10交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)与11-15 map确认100B p3为86,120,832文档、100,086,123,240含EOS tokens；仅供稳定性和基础设施测试。[p3交付README](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/README.md)列protein含EOS tokens为2,350,953,500、占2.348931%，未导出蛋白3D坐标。

| p3来源 | 文档行数 | 含EOS tokens |
|---|---:|---:|
| biolip3 | 482557 | 112853428 |
| uniprot-swiss-prot | 4524 | 1444243 |
| uniprot-trembl | 6495277 | 2236655829 |

逐来源数直接来自[p3覆盖表](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/coverage-source.csv)；冻结交付文件未单列观察时间，11-15交付状态由T10 map交叉确认。未自行求和或外推其他批次。

### 与目标的差距

- p3序列/注释交付不等于3D结构理解交付；p4未完成范围已交蛋白desk，不能再写“未回复”。
- [T29](../../../../maps/T29-benchmark-data-build/map.md)已明确蛋白3D训练表示依赖T17-07；候选坐标验证不替代表示适配或T9准入，最新准入总数未核。
- [T31](../../../../maps/T31-pdb-verifiable-spatial-tasks/map.md)在建残基接触、暴露、二级结构、结合及界面任务；下载交接不等于L1验收，接口回执仍非READY。最终训练条目/token数未核，不把目标数量写成完成量。
- [蛋白原盘点](../../../../scratch/desk/protein-data-inventory.md)未单列快照日期，旧GO/3D进度不作现状；机构/首发年未经来源核实，不在本页复述。
- 缺同分母目标条目数，数量差距未核；能力实测未核。


<a id="structure"></a>

原页面：`data_lake/by-modality/structure.md`。


> 快照整理：2026-11-15 UTC；上游：[L1 存储底座](../../../../maps/T2-l1-all-v3/L1-storage-base.md)、[名称表](../../../../maps/T2-l1-all-v3/L1-name-map.csv)、[模态表](../../../../maps/T2-l1-all-v3/L1-by-modality.md)；[L2 表](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)；[L3 汇总](../../../../maps/T9-item-card/L3-asset-summary.md)、[T9](../../../../maps/T9-item-card/map.md)；[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)。仅转录既有证据，各层日期与分母见正文；未重算全量。

## 结构与复合物：L1→L4 状态

快照整理日期：2026-11-15 UTC。仅转录文件已有数字；来源观察日各自保留，不重算全量或跨层总数。

### L1 来源记录

模态归类来自 [L1-by-modality.md](../../../../maps/T2-l1-all-v3/L1-by-modality.md)（2026-11-14），逐来源记录数来自 [L1-storage-base.md](../../../../maps/T2-l1-all-v3/L1-storage-base.md)（2026-11-12 快照、在线核对至 2026-11-13）。登记量不是训练准入量。

| 来源 | 条目数（沿用原单位） | 登记状态 |
|---|---|---|
| biolip3 | 来源目录逻辑总数 2,764,989<br>已登记 2,852,810<br>docblock 520,167 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| crossdocked2020-v1-3 | 来源目录逻辑总数 379,871,366<br>已登记 97,169,633<br>docblock 331,058,164 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| crossdocked2020-v1-3--ppiref | 来源目录逻辑总数 447,299<br>已登记 157,316<br>docblock 289,983 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| pdbbind | 来源目录逻辑总数 339,572<br>已登记 147,541<br>docblock 256,080 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| ppiref | 来源目录逻辑总数 4,543,865<br>已登记 4,763,030 | Y |
| wwpdb-mmcif | 来源目录逻辑总数 268,332<br>已登记 268,332 | Y |

### L2 科学语义与证据

历史来源：[l2-coverage.csv](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)（任务书注明更新至 2026-11-04，原 CSV 无日期字段）。**最新 L2 条目数、覆盖与训练可用范围：未核。** 下表仅为历史证据，不能用来判断当前 live 覆盖；后续依据见 [L2 现状](../../../../data_lake/02-scientific-evidence/README.md#现状)。表中读取量可能包含多规则重复读取，证据行不是独立对象数；COVERED 不表示所有 L1 记录都逐条抽取。补充来源不改变 L1 原归类。

| 来源 | 读取 L1 条数 | 证据行数 | 文件原状态 |
|---|---|---|---|
| biolip3 | 989058 | 15707282 | COVERED |
| crossdocked2020-v1-3 | 426049339 | 587547774 | COVERED |
| crossdocked2020-v1-3--ppiref | 447299 | 1668086 | COVERED |
| pdbbind | 339572 | 384085 | COVERED |
| ppiref | 4543865 | 12262665 | COVERED |
| wwpdb-mmcif | 536664 | 8854574 | COVERED |

### L3 训练条目

来源：[L3-asset-summary.md](../../../../maps/T9-item-card/L3-asset-summary.md)（页首观察时间 2026-11-13T20:26:54Z，含后续条目但未逐行标注统一快照时间；本次按现存文件转录，T9 map 更新至 2026-11-15）。B 为正文、C 为追加段；以下保持各行分母，不能相加。

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---|---|---|
| wwPDB 结构 B | 257,681 | 未核 | 后续结构C段附着本包 |
| 结构/复合物/坐标 C 主带 | 62,579,913 | 未核 | 六来源账本口径；附着蛋白/化合物/结构 |
| 额外坐标 hash bands C | 103,939,389 | 未核 | 共享基础实体，来源分母不得重加 |
| PDBbind 原文注释 C追加 | 157,597 | 157,597 | 仅三硬排除；余0；T41旧HOLD全保留；追加既有结构B；不得当157597新结构加到旧包 |


同一资产汇总的后续包（沿用该文件时间边界，逐包列示）：

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---:|---:|---|
| [T44-sifts C-bound](../../../experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 242,723 | 242,723 | 附着既有PDB基础条目，原生链/区间映射，不产生新坐标或基础实体 |

### L4 训练交付

来源：[delivery-100b-p3/coverage-source.csv](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/coverage-source.csv) 与 [README.md](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/README.md)。p3 仅用于稳定性及基础设施测试；表中 rows 为交付文档行，token 含 EOS。

无该模态独立 coverage 行；独立交付条目数未核。明确未导出的表示见下方差距，不把来源缺行推成全库为零。

交付边界：[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)（T10/T29 map 更新至 2026-11-15）确认 p2/p3 已交付，p4 尚未完成；T29 候选验证不等于 T9 准入或 L4 导出。逐来源表沿用 p3 冻结交付，不能与 p2 相加为独立库存。

### 与目标的差距

目标依据：[training-map.md](../../../../data_lake/design/training-map.md)。结构作为理解输入；p3 未导出蛋白/分子3D坐标，C追加段未独立导出。 尚无同一分母的目标条目数与逐层缺口量，数量差距未核。

### 未核项

- 各来源之间的实体重叠、全模态独立总数与最新生产进度未核。
- L2 读取量与 L1 快照口径不同的原因、L3 未列准入项未核。
- L4 p3 之外的交付、SFT 覆盖及目标能力实测未核。


<a id="text"></a>

原页面：`data_lake/by-modality/text.md`。


> 快照整理：2026-11-15 UTC；上游：[L1 存储底座](../../../../maps/T2-l1-all-v3/L1-storage-base.md)、[名称表](../../../../maps/T2-l1-all-v3/L1-name-map.csv)、[模态表](../../../../maps/T2-l1-all-v3/L1-by-modality.md)；[L2 表](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)；[L3 汇总](../../../../maps/T9-item-card/L3-asset-summary.md)、[T9](../../../../maps/T9-item-card/map.md)；[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)。仅转录既有证据，各层日期与分母见正文；未重算全量。

## 文本、对话与代码：L1→L4 状态

快照整理日期：2026-11-15 UTC。仅转录文件已有数字；来源观察日各自保留，不重算全量或跨层总数。

### L1 来源记录

模态归类来自 [L1-by-modality.md](../../../../maps/T2-l1-all-v3/L1-by-modality.md)（2026-11-14），逐来源记录数来自 [L1-storage-base.md](../../../../maps/T2-l1-all-v3/L1-storage-base.md)（2026-11-12 快照、在线核对至 2026-11-13）。登记量不是训练准入量。

| 来源 | 条目数（沿用原单位） | 登记状态 |
|---|---|---|
| HuggingFaceH4--no_robots | 已登记 9,500 | Y |
| SWE-bench--SWE-smith-py | 已登记 50,928 | Y |
| SWE-bench--SWE-smith-trajectories | 已登记 24,120 | Y |
| allenai--Dolci-Instruct-SFT | 已登记 2,152,352 | Y |
| allenai--tulu-3-sft-mixture | 已登记 939,583 | Y |
| biorxiv-abstracts-api-partial | 来源目录逻辑总数 480,700<br>已登记 480,700 | Y |
| biorxiv-europe-pmc | 来源目录逻辑总数 349,422<br>已登记 349,422 | Y |
| biorxiv-europepmc-benchmark-probe | 来源目录逻辑总数 10,082<br>已登记 10,082 | Y |
| finefineweb | 来源目录逻辑总数 521,777,947<br>已登记 521,777,947 | Y |
| fineweb-edu-sample-10bt | 来源目录逻辑总数 9,672,101<br>已登记 9,672,101 | Y |
| google-research-datasets--mbpp | 已登记 494 | Y |
| nvidia--Nemotron-Agentic-v1 | 已登记 335,142 | Y |
| open-r1--OpenR1-Math-220k | 已登记 20 | Y |
| open-thoughts--OpenThoughts-Agent-RL-5K | 已登记 10 | Y |
| open-thoughts--OpenThoughts-Agent-SFT-100K | 已登记 20 | Y |
| open-thoughts--OpenThoughts-Agent-SFT-ColdStartForRL-10K | 已登记 20 | Y |
| open-thoughts--OpenThoughts3-1.2M | 已登记 200 | Y |
| openai--grade-school-math | 已登记 7,473 | Y |
| pes2o-v3 | 来源目录逻辑总数 45,200,821<br>已登记 45,200,821 | Y |
| pmc-common-pile | 来源目录逻辑总数 4,068,867<br>已登记 4,068,867 | Y |
| pmc-oa-xml-txt-partial | 来源目录逻辑总数 318,669<br>已登记 318,669 | Y |
| pubchem-description-text | 来源目录逻辑总数 430,202<br>已登记 430,202 | Y |
| pubmed | 来源目录逻辑总数 63,797,280<br>已登记 45,369,494<br>docblock 18,427,786 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| pubmedqa_pqal | 底座 1,000 | Y |
| source-2057c99a8d47 | 来源目录逻辑总数 23,592,042<br>表格底座 23,592,042 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-ccf889fe6089 | 来源目录逻辑总数 1,253,230 | N |
| pubmedqa_pqaa | 211,269 | N |

### L2 科学语义与证据

历史来源：[l2-coverage.csv](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)（任务书注明更新至 2026-11-04，原 CSV 无日期字段）。**最新 L2 条目数、覆盖与训练可用范围：未核。** 下表仅为历史证据，不能用来判断当前 live 覆盖；后续依据见 [L2 现状](../../../../data_lake/02-scientific-evidence/README.md#现状)。表中读取量可能包含多规则重复读取，证据行不是独立对象数；COVERED 不表示所有 L1 记录都逐条抽取。补充来源不改变 L1 原归类。

| 来源 | 读取 L1 条数 | 证据行数 | 文件原状态 |
|---|---|---|---|
| biorxiv-abstracts-api-partial | 480700 | 6991490 | COVERED |
| biorxiv-europe-pmc | 349422 | 2443229 | COVERED |
| biorxiv-europepmc-benchmark-probe | 10082 | 70280 | COVERED |
| finefineweb | 521777947 | 0 | COVERED |
| fineweb-edu-sample-10bt | 9672101 | 67704707 | COVERED |
| pes2o-v3 | 90401642 | 428844520 | COVERED |
| pmc-common-pile | 8137734 | 28482069 | COVERED |
| pmc-oa-xml-txt-partial | 318582 | 9513438 | COVERED |
| pubchem-description-text | 430202 | 2556864 | COVERED |
| pubmed | 90762832 | 2014985568 | COVERED |
| source-2057c99a8d47 | 23592042 | 47184084 | COVERED |
| source-ccf889fe6089 | 1253230 | 3157585 | COVERED |

### L3 训练条目

来源：[L3-asset-summary.md](../../../../maps/T9-item-card/L3-asset-summary.md)（页首观察时间 2026-11-13T20:26:54Z，含后续条目但未逐行标注统一快照时间；本次按现存文件转录，T9 map 更新至 2026-11-15）。B 为正文、C 为追加段；以下保持各行分母，不能相加。

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---|---|---|
| 原生文本 A | 673,544,601 | 未核 | 块不是独立文献；含MolTextNet，不能再加迁移批次 |
| PMC-OA 文本子线 | 159,195 | 未核 | 与A来源域交叉，引用账本不可盲加 |
| T44-pubmedqa_pqaa B | 211,269 | 210,135 | a=0; b=1134; c=0；Native labels; PQA-A artificial supervision, not human-reviewed gold. Row identities distinct from native-name/sequence/body uniqueness. B/C非独立实体并集；NTacceptor定位30000及IDmapping查找154222205不计新增正文 |

### L4 训练交付

来源：[delivery-100b-p3/coverage-source.csv](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/coverage-source.csv) 与 [README.md](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/README.md)。p3 仅用于稳定性及基础设施测试；表中 rows 为交付文档行，token 含 EOS。

| 交付模态 | 来源 | 文档行数 | 含 EOS token |
|---|---|---|---|
| general_retention | fineweb-edu-sample-10bt | 9052091 | 8878081830 |
| literature | pes2o-v3 | 35799777 | 49600103458 |
| literature | pmc-common-pile | 9374297 | 33061785157 |
| literature | pubmedqa_pqal | 1438 | 137500 |

交付边界：[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)（T10/T29 map 更新至 2026-11-15）确认 p2/p3 已交付，p4 尚未完成；T29 候选验证不等于 T9 准入或 L4 导出。逐来源表沿用 p3 冻结交付，不能与 p2 相加为独立库存。

### 与目标的差距

目标依据：[training-map.md](../../../../data_lake/design/training-map.md)。文献证据问答、可验证推理与通用能力保留；p3 临时配比不能证明能力覆盖或均衡。 尚无同一分母的目标条目数与逐层缺口量，数量差距未核。

### 未核项

- 各来源之间的实体重叠、全模态独立总数与最新生产进度未核。
- L2 读取量与 L1 快照口径不同的原因、L3 未列准入项未核。
- L4 p3 之外的交付、SFT 覆盖及目标能力实测未核。


<a id="unclassified"></a>

原页面：`data_lake/by-modality/unclassified.md`。


> 快照整理：2026-11-15 UTC；上游：[L1 存储底座](../../../../maps/T2-l1-all-v3/L1-storage-base.md)、[名称表](../../../../maps/T2-l1-all-v3/L1-name-map.csv)、[模态表](../../../../maps/T2-l1-all-v3/L1-by-modality.md)；[L2 表](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)；[L3 汇总](../../../../maps/T9-item-card/L3-asset-summary.md)、[T9](../../../../maps/T9-item-card/map.md)；[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)。仅转录既有证据，各层日期与分母见正文；未重算全量。

## 模态未核：L1→L4 状态

快照整理日期：2026-11-15 UTC。仅转录文件已有数字；来源观察日各自保留，不重算全量或跨层总数。

### L1 来源记录

模态归类来自 [L1-by-modality.md](../../../../maps/T2-l1-all-v3/L1-by-modality.md)（2026-11-14），逐来源记录数来自 [L1-storage-base.md](../../../../maps/T2-l1-all-v3/L1-storage-base.md)（2026-11-12 快照、在线核对至 2026-11-13）。登记量不是训练准入量。

| 来源 | 条目数（沿用原单位） | 登记状态 |
|---|---|---|
| bern2 | 来源目录逻辑总数 666,999,507<br>typed/packed 51,772,324 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| bindingdb | 来源目录逻辑总数 3,237,052<br>表格底座 3,237,052 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| chebi20 | 底座 33,008 | Y |
| jglaser-binding-affinity | 来源目录逻辑总数 3,673,458<br>表格底座 3,673,458 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| lbdd | 来源目录逻辑总数 3,522,714<br>typed/packed 3,522,714 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| moltextnet | 来源目录逻辑总数 2,474,584<br>docblock 2,474,584 | Y |
| open-alphaseq | 来源目录逻辑总数 3,411,816<br>表格底座 3,411,816 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| protein-epistasis | 来源目录逻辑总数 3,971,074<br>typed/packed 3,971,074 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| proteina-training-index | 来源目录逻辑总数 67,401,532<br>表格底座 67,401,532 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| pubchem-cid | 来源目录逻辑总数 667,549,382<br>表格底座 667,549,382 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| pubchemqc-jcim2017-b3lyp | 来源目录逻辑总数 3,982,423<br>typed/packed 3,982,423 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| rna-ensembles | 来源目录逻辑总数 37,887,040<br>typed/packed 37,887,040 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-0975d15c28a0 | 来源目录逻辑总数 129,443,437<br>表格底座 129,443,437 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-10e11a844d41 | 来源目录逻辑总数 2,950,299<br>表格底座 2,950,299 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-1b5a15586ce7 | 来源目录逻辑总数 904,963,773<br>表格底座 904,963,773 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-1fd0ec1af2eb | 来源目录逻辑总数 2,962,608<br>表格底座 2,962,608 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-3361f6950cf1 | 来源目录逻辑总数 1,238,576,187<br>表格底座 1,238,576,187 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-42887feb0c12 | 来源目录逻辑总数 763,520<br>CSV底座 763,520 | Y |
| source-541cbb704438 | 来源目录逻辑总数 76,360,296<br>表格底座 76,360,296 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-545bc49813eb | 来源目录逻辑总数 1,259,666,838<br>表格底座 699,282,991<br>GO补充 560,383,847 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-88504af8f2ce | 来源目录逻辑总数 261,412<br>CSV底座 4,363  <br>新尾项257,049 | Y（既有CSV4）；新尾项12为N |
| source-995e05b92c35 | 来源目录逻辑总数 113,986<br>typed/packed 113,986 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-d5915ab673d7 | 来源目录逻辑总数 18,269,023<br>typed/packed 18,269,023 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| stitch | 来源目录逻辑总数 7,378,462,798<br>表格底座 7,378,462,798 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| uspto-rxn-interleaved | 来源目录逻辑总数 1,588,709<br>表格底座 1,588,709 | N |
| zinc20-2d | 来源目录逻辑总数 3,860,620,052<br>typed/packed 3,860,620,052 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| deepsol_original | 62,478 | N |
| rhea_reactions_20261113 | 76,020 | N |
| chebi_ontology_257 | 219,130 | N |
| sifts_chain_uniprot_20261108 | 1,045,046 | N |
| uniprot_idmapping_20261113 | 154,222,205 | N |

### L2 科学语义与证据

历史来源：[l2-coverage.csv](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)（任务书注明更新至 2026-11-04，原 CSV 无日期字段）。**最新 L2 条目数、覆盖与训练可用范围：未核。** 下表仅为历史证据，不能用来判断当前 live 覆盖；后续依据见 [L2 现状](../../../../data_lake/02-scientific-evidence/README.md#现状)。表中读取量可能包含多规则重复读取，证据行不是独立对象数；COVERED 不表示所有 L1 记录都逐条抽取。补充来源不改变 L1 原归类。

| 来源 | 读取 L1 条数 | 证据行数 | 文件原状态 |
|---|---|---|---|
| bern2 | 51656789 | 9192428 | COVERED |
| bindingdb | 3237052 | 40665928 | COVERED |
| jglaser-binding-affinity | 1836729 | 12442368 | COVERED |
| lbdd | 3522714 | 11802679 | COVERED |
| moltextnet | 2474584 | 4949168 | COVERED |
| open-alphaseq | 1705908 | 13187131 | COVERED |
| protein-epistasis | 3971087 | 15243813 | COVERED |
| proteina-training-index | 67401532 | 129106742 | COVERED |
| pubchem-cid | 667549382 | 792213588 | COVERED |
| pubchemqc-jcim2017-b3lyp | 3982424 | 63176898 | COVERED |
| rna-ensembles | 37888389 | 100794 | COVERED |
| source-0975d15c28a0 | 129443437 | 388223697 | COVERED |
| source-10e11a844d41 | 2950299 | 23614097 | COVERED |
| source-1b5a15586ce7 | 904963773 | 2763241141 | COVERED |
| source-1fd0ec1af2eb | 2962608 | 118269489 | COVERED |
| source-3361f6950cf1 | 2793272 | 18609672 | COVERED |
| source-42887feb0c12 | 763520 | 41132458 | COVERED |
| source-541cbb704438 | 76409032 | 14054047 | COVERED |
| source-545bc49813eb | 1259666838 | 1537679946 | COVERED |
| source-88504af8f2ce | 261412 | 824859 | COVERED |
| source-995e05b92c35 | 113986 | 9513838 | COVERED |
| source-d5915ab673d7 | 18269023 | 67476396 | COVERED |
| stitch | 7378462798 | 1650173996 | COVERED |
| uspto-rxn-interleaved | 1588709 | 27644363 | COVERED |
| zinc20-2d | 1930310026 | 3860619985 | COVERED |

### L3 训练条目

来源：[L3-asset-summary.md](../../../../maps/T9-item-card/L3-asset-summary.md)（页首观察时间 2026-11-13T20:26:54Z，含后续条目但未逐行标注统一快照时间；本次按现存文件转录，T9 map 更新至 2026-11-15）。B 为正文、C 为追加段；以下保持各行分母，不能相加。

独立模态包的条目数及准入数：未核；混合来源需按视图区分，不能把来源表整组数当作条目数。

### L4 训练交付

来源：[delivery-100b-p3/coverage-source.csv](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/coverage-source.csv) 与 [README.md](/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/delivery-100b-p3/README.md)。p3 仅用于稳定性及基础设施测试；表中 rows 为交付文档行，token 含 EOS。

无该模态独立 coverage 行；独立交付条目数未核。明确未导出的表示见下方差距，不把来源缺行推成全库为零。

交付边界：[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)（T10/T29 map 更新至 2026-11-15）确认 p2/p3 已交付，p4 尚未完成；T29 候选验证不等于 T9 准入或 L4 导出。逐来源表沿用 p3 冻结交付，不能与 p2 相加为独立库存。

### 与目标的差距

目标依据：[training-map.md](../../../../data_lake/design/training-map.md)。先核实来源身份与原生表示，再归入能力目标；未核不表示没有数据。 尚无同一分母的目标条目数与逐层缺口量，数量差距未核。

### 未核项

- 各来源之间的实体重叠、全模态独立总数与最新生产进度未核。
- L2 读取量与 L1 快照口径不同的原因、L3 未列准入项未核。
- L4 p3 之外的交付、SFT 覆盖及目标能力实测未核。


<a id="layer-1"></a>

原页面：`data_lake/01-source-records/README.md`。


> 快照整理：2026-11-15 UTC；上游：[L1 存储底座](../../../../maps/T2-l1-all-v3/L1-storage-base.md)、[名称表](../../../../maps/T2-l1-all-v3/L1-name-map.csv)、[模态表](../../../../maps/T2-l1-all-v3/L1-by-modality.md)。仅转录既有证据，各层日期与分母见正文；未重算全量。

## L1 · 来源记录

- [datasets.md](../../../../data_lake/01-source-records/datasets.md)：数据集总表、原件位置、注册快照与验收依据。
- [l1.md](../../../../data_lake/01-source-records/l1.md)：本层契约与设计规则。
- [source-store.md](../../../../data_lake/01-source-records/source-store.md)：来源存储与保真契约。
- [docblock.md](../../../../data_lake/01-source-records/docblock.md)：文档块存储与读取。
- [migration.md](../01-source-records/migration.md)：原件清理记录。
- [转换历史快照](../01-source-records/snapshots/20261103-conversion-progress.md) · [CSV](../01-source-records/snapshots/20261103-conversion-progress.csv)。
- [保护依赖历史快照](../01-source-records/snapshots/protected-inventory.md) · [CSV](../01-source-records/snapshots/protected-inventory.csv)。
- [当前保护规则](../../../../server/storage/protected-data.md)。
- [四层框架](../../../../data_lake/design/layers.md) · [L2](../../../../data_lake/02-scientific-evidence/README.md) · [L3](../../../../data_lake/03-tasks-samples/README.md)。

### 现状

底座表盘点2026-11-12、在线核对至11-13；模态登记为11-14。90个字面标识、历史目录53个dataset值、slot2 live 38个是不同口径；当前来源与路径沿用[datasets](../../../../data_lake/01-source-records/datasets.md)，不重新扫描live。


<a id="layer-2"></a>

原页面：`data_lake/02-scientific-evidence/README.md`。


> 快照整理：2026-11-15 UTC；上游：[覆盖表](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)、[存储盘点](20261107-storage-inventory.md)、[桥扩展](20261108-bridge-expansion.md)。仅转录既有证据，各层日期与分母见正文；未重算全量。

## L2 · 科学语义与证据

[本层契约与职责](../../../../data_lake/02-scientific-evidence/l2.md) · [四层框架](../../../../data_lake/design/layers.md) · [按模态统计](../../../../data_lake/by-modality/README.md)

### 层契约

[层契约](../../../../data_lake/02-scientific-evidence/l2.md#层契约)

### 设计规则

[设计规则](../../../../data_lake/02-scientific-evidence/l2.md#设计规则)

### 本目录的页面

| 页面 | 内容 |
|---|---|
| [l2.md](../../../../data_lake/02-scientific-evidence/l2.md) | L2 实现契约：两类产物、目录、字段约定、验收、新增来源的步骤 |
| [l2-coverage.csv](../../../../data_lake/02-scientific-evidence/l2-coverage.csv) | L1 组与 L2 规则的覆盖对照表 |

事实记录：[L2 修订草案](20261105-l2-revision-draft.md) · [跨源连接补建与剩余缺口](20261108-bridge-expansion.md)


### 上下游阅读

上游来自 [L1 来源记录](../../../../data_lake/01-source-records/README.md)；下游去向 [L3 训练条目](../../../../data_lake/03-tasks-samples/README.md)。回到[四层框架](../../../../data_lake/design/layers.md)核对本层的输入、输出与验收边界。

事实记录：[L2 修订草案](20261105-l2-revision-draft.md) · [跨源连接补建与剩余缺口](20261108-bridge-expansion.md)

### 现状

**当前全量L2记录/证据数与live覆盖：未核。** [覆盖表](../../../../data_lake/02-scientific-evidence/l2-coverage.csv)保留任务书指定的2026-11-04历史数字（原CSV日期未核），逐行明确current_verification=未核；旧COVERED不是当前全量完成。

[11-07历史盘点](20261107-storage-inventory.md)已记录正本、查询副本与来源绑定差异；[11-08桥扩展](20261108-bridge-expansion.md)有38类关系范围，其中32类新增、6类复用，但候选路径、来源引用与独立科学事实不能相加。T2/T11/T14相关票未提供可替代旧表的同口径全量L2回执，本轮不重算。

仍有效的读取边界：正本与查询副本分别绑定来源；同名或命中外部ID不等于同一科学实体。来源版本/单位/身份未闭合的部分保留候选或未核。


<a id="layer-3"></a>

原页面：`data_lake/03-tasks-samples/README.md`。


> 快照整理：2026-11-15 UTC；上游：[L3 汇总](../../../../maps/T9-item-card/L3-asset-summary.md)、[T9](../../../../maps/T9-item-card/map.md)。仅转录既有证据，各层日期与分母见正文；未重算全量。

## L3 · 训练条目

[本层契约与职责](../../../../data_lake/03-tasks-samples/training-item.md) · [四层框架](../../../../data_lake/design/layers.md) · [按模态统计](../../../../data_lake/by-modality/README.md)

### L3 的六个概念

[L3 的六个概念](../../../../data_lake/03-tasks-samples/training-item.md#l3-的六个概念)

### 层契约

[层契约](../../../../data_lake/03-tasks-samples/training-item.md#层契约)

### 本目录的页面

| 页面 | 类别与内容 |
|---|---|
| [训练条目](../../../../data_lake/03-tasks-samples/training-item.md) | 参考：锚点、条目表、刻面、渲染配方、覆盖账 |
| [内容库与选择表](../../../../data_lake/03-tasks-samples/content-store.md) | 参考：内容哈希、可变侧表与冻结发布 |
| [阶段池与两阶段消费](../../../../data_lake/04-training-delivery/pools.md) | 解释+参考：L4 如何选择条目及配比 |
| [任务](../../retired-pages/data_lake/03-tasks-samples/tasks.md) | 参考：任务与监督意图 |
| [标签系统](../../../../data_lake/03-tasks-samples/label-system.md) | 参考：标签维度 |

上游来自 [L1](../../../../data_lake/01-source-records/README.md) 与 [L2](../../../../data_lake/02-scientific-evidence/README.md)；下游去向 [L4](../../../../data_lake/04-training-delivery/README.md)。

### 现状

[资产汇总](../../../../maps/T9-item-card/L3-asset-summary.md)页首2026-11-13T20:26:54Z，含后续逐包修订；[T9](../../../../maps/T9-item-card/map.md)更新至11-15。原生文本673,544,601引用块、蛋白B 150,006,383条、化合物B 124,637,872条分别列示，不合计为唯一实体或准入量。BioLiP准入482,557，PDBbind追加段157,597，GO七批追加候选准入1,313,255；790条taxon未附着。全库去重条目/token与完整准入总数未核。


<a id="layer-4"></a>

原页面：`data_lake/04-training-delivery/README.md`。


> 快照整理：2026-11-15 UTC；上游：[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)、[T10](../../../../maps/T10-l4-stage1-candidate/map.md)、[T29](../../../../maps/T29-benchmark-data-build/map.md)。仅转录既有证据，各层日期与分母见正文；未重算全量。

## L4 · 训练交付

[本层契约与职责](../../../../data_lake/04-training-delivery/pools.md) · [四层框架](../../../../data_lake/design/layers.md) · [按模态统计](../../../../data_lake/by-modality/README.md)

### 层契约

[层契约](../../../../data_lake/04-training-delivery/pools.md#层契约)

### 三类交付

[三类交付](../../../../data_lake/04-training-delivery/pools.md#三类交付)

### 发布前必须具备

[发布前必须具备](../../../../data_lake/04-training-delivery/pools.md#发布前必须具备)

### 状态用语

[状态用语](../../../../data_lake/04-training-delivery/pools.md#状态用语)

### 本目录的页面

| 页面 | 内容 |
|---|---|
| [preview.md](../../../../data_lake/04-training-delivery/preview.md) | 真实 L4 数据预览：四领域科学 NTP 与通用数学 SFT 的原文、token 与监督范围 |


### 上下游阅读

上游来自 [L3 训练条目](../../../../data_lake/03-tasks-samples/README.md)；下游去向 [真实编码预览](../../../../data_lake/04-training-delivery/preview.md)。回到[四层框架](../../../../data_lake/design/layers.md)核对本层的输入、输出与验收边界。


### 解释与参考

[阶段池与配比](../../../../data_lake/04-training-delivery/pools.md)解释 L4 如何使用 L3 名片形成阶段选择；本页维护交付契约，实际进度和规模回到 [T10](../../../../maps/T10-l4-stage1-candidate/map.md)。

### 现状

[交付索引](../../../experiments/maps/T10-l4-stage1-candidate/tickets/08-understanding-pools/delivery-index.md)与11-15 T10 map确认：p2为28,474,020文档、10,028,476,964含EOS tokens；p3为86,120,832文档、100,086,123,240含EOS tokens，401分片。两批不相加为独立库存；完整再生成与原T14/T15检查PASS。

p3临时配比仅用于稳定性/infra测试，未导出蛋白3D坐标、分子3D坐标、反应、细胞矩阵、DNA序列；p4未完成范围归蛋白desk。T10已并入T9；T29的候选验收不代表T9准入或L4交付。历史[预览](../../../../data_lake/04-training-delivery/preview.md)的11-08样例不能代表p3。
