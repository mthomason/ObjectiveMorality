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

Objective Morality（客观道德）是一个 Python 伦理引擎，应用可以在助手回答或行动之前调用它。调用方提供拟议的行动以及它所评估的前提。二十八种伦理推理模型会评估该案例，每种模型返回自己的判断。提供方可以把输入和判断与自己的决定保存在一起，这样审查答复的人就能复现这项比较，并质疑某个具体假设。

规范输入是按前提键的案例文档（`objective-morality-case`）：精确值、约束或不适用的理由；缺失的前提表示未知。引擎不会把二十八个判断平均成一个答案；用于比较的 GOOD/BAD/NEUTRAL 是有损投影，不是共识。

**[试用规范画像](https://om.everydayapps.com/zh/guides/getting-started/)** · **[编写一个伦理案例](https://om.everydayapps.com/zh/write-a-case/)** · **[集成引擎](https://om.everydayapps.com/zh/guides/ai-guardrail/)**

另见：[案例](https://om.everydayapps.com/zh/cases/) · [完整参考](https://om.everydayapps.com/zh/reference/) · [路线图](https://om.everydayapps.com/zh/roadmap/) · [参与贡献](https://om.everydayapps.com/zh/contributing/)

<a id="try-agent"></a>
## 在你的智能体中试用

**[将 Claude Code、OpenAI Codex 或 VS Code](https://om.everydayapps.com/zh/agents/)** 连接到本地、
只读的 Model Context Protocol 服务器。它通过 stdio 提供四个工具——目录、评估、比较和逐题创建
案例。它不需要账户、API 密钥、遥测或监听端口；你的 AI 客户端仍可能把输入和结果发送给它的提供商。

服务器安装并连接后，请这样问：

> 用 Objective Morality 比较拉动拉杆与把桥上的男人推下去。展示康德、功利主义和罗尔斯。
> 哪些判断改变了？案例作者提供了哪些假设？

[智能体指南](https://om.everydayapps.com/zh/agents/)包含客户端选择、前提条件、可复制的配置、
已验证的结果、单前提假设实验、退款访谈以及删除说明。服务器（`objective-morality-mcp` 0.1.0）
已于 2026-12-13 发布。Claude Code 用户可以安装插件；插件会自动配置服务器，只需要 Python 3.11+
或已有的 uv：

```sh
claude plugin marketplace add mthomason/ObjectiveMorality
claude plugin install objective-morality@objective-morality-tools
```

对于其他客户端，请直接安装服务器：

```sh
python3 -m pip install objective-morality-mcp==0.1.0
# 或不进行持久安装：
uvx objective-morality-mcp==0.1.0
```

服务器的 [MCP Registry 条目](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.mthomason/objective-morality)已激活，版本为 0.1.0。

## 目录

- [你会拉动拉杆吗？你会推下那个胖子吗？](#trolley)
- [在你的智能体中试用](#try-agent)
- [安装](#install)
- [回答二十个问题](#twenty-questions)
- [两分钟上手](#two-minutes)
- [编写一个伦理案例](#make-a-case)
- [集成引擎](#integrate)
- [框架参考](#framework-reference)
- [深入了解](#go-deeper)
- [作者身份](#authorship)
- [许可证](#license)

<a id="trolley"></a>
## 你会拉动拉杆吗？你会推下那个胖子吗？

一辆失控的电车正朝五个人驶去。拉动拉杆会把它引到一条会撞死一个人的轨道上。在第二个情景中，唯一能阻止它的办法是把一个胖子从天桥上推下去，让他落入电车的轨道；他的身体足够大，可以挡住电车。两种情况下都是五个人活下来、一个人死亡。以下是引擎对仓库自带的按前提键[拉杆案例文档](../morals/data/cases_v2/trolley_multitradition.json)和[天桥案例文档](../morals/data/cases_v2/trolley_bridge_multitradition.json)的评估。

<!-- BEGIN GENERATED: trolley -->
| 模型 | 拉动拉杆 | 推下那个胖子 |
| --- | --- | --- |
| Kantian | Permissible From Inclination | Impermissible Perfect Duty |
| Utilitarian | Optimal | Optimal |
| Aristotelian | Not Assessed | Not Assessed |
| Contractualist | Justifiable | Unjustifiable |
| Rossian | Prima Facie Overridden | Prima Facie Overridden |
| Ethics of Care | Uncaring | Uncaring |
| Rawlsian | Not applicable | Not applicable |
| Buddhist | Mixed | Unskillful |
| Confucian | Unrefined | Unformed |
| Mohist | Group Harm | Group Harm |
| Natural Law | Licit Side Effect | Disordered Object |
| Stoic | Appropriate Action | Wrong Action |
| Ubuntu | Relationally Idle | Violates Recognition |
<!-- END GENERATED: trolley -->

功利主义的判断成立，是因为两个情景都赋予相同的正向净收益。康德的判断发生变化，是因为情景作者认为改变电车方向能通过普遍化检验，而把那个胖子推下去则不能。质疑这一判断的读者可以改变前提并重新运行案例。这个项目的名称本身就是一个问题。**不同的伦理传统在哪里趋同，哪些假设解释了它们的分歧？**

<a id="install"></a>
## 安装

Objective Morality 0.10.0 于 2026-12-13 发布为不可变的 [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.10.0)，并发布到 [TestPyPI](https://test.pypi.org/project/objective-morality/0.10.0/) 和 [PyPI](https://pypi.org/project/objective-morality/0.10.0/)。它新增公共引导创作助手和独立版本化的 MCP 服务器。没有改变任何哲学规则、前提定义或规范判断。该包要求 Python 3.11 或更高版本；引擎和现有的非交互命令没有运行时依赖。交互额外项是可选的，Homebrew 公式默认安装它。0.9.1、0.9.0、0.8.1、0.8.0、0.7.0 与 0.6.0 工件仍可获取；0.5.0 保留其历史 Python 3.9 兼容性。

```sh
python3 -m pip install objective-morality==0.10.0

# 增强交互体验（可选）：
python3 -m pip install 'objective-morality[interactive]==0.10.0'
```

Homebrew 用户可以从公共 tap 安装同一发布版；公式包含交互额外项：

```sh
brew install mthomason/tap/objective-morality
```

两条命令都会安装 `morals` 控制台脚本和 `morals` Python 包，其中包括 35 个公开的按前提键案例和按前提键的案例文档。`python3 -m morals` 的行为完全相同。

想要修改引擎的贡献者应克隆仓库并以可编辑模式安装；参见[参与贡献](https://om.everydayapps.com/zh/contributing/)。

<a id="twenty-questions"></a>
## 回答二十个问题

你不必编写 Python 或 JSON 就能创建案例。安装可选额外项并启动引导流程：

```sh
python3 -m pip install 'objective-morality[interactive]'
morals new --interactive
```

流程会询问行动、案例名称与一个或多个传统，然后根据所选引擎自己的前提契约生成布尔、枚举、整数、文本、列表与映射问题。每条命名选项都带有简短说明。每次回答后都会重新评估所选引擎，已经确定的传统不会再被提问。

每个问题都是可选的。你可以跳过并让前提保持未知，在不确定时记录一个范围或一组可能值，用必填理由标记为不适用，返回修改先前的答案，或者带着不完整案例完成。未回答的前提绝不会被默认成假、零或空集合；有意的空列表会作为答案记录。

```sh
morals new --interactive -o my_case.json
morals new --interactive --resume my_case.json
morals new --interactive --engine kantian --engine rossian --report my_case.report.md
```

保存的文件是与其他命令相同的 `objective-morality-case` 文档。`morals run my_case.json --engine kantian` 可以复现报告，`validate`、`compare`、`sweep` 与 `batch` 也接受它。增强提示需要 Questionary；没有它，或标准输入不是终端时，命令会回退到编号菜单；`--plain` 强制回退。流程完全离线，不调用模型。[二十问指南](https://om.everydayapps.com/zh/guides/interactive/)包含完整教程、控件与限制。

<a id="two-minutes"></a>
## 两分钟上手

安装包后，使用 Python 3.11 或更高版本运行演示：

```sh
python3 -m morals demo
```

该演示加载两个捆绑的按前提键电车案例文档，并通过 13 个选定传统打印各自的权威评估报告。包捆绑了 35 个公开的按前提键案例，用于兼容性、测试和历史画廊，以及当前工作流使用的按前提键案例文档。完整演示是可选的；下面更短的路径只制作一个案例。规范 28 引擎画像和按前提键案例文档是 0.10.0 的评估界面。从克隆副本运行 `python3 -m morals demo` 也无需安装；[参与贡献](https://om.everydayapps.com/zh/contributing/)介绍了可编辑环境设置。

同一个 `morals` 命令可以评估单个案例，并提供机器可读接口。运行 `python3 -m morals --help` 查看命令列表，或试用：

```sh
python3 -m morals cases
python3 -m morals new --case trolley_incomplete -o my_case.json
python3 -m morals run --case trolley_incomplete --detail full
python3 -m morals compare my_case.json my_case.json
python3 -m morals sweep my_case.json --premise kantian.maxim_fails_conception --values false,true
python3 -m morals batch --bundled
python3 -m morals schema
```

`morals new` 写出一个有效、可编辑的按前提键案例文档：空白模板，或捆绑的键控或完整案例的副本。除非用 `--engine` 选择子集，`morals run` 会评估所有规范引擎。文本和 Markdown 支持 `--detail summary`、`--detail summary`（默认）和 `--detail verbose`；`full` 是 `verbose` 的别名。JSON 是完整的带版本 `evaluation-report` 文档。`morals compare` 评估两个案例，报告哪些前提不同、哪些判断发生了变化，以及每个引擎是已确定还是未确定。`morals sweep` 在一个测试域内改变一个精确标量前提，报告状态或判断在哪些值发生变化、在哪些值保持稳定；`morals batch` 评估多个案例，报告描述性的分布与一致计数，不合并无关案例。三者都接受 `--engine`。不利的道德判断是结果，不是错误：无论引擎说行为是允许还是不允许，`run` 都退出 0。未确定的引擎不是中性判断。[CLI 指南](https://om.everydayapps.com/zh/guides/cli/)涵盖案例编写、比较、敏感性分析、批量评估、报告格式、输入模式和退出码。

0.7.0 发布增加了独立的充分性报告，0.10.0 及更早版本继续提供该报告。使用 0.10.0 安装后：

```sh
python3 -m morals analyze partial.json --engine kantian --reason
python3 -m morals analyze partial.json --engine rawlsian --require-determined --format json
```

Python API 是 `analyze_sufficiency`；JSON 文档属于带版本的 `sufficiency` 家族。它报告有限扫描、相关性、已确立理由与假设理由、获取、符号证明、画像确定与预算耗尽，不产生共识或聚合判断。不支持、不完整、未知与失败的结果都不是判断。[分析指南](https://om.everydayapps.com/zh/guides/analyze/)与[分析语义](https://om.everydayapps.com/research/analysis-semantics/)属于稳定文档；另见[0.7.0 验收与发布记录](https://om.everydayapps.com/design/0.7-acceptance/)与[0.8.0 验收与发布记录](https://om.everydayapps.com/design/0.8-acceptance/)。开发文档仍位于 `/dev/`。

<a id="make-a-case"></a>
## 编写一个伦理案例

你答应替朋友值图书馆的班。一位同学请你帮忙复习，你没安排替班就离开去帮忙了。你的 Beneficence（仁慈）与 Fidelity（守信）朝着不同方向拉扯。

规范输入是按前提键的案例文档。将下面的 JSON 保存为 `library_shift.json`：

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

然后运行 Rossian 引擎：

```sh
python3 -m morals run library_shift.json --engine rossian --detail full
```

Fidelity 是完全义务；在同等程度上，它优先于 Beneficence，判断为 **Prima Facie Overridden**。把 `duty_assessment.duties_violated` 设为 `[]`、`rossian.violated_degrees` 设为 `{}` 后，没有列出的义务被违反，判断变为 **Not Overridden**。改变的事实进入前提，而不是散文。完整的[初学者指南](https://om.everydayapps.com/zh/write-a-case/)讲解这个练习。

### 旧版完整案例 API

包保留 0.6 的完整案例 API（`MoralContext`、`MoralEngineRunner.run_engines`），用于兼容性和历史记录。下面的生成块由 `scripts.generate_docs` 维护。完整案例会为每个经典前提提供默认值，因此无法表达未知前提；需要经典集合之外前提的修正引擎在该案例上会是未确定的。规范路径请使用上面的按前提键文档。

<!-- BEGIN GENERATED: first-case-code -->
```python
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run the keyed library-shift case and print its evaluation report.

The document supplies only the Rossian premises the case assessed. A premise
that is absent is unknown: the report keeps that fact visible instead of
substituting a default.
"""

from morals import (
	MoralEngineRunner,
	build_evaluation_report,
	parse_case_document,
	render_text,
)

DOCUMENT = {
	"format": "objective-morality-case",
	"version": "1",
	"label": "library_shift",
	"action": (
		"I promised to cover a friend's library shift. "
		"I left to help a classmate study, without arranging cover."
	),
	"premises": {
		"duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
		"duty_assessment.duties_violated": {"value": ["FIDELITY"]},
		"rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
		"rossian.violated_degrees": {"value": {"FIDELITY": "MODERATE"}},
	},
}


def main() -> None:
	"""Evaluate the case with the Rossian engine and render the report."""
	runner = MoralEngineRunner(select=["rossian"])
	loaded = parse_case_document(DOCUMENT, runner.profile)
	result = runner.run_case(loaded.action, loaded.case)
	report = build_evaluation_report(result)
	print(render_text(report, "summary"))


if __name__ == "__main__":
	main()
```
<!-- END GENERATED: first-case-code -->

生成器记录的旧版完整案例输出：

<!-- BEGIN GENERATED: first-case-output -->
```text
Evaluation report: library_shift

Action: I promised to cover a friend's library shift. I left to help a classmate
        study, without arranging cover.
Profile: 1 selected engine
Supplied premises: 4

Outcome: 1 determinate.

Verdicts:
  Rossian: Prima Facie Overridden

Comparison projection (lossy): GOOD 0, BAD 1, NEUTRAL 0
Caveat: GOOD/BAD/NEUTRAL is a lossy comparison projection, not agreement or a
        replacement verdict.

Engine: 0.10.0 | Detail: --detail standard | JSON: --format json
```
<!-- END GENERATED: first-case-output -->

完整的[初学者指南](https://om.everydayapps.com/zh/write-a-case/)讲解按前提键案例文档、保存的 JSON 和常见错误。要添加你自己的案例，请参阅[添加案例](https://om.everydayapps.com/zh/guides/add-a-case/)。

**这里的可复现性意味着什么。** 两个措辞不同的用户问题可以用同一个保存的案例来评估。如果智能体改写了行动文本，它就改变了引擎输入的一部分，即使某个特定引擎不读取散文。承诺的范围更窄：相同的案例文档、引擎配置和引擎修订版本会产生相同的判断。

<a id="integrate"></a>
## 集成引擎

一个应用即将发送一份保密的客户报告。发送之前，它会对照权威访问列表验证收件人：

- **已验证、获授权的收件人** → 可以发送。
- **已知未获授权的收件人** → 阻止发送。
- **未知收件人** → 由人工审查。

引擎判断的是结构化前提。每个传统返回自己的判断；只有当该传统读取的前提发生变化时，判断才会改变。对于获授权的案例，契约论与尼采引擎返回各自的判断；当输入记录发错地址的报告存在信任破坏时，这些判断可能因为信任前提改变而变化。具体标签取决于应用提供的前提。引擎不知道谁在访问列表中；该事实由应用提供。示例使用一个小型本地访问列表和内存中的发件箱：应用查找收件人，选择它能够确立的前提，运行引擎，应用提供方的策略，并且只在决定允许发送时才追加报告。

保存的审计记录会保留前提、授权证据、每一项判断、引擎版本和确切源代码修订版本、策略版本、请求 ID、调用方提供的时间戳，以及带有理由的决定。历史完整案例记录会与其记录画像下的当前重新评估进行比较；它不声称复现已退役的规则，需要新前提的修正引擎会是未确定的。0.8 按前提键记录会重新评估，并分别报告记录结果与重新评估结果。重放会比较判断、策略决定、包版本、引擎源代码修订版本和策略版本。这是一项可复现性检查，并不证明记录从未被编辑：改变一个前提可能得到相同的判断。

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

| 框架 | 实现探讨的问题 | 判断词汇（运行时为英文） |
| --- | --- | --- |
| Kantian（康德式） | 准则能否通过普遍化，人性是否被当作目的？ | Impermissible perfect duty, Impermissible imperfect duty, Obligatory from duty, Obligatory without moral worth, Permissible from duty, Permissible from inclination |
| Utilitarian（功利主义） | 该行动是否至少不劣于每个可行替代方案？ | Optimal, Tied optimal, Trivially optimal, Suboptimal, Undetermined |
| Aristotelian（亚里士多德式） | 该行动与行动者的倾向表达了怎样的品格？ | Virtuous, Continent, Incontinent, Vicious, Not assessed |
| Contractualist（契约主义） | 有资格的人能否合理地拒绝允许该行动的原则？ | Justifiable, Unjustifiable, Undetermined, Not applicable |
| Rossian（罗斯式） | 履行的与违反的初显义务能否排序？ | Not overridden, Prima facie overridden, Judgment required, Insufficient information |
| Nietzschean（尼采式） | 该行动表达何种价值评估？ | Noble valuation, Slave valuation, Mixed valuation, Undiagnosed |
| Ethics of Care（关怀伦理） | 该行动是否回应每个具体受关怀者的需要？ | Caring, Uncaring, Neutral, Insufficient information |
| Rawlsian（罗尔斯式） | 基本结构是否符合作为公平的正义？ | Just basic structure, Violates equal basic liberties, Violates fair value of political liberties, Violates fair equality of opportunity, Violates difference principle |
| Buddhist（佛教） | 意图及其根源是否善巧？ | Skillful, Mixed, Unskillful, Undetermined |
| Confucian（儒家） | 行动是否仁、合礼、义、孝，并有序地推恩？ | Exemplary, Ritualistic, Unrefined, Petty, Unfilial, Public duty violated, Ungraded care, Unformed |
| Mohist（墨家） | 兼爱是否增进了所有人的利益？ | Right, Partial care, Unestablished, No benefit, Harmful, Group harm, Exclusionary, Aggressive war |
| Natural Law（自然法） | 行动在对象、目的、手段与情境上是否有序？ | Ordinate, Indifferent, Licit side effect, Disordered object, Disordered intention, Disordered means, Disordered circumstances |
| Stoic（斯多亚） | 行动者是否正确使用无关之物（indifferent）？ | Right action, Appropriate action, Wrong action, Outside control |
| Ubuntu（乌班图） | 行动是否促进以善意为基础的共同身份？ | Harmonious, Goodwill without identity, Identity without goodwill, Costly harmony, Harms flourishing, Discordant, Violates recognition, Relationally idle |
| Divine Command (Adams)（神圣命令） | 是否存在实际的、有权威的、与爱一致的神圣要求？ | Obligatory, Wrong, Permitted, Supererogatory, Not binding, Conflict, Undetermined |
| Existentialist (Beauvoir/Sartre)（存在主义） | 存在方式肯定还是否定自由？ | Freedom affirmed, Freedom denied, Ambiguous, Undetermined |
| Islamic (Ashʿarī)（伊斯兰） | 经评估的启示裁决是什么？ | Obligatory, Recommended, Permitted, Disapproved, Forbidden, Interpretive conflict, Undetermined |
| Jewish (Maimonidean)（犹太） | 行动如何服务于身体与灵魂的完善？ | Body and soul, Body only, Soul only, Body against soul, Soul against body, Neither, Harmful, Conventional detail, Violates prohibition, Conflict, Undetermined |
| Bhagavad Gītā（薄伽梵歌） | 是否以无执之行履行自己的法（svadharma）？ | Dharma fulfilled, Dharma fulfilled for world, Dharma neglected, Attached action, Dharma conflict, Undetermined |
| Jain（耆那教） | 伤害是有意的、疏忽的，还是被谨慎最小化的？ | Careful nonharm, Careless action, Graded harm, Careless harm, Violent intention, Vow violation, Perspective undetermined |
| Daoist（道家） | 参与方式是否无为而顺应？ | Effortless responsiveness, Contrived action, Coercive action, Perspective undetermined |
| Pragmatist (Dewey)（实用主义） | 探究是否可错、经检验并对修正开放？ | Warranted experiment, Unreflective habit, Dogmatic fixation, Inquiry foreclosed, Plural demands unresolved, Inquiry incomplete, No problem |
| Capabilities (Nussbaum)（可行能力） | 干预是否达到核心可行能力门槛？ | Meets threshold, Falls short, Partially meets, Incomparable, Not applicable, Undetermined |
| Rights (Hohfeldian)（权利） | 所主张的权能事件是被尊重、被正当侵犯，还是被违反？ | Rights respected, Rights infringed justified, Rights violated, Rights conflict, Rights prioritized, Not applicable, Undetermined |
| Discourse Ethics (Habermas)（商谈伦理） | 在有效商谈条件下，所有受影响者能否接受该规范？ | Discursively justified, Discursively unjustified, Discourse conditions unmet, Justification underdetermined, Application uncertain, No normative claim |
| Sentimentalism (Humean)（情感主义） | 校正后的旁观者会赞许行动所表达的哪种品质？ | Approved, Approved as artificial, Disapproved, Mixed, Undetermined |
| Environmental (Leopold)（环境伦理） | 行动是否维护生物群落的完整、稳定与美？ | Preserves integrity, Partially preserves, Harms integrity, Mixed, Not applicable, Undetermined |
| Epicurean（伊壁鸠鲁） | 选择是否趋向行动者安宁、身体舒适的生活？ | Choiceworthy, Unchoiceworthy, Unjust but secure, Neutral, Undetermined |

比较这些判断，可以让学生追问独立传统在哪里趋同、它们的理由又在哪里分歧。在智能体评估或训练中，措辞不同的用户问题可以用同一个保存的案例来评估；如果智能体改写了案例描述，它就改变了输入的一部分。

<a id="go-deeper"></a>
## 深入了解

- [从规范画像开始](https://om.everydayapps.com/zh/guides/getting-started/)——按前提键案例文档、28 个引擎、已确定与未确定状态、报告与审计重放。
- [完整项目参考](https://om.everydayapps.com/zh/reference/)——每个文件、类、字段、枚举、引擎规则、JSON 字段、脚本和限制。
- [添加案例](https://om.everydayapps.com/zh/guides/add-a-case/)——一个最小示例、一个完整示例和纯 JSON 路径。
- [添加框架](https://om.everydayapps.com/zh/guides/add-a-framework/)——实现并注册一个新引擎。
- [探索案例](https://om.everydayapps.com/zh/cases/)——带有可检查前提的精选比较。
- [路线图](https://om.everydayapps.com/zh/roadmap/)——已完成的工作、下一步，以及本项目不会做的事。
- [PyPI 包](https://pypi.org/project/objective-morality/)——安装已发布的包并查看其元数据。
- [变更日志](https://github.com/mthomason/ObjectiveMorality/blob/main/CHANGELOG.md)——0.10.0 发布记录及更早版本。
- [参与贡献](https://om.everydayapps.com/zh/contributing/)——环境设置、标准和如何添加案例或引擎。

<a id="authorship"></a>
## 作者身份

引擎和原始文档是由 [Michael Thomason](https://github.com/mthomason) **用爱手工编写**的。最近的更新由 AI 编码智能体在他审核下开发。道德判断、案例选择和发布决定仍然由人做出。

<a id="license"></a>
## 许可证

当前和未来版本采用 [MIT 许可证](../LICENSE)。早期修订版本（截至提交 `26b824a`）在 Unlicense 下奉献给公有领域，并继续按那些条款提供；该奉献未被撤销。历史 Unlicense 文本保存在 Git 的 [提交 26b824a](https://github.com/mthomason/ObjectiveMorality/blob/26b824a42cd8cf14f9b54a8595b701c71b0263f0/LICENSE) 中。MIT 声明将 Michael Thomason 列为版权持有人。[许可证页面](https://om.everydayapps.com/zh/license/)用通俗语言解释了这段历史。

欢迎提交问题和拉取请求。
