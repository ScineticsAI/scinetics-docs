# dzh 的 DNA L1–L3 操作规程

本规程固定任务 B-20261116-01 的操作顺序、数据接口和验收清单。先执行已有来源读取与 L3 复用；新来源在个人 staging 构建，不写生产目录。适用任务为 promoter、NT 剪接及后续获准接入的 DNA 来源。层级、身份和准入定义沿用项目正本，不另建全项目标准。

## 1. 开工目录与版本

从共享任务包开始，任务书的盘点表就是初始库存，不重新全盘扫描。

```bash
mkdir -p /nas/nas8/users/dzh/dna-training-data/B-20261116-01/code
mkdir -p /nas/nas8/users/dzh/dna-training-data/B-20261116-01/records
cd /nas/nas8/users/dzh/dna-training-data/B-20261116-01
```

代码和小报告放上述目录；大产物在本人获准的数据盘新建版本目录，路径填入 config。每次构建用新 build_id；已经交付的版本不原地修改。开始前记录：输入 catalog 的真实路径与 manifest SHA、各来源文件路径与 SHA、选用 L3 根 PASS/manifest 的 SHA、代码文件 SHA、Python/pyarrow 版本、输出绝对路径、CPU/内存/磁盘预算。

先用下列轻量命令核对接口环境；它不扫描数据、不创建 catalog。缺权限/依赖时保留报错，给 DNA desk 具体路径和错误，其他可读来源继续。不要用缺失环境冒充数据不存在。

```bash
PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
import hashlib, importlib.metadata, json, pathlib, sys
p = pathlib.Path('/nas/nas3/users/wzc/datasets/_catalog/l1-v3').resolve(strict=True)
print(json.dumps({
    'python': sys.version,
    'pyarrow': importlib.metadata.version('pyarrow'),
    'live_catalog': str(p),
    'catalog_manifest_sha256': hashlib.sha256((p/'manifest.json').read_bytes()).hexdigest()
}, ensure_ascii=False, indent=2))
PY
```

## 2. L1：复用来源的固定步骤

| 顺序 | 操作 | 必须留下的结果 |
|---|---|---|
| 1 | 固定 source_id、release/revision、原生 split、记录单位、输入文件、SHA 与原生记录数；读 source-provenance、verification 和 catalog manifest | `source-manifest.csv`；来源哈希和输出哈希分开 |
| 2 | live 来源用冻结的活动 catalog；未 live 的 NT 用 `…/nt_revised_splice/l1/20261113-t14-10/catalog`，Ensembl 用对应来源的私有 catalog | catalog 绝对路径、SHA、live/private 状态，不切换软链 |
| 3 | 单进程从 `scan_unit(unit, columns='core')` 取得真实 record_id；从 `payload(record_id, dataset=…, unit=…)` 读原生字段 | 3 条起步回读结果：record_id、unit、字段名、原件行定位、字段一致/差异 |
| 4 | 来源 train 内逐行读取，对照原件；大规模走 executor；无法定位或解码的行留在分母 | 读取/成功/失败数、失败 locator 与原因；不能跳过失败后改小分母 |
| 5 | 已有底座已满足需求则只引用；缺失的是 L1→L3 定位关系时新增定位侧表 | 不重建已验底座，不把新侧表称作新 L1 记录 |

reader 位置为 `/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3/reader.py`。`L1_V3_CATALOG` 必须在 import 前设置；换 catalog 使用新进程。以 `core` 取得身份，以 `payload` 取得 table 原生字段；不能自行拼 record_id，也不能假设 schema 总有 raw_record。保留大小写、空值、列表、标签类型与来源顺序；L1 不做 U/T 归一、反向互补、标签语义猜测或跨库身份合并。

下面是 **NT 私有 catalog 的 3 条只读回读示例**；命令依赖账号能读源码、数据和 pyarrow。它只证明所读三条的接口可用，不是全量验收。promoter/Ensembl 的 payload schema 不同，不复制 NT 字段假定到其他来源。

```bash
PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
import os, sys
os.environ['L1_V3_CATALOG'] = '/nas/nas6/users/wzc/datasets/nt_revised_splice/l1/20261113-t14-10/catalog'
sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3')
import reader as R
n = 0
for unit in sorted(R.units_by_dataset()['nt_revised_splice'], key=lambda x: x['v3_unit']):
    for batch in R.scan_unit(unit['v3_unit'], columns='core'):
        for row in batch.to_pylist():
            p = R.payload(row['record_id'], dataset='nt_revised_splice', unit=unit['v3_unit'])
            assert all(k in p for k in ('sequence', 'name', 'label', 'task'))
            print(row['record_id'], p['task'], repr(p['label']), len(p['sequence']))
            n += 1
            if n == 3:
                R.clear_caches()
                raise SystemExit(0)
assert n == 3, f'expected 3 readable records, got {n}'
PY
```

## 3. L1：新增来源的固定步骤

仅在本任务需要、已有资产无法供给时新增。先检查盘点表列出的原件和别名登记，再决定是否下载；大下载须 wzc 批准。

1. 冻结原件文件清单、release/revision、SHA、许可、split、记录边界和分母。CSV/Parquet 按原生行，FASTA 按原生序列；物理分片另计，不能替代来源序列分母。
2. 在个人新版本目录编写/复用适配器，交付记录级单元、索引、manifest、verification、来源 provenance 和私有 catalog。不能仅压缩原文件就称 L1。表格保留原生 typed payload；序列保留 header、序列、原件记录定位及所需恢复信息。
3. 选择并注明保真模式：原文字节重建、原生表值保真、或可核验原件引用。引用型必须保留原件与 SHA；表值保真不能冒充逐字节原文重建。
4. 用私有 catalog 经公共 reader 验收：全量记录守恒、原生字段保真、索引回读；失败留账。schema/codec 不受 reader 支持时报告具体接口缺口，不能另造 reader 并声称已兼容。
5. 向 T2 交接来源 manifest、单元路径、catalog、verification、代码和依赖 SHA、完整分母、失败清单及保真模式。未收到正式登记回执前标 `private_verified` 或 `partial`，不标 live。

现有 f1 engine 是 v2→v3 迁移插件，不能假定直接吃任意新 Parquet/FASTA；本任务没有已验证的通用“一键新来源接入”命令。dzh 负责适配器与候选数据构造；原始文件已有但缺适配器不等于已完成 L1。

## 4. L3：先复用，再补配方

1. 读取共享任务书的三个 T9 包根 `PASS.json`，逐级固定 manifest 和文件 SHA；只取 DNA 分支。T43 的 promoter/acceptors、T44 的 all/donors 与 acceptor locator overlay、T45 的参考片段分开处理，不复跑整个混合来源批次。
2. 现成正文满足需求时，交付其不可变引用和定位/配方/选择侧表。相同 logical_id 的坐标与序列是替代正文视图，旧正文不得覆盖；原始记录复用不计新增来源。
3. promoter 保留既有 `B:genomic_sample` 身份；NT 保留源行身份（名称会重复），新数据按来源命名空间+原生 locator 建锚点，不按序列 hash 生成条目身份。新配方先确定身份映射并验证唯一性，不重新编号已接收条目。
4. 将原生字段映射为 CPT 与 SFT 配方。CPT 正文不夹入评测题；SFT 输入只含指令与允许的输入字段，答案另置 assistant target。原生标签、规则推导、模型解释分开；未核 0/1 含义时只能要求返回原生 label，不能解释为未经证实的生物类别。
5. 规则正文由来源引用+配方版本确定；原文可引用，生成/改写正文必须保存。每个选择行用 `(logical_id, content_sha256)` 唯一绑定正文，同一数据集的 CPT/SFT 视图不能在合并覆盖中重复算来源记录。
6. 依照当前决策记录准入与理由：不直接使用 benchmark 测试题、答案、rubric 及其改写；不新增同源/近重复/家族隔离门。许可与科学证据限制仍记录。未知状态显式写明，不把缺失准入表当全准入。

### 本任务固定的交付字段

这是本任务的交付投影；复用旧包可通过侧表提供对应列，不要求改写旧 Parquet。生产列和历史枚举由项目正本与接收方 adapter 决定，不能声称新投影已经被生产 consumer 自动支持。

| 对象 | 必须可读取的字段与规则 |
|---|---|
| source manifest | `source_id, release, revision, local_path, source_sha256, record_unit, records, source_split, license, catalog_path, catalog_manifest_sha256, registration_state`；未知有原因 |
| source locator | `source_id, source_version, source_split, source_record_locator, l1_record_id, l1_unit_id, l1_unit_row`；已有 L1 可绑定时填真实值；原件直连允许 L1 字段空，但须原文件 SHA/原生 locator，记 `l1_replay_complete=false`，不报新增 L1 覆盖 |
| items / manifest 投影 | `item_id, logical_id, anchor_ns, anchor_value, provenance, recipe_id, recipe_version, recipe_code_sha256, content_sha256, source_refs, build_id`；`item_id=logical_id`；正文 UTF-8 SHA，`n_bytes/n_chars` 可核对 |
| SFT 扩展 | `messages, target_evidence, supervision_type`；消息 role/content 有序；input 不放 target 字段，assistant 内容来自原生标签或明确证据 |
| selection | `logical_id, content_sha256, task_id, capability, source_split, training_admitted, admission_reason, selection_version`；准入/标签不写回不可变正文 |
| coverage | `source_id, source_version, record_unit, denominator, represented, cited_only, excluded, failed, unprocessed, built_items, admitted_items, reused_items, new_items`；前五处置集合互斥，合计等于 denominator；不同任务/重复视图另列，不求独立实体并集 |

纯文本 hash 对实际 UTF-8 bytes 计算。对话按已有 T44 格式：`json.dumps(messages, ensure_ascii=False, sort_keys=True, separators=(',', ':'))`，消息数组顺序保留，再取 UTF-8 SHA；若工具字段存在，按内容库正本将 messages/tools 一并纳入规范对象。复用旧正文始终使用旧包声明的 bytes/hash，不自行重序列化后冒充同一版本。

promoter 专用字段：`assembly, reference_release, chrom, start, end, strand, native_label`；GRCh38/release97、0-based 半开、负链反向互补为配方，不回写 L1。NT 专用字段：`task, name, sequence, label, row_locator`；task 与标签类型不改。RNA/蛋白及参考片段的全 N 排除政策不由本任务另设。

## 5. L2 的最小边界

来源序列和原生标签足够时在配方中记 `l2_status=not_required` 及原因，直接 L1→L3。需要解释坐标、标签含义或跨来源关系时，单列证据：`source_record_id/原件locator, field_locator, assertion, original_value, transformation, evidence_status`。无证据的连接保持 candidate/unknown，不填推断真值。无 L2 需求不建空证据表冒充已验。

## 6. 校验与交接

`build.py/config.yaml/validate.py` 是 dzh 需要交付的任务代码，并非已有可直接调用的统一工具；在本人目录实现、在 executor 上执行获准的数据加工。固定命令接口为 `python build.py --config config.yaml` 与 `python validate.py --manifest manifest.json`，输出以下结果；本规程没有代为执行数据加工或声称已有脚本通过。

| 检查 | 通过条件 |
|---|---|
| 输入/输出 pin | 所有声明的 manifest/file/code SHA 匹配，缺文件或不匹配即失败 |
| L1 守恒与保真 | 来源读取数=成功+失败；原件行到 L1 一一有账；选定保真模式全量核对无未解释差异；每个索引定位能回读 |
| L3 唯一性与连接 | 每个配方内 `(logical_id, content_sha256)` 唯一，选择行恰好关联一个正文版本；source locator 全部可解析 |
| 正文与目标 | 保存/重放的正文 hash 全量相等；原生标签一致，SFT role 与 target 来源符合配方；失败不准入 |
| 覆盖 | 五类处置合计=固定分母；第一批为 27,097 与 3×30,000 来源行逐组核对；构建/准入/独立序列不混算 |
| 复跑与人工检查 | 每配方固定 20 条复跑 hash 相同（不足则全量）；reviewer 抽 20 条回源，样本检查不替代全量门 |
| 状态 | `partial / private_verified / submitted / accepted` 按实际回执记录；正式 live 另记接收回执，不能由 PASS 路径存在推断 |

失败时 validate 退出非零并保存失败条目和完整分母；不得仅输出 status=PASS。L1 `verification.json` 内没原件 SHA 的既有数据需结合 provenance，不伪造回执字段。

给 T2 的包以来源单元为界，给 T9 的包以 DNA 条目/配方版本为界，各有 `manifest.json`（文件相对路径、SHA、rows、schema/recipe 版本、上游 manifest）、`validation.json`、coverage、失败清单及复跑命令。manifest 最后写，所有路径解析不依赖 dzh 的当前工作目录。无接收回执时允许继续其他来源，但最终报告明确未上线项。

旧 T43/T44 构建/consumer 脚本仅供参考：它们硬编码生产 ROOT、其他模态与批次规则，导入也可能创建目录或读取生产数据；不得在共享源码上直接运行或 import。将需要的 DNA 逻辑改成个人路径/配置后，先小样核对；不原样重跑其全批准入策略。

## 7. 第一日报告固定清单

1. 开工自检输出、个人代码/产物路径、实际代码/输入 pins。
2. NT 三条公共 reader 回读结果；promoter 现成 L3 包的路径与 manifest 固定结果。
3. 初始 coverage：已有 promoter/NT/Ensembl97 的复用量；L2、绑定、标签语义与新来源适配的具体缺口。
4. 首个小样配方、构建/验证命令和预计 CPU/内存/磁盘；提交大规模 executor 计划前说明输入范围。不能访问的资产逐路径报错，不能先假设获得权限。

小样可在既有授权内推进；大下载、额外权限、GPU/API 预算、生产登记仍按任务书与项目 scope 审批。任务书和本规程只固定做法，不承诺账号已能读取生产数据或源码。
