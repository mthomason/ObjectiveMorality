# Objective Morality（客观道德）

[English](../README.md) · **简体中文** · [Español](README.es.md)

[![MIT 许可证](https://img.shields.io/badge/license-MIT-blue.svg)](../LICENSE)
[![PyPI](https://img.shields.io/pypi/v/objective-morality.svg)](https://pypi.org/project/objective-morality/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](../pyproject.toml)
[![无运行时依赖](https://img.shields.io/badge/dependencies-none-brightgreen.svg)](../pyproject.toml)
[![文档构建](https://github.com/mthomason/ObjectiveMorality/actions/workflows/docs-build.yml/badge.svg)](https://github.com/mthomason/ObjectiveMorality/actions/workflows/docs-build.yml)
[![测试](https://github.com/mthomason/ObjectiveMorality/actions/workflows/tests.yml/badge.svg)](https://github.com/mthomason/ObjectiveMorality/actions/workflows/tests.yml)
[![文档](https://img.shields.io/badge/docs-om.everydayapps.com-0aa0d5.svg)](https://om.everydayapps.com/zh/)
[![欢迎提交 PR](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/mthomason/ObjectiveMorality/issues)

如果有人问你，你的 AI 助手为什么给出了一条影响重大的建议，你能说明它应用了哪些原则吗？如果用户换一种方式提问，它还会应用同样的原则吗？

Objective Morality（客观道德）是一个 Python 伦理引擎，应用可以在助手回答或行动之前调用它。调用方提供拟议的行动以及它认为真实的前提。八种伦理推理模型会评估该案例。提供方可以把输入和判断与自己的决定保存在一起，这样审查答复的人就能复现这项比较，并质疑某个具体假设。

**[试用 0.6 流程](https://om.everydayapps.com/zh/guides/getting-started/)** · **[编写一个伦理案例](https://om.everydayapps.com/zh/write-a-case/)** · **[集成引擎](https://om.everydayapps.com/zh/guides/ai-guardrail/)**

另见：[案例](https://om.everydayapps.com/zh/cases/) · [完整参考](https://om.everydayapps.com/zh/reference/) · [路线图](https://om.everydayapps.com/zh/roadmap/) · [参与贡献](https://om.everydayapps.com/zh/contributing/)

## 目录

- [你会拉动拉杆吗？你会推下那个人吗？](#trolley)
- [安装](#install)
- [两分钟上手](#two-minutes)
- [编写一个伦理案例](#make-a-case)
- [集成引擎](#integrate)
- [框架参考](#framework-reference)
- [深入了解](#go-deeper)
- [作者身份](#authorship)
- [许可证](#license)

<a id="trolley"></a>
## 你会拉动拉杆吗？你会推下那个人吗？

一辆失控的电车正朝五个人驶去。拉动拉杆会把它引到一条会撞死一个人的轨道上。在第二个情景中，唯一能阻止它的办法是把一个人从天桥上推下去。两种情况下都是五个人活下来、一个人死亡。以下是引擎对仓库自带的[拉杆案例](../morals/data/cases/trolley_switch.json)和[天桥案例](../morals/data/cases/trolley_fat_man.json)的评估。

<!-- BEGIN GENERATED: trolley -->
| 模型 | 拉动拉杆 | 推下那个人 |
| --- | --- | --- |
| Kantian | Permissible | Impermissible |
| Utilitarian | Permissible | Permissible |
| Aristotelian | Virtuous | Continent |
| Contractualist | Permissible | Impermissible |
| Rossian | Permissible | Impermissible |
| Nietzschean | Slave Good | Slave Bad |
| Ethics of Care | Neutral | Uncaring |
| Rawlsian | Just | Unjust |
<!-- END GENERATED: trolley -->

功利主义的判断成立，是因为两个情景都赋予相同的正向净收益。康德的判断发生变化，是因为情景作者认为改变电车方向能通过普遍化检验，而把那个人推下去则不能。质疑这一判断的读者可以改变前提并重新运行案例。这个项目的名称本身就是一个问题。**不同的伦理传统在哪里趋同，哪些假设解释了它们的分歧？**

<a id="install"></a>
## 安装

Objective Morality 0.7.0 是当前已发布版本，于 2026-12-09 发布到 [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.7.0)、[TestPyPI](https://test.pypi.org/project/objective-morality/0.7.0/) 和 [PyPI](https://pypi.org/project/objective-morality/0.7.0/)。它要求 Python 3.11 或更高版本，且没有运行时依赖。0.6.0 与 0.5.0 工件仍可获取；0.5.0 保留其历史 Python 3.9 兼容性。

```sh
python3 -m pip install objective-morality
```

这会安装 `morals` 控制台脚本和 `morals` Python 包，其中包括 15 个捆绑案例。`python3 -m morals` 的行为完全相同。

想要修改引擎的贡献者应克隆仓库并以可编辑模式安装；参见[参与贡献](https://om.everydayapps.com/zh/contributing/)。

<a id="two-minutes"></a>
## 两分钟上手

安装包后，使用 Python 3.11 或更高版本运行演示：

```sh
python3 -m morals demo
```

该演示运行九个选定的案例，打印前提、各框架的判断、它们更宽泛的善/恶/中性分组，以及引擎之间选定张力的报告。包捆绑了 15 个案例；另外六个用于测试和精选画廊。完整演示是可选的；下面更短的路径只制作一个案例。评估、选择、requirements、已选适配器与充分性命令属于 0.7.0；请使用[入门指南](https://om.everydayapps.com/zh/guides/getting-started/)。从克隆副本运行 `python3 -m morals demo` 也无需安装；[参与贡献](https://om.everydayapps.com/zh/contributing/)介绍了可编辑环境设置。

同一个 `morals` 命令可以评估单个案例，并提供机器可读接口。运行 `python3 -m morals --help` 查看命令列表，或试用：

```sh
python3 -m morals cases
python3 -m morals new --case trolley_switch -o my_case.json
python3 -m morals run --case trolley_switch
python3 -m morals compare --case trolley_switch --case trolley_fat_man
python3 -m morals sweep --case trolley_switch --premise consequences.net_utility --from -20 --to 20 --step 1
python3 -m morals batch --bundled
python3 -m morals schema
```

`morals new` 写出一个有效、可编辑的起点：模型默认值，或捆绑公开案例的副本。`morals compare` 评估两个案例，报告哪些前提不同、哪些判断发生了变化，以及它们的善/恶/中性分类是否也改变了。`morals sweep` 在一个测试域内改变一个标量前提，报告判断在哪些值发生变化、在哪些值保持稳定；`morals batch` 评估多个案例，报告描述性的分布与一致计数。不利的道德判断是结果，不是错误：无论引擎说行为是允许还是不允许，`run` 都退出 0。[CLI 指南](https://om.everydayapps.com/zh/guides/cli/)涵盖案例编写、比较、敏感性分析、批量评估、JSON 输出、输入模式和退出码。

0.7.0 发布增加独立的充分性报告。安装已发布的包后：

```sh
python3 -m morals analyze partial.json --engine kantian --reason
python3 -m morals analyze partial.json --engine rawlsian --require-determined --format json
```

Python API 是 `analyze_sufficiency`；JSON 文档属于带版本的 `sufficiency` 家族。它报告有限扫描、相关性、已确立理由与假设理由、获取、符号证明、画像确定与预算耗尽，不产生共识或聚合判断。不支持、不完整、未知与失败的结果都不是判断。[分析指南](https://om.everydayapps.com/zh/guides/analyze/)与[分析语义](https://om.everydayapps.com/research/analysis-semantics/)属于稳定文档；另见[0.7.0 验收与发布记录](https://om.everydayapps.com/design/0.7-acceptance/)。开发文档仍位于 `/dev/`。

<a id="make-a-case"></a>
## 编写一个伦理案例

你答应替朋友值图书馆的班。一位同学请你帮忙复习，你没安排替班就离开去帮忙了。你的 Beneficence（仁慈）与 Fidelity（守信）朝着不同方向拉扯。把下面的完整程序保存为项目根目录中 `README.md` 旁边的 `study_case.py`，然后运行它。

<!-- BEGIN GENERATED: first-case-code -->
```python
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run the original library-shift case and save its premises as JSON.

Run this after installing the package (``python3 -m pip install
objective-morality``), or from a checkout where the ``morals`` package is on
the import path.
"""

from pathlib import Path

from morals import (
	Agent,
	AgentType,
	DutyAssessment,
	DutyType,
	MoralContext,
	MoralContextManager,
	MoralEngineRunner,
)

ROOT = Path(__file__).resolve().parent


def build_case() -> MoralContext:
	"""Describe the original promise and the two competing duties."""
	return MoralContext(
		action_description=(
			"I promised to cover a friend's library shift. "
			"I left to help a classmate study, without arranging cover."
		),
		agent=Agent(agent_type=AgentType.FRIEND),
		duty_assessment=DutyAssessment(
			duties_upheld=[DutyType.BENEFICENCE],
			duties_violated=[DutyType.FIDELITY],
		),
	)


def main() -> None:
	"""Run the case, print the Rossian verdict, and save the inputs."""
	case = build_case()
	runner = MoralEngineRunner()
	results = runner.run_engines("library_shift", case)
	print("Rossian:", results["Rossian"]["value_str"])
	print("Comparison group:", results["Rossian"]["core"].name)

	manager = MoralContextManager(ROOT / "moral_data")
	saved = manager.save_context(case, "my_library_shift")
	print("Saved:", Path(saved).relative_to(ROOT))


if __name__ == "__main__":
	main()
```
<!-- END GENERATED: first-case-code -->

```sh
python3 study_case.py
```

预期输出以下三行：

<!-- BEGIN GENERATED: first-case-output -->
```text
Rossian: Impermissible
Comparison group: BAD
Saved: moral_data/my_library_shift.json
```
<!-- END GENERATED: first-case-output -->

**为什么是 Impermissible（不可允许）？** 在默认的中等时间跨度下，本实现给 Beneficence 的权重是 6，给 Fidelity 的权重是 9。作为朋友行动会为 Fidelity 增加 3。被违反的义务权重为 12，对上履行的 6，差值大于该模型在本案例中的不确定性余量。这些权重是软件作者的取值选择，你可以在论文中质疑它们。

改变一个前提——让朋友解除你的承诺——Rossian 的判断就会变为 **Permissible（可允许）**，归入 **GOOD（善）**。完整的[初学者指南](https://om.everydayapps.com/zh/write-a-case/)从两个仅需浏览器的已解案例开始，然后讲解类型化 Python 路径、保存的 JSON 和常见错误。要添加你自己的案例，请参阅[添加案例](https://om.everydayapps.com/zh/guides/add-a-case/)。

**这里的可复现性意味着什么。** 两个措辞不同的用户问题可以用同一个保存的案例来评估。如果智能体改写了案例描述，它就改变了引擎输入的一部分：关怀伦理模型（Ethics of Care）会读取与关怀相关的词，例如 help、protect 和 support。承诺的范围更窄：相同的完整输入、引擎配置和引擎修订版本会产生相同的判断。

<a id="integrate"></a>
## 集成引擎

一个应用即将发送一份保密的客户报告。发送之前，它会对照权威访问列表验证收件人：

- **已验证、获授权的收件人** → 可以发送。
- **已知未获授权的收件人** → 阻止发送。
- **未知收件人** → 由人工审查。

引擎判断的是结构化前提（关怀伦理模型还会读取描述中与关怀相关的词）。对于获授权的案例，契约论模型（Contractualist）给出 *Permissible*（可允许），尼采模型（Nietzschean）给出 *Slave Good*。当输入记录发错地址的报告存在信任破坏时，这两项判断会变为 *Impermissible*（不可允许）和 *Slave Bad*。引擎不知道谁在访问列表中；该事实由应用提供。示例使用一个小型本地访问列表和内存中的发件箱：应用查找收件人，选择它能够确立的前提，运行引擎，应用提供方的策略，并且只在决定允许发送时才追加报告。

保存的审计记录会保留前提、授权证据、每一项判断、引擎版本和确切源代码修订版本、策略版本、请求 ID、调用方提供的时间戳，以及带有理由的决定。重放记录时会比较判断、策略决定、包版本、引擎源代码修订版本和策略版本。这是一项可复现性检查，并不证明记录从未被编辑：改变一个前提可能得到相同的判断。

完整演练见[集成引擎](https://om.everydayapps.com/zh/guides/ai-guardrail/)。安装包（`python3 -m pip install objective-morality`）并运行示例：

```sh
cp docs/assets/examples/guardrail.py ./guardrail.py   # 从克隆副本复制
python3 guardrail.py
morals replay report_audit.json
```

复制步骤需要克隆副本；也可以从仓库下载示例。安装包后，脚本可以从任意文件夹导入 `morals`。`morals replay` 是 `python3 -m scripts.replay_audit` 的已安装等价命令。脚本会在当前文件夹写出 `report_audit.json`；捆绑案例从包中加载，因此不需要 `moral_data` 文件夹。

<a id="framework-reference"></a>
## 框架参考

这些是哲学传统的明确模型。[完整参考](https://om.everydayapps.com/zh/reference/)解释了每条规则、输入、枚举和 JSON 字段。

| 框架 | 模型探讨的问题 | 判断词汇 |
| --- | --- | --- |
| Kantian（康德式） | 每个人都能无矛盾地按照这条原则行动吗？ | Permissible（可允许）、Impermissible（不可允许） |
| Utilitarian（功利主义） | 在给定的时间跨度内，对福祉的净影响是什么？ | Permissible（可允许）、Impermissible（不可允许）、Neutral（中性） |
| Aristotelian（亚里士多德式） | 该行动和行动者的倾向说明了他们怎样的品格？ | Virtuous（有德）、Continent（自制）、Incontinent（不节制）、Vicious（恶） |
| Contractualist（契约主义） | 该行动如何影响合作与社会信任？ | Permissible（可允许）、Impermissible（不可允许） |
| Rossian（罗斯式） | 该行动履行了哪些义务，违反了哪些义务？ | Permissible（可允许）、Impermissible（不可允许）、Conflicting（冲突） |
| Nietzschean（尼采式） | 该行动如何表达权力、德性或怨恨？ | Master Good（主人之善）、Master Bad（主人之恶）、Slave Good（奴隶之善）、Slave Bad（奴隶之恶） |
| Ethics of Care（关怀伦理） | 该行动支持或破坏了谁的需要和关系？ | Caring（关怀）、Uncaring（不关怀）、Neutral（中性） |
| Rawlsian（罗尔斯式） | 该行动是否破坏正义？本实现以社会信任下降作为代理指标。 | Just（正义）、Unjust（不正义）、Neutral（中性） |

比较这些判断，可以让学生追问独立传统在哪里趋同、它们的理由又在哪里分歧。在智能体评估或训练中，措辞不同的用户问题可以用同一个保存的案例来评估；如果智能体改写了案例描述，它就改变了输入的一部分。

<a id="go-deeper"></a>
## 深入了解

- [开始 0.6 流程](https://om.everydayapps.com/zh/guides/getting-started/)——评估、引擎选择、已选适配器与历史审计重放。
- [完整项目参考](https://om.everydayapps.com/zh/reference/)——每个文件、类、字段、枚举、引擎规则、JSON 字段、脚本和限制。
- [添加案例](https://om.everydayapps.com/zh/guides/add-a-case/)——一个最小示例、一个完整示例和纯 JSON 路径。
- [添加框架](https://om.everydayapps.com/zh/guides/add-a-framework/)——实现并注册一个新引擎。
- [探索案例](https://om.everydayapps.com/zh/cases/)——带有可检查前提的精选比较。
- [路线图](https://om.everydayapps.com/zh/roadmap/)——已完成的工作、下一步，以及本项目不会做的事。
- [PyPI 包](https://pypi.org/project/objective-morality/)——安装已发布的包并查看其元数据。
- [变更日志](https://github.com/mthomason/ObjectiveMorality/blob/main/CHANGELOG.md)——0.7.0 发布记录及更早版本。
- [参与贡献](https://om.everydayapps.com/zh/contributing/)——环境设置、标准和如何添加案例或引擎。

<a id="authorship"></a>
## 作者身份

引擎和原始文档是由 [Michael Thomason](https://github.com/mthomason) **用爱手工编写**的。最近的更新由 AI 编码智能体在他审核下开发。道德判断、案例选择和发布决定仍然由人做出。

<a id="license"></a>
## 许可证

当前和未来版本采用 [MIT 许可证](../LICENSE)。早期修订版本（截至提交 `26b824a`）在 Unlicense 下奉献给公有领域，并继续按那些条款提供；该奉献未被撤销。历史 Unlicense 文本保存在 Git 的 [提交 26b824a](https://github.com/mthomason/ObjectiveMorality/blob/26b824a42cd8cf14f9b54a8595b701c71b0263f0/LICENSE) 中。MIT 声明将 Michael Thomason 列为版权持有人。[许可证页面](https://om.everydayapps.com/zh/license/)用通俗语言解释了这段历史。

欢迎提交问题和拉取请求。
