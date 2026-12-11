---
layout: landing
lang: zh-CN
locale: zh_CN
title: "编写你的第一个伦理案例"
description: "探索两个已解案例，改变一个前提，并解释为什么引擎的判断发生了变化。"
permalink: /zh/write-a-case/
---

# 编写你的第一个伦理案例

你答应替朋友值图书馆的班。一位同学请你帮忙复习，你没安排替班就离开去帮忙了。朋友的班没人值守，而同学得到了他们请求的帮助。你做错了吗？

两项义务朝着不同方向拉扯。**Beneficence（仁慈）**是帮助他人的义务。**Fidelity（守信）**是遵守承诺的义务。真正有趣的问题不是其中某项义务是否存在，而是它们应当如何权衡。先写下你的预测，然后看看引擎怎么说。

本指南使用规范的按前提键案例文档。案例只提供它评估过的前提。缺失的前提表示未知，而不是零、假或中性。

**不想编辑 JSON？** 你也可以通过回答问题来创建案例。安装可选额外项并运行
`morals new --interactive`；[二十问指南]({{ '/zh/guides/interactive/' | relative_url }})介绍整个
流程。结果与下面使用的键控文档相同，因此你可以先交互式开始，再编辑保存的文件。

## 探索两个已解案例

写下你的预测：在最初的故事里，Rossian（罗斯式）引擎应当说该行动是 **prima facie overridden**（初显义务被压倒）还是 **not overridden**（未被压倒）？然后揭晓引擎对原故事以及朋友解除你承诺的版本分别给出的判断。

<details>
<summary>揭晓引擎对两个版本的 Rossian 判断</summary>

| 案例 | Rossian 判断 | 含义 |
| --- | --- | --- |
| 最初的承诺 | Prima Facie Overridden（BAD） | 一项被列出的被违反义务压倒了被维护的义务 |
| 朋友解除承诺 | Not Overridden（GOOD） | 没有列出的被违反义务压倒被维护的义务 |

在这两份文档中，只有 Rossian 引擎是确定的，因为文档只提供了 Rossian 契约读取的义务和程度。其他引擎处于**未确定**状态，而不是保持不变，也不是中性：它们的前提没有被提供。未确定是一种有效状态。

</details>

### 改变了什么，为什么

1. **哪个事实变了。** 在原故事里，你在朋友解除承诺之前就离开了。在第二个版本里，朋友先解除了你的承诺。这是唯一改变的事实。

2. **你如何把它转化为前提。** Rossian 引擎不读取英文描述。它读取义务清单及其序数程度。在原案例中，前提包括：
   ```json
   "duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
   "duty_assessment.duties_violated": {"value": ["FIDELITY"]},
   "rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
   "rossian.violated_degrees": {"value": {"FIDELITY": "MODERATE"}}
   ```
   在已解除承诺的案例中，承诺被免除，因此被违反清单及其程度映射变为空：
   ```json
   "duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
   "duty_assessment.duties_violated": {"value": []},
   "rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
   "rossian.violated_degrees": {"value": {}}
   ```
   Beneficence 在两个案例中都被履行。改变的职责清单正是变化的事实进入模型的地方。

3. **为什么 Rossian 的判断变了。** 修正后的 Rossian 规则不分配基数权重，也不把两边相加。它应用序数偏序。Fidelity 是完全义务。在同等程度上，完全义务比 Beneficence 更重。在原案例中，唯一被违反的义务是 Fidelity，而每项被违反的倾向都高于每项被维护的倾向，所以判断是 **Prima Facie Overridden**。在解除承诺的案例中，没有任何义务被违反，所以判断是 **Not Overridden**。这些程度是软件作者做出的粗略建模选择；你可以在论文中质疑它们。

这就是完整的方法。一个事实发生变化，你说明它改变了哪个前提，然后引擎展示哪个模型的判断随之改变。

## 选择你的路径

你可以在此停下，把比较结果用于论文；也可以选择下面两条后续路径之一。

### 在你的电脑上运行这些案例

这条路径用 `morals` 命令把上面的两个案例作为 JSON 文档运行。

#### 你需要什么

- 一台装有 **Python 3.11 或更高版本**的电脑。打开终端并运行 `python3 --version`（macOS）或 `py --version`（Windows）来检查。如果两者都不可用，请从 [python.org](https://www.python.org/downloads/) 安装 Python。
- 一个文本编辑器。VS Code、纯文本模式的 TextEdit 和 Notepad 都可以。
- 一个终端。在 macOS 上，从 Spotlight 打开 **Terminal**。在 Windows 上，从开始菜单打开 **PowerShell**。

#### 获取软件包

安装已发布的包：

```sh
python3 -m pip install objective-morality
```

已发布的 0.9.0 版本包含本指南中的规范键控流程。如果你更愿意使用源代码检出副本，请克隆仓库并以可编辑模式安装：

```sh
git clone https://github.com/mthomason/ObjectiveMorality.git
cd ObjectiveMorality
python3 -m pip install -e ".[dev]"
```

#### 保存这两个案例

将下面内容保存为 `library_shift.json`：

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

将下面内容保存为 `library_shift_released.json`：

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

#### 运行这两个案例

```sh
python3 -m morals run library_shift.json --engine rossian --detail verbose
```

报告会包含 Rossian 行（在你的终端中可能会换行）：

```text
Rossian: Prima Facie Overridden - A listed violated duty outweighs the upheld duties ...
```

然后运行解除承诺的版本：

```sh
python3 -m morals run library_shift_released.json --engine rossian --detail verbose
```

判断行变为：

```text
Rossian: Not Overridden - No listed violated duty outweighs the upheld duties ...
```

演示是可选的：

```sh
python3 -m morals demo
```

它加载两份按前提键的电车文档，并通过 13 个选定传统为每份文档打印一份评估报告。仓库捆绑了 15 个完整案例；演示是聚焦的电车比较，不是完整清单。你不需要它来跟随本指南。

#### 阅读 JSON 报告

给任一命令加上 `--format json`：

```sh
python3 -m morals run library_shift.json --engine rossian --format json
```

JSON 文档是一份 `evaluation-report`。它记录案例标签、行动、每个提供的前提及其评估类型、所选画像、已确定的 Rossian 判断及其核心投影，以及引擎版本和源代码修订。核心投影是一种有损的比较便利，不是 Rossian 判断本身。

### 编写你自己的案例

把 `library_shift.json` 复制为 `my_first_case.json`，并在编辑器中打开它。文档包含五个部分：

- **`format` 和 `version`** 声明键控案例文档家族。
- **`label`** 在报告中命名案例。
- **`action`** 陈述故事。Rossian 引擎不读取它，但它会被记录并传递给各引擎。
- **`premises`** 把每个已评估的前提键映射到恰好一个条目：精确值、约束或不适用的理由。缺失的键表示未知。
- **Rossian 键**是两个义务清单和两个程度映射。程度是 `SLIGHT`、`MODERATE` 或 `SERIOUS`；每个列出的义务都需要一个程度。

#### 改变一个前提

对 `my_first_case.json` 做三处修改：

1. 改变行动文本，记录朋友解除了你的承诺。
2. 把 `"duty_assessment.duties_violated": {"value": ["FIDELITY"]}` 改为 `{"value": []}`，并把 `"rossian.violated_degrees": {"value": {"FIDELITY": "MODERATE"}}` 改为 `{"value": {}}`。
3. 把标签改为 `"my_released_shift"`，以便保留两份报告。

验证并运行你编辑的文件：

```sh
python3 -m morals validate my_first_case.json --engine rossian
python3 -m morals run my_first_case.json --engine rossian
```

上面给出的签入参考版本是 `library_shift.json` 和 `library_shift_released.json`；如果判断不是你预期的，请把你的文件与它们比较。

试着在另一份副本中只改变英文行动文本。**对于这个 Rossian 练习**，判断不会改变，因为 Rossian 引擎读取义务清单和程度，而不读取散文。这不是关于每个引擎的普遍规则：修正后的关怀伦理引擎读取关系类型以及为每个被关怀者记录的特定影响，所以改变那些前提可能改变它的判断。旧的 0.6 指南描述过描述文字中的关怀关键词；修正后的引擎不读取它们。请让练习聚焦于 Rossian；[完整参考]({{ '/zh/reference/' | relative_url }}#the-canonical-engine-profile)列出了每个引擎读取哪些前提。

两个措辞不同的用户问题仍然可以用同一份保存的案例来评估。如果智能体改写了行动文本，它就改变了引擎输入的一部分，即使 Rossian 判断不受影响。这就是要带进论文的教训：道德论证必须说明它正在改变哪个前提以及为什么。

#### 打开保存的 JSON

案例文件以另一个程序可以加载的形式包含你提供的相同前提。`morals/data/cases_v2/` 下捆绑的键控文档具有相同形状。[完整参考]({{ '/zh/reference/' | relative_url }}#the-case-document)解释每个字段，[添加案例]({{ '/zh/guides/add-a-case/' | relative_url }})展示纯 JSON 路径。

#### 把输出变成论证

一段有用的作业文字回答四个问题：

1. **我预测了什么？**
2. **我编码了哪个前提？**
3. **哪条规则解释了结果？**
4. **一位理性的读者可能质疑什么？**

在换班案例中，你可能同意解除承诺很重要，同时质疑在同等程度上 Fidelity 是否应当总是优先于 Beneficence。引用指定阅读材料来说明哲学家的立场。引用 Objective Morality 来说明你观察到的行为，并注明案例和你运行的 Git 提交。附上保存的输入，让别人可以重复这项比较。

#### 分享和重用

你的同学可以直接运行你的案例文件：

```sh
python3 -m morals run my_first_case.json --engine rossian
```

或者把它导出为 JSON 并在别处运行。案例文档是可移植的；它不包含机器特定的路径。要把案例加入包中，请遵循[添加案例]({{ '/zh/guides/add-a-case/' | relative_url }})或[添加框架]({{ '/zh/guides/add-a-framework/' | relative_url }})中的模式。

### 让引擎来问你

如果前提键和 JSON 妨碍了你，交互流程会把同样的评估作为问题来问。它是最快从故事得到可运行
案例的方式：

```sh
python3 -m pip install 'objective-morality[interactive]'
morals new --interactive --engine rossian -o my_first_case.json
```

回答你知道的内容，跳过其余部分，然后保存。之后打开 `my_first_case.json`，你会看到答案生成的
规范键和值。[二十问指南]({{ '/zh/guides/interactive/' | relative_url }})介绍控件与自适应行为。

## 故障排除

| 问题 | 检查什么 |
| --- | --- |
| `python3: command not found` | 安装 Python 3.11 或更高版本。在 Windows 上，尝试用 `py` 代替 `python3`。 |
| `ModuleNotFoundError: No module named 'morals'` | 安装包，或从检出副本运行，使 `morals` 包位于导入路径上。 |
| `No such file or directory` | 给包含空格的路径加引号。检查你是否在包含该 JSON 文件的文件夹中。 |
| `The case document is not valid` | 阅读所列字段。每个条目需要且只需要 `value`、`constraint` 或 `inapplicable` 之一。 |
| `Unknown premise key` | 所选画像没有声明该键。用 `morals requirements --engine rossian` 检查。 |
| 判断是 `INSUFFICIENT_INFORMATION` | 某个列出的义务在对应的程度映射中没有程度。请提供一个。 |
| 判断是 `JUDGMENT_REQUIRED` | 列出的义务相互冲突，偏序无法排列它们。引擎不会凭空发明权重。 |
| 引擎未确定 | 案例没有提供这些引擎读取的每个前提。这是有效结果，不是错误。 |
| 判断看起来相同 | 对于 Rossian 练习，检查你是否同时改变了被违反义务清单及其程度映射。 |

## 你应该能够解释什么

完成两个已解案例后，你能用自己的话解释**哪个事实变了**、**你因此选择改变哪个前提**，以及**为什么引擎返回了不同的判断**吗？如果你能做到，你就完成了这个练习。如果其中某一步还模糊，请重读上面的那一步；论文要求你辩护的正是这一部分。

这个问题也是本页的审查标准。来自新读者的实际反馈会单独收集，绝不会凭空编造。

## 接下来去哪里

- [完整项目参考]({{ '/zh/reference/' | relative_url }})——每个引擎、前提、状态、报告字段和 JSON 家族。
- [添加案例]({{ '/zh/guides/add-a-case/' | relative_url }})——一个最小案例、一个完整指定的案例和纯 JSON 路径。
- [添加框架]({{ '/zh/guides/add-a-framework/' | relative_url }})——实现并注册一个新引擎。
- [集成引擎]({{ '/zh/guides/ai-guardrail/' | relative_url }})——把引擎用作授权护栏，并保留可重放的审计记录。
- [探索案例]({{ '/zh/cases/' | relative_url }})——更多精选比较。
- [路线图]({{ '/zh/roadmap/' | relative_url }})——已完成和接下来要做的事。
