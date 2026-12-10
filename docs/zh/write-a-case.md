---
layout: landing
lang: zh-CN
locale: zh_CN
title: "编写你的第一个伦理案例"
description: "探索两个已解案例，改变一个前提，并解释为什么引擎的判断发生了变化。"
permalink: /zh/write-a-case/
---

> **版本提示（0.8.0）。** 本页是 0.7 文档的翻译，描述八个引擎。准备好的 0.8.0 使用 28 引擎规范画像
> 与按前提键的案例文档。在翻译更新之前，请查阅[对应的英文页面]({{ '/write-a-case/' | relative_url }})以获取 0.8.0 的权威说明。


# 编写你的第一个伦理案例

你答应替朋友值图书馆的班。一位同学请你帮忙复习，你没安排替班就离开去帮忙了。朋友的班没人值守，而同学得到了他们请求的帮助。你做错了吗？

两项义务朝着不同方向拉扯。**Beneficence（仁慈）**是帮助他人的义务。**Fidelity（守信）**是遵守承诺的义务。真正有趣的问题不是其中某项义务是否存在，而是它们应当如何权衡。先写下你的预测，然后看看引擎怎么说。

## 探索两个已解案例

写下你的预测：在最初的故事里，Rossian（罗斯式）模型应当说该行动是 **Permissible**（可允许）还是 **Impermissible**（不可允许）？然后揭晓引擎对原故事以及朋友解除你承诺的版本分别给出的判断。

<details>
<summary>揭晓引擎对两个版本的判断</summary>

{% include case-verdicts.html first="library_shift" label="最初的承诺" second="library_shift_released" other="朋友解除你的承诺" caption="同一个故事，只改变一个事实" model_label="模型" inspect_label="在 GitHub 上查看前提" %}

</details>

第一列是原故事。第二列是同一个故事，只改变了一个事实：朋友解除了你的承诺。只有一个模型改变了判断。其余模型保持不变，因为这个练习只为义务论证提供了前提；其他模型使用各自的默认值。

### 改变了什么，为什么

1. **哪个事实变了。** 在原故事里，你在朋友解除承诺之前就离开了。在第二个版本里，朋友先解除了你的承诺。这是唯一改变的事实。

2. **你如何把它转化为前提。** Rossian 模型不读取英文描述。它读取 `MoralContext.duty_assessment`（义务评估）。在原案例中，前提是：
   ```python
   duties_upheld = [DutyType.BENEFICENCE]
   duties_violated = [DutyType.FIDELITY]
   ```
   在已解除承诺的案例中，承诺被免除，因此前提变为：
   ```python
   duties_upheld = [DutyType.BENEFICENCE]
   duties_violated = []
   ```
   Beneficence 在两个案例中都被履行。改变的职责清单正是变化的事实进入模型的地方。

3. **为什么 Rossian 的判断变了。** 在默认的中等时间跨度下，Beneficence 的权重是 6，Fidelity 的权重是 9。由于行动者是朋友，Fidelity 再增加 3，达到 12。在原案例中，被违反的义务权重为 12，对上履行的 6。差值为 6，超过本案例 4 的不确定性余量，因此模型返回 **Impermissible**（不可允许）。在解除承诺的案例中，没有任何义务被违反：履行的 6 对上违反的 0，不确定性余量为 3。模型返回 **Permissible**（可允许）。这些权重是软件作者的取值选择；你可以在论文中质疑它们。

这就是完整的方法。一个事实发生变化，你说明它改变了哪个前提，然后引擎展示哪个模型的判断随之改变。

## 选择你的路径

你可以在此停下，把比较结果用于论文；也可以选择下面两条后续路径之一。

### 在你的电脑上运行这些案例

这条路径把上面的两个案例作为 Python 程序运行，并把它们的输入保存为 JSON。

#### 你需要什么

- 一台装有 **Python 3.11 或更高版本**的电脑。打开终端并运行 `python3 --version`（macOS）或 `py --version`（Windows）来检查。如果两者都不可用，请从 [python.org](https://www.python.org/downloads/) 安装 Python。
- 一个文本编辑器。VS Code、纯文本模式的 TextEdit 和 Notepad 都可以。
- 一个终端。在 macOS 上，从 Spotlight 打开 **Terminal**。在 Windows 上，从开始菜单打开 **PowerShell**。

#### 获取软件包

安装已发布的包：

```sh
python3 -m pip install objective-morality
```

然后从仓库下载 `docs/assets/examples/study_case.py` 和 `docs/assets/examples/released_shift.py`（或从克隆副本复制），放到任意可运行文件夹中。脚本会导入已安装的 `morals` 包。

如果你更希望使用完整检出副本而不安装，请[下载项目 ZIP](https://github.com/mthomason/ObjectiveMorality/archive/refs/heads/main.zip) 或运行 `git clone https://github.com/mthomason/ObjectiveMorality.git`。在这种情况下，请把示例脚本放在 `morals` 文件夹旁边，以便导入正常工作。

#### 运行这两个案例

把 `docs/assets/examples/study_case.py` 和 `docs/assets/examples/released_shift.py` 复制到你将运行程序的文件夹中。如果已安装包，脚本可以在任意位置运行；如果使用未安装的检出副本，请把它们放在 `morals` 文件夹旁边。完整的原始程序如下：

```python
{% include generated/examples/study_case.py.txt %}
```

在项目文件夹中运行它：

```sh
python3 study_case.py
```

在 Windows 上，使用 `py study_case.py`。预期输出：

{% include generated/study-case-output.md %}

现在运行解除承诺的版本：

```sh
python3 released_shift.py
```

预期输出：

{% include generated/released-shift-output.md %}

完整的九案例演示是可选的：

```sh
python3 -m morals demo
```

它会运行九个选定的案例，打印各项判断、善/恶/中性分组以及一致性报告。仓库捆绑了 15 个案例；演示只是其中一部分，并不是完整清单。你不需要它来跟随本指南。

### 编写你自己的案例

把 `study_case.py` 复制为 `my_first_case.py`，并在编辑器中打开它。程序包含五个部分：

- **导入部分**引入上下文类型、运行器和 JSON 管理器。
- **`MoralContext`** 保存故事和前提。`action_description` 主要供人阅读，但关怀伦理模型（Ethics of Care）也会读取与关怀相关的词，例如 help、protect 和 support。
- **`Agent`** 记录行动者是谁以及他们之间的关系。`AgentType.FRIEND` 为 Rossian 模型提供友谊修正项。
- **`DutyAssessment`** 列出被履行和被违反的义务。变化的事实正是从这里进入。
- **`MoralEngineRunner`** 运行全部八个模型。`results` 是一个字典；`value_str` 是标签，`core` 把它归入 GOOD、BAD 或 NEUTRAL。
- **`MoralContextManager`** 把输入保存为 JSON，以便其他人复现该案例。

#### 改变一个前提

对 `my_first_case.py` 做三处修改：

1. 修改描述，记录朋友解除了你的承诺。
2. 把 `duties_violated=[DutyType.FIDELITY]` 改为 `duties_violated=[]`。
3. 把保存名称改为 `"my_released_shift"`，以便保留两个 JSON 文件。

运行你修改后的文件：

```sh
python3 my_first_case.py
```

预期输出：

{% include generated/released-shift-output.md %}

已纳入仓库的参考版本是 `released_shift.py`。它就是完成上述三处修改后的同一个程序；如果你想把你的文件与它比较，可以运行 `python3 released_shift.py`。

```python
{% include generated/examples/released_shift.py.txt %}
```

试着在另一个副本中只修改英文描述。**对于这个 Rossian 练习**，判断不会改变，因为 Rossian 模型读取的是 `duty_assessment`，而不是叙述文字。这不是普遍规律：关怀伦理模型会从 `action_description` 中读取与关怀相关的词，例如 help、protect 和 support，因此改写描述可能改变该模型的判断。请把练习集中在 Ross 上；[完整参考]({{ '/zh/reference/' | relative_url }}#the-data-model)列出了哪些模型读取哪些字段。

两个措辞不同的用户问题仍然可以用同一个保存的案例来评估。如果智能体改写了案例描述，它就改变了引擎输入的一部分。这正是应当带入论文的教训：道德论证必须说明它改变的是哪个前提，以及为什么。

#### 打开保存的 JSON

程序会保存 `moral_data/my_library_shift.json`（或 `my_released_shift.json`）。文件包含你提供的相同前提，其形式可以被另一个程序加载。仓库中的 [library_shift.json](https://github.com/mthomason/ObjectiveMorality/blob/main/morals/data/cases/library_shift.json) 具有相同的结构。[完整参考]({{ '/zh/reference/' | relative_url }})解释了每个字段，[添加案例]({{ '/zh/guides/add-a-case/' | relative_url }})则展示了完整的纯 JSON 路径。

#### 把输出转化为论证

一段有用的作业文字回答四个问题：

1. **我预测了什么？**
2. **我编码了哪个前提？**
3. **哪条规则解释了结果？**
4. **一位理性的读者可能质疑什么？**

在替班案例中，你可能同意解除承诺会改变事情，同时质疑赋予友谊的额外权重。引用你的指定阅读材料来说明哲学家的立场。引用 Objective Morality 来说明你观察到的行为，并注明你运行的案例和 Git 提交。附上保存的输入，以便其他人重复这项比较。

#### 分享和复用

你的同学可以把保存的文件放进自己的 `moral_data` 文件夹，并在 README 旁运行下面这个完整脚本：

```python
from morals import MoralContextManager, MoralEngineRunner

manager = MoralContextManager()
case = manager.load_context("my_library_shift")
runner = MoralEngineRunner()
results = runner.run_engines("library_shift", case)
runner.display_results("library_shift", case, results)
```

要把案例放进应用本身，请遵循[添加案例]({{ '/zh/guides/add-a-case/' | relative_url }})或[添加框架]({{ '/zh/guides/add-a-framework/' | relative_url }})中的模式。

## 故障排除

| 问题 | 应检查什么 |
| --- | --- |
| `python3: command not found` | 安装 Python 3.11 或更高版本。在 Windows 上，尝试用 `py` 代替 `python3`。 |
| `ModuleNotFoundError: No module named 'morals'` | 脚本必须与 `morals` 文件夹位于同一层。请从项目文件夹运行命令。 |
| `No such file or directory` | 给包含空格的路径加上引号。用 `ls`（macOS）或 `dir`（Windows）确认你在项目文件夹中。 |
| `IndentationError` 或 `TabError` | Python 对缩进敏感。请一致地使用制表符；不要混用制表符和空格。 |
| 某个 JSON 文件出现 `FileNotFoundError` | 请从项目文件夹运行。管理器会在脚本旁边创建 `moral_data`，因此路径取决于你在哪里运行。 |
| JSON 案例无法加载 | 除 `individual_impact` 外，每个键都是必需的；枚举名称区分大小写。 |
| 各项判断看起来完全相同 | 对于 Rossian 练习，请检查你是否修改了 `duties_violated`，而不只是修改了英文描述。 |

## 你应该能够解释什么

完成两个已解案例后，你能用自己的话解释**哪个事实改变了**、**你因此选择改变哪个前提**，以及**为什么引擎返回了不同的判断**吗？如果你能做到，你就完成了这个练习。如果其中某一步还不清楚，请重新阅读上面的对应步骤；论文要求你为之辩护的正是这一部分。

这个问题也是本页的审查标准。来自新读者的实际反馈会单独收集，绝不会凭空编造。

## 接下来去哪里

- [完整项目参考]({{ '/zh/reference/' | relative_url }})——每个类、字段、枚举、引擎规则和 JSON 字段。
- [添加案例]({{ '/zh/guides/add-a-case/' | relative_url }})——最小案例、完整案例和纯 JSON 路径。
- [添加框架]({{ '/zh/guides/add-a-framework/' | relative_url }})——实现并注册一个新引擎。
- [集成引擎]({{ '/zh/guides/ai-guardrail/' | relative_url }})——把引擎用作授权护栏，并保留可重放的审计记录。
- [探索案例]({{ '/zh/cases/' | relative_url }})——更多精选比较。
- [路线图]({{ '/zh/roadmap/' | relative_url }})——已完成的工作和下一步。
