# catalog.csv字段与最小加载说明

一行描述一个明确benchmark＋来源版本＋既有split＋输入视图/协议。相同输入的多个指标可以写在同一行；不同版本或协议保留不同记录。不要把相近名称强行合并，也不做内容去重。已知父子集合和多视图关系在count_note中说明。

| 列名 | 写什么 |
|---|---|
| benchmark | 具体benchmark/任务名，例如清单里原有的端点名；不只写“RNA” |
| domain | DNA、RNA、分子、蛋白、结构、跨实体、通用或Agent |
| source_version | 上游来源名称＋现有release/revision；未知写待补 |
| split | 现有train/validation/test或quick/full名称；不新建或重分 |
| count | 对应范围已有数量；未知留空，不能填0 |
| count_unit | 请求、题目、行、结构组装体等实际单位；不把请求量称去重实体数 |
| count_note | 计数观察日期、父子/多视图/quick包含关系及未核边界 |
| input_path | 存储池＋已有输入路径；未可读注明，不能猜新挂载前缀 |
| label_path | 独立金标/label位置及访问边界；标签缺失单列，不嵌入demo请求 |
| metric | 指标名、方向、聚合和必要单位；不把分割名称当指标 |
| loader_or_adapter | 现有EvalScope dataset/adapter入口或原scorer；未接线写待补，不实现新框架 |
| phase1 | 12月4日候选、通用护栏、非本阶段、暂缓或历史；不是已锁定硬门 |
| readiness | 可进入加载复核、已有资料但缺项、暂缓、历史保留；说明只反映本次整理证据 |
| missing | 具体缺少的输入/标签/版本/split/路径访问/adapter信息；无缺项写无 |
| existing_copy | 可复用的既有NAS副本/映射；无确切映射写待补，不发起复制 |

列名固定以便wzc阅读比较；字段内容来自现有材料，未实际读取的数据不写“加载通过”。README只需解释目录组织、主要范围、阶段优先级、缺项以及每类现有loader的最小调用/输入格式说明。命令未运行就标“未执行”；不为写说明安装环境或启动服务。已有raw数据、模型和大日志继续留在NAS，交付不包含其副本。
