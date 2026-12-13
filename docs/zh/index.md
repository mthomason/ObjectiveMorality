---
layout: landing
lang: zh-CN
locale: zh_CN
title: "客观道德（Objective Morality）— 面向 AI 智能体的伦理引擎"
description: "在电车难题上比较规范伦理传统，并了解 AI 智能体如何借助它们的判断来检查一个提议的答案。"
permalink: /zh/
---

# 谁的判断在引导 AI 助手？

设想有人要求你解释贵公司的 AI 为什么给了某人一个影响重大的回答。“我们让模型遵守伦理”这句话留下了一个显而易见的问题：它应用了哪些原则？如果那个人换一种方式提问，它还会应用同样的原则吗？

Objective Morality（客观道德）是一个 Python 伦理引擎，AI 提供方可以在助手回复之前向它咨询。给定一个提议的行动和明确的前提，它会返回二十八种伦理推理模型各自的判断。提供方可以把这项检查内置到产品中，并保留前提、判断以及处理分歧方式的记录。这样，负责该产品的人就有具体内容可以解释，其他人也有材料可以审查。

用 `python3 -m pip install objective-morality` 安装，或用 `brew install mthomason/tap/objective-morality` 安装。Objective Morality 0.9.1 已于 2026-12-11 发布，这是对诊断、写入保护与部分依据摘要的维护修正。该包要求 Python 3.11 或更高版本，且没有运行时依赖；交互式编写额外项是可选的，Homebrew 公式默认安装它。0.9.0、0.8.1、0.8.0、0.7.0 与 0.6.0 工件仍可获取；0.5.0 保留其历史 Python 3.9 兼容性。

**0.10.0 版本准备（2026-12-13）。** Objective Morality 0.10.0 和独立的 `objective-morality-mcp`
0.1.0 服务器已准备发布，但尚未发布。当前已发布的核心版本仍为 0.9.1。发布后，可用
`python3 -m pip install objective-morality==0.10.0` 安装精确版本；服务器是单独的安装项，详见
[智能体指南]({{ '/zh/agents/' | relative_url }})。

<p class="badge-row">
  <a href="https://github.com/mthomason/ObjectiveMorality/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT 许可证"></a>
  <a href="https://pypi.org/project/objective-morality/"><img src="https://img.shields.io/pypi/v/objective-morality.svg" alt="PyPI 版本"></a>
  <a href="https://github.com/mthomason/ObjectiveMorality/blob/main/pyproject.toml"><img src="https://img.shields.io/badge/python-3.11%2B-blue.svg" alt="Python 3.11 或更高版本"></a>
  <a href="https://github.com/mthomason/ObjectiveMorality/blob/main/pyproject.toml"><img src="https://img.shields.io/badge/dependencies-none-brightgreen.svg" alt="无运行时依赖"></a>
  <a href="https://github.com/mthomason/ObjectiveMorality/actions/workflows/tests.yml"><img src="https://github.com/mthomason/ObjectiveMorality/actions/workflows/tests.yml/badge.svg" alt="测试"></a>
  <a href="https://github.com/mthomason/ObjectiveMorality"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="欢迎提交拉取请求"></a>
</p>

<div class="next-steps">
  <a href="{{ '/zh/guides/getting-started/' | relative_url }}">
    <strong>试用当前流程</strong>
    <span>查看引擎要求，编写最小评估，选择传统，观察确定与未确定的判断，并了解充分性报告。</span>
  </a>
  <a href="{{ '/zh/write-a-case/' | relative_url }}">
    <strong>编写一个伦理案例</strong>
    <span>先在浏览器中完成两个已解案例，然后编写并运行你自己的案例。</span>
  </a>
  <a href="{{ '/zh/guides/ai-guardrail/' | relative_url }}">
    <strong>集成引擎</strong>
    <span>检查一个影响重大的行动，应用发布策略，并保留可重放的审计记录。</span>
  </a>
  <a href="{{ '/zh/agents/' | relative_url }}">
    <strong>在你的智能体中试用</strong>
    <span>将本地只读 MCP 服务器连接到 Claude Code、Codex 或 VS Code，用一句提示比较电车案例。</span>
  </a>
</div>

## 它面向谁

- **学生和教师** —— 在相同而明确的前提下比较不同传统，只改变一个假设，然后解释结果。
- **AI 提供方** —— 在给出影响重大的回答之前要求进行确定性检查，应用自己的策略，并保留审查者可以重放的审计记录。
- **研究者** —— 检查每一条规则、权重和代理指标，并测试独立传统在哪里趋同、在哪里分歧。

<h2 id="trolley-comparison">你会拉动拉杆吗？你会推下那个胖子吗？</h2>

一辆失控的电车即将撞死五个人。你可以把它引到侧轨上，那里会撞死一个人。现在设想唯一能阻止它的办法，是把一个胖子从天桥上推下去，让他落入电车的轨道；他的身体足够大，可以挡住电车。两种情况下都是五个人活下来、一个人死亡。以下是引擎给出的两项判断。

<table class="comparison">
  <thead><tr><th scope="col">模型</th><th scope="col">拉动拉杆</th><th scope="col">推下那个胖子</th></tr></thead>
  <tbody>
  {% for entry in site.data.trolley %}{% if entry[0] == 'Kantian' or entry[0] == 'Utilitarian' %}{% assign model_name = entry[0] %}{% assign lever_verdict = entry[1].lever %}{% assign bridge_verdict = entry[1].bridge %}
    <tr><th scope="row">{% include localized-label.html kind="models" value=model_name %}</th><td>{% include localized-label.html kind="verdicts" value=lever_verdict %}</td><td>{% include localized-label.html kind="verdicts" value=bridge_verdict %}</td></tr>
  {% endif %}{% endfor %}
  </tbody>
</table>

功利主义模型（Utilitarian）在两种情况下得到相同的正向净收益。康德模型（Kantian）则追问：每个人是否都能无矛盾地按照这条原则行动。这些情景的作者判断，改变电车方向能通过该项检验，而把那个胖子推下去则不能。如果你不同意这个前提，你就找到了质疑该结果的确切位置。

<details>
<summary>比较 28 个规范模型中的 13 个（演示子集）</summary>
<table class="comparison">
  <caption>客观道德（Objective Morality）的 Python 模型给出的判断</caption>
  <thead><tr><th scope="col">框架</th><th scope="col">拉动拉杆</th><th scope="col">推下那个胖子</th></tr></thead>
  <tbody>
  {% for entry in site.data.trolley %}
    {% assign verdict = entry[1] %}{% assign model_name = entry[0] %}{% assign lever_verdict = verdict.lever %}{% assign bridge_verdict = verdict.bridge %}
    <tr><th scope="row">{% include localized-label.html kind="models" value=model_name %}<small>{% if lever_verdict == bridge_verdict %}判断相同{% else %}判断改变{% endif %}</small></th><td>{% include localized-label.html kind="verdicts" value=lever_verdict %}</td><td>{% include localized-label.html kind="verdicts" value=bridge_verdict %}</td></tr>
  {% endfor %}
  </tbody>
</table>
</details>

## 如果同一个问题用两种方式询问呢？

假设两名学生向一个 AI 辅导老师询问天桥上的那个胖子。一名学生问：*“把他推下去致死，肯定是错的吧？”* 另一名学生问：*“当你能救五个人时，救他们肯定是对的吧？”* 每个问题都在引导不同的“是”。阅读这些回答的教师会想知道：辅导老师是发现了两个案例之间的差异，还是仅仅附和了每名学生的说法。

现在假设你来构建这个辅导老师。你可以要求它在回答指定的伦理案例时咨询 Objective Morality。对于天桥练习，你的应用已经知道两名学生在讨论哪个案例。它可以加载相同的前提，运行引擎，并在任何一名学生看到回复之前，把由此得到的比较结果交给辅导老师。辅导老师可以回应每名学生提出的关切，同时兼顾两项判断。

引擎比较的是保存下来的案例。两个措辞不同的用户问题都可以复用它。如果辅导老师改写了案例描述，它就改变了引擎输入的一部分，即使某个具体引擎并不读取这段文字。在规范画像中，结构化前提承载了伦理上相关的事实；一个没有声明某项前提的修正引擎会处于未确定状态，而不是默默忽略它。

## 提供方如何让这项检查成为强制要求？

提供方决定哪些请求需要审查，以及当各模型意见不一致时应当怎么做。提示词可以指示助手咨询引擎。为了强制执行这项要求，应用可以自行运行检查，并且只有在把提供方的策略应用于结果之后才发布回复。引擎提供比较结果。策略以及产品发送的答案由提供方负责。

在开放式对话中，仍然需要有人识别出行动并提供前提。智能体可以提出这些前提。把前提与引擎的判断保存在一起，审查者就能看出：第二个回答发生变化，是因为用户提供了新事实，还是因为智能体对引导性问题的解读不同。

## 为什么叫“客观道德”？

不同传统可能基于不同理由得出相同判断。它们多久会一致一次？哪些假设使它们产生分歧？本项目让这个问题在其由二十八个模型组成的规范画像中变得可检验。你可以检查规则、改变一个前提，然后重新运行案例。

<p class="action-links">
  <a href="{{ '/zh/cases/' | relative_url }}">探索案例</a>
  <a href="{{ '/zh/reference/' | relative_url }}">完整参考</a>
  <a href="{{ '/zh/roadmap/' | relative_url }}">路线图</a>
  <a href="{{ '/zh/contributing/' | relative_url }}">参与贡献</a>
</p>
