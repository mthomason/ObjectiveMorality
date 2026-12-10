---
layout: landing
lang: zh-CN
locale: zh_CN
title: "使用命令行"
description: "无需编写 Python，即可评估案例、验证输入并读取机器可读的结果。"
permalink: /zh/guides/cli/
---

> **版本提示（0.8.0）。** 本页是 0.7 文档的翻译，描述八个引擎。准备好的 0.8.0 使用 28 引擎规范画像
> 与按前提键的案例文档。在翻译更新之前，请查阅[对应的英文页面]({{ '/guides/cli/' | relative_url }})以获取 0.8.0 的权威说明。


# 使用命令行

`morals` 命令用与 Python 库相同的八个引擎一次运行一个案例。关于 0.6 的引导流程，请先阅读[从 0.6 版本开始]({{ '/zh/guides/getting-started/' | relative_url }})。它面向三类读者：想不写代码就得到判断的哲学学生、想要稳定 JSON 结果的开发者，以及需要发现输入格式并自查工作的 AI 智能体。

它是确定性的、离线的。它从不调用模型，而不利的判断是结果，不是错误。

## 运行它

从检出副本运行时，`python -m morals` 与已安装的 `morals` 脚本行为完全相同。不带参数时，命令打印帮助并以 0 退出。

```sh
morals --version
morals --help
```

命令如下：

| 命令 | 作用 |
| --- | --- |
| `morals demo` | 运行最初的九个演示案例（文本）。 |
| `morals run INPUT` | 评估一个完整案例或评估文档。`INPUT` 是 JSON 文件、`-`（标准输入）或 `--case NAME`。 |
| `morals analyze INPUT` | 报告有限确定、相关性、理由、获取、符号证明、画像确定与预算使用。 |
| `morals validate INPUT` | 验证一个完整案例或评估并报告就绪状态。 |
| `morals new [--case NAME]` | 写出有效、可编辑的案例模板，或导出捆绑的公开案例。 |
| `morals compare INPUT INPUT` | 比较两个案例的前提和所选判断。 |
| `morals sweep INPUT` | 在一个范围或一组值上改变一个标量前提。 |
| `morals batch [INPUT ...]` | 评估多个案例并报告描述性聚合。 |
| `morals schema` | 打印案例输入的 JSON Schema。 |
| `morals replay FILE [--allow-semantic-match]` | 重放审计记录；默认严格，可显式接受语义匹配。 |
| `morals engines` | 列出八个引擎及其判断值。 |
| `morals cases` | 列出公开的捆绑案例。 |

## 面向学生

先列出捆绑案例，并阅读每个案例的内容：

```sh
morals cases
```

选一个并评估它：

```sh
morals run --case trolley_switch
```

文本输出会显示前提、按善/恶/中性分组的八个判断、每个引擎的解释，以及任何跨引擎张力。最初的九案例演示仍然可用：

```sh
morals demo
```

`suicide` 案例属于演示和回归测试，但它从不出现在 `morals cases` 中，也无法用 `--case` 加载。

## 分析充分性

`morals analyze` 报告一个部分案例在显式有限域或经过审计的符号片段上确定了什么。它把有限扫描、
相关性、已确立理由、假设补全、获取、符号证明、画像确定与预算耗尽分开报告。它不是第九个判断，
也不是聚合的道德答案。

```sh
morals analyze partial.json --engine kantian --reason
morals analyze partial.json --engine rawlsian --preset research --reason
morals analyze partial.json --engine rawlsian --domain domain.json
morals analyze partial.json --engine rawlsian --prior prior.json --costs costs.json
morals analyze partial.json --engine rawlsian --require-determined -f json
morals analyze partial.json --engine kantian --budget evaluations=0
```

`INPUT` 是完整案例或评估文档、JSON 文件，或表示标准输入的 `-`。`--domain FILE` 提供显式有限声明；
`--preset research` 显式选择已标记的研究切片。二者互斥。`--prior` 与 `--costs` 必须同时提供，
且只能用于恰好一个已选引擎；期望成本没有默认模型。`--reason` 计算理由类别；`--foil VERDICT` 命名要排除的反衬判断（不是目标），添加排除反衬的子立方并蕴含理由，且要求一个引擎；`morals engines` 列出可用的判断值。`--budget NAME=VALUE` 为该调用覆盖某个资源池。

不支持、有条件、不完整、未知或反例结果都是有效分析并以 0 退出。软性预算停止写出诚实的部分报告
并以 0 退出；硬性停止写出保留的部分报告并以 1 退出。除非每个所选引擎都被有限扫描或合格的完整
符号证明无条件确定，`--require-determined` 以 1 退出；精确评估位于所声明有限域之外，或评估与
声明交集为空时，符号证明不合格。文档仍会写出。JSON 格式是带版本的充分性
文档（`"document": "sufficiency"`、`"schema_version": "1"`）。文本和 Markdown 用独立章节与范围
说明呈现相同证据。两者都以证据推导的结论开头，JSON 文档在 `strict_determination` 下记录严格确定。

完整演练见[分析一个案例]({{ '/zh/guides/analyze/' | relative_url }})，词汇见
[分析语义]({{ '/research/analysis-semantics/' | relative_url }})（英文）。

## 编写案例

`morals new` 写出一个完整、有效、可编辑的案例文档。不带选项时，它写出模型默认值，这只是一个起点，不是对真实行为的评估：

```sh
morals new
morals new -o my_case.json
morals new --case trolley_switch -o my_case.json
```

输出始终是 JSON。`--case NAME` 导出一个公开捆绑案例，方便你只修改一个前提。文件生成后，用常用命令验证和评估它：

```sh
morals validate my_case.json
morals run my_case.json
```

`new` 会保护你的工作。没有 `--force` 时，它拒绝替换已有文件（以独占方式创建文件，因此不存在先检查后写入的竞争），并且绝不覆盖随包发布的案例，即使在可编辑安装中也是如此。

## 比较两个案例

`morals compare` 评估两个案例并报告观察到的差异。它只接受以下两种形式之一。

```sh
morals compare original.json modified.json
morals compare --case trolley_switch --case trolley_fat_man
morals compare original.json modified.json -f markdown -o comparison.md
```

两个输入要么是两个文件路径（最多一个 `-` 表示标准输入），要么是两个 `--case` 名称。混合文件和捆绑名称是用法错误，因此左右两侧永远不会含糊。若要将捆绑案例与自己的文件比较，先用 `morals new --case NAME -o name.json` 导出它。默认标签是文件主名、`stdin` 或案例名称；`--label` 按顺序覆盖它们。

报告包含：

- 两个案例的有效前提，以及不同的前提的结构化列表，包括 `consequences.individual_impact.AGENT` 之类的嵌套字段。
- 全部八个判断的并排表格，每个都带有其 GOOD/BAD/NEUTRAL 核心值。
- 每个判断是否改变，以及（单独地）其核心分类是否改变。一个传统可以改变判断而保持相同的核心值（例如尼采式的 Master Good 变为 Slave Good，二者都是善）。
- 每个案例的跨引擎一致性说明，以及复现两次评估所需的引擎版本和源代码修订。

列表按有序序列和重数比较。Rossian 和 Nietzschean 规则会计数条目。当前的 Ethics of Care 实现还会按列表顺序累加浮点关系权重后再取整，因此重新排列相同条目可能改变其判断。这是算法的已知数值限制，而不是有意的哲学属性；比较会保留顺序，以便如实报告引擎看到的差异。本版本不改变该算法。

使用 `--engine` 时，两侧在同一已选画像下评估，JSON 的 `schema_version` 变为 `"2"`，并记录所选契约与每侧一致性范围。没有该选项时，版本 1 形状保持不变。

比较报告的是观察到的差异，不是原因。当多个前提同时改变时，它不会把其中任何一个认定为某个判断改变的原因。

## 扫描一个前提

`morals sweep` 保持除一个前提之外的所有前提不变，并在一个范围或一组值上评估案例。它报告每个判断、判断发生变化的位置，以及判断保持稳定的位置。

```sh
morals sweep --case trolley_switch --premise consequences.net_utility --from -20 --to 20 --step 1
morals sweep --case trolley_switch --premise cooperative_outcome.stable --values false,true
morals sweep --case trolley_switch --premise agent.agent_type --values STRANGER,FRIEND,FAMILY_MEMBER
```

`--premise` 是一个标量前提的点分路径。只有整数、布尔值和枚举可以被扫描；列表和字典前提会被拒绝，因为改变它们是组合实验。对于整数前提，用 `--from`、`--to` 和 `--step` 给出包含端点的范围，或用 `--values` 给出显式列表。布尔和枚举前提需要 `--values`。枚举值是成员名称的大写形式（如 `SHORT`，而不是 `short`）。离散值保留其顺序和重数：重复的值是一个独立的点，转变按点索引报告。

单次扫描默认上限为 500 次评估。`--max` 可将上限提高到 5000，且在运行任何评估之前检查上限。

报告将传统自身的判断与其 GOOD/BAD/NEUTRAL 核心值分开，这与 `compare` 完全一致。一次转变可以改变判断而保持核心值不变。报告还为每个引擎列出一个稳定段：判断未改变的连续测试值。

**请谨慎理解“稳定”。** 稳定性仅在测试值范围内被观察到。未测试的值可能产生不同的判断。这些是实现模型在受控前提下的行为，不是概率、置信区间，也不是哲学确定性的主张。

JSON 文档单独带版本（`schema_version` 为 `"1"`），记录基础案例、测试域、每个已评估点及其有效前提、转变、稳定段，以及引擎版本和源代码修订。使用 `--engine` 时使用 `schema_version` `"2"`，并添加已选画像与一个一致性范围；显式扫描的前提始终会被评估。

## 批量评估

`morals batch` 评估一组案例并报告描述性计数。

```sh
morals batch case1.json case2.json case3.json
morals batch cases/*.json --format json
morals batch --bundled --format markdown
morals batch --case trolley_switch --case trolley_fat_man
```

输入可以是位置文件（最多一个 `-` 表示标准输入）、一个或多个 `--case NAME` 公开案例，或 `--bundled`（全部公开案例）。`--bundled` 从不包含 `suicide`。报告保留输入顺序，每个案例都带有 `index` 和其 `source`，因此两个文件主名相同的输入仍然可以区分。

报告列出每个案例及其状态。无效或不可读的案例会连同其错误一起记录，而不会中止运行；只要有任何案例失败，命令就以 1 退出，但仍会把完整报告写入标准输出。输入失败与评估失败可以区分：通过验证但在评估期间数值失败的案例还会保留其有效前提，因此该失败可以复现和调查。聚合只覆盖已评估的案例：

- 每个传统自身判断标签的分布。
- 每个传统 GOOD、BAD 和 NEUTRAL 的分布。
- 有多少案例是一致的（八个核心值相同），有多少不一致。
- 对于每个案例，八个引擎如何按核心值分组，包括每一个并列的多数。报告不会选择赢家，也不会把某一组标为“一致”。

使用 `--engine` 时，JSON 的 `schema_version` 变为 `"2"`，每个案例嵌入 profile-result 文档。分布与一致性只使用所选引擎。单引擎画像设置 `single_engine: true`、`cross_tradition_agreement_applicable: false` 和 `agreement_scope: "not_applicable_single_engine"`，并报告个体判断与核心值分布，但不报告一致性统计。未确定的所选引擎会单独记录，绝不当作 `NEUTRAL`。无效案例被隔离，不影响其他结果。没有 `--engine` 时版本 1 形状保持不变。

一致是对这些案例的计数，不是正确性的度量，也不是统计频率。

## 重放审计记录

`morals replay FILE` 在记录的画像上重跑记录的前提，重新应用提供方的策略，并报告逐字段比较。默认严格匹配：判断、决策、画像、策略版本、包版本、引擎修订、引擎契约身份、修订元数据与前提契约版本都必须一致。

```sh
morals replay report_audit.json
morals replay report_audit.json --allow-semantic-match
```

`--allow-semantic-match` 接受判断、决策、画像与策略一致但包、修订或契约元数据漂移的记录，打印警告并以 0 退出。语义不匹配或无效/不支持的记录在两种模式下都失败。记录的自定义实现、未注册引擎或实现身份不匹配属于不支持，绝不用规范实现替代。示例中保留的真实 v0.5.0 记录可用于迁移检查：严格重放因其源代码修订不同而退出 1，显式选项则接受语义匹配并警告。

重放会严格验证记录的前提并要求完整的有效前提往返。语义匹配是可复现性，不是对记录的认证。

## 面向开发者

`run` 和 `validate` 需要恰好一个输入：JSON 文件、`-`（标准输入）或 `--case NAME`。缺少输入是用法错误（退出 2）；命令不会静默等待标准输入。

```sh
morals run case.json
cat case.json | morals run -
morals run --case trolley_switch --format json --output result.json
```

输出默认写入标准输出。`-o/--output FILE` 写入文件，并拒绝覆盖命令自身的输入。`run`、`analyze`、`replay`、`engines` 和 `cases` 的格式为 `text`（默认）、`json` 和 `markdown`；`validate` 支持 `text` 和 `json`。`run` 的 Markdown 报告包含有效前提、引擎版本和源代码修订、判断表以及任何一致性说明，因此报告本身即可复现。`analyze -f json` 是完整的带版本充分性文档；文本和 Markdown 是同一证据的确定性视图。

`--case NAME` 只接受捆绑的公开案例名称，从不打开文件系统路径；`load_bundled_case` 会以 `ValueError` 拒绝路径和穿越名称。

不利的判断仍以 0 退出。运行时问题以 1 退出。用法问题以 2 退出。使用 `--format json` 时，运行时错误以 `{"error": "..."}` 出现在标准错误，因此脚本可以解析它。

## 面向 AI 智能体

发现案例、读取模式、验证，然后运行：

```sh
morals cases --format json
morals schema
morals validate --case trolley_switch --format json
morals run --case trolley_switch --format json
morals new --case trolley_switch -o my_case.json
morals compare my_case.json my_case.json --format json
```

`morals schema` 打印由引擎自身的枚举和 dataclass 生成的 JSON Schema draft-07。`validate` 使用与 `run` 相同的规则，一次性报告所有问题，并拒绝未知字段。这比 Python 反序列化更严格，后者忽略未知键并在第一个错误处停止。

JSON 结果是一个带版本的文档：

```json
{
  "schema_version": "1",
  "case": {"name": "trolley_switch", "premises": {"action_description": "..."}},
  "engine": {"version": "0.7.0", "revision": "sha256 of the engine sources"},
  "verdicts": {"Kantian": {"value": "Permissible", "core": "GOOD", "quality": "..."}},
  "consistency": []
}
```

前提会按引擎收到的原样回显，并记录引擎版本和源代码修订，因此运行可以复现。`value`/`core`/`quality` 键与 `morals replay` 验证的审计记录一致。

## 在脚本中执行相同步骤

下面这个完整程序在子进程中运行 CLI 并读取结果：

```python
{% include generated/examples/cli_run.py.txt %}
```

安装包（`python3 -m pip install objective-morality`），或使用可编辑检出副本（`pip install -e .`），然后运行：

```sh
python3 cli_run.py
```

预期输出：

{% include generated/cli-run-output.md %}

下面这个程序编写一个案例并比较两次评估：

```python
{% include generated/examples/cli_compare.py.txt %}
```

以相同方式运行它：

```sh
python3 cli_compare.py
```

预期输出：

{% include generated/cli-compare-output.md %}

下面这个完整程序扫描一个前提：

```python
{% include generated/examples/cli_sweep.py.txt %}
```

以相同方式运行它：

```sh
python3 cli_sweep.py
```

预期输出：

{% include generated/cli-sweep-output.md %}

下面这个完整程序批量评估三个案例：

```python
{% include generated/examples/cli_batch.py.txt %}
```

以相同方式运行它：

```sh
python3 cli_batch.py
```

预期输出：

{% include generated/cli-batch-output.md %}

## 退出码

| 代码 | 含义 |
| --- | --- |
| 0 | 成功，包括任何道德判断与任何未确定判断；也包括带有不支持、有条件、不完整、未知或反例证据的有效分析，以及软性分析预算停止 |
| 1 | 运行时错误：文件无法读取、UTF-8 无效、JSON 无效或嵌套过深、数值过大无法解析或评估、案例、评估、域、先验或成本文档无效、不支持的文件家族或版本、未知引擎选择、重放不匹配、写入失败、未经 `--force` 拒绝覆盖文件、输入/输出冲突、无法构建的扫描、批次中至少一个案例失败或未确定、硬性分析预算停止，或未满足 `analyze --require-determined` |
| 2 | 用法错误：输入缺失或冲突、比较输入混合、空的 `--engine` 标记、无效的扫描域、超出评估上限、未知标志、冲突的分析输入、`--domain` 与 `--preset` 同时使用、先验/成本不匹配或用于多个引擎、多引擎反衬，或无效的 `--budget` 覆盖 |

## 相关页面

- [项目参考]({{ '/zh/reference/' | relative_url }}#cli) — 每个命令、选项和契约。
- [分析一个案例]({{ '/zh/guides/analyze/' | relative_url }}) — 充分性报告、显式域、获取模型、符号证明与资源耗尽。
- [编写你的第一个伦理案例]({{ '/zh/write-a-case/' | relative_url }}) — 用 Python 构建案例。
- [添加案例]({{ '/zh/guides/add-a-case/' | relative_url }}) — 纯 JSON 路径。
- [集成引擎]({{ '/zh/guides/ai-guardrail/' | relative_url }}) — 审计记录与重放。
