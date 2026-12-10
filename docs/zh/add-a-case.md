---
layout: landing
lang: zh-CN
locale: zh_CN
title: "添加案例"
description: "向 Objective Morality 添加一个最小键控案例、一个完整指定的键控案例和一个纯 JSON 键控案例。"
permalink: /zh/guides/add-a-case/
---

# 添加案例

案例是一份键控案例文档：一项行动、一个标签，以及你评估过的前提。你可以用 Python
构建它、把它写成 JSON，或加载一个现有的 JSON 文件。下面三个示例都是完整程序；请从项目根目录
运行它们，或把它们复制到 `README.md` 旁边。

如果你是项目新手，请先阅读[编写你的第一个伦理案例]({{ '/zh/write-a-case/' | relative_url }})。
它讲解了图书馆值班示例和 Rossian 规则。

## 简单示例

最小的有用案例提供一项行动和 Rossian 义务前提。每个前提都是 `premises` 映射中的一个条目。

```python
{% include generated/examples/add_case_simple.py.txt %}
```

从项目根目录运行它：

```sh
python3 docs/assets/examples/add_case_simple.py
```

预期：

{% include generated/add-case-simple-output.md %}

脚本只选择 Rossian 引擎。文档恰好提供该引擎读取的四个前提，所以报告是确定的。键控文档只提供
已评估的前提：缺失的键是未知。如果你选择了一个需要缺失前提的引擎，该引擎就是未确定；它绝不会
被赋予默认值，也绝不会被计为 `NEUTRAL`。

## 完整示例

完整示例提供所选引擎读取的每个前提。当案例需要的不只是义务时，把它用作模板。

```python
{% include generated/examples/add_case_full.py.txt %}
```

运行它：

```sh
python3 docs/assets/examples/add_case_full.py
```

预期：

{% include generated/add-case-full-output.md %}

程序写出 `my_full_case.json`，通过 `load_case_document` 重新加载它，用同一个 runner 评估两份
副本，并比较两个 `report_document` 字典。`Reloaded report matches: True` 是键控 JSON 案例的
可复现性检查。

## 键控文档包含什么

| 字段 | 填写什么 |
| --- | --- |
| `format` | 字面值 `objective-morality-case`。 |
| `version` | 文档版本，目前是 `"1"`。 |
| `label` | 案例的简短名称。它出现在报告中，但不会被当作前提解析。 |
| `action` | 一项行动的人类可读描述。报告会记录它；引擎判断的是前提。 |
| `premises` | 从所选画像声明的前提键到恰好一个条目的映射。 |

每个条目恰好是以下之一：

| 条目 | 含义 |
| --- | --- |
| `{"value": ...}` | 精确的已评估值。精确的 `0` 或 `false` 是一个值，不是缺失。 |
| `{"constraint": ...}` | 受约束的值集，例如 `IntegerRange` 或 `ValueSet`。 |
| `{"inapplicable": "reason"}` | 该前提不适用。需要它的引擎会未确定。 |

示例使用这些键：

| 键 | 读取者 | 在示例中的含义 |
| --- | --- | --- |
| `duty_assessment.duties_upheld` | Rossian | 行动所履行的表面义务。 |
| `duty_assessment.duties_violated` | Rossian | 行动所违反的表面义务。 |
| `rossian.upheld_degrees` | Rossian | 每项被履行义务的序数程度（`SLIGHT`、`MODERATE`、`SERIOUS`）。 |
| `rossian.violated_degrees` | Rossian | 每项被违反义务的序数程度。 |
| `kantian.maxim_fails_conception` | Kantian | 准则是否无法被设想为普遍法则。 |
| `kantian.maxim_fails_will` | Kantian | 准则是否无法被意欲为普遍法则。 |
| `kantian.omission_fails_conception` | Kantian | 对不作为的同一项检验。 |
| `kantian.humanity_used_merely_as_means` | Kantian | 是否有人被仅仅当作手段。 |
| `kantian.humanity_end_adopted` | Kantian | 是否采纳了人性的必要目的。 |
| `kantian.motive` | Kantian | `DUTY`、`INCLINATION` 或 `SELF_INTEREST`。 |
| `rawlsian.equal_basic_liberties` | Rawlsian | 基本结构是否保障平等的基本自由。 |
| `rawlsian.fair_value_of_political_liberties` | Rawlsian | 平等的政治自由是否具有公平价值。 |
| `rawlsian.fair_equality_of_opportunity` | Rawlsian | 职位是否在公平的机会平等下开放。 |
| `rawlsian.least_advantaged_position` | Rawlsian | 最不利群体的基本善指数。 |
| `rawlsian.best_alternative_least_advantaged_position` | Rawlsian | 该群体在最佳可行替代方案中的指数。 |

运行 `morals requirements --engine NAME` 查看引擎声明的键与解释，运行 `morals schema` 查看完整的
draft-07 文档 schema。[项目参考]({{ '/zh/reference/' | relative_url }})列出了每个规范引擎和
前提。

## 纯 JSON 路径

如果你的案例来自另一个程序，请写 JSON，而不是在 Python 中构造它。下面这个完整程序用标准库写出
一份键控文档，通过公共案例文档加载器加载它，并用 Rawlsian 引擎评估它：

```python
{% include generated/examples/add_case_json.py.txt %}
```

运行它：

```sh
python3 docs/assets/examples/add_case_json.py
```

预期：

{% include generated/add-case-json-output.md %}

程序在当前工作目录写出 `my_case.json`，然后用 `load_case_document` 加载它。文档提供五个
Rawlsian 制度前提，所以报告是确定的。JSON 规则：

- 键控文档需要 `format`、`version`、`label`、`action` 和 `premises`。
- 前提是可选的。缺失的前提是未知；加载器绝不会用默认值填充它。
- 每个存在的前提恰好是 `value`、`constraint` 或 `inapplicable` 之一。
- 加载器拒绝所选画像未声明的前提键。案例不能嵌入定义或悄悄重新定义前提。
- 枚举名称区分大小写：`"FIDELITY"`、`"DUTY"`、`"MODERATE"`。
- 用 `morals new -o my_case.json` 获取模板，用 `morals schema` 获取 schema，用
  `morals requirements --engine NAME` 查看引擎读取的键。

### 旧版完整案例 JSON

旧的完整案例形状仍为兼容而接受。签入的 `full_case.json` 是一个示例：

```json
{% include generated/examples/full_case.json.txt %}
```

完整案例为每个经典前提提供值或默认值，因此无法表达未知前提。读取经典集合之外前提的修正后引擎
会在该前提上未确定。规范路径请使用上面的键控文档；当你需要旧形状时，运行
`python3 -m morals new --document-format complete -o old_style.json`。

## 把它加入软件包

`morals/cli/demo.py` 中的演示会明确加载两份捆绑的键控文档。要把你的案例加入软件包：

1. 把键控 JSON 文档放进 `morals/data/cases_v2/`。
2. 把它的名称加入 `morals/data/document_cases.py` 中的 `BUNDLED_DOCUMENT_CASES`。加载器会检查
   该目录清单，绝不会用目录通配符。
3. 用 `load_bundled_document_case("your_case")` 加载它，用 `MoralEngineRunner` 评估它，并构建
   一份评估报告。
4. 添加一个运行该案例并固定每个所选引擎状态与判断的测试。
5. 运行 `python3 -m scripts.generate_docs` 和 `python3 -m scripts.check`。

目录选择是有意为之。`suicide` 案例保持捆绑，用于回归，但不公开，也无法用 `--case` 或
`--document-case` 按名称加载。

## 检查清单

- [ ] 文档能够解析；如果你保存它，它能通过 `load_case_document` 重新加载。
- [ ] 每个改变的事实都出现在键控前提中，而不只是出现在 `action` 中。
- [ ] 缺失的前提保持缺失；你的论证不依赖隐藏的默认值。
- [ ] 每个所选引擎的状态和判断都由测试固定。
- [ ] 如果案例被捆绑，`BUNDLED_DOCUMENT_CASES` 和生成清单已更新。
- [ ] 讨论中注明了你运行的引擎修订或提交。

## 相关页面

- [编写你的第一个伦理案例]({{ '/zh/write-a-case/' | relative_url }})——初学者路径。
- [添加框架]({{ '/zh/guides/add-a-framework/' | relative_url }})——添加一个新引擎。
- [项目参考]({{ '/zh/reference/' | relative_url }})——每个前提、契约和规则。
- [集成引擎]({{ '/zh/guides/ai-guardrail/' | relative_url }})——在审计追踪中使用案例。
