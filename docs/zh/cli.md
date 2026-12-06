---
layout: landing
lang: zh-CN
locale: zh_CN
title: "使用命令行"
description: "无需编写 Python，即可评估案例、验证输入并读取机器可读的结果。"
permalink: /zh/guides/cli/
---

# 使用命令行

`morals` 命令用与 Python 库相同的八个引擎一次运行一个案例。它面向三类读者：想不写代码就得到判断的哲学学生、想要稳定 JSON 结果的开发者，以及需要发现输入格式并自查工作的 AI 智能体。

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
| `morals run INPUT` | 评估一个案例。`INPUT` 是 JSON 文件、`-`（标准输入）或 `--case NAME`。 |
| `morals validate INPUT` | 仅验证输入，不进行评估。 |
| `morals new [--case NAME]` | 写出有效、可编辑的案例模板，或导出捆绑的公开案例。 |
| `morals compare INPUT INPUT` | 比较两个案例的前提和八个判断。 |
| `morals schema` | 打印案例输入的 JSON Schema。 |
| `morals replay FILE` | 重放并验证保存的审计记录。 |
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

比较报告的是观察到的差异，不是原因。当多个前提同时改变时，它不会把其中任何一个认定为某个判断改变的原因。

## 面向开发者

`run` 和 `validate` 需要恰好一个输入：JSON 文件、`-`（标准输入）或 `--case NAME`。缺少输入是用法错误（退出 2）；命令不会静默等待标准输入。

```sh
morals run case.json
cat case.json | morals run -
morals run --case trolley_switch --format json --output result.json
```

输出默认写入标准输出。`-o/--output FILE` 写入文件，并拒绝覆盖命令自身的输入。`run`、`replay`、`engines` 和 `cases` 的格式为 `text`（默认）、`json` 和 `markdown`；`validate` 支持 `text` 和 `json`。`run` 的 Markdown 报告包含有效前提、引擎版本和源代码修订、判断表以及任何一致性说明，因此报告本身即可复现。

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
  "engine": {"version": "0.4.0", "revision": "sha256 of the engine sources"},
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

在项目位于导入路径上，或执行 `pip install -e .` 之后运行它：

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

## 退出码

| 代码 | 含义 |
| --- | --- |
| 0 | 成功，包括任何道德判断 |
| 1 | 运行时错误：文件无法读取、UTF-8 无效、JSON 无效或嵌套过深、数值过大无法解析或评估、案例无效、重放不匹配、写入失败、未经 `--force` 拒绝覆盖文件、输入/输出冲突 |
| 2 | 用法错误：输入缺失或冲突、比较输入混合、未知标志 |

## 相关页面

- [项目参考]({{ '/zh/reference/' | relative_url }}#cli) — 每个命令、选项和契约。
- [编写你的第一个伦理案例]({{ '/zh/write-a-case/' | relative_url }}) — 用 Python 构建案例。
- [添加案例]({{ '/zh/guides/add-a-case/' | relative_url }}) — 纯 JSON 路径。
- [集成引擎]({{ '/zh/guides/ai-guardrail/' | relative_url }}) — 审计记录与重放。
