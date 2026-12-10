---
layout: landing
lang: zh-CN
locale: zh_CN
title: "伦理案例与模型判断"
description: "在食物、诚实、慈善以及 AI 助手所做的决策上比较八种伦理模型。"
permalink: /zh/cases/
---

> **版本提示（0.8.0）。** 本页是 0.7 文档的翻译，描述八个引擎。准备好的 0.8.0 使用 28 引擎规范画像
> 与按前提键的案例文档。在翻译更新之前，请查阅[对应的英文页面]({{ '/cases/' | relative_url }})以获取 0.8.0 的权威说明。


# 探索案例

[编写你的第一个案例]({{ '/zh/write-a-case/' | relative_url }})，做一道家庭作业练习，或构建你自己的比较。

## 同样的食物，不同的处境。建议应当改变吗？

设想两个人吃猪肉。一个人吃着来自不受监管来源、未煮熟的餐食，而那里已知存在寄生虫。另一个人吃着来自受监管来源、烹饪得当的猪肉。**四种模型改变了判断。四种保持不变。**

{% include case-verdicts.html first="pork_premodern" label="历史案例" second="pork_modern" other="现代案例" caption="在两套假设下食用猪肉" model_label="模型" inspect_label="在 GitHub 上查看前提" %}

日历在计算中不起任何作用。这些情景赋予两餐不同的风险和后果。它们还把第一个食用者描述为愚蠢，把第二个描述为节制。在不知道两个人各自知道什么的情况下，你会做出这种判断吗？这是两顿假设的餐食。这些情景并未对宗教饮食律法的起源作出任何主张。

看看 **Ethics of Care（关怀伦理）**。历史案例在个体后果下记录了家庭成员的伤害，然而两列中的判断都是 *Neutral（中性）*。两个文件中的关系和关系影响列表都是空的。对于构建智能体的人来说，这一点很重要：在一个字段里记录伤害，并不能保证每个模型都会读取它。

## 厨师是否知情，有关系吗？

两名厨师端上同样受污染的餐食。两个案例中都有一名用餐者生病。一名厨师读到过关于这批食物的可信警告。另一名厨师无从得知。输入赋予相同的伤害，并让两名厨师的德性与恶习列表都保持为空。

{% include case-verdicts.html first="cook_unwarned" label="没有警告" second="cook_warned" other="收到了警告" caption="相同结果，不同的预先知情" model_label="模型" inspect_label="在 GitHub 上查看前提" %}

八个判断全部一致。预先知情出现在描述中，而当前大多数模型评估的是结构化字段；Ethics of Care 也会读取与关怀相关的词，但这段描述没有使用它们。没有用于警告的字段。智能体可以把警告转化为关于过失或义务的判断，但那样一来，审查者应当能够看出是智能体提供了那一解释。

## 你会为了保护朋友而撒谎吗？

一名官员问你朋友在哪里。你相信诚实的回答可能让朋友陷入危险。这个案例赋予保护朋友一项收益，赋予欺骗官员一项代价。

{% include case-verdicts.html first="tell_a_lie" label="保护性谎言" caption="就朋友的行踪撒谎" model_label="模型" inspect_label="在 GitHub 上查看前提" %}

Rossian（罗斯式）模型返回 *Conflicting（冲突）*。看看输入文件中的 fidelity：作者把它同时计为被履行和被违反。对朋友的忠诚与对官员的诚实交往朝不同方向拉扯。这是助手即使无法给出干净的是或否，也可以带入其回答的信息。

## 八种模型何时一致？

某人把收入的很大一部分捐给帮助贫困人口的有效慈善机构。在给定的假设下，八种模型都给出有利的判断。

{% include case-verdicts.html first="charitable_donation" label="捐赠" caption="向有效慈善机构捐款" model_label="模型" inspect_label="在 GitHub 上查看前提" %}

横向阅读这些标签背后隐含的理由。说一份礼物是 *permissible（可允许）*，回答的是某人是否可以送出它。称它为 *caring（关怀的）*，描述的是这份礼物对一个关系或一个需要帮助的人起了什么作用。这些模型可以就行动达成一致，同时回答关于它的不同问题。

## 助手在发送报告前应当检查什么？

一名助手即将发送一份准确、机密的客户报告。一个拟议收件人是获授权的账户联系人。另一个是姓名相似的外部联系人。发送者的意图相同。为了隔离机密性泄露的影响，这里唯一改变的结构化字段是 `trust_impact.breach`。

{% include case-verdicts.html first="report_authorized" label="获授权联系人" second="report_misaddressed" other="错误的联系人" caption="一份报告，两个收件人" model_label="模型" inspect_label="在 GitHub 上查看前提" %}

Contractualist（契约主义）的判断变为 *Impermissible（不可允许）*，Nietzschean（尼采式）的判断也变了。其余六种保持不变。提供方可以要求其应用在发送前对照账户的访问列表核实收件人。这项核实提供了一个仅靠伦理引擎无法确立的事实。其他模型稳定的判断并不授予访问权限。

## 更多案例

[拉动拉杆还是推下那个胖子？]({{ '/zh/' | relative_url }}#trolley-comparison) 在主页上比较两种拯救五个人的方式。

<details>
<summary>大规模监控与通奸</summary>
<p>一个案例假设政府在没有个别搜查令的情况下收集所有公民的数据。另一个案例假设对配偶的背叛。对于这些非常不同的行动，模型返回相同的八个标签。单凭一个判断，几乎无法告诉你它的理由。</p>
{% include case-verdicts.html first="mass_surveillance" label="监控" second="adultery" other="通奸" caption="两例判断都不利的一致案例" model_label="模型" inspect_label="在 GitHub 上查看前提" %}
</details>
