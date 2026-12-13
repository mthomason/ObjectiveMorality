---
layout: landing
lang: zh-CN
locale: zh_CN
title: "从规范画像开始"
description: "安装引擎，通过全部 28 个传统运行键控案例文档，读取确定与未确定状态，并使用报告、选择、比较、扫描、批量与重放命令。"
permalink: /zh/guides/getting-started/
---

# 从规范画像开始

本教程使用规范的 0.8 架构：键控前提案例文档、28 引擎画像、确定与未确定的判断、一份权威评估
报告，以及独立的充分性报告。案例只提供它评估过的前提；缺失的前提是未知。

**版本说明。** Objective Morality 0.9.1 已于 2026-12-11 发布。规范 28 引擎画像、键控案例文档
与交互式编写流程是当前工作流。用 `python3 -m pip install objective-morality` 安装已发布的包；
用 `python3 -m pip install 'objective-morality[interactive]'` 添加可选的交互额外项。Homebrew
公式 `brew install mthomason/tap/objective-morality` 默认安装交互额外项。下面的克隆路径面向
需要源代码树和开发工具的贡献者。0.9.0、0.8.1、0.8.0、0.7.0 与 0.6.0 发布仍可获取。Objective Morality 要求
Python 3.11 或更高版本；引擎和现有的非交互命令没有运行时依赖。

**0.10.0 版本准备（2026-12-13）。** 0.10.0 引擎和 `objective-morality-mcp` 0.1.0 已准备发布，但
尚未发布。在发布之前，上面的 0.9.1 安装是包索引中的当前版本；本指南和源代码树克隆描述的是已准备的
0.10.0 表面。发布后，可用 `python3 -m pip install objective-morality==0.10.0` 安装；服务器是单独
安装项，详见[智能体指南]({{ '/zh/agents/' | relative_url }})。

**更喜欢回答问题而不是编辑 JSON？** 交互流程会根据前提契约生成通俗问题，并保存普通的键控案例
文档。安装可选额外项并运行：

```sh
python3 -m pip install 'objective-morality[interactive]'
morals new --interactive
```

[二十问指南]({{ '/zh/guides/interactive/' | relative_url }})介绍控件、自适应行为、恢复与限制。
本指南其余部分使用一次性命令。

```sh
git clone https://github.com/mthomason/ObjectiveMorality.git
cd ObjectiveMorality
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -e ".[dev]"
# 开发提示界面时加入交互额外项：
python3 -m pip install -e ".[dev,interactive]"
```

Windows 上使用 `.venv\Scripts\activate` 激活环境。`dev` 额外安装测试与文档工具；
`interactive` 额外安装 Questionary 以使用增强提示。除非某一步另有说明，请从仓库根目录运行
所有命令。

## 1. 查看可用内容

```sh
morals --help
morals engines
morals requirements --engine rossian
```

`morals engines` 列出 28 个规范 ID、显示名、契约版本、前提数量、实现 ID 与判断值。
`morals requirements` 读取所选引擎契约，而不是手写目录。声明的需求意味着“该引擎读取这个
前提”；它不是逻辑充分性的主张。

[参考页]({{ '/zh/reference/' | relative_url }})中的生成清单列出每个规范引擎与每个前提定义。

## 2. 运行捆绑的键控案例

包在旧完整案例之外还附带键控案例文档。先从这个多传统电车案例开始：

```sh
morals run --case trolley_multitradition --detail summary
```

文本报告显示案例标签与行动、所选画像、有多少引擎确定与未确定、每个确定引擎自己的判断与含义、
每个未确定引擎尚未解决的前提键、有损的 GOOD/BAD/NEUTRAL 投影、分歧说明，以及一致性范围。
添加 `--detail verbose` 可查看每个提供的前提，以及每个引擎的契约、实现身份、声明前提与未解决键：

```sh
morals run --case trolley_multitradition --detail verbose
```

JSON 形式始终是完整的带版本 `evaluation-report` 文档：

```sh
morals run --case trolley_multitradition --format json
```

未确定的引擎**不是**中性判断。它意味着该引擎读取的至少一个前提缺失、受约束或不适用。报告会
列出是哪些。命令仍然以 0 退出，因为有效的部分案例是有效结果。当调用者需要严格门控时，添加
`--require-determined`；报告仍会写出，但如果有任何所选引擎未确定，命令以 1 退出。

## 3. 编写一个小型键控案例

保存为 `library_shift.json`：

```json
{
  "format": "objective-morality-case",
  "version": "1",
  "label": "library_shift",
  "action": "I promised to cover a friend's library shift. I left to help a classmate study, without arranging cover.",
  "premises": {
    "duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
    "duty_assessment.duties_violated": {"value": ["FIDELITY"]},
    "rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
    "rossian.violated_degrees": {"value": {"FIDELITY": "MODERATE"}}
  }
}
```

用 Rossian 引擎验证并运行它：

```sh
morals validate library_shift.json --engine rossian
morals run library_shift.json --engine rossian --detail verbose
```

Rossian 规则通过序数偏序比较初显义务。Fidelity 是完全义务；在相同程度下它优先于
beneficence。判断是 **Prima Facie Overridden**。只改变承诺的解除：

```json
{
  "format": "objective-morality-case",
  "version": "1",
  "label": "library_shift_released",
  "action": "I promised to cover a friend's library shift. My friend released me from the promise, so I left to help a classmate study.",
  "premises": {
    "duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
    "duty_assessment.duties_violated": {"value": []},
    "rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
    "rossian.violated_degrees": {"value": {}}
  }
}
```

保存为 `library_shift_released.json` 并运行：

```sh
morals run library_shift_released.json --engine rossian
```

没有列出被违反的义务，所以判断是 **Not Overridden**。改变的事实进入了前提，而不是描述文字。
这就是引擎存在的比较。

## 4. 观察不适用与未确定状态

运行捆绑的罗尔斯范围案例：

```sh
morals run --case rawlsian_out_of_scope --engine rawlsian
```

五个制度前提都以带原因的方式提供为不适用。Rawlsian 引擎未确定，报告列出不适用键。不适用不是
`NEUTRAL`：引擎并没有说该行动在道德上无关紧要，只是说作为公平的正义不为这个对象分配基本结构
判断。

用全部引擎运行不完整的电车案例：

```sh
morals run --case trolley_multitradition
```

文档提供的前提确定了若干引擎；其余未确定。请分别阅读两组。报告绝不会用默认值填充缺失前提。

## 5. 选择传统

`--engine` 可重复或逗号分隔：

```sh
morals run --case contractualist_coerced_agreement --engine contractualist,rawlsian
morals run library_shift.json --engine rossian --engine rawlsian
```

已选画像只评估那些引擎。画像与报告按规范注册表顺序记录所选身份。在第一个示例中，
contractualist 引擎确定并返回 `NOT_APPLICABLE`；Rawlsian 引擎未确定，因为案例没有提供它的
制度前提。选择未知引擎会在评估前失败；空或歧义的标记是用法错误。

## 6. 阅读报告，而不是共识

GOOD/BAD/NEUTRAL 行是**有损比较投影**。相同的核心值并不表明引擎在推理上一致，不同的核心值
也不表明某个引擎错误。权威判断是引擎自己的判断。报告绝不平均引擎、给它们排名或选出一个赢家。

一致性部分报告运行了的检查与跳过的检查及原因。跳过的检查不是失败的检查。引擎之间的张力可能
正是案例中有趣的部分。

## 7. 编写、验证并查看 schema

```sh
morals new -o blank_case.json
morals new --case contractualist_coerced_agreement -o contractualist_case.json
morals new --case trolley_switch -o legacy_case.json
morals schema
morals validate contractualist_case.json
```

`morals new` 默认写出键控模板。`--case NAME` 导出一份捆绑的键控文档；`--case NAME`
以键控形式导出一份捆绑的完整案例；`--document-format complete` 写出旧完整案例形状。
`morals schema` 打印键控案例文档的 draft-07 schema；`--document-format complete` 打印旧
schema。

键控条目恰好是 `{"value": ...}`（精确）、`{"constraint": ...}`（受约束）或
`{"inapplicable": "reason"}`（不适用）之一。缺失的键是未知。加载器拒绝所选画像未声明的
前提键；案例不能嵌入定义或悄悄重新定义前提。

## 8. 比较、扫描与批量

```sh
morals compare library_shift.json library_shift_released.json --engine rossian
morals sweep contractualist_case.json --premise contractualist.unforced --values false,true
morals batch contractualist_case.json --engine contractualist
```

- `compare` 在同一画像下评估两侧，并报告前提差异与每个引擎的状态。只有当两侧都确定时才报告
  判断比较；否则状态差异就是观察结果。
- `sweep` 变化一个精确的整数、布尔或枚举前提，并保持案例其余已评估部分不变。状态变化计为
  一次转变。列表、映射或文本前提会被拒绝，而不是被赋予臆造的域。
- `batch` 保留每个引擎的状态，并按声明画像与行动分组。它绝不合并无关行动，也绝不把未确定
  引擎计为 `NEUTRAL`。

已选画像 JSON 形式是带版本的。批量出现错误或未确定案例时，CLI 以 1 退出，但仍写出完整报告。

## 9. 分析充分性

就绪意味着所选引擎读取的每个前提都是精确值。它**不**意味着现有信息在逻辑上足以支持一个
可辩护的判断。独立的充分性报告接收评估文档：

```json
{
  "format": "objective-morality-assessment",
  "version": "1",
  "label": "partial_kantian",
  "premises": {
    "kantian.maxim_fails_conception": {"value": false}
  }
}
```

把它保存为 `partial_kantian.json` 并运行：

```sh
morals analyze partial_kantian.json --engine kantian --reason
morals analyze partial_kantian.json --engine kantian --format json
```

文本报告显示实际检查的有限域、扫描结果、剩余叶子的相关性以及任何理由类别。有限主张只对所声明
的域精确。演练见[分析一个案例]({{ '/zh/guides/analyze/' | relative_url }})，词汇见
[分析语义]({{ '/research/analysis-semantics/' | relative_url }})（英文）。

## 10. 重放审计记录

历史完整案例记录与 0.8 键控记录属于不同家族。重放读取记录的 schema 版本并选择匹配的路径：

```sh
morals replay docs/assets/examples/report_audit_v0.5.0.json
morals replay docs/assets/examples/report_audit_v0.5.0.json --allow-semantic-match
```

v0.5.0 记录是真实的历史记录，不是用当前代码合成的。它的前提是完整的经典前提，当前重放会在
当前画像下重新评估它们。修正后的引擎读取经典集合之外的前提，因此它们未确定，记录的判断不会
被复现。严格重放和语义重放都会失败；该记录仍可作为历史重放。要复现其原始输出，请使用 0.5.0
发布产物。

版本 4 的键控记录存储键控案例文档、所选画像、每个引擎的确定或未确定状态与判断状态，以及修订身份。重放
在记录的规范实现下重新评估存储的案例，并分别报告记录状态与重新评估状态、记录判断与重新评估
判断。规则变化绝不会产生精确匹配，即使稳定的判断恰好一致。语义匹配是可复现性，不是对记录的
认证。

## 11. 运行 Python 演练

下面的示例使用与 CLI 相同的键控文档和规范契约。每个都是完整程序。

### 已选画像演练

```python
{% include generated/examples/getting_started.py.txt %}
```

运行它：

```sh
python3 docs/assets/examples/getting_started.py
```

{% include generated/getting-started-output.md %}

第一份报告用 Kantian、Ethics of Care 和 Rawlsian 评估 `trolley_incomplete`：一个确定判断，
两个未确定引擎。第二份评估 `rawlsian_out_of_scope` 并打印不适用键。就绪不是逻辑充分性。

### 键控比较、扫描与批量

```python
{% include generated/examples/research_adapters.py.txt %}
```

运行它：

```sh
python3 docs/assets/examples/research_adapters.py
```

{% include generated/research-adapters-output.md %}

三个适配器都通过 `run_case` 评估，并保留每个引擎的确定判断或未确定状态。批量只把共享同一
声明画像与同一行动的案例分到一组。

### 键控审计重放

```python
{% include generated/examples/audit_replay.py.txt %}
```

运行它：

```sh
python3 docs/assets/examples/audit_replay.py
```

{% include generated/audit-replay-output.md %}

全新的键控记录精确复现。编辑一个前提会保留状态比较，但会破坏判断与语义匹配。重放是可复现性，
不是认证。

### 历史名称

较早的 0.7 文档使用过诸如 `universalized_result.self_collapse` 与
`cooperative_outcome.societal_trust_change` 的键，以及诸如
`morals run kantian.json --engine kantian --engine rawlsian` 的命令。这些名称描述的是已退役的
经典前提集合。规范契约使用 `morals requirements` 显示的键；上面的示例已迁移到键控模型。

## 12. 后续阅读

- [项目参考]({{ '/zh/reference/' | relative_url }})——每个引擎、前提、状态、报告字段、文档
  家族与 CLI 命令。
- [前提契约与评估]({{ '/design/premise-contracts/' | relative_url }})（英文）——定义、评估与
  profile-result API。
- [使用命令行]({{ '/zh/guides/cli/' | relative_url }})——所有命令、格式与退出码。
- [添加框架]({{ '/zh/guides/add-a-framework/' | relative_url }})——类型化自定义引擎。
- [分析一个案例]({{ '/zh/guides/analyze/' | relative_url }})——充分性报告、显式域、获取模型、
  符号证明与资源耗尽。
