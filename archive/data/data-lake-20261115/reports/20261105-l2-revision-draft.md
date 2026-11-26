# L2 修订草案：时间轴、桥的校准、许可证与否定证据（l2-evidence-v1.1）

状态：**草案，待确认**（2026-11-05）。确认后并入 [L2 正本](../../../../data_lake/02-scientific-evidence/l2.md)，代码按本页改。

## 为什么改

现在的 L2 能保证每条主张可回放到 L1，但下游训练还需要回答三类问题，目前要靠每个实验各自去查：

| 训练时的问题 | 现在的缺口 | 本草案 |
|---|---|---|
| 某个日期之前公开了哪些数据？（时间切分、防泄漏） | 日期散在各来源字段里，没有统一抽取 | §1 时间轴 |
| 跨源桥的这一档有多可信？能否按阈值或权重用？ | 只有档位标签，没有判断依据和实测精度 | §2 桥的依据与精度 |
| 这批数据能不能用于商用训练、再分发？ | 只有少数文献来源逐条记了许可 | §3 许可证 |
| "测过且为阴性"和"没测过"怎么区分？ | 阴性散在 `relation_type` 后缀、问题码等处 | §4 否定证据 |

四项都是**增量**修改：不动现有八张表已有列的含义，旧单元不重建也照样可读。新的列一律允许为空，空值读作"未声明"。

## 1. 时间轴

**新表 `timeline.parquet`**，放在每个 L2 单元里，只在来源逐条带日期时生成：

| 列 | 含义 |
|---|---|
| `object_id` | 实体、关系或观测的 ID |
| `date_kind` | `deposited` / `released` / `revised` / `published` / `created` / `modified` |
| `date_raw` | L1 字段原文，逐字 |
| `date` | 解析后的日期（date32）；解析不了为空，并写问题码 `DATE_UNPARSED` |
| `precision` | `day` / `month` / `year` |
| `l1_record_id`、`field_path` | 与其他表相同，进入证据回放 |

- **来源版本**：L2 单元的 `manifest.json` 增加 `source_version` 和 `source_release_date`，取自 L1 目录。来源整批发布、不带逐条日期时，只有这一层。
- **规则**：只抽来源写明的日期，不推断。例如不把 UniProt 的条目修改日期当作序列首次公开的日期；`date_kind` 必须如实。
- **第一批来源**（对结构和复合物训练最重要）：wwPDB（存档、发布、修订）、PDBbind、BindingDB、UniProt（条目创建和修改）、ChEMBL（文献年份）、PubMed（发表日期）。各来源的字段路径在试点时确认，写进规则文件头。
- **用法**：训练侧用"`timeline` 关联实体，过滤 `date_kind='released' and date < 截止日`"做时间切分。没有日期的对象一律视为"日期未知"，不能默认算进截止日之前。

## 2. 跨源桥：判断依据入表，分档做精度抽检

**桥表增加判断依据列**。现有的 `status` 档位（`DECLARED_SEQUENCE_EXACT` 等）不变，另外加：

| 列 | 含义 |
|---|---|
| `seq_identity` | 两条序列比对后的一致性（0–1） |
| `coverage_src`、`coverage_anchor` | 比对覆盖源序列、锚序列的比例 |
| `len_src`、`len_anchor` | 两条序列的长度 |
| `n_candidates` | 同一来源对象能对上的锚条目数（大于 1 即存在歧义） |
| `align_method` | 比对方法和参数，例如 `parasail sw blosum62 go11 ge1` |

只有档位为 `*_SEQUENCE_DIFFERS` 和 `UNDECLARED_*` 的行需要做比对，序列完全相同的行直接填 1.0。比对是确定性计算，属于规则范围，不调用外部 API。

**新表 `_l2_bridges/<release>/tier_precision.parquet`**，每个（桥，档位）一行：

| 列 | 含义 |
|---|---|
| `bridge`、`tier` | 桥名和档位 |
| `n_sampled`、`n_correct` | 抽检条数和判对条数 |
| `precision`、`ci95_low`、`ci95_high` | 精度及 Wilson 95% 区间 |
| `checker` | 独立的核对方法，不能是生成这条桥的同一套规则 |
| `sample_seed`、`audited_at` | 抽样种子和抽检时间，保证可复现 |

- **抽样**：每档固定种子抽 300 条，档内不足 300 条时全量核对。
- **核对方法**，按优先级：
  1. SIFTS 残基级映射作为参照答案。SIFTS 需要先作为新来源下载进 L1，**需要你批准下载**。
  2. 没有 SIFTS 时，用独立实现的全局比对，再加上来源声明的 accession 是否出现在锚条目的次级 accession 里，两者交叉判断。
- **验收**：桥的 PASS 要求每个档位都有一行 `tier_precision`。精度本身不设门槛，只要求如实登记；下游自己决定用哪几档、怎样加权。

## 3. 许可证

**新表 `_l2_sources/sources.parquet`**，每个（数据集，来源版本）一行：

| 列 | 含义 |
|---|---|
| `dataset`、`source_version` | 数据集及其来源版本 |
| `license_id` | SPDX 标识（如 `CC-BY-4.0`、`CC0-1.0`）；没有标准标识的写 `custom:<名称>` |
| `license_url`、`license_evidence` | 许可原文地址；许可声明在 L1 中的位置，或文档链接 |
| `commercial_use` | `allowed` / `restricted` / `unknown` |
| `redistribution` | `allowed` / `restricted` / `unknown` |
| `attribution_required` | 是否要求署名（布尔值） |
| `review` | `source_declared`（来源自己写明的）/ `needs_review` / `reviewed:<人>:<日期>` |

- **默认值**：查不到许可时一律填 `unknown`，**不默认为可用**。
- **逐条许可**：来源内许可逐条不同的（PMC OA、bioRxiv），沿用现有做法，在 `representations` 里按 `repr_kind='license'` 逐条登记，`sources` 表写 `license_id='per_record'`。
- **法律判断不归规则管**：初值只登记来源自己声明了什么。是否允许商用由人确认，确认后把 `review` 改为 `reviewed`。
- L2 单元的 `manifest.json` 抄一份 `license_id` 和 `commercial_use`，组训练数据时不用再关联别的表。

## 4. 否定证据：区分"测过为阴性"和"未知"

**`relations` 和 `observations` 各加一列 `polarity`**：

| 值 | 含义 | 例子 |
|---|---|---|
| `positive` | 来源断言存在或有活性 | 普通相互作用、有数值的亲和力 |
| `negative` | 来源**明确**断言不存在或无活性 | IntAct `negative` 文件、GO 的 `NOT` 限定、BioAssay `inactive` |
| `inconclusive` | 来源明确写了不确定 | BioAssay `inconclusive` |
| 空 | 未声明（旧单元和不适用的行） | — |

- **开放世界假设**：L2 不把"没有记录"写成 `negative`。"某个蛋白–配体对没出现在 BindingDB 里"不是阴性证据，下游要构造负样本，需要自己声明采样方法。
- **`polarity='negative'` 必须有证据**：证据行指向来源中表达否定的那个字段，例如文件名、限定词或活性结论字段，回放时一起核对。
- **计算得到的负例**不算 `negative`，例如 gnina 的诱饵构象，仍用 `assertion='predicted'` 或 `rule_derived` 登记，另起 `endpoint` 表明它是诱饵。
- **收拢现有写法**：现有的 `mitab_negative_interaction` 关系类型保留不变，同时补写 `polarity='negative'`，下游统一按 `polarity` 过滤。
- 删失值（`>`、`<`）仍由 `comparator` 表达，和 `polarity` 无关。

## 验收的增量

在现有四条验收之后增加：

5. **时间轴回放**：`timeline` 每行按 `field_path` 回放 `date_raw`，必须逐字一致；`date` 非空时，必须能从 `date_raw` 按规则头写明的格式重新解析出来。
6. **否定有据**：每条 `polarity='negative'` 的行至少有一条证据指向否定字段。验证器的负向测试是删掉这条证据，结果应判为 FAIL。
7. **来源登记完整**：数据集级 PASS 要求 `sources` 里有这个数据集的一行（`unknown` 也算登记）。
8. **桥的精度登记**：每个桥的每个档位在 `tier_precision` 里都有一行。

## 落地计划

| 步骤 | 内容 | 范围 | 估计 |
|---|---|---|---|
| 1 | `l2core.py` 加 `timeline` 表、`polarity` 列，manifest 加新字段；验证器加第 5–8 条 | 代码 | 半天 |
| 2 | `sources.parquet` 初值：53 个数据集逐个登记来源自己声明的许可，其余填 `unknown` | 登记 | 半天，需要你复核 |
| 3 | 时间轴：重跑 6 个第一批来源的相关规则 | wwPDB、PDBbind、BindingDB、UniProt、ChEMBL、PubMed | 视规模 1–2 天，走资源执行器 |
| 4 | 否定证据：重跑带否定语义的规则 | IntAct、GO、BioAssay、BioGRID 等 | 1 天 |
| 5 | 蛋白桥加判断依据列，按本地独立比对做精度抽检 | `protein__uniprot` | 1 天 |
| 6 | 接入 SIFTS 作为参照答案 | 新的 L1 来源 | 需要你批准下载 |

只重跑受影响的规则；没受影响的旧单元保持 `l2-evidence-v1`，读取时新列按空值处理。

## 不在本草案内

- 序列、配体、结构聚类（防泄漏的训练切分）和残基级映射，属于 L2 深化，单独立项。
- 多源一致性汇总（标签噪声估计）、训练样本溯源，放到 L3 设计时一起做。
