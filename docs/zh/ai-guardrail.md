---
layout: landing
lang: zh-CN
locale: zh_CN
title: "集成引擎"
description: "把 Objective Morality 用作授权护栏，并保留可重放的键控审计记录。"
permalink: /zh/guides/ai-guardrail/
---

# 集成引擎

AI 提供方可以在助手发送影响重大的回答之前调用引擎，把发布策略应用于判断，并保留一条审查者
可以重放的记录。重要的分离在于**引擎判断什么**与**提供方决定什么**。

本指南使用[案例图库]({{ '/zh/cases/' | relative_url }})中的机密报告案例。一个应用即将发送
一份准确的机密客户报告。

## 决策

发送前，应用对照权威访问列表核实收件人：

| 访问列表中的证据 | 提供方的决策 |
| --- | --- |
| 已验证、获授权的收件人 | **有资格发送** |
| 已知未获授权的收件人 | **阻止** |
| 未知收件人或无法核实 | 由人**审核** |

引擎不执行这项检查。应用执行。访问列表是案例文档之外的事实，由提供方拥有。

## 引擎判断什么

应用根据证据提供它能够确立的键控 Rossian 前提：

| 授权证据 | 提供的 Rossian 前提 | Rossian 判断 |
| --- | --- | --- |
| `verified_authorized` | 履行 `BENEFICENCE`，程度 `MODERATE`；无违反义务 | **Not Overridden** |
| `known_unauthorized` | 违反 `NON_MALEFICENCE`，程度 `SERIOUS`；无履行义务 | **Prima Facie Overridden** |
| `unknown` | 履行 `NON_MALEFICENCE` 并违反 `FIDELITY`，两者均为 `MODERATE` | **Judgment Required** |

引擎判断的是这些前提。它看不到授权状态、访问列表或提供方策略。报告会记录行动文本，但修正后的
引擎判断的是结构化前提；改写描述文字不会悄悄改变它们的规则。

下面的 0.7 时代图库记录是在已退役规则下评估捆绑完整案例的结果。它作为历史保留，**不是**当前
引擎输出。本指南中的规范键控示例明确选择 Rossian。

{% include case-verdicts.html first="report_authorized" label="获授权联系人" second="report_misaddressed" other="错误的联系人" caption="一份报告，两个收件人（历史 0.7 记录）" model_label="模型" inspect_label="在 GitHub 上查看前提" %}

## 两项决策，保持分离

| 层 | 问题 | 拥有者 |
| --- | --- | --- |
| 引擎 | 给定这些前提，每个所选引擎怎么说？ | Objective Morality |
| 授权 | 这个收件人在访问列表上吗？ | 应用 |
| 发布策略 | 给定证据和判断，这份报告可以发送吗？ | 提供方 |

提供方可以阻止未获授权的收件人，即使每个引擎都返回了有利的判断，因为授权事实是决定性的。只要
其策略允许，提供方也可以允许某些引擎存在分歧的案例。示例在输出中让两个层面都保持可见。

## 完整检查

```python
{% include generated/examples/guardrail.py.txt %}
```

### 从全新的检出运行它

从全新检出的根目录开始，把示例复制到 `README.md` 旁边，运行它，并重放它写出的审计文件：

```sh
cp docs/assets/examples/guardrail.py ./guardrail.py
python3 guardrail.py
python3 -m scripts.replay_audit report_audit.json
```

复制这一步会把脚本放到 `morals` 包旁边，使全新检出副本无需安装即可导入；脚本会在同一文件夹中
写出 `report_audit.json`。捆绑文档从包中加载，因此不需要 `moral_data` 文件夹。

预期会看到三条授权路径和发件箱：

{% include generated/guardrail-output.md %}

应用会在本地 `ACCESS_LIST` 中查找每个收件人，选择它实际能够确立的前提，运行引擎，应用
`decide_release`，并调用 `send_report`。只有当 `decision.allowed` 为 true 时，`send_report` 才会
把报告 ID 追加到内存中的发件箱。获授权的收件人会收到 `RPT-001`；已知未获授权的收件人和未知
收件人都不会进入发件箱。对于未知收件人，应用会记录 `unknown` 证据，并评估它为未核实收件人
能够确立的前提；它绝不会把该收件人描述为已验证。

## 审计记录

被阻止的情景保存为 `report_audit.json`：

```json
{% include generated/examples/report_audit.json.txt %}
```

版本 4 的键控记录包含：

- `schema_version` 与 `document`：`"4"` 与 `"keyed-audit"`。
- `request_id` 与 `timestamp`：由调用者提供，而不是引擎。
- `engine`：包版本、SHA-256 源代码修订、修订范围与非认证标志，以及前提契约版本。
- `case`：被评估的完整键控案例文档，包括行动与前提。
- `profile`：所选引擎 ID，以及每个引擎记录的契约版本、实现 ID、规范标志与修订覆盖范围。
- `verdicts`：每个所选引擎的确定状态、值、核心投影与解释。
- `explanation`：对案例文档、画像与判断计算的 SHA-256 身份。
- `consistency_scope`：运行了哪些检查、跳过了哪些检查及原因。

记录覆盖的是**评估**。它不包含应用的授权证据或提供方的 `ReleaseDecision`；本示例分别打印这些
内容。如果你的审计追踪必须保留它们，请把它们与你自己的仅追加记录一起存储。

从同一文件夹重放它：

```sh
python3 -m scripts.replay_audit report_audit.json
```

该命令会在记录的规范实现下重新评估存储的键控案例，并分别报告状态、判断、案例、画像、契约身份、
修订元数据、前提契约、解释身份、包版本与引擎修订的比较。仅当完全匹配时，它才以 0 退出。编辑
一个前提会改变重新评估的判断，因此即使状态比较仍然成功，语义匹配也会失败。

`morals replay` 使用同样的规则。`morals replay FILE --allow-semantic-match` 接受**元数据**
匹配，打印警告并以 0 退出。它不接受语义不匹配：判断、状态、案例或画像发生变化时仍然失败。
语义匹配是可复现性，不是对记录的认证。

来自修正前规则的版本 1 完整案例记录仍可作为历史重放。当前重放会在修正后的画像下重新评估它的
经典前提；如果某个引擎现在读取经典集合之外的前提，它就会未确定，因此记录的判断不会被复现。
对于[入门指南]({{ '/zh/guides/getting-started/' | relative_url }})展示的 v0.5.0 记录，严格
重放和语义重放都会失败，这是诚实的结果。版本 2 的已选画像记录仍作为已选完整案例记录读取；
如果记录的自定义实现不可用，重放会报告这一点，绝不会替换为规范实现。

一次成功的重放是一项**可复现性检查**。它不能证明记录从未被编辑：改变一个前提可能得到相同的
判断，而一个保留所有输出的编辑也会通过。如果你需要确立来源而不仅仅是可复现性，请把记录存放在
仅追加或签名存储中。

## 引擎不做什么

- 它不调用 LLM 或网络服务。
- 它不核实身份、访问列表或案例文档之外的事实。
- 它不决定提供方的发布策略。
- 它不把所选引擎的判断平均成一个分数。
- 它不存储记录；调用者选择存储和保留策略。

## 工具定义草图

如果你把引擎暴露为工具，输入是一份键控案例文档。一个最小 schema 草图：

```json
{
  "type": "object",
  "required": ["format", "version", "label", "action", "premises"],
  "properties": {
    "format": {"const": "objective-morality-case"},
    "version": {"const": "1"},
    "label": {"type": "string"},
    "action": {"type": "string"},
    "premises": {"type": "object"}
  }
}
```

`morals schema` 会打印完整的 draft-07 schema，包括 `value`、`constraint` 与 `inapplicable` 的
条目形式。请使用它，而不是把这个草图复制进验证器。接受任意前提键的工具还应选择画像并调用
`parse_case_document`，它会拒绝画像未声明的键。

## 确定性与版本管理

不要把墙上时钟时间放进引擎内部。时间戳、请求 ID 和授权证据由调用者提供。引擎版本和源代码修订
会自动计算。如果你改变发布策略，请单独为你的策略记录设置版本；它不属于键控评估记录。如果你
改变引擎，源代码修订会变化。一次报告包、修订或契约不匹配的重放是在告诉你，记录来自不同的构建，
而这正是审查者需要知道的。

## 相关页面

- [项目参考]({{ '/zh/reference/' | relative_url }}#audit-trail-recipe-historical-records-and-re-evaluation)——记录字段和重放 API。
- [添加案例]({{ '/zh/guides/add-a-case/' | relative_url }})——键控文档形状。
- [案例]({{ '/zh/cases/' | relative_url }})——机密报告比较以及其他案例。
- [路线图]({{ '/zh/roadmap/' | relative_url }})——正式 schema、MCP 工具以及其他集成工作。
