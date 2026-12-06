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
```

`morals schema` 打印由引擎自身的枚举和 dataclass 生成的 JSON Schema draft-07。`validate` 使用与 `run` 相同的规则，一次性报告所有问题，并拒绝未知字段。这比 Python 反序列化更严格，后者忽略未知键并在第一个错误处停止。

JSON 结果是一个带版本的文档：

```json
{
  "schema_version": "1",
  "case": {"name": "trolley_switch", "premises": {"action_description": "..."}},
  "engine": {"version": "0.3.0", "revision": "sha256 of the engine sources"},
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

## 退出码

| 代码 | 含义 |
| --- | --- |
| 0 | 成功，包括任何道德判断 |
| 1 | 运行时错误：文件无法读取、UTF-8 无效、JSON 无效或嵌套过深、案例无效、数值过大无法评估、重放不匹配、写入失败、输入/输出冲突 |
| 2 | 用法错误：输入缺失或冲突、未知标志 |

## 相关页面

- [项目参考]({{ '/zh/reference/' | relative_url }}#cli) — 每个命令、选项和契约。
- [编写你的第一个伦理案例]({{ '/zh/write-a-case/' | relative_url }}) — 用 Python 构建案例。
- [添加案例]({{ '/zh/guides/add-a-case/' | relative_url }}) — 纯 JSON 路径。
- [集成引擎]({{ '/zh/guides/ai-guardrail/' | relative_url }}) — 审计记录与重放。
