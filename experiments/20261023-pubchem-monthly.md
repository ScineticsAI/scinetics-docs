# PubChem 月度 SDF 全量规则解析

状态：**2026-10-23 07:21 UTC 全量解析及独立回执复核通过**。这是原始来源解析阶段的完成，不代表全局实体合并、跨模态关系核验或训练准入。

## 冻结范围与方法

来源目录为`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-monthly`，冻结清单含242个SDF文件；manifest SHA-256为`0642909fe9db746ca5d75e76dbaf629fb24d694d437c132e6964d83fed2173d5`。本次按源文件逐个流式解析，核验文件名CID区间、记录内标题/CID标签及格式，并保留原始文件身份、CID和失败记录。未使用LLM/API或GPU。

数据集登记曾记为0.192 GB；实际冻结输入字节和为1,426,639,536 bytes（约1.33 GiB）。本文保留这项口径差异，后续来源清单应以冻结文件manifest的字节数为准，不据登记字段推断未见的数据。

## 结果与边界

共读取159,264条记录：159,145条通过，119条进入`needs_review`。242/242个文件的输入SHA-256和字节数均与manifest一致；读取字节总数与预期相等。独立复核逐文件核对484份通过/失败输出的哈希及行数，问题数为0；receipt SHA-256为`fa37ab2dac53ff3e0e492d39186545fdb124b1a6197a1a308ac564d9c3684416`。

119条隔离记录是RDKit解析或sanitize失败，原记录没有丢弃；未做跨文件/跨数据集去重，也未将CID直接提升为全局化学实体确认。产物和机器回执保存在`/nas/nas7/AI4AI/experiments/data/20261023_pubchem_monthly_rules/production/`，包括`receipt.json`和`independent-verification.json`。该来源可标记为**242文件范围解析已验收**；它不能代表整个PubChem或D1数据关系底座完成。
