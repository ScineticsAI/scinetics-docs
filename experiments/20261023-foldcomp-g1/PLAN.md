# FoldComp AFDB-v4 D21M 原生载荷 G1

## 问题与阶段边界

本轮要回答：已冻结的340个 `blobs/*.parquet` shard 中，17,016,219条记录的 Parquet 压缩列是否都可顺序读取；每行能否形成可恢复的来源定位、非空AFDB标识、原始FoldComp字节长度与内容SHA256回执。文件footer行数只是登记分母，只有生产reader读到row-group EOF并成功消费每行的 `afdb_id` 和 `blob` 才计入G1。

G1只证明Parquet行载荷可读并保留行级字节证据，不调用FoldComp结构解码器、不把AFDB accession解释为已验收的蛋白实体、不证明结构坐标科学有效。后续单列FoldComp解码、结构完整性/序列桥接与index/lookup关系审计；`.index`/`.lookup` 214,683,829行不能当成17,016,219条结构记录，也不在本轮逐行解析范围。

## 已冻结范围与模式

- 原始根目录：`/nas/nas7/lsz/external/foldcomp-afdb-v4-d21m-missing`，H100存储域 `h100-nas`。
- 输入manifest：`/nas/nas1/shared/wzc-foldcomp-afdb-v4-g1-20261023/source-manifest-v1.json`，SHA256 `627fcb4277febfddcd274d83bf632e73e80dea2d3e6b66883b33aa7ccb28edbb`。覆盖根目录全部351个落盘文件的路径、字节数和mtime，以及340个Parquet footer/schema；Parquet输入冻结为48,146,919,489 B、17,016,219 footer rows。`.index`/`.lookup`记录既有审核SHA，未为本轮再读15GB重算。
- 唯一Parquet schema：`afdb_id: string, blob: binary`。抽查的row-group为每shard一个row-group；blob列Snappy压缩，ID列Snappy+dictionary；数据值本身是后续FoldComp解码的二进制对象。
- 输出及checkpoint根目录：`/nas/nas1/shared/wzc-foldcomp-afdb-v4-g1-20261023/`。NAS1(node3本地 `/data0`)可用约3.5TB；NAS7保留151GiB，因此不把大回执放到NAS7。
- 不对340个源Parquet预先全量SHA重扫，避免在有效payload解析前额外读48GB。每个生产worker需在开/闭文件时核对manifest的size/mtime/footer row count；逐行对blob计算SHA256。源对象stat变化单独隔离，不能用新SHA覆盖冻结manifest。

## 解析与回执

每行产出 `source_path`、冻结源manifest SHA、shard名、row-group索引、row-group内行索引、全shard的0-based row ordinal、`afdb_id`、`blob_bytes`、`blob_sha256`、空值/长度状态及reader版本。写入压缩JSONL；按Parquet shard原子提交临时文件并写checkpoint，断点续跑只跳过SHA/大小匹配且EOF闭合的已提交shard。通过全量`.parquet`文件清单作为固定真实分片，不按虚构行号区间并行。

不将整个blob写进审计JSONL，避免再次膨胀几十GB；原始压缩对象仍只读保留。每个shard的receipt记录输入路径、size/mtime、footer分母、实际消费行数、非空ID数、blob字节总和、逐行SHA输出、解析失败/空值分母、EOF状态和输出哈希。

## 试验和资源门槛

1. 元数据pilot已核5个大小分位footer；字段一致，所有340个footer/schema已收录冻结清单。
2. 1核payload pilot（`blobs/00339.parquet`、`00321.parquet`）实读2 shard/88,011行，248,157,703 blob bytes，0 missing ID/null/empty blob，EOF闭合，约45,058行/秒（1.95秒）。
3. 4核payload pilot（`00000`、`00113`、`00222`、`00335`）实读4 shard/200,383行，568,859,788 blob bytes，0解析错误，EOF闭合，约228,573行/秒（0.877秒）。样本量小且cache状态不同，吞吐仅作为生产起点，不按比例承诺全量耗时。
4. 全量生产已按固定manifest互斥切成2个文件shard，分别在node16、node3各4 CPU执行；NAS1为共享输出，NAS7只读输入。Run IDs：`foldcomp-afdb-d21m-payload-g1-v1-node16`（shard 0/2）、`foldcomp-afdb-d21m-payload-g1-v1-node3`（shard 1/2）。资源执行器已回执STARTING，随后状态需继续核实；GPU不配置。

## 验收

- 输入闭合：340/340 shard及静态manifest绑定不变；来源文件path、size、mtime/footer行数逐项前后稳定；Parquet footer总行数仍为17,016,219。
- 读取闭合：每个shard的实际reader row count与footer完全一致、到EOF；总量17,016,219/17,016,219；每行有定位和blob SHA，non-empty/null/bad-row/exception按类别计数，不能只靠Parquet footer。
- 输出闭合：shard output与checkpoint一一对应，无遗漏重复；所有输出SHA、gzip CRC、行总数闭合；抽样从原Parquet独立重读并复算ID/blob SHA。
- 只完成上述内容时标记“Parquet压缩载荷读取G1已闭合”；结构解码成功数、AFDB accession映射、实体关系与训练准入仍是待办。

## 当前执行状态

Source manifest/schema冻结、1核与4核payload pilot、全量读取及独立审计均已完成。两路资源执行器run `foldcomp-afdb-d21m-payload-g1-v1-node16`、`foldcomp-afdb-d21m-payload-g1-v1-node3` 均以exit 0结束。两分片分别完成170/170 Parquet文件、8,515,052与8,501,167行；合计340/340、17,016,219/17,016,219行到EOF，0错误，blob字节47,925,494,371。独立审计校验340份源stat与receipt、340个gzip输出的SHA256/gzip CRC/行数；从`00000`、`00113`、`00339`三源shard独立读取138,048行并复算AFDB ID、blob字节长度和blob SHA，全部匹配。审计报告：`/nas/nas1/shared/wzc-foldcomp-afdb-v4-g1-20261023/payload-g1-v1/independent-audit.json`；完整逐文件JSONL与receipt均保留在同一G1目录。\
\
**结论**：仅“Parquet压缩载荷读取G1”闭合。不能据此宣称FoldComp结构可解码、结构科学质量通过、AFDB accession已映射到统一实体，或数据可进入训练。旧footer-only审计保留为G0历史证据。
