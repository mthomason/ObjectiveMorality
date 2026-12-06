---
layout: landing
lang: zh-CN
locale: zh_CN
title: "添加案例"
description: "向 Objective Morality 添加一个最小案例、一个完全指定的案例和一个纯 JSON 案例。"
permalink: /zh/guides/add-a-case/
---

# 添加案例

一个案例就是一个 `MoralContext`：对一项行动以及你认为为真的前提的结构化描述。你可以用 Python 构建它、把它保存为 JSON，或加载一个现有的 JSON 文件。下面的两个示例是完整程序；请从项目文件夹运行它们，或把它们复制到 `README.md` 旁边。

如果你是项目新手，请先阅读[编写你的第一个伦理案例]({{ '/zh/write-a-case/' | relative_url }})。它解释了图书馆值班示例和 Rossian 权重。

## 简单示例

最小的有用案例提供一项行动和一份义务评估。其余一切都保持默认值。

```python
{% include generated/examples/add_case_simple.py.txt %}
```

从项目文件夹运行它：

```sh
python3 add_case_simple.py
```

预期：

{% include generated/add-case-simple-output.md %}

只有 Rossian 模型读取义务评估。其他引擎使用各自的默认值：没有普遍化矛盾、后果为零、合作稳定、没有信任违背，行动者是陌生人。这就是为什么 Kantian、Contractualist 和 Rawlsian 的判断是有利的，而 Utilitarian 和 Ethics of Care 的判断是中性的。默认值也是前提；如果你的论证依赖它，就要说明它。

## 完整示例

完整示例设置了每个字段。当案例需要的不只是义务时，把它用作模板。

```python
{% include generated/examples/add_case_full.py.txt %}
```

运行它：

```sh
python3 add_case_full.py
```

预期：

{% include generated/add-case-full-output.md %}

程序保存 `moral_data/my_full_case.json`，把它加载回来，并比较判断。保留判断的往返是 JSON 案例的可复现性检查。

### 每个字段的含义

| 字段 | 填写什么 |
| --- | --- |
| `action_description` | 一个简短、人可读的标签。除与关怀相关的关键词外，模型不解析它。 |
| `universalized_result.self_collapse` | 如果普遍采纳会使该实践本身失效，则为 true。 |
| `universalized_result.contradiction_in_will` | 如果理性行动者无法意欲普遍采纳，则为 true。 |
| `consequences.net_flourishing` | 你对繁荣影响的估计。 |
| `consequences.net_utility` | 你对福祉影响的估计，在时间折现之前。 |
| `consequences.power_expression` | 用于能动性与生命肯定的尼采式指标。 |
| `consequences.time_horizon` | `SHORT`、`MEDIUM` 或 `LONG`；折现效用并修正 Rossian 权重。 |
| `consequences.individual_impact` | 从 `ImpactSubject` 名称到整数的映射。正数有帮助；负数有害。 |
| `cooperative_outcome.stable` | 合作是否保持稳定。 |
| `cooperative_outcome.societal_trust_change` | 正数增强信任；负数削弱信任。 |
| `trust_impact.breach` | 信任是否遭到违背。 |
| `trust_impact.relationships_affected` | 行动触及的关系类型。 |
| `trust_impact.impact_type` | 行动如何触及这些关系。 |
| `agent.agent_type` | 行动者的角色或关系。`FRIEND` 和 `FAMILY_MEMBER` 会修正 Rossian 权重。 |
| `agent.virtues` / `agent.vices` | 行动表现出的品格特质。 |
| `duty_assessment.duties_upheld` | 行动所履行的 Rossian 义务。 |
| `duty_assessment.duties_violated` | 行动所违反的 Rossian 义务。 |

[项目参考]({{ '/zh/reference/' | relative_url }}#the-data-model)解释了每个字段、类型、默认值，以及读取它的引擎。

## 纯 JSON 路径

如果你的案例来自另一个程序，请加载 JSON，而不是在 Python 中构造它。完整文件是：

```json
{% include generated/examples/full_case.json.txt %}
```

完整的加载器是：

```python
{% include generated/examples/add_case_json.py.txt %}
```

运行它：

```sh
python3 add_case_json.py
```

预期：

{% include generated/add-case-json-output.md %}

JSON 规则：

- 除 `Consequences.individual_impact` 外，每个键都是必需的，后者默认为 `{}`。
- 枚举名称区分大小写：`"FIDELITY"`、`"FRIEND"`、`"MEDIUM"`。
- `individual_impact` 的键是 `ImpactSubject` 名称；值是整数。
- 使用现有文件作为模板，而不是凭记忆写出形状。

## 把它加入演示

`morals/cli/demo.py` 中的 CLI 演示会运行其中明确列出的案例。要添加你的案例：

1. 在 `main()` 中构造上下文。
2. 用唯一的名称调用 `engine_runner.run_engines("your_case", context)`。
3. 在其他显示调用旁边添加来自 `morals.cli.render` 的 `display_results("your_case", context, results)`。
4. 如果案例应当可复用，把相同的前提放进 `morals/data/cases/your_case.json`，以便 `morals run --case your_case` 能加载它，并把名称加入 `morals/data/catalog.py` 中的 `BUNDLED_CASES`。
5. 添加一个运行该案例并固定其判断的测试。

如果案例属于公开图库，把它加入 `morals/data/catalog.py` 中的 `PUBLIC_GALLERY_CASES`，并运行 `python3 -m scripts.generate_docs`。公开选择是有意为之；`suicide` 案例保持捆绑，但不公开，也无法用 `--case` 按名称加载。

## 检查清单

- [ ] 案例能在 Python 中加载，并且如果它有 JSON 文件，能通过 `save_context` 和 `load_context` 往返。
- [ ] 每个改变的事实都出现在结构化前提中，而不只是出现在 `action_description` 中。
- [ ] 你依赖的默认值在你的论证中已说明。
- [ ] 判断由测试固定。
- [ ] 如果案例是公开的，图库数据和案例清单已重新生成。
- [ ] 讨论中注明了你运行的引擎修订或提交。

## 相关页面

- [编写你的第一个伦理案例]({{ '/zh/write-a-case/' | relative_url }})——初学者路径。
- [添加框架]({{ '/zh/guides/add-a-framework/' | relative_url }})——添加一个新引擎。
- [项目参考]({{ '/zh/reference/' | relative_url }})——每个字段和规则。
- [集成引擎]({{ '/zh/guides/ai-guardrail/' | relative_url }})——在审计追踪中使用案例。
