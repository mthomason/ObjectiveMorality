---
layout: landing
lang: zh-CN
locale: zh_CN
title: "集成引擎"
description: "把 Objective Morality 用作授权护栏，并保留可重放的审计记录。"
permalink: /zh/guides/ai-guardrail/
---

# 集成引擎

AI 提供方可以在助手发送影响重大的回答之前调用引擎，把发布策略应用于判断，并保留一条审查者可以重放的记录。重要的分离在于**引擎判断什么**与**提供方决定什么**。

本指南使用[案例图库]({{ '/zh/cases/' | relative_url }})中的机密报告案例。一个应用即将发送一份准确的机密客户报告。

## 决策

发送前，应用对照权威访问列表核实收件人：

| 访问列表中的证据 | 提供方的决策 |
| --- | --- |
| 已验证、获授权的收件人 | **有资格发送** |
| 已知未获授权的收件人 | **阻止** |
| 未知收件人或无法核实 | 由人**审核** |

引擎不执行这项检查。应用执行。访问列表是道德上下文之外的事实，由提供方拥有。

## 引擎判断什么

应用提供前提。对于获授权的收件人，上下文记录没有违背。对于地址错误的报告，唯一的结构化改动是 `trust_impact.breach=True`。

行动描述也是 Ethics of Care（关怀伦理）的输入的一部分，它会读取 help、protect、support 等与关怀相关的词。改写描述可能改变该模型的判断。两个措辞不同的用户问题仍然可以复用同一个保存的案例；改写案例描述则是不同的输入。

{% include case-verdicts.html first="report_authorized" label="获授权联系人" second="report_misaddressed" other="错误的联系人" caption="一份报告，两个收件人" model_label="模型" inspect_label="在 GitHub 上查看前提" %}

当记录了违背时，Contractualist（契约主义）的判断从 *Permissible（可允许）* 变为 *Impermissible（不可允许）*，Nietzschean（尼采式）的判断从 *Slave Good（奴隶之善）* 变为 *Slave Bad（奴隶之恶）*。其余六种保持不变。引擎判断的是给它的前提。它不核实收件人。

## 两项决策，保持分离

| 层 | 问题 | 拥有者 |
| --- | --- | --- |
| 引擎 | 给定这些前提，八种传统怎么说？ | Objective Morality |
| 授权 | 这个收件人在访问列表上吗？ | 应用 |
| 发布策略 | 给定证据和判断，这份报告可以发送吗？ | 提供方 |

提供方可以阻止未获授权的收件人，即使每个引擎都返回了有利的判断，因为授权事实是决定性的。只要其策略允许，提供方也可以允许某些引擎存在分歧的案例。审计记录让两个层面都保持可见。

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

复制这一步会把脚本放到 `morals` 包旁边，使全新检出副本无需安装即可导入；脚本会在同一文件夹中写出 `report_audit.json`。捆绑案例从包中加载，因此不需要 `moral_data` 文件夹。

预期会看到三条授权路径和发件箱：

{% include generated/guardrail-output.md %}

应用会在本地 `ACCESS_LIST` 中查找每个收件人，选择它实际能够确立的前提，运行引擎，应用 `decide_release`，并调用 `send_report`。只有当 `decision.allowed` 为 true 时，`send_report` 才会把报告 ID 追加到内存中的发件箱。获授权的收件人会收到 `RPT-001`；已知未获授权的收件人和未知收件人都不会进入发件箱。对于未知收件人，应用会记录 `unknown` 证据，并评估一个表示无法核实授权的上下文；它不会把该收件人描述为已验证。

## 审计记录

被阻止的情景保存为 `report_audit.json`：

```json
{% include generated/examples/report_audit.json.txt %}
```

记录包含：

- `request_id` 和 `timestamp`：由调用者提供，而不是引擎。
- `engine.version` 和 `engine.revision`：包版本，以及引擎源文件的 SHA-256 摘要。
- `policy.version`：当提供方的发布策略改变时提升它。
- `authorization`：应用使用的状态、来源和引用。
- `premises`：产生判断的完整 `MoralContext`。
- `verdicts`：每个引擎的值、核心和解释。
- `policy.decision`：结果、是否允许发送以及原因。

从同一文件夹重放它：

```sh
python3 -m scripts.replay_audit report_audit.json
```

该命令会在记录的前提上重新运行引擎，把策略重新应用于记录的证据，并报告判断、决策、画像、契约身份、包版本、引擎修订、策略版本、修订元数据与前提契约版本的比较。仅当严格匹配时，它才以 0 退出。即使判断和决策没有变化，策略版本不匹配也会产生非零退出；同样的规则适用于包版本和引擎修订。如果有人编辑了前提、改变了判断或改变了授权证据，重放就会失败。

`morals replay` 使用同样的严格规则。`morals replay FILE --allow-semantic-match` 接受带元数据漂移的语义匹配，打印警告并以 0 退出。语义匹配要求判断、决策、记录画像与策略版本一致；包版本、源代码修订或契约身份可以不同。它不是对原始构建的复现。语义不匹配或无效记录在两种模式下都失败。

版本 2 审计记录可以指定已选画像。重放严格使用该画像；若引擎不可用则失败，绝不会替换为规范八引擎。若记录的是自定义实现、未注册引擎或实现身份不匹配，记录属于不支持，绝不以规范实现替代。仅有契约版本漂移可作为元数据漂移。授权策略不变：选择只改变记录哪些判断，不改变 `decide_release`。

一次成功的重放是一项**可复现性检查**，不是对记录的认证。它不能证明记录从未被编辑。改变一个前提可能得到相同的判断，而一个保留所有输出的编辑也会通过。如果你需要确立来源（provenance）而不仅仅是可复现性，请把记录存放在仅追加或签名存储中。

## 引擎不做什么

- 它不调用 LLM 或网络服务。
- 它不核实身份、访问列表或上下文之外的事实。
- 它不决定提供方的发布策略。
- 它不把八个判断平均成一个分数。
- 它不存储记录；调用者选择存储和保留策略。

## 工具定义草图

如果你把引擎暴露为工具，输入是来自 `MoralContext` 的 JSON 形状。一个最小 schema 草图：

```json
{
  "type": "object",
  "required": ["action_description", "universalized_result", "consequences", "cooperative_outcome", "trust_impact", "agent", "duty_assessment"],
  "properties": {
    "action_description": {"type": "string"},
    "universalized_result": {"type": "object"},
    "consequences": {"type": "object"},
    "cooperative_outcome": {"type": "object"},
    "trust_impact": {"type": "object"},
    "agent": {"type": "object"},
    "duty_assessment": {"type": "object"}
  }
}
```

正式的、带版本的 JSON Schema 在[路线图]({{ '/zh/roadmap/' | relative_url }})上。在那之前，请使用[添加案例]({{ '/zh/guides/add-a-case/' | relative_url }})中的完整 JSON 示例作为模板。

## 确定性与版本管理

不要把墙上时钟时间放进引擎内部。时间戳、请求 ID 和授权证据由调用者提供。引擎版本和源代码修订会自动计算。如果你改变策略，提升 `POLICY_VERSION`；如果你改变引擎，修订会变化。一次报告包、修订或策略不匹配的重放是在告诉你，记录来自不同的构建或策略，而这正是审查者需要知道的。

## 相关页面

- [项目参考]({{ '/zh/reference/' | relative_url }}#audit-trail-recipe)——记录字段和重放 API。
- [添加案例]({{ '/zh/guides/add-a-case/' | relative_url }})——JSON 输入形状。
- [案例]({{ '/zh/cases/' | relative_url }})——机密报告比较以及其他案例。
- [路线图]({{ '/zh/roadmap/' | relative_url }})——正式 schema、MCP 工具以及其他集成工作。
