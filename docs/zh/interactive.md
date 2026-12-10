---
layout: landing
lang: zh-CN
locale: zh_CN
title: "回答二十个问题"
description: "以交互方式编写案例：选择传统，回答由前提契约生成的通俗问题，修改答案，并保存键控案例与评估报告。"
permalink: /zh/guides/interactive/
---

# 回答二十个问题

你不需要会写 Python 或 JSON 才能创建案例。`morals new --interactive` 会根据所选传统自己的前提契约
生成通俗问题，在每次回答后重新评估案例，并保存与其他命令行命令相同的
`objective-morality-case` 文档。

这个流程叫 **二十问**，因为一套小型起始案例大约需要这么多问题。它不是上限：一个决定性的回答可能
提前结束某个传统的问题，而选择更多传统就会产生更多问题。问题来自契约，而不是另写一份手写问卷，
因此不会与引擎脱节。

## 安装

引擎与所有现有的非交互命令仍然没有运行时依赖。增强提示是一个可选额外项：

```sh
python3 -m pip install 'objective-morality[interactive]'
```

从代码检出目录安装相同的额外项：

```sh
python3 -m pip install -e ".[interactive]"
```

该额外项安装 [Questionary](https://github.com/tmbo/questionary) 及其终端支持库。如果缺少该额外项，
或者标准输入不是终端，命令会自动回退到编号菜单。`--plain` 强制使用回退界面。

## 开始一个案例

```sh
morals new --interactive
morals new --interactive -o my_case.json
```

第一条命令会在最后询问保存位置。第二条在提问开始前确定案例文件，因此中断时可以保存草稿，而不是
丢失答案。

流程依次询问：

1. **行动。** 用一两句通俗的话描述正在考虑的行为。
2. **案例名称。** 用作报告标签和默认文件名。
3. **一个或多个传统。** 可以是康德、功利主义、罗斯与关怀伦理的起始组合，也可以从全部二十八个
   传统中选择，或选择全部。
4. **前提问题。** 按类型从契约生成。

如果要在命令行选择传统而不是在菜单中：

```sh
morals new --interactive --engine kantian --engine rossian
```

## 问题是什么样子

增强界面会显示前提标题、简短说明、仍需要它的传统、可用取值以及前提的规范键。命名选项带有简短
说明：

```text
Question: Motive
----------------
The incentive on which the agent acts.

Kantian still needs this premise.
Premise: kantian.motive

? Which one applies?  (Use arrow keys)
   Duty
     Acting from respect for the moral law.
   Inclination
     Acting from sympathy, affection, or another feeling.
   Self-interest
     Acting from prudence or advantage.
   Not sure - choose the possible values
 » Skip for now - leave this premise unknown
   Mark as inapplicable - record a reason
   Explain this question
   ...
```

未回答的问题默认停在**跳过**，绝不会停在肯定答案或某个实质取值上。修改答案时，默认停在当前选项、
受限取值集合、不适用理由或映射上。选择 `Explain this question` 会显示该前提更完整的哲学含义与
可用取值。编号回退界面中也有相同的解释项。

## 可运行示例

下面是一个完整示例：它用脚本答案运行真实命令。`--plain` 使转录在没有终端时也可复现。第一个回答
已经为康德规则确立了一项完全义务的失败，因此不会再询问康德其余的问题：

```python
{% include generated/examples/interactive_session.py.txt %}
```

它的真实输出：

{% include generated/interactive-session-output.md %}

## 类型化控件

控件来自实际的前提契约：

| 前提类型 | 流程的行为 |
| --- | --- |
| 布尔 | 是 / 否，问题陈述显示在选项上方。 |
| 枚举 | 单选，并为每个成员显示简短说明。 |
| 整数 | 经过校验的整数；强制执行契约规定的取值域。 |
| 文本 | 自由文本回答。 |
| 枚举列表 | 带说明的多选。显式空列表是一个单独的选项。 |
| 整数列表 | 逐项添加、删除和清空。显式空列表是一个单独的选项。 |
| 映射 | 引导式键/值编辑器：选择键，选择或输入值，添加或删除条目。 |

在契约支持的情况下，流程也支持现有的受限与不适用评估形式：整数范围、可能的枚举值集合，以及
带有必填理由的不适用前提。

**空集合是一个答案；跳过的问题不是。** 如果你没有选择任何列表项，流程会问你的意思是“都不适用”
（记录空列表）还是“跳过”（保持前提未知）。映射也遵循同样的区分。未回答的前提绝不会被记录为
假、零或空集合。

## 自适应提问

每次回答后，流程都会通过正常运行器重新评估所选引擎：

- 已经确立判断的传统不会再被提问。决定性的部分判断会结束该引擎的问题，即使它的其他前提仍然未知。
- 多个仍未确定的引擎共享的前提只问一次。
- 当某个引擎的全部契约前提都具有自然的布尔或枚举取值域时，现有的有限极小极大获取分析会为该引擎
  提议下一个前提。这是辅助手段，不是对多引擎画像全局最优性的主张。
- 否则流程使用透明的确定性顺序：先共享前提，再布尔，再较小的枚举取值域，再更宽或开放的类型，
  最后按契约顺序。
- 被跳过的问题会排到后面。当只剩下跳过的问题时，流程会说明这一点，并提供评估、审查或重新回答
  某个跳过问题的选项。

流程显示你已经回答了多少前提，以及有多少所选传统已有判断。它不会假装事先知道总问题数；一个
决定性的回答可能提前结束某个引擎的问题，而一次修改可能重新打开它们。

**已确定不等于完整。** 当一个规则的声明前提都已回答，或者部分判断从充分子集确立了判断时，该
传统就是已确定的。这并不证明没有其他事实能改变判断，也不是对哲学最优性的主张。评估报告会把
部分判断、未确定、受限、不适用和非确定结果分开保留。

## 审查、修改与完成

每个问题都提供 **Back**，返回上一个问题并显示当前答案。完成菜单提供 **Review my answers**
（审查我的答案）、**Revise an answer**（修改答案），以及在有跳过问题时提供
**Answer a skipped question**（回答一个跳过的问题）。你也可以在任何问题处选择 **Finish now**
（立即完成）。

不完整的案例是合法结果。如果没有所选传统得出判断，报告仍会显示哪些前提尚未解决；如果部分传统
得出判断，报告会把已确定与未确定的传统分开。两者都不会被当作中立判断。

## 保存与恢复

在完成菜单选择 **Save the case and report**（保存案例与报告）会写入：

- 规范的键控案例文档，`morals run`、`validate`、`compare`、`sweep` 与 `batch` 可直接接受它；
- 可选的文本、Markdown 或 JSON 评估报告。

```sh
morals new --interactive -o my_case.json --report my_case.report.md
morals new --interactive -o my_case.json --report my_case.report.json --report-format json --detail verbose
```

保存的文档会在其声明画像中记录引擎选择，形式为 `interactive:<engine-id>,...`；恢复该文件会恢复
该选择：

```sh
morals new --interactive --resume my_case.json
```

现有文件受到保护。没有 `--force` 时，流程会在覆盖前询问，你可以选择其他路径或继续但不保存草稿。
新选择的路径会在保存时再次检查；中断只会写入已获批准的输出路径，会话开始后才出现的文件不会被
静默覆盖。案例文档允许部分前提，因此草稿可以恢复。打包的公开案例可以用 `--resume` 打开，但它
是只读的：流程绝不会写回捆绑文件，保存时会要求新路径。流程绝不会写入包内自带的案例目录。

## 与其他命令一起使用保存的案例

交互流程没有引入第二种案例格式，也没有第二个评估器：

```sh
morals validate my_case.json --engine kantian
morals run my_case.json --engine kantian --detail verbose
morals compare my_case.json my_case_revised.json --engine kantian
morals sweep my_case.json --premise kantian.maxim_fails_conception --values false,true
morals batch my_case.json
```

保存的案例保留规范的 premise 键、枚举标识符与值。本版本的提示与说明是英文字符串，并为未来的
本地化过程做好了结构准备；哲学标签与描述集中在一个可复用模块中。保存的案例则始终使用规范的
英文标识符。

## 限制

- 该流程是终端界面。它可以通过 SSH 使用，也有编号回退界面，但它不是图形应用。
- 问题的质量取决于声明的前提定义。它们不会从行动文本推断事实，也不会调用模型。
- 有限极小极大辅助只在某个引擎契约的全部前提都是布尔或枚举类型时适用。包含整数、文本、列表或
  映射的契约使用确定性顺序。
- 多选列表控件按枚举声明顺序记录每个所选值一次。如果案例需要重复条目或特定顺序，请编辑保存的
  JSON；文档会保留顺序与重复。
- 问题不是哲学证明。引擎报告的是已实现的解读、来源与限制；报告仍然是权威记录。
- 二十问不属于二十八个传统中的任何一个。选择更多传统会产生更多问题与更多分歧，而不是共识。

返回 [CLI 指南]({{ '/zh/guides/cli/' | relative_url }})了解一次性命令，查看
[参考页]({{ '/zh/reference/' | relative_url }})了解每个前提定义，或查看
[路线图]({{ '/zh/roadmap/' | relative_url }})了解后续工作。
