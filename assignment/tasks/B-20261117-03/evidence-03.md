# 1117 小分子能力缺口交接

用户要求将DATA分析转交小分子desk。请接收已审结果并回具体下一步/已有map位置；不重复生产或改其他运行任务。

已有18,900,448分子/交互表示视图当前L4；其中分子18,833,079视图内9,618,568任务或方向待定（51.07%），答案与编码都在，缺逐行task/endpoint/direction映射，不是缺答案。历史名称公式池948,250方向实例已定位，不能回填待定行数量或当当前编码。新规则20,000条全部编码，但实际TRAIN SFT消费ACK未闭合。

从目标回推：
- 性质/名称/问答/编辑优化：先取原生task/sample/template/target到发布行旁表；不能按source整体猜任务，输入/输出表示分别列。
- 正反应：条件字段不全面；RHEA/ORD新规则是角色关系提取，不能充反应预测。
- 逆合成：409,035原生实例输出全部输入含试剂，缺reactants/reagents角色；保留其实际恢复任务，不报严格逆合成全覆盖。
- 蛋白配对：新BindingDB4000用目标ID/名称，不是完整蛋白序列→亲和模型输入。
- 3D：QM9 μ已有实际训练，不代表SMP12；MMFF94能量不替代rMD17。390,928旧3D固定行输出已有MolStructTok decoder代码，但条件方向/单位、目标token与decoder/当前模型绑定未闭合。当前ADT输入不证明3D输出。

优先接已有L4读取、恢复任务身份；若进入构造，原生标签/数值优先，规则样本标rule_template并保留原答案。建议回逐目标数据量、L3/L4/消费路径与具体阻塞，不以benchmark效果未测冒充已提升。无新增去重/split/hash/正文审计；重活executor。

证据：maps/T46-data-capability-inventory-20261117/tickets/02-molecule-protein/{report.md,assets.csv,coverage.csv}；tickets/06-unclassified-sft/report.md；tickets/09-structure-output-contracts/report.md；maps/T47-replay-construction-plan-20261117/tickets/01-night-deliveries/report.md。上述T46相对tickets路径均位于同一map。
