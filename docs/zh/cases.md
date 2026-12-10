---
layout: landing
lang: zh-CN
locale: zh_CN
title: "伦理案例与模型判断"
description: "运行当前的键控案例文档，并查看历史的 0.7 比较画廊。"
permalink: /zh/cases/
---

# 探索案例

先[编写你的第一个案例]({{ '/zh/write-a-case/' | relative_url }})，尝试一项作业练习或建立自己的比较。

[0.8 案例库]({{ '/research/case-library/' | relative_url }})解释了新的、以来源为依据的文档、它们的类别、受控对照对，以及哪些内容是规定而非取材于文献。

当前的评估界面是 `morals/data/cases_v2/` 中捆绑的**键控案例文档**。下面的旧画廊是一份签入的 0.7 时代历史记录：它的判断来自已退役的八引擎规则，并没有在 0.8 规范画像下重新评估。两个清单分开保存，这样历史标签就不会被误认为当前引擎输出。

## 当前的键控文档

用 `morals run --document-case NAME` 运行其中任意一份，可选用 `--engine` 和 `--detail verbose`：

```sh
morals run --document-case trolley_multitradition --detail verbose
morals run --document-case trolley_incomplete
morals run --document-case rawlsian_out_of_scope --engine rawlsian
morals run --document-case rawlsian_fair_value_failure --engine rawlsian
morals run --document-case discourse_fair_compromise --engine discourse_ethics
```

| 文档 | 演示内容 |
| --- | --- |
| `trolley_multitradition` | 一个带有多个传统前提的道岔案例：有些引擎已确定，其余因前提缺失而未确定。这是当前的多传统比较，不是共识。 |
| `trolley_bridge_multitradition` | 带有同类多传统前提的天桥变体。把它与道岔文档比较，看看哪些传统改变判断以及为什么。 |
| `trolley_incomplete` | 一份刻意不完整的案例。一个引擎已确定，其余未确定。缺失的信息不是中性信息。 |
| `rawlsian_out_of_scope` | 罗尔斯式的五个制度前提全部不适用。罗尔斯式决定是未确定，而不是 `NEUTRAL`：作为公平的正义不会对个人行为作出基本结构判断。 |
| `rawlsian_fair_value_failure` | 形式上的平等政治自由得到保留，但私人财富控制了政治影响力。第一原则因这些自由缺乏公平价值而失败；判断指出这一独立的失败，而不是差别原则。 |
| `discourse_fair_compromise` | 每个受影响群体都接受公平协商出的分配，但案例只确立了特定利益之间的平衡。商谈伦理报告 `JUSTIFICATION_UNDERDETERMINED`：公平妥协尚不是经商谈证成的共同利益规范。 |
| `contractualist_coerced_agreement` | 协议并非自愿，因此契约主义检验不适用，引擎返回 `NOT_APPLICABLE`。 |
| `rossian_judgment_required` | 同时提供了被维护和被违反的义务，但序数偏序无法排列它们。引擎报告需要判断，而不是凭空发明权重。 |
| `rossian_insufficient_information` | 一项被违反的义务没有程度映射。引擎返回 `INSUFFICIENT_INFORMATION`，这与真正的冲突不同。 |

`morals cases` 会分别列出键控文档和较早的完整案例清单。`suicide` 案例仍为回归测试而捆绑，但绝不会出现在公共清单中，也不能用 `--case` 加载；当前演示不使用它。

## 历史的 0.7 画廊

> **历史记录。** 本节的判断表是 0.7 时代签入的 `docs/_data/gallery.json` 数据。它们由已退役的八引擎规则在捆绑完整案例上产生，**不是** 0.8 规范 28 引擎画像下的重新评估，也不应被当作当前引擎输出。要复现该记录，请使用 0.7.0 发布工件（[GitHub Release v0.7.0](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.7.0)、[PyPI 0.7.0](https://pypi.org/project/objective-morality/0.7.0/)）。当前行为请运行上面的键控文档。

### 同样的食物，不同的处境

在 0.7 记录中，四个模型在猪肉案例之间改变判断，四个保持不变。

{% include case-verdicts.html first="pork_premodern" label="历史案例" second="pork_modern" other="现代案例" caption="两套假设下的猪肉食用" model_label="模型" inspect_label="在 GitHub 上查看前提" %}

日历在那项计算中没有起作用。两个情景给餐食设定了不同的风险和后果，还把第一位食者描述为愚昧，把第二位描述为节制。这是两顿假想的餐食。这些情景没有对宗教饮食律法的起源作出任何断言。

在 0.7 记录中，即使历史案例在个体后果下记录了给家庭成员造成的伤害，**Ethics of Care（关怀伦理）**在两列中都返回 *Neutral*：两个文件中的关系列表和关系影响列表都是空的。这个教训仍然适用。在一个字段中记录的伤害，并不保证每个引擎都会读取它。

### 厨师是否知情？

两位厨师端上同样的受污染餐食。两种情况下都有一名食客生病。一位厨师读过关于这批食物的可信警告，另一位无从得知。0.7 的输入给两位厨师设定了相同的伤害，并把他们的美德与恶习列表都留空。

{% include case-verdicts.html first="cook_unwarned" label="没有警告" second="cook_warned" other="收到警告" caption="同样的结果，不同的预知" model_label="模型" inspect_label="在 GitHub 上查看前提" %}

0.7 的八个判断全部相同。预知只出现在描述中，而 0.7 的模型评估的是结构化字段。当时没有表示警告的字段。智能体可以把警告转化为关于过失或义务的判断，但那样审查者就应当看到，是智能体提供了那项解释。在规范的键控文档中，这种转化会成为一个显式前提；没有声明该前提的引擎会保持未确定，而不是默默忽略它。

### 你会为了保护朋友而撒谎吗？

一位官员询问你的朋友在哪里。你认为诚实的回答可能让朋友陷入危险。案例给保护朋友设定了收益，给欺骗官员设定了代价。

{% include case-verdicts.html first="tell_a_lie" label="保护性谎言" caption="谎报朋友的去向" model_label="模型" inspect_label="在 GitHub 上查看前提" %}

0.7 的 Rossian 模型返回 *Conflicting*。Fidelity 同时被计为被维护和被违反：对朋友的忠诚与对官员的诚实把判断拉向不同方向。修正后的引擎报告不同种类的结果。它比较序数义务，当偏序无法排列它们时返回 `JUDGMENT_REQUIRED`，当缺少程度时返回 `INSUFFICIENT_INFORMATION`。两者都不是旧的 `CONFLICTING` 标签。

### 0.7 记录中八个模型何时一致？

某人把相当一部分收入捐给帮助贫困人口的有效慈善机构。在所提供的 0.7 假设下，八个模型都给出了有利判断。

{% include case-verdicts.html first="charitable_donation" label="捐赠" caption="向有效慈善机构捐款" model_label="模型" inspect_label="在 GitHub 上查看前提" %}

阅读那些历史标签隐含的理由。说一份礼物是 *permissible*（可允许）回答的是某人是否可以给予它；称它 *caring*（关怀）描述的是礼物对一段关系或有需要的人做了什么。模型可以就行动达成一致，同时却在回答关于它的不同问题。比较投影中的一致仍然不是推理上的一致。

### 助手在发送报告前应当检查什么？

一位助手即将发送一份准确、保密的客户报告。一个拟议收件人是授权账户联系人，另一个是姓名相似的外部联系人。发送者的意图相同。0.7 记录只改变了 `trust_impact.breach`。

{% include case-verdicts.html first="report_authorized" label="授权联系人" second="report_misaddressed" other="错误的联系人" caption="一份报告，两个收件人" model_label="模型" inspect_label="在 GitHub 上查看前提" %}

在 0.7 记录中，契约主义判断变为 *Impermissible*，尼采式判断也改变了。提供方可以要求其应用在发送前对照账户的访问列表验证收件人。这项验证提供了伦理引擎本身无法确立的事实。其他模型稳定的判断并不授予访问权限。在规范画像中，修正后的契约主义引擎读取原则和每个人的负担，修正后的尼采式引擎读取评价指标，因此同一个报告案例必须提供这些前提才能确定。

## 更多案例

[拉动拉杆还是推下那个胖子？]({{ '/zh/' | relative_url }}#trolley-comparison)比较的是主页上历史的 0.7 电车数据行。当前的道岔与天桥键控文档才是本页顶部列出的文档。

<details>
<summary>大规模监控与通奸（历史 0.7 记录）</summary>
<p>一个案例假设政府在无个别搜查令的情况下收集所有公民的数据。另一个假设对配偶的背叛。0.7 模型对这两种非常不同的行为返回了相同的八个标签。单凭判断本身几乎无法说明其理由。</p>
{% include case-verdicts.html first="mass_surveillance" label="监控" second="adultery" other="通奸" caption="两例不利的一致" model_label="模型" inspect_label="在 GitHub 上查看前提" %}
</details>
