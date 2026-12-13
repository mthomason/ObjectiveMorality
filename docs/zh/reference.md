---
layout: landing
lang: zh-CN
locale: zh_CN
title: "项目参考"
description: "Objective Morality 的每一个部分：架构、规范引擎画像、键控案例文档、状态、报告、JSON、CLI、扩展点、限制与审计重放。"
permalink: /zh/reference/
---

# 项目参考 {#project-reference}

本页解释整个项目。当你需要知道某个字段的含义、哪个模型读取它、判断如何产生，或应当在哪里修改时，请阅读本页。它假设你能阅读 Python，但不假设你见过本仓库。

## 目录 {#contents}

- [项目是什么](#what-this-project-is)
- [设计原则](#design-principles)
- [仓库结构](#repository-map)
- [执行流程](#execution-flow)
- [规范引擎画像](#the-canonical-engine-profile)
- [案例文档](#the-case-document)
- [运行器与决定状态](#the-runner-and-decision-statuses)
- [报告](#reports)
- [JSON 格式与文档家族](#json-format-and-document-families)
- [CLI](#cli)
- [脚本与生成的文档](#scripts-and-generated-docs)
- [打包与 Python API](#packaging-and-python-api)
- [扩展点](#extension-points)
- [限制与非目标](#limitations-and-non-goals)
- [审计追踪步骤：历史记录与重新评估](#audit-trail-recipe-historical-records-and-re-evaluation)
- [术语表](#glossary)

## 项目是什么 {#what-this-project-is}

Objective Morality 有两个目标。

1. **让道德分歧可检验。** 不同的传统常常出于不同理由在某个具体案例上趋同。本项目让二十八个传统评估相同的显式前提，因此学生可以追问它们在哪里趋同，以及哪个假设解释了分歧。规范注册表为每个传统保存一个实现。
2. **给 AI 提供方一个可以指出的东西。** 应用可以在助手回答或行动之前调用引擎，把自己的策略应用于判断，并保存前提、判断、引擎版本、引擎修订、策略版本与决定的审计记录。审查者随后可以重放记录，并把“引擎判断了这个”与“提供方选择了这个”分开。

引擎返回每个所选引擎自己的判断。它不会把判断平均成一个答案，也不会选出一个赢家。`GOOD`/`BAD`/`NEUTRAL` 值是有损比较投影，绝不是共识。

这里的“客观”并不意味着引擎发现了唯一的道德真理。它意味着输入是显式的、规则是确定且可检查的，并且两个人可以复现同一项比较。

## 设计原则 {#design-principles}

- **显式前提。** 每个引擎只读取其契约声明的前提键。案例作者提供事实、预测、意图与制度判断；引擎不会从散文推断它们。修正后的关怀伦理引擎也不解析行动描述。
- **缺失即未知。** 键控案例只携带调用方评估过的内容。缺失的键是未知，而不是零、假或中性。加载器绝不替换为默认值。
- **确定且离线。** 给定相同的案例文档、所选画像与引擎修订，判断相同。没有网络调用、隐藏的模型调用或随机性。
- **独立传统。** 每个引擎有自己的问题、判断词汇与规则。运行器比较它们，而不是合并它们。
- **比较优先于共识。** 一致是信息；分歧也是信息。报告陈述比较投影及其有损性，而不是把一致当作正确。
- **可审计记录。** 审计记录保存前提、所选画像、状态、判断、版本与决定，以便第三方重新评估或重放。
- **人的判断保持可见。** 解释、序数程度、代理选择、案例选择与发布策略都是选择。文档会说明这一点。

## 仓库结构 {#repository-map}

```text
ObjectiveMorality/
├── morals/                        引擎包
│   ├── README.md                  包导航与阅读顺序
│   ├── __init__.py                公共 API 再导出
│   ├── _version.py                运行时版本（与 pyproject.toml 保持同步）
│   ├── philosophy/                编码的哲学：无 I/O，无提供方策略
│   │   ├── premises.py            旧完整案例数据类与共享枚举
│   │   ├── values.py              旧判断类型与核心投影
│   │   ├── engine.py              EngineDecision、DecisionStatus、MoralEngine
│   │   ├── contracts.py           前提定义、引擎契约、画像组合
│   │   ├── canonical.py           28 引擎规范注册表
│   │   ├── expanded_registry.py   规范注册表的 0.8 别名
│   │   ├── assessment.py          AssessedCase 与精确/约束/不适用条目
│   │   ├── consistency.py         带范围的跨引擎检查与跳过记录
│   │   ├── runner.py              选择与单一的 run_case 评估核心
│   │   └── traditions/            每个伦理传统一个文件
│   ├── application/
│   │   ├── evaluation_report.py   一份权威报告及其文本/Markdown/JSON 形式
│   │   ├── agent_authoring.py     面向非终端客户端的 JSON 兼容引导创作协议
│   │   ├── authoring.py           交互式会话、问题规划与案例组装
│   │   ├── guidance.py            前提与枚举的通俗标签和描述
│   │   └── guardrail.py           授权策略、审计记录、重放
│   ├── adapters/
│   │   ├── case_document.py       键控前提案例文档解析器与 schema
│   │   ├── case_conversion.py     完整案例到键控文档的迁移助手
│   │   ├── keyed.py               共享的键控比较/扫描/批量助手
│   │   ├── comparison.py          带版本的比较文档（完整、已选、键控）
│   │   ├── sweep.py               带版本的扫描文档（完整、已选、键控）
│   │   ├── batch.py               带版本的批量文档（完整、已选、键控）
│   │   ├── results.py             完整与画像结果文档
│   │   ├── sufficiency*.py        0.7 充分性分析及其文档
│   │   ├── serialization.py       旧完整案例保存/加载管理器
│   │   ├── schema.py              旧完整案例 JSON Schema 与验证器
│   │   └── revision.py            确定性的引擎源代码修订
│   ├── data/                      捆绑完整案例与公共目录
│   ├── cli/                      一次性 CLI、呈现与演示
│   ├── __main__.py                `python3 -m morals`
│   └── py.typed                   类型化包标记
├── integrations/                  智能体启动规范、共享技能与 MCP 服务器
│   ├── mcp/                       独立的 objective-morality-mcp 发行版
│   ├── mcp_launcher/              私有环境启动器与哈希锁定文件
│   └── workflows/skills/          共享的 demo、interview 与 what-if 技能
├── plugins/                       生成的本地插件目录
│   └── objective-morality/mcp/    Claude Code 插件的生成 MCP 包
├── .claude-plugin/                Claude Code 插件市场索引
├── .vscode/mcp.json               独立的 VS Code MCP 备选配置
├── server.json                    已发布的 MCP Registry 元数据
├── scripts/                       生成器、检查与重放 CLI
├── docs/                          Jekyll 站点
├── tests/                         pytest 套件与回归夹具
├── AGENTS.md                      面向人类与智能体的工程标准
├── CLAUDE.md                      导入 AGENTS.md
├── pyproject.toml                 打包、ruff、mypy、pytest 配置
├── LICENSE                        MIT
├── CHANGELOG.md                   开发里程碑与发布说明
└── RELEASING.md                   维护者发布流程与版本策略
```

依赖指向内部：`cli/` 与 `application/` 依赖 `philosophy/`；`adapters/` 依赖 `philosophy/`；`philosophy/` 不导入其文件夹之外的任何内容。使用者从包根导入，即 `from morals import ...`。

## 执行流程 {#execution-flow}

```text
键控案例文档、完整案例或评估文档
  → parse_case_document / load_assessment_document / AssessedCase.from_context
  → AssessedCase（精确、约束、不适用或缺失条目）
  → MoralEngineRunner.run_case(action, assessed_case)
  → 每个所选引擎一个 EngineDecision（已确定或未确定）
  → ProfileResult
  → build_evaluation_report → EvaluationReport
  → 文本（summary/standard/verbose）、Markdown（相同级别）或带版本 JSON
  → 可选的键控比较、扫描、批量或审计记录 → 重放
```

`run_engines(action, context)` 是旧完整案例适配器。它通过全精确转换调用同一个 `run_case` 核心，并返回以显示名称命名的版本 1 字典。

## 规范引擎画像 {#the-canonical-engine-profile}

`morals/philosophy/canonical.py` 中的规范注册表是默认注册表。它按稳定的公共顺序保存二十八个引擎。每个引擎只出现一次。八个在 0.8 研究轮次中修正；二十个是第一遍实现，各有自己的声明解读和公开限制陈述。“第一遍”是成熟度陈述，不是说该传统已被规则穷尽。

`morals engines` 打印实时身份、契约版本、前提数量、实现 ID 与判断值。下面的生成清单来自同一注册表：

{% include generated/engine-inventory.md %}

### 画像顺序与身份 {#profile-order-and-identities}

| # | 引擎 ID | 显示名称 | 判断词汇 | 前提数 |
| --- | --- | --- | --- | --- |
| 1 | `kantian` | Kantian | Impermissible perfect duty, Impermissible imperfect duty, Obligatory from duty, Obligatory without moral worth, Permissible from duty, Permissible from inclination | 6 |
| 2 | `utilitarian` | Utilitarian | Optimal, Tied optimal, Trivially optimal, Suboptimal, Undetermined | 5 |
| 3 | `aristotelian` | Aristotelian | Virtuous, Continent, Incontinent, Vicious, Not assessed | 6 |
| 4 | `contractualist` | Contractualist | Justifiable, Unjustifiable, Undetermined, Not applicable | 9 |
| 5 | `rossian` | Rossian | Not overridden, Prima facie overridden, Judgment required, Insufficient information | 4 |
| 6 | `nietzschean` | Nietzschean | Noble valuation, Slave valuation, Mixed valuation, Undiagnosed | 7 |
| 7 | `ethics_of_care` | Ethics of Care | Caring, Uncaring, Neutral, Insufficient information | 3 |
| 8 | `rawlsian` | Rawlsian | Just basic structure, Violates equal basic liberties, Violates fair value of political liberties, Violates fair equality of opportunity, Violates difference principle | 5 |
| 9 | `buddhist` | Buddhist | Skillful, Mixed, Unskillful, Undetermined | 5 |
| 10 | `confucian` | Confucian | Exemplary, Ritualistic, Unrefined, Petty, Unfilial, Public duty violated, Ungraded care, Unformed | 6 |
| 11 | `mohist` | Mohist | Right, Partial care, Unestablished, No benefit, Harmful, Group harm, Exclusionary, Aggressive war | 6 |
| 12 | `natural_law` | Natural Law | Ordinate, Indifferent, Licit side effect, Disordered object, Disordered intention, Disordered means, Disordered circumstances | 6 |
| 13 | `stoic` | Stoic | Right action, Appropriate action, Wrong action, Outside control | 6 |
| 14 | `ubuntu` | Ubuntu | Harmonious, Goodwill without identity, Identity without goodwill, Costly harmony, Harms flourishing, Discordant, Violates recognition, Relationally idle | 4 |
| 15 | `divine_command` | Divine Command (Adams) | Obligatory, Wrong, Permitted, Supererogatory, Not binding, Conflict, Undetermined | 7 |
| 16 | `existentialist` | Existentialist (Beauvoir/Sartre) | Freedom affirmed, Freedom denied, Ambiguous, Undetermined | 6 |
| 17 | `islamic_ethics` | Islamic (Ashʿarī) | Obligatory, Recommended, Permitted, Disapproved, Forbidden, Interpretive conflict, Undetermined | 3 |
| 18 | `jewish_ethics` | Jewish (Maimonidean) | Body and soul, Body only, Soul only, Body against soul, Soul against body, Neither, Harmful, Conventional detail, Violates prohibition, Conflict, Undetermined | 4 |
| 19 | `bhagavad_gita` | Bhagavad Gītā (Nishkama Karma) | Dharma fulfilled, Dharma fulfilled for world, Dharma neglected, Attached action, Dharma conflict, Undetermined | 6 |
| 20 | `jain` | Jain (Ahimsa) | Careful nonharm, Careless action, Graded harm, Careless harm, Violent intention, Vow violation, Perspective undetermined | 9 |
| 21 | `daoist` | Daoist (Wuwei/Ziran) | Effortless responsiveness, Contrived action, Coercive action, Perspective undetermined | 7 |
| 22 | `pragmatist` | Pragmatist (Dewey) | Warranted experiment, Unreflective habit, Dogmatic fixation, Inquiry foreclosed, Plural demands unresolved, Inquiry incomplete, No problem | 8 |
| 23 | `capabilities` | Capabilities (Nussbaum) | Meets threshold, Falls short, Partially meets, Incomparable, Not applicable, Undetermined | 5 |
| 24 | `rights_based` | Rights (Hohfeldian) | Rights respected, Rights infringed justified, Rights violated, Rights conflict, Rights prioritized, Not applicable, Undetermined | 13 |
| 25 | `discourse_ethics` | Discourse Ethics (Habermas) | Discursively justified, Discursively unjustified, Discourse conditions unmet, Justification underdetermined, Application uncertain, No normative claim | 10 |
| 26 | `moral_sentimentalism` | Sentimentalism (Humean) | Approved, Approved as artificial, Disapproved, Mixed, Undetermined | 6 |
| 27 | `environmental_ethics` | Environmental (Leopold) | Preserves integrity, Partially preserves, Harms integrity, Mixed, Not applicable, Undetermined | 6 |
| 28 | `epicurean` | Epicurean | Choiceworthy, Unchoiceworthy, Unjust but secure, Neutral, Undetermined | 8 |

当前画像在这些 28 个契约中组合了 175 个不同的前提定义。该数字由实时引擎计算，不是冻结的承诺。传统特定的判断始终具有权威性。它的 `to_core()` 映射是比较投影，一个已确定的引擎即使在自身判断有实质内容时也可能投影为 `NEUTRAL`（例如，一个被允许但出于倾向而做的康德式行动）。`UNDETERMINED` 与范围发现也不是关于中性的主张。

下面的引擎章节陈述已实现的解释、案例必须评估的前提、规则、判断、已知限制与主要来源。`docs/research/traditions/` 下的研究页记录究竟检查了什么、通过二手来源阅读了什么，以及哪些仍是获取缺口。这里列出的来源并不意味着引擎复现了整个传统。

### Kantian（康德式） {#kantian}

**问题：** 每个人是否都能无矛盾地按照这条准则行动，该行动是否把人性的目的当作目的？

**已实现解读：** 绝对命令的两种表述保持区分。普遍法则公式检验概念中的矛盾（完全义务）与意志中的矛盾（不完全义务）。人性公式检验仅仅把人当作手段（完全义务）与采纳人性的必要目的（不完全义务）。未通过任一表述的准则都未通过义务；最先发现的失败决定义务是完美还是不完美。两种表述在实践中被视为趋同，而不是分析上同一。案例提供关于准则及其检验的事实，而不是判断。

**前提：** `kantian.maxim_fails_conception`、`kantian.maxim_fails_will`、`kantian.omission_fails_conception`、`kantian.humanity_used_merely_as_means`、`kantian.humanity_end_adopted`、`kantian.motive`。

**规则：** 概念中的矛盾或仅仅把人当作手段产生 `IMPERMISSIBLE_PERFECT_DUTY`。否则，如果普遍化该不作为会在概念中失败，则该行动是必需的：动机为义务时 `OBLIGATORY_FROM_DUTY`，否则 `OBLIGATORY_WITHOUT_MORAL_WORTH`。否则，意志中的矛盾或未采纳人性目的产生 `IMPERMISSIBLE_IMPERFECT_DUTY`。否则该行动被允许，只有动机为义务时才具有道德价值。

**核心投影：** 两个不允许成员是 `BAD`；两个义务成员与 `PERMISSIBLE_FROM_DUTY` 是 `GOOD`；`PERMISSIBLE_FROM_INCLINATION` 是 `NEUTRAL`，因为没有道德价值的合法性不同于出于义务行动的康德式判断。

**限制：** 引擎不解决完全义务之间的真正冲突，不能从行动描述推断准则，并依赖案例作者的普遍化与人性判断。完整 `MoralContext` 只提供旧的两个布尔兼容契约，因此规范的六前提康德引擎在它上面是未确定的。

**来源：** 康德《道德形而上学奠基》，表述与示例在模块和研究页中引用。研究页记录所检查的版本。

### Utilitarian（功利主义） {#utilitarian}

**问题：** 在声明的价值理论与聚合规则下，该行动是否至少与每个不兼容的可行替代方案一样好？

**已实现解读：** 在提供的比较集上的最大化行为功利主义。当行动的总净善至少与当时可获得的每个不兼容可行替代方案一样大时，它是正确的；它不由自身效用的符号来判断。当每个替代方案都更差时，负值行动也可能最优；当存在更好替代方案时，正值行动也可能次优。

**前提：** `consequences.net_utility`（行动的总净善）、`utilitarian.alternative_utilities`、`utilitarian.comparison_completeness`、`utilitarian.value_theory`、`utilitarian.aggregation_rule`。

**规则：** `UNSPECIFIED` 比较集未确定。没有替代方案时，`COMPLETE` 产生 `OPTIMAL`，部分或未指定集合产生 `UNDETERMINED`。有替代方案时，行动值低于最佳替代方案产生 `SUBOPTIMAL`；`COMPLETE` 下打平产生 `TIED_OPTIMAL`；`COMPLETE` 下相等或更高产生 `OPTIMAL`；行动与之相等的部分列表仍可能隐藏更好的未列出替代方案，因此产生 `UNDETERMINED`。

**核心投影：** 最优与并列最优是 `GOOD`；次优是 `BAD`；未确定是 `NEUTRAL`，并附有说明最优性未被确立。

**限制：** 引擎不测量效用、不聚合人、也不发现替代方案。案例作者提供整数并声明列表是否完整。假的 `COMPLETE` 无法被检测。价值理论与聚合是声明，不是转换。

**来源：** 密尔《功利主义》第 2 章；西季威克《伦理学方法》IV.1 §2；SEP“后果主义”§1，如研究页所记录。

### Aristotelian（亚里士多德式） {#aristotelian}

**问题：** 该行动以及它在此时表达的品质，说明了行动者的什么品格？

**已实现解读：** 两项判断保持分开：行动相对于中道的品质（`NOBLE`、`BASE`、`MIXED`、`UNDETERMINED`）与行动者的品格状态（`VIRTUOUS`、`CONTINENT`、`INCONTINENT`、`VICIOUS`、`NOT_ASSESSED`）。案例作者提供实践智慧者关于行动处于中道、过度或不足的判断，以及行动者的知识、为行动本身而选择、稳定品质与欲望一致性。引擎不计算中道、实践智慧或习惯化。

**前提：** `aristotelian.action_mean`、`aristotelian.knowledge`、`aristotelian.coercion`、`aristotelian.for_its_own_sake`、`aristotelian.stable_disposition`、`aristotelian.desire_alignment`。

**规则：** 与中道的关系混合或未指定、缺少对具体事实的知识、受胁迫，或欲望关系未指定，产生 `NOT_ASSESSED`。中道行动而欲望相反是 `CONTINENT`；中道行动且欲望一致、为行动本身而选择、具有稳定品质是 `VIRTUOUS`；中道行动缺少这些条件则不评估。过度或不足而欲望相反是 `INCONTINENT`；欲望一致、为行动本身而选择、具有稳定品质是 `VICIOUS`；否则不评估。`evaluate_aristotelian_case()` 返回行动品质与品格状态；运行器携带品格状态。

**核心投影：** 德性与自制是 `GOOD`；不自制与恶是 `BAD`；`NOT_ASSESSED` 是 `NEUTRAL`，因为它不是道德状态。

**限制：** 一个场合不等于整个人生；自然德性、习惯化与运气可能产生相同表面行动而没有稳定状态；行动品质由评估者提供，而不是从后果推导。

**来源：** 亚里士多德《尼各马可伦理学》II.4、II.6、III.2、VI.13、VII.1、VII.8，以及 SEP“亚里士多德的伦理学”（Kraut），如研究页所记录。

### Contractualist（契约主义） {#contractualist}

**问题：** 与最佳替代原则相比，任何有资格的人是否能合理拒绝允许该行动的原则？

**已实现解读：** 斯坎伦的契约主义与简化的抱怨模型。引擎把每个有资格的个人抱怨与替代方案下最强的抱怨进行比较。它绝不跨人累加负担；一千个小代价加在一起也不能压倒一个巨大代价。

**前提：** `contractualist.principle`、`contractualist.alternative_principle`、`contractualist.objection_burdens`、`contractualist.alternative_burdens`、`contractualist.standing`、`contractualist.informed`、`contractualist.unforced`、`contractualist.general`。

**规则：** 如果协议不是知情的、非胁迫的且普遍的，判断是 `NOT_APPLICABLE`。空白原则、空或不匹配的负担列表、负负担，或没有有资格的人，产生 `UNDETERMINED`。否则，如果任何有资格者在原则下的负担超过最强的替代负担，判断是 `UNJUSTIFIABLE`；否则 `JUSTIFIABLE`。相等不足以拒绝。

**核心投影：** 可证成是 `GOOD`；不可证成是 `BAD`；未确定与不适用是 `NEUTRAL`，因为没有达到可证成性判断。

**限制：** 引擎不生成原则、不搜索替代方案、不验证可行性，也不测量负担。它没有行动者责备判断，也不实现高蒂尔的契约主义谈判。

**来源：** 斯坎伦《我们彼此负有什么义务》第 153、229-230 页；斯坎伦“契约主义与功利主义”第 110 页；SEP“契约主义”§3.1，如研究页所记录。

### Rossian（罗斯式） {#rossian}

**问题：** 该行动维护或违反了哪些初显义务，所列倾向能否在没有个案判断的情况下排序？

**已实现解读：** 初显义务上的序数偏序，而不是基数权重。在同等或更高程度上，不伤害比仁慈更重；守信、补偿与感激（完全义务）在同等或更高程度上比仁慈或自我完善更重；同一义务在更高程度上更重。其他所有跨义务比较都不可排序。引擎只返回初显地位；它不比较行动者可选择的所有行动，因此不断言全考虑的实际义务。

**前提：** `duty_assessment.duties_upheld`、`duty_assessment.duties_violated`、`rossian.upheld_degrees`、`rossian.violated_degrees`。每个列出的义务需要一个 `SLIGHT`、`MODERATE` 或 `SERIOUS` 程度。

**规则：** 缺少程度或义务评估为空产生 `INSUFFICIENT_INFORMATION`。没有被违反的义务产生 `NOT_OVERRIDDEN`；没有被维护的义务产生 `PRIMA_FACIE_OVERRIDDEN`。否则，如果每个被违反的倾向都比每个被维护的倾向更重，判断是 `PRIMA_FACIE_OVERRIDDEN`；如果每个被维护的倾向都更重，`NOT_OVERRIDDEN`；如果任何比较不可排序，`JUDGMENT_REQUIRED`。

**核心投影：** 未被压倒是 `GOOD`；表面被压倒是 `BAD`；需要判断与信息不足是 `NEUTRAL`，因为没有得出表面判断。

**限制：** 三个程度是粗略的建模装置，不是罗斯自己的量表。引擎不解决不可排序的冲突；它报告需要判断。旧的基数权重规则只作为未注册的兼容类保留。

**来源：** 罗斯《正当与善》第 21-22、41-42 页，如研究页所记录。

### Nietzschean（尼采式） {#nietzschean}

**问题：** 该行动表达何种评价，这种评价肯定还是否定生命？

**已实现解读：** 对评价、实践或行动者评价模式的诊断，而不是义务论行动评级。高贵评价是自我敬畏的、出于充盈的创造，没有怨恨、羊群式从众或否定生命。奴隶评价是反应性的、由怨恨驱动的、从众的、否定生命的。混合评价包含两种模式，或与类型矛盾的等级秩序。未诊断意味着提供的指标未确立一种类型。肯定生命的维度单独报告。

**前提：** `nietzschean.self_reverence`、`nietzschean.creative_overflow`、`nietzschean.ressentiment`、`nietzschean.herd_conformity`、`nietzschean.life_denial`、`nietzschean.rank_order`、`nietzschean.appropriation`。

**规则：** 任何未指定的核心指标产生 `UNDIAGNOSED`。完整的高贵模式是自我敬畏与创造性充盈在场，而怨恨、从众与否定生命缺席；否认等级使其成为 `MIXED_VALUATION`，否则 `NOBLE_VALUATION`。完整的奴隶模式相反；肯定等级使其成为 `MIXED_VALUATION`，否则 `SLAVE_VALUATION`。同时有高贵与奴隶证据但没有完整模式是 `MIXED_VALUATION`。只有一侧的部分证据是 `UNDIAGNOSED`。`diagnose_valuation()` 还报告肯定生命的维度。

**核心投影：** 高贵评价是 `GOOD`；奴隶评价是 `BAD`；混合与未诊断是 `NEUTRAL`。模块说明该映射是有损的，并且不断言许可。

**限制：** 尼采是价值上的反实在论者，因此诊断以视角为索引，而不是客观道德真理。引擎不把谱系学建模为方法，也不建模行动者的心理或历史、超人、永恒轮回、禁欲理想或尼采的政治。挪用是描述性的，不是缺陷。

**来源：** 尼采《善恶的彼岸》§§259-260；《论道德的谱系》I:10、I:13、前言 6；SEP“尼采的道德与政治哲学”，如研究页所记录。

### Ethics of Care（关怀伦理） {#ethics-of-care}

**问题：** 该行动是否回应了每个已报告关系中每个被关怀者的特定需要？

**已实现解读：** 诺丁斯的关系核心。引擎从显式表格读取每个受影响关系的方向、责任与权力结构，并读取该关系中被关怀者的特定记录影响。沉默不是零：缺失的影响条目是未知，记录的零是已确立的未服务，二者都不确立剥削。剥削是显式的 `EXPLOITS` 标签，或在不对称关系中已确立对被关怀者的伤害以及已确立对关怀者或权力持有者的利益。

**前提：** `trust_impact.impact_type`、`trust_impact.relationships_affected`、`consequences.individual_impact`。

**规则：** 每段关系通过其被关怀主体评估。被剥削或受伤害的关系产生 `UNCARING`；否则任何有回应的关系产生 `CARING`；否则 `NEUTRAL`。影响绝不跨关系累加。未知与无回应的关系都投影为 `NEUTRAL`，但释义说明前提未确立关怀或伤害。

**核心投影：** 关怀是 `GOOD`；不关怀是 `BAD`；中性是 `NEUTRAL`。

**限制：** 引擎不读取行动描述，也不使用总体繁荣分数；与关怀相关的词语不是关怀的证据。关系表是对每种类型的解释，不是声称类型名称固定了方向或权力关系。记录的影响是回应性的代理，不是被关怀者表达的需要或回应。`EthicsOfCareEngineBasic` 仍是未注册的旧仅标签实现。

**来源：** 诺丁斯的关系伦理学与研究页记录的关怀伦论文献。该页陈述关系表的解释及其竞争解释。

### Rawlsian（罗尔斯式） {#rawlsian}

**问题：** 该基本结构制度是否按其词典顺序满足作为公平的正义的两项原则？

**已实现解释：** 作为公平的正义，声明为已发布 `rawlsian` 引擎 ID 的解释。评估对象是社会的基本结构，而不是个人行为。引擎先应用平等的基本自由，再应用公平的机会平等，然后把差别原则作为对满足先前原则的最佳可行替代方案的最大最小比较。

**前提：** `rawlsian.equal_basic_liberties`、`rawlsian.fair_value_of_political_liberties`、`rawlsian.fair_equality_of_opportunity`、`rawlsian.least_advantaged_position`、`rawlsian.best_alternative_least_advantaged_position`。

**规则：** 不平等的基本自由产生 `VIOLATES_EQUAL_BASIC_LIBERTIES`；平等自由但缺乏公平价值产生 `VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES`；不公平的机会结构产生 `VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY`；最不利者指数低于最佳可行替代方案产生 `VIOLATES_DIFFERENCE_PRINCIPLE`；否则 `JUST_BASIC_STRUCTURE`。公平价值发现是第一原则的一部分：一个政治影响力随私人财富变化的方案，即使形式上保障同样的自由，也未通过第一原则。

**核心投影：** 正义的基本结构是 `GOOD`；每种原则特定违反是 `BAD`。

**限制：** 引擎是对已评估事实的决策规则，不是测量装置。评估者选择最不利群体、基本善指数与权重、可行替代方案，以及这些替代方案是否满足先前原则。范围不是判断：基本结构之外的对象通过不适用前提表达，并成为未确定的运行器决定，而不是 `NEUTRAL` 判断。旧的信任符号代理只作为未注册的兼容类保留。

**来源：** 罗尔斯《正义论》修订版（1999），尤其是 §§11-13 与 §36 关于基本自由及其公平价值；修订版前言关于基本善与财产占有民主；研究页记录版本以及引擎与评估者之间的分工。

### Buddhist（佛教） {#buddhist}

**背景与解读：** 上座部/巴利语、在家戒律的解读，其中行动的道德品质由意图及其根源承载。贪、嗔、痴是不善根；无贪、无嗔、无痴是善根。引擎读取行动者的意图、已评估的心理根源、MN 61 前瞻检查下的可预见伤害，以及与五戒的关系。它不读取行动文本。

**前提：** `buddhist.intention`、`buddhist.mental_root`、`buddhist.likely_harm`、`buddhist.precept_relation`。

**规则与判断：** 已评估的不善根或伤害意图产生 `UNSKILLFUL`。未报告的根源产生传统特定的确定判断 `UNDETERMINED`，因为缺失信息不是已确立的缺席。没有不善根也没有伤害意图，但有可预见伤害或破戒，产生 `MIXED`；否则 `SKILLFUL`。`BuddhistBrahmavihara` 与 `buddhist.brahmavihara` 仍是公共词汇，但当前契约不绑定梵住：在本解读中它对判断不起作用，也不覆盖根源、伤害意图、伤害或破戒。

**限制与来源：** 引擎不建模整个道、作为机制的业、轮回、禅修、出家戒律，或大乘、禅/ Zen 与金刚乘解读。研究页记录所检查的经文与二手来源以及第一遍范围。

### Confucian（儒家） {#confucian}

**背景与解读：** 以《论语》为中心的角色与修养解读，孟子用于差等之爱，荀子用于礼的塑造。当行动出于仁、以恰当的礼与角色形式承载、为义而非利而选择、尊重孝与长者义务，并把关怀排序为亲先于疏时，它就是典范的。

**前提：** `confucian.humane_concern`、`confucian.ritual_fit`、`confucian.rightness_over_advantage`、`confucian.filial_conduct`、`confucian.care_order`。

**规则与判断：** 选择利而非义产生 `PETTY`；违反孝或长者义务产生 `UNFILIAL`；不把亲放在先的关怀产生 `UNGRADED_CARE`；仁与礼兼备产生 `EXEMPLARY`；只有仁 `UNREFINED`；只有礼 `RITUALISTIC`；两者皆无 `UNFORMED`。

**限制与来源：** 布尔值无法区分被正当压倒的礼与礼的缺席，无法解决困难的孟子式案例，也无法从一个行动显示修养品格。引擎实现孟子的差等解读；平等关怀是它未采纳的墨家竞争解读。研究页记录所检查的理雅各译本与《礼记》等段落。

### Mohist（墨家） {#mohist}

**背景与解读：** 《墨子》的伦理篇章，通过 Fraser 的重构读作实践后果主义。兼爱（jian ai）与利天下不同；义是判断，不是提供的前提。即使预期的总体利益为正，侵略战争与排斥也是错误的。

**前提：** `mohist.net_benefit_to_all`、`mohist.scope_of_care`、`mohist.aggressive_war`、`mohist.sage_king_precedent`、`mohist.empirical_evidence`。

**规则与判断：** 侵略战争产生 `AGGRESSIVE_WAR`；利益非正的排斥产生 `EXCLUSIONARY`；负利益 `HARMFUL`；零 `NO_BENEFIT`；正利益但排斥 `EXCLUSIONARY`；先例或证据反对该主张 `UNESTABLISHED`；差等之爱 `PARTIAL_CARE`；兼爱且已确立利益 `RIGHT`。

**限制与来源：** 引擎不建模天志、鬼神、后期墨经、角色德性或完整政治纲领。标量利益隐藏分配，平等关怀与差等关怀的争论未被解决。研究页记录所检查的《墨子》、Fraser 的 SEP 条目与孟子材料。

### Natural Law（自然法） {#natural-law}

**背景与解读：** 托马斯主义的实践理性秩序解读。行动的对象在目的与具体情境之前指定其种类；作为手段使用的基本善伤害绝不被善目的许可；作为副作用且相称、不可避免的基本善伤害则可能被许可。引擎在对象与手段分支上站在阿奎那与新自然法解读一边，不计算净善总量。

**前提：** `natural_law.object`、`natural_law.intended_end`、`natural_law.harm_relation`、`natural_law.good_at_stake`、`natural_law.proportionate_reason`、`natural_law.less_harmful_alternative_available`。

**规则与判断：** 失序对象产生 `DISORDERED_OBJECT`；失序的意图目的 `DISORDERED_INTENTION`；无伤害且对象、目的与工具善均中性 `INDIFFERENT`；其他无伤害情况 `ORDINATE`；基本善被用作手段 `DISORDERED_MEANS`；不相称伤害或存在可用的较小伤害替代方案 `DISORDERED_CIRCUMSTANCES`；对基本善相称且不可避免的副作用 `LICIT_SIDE_EFFECT`；否则 `ORDINATE`。

**限制与来源：** 重新描述可以规避或触发分支，公共权威未被建模，自卫依赖描述，财产或极端需要是粗略的。研究页记录所检查的《神学大全》问题与 SEP 条目。

### Stoic（斯多葛） {#stoic}

**背景与解读：** 德性是唯一的善；健康、财富、名誉、快乐与生命是偏好或非偏好的中性物。引擎判断行动者对中性物的使用，而不是结果，并区分正确行动（katorthōma）与恰当行动（kathēkon）。

**前提：** `stoic.action_within_control`、`stoic.value_judgment`、`stoic.selection`、`stoic.reservation`、`stoic.perfect_understanding`、`stoic.concern`。

**规则与判断：** 外部事件产生 `OUTSIDE_CONTROL`；错误的价值判断、排除受影响者，或违反自然的牺牲产生 `WRONG_ACTION`；恰当的选取伴有保留与圣人的完美理解产生 `RIGHT_ACTION`；缺少两者则 `APPROPRIATE_ACTION`。引擎不认证圣人身份；它读取案例作者的报告。

**限制与来源：** 引擎不能认证圣人身份、不能权衡多个中性物，也不建模动物、后代、宇宙天意或学派内部多样性。研究页记录所检查的爱比克泰德、马可·奥勒留与 SEP 来源；希腊文本与现代专著未被检查。

### Ubuntu（乌班图） {#ubuntu}

**背景与解读：** 一种声明的重构，Metz 关于正确行动促进以善意为基础的共享身份的解释，带有反对否认任何人地位的义务论侧约束。和谐不是服从、全体一致或温暖感觉；更强的群体内纽带不能证成否认外部者。

**前提：** `ubuntu.shared_identity_effect`、`ubuntu.goodwill_effect`、`ubuntu.persons_recognized`、`ubuntu.flourishing_effect`。

**规则与判断：** 否认承认产生 `VIOLATES_RECOGNITION`；身份或善意减弱 `DISCORDANT`；增强纽带但损害繁荣 `COSTLY_HARMONY`；两个组成部分都增强 `HARMONIOUS`；只有善意 `GOODWILL_WITHOUT_IDENTITY`；只有身份 `IDENTITY_WITHOUT_GOODWILL`；两者皆无 `RELATIONALLY_IDLE`。

**限制与来源：** 引擎无法脱离所提供评估来看行动，无法权衡代价高昂的和谐的严重程度，也没有范围、距离、关系类型、祖先、仪式或制度前提。它是研究页记录的竞争解读之一，该页记录 Metz、Gyekye、Menkiti、Wiredu 与 Mbiti 的材料及其检查状态。

### Divine Command (Adams)（神命论） {#divine-command-adams}

**背景与解读：** 一种受限的修正神命论。只有义务家族地位基于慈爱上帝的实际要求；善与德性不是。引擎是有条件的：它不断言上帝存在、不验证启示，也不决定所声称的来源为何具有权威。应用提供神学前提并承担该风险。

**前提：** `divine_command.command_status`、`divine_command.source`、`divine_command.actual_demand`、`divine_command.content`、`divine_command.prior_status`、`divine_command.change_type`、`divine_command.divine_will`。

**规则与判断：** 未知命令状态产生 `UNDETERMINED`；没有命令时报告提供的先前地位，而没有命令的神意可以使被允许的行动成为 `SUPEREROGATORY`；未知来源产生 `UNDETERMINED`，而非神圣来源、没有实际要求，或为其自身的残忍产生 `NOT_BINDING`；未知内容或改变机制产生 `UNDETERMINED`；信息性命令报告先前地位；对禁止行为的构成性命令，或对必需行为的禁止，产生 `CONFLICT`；否则 `OBLIGATORY` 或 `WRONG`。

**限制与来源：** 游叙弗伦问题被表示，但未被解决；古典的神圣 simplicity 学说无法由这些不同前提表示；所声称的来源无法验证；引擎不在启示之间裁决。研究页记录 Adams 材料以及《有限与无限善》的获取缺口。

### Existentialist (Beauvoir/Sartre)（存在主义） {#existentialist-beauvoir-sartre}

**背景与解读：** 评估对象是行动者在处境中的存在方式，而不是孤立行为。波伏娃提供规范核心（自由是首要价值；恶是对自由——我的与他人的——的否认）。萨特的 bad faith 是诊断性的，不是稳定的行动评级。克尔凯郭尔的阶段被报告，绝不排序。

**前提：** `existentialist.mode_reported`、`existentialist.facticity_constraint`、`existentialist.claims_no_choice`、`existentialist.affirms_own_freedom`、`existentialist.affects_others_freedom`、`existentialist.ambiguity_acknowledged`、`existentialist.public_account_available`、`existentialist.sphere`。

**规则与判断：** 未知报告、阶段、约束或对他人的影响产生 `UNDETERMINED`；没有公开说明的宗教模式不可公开评估，为 `UNDETERMINED`；否认他人自由是 `FREEDOM_DENIED`，在高约束下为 `AMBIGUOUS`；在低或中等约束下声称没有选择是 `FREEDOM_DENIED`；角色认同或 serious 模式而不拥有自由是 `FREEDOM_DENIED`；拥有自由、他人自由被肯定或不受影响、承认暧昧，是 `FREEDOM_AFFIRMED`；拒绝暧昧或真正高约束的肯定为 `AMBIGUOUS`。

**限制与来源：** 引擎不能测量自由、不能内省动机，也不能在没有公开说明的情况下评估宗教关系。比较投影压平了波伏娃的暧昧，也不是萨特的伦理学。研究页记录 SEP 与原始文本摘录的检查以及获取缺口。

### Islamic (Ashʿarī)（伊斯兰） {#islamic-ashari}

**背景与解读：** 一个学派，而不是“伊斯兰伦理”。在早期艾什尔里解读中，无援助的理性不能确定善恶或奠定义务；善是上帝命令的，恶是上帝禁止的；没有先知与启示法就没有义务。判断词汇是五个教法范畴，加上一个解释冲突的范围标记。

**前提：** `islamic.text_status`、`islamic.reason_judgment`。

**规则与判断：** 未知文本状态产生 `UNDETERMINED`；确定文本与相反理性判断产生 `INTERPRETIVE_CONFLICT`；确定命令 `OBLIGATORY`；确定禁止 `FORBIDDEN`；或然命令 `RECOMMENDED`；或然禁止 `DISAPPROVED`；明确允许或沉默 `PERMITTED`。沉默是启示裁决的缺席，不产生义务。

**限制与来源：** 判断不是教令（fatwa）。引擎不评级圣训、不检查传述链、不决定废止或限定、不咨询学派、也不权衡公共利益。马图里迪、穆尔太齐赖、什叶、法尔萨法与苏菲立场未表示，投影也不是该传统的判断。研究页记录所检查的 SAET 与 SEP 来源。

### Jewish (Maimonidean)（犹太） {#jewish-maimonidean}

**背景与解读：** 一种中世纪哲学解读，而不是哈拉卡。迈蒙尼德把律法的双重目标陈述为身体的福祉（由正当社会关系确立）与灵魂的福祉（由正确意见与理智完善促进）。身体的福祉在时间上在先；灵魂的福祉在等级上更高。引擎报告行动对两者的贡献，当它们冲突时不排序。

**前提：** `maimonides.social_welfare`、`maimonides.intellectual_perfection`、`maimonides.commandment`、`maimonides.detail_only`。

**规则与判断：** 已知禁止在任何完善收益之前产生 `VIOLATES_PROHIBITION`；未知评估产生 `UNDETERMINED`；其理由只在类别层面的被命令细节产生 `CONVENTIONAL_DETAIL`；否则促进/伤害模式产生 `BODY_AND_SOUL`、`BODY_AGAINST_SOUL`、`BODY_ONLY`、`SOUL_AGAINST_BODY`、`SOUL_ONLY`、`HARMFUL` 或 `NEITHER`。

**限制与来源：** 判断不是哈拉卡裁决；法律地位由应用提供；双重完善可能冲突，且没有给出权衡规则；`CONVENTIONAL_DETAIL` 不是“可选”。布伯与列维纳斯是声明的竞争解读，不被混合。研究页记录所检查的《指引》译本与 SEP/SAET 来源。

### Bhagavad Gītā (Nishkama Karma)（薄伽梵歌） {#bhagavad-gita-nishkama-karma}

**背景与解读：** 以义务为中心、行动者完善论的解读。Svadharma 是首要的；对果实的执着是执行条件；guṇa 品质修饰已经识别的义务；lokasaṃgraha 是次要的公共取向。后果通过 dharma 的内容进入，而不是作为最大化目标。

**前提：** `gita.svadharma_status`、`gita.universal_dharma_conflict`、`gita.attachment_to_fruits`、`gita.egoistic_desire_aversion`、`gita.guna_quality`、`gita.harm_disregard`、`gita.lokasangraha_orientation`。

**规则与判断：** 没有身份或角色义务产生 `UNDETERMINED`；普遍 dharma 冲突产生 `DHARMA_CONFLICT`；他人的义务 `DHARMA_NEGLECTED`；漠视伤害或 tamasic 品质 `DHARMA_NEGLECTED`；执着、自私欲望或厌恶，或 rajasic/混合品质 `ATTACHED_ACTION`；超然的 sattvic 执行伴有 lokasaṃgraha 产生 `DHARMA_FULFILLED_FOR_WORLD`，否则 `DHARMA_FULFILLED`。

**限制与来源：** 引擎拒绝基于出生的义务推导，并增加现代普遍 dharma 检查；这是对文本社会内容的规范性拒绝，不是中立解读。超然的杀手与被命令屠杀的士兵被记录为反例。研究页记录所检查的梵语、Telang、Śaṅkara 与二手来源。

### Jain (Ahimsa)（耆那教） {#jain-ahimsa}

**背景与解读：** 在 apramatta（谨慎）下对意图敏感、分级的非伤害伦理。伤害是通过情欲或轻率活动伤害生命力；轻率不同于意图；伤害按生命形式、层次、方式、誓言标准、必要性与可用替代方案分级。Anekāntavāda 是认识论谦逊，不是纵容。

**前提：** `jain.harm_level`、`jain.life_form`、`jain.intentionality`、`jain.care_level`、`jain.mode`、`jain.vow_level`、`jain.necessity`、`jain.less_harmful_alternative_available`、`jain.perspective_clarity`。

**规则与判断：** 有意伤害或赞同产生 `VIOLENT_INTENTION`；无伤害 `CAREFUL_NONHARM`；完整誓言只允许最小的、不可避免的单感官残余，否则 `VOW_VIOLATION`；疏忽或谨慎不足 `CARELESS_HARM`；未解决的视角只推迟原本谨慎且非故意的案例（`PERSPECTIVE_UNDETERMINED`）；既非故意也未预见伤害的谨慎行动者 `CAREFUL_NONHARM`；不必要或可避免的可预见伤害 `CARELESS_HARM`；必要的、谨慎最小化的可预见伤害 `GRADED_HARM`。

**限制与来源：** 引擎不建模 sallekhanā、出家医学争议或完整业论；由于所检查的经典，它偏向白衣派。系统性与集体伤害在个人行动前提之外。研究页记录所检查的 SBE 译本、《谛义证得经》与二手来源。

### Daoist (Wuwei/Ziran)（道家） {#daoist-wuwei-ziran}

**背景与解读：** 对行动者参与方式或实践结构的诊断，而不是义务论行动判断。无为是不强迫；自然是自如此。引擎诊断无为的回应、造作行动、强制行动，或视角未确定的案例。

**前提：** `daoist.perspective`、`daoist.coercive_imposition`、`daoist.withdrawal`、`daoist.responsive_attention`、`daoist.natural_fit`、`daoist.contrived_effort`、`daoist.non_claiming`。

**规则与判断：** 有争议的视角产生 `PERSPECTIVE_UNDETERMINED`；强制 `COERCIVE_ACTION`；退缩、缺少回应、缺少自然契合、造作努力，或占有结果 `CONTRIVED_ACTION`；否则 `EFFORTLESS_RESPONSIVENESS`。

**限制与来源：** 引擎可以合理化案例提供的任何方式；“自然”以否定方式操作化，不是形而上学权威。它没有必要性或最小伤害前提（仁慈的强迫是一个缺口），没有权利或分配正义，也没有义务论判断。研究页记录所检查的《道德经》《庄子》文本与二手来源。

### Pragmatist (Dewey)（实用主义） {#pragmatist-dewey}

**背景与解读：** 对探究质量的评估，而不是孤立行动的道德正确性。探究从问题处境开始，可错地推进，检验后果，并保持未来探究开放；詹姆斯的多元主义把要求视为众多且冲突，而不是单一总和。

**前提：** `pragmatist.problematic_situation`、`pragmatist.inquiry_conducted`、`pragmatist.fallibly_held`、`pragmatist.forecloses_future_inquiry`、`pragmatist.demand_conflict`、`pragmatist.inclusive_resolution`、`pragmatist.consequences_tested`。

**规则与判断：** 没有问题 `NO_PROBLEM`；没有探究 `UNREFLECTIVE_HABIT`；不可错地坚持 `DOGMATIC_FIXATION`；封闭探究 `INQUIRY_FORECLOSED`；未解决的多元要求 `PLURAL_DEMANDS_UNRESOLVED`；未检验后果 `INQUIRY_INCOMPLETE`；否则 `WARRANTED_EXPERIMENT`。

**限制与来源：** 一个经过仔细检验的干预可能失败但仍是有根据的；虚假探究可能通过；引擎不能检测权力、排斥或问题诊断的质量。`WARRANTED_EXPERIMENT` 意味着作为实验性回应有根据，而不是道德上正确。研究页记录所检查的皮尔士、詹姆斯、杜威与 SEP 来源。

### Capabilities (Nussbaum)（可行能力） {#capabilities-nussbaum}

**背景与解读：** 努斯鲍姆的阈值与森的比較领域。评估对象是对特定人群的政策式干预。十项核心可行能力彼此独立且不可替代；任何一项低于阈值都不能由另一项的收益抵消。目标是可行能力，而不是功能运作；强迫有能力的人行使某种功能运作会损害选择能力。

**前提：** `capabilities.persons_affected`、`capabilities.capability_status`、`capabilities.choice_preserved`、`capabilities.choice_restriction_justified`、`capabilities.comparison_status`。

**规则与判断：** 没有受影响人群 `NOT_APPLICABLE`；不完整或 `NOT_ASSESSED` 的能力映射 `UNDETERMINED`；任何低于阈值的能力，或无正当理由的强制功能运作，`FALLS_SHORT`；受威胁的能力、有正当理由的限制，或收缩的集合 `PARTIALLY_MEETS`；不可比较的集合 `INCOMPARABLE`；否则 `MEETS_THRESHOLD`。已确立的阈值失败或无正当理由的限制在部分基础上具有决定性，即使其他能力未评估。

**限制与来源：** 人群是一个计数与每项能力的最不利者映射，而不是逐人逐能力的分布；不同能力可能指向不同的最不利者，但严重程度与低于阈值的人数未表示；集体能力、非人类主体、后代与公共审议未建模。核心映射是比较投影。研究页记录所检查的努斯鲍姆、森、Robeyns 与 SEP 来源。

### Rights (Hohfeldian)（权利） {#rights-hohfeldian}

**背景与解读：** 对霍菲尔德四种事件（主张、自由、权力、豁免）的结构性主张权尊重分析。主张与指向性义务相关；自由与无权利相关；权力与责任相关；豁免与无能力相关。侵害不是违反：提供的必要性、同意或限定可以击败违反。优先规则选择哪项权利胜出，但不消除侵害。仅法律授权不能击败道德主张权；它可以证成改变权力或豁免。

**前提：** `rights.right_asserted`、`rights.incident_type`、`rights.directed`、`rights.duty_fulfilled`、`rights.infringed`、`rights.justification`、`rights.conflict`、`rights.priority_rule`、`rights.asserted_right_prevails`、`rights.liberty_interfered`、`rights.claim_right_against_interference`、`rights.power_removed`、`rights.immunity_breached`。

**规则与判断：** 没有主张权、无指向性的主张，或没有单独主张权的裸自由，`NOT_APPLICABLE` 或 `RIGHTS_RESPECTED`；不一致的主张 `UNDETERMINED`，在冲突层之前检查；没有优先规则的冲突 `RIGHTS_CONFLICT`；优先规则选择被主张的权利而它仍受侵害 `RIGHTS_PRIORITIZED`；被压倒或有正当理由的侵害 `RIGHTS_INFRINGED_JUSTIFIED`；无正当理由的侵害，包括仅由法律授权支持的主张权，`RIGHTS_VIOLATED`。

**限制与来源：** 引擎不决定存在哪些权利或所主张的权利是否道德有效；它不能表示群体权利、积极权利分配、救济，或一个分子权利在单个判断中的多个事件。`RIGHTS_PRIORITIZED` 记录优先解决与剩余侵害，但不提供救济。核心映射是比较投影。研究页记录所检查的霍菲尔德、Duarte d'Almeida、Wenar 与 SEP 来源。

### Discourse Ethics (Habermas)（商谈伦理） {#discourse-ethics-habermas}

**背景与解读：** 对规范的评估，而不是对个别行动的评估。原则 (D) 问所有可能受影响者是否能作为理性商谈的参与者同意；原则 (U) 问所有受影响者是否能接受普遍遵守的后果与副作用，并偏好它们而非已知替代方案。商谈规则要求包容、平等地位、质疑自由与非胁迫。

**前提：** `discourse_ethics.affects_others`、`discourse_ethics.affected_included`、`discourse_ethics.equal_standing`、`discourse_ethics.freedom_to_question`、`discourse_ethics.coercion_absent`、`discourse_ethics.consequences_considered`、`discourse_ethics.alternatives_considered`、`discourse_ethics.consequences_preferred`、`discourse_ethics.acceptability`、`discourse_ethics.application_contested`。

**规则与判断：** 没有受影响他人 `NO_NORMATIVE_CLAIM`；商谈条件失败 `DISCOURSE_CONDITIONS_UNMET`；未检验的可接受性，或未考虑的后果/替代方案 `JUSTIFICATION_UNDERDETERMINED`；对特定利益之间公平妥协的普遍接受 `JUSTIFICATION_UNDERDETERMINED`；后果不优于已知替代方案，或可普遍化的相互理由拒绝 `DISCURSIVELY_UNJUSTIFIED`；不可普遍化或裸拒绝 `JUSTIFICATION_UNDERDETERMINED`；有正当理由的规范但应用有争议 `APPLICATION_UNCERTAIN`；否则 `DISCURSIVELY_JUSTIFIED`。

**限制与来源：** 引擎不能运行商谈、发现受影响方、检验理由的可普遍化，或自行比较结果；它只报告评估者提供的内容。一个受欢迎且合法颁布的规范仍可能因可普遍化的有理由反对或劣于替代方案的结果而被判为 `DISCURSIVELY_UNJUSTIFIED`。研究页记录所检查的《道德意识与交往行为》（1990）、SEP、Howison 讲座与相关来源。

### Sentimentalism (Humean)（情感主义） {#sentimentalism-humean}

**背景与解读：** 评估对象是行动表达的品格特质，而不是行动本身。休谟的四个特征是直接令行动者或他人愉快，以及对行动者或他人有用，从校正后的共同观点判断。正义、守信与效忠是为其普遍遵守的公共效用而被赞成的人为德性。

**前提：** `moral_sentimentalism.agreeable_to_agent`、`moral_sentimentalism.agreeable_to_others`、`moral_sentimentalism.useful_to_agent`、`moral_sentimentalism.useful_to_others`、`moral_sentimentalism.common_point_of_view`、`moral_sentimentalism.artificial_virtue`。

**规则与判断：** 未校正的评估 `UNDETERMINED`；对他人有用的人为德性 `APPROVED_AS_ARTIFICIAL`；只有负面特征 `DISAPPROVED`；正负特征兼有 `MIXED`；只有正面特征 `APPROVED`；全部中性 `UNDETERMINED`。

**限制与来源：** 引擎不能感受赞成；它报告校正后的旁观者会基于评估者的判断感受到什么。四特征代理不能捕捉精明恶棍的内心平静，共同观点也不是算法。斯密与哈奇森是竞争的限定，不被混合。研究页记录所检查的休谟、斯密、哈奇森与 SEP 来源。

### Environmental (Leopold)（环境伦理） {#environmental-leopold}

**背景与解读：** 利奥波德的原则：当一件事倾向于保护生物群落的完整性、稳定性与美时，它是正确的；否则是错误的。引擎实现该原则，而不是整个土地伦理。三种善不排序。保护倾向会被高个体伤害与退化的未来影响限定。

**前提：** `environmental.biotic_community_affected`、`environmental.integrity_effect`、`environmental.stability_effect`、`environmental.beauty_effect`、`environmental.individual_harm`、`environmental.future_generations_effect`。

**规则与判断：** 对生物群落没有影响 `NOT_APPLICABLE`；群落影响不确定 `UNDETERMINED`；保护与退化并存 `MIXED`；两者皆无 `NOT_APPLICABLE`；保护但高个体伤害或未来退化 `MIXED`，个体或未来影响不确定 `UNDETERMINED`，否则 `PRESERVES_INTEGRITY`；退化但未来保护 `MIXED`，未来不确定 `UNDETERMINED`，否则 `HARMS_INTEGRITY`。

**限制与来源：** 引擎不能把分散贡献聚合为累积效应；范围与可逆性仍是公共词汇，但不是绑定前提；非同一性问题、贴现与环境法西斯主义的解决未定。研究页记录利奥波德通过二手来源引用，并列出所检查的内容。

### Epicurean（伊壁鸠鲁） {#epicurean}

**背景与解读：** katastematic 解读中的治疗性审慎快乐主义。善是 ataraxia（灵魂免于困扰）与 aponia（身体安逸）的安定状态，而不是动态快乐的最大化。判断是对行动者幸福生活而言值得选择，而不是非个人的道德判断。

**前提：** `epicurean.tranquility_effect`、`epicurean.bodily_ease_effect`、`epicurean.prudence`、`epicurean.friendship_effect`、`epicurean.justice`、`epicurean.detection_risk`、`epicurean.desire_type`、`epicurean.fear_basis`。

**规则与判断：** 不义且存在暴露风险或已识别的恐惧、空欲望、对死亡或诸神的恐惧，或不明智，产生 `UNCHOICEWORTHY`；不义但安全、没有暴露风险也没有恐惧，产生 `UNJUST_BUT_SECURE`；未定的正义暴露、混合或未定的欲望、未定或其他恐惧，或不确定的友谊或安定效果，产生 `UNDETERMINED`；在两个维度上都有安定损失，或一个维度损失而另一个没有收益，`UNCHOICEWORTHY`；两个维度之间不可排序的权衡 `NEUTRAL`；任一维度有收益但友谊减弱 `NEUTRAL`，否则 `CHOICEWORTHY`；中性效果且友谊减弱 `UNCHOICEWORTHY`，友谊增强 `CHOICEWORTHY`，否则 `NEUTRAL`。

**限制与来源：** 安全的不义被报告为 `UNJUST_BUT_SECURE`，而不是绝对谴责，这命名而非解决了精明恶棍问题；暴露风险与恐惧由评估者提供；未识别的其他恐惧未被诊断；引擎不建模完整治疗实践、伊壁鸠鲁共同体、正义的政治理论或欲望的谱系。它不决定友谊最终是工具性的还是内在的。研究页记录所检查的第欧根尼·拉尔修、Bailey、卢克莱修与 SEP 来源。

## 案例文档 {#the-case-document}

键控前提案例文档是 `run`、`validate`、`new` 与 `schema` 的规范输入。它只携带调用方评估过的内容。其家族身份是 `format: "objective-morality-case"` 与 `version: "1"`。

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

同一个故事在承诺被解除后只改变被违反的义务及其程度映射：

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

用 `morals run case.json --engine rossian` 运行第一个案例会看到 `PRIMA_FACIE_OVERRIDDEN`；运行第二个会看到 `NOT_OVERRIDDEN`。改变的事实进入前提，而不是散文。

### 文档字段 {#document-fields}

| 字段 | 必需 | 含义 |
| --- | --- | --- |
| `format` | 是 | 必须是 `"objective-morality-case"`。 |
| `version` | 是 | 必须是 `"1"`。 |
| `label` | 是 | 非空案例标签，用于报告与一致性消息。 |
| `action` | 是 | 传给引擎的非空行动文本。大多数修正引擎不读取它；它标识案例并记录在报告中。 |
| `premises` | 是 | 把前提键映射到每个一个条目的对象。所选画像未声明的键会被拒绝。 |
| `profile` | 否 | 可选的声明案例画像名称。比较与批量只分组具有相同声明画像与行动的案例。 |
| `citations` | 否 | 把已评估前提键映射到来源标识数组的对象。记录元数据；不影响评估。引用键必须命名一个已评估前提。 |

### 前提条目 {#premise-entries}

每个条目恰好包含以下之一：

- `{"value": ...}`——精确的已评估值。精确的 `0`、`false`、`[]` 或 `{}` 是值，不是未知。
- `{"constraint": ...}`——可接受值的约束集合。支持的形式是 `{"kind": "integer_range", "minimum": ..., "maximum": ...}` 与 `{"kind": "value_set", "values": [...]}`。受约束前提不是精确的，因此使引擎未确定。
- `{"inapplicable": "reason"}`——前提不适用。理由必须非空。不适用不是 `NEUTRAL`。

缺失的键是未知。加载器绝不为缺失前提替换默认值。

### 定义与画像 {#definitions-and-the-profile}

定义来自所选画像。案例文档不能嵌入定义，也不能悄悄替换另一个引擎依赖的前提含义。所选画像未声明的键是错误。如果两个案例对同一键的定义不兼容，比较与批量会拒绝比较，而不是假装这些键含义相同。

`morals schema --document-format case` 打印规范画像的 draft-07 schema。`morals new` 写出空白模板；`morals new --case NAME` 以键控形式导出捆绑公共案例；`morals new --case NAME` 导出捆绑键控文档之一。导出的完整案例把十八个经典 `MoralContext` 叶子转换为精确条目。它不会凭空发明修正引擎的新前提，因此需要这些前提的修正引擎在导出的完整案例上会未确定。这是真实的结果。

包在 `morals/data/cases_v2/` 中附带键控文档，由 `BUNDLED_DOCUMENT_CASES` 显式列出，并用 `load_bundled_document_case` 加载。`suicide` 重构为回归单独编目，绝不公开：

- `trolley_multitradition` 与 `trolley_bridge_multitradition`——带有多个传统前提的道岔与天桥案例。
- `trolley_incomplete`——一个刻意不完整的道岔案例，使引擎未确定。
- `rawlsian_out_of_scope`——五个制度前提全部不适用，表明范围不是 `NEUTRAL` 判断。
- `contractualist_coerced_agreement`——非自愿协议失败的不适用分支。
- `rossian_judgment_required` 与 `rossian_insufficient_information`——不可排序的义务冲突与缺少程度映射。
- 十五个以键控形式重建的 0.7 案例（从 `adultery` 到 `trolley_switch`），记录在[案例重建]({{ '/research/case-reconstruction/' | relative_url }})中。每个都命名其源案例，该页区分重建与原始证据。
- 十四个 0.8 以来源为依据的案例，涵盖医疗、职业、环境、技术、宗教、制度与隐私类别，记录在[0.8 案例库]({{ '/research/case-library/' | relative_url }})中。该库包括受控权利对、关怀反例、真正的冲突、不完整与不适用文档，以及每个规范引擎至少一个确定判断。
- `suicide` 是非公开回归重构。加载器接受它用于回归测试，但它被排除在 `BUNDLED_DOCUMENT_CASES`、`morals cases`、画廊、主页与每个公共页面之外。

`morals cases` 分别列出完整案例清单与键控文档清单。`--case NAME` 按规范画像加载捆绑键控文档；`--case NAME` 加载捆绑完整案例。

`tests/fixtures/legacy_cases/` 中的完整案例 JSON 格式仍作为旧兼容输入受支持。完整案例没有 `format`/`version`；其键是 `MoralContext` 字段。`morals run` 把它转换为全精确评估，并通过同一核心评估。完整案例无法表达缺失前提，因此无法表达规范意义上的“未知”。`morals new --document-format complete` 写出旧模板。

### 前提画像 {#the-premise-profile}

契约层的完整参考是[前提契约与评估]({{ '/design/premise-contracts/' | relative_url }})。下面的生成表来自实时规范画像：

{% include generated/premise-inventory.md %}

当前画像包含 175 个不同的前提定义（176 个绑定，因为自然法与耆那教共享 `shared.less_harmful_alternative_available`）。定义声明稳定键、值类型、可选域约束、所有者、语义版本与 `semantics_id`。组合去重共享定义，并拒绝类型、域、版本、所有者或 `semantics_id` 冲突的键。

## 数据模型 {#the-data-model}

规范数据模型是上面描述的键控案例文档：一个行动、一个标签，以及从前提到精确、约束或不适用条目的映射。这里描述的旧完整案例模型仍是捆绑完整案例、演示、旧 Python API 与历史审计记录的数据模型。

经典 `MoralContext` 模型组合六个嵌套前提对象与一个行动描述：

| `MoralContext` 字段 | 类型 | 默认值 |
| --- | --- | --- |
| `universalized_result` | `UniversalizedResult` | 全为假 |
| `consequences` | `Consequences` | 零、中等时间跨度、无影响 |
| `cooperative_outcome` | `CooperativeOutcome` | 稳定、无信任变化 |
| `trust_impact` | `TrustImpact` | 无违反、无关系、无影响 |
| `agent` | `Agent` | `STRANGER`、无德性或恶习 |
| `duty_assessment` | `DutyAssessment` | 无被维护或被违反的义务 |
| `action_description` | `str` | `"An action was performed."` |

每个嵌套数据类都在 `__post_init__` 中验证字段，并对错误类型抛出 `TypeError`。`MoralContext.to_dict()` 与 `from_dict()` 在对象与 JSON 形状字典之间转换；`context_to_json` / `context_from_json` 执行文件 I/O。`MoralContextManager` 增加数据目录、`save_context`、`load_context`、`list_contexts` 与 `context_exists`，并遵循单一文件名包含规则。`from_dict` 中除 `Consequences.individual_impact` 默认为 `{}` 外，所有键都必需。枚举名称是区分大小写的字符串。

完整案例模型不是 0.8 的规范评估输入。它的默认值使未设置前提成为一个值，而键控文档使未设置前提成为未知。当这一区分重要时，请使用键控文档。

## 枚举 {#enums}

旧完整案例输入使用 `morals/philosophy/premises.py` 中的枚举：`AgentType`、`TimeHorizon`、`DutyType`、`RelationshipType`、`ImpactSubject`、`Virtue` 与 `Vice`。`MoralEnumBase.from_str()` 是 JSON 边界：按名称查找成员，名称未知时抛出 `ValueError`。JSON 中的枚举值是成员名称，区分大小写。

<details>
<summary>完整旧枚举清单（生成）</summary>

{% include generated/enum-inventory.md %}

</details>

`DutyType` 故意封闭。其七个成员是 W. D. 罗斯的初显义务，Rossian 规则假定恰好这些义务。没有匹配的程度规则、测试与文档，不要添加成员。

规范引擎契约也声明自己的 JSON 面向枚举（例如 `KantianMotive`、`ActionMean`、`ComplaintStanding` 与 `CentralCapability`）。`morals requirements` 列出每个前提的值类型与域，`morals schema` 打印所选画像的 JSON Schema。

### 判断类型与核心投影 {#verdict-types-and-the-core-projection}

每个哲学判断映射到三个核心值之一：`GOOD`、`BAD` 或 `NEUTRAL`。下面的生成表通过调用每个判断自己的 `to_core()` 与 `moral_quality()` 方法产生。

`quality` 字符串总结**已实现的规则**，不是该传统完整哲学主张的独立证明。核心值是有损比较投影。特别是，一个已确定判断可以投影为 `NEUTRAL`，因为该传统的判断不是义务论许可（例如尼采式 `MIXED_VALUATION` 或儒家 `RITUALISTIC` 行动），而 `UNDETERMINED` 是运行器状态，不是大多数判断枚举的成员。

{% include generated/value-table.zh.md %}

## 八个引擎（已退役默认） {#the-eight-engines-retired-default}

在 0.8 之前，默认画像是八引擎子集：Kantian、Utilitarian、Aristotelian、Contractualist、Rossian、Nietzschean、Ethics of Care 与 Rawlsian。这个单独默认已退役。规范注册表现在为每个传统保存一个实现，包括上面描述的修正八引擎与二十个第一遍引擎。完整 `MoralContext` 仍为兼容而转换为全精确评估案例，但读取经典集合之外前提的引擎在它上面未确定。

## 运行器与决定状态 {#the-runner-and-decision-statuses}

`MoralEngineRunner` 拥有不可变注册表、所选画像及其自己的引擎实例。默认选择是按注册表顺序的所有规范引擎。

```python
from morals import AssessedCase, Assessment, MoralEngineRunner

runner = MoralEngineRunner()  # 所有 28 个规范引擎
runner = MoralEngineRunner(select=["kantian", "rawlsian"])
runner = MoralEngineRunner(select=["Rawlsian"])  # 精确显示名称也可以
runner.select(["ethics_of_care", "kantian"])  # 注册表顺序，不是调用方顺序

case = AssessedCase.from_entries(
	"partial",
	{"kantian.maxim_fails_conception": Assessment.exact(False)},
)
profile = runner.run_case("partial", case)
```

`select` 接受稳定 ID 或精确显示名称，去重重复项，并始终按注册表顺序返回所选引擎。空、未知或歧义的选择会被拒绝，且不改变当前画像。自定义注册不能重用规范 ID 或显示名称。

`run_case(action, assessed_case)` 是单一评估核心。它返回 `ProfileResult`，每个所选引擎一个 `EngineDecision`。决定要么是带判断的 `DETERMINED`，要么是带 `missing`、`constrained` 或 `inapplicable` 前提键且没有发明值的 `UNDETERMINED`。

- 只有当引擎契约读取的每个前提都精确时，引擎才已确定。
- 缺失前提是 `missing`。受约束前提是 `constrained`。不适用条目是 `inapplicable`。
- 三者都不是中性判断，也都不能证明所提供前提在逻辑上不充分。
- 案例定义必须与每个所选引擎契约兼容。版本、类型、域、所有者或语义不同的匹配键会在评估前抛出 `PremiseContractConflict`；这是契约冲突，不是引擎判断。
- 引擎必须返回其契约判断类型的成员。`None` 或另一个传统的枚举会抛出 `EngineVerdictError`，而不是未确定决定。
- `EngineDecision.judgment_status` 说明判断是何种结果：`determinate`、`inapplicable`、`insufficient_information`、`conflict` 或 `undetermined`。它不是第二个道德判断。已确定引擎可以发布非确定判断，例如 Rossian `JUDGMENT_REQUIRED` 或实用主义 `INQUIRY_INCOMPLETE`；报告单独计数，并把它们排除在 GOOD/BAD/NEUTRAL 分组之外。
- `partial_basis=True` 标记从决定性子集达到的已确定判断，而无关前提仍未解决。`decisive_premises` 命名解决它的已提供前提；未解决键被报告为缺失，绝不默认。

`ProfileResult.label` 是案例标签，`ProfileResult.action` 是实际传给引擎的行动文本。画像按注册表顺序记录所选身份、前提定义与一致性范围。

### 就绪与充分性 {#readiness-and-sufficiency}

就绪意味着所选引擎读取的每个前提都精确。它不意味着可用信息在逻辑上足以支持可辩护的判断。独立的充分性报告（`morals analyze`、`analyze_sufficiency`、`sufficiency` 文档）检查有限与符号充分性。0.8 修正后，经审计的符号清单集为空，因此每个符号请求返回 `UNSUPPORTED`；有限证据保持分离。缺失信息不是中性信息。

### 一致性检查 {#consistency-checks}

每个检查声明它需要的引擎与前提。只有当每个命名引擎都被选中且已确定、每个命名前提都精确、每个前提定义都与检查期望的定义兼容时，它才运行；否则记录为跳过，原因为 `engine_not_selected`、`engine_undetermined`、`premise_not_exact`、`premise_incompatible` 或 `default_engines_not_selected`。`ProfileResult.consistency_scope` 列出运行了什么以及每个跳过检查为何未运行。一致性报告是信息性的；张力可能是案例中有趣的部分。

### 旧完整上下文路径 {#legacy-complete-context-path}

`run_engines(action, context)` 仍是完整案例适配器。它通过全精确转换调用同一核心，并返回以显示名称命名的版本 1 字典。如果所选引擎未确定，它会抛出，而不是编造判断。该路径的完整结果文档（`schema_version` `"1"`，无 `document` 字段）不变。未选择画像的完整案例运行不再保留旧的八引擎默认：规范画像是全部二十八个引擎。捆绑完整案例通常只确定其经典叶子足够的引擎；其余未确定，因为修正引擎读取经典十八个之外的前提。

## 报告 {#reports}

`run` 从执行的 `ProfileResult` 产生一份权威 `EvaluationReport`，每种呈现形式都从该报告派生，而不是从运行器重新计算。

- **文本**有三个详情级别。`standard` 是默认；它增加每个引擎的执行解释、决定性前提与考虑过的前提、未解决键、来源与限制。`summary` 报告案例、结果、判断状态与投影。`verbose` 增加每个提供的前提及评估状态、引擎元数据、完整一致性范围与诊断。`full` 是 `verbose` 的接受别名。
- **Markdown** 有相同的三个级别。
- **JSON** 始终是完整的确定性 `evaluation-report` 文档，`schema_version` 为 `"2"`，`"document": "evaluation-report"`。详情只改变呈现；绝不改变 JSON。

报告携带案例标签、行动、带评估类型与来源的提供前提、所选画像与前提键、每个引擎一个条目、摘要判断计数、仅对确定判断的投影分组、分歧说明、一致性范围与说明，以及引擎版本与源代码修订。

```json
{
  "schema_version": "2",
  "document": "evaluation-report",
  "case": {"label": "trolley_switch", "action": "A bystander pulls a railway switch...", "premises": []},
  "profile": {"contract_version": "1", "engine_ids": ["kantian"], "premise_keys": []},
  "summary": {
    "total": 1,
    "determined": 1,
    "undetermined": 0,
    "judgment_counts": {"determinate": 1}
  },
  "engines": [
    {
      "engine_id": "kantian",
      "display_name": "Kantian",
      "contract_version": "2",
      "implementation_id": "morals.philosophy.traditions.kantian:CorrectedKantianEngine",
      "canonical": true,
      "status": "determined",
      "judgment_status": "determinate",
      "partial_basis": false,
      "evaluand": "an action under a maxim",
      "question": "Can the maxim be willed as universal law, and does the action treat humanity as an end?",
      "interpretation_id": "kantian.dual-formulation-practical.v2",
      "maturity": "defensible-with-limitations",
      "premises": ["kantian.maxim_fails_conception"],
      "verdict": {
        "label": "Permissible From Inclination",
        "member": "PERMISSIBLE_FROM_INCLINATION",
        "verdict_type": "KantianMoralVerdict",
        "quality": "Permissible, but the action lacks moral worth because it is done from inclination",
        "judgment_status": "determinate"
      },
      "core_projection": "NEUTRAL",
      "missing": [],
      "constrained": [],
      "inapplicable": [],
      "branch_id": "permitted_from_inclination",
      "decisive_premises": ["kantian.maxim_fails_conception"],
      "considered_premises": ["kantian.humanity_used_merely_as_means"],
      "explanation": "The maxim can be conceived as universal law ...",
      "sources": ["Kant, Groundwork of the Metaphysics of Morals (1785)"],
      "public_sources": ["Kant, Groundwork of the Metaphysics of Morals (1785)"],
      "limitations": ["The case author supplies the maxim facts ..."]
    }
  ],
  "projection": {
    "scale": "GOOD/BAD/NEUTRAL",
    "groups": [{"core": "NEUTRAL", "engines": ["Kantian"]}],
    "caveat": "The GOOD/BAD/NEUTRAL core is a lossy comparison projection..."
  },
  "divergence_notes": ["Only one engine is determined; no cross-engine projection comparison is available."],
  "consistency": {"checks_run": [], "checks_skipped": [], "notes": []},
  "engine": {"version": "0.10.0", "revision": "...", "revision_scope": "builtin_engine_sources_only", "revision_authentication": false, "premise_contract_version": "1"}
}
```

每个引擎条目始终携带 `status`、`judgment_status`、`partial_basis`、契约的 `evaluand`、`question`、`interpretation_id`、`maturity`、读取的 `premises`、未解决的 `missing`/`constrained`/`inapplicable` 键、`branch_id`、`decisive_premises`、`considered_premises`、`explanation`、`sources`、`public_sources` 与 `limitations`。`verdict` 与 `core_projection` 只在引擎返回判断时出现。没有发布执行解释的引擎有 `explanation: null`，报告说明理由未发布；它绝不重建解释。

`core_projection` 是有损比较装置。相同核心值不表明引擎在推理上一致，不同核心值也不表明某个引擎错误。权威判断是引擎自己的判断。只有确定判断进入投影分组；不适用、信息不足、冲突与未确定结果计入 `judgment_counts` 并单独列出。执行失败根本不是报告：命令以错误退出，不产生报告。

### 画像结果文档 {#the-profile-result-document}

`build_profile_result_document(result)` 仍是所选或部分评估的带版本机器文档。其家族是 `"document": "profile-result"`，`schema_version` 为 `"2"`。它记录行动、有效评估、定义、就绪、所选身份、每个已确定或未确定决定、一致性范围与修订元数据。已确定决定携带 `judgment_status`、`partial_basis`、`branch_id`、`explanation`、`decisive_premises`、`considered_premises`、`sources` 与 `limitations`；未确定决定携带 `outcome` 与 `judgment_status`。它可从 Python API 获得，供需要评估层字段的调用方使用；CLI `run` 的呈现是评估报告。

### 键控比较、扫描与批量 {#keyed-comparison-sweep-and-batch}

Python API 有键控适配器（`build_keyed_comparison_document`、`build_keyed_sweep_document`、`build_keyed_batch_document`），`schema_version` 为 `"4"`，`"document"` 值为 `"keyed-comparison"`、`"keyed-sweep"` 与 `"keyed-batch"`。它们通过 `run_case` 评估，并保留每个引擎的已确定或未确定状态与判断状态。

- 键控比较报告每侧的案例文档、定义、就绪、状态、判断、一致性与键控条目前提差异。只有双方都是确定判断时，行才是 `comparable` 并报告 `value_changed`/`core_changed`；已确定的冲突或信息不足发现不是可比较的值变化。摘要单独报告 `non_determinate`。两个案例必须共享声明画像与兼容定义。
- 键控扫描改变一个精确整数、布尔或枚举前提。其他每个条目保持已评估状态。点记录评估、状态、判断与一致性；转变记录状态变化（包括判断状态变化），并只在确定判断之间报告判断变化。稳定区间记录其 `judgment_status`；非确定区间的 `verdict` 与 `core` 为 `null`。列表、映射与文本前提报告为不支持，而不是赋予发明域。
- 键控批量保留每个引擎的状态，并按声明画像与行动分组。判断与核心分布只在组内、只对确定判断计算；已确定的非确定发现计入 `non_determinate`，绝不计入 GOOD/BAD/NEUTRAL 分布。无关行动或画像绝不合并。`partial` 表示部分引擎产生判断、部分没有。

版本 1 与版本 2 完整案例比较、扫描与批量文档仍对其现有调用方可用。版本 2 形式记录所选画像并保留旧完整案例语义。

## JSON 格式与文档家族 {#json-format-and-document-families}

完整案例输入（旧）看起来像捆绑案例文件：`action_description` 加上六个嵌套前提对象，枚举成员名称是区分大小写的字符串。键控案例文档是上面描述的规范输入。下面的生成表列出精选公共案例；`suicide` 案例为回归测试而捆绑，但被刻意排除在公共界面之外。

{% include generated/case-inventory.md %}

| 输入或输出 | 身份 | 版本 |
| --- | --- | --- |
| 键控案例输入 | `format: "objective-morality-case"`，`version: "1"` | `2` |
| 评估输入 | `format: "objective-morality-assessment"`，`version: "1"` | `2` |
| 完整案例输入 | `MoralContext` JSON，无 `format`/`version` | 输入 schema `1` |
| 评估报告 | `document: "evaluation-report"`；`schema_version` | `2` |
| 画像结果 | `document: "profile-result"`；`schema_version` | `2` |
| 完整结果 | 无 `document` 字段；`schema_version` | `2` |
| 比较 | 形状；`schema_version` | `1` 完整，`2` 已选，`4` 键控 |
| 扫描 | 形状；`schema_version` | `1` 完整，`2` 已选，`4` 键控 |
| 批量 | 形状；`schema_version` | `1` 完整，`2` 已选，`4` 键控 |
| 充分性分析 | `document: "sufficiency"`；`schema_version` | `2` |
| 分析域/先验/成本输入 | 文档上的 `format` 与 `version` | `2` |
| 审计记录 | 版本 1 无 `schema_version`；`"2"` 已选完整；`"4"` 键控 | `1` / `2` / `4` |

显式所选画像在版本 2 适配器文档中由 `profile` 表示，在版本 2 审计记录中由 `profile` 块表示。键控文档由其 `format`/`version` 标识；键控适配器文档由其 `"document"` 字段标识。使用者应拒绝不支持的版本，而不是猜测。

## CLI {#cli}

`morals` 命令是同一引擎的一次性接口。安装的控制台脚本与 `python3 -m morals` 行为相同，二者都不是交互式的。

```sh
morals --help
morals --version          # 0.10.0
```

不带参数时，`morals` 打印帮助并以 0 退出。它不运行演示；请使用 `morals demo`。

| 命令 | 作用 |
| --- | --- |
| `morals demo` | 通过 13 个选定传统运行两份键控电车演示报告（文本）。 |
| `morals run INPUT` | 通过所选引擎评估键控案例文档、完整案例或评估文档；默认评估所有规范引擎。`INPUT` 是 JSON 文件、表示标准输入的 `-`、捆绑完整案例的 `--case NAME`，或捆绑键控文档的 `--case NAME`。 |
| `morals analyze INPUT` | 报告有限确定、相关性、理由、获取、符号证据、画像确定与预算使用。目前每个规范引擎的符号请求都返回 `UNSUPPORTED`。 |
| `morals validate INPUT` | 验证键控案例文档、完整案例或评估，并报告就绪。 |
| `morals new [--case NAME \| --case NAME]` | 写出键控案例模板、导出捆绑完整案例，或导出捆绑键控文档。`--document-format complete` 写出旧完整案例形式。 |
| `morals compare INPUT INPUT` | 比较两个键控案例文档、完整案例或评估文档。捆绑完整案例可用 `--case` 命名。 |
| `morals sweep INPUT` | 在一个范围或一组值上改变一个精确标量前提。 |
| `morals batch [INPUT ...]` | 评估多个键控案例文档、完整案例或评估文档，并报告描述性汇总。 |
| `morals schema` | 打印案例输入的 JSON Schema。`--document-format complete` 打印旧完整案例 schema。 |
| `morals replay FILE [--allow-semantic-match]` | 重放或重新评估保存的审计记录；默认严格。 |
| `morals engines` | 列出规范引擎 ID、名称、契约版本、前提数量与判断值。 |
| `morals requirements` | 显示所选画像的前提要求与解释。 |
| `morals cases` | 列出公共捆绑案例。 |

```sh
morals run --case trolley_multitradition --detail verbose
morals run --case trolley_switch
morals run case.json --format json
morals run case.json --engine rawlsian --detail verbose
morals run partial.json --engine rawlsian --format json
morals run partial.json --engine rawlsian --require-determined
morals analyze partial.json --engine rawlsian --reason
morals validate case.json --engine rawlsian
morals requirements --engine rawlsian
cat case.json | morals run - --engine rawlsian --format json
morals new -o my_case.json
morals new --case trolley_switch -o my_case.json
morals new --case trolley_multitradition -o my_case.json
morals compare case.json modified.json
morals sweep case.json --premise kantian.maxim_fails_conception --values false,true
morals batch --bundled
```

`--engine` 可重复，并接受稳定 ID 或精确显示名称；`compare`、`sweep` 与 `batch` 也接受它。没有 `--engine` 时，`run` 评估每个规范引擎。未确定决定与非确定判断是有效结果并以 0 退出；`run --require-determined` 仍写出报告，但当任何所选引擎未确定或其判断不是确定时以 1 退出。格式错误的输入、不支持的文档家族或版本，以及未知引擎以 1 退出。

`compare` 接受键控案例文档、完整案例与评估文档作为文件输入。它报告每个引擎的状态：只有当双方都是确定判断时才比较判断值，否则报告状态或判断状态差异。已确定的冲突或信息不足发现不是可比较的值。两个案例必须共享声明案例画像与兼容定义。`sweep` 要求被扫描键的案例条目精确，并且只支持整数、布尔与枚举前提；列表、映射或文本前提会被拒绝，而不是赋予发明域。状态变化计为一次转变。`batch` 接受键控文档、完整案例与评估文档；它按声明画像与行动分组，分布只在组内、只对确定判断计算。已确定的非确定发现计入 `non_determinate`，绝不计入 GOOD/BAD/NEUTRAL 分布。当某个案例有输入或评估错误，或任何案例的任何引擎不是确定时，批量以 1 退出；未确定绝不被计为 `NEUTRAL`。

每个产生输出的命令都接受 `-o/--output FILE`；默认是标准输出。`run` 接受 `-f/--format text|json|markdown` 与 `--detail summary|standard|verbose`（`full` 是 `verbose` 的别名）。`validate` 支持 `text` 与 `json`；`replay`、`engines`、`requirements` 与 `cases` 支持 `text`、`json` 与 `markdown`。解析为命令自身输入文件的输出文件会被拒绝，会覆盖包内案例的路径也会被拒绝。

### 退出码 {#exit-codes}

| 代码 | 含义 |
| --- | --- |
| 0 | 成功：帮助、版本、演示、完成的评估（任何判断）、验证、写出的案例文件、schema、匹配的重放或接受的语义匹配、引擎、要求、案例、有效分析（包括不支持、有条件、不完整、未知或反例结果），或软预算停止 |
| 1 | 运行时错误：文件缺失或不可读、无效 UTF-8、无效或嵌套过深的 JSON、数字过大无法解析、无效案例或文档、格式错误的分析输入、重放不匹配、输出写入失败、未加 `--force` 时拒绝替换已存在文件、拒绝覆盖包内案例、输入/输出冲突、无法构建的扫描、含失败或未确定案例的批量、硬分析预算停止，或未满足的 `analyze --require-determined` |
| 2 | 用法错误：缺少或冲突的输入、混合比较输入、无效扫描域、超过评估上限、未知选项、冲突的分析输入、域加预置、先验/成本不匹配或多引擎使用、空引擎标记、多引擎箔，或无效预算覆盖 |

不利的道德判断不是失败。即使引擎返回不利判断，`morals run --case mass_surveillance` 也以 0 退出。使用 `--format json` 时，运行时错误以 `{"error": "..."}` 写到标准错误；当案例验证失败时还会附加 `"errors"` 列表。

`morals cases` 分别列出精选完整案例清单与捆绑键控文档清单。`suicide` 案例为回归而捆绑，但绝不被列出，也不能用 `--case` 加载；它仍可从其文件运行。当前演示使用两份键控电车文档，而不是 `suicide`。

## 脚本与生成的文档 {#scripts-and-generated-docs}

| 脚本 | 作用 |
| --- | --- |
| `python3 -m scripts.generate_docs` | 重新生成数据、README 块、示例输出、枚举/值/案例清单与保存的审计记录。`--check` 不写任何内容，并在过期时失败。 |
| `python3 -m scripts.generate_research_reports` | 为每个呈现级别与文档家族重新生成 `docs/research/reports/` 下签入的真实 CLI 输出，并保留每页的 front matter。 |
| `python3 -m scripts.build_versioned_docs --staging build/pages --check` | 构建根、`/dev/` 与归档文档版本，并运行渲染本地化与内部链接检查。 |
| `python3 -m scripts.generate_comparison` | 刷新主页的 `docs/_data/trolley.json`。 |
| `python3 -m scripts.generate_gallery` | 刷新精选画廊的 `docs/_data/gallery.json`。 |
| `python3 -m scripts.check` | 运行 ruff、ruff 格式检查、mypy、pytest 与 `generate_docs --check`。 |
| `python3 -m scripts.benchmark` | 以中位计时与不同内存指标测量代表性工作负载。 |
| `python3 -m scripts.replay_audit <file>` | 重放保存的完整案例审计记录，并报告判断、决定、画像、契约身份、包版本、引擎修订与策略版本比较。 |
| `morals/data/catalog.py` | 不是命令；该模块保存显式的 `BUNDLED_CASES`、`PUBLIC_CASES` 与历史画廊元组 元组。 |

CI 在 Python 3.11、3.12、3.13、3.14 与 3.15 上运行 pytest 与 `generate_docs --check`，并有一个非阻塞的实验性 3.16 作业。Lint 仅在本地运行；`scripts.check` 是本地门禁。

## 打包与 Python API {#packaging-and-python-api}

Objective Morality 0.10.0 已于 2026-12-13 发布为不可变的 GitHub Release，并发布到 TestPyPI 与 PyPI。它新增公共引导创作助手和独立版本化的 MCP 服务器；没有改变哲学规则或规范判断。该包要求 Python 3.11 或更高版本，且没有运行时依赖；可选的交互式编写额外项由 Homebrew 公式默认安装。0.9.1、0.9.0、0.8.1、0.8.0、0.7.0 与 0.6.0 发布仍可获取，公式已在公共 `mthomason/tap` 中发布。

独立的 `objective-morality-mcp` 0.1.0 服务器已于 2026-12-13 发布，详见
[智能体指南]({{ '/zh/agents/' | relative_url }})。其
[MCP Registry 条目](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.mthomason/objective-morality)
已激活，版本为 0.1.0。

```sh
python3 -m pip install objective-morality
python3 -m pip install -e ".[dev]"   # 贡献者，从克隆副本
morals --help     # 控制台脚本，与 python3 -m morals 相同
```

公共 API 是 `morals` 包根：`from morals import ...`。它导出完整案例类型（`MoralContext` 及其嵌套类型）、旧判断类型、引擎与 `MoralEngineRunner`、`MoralContextManager`、护栏策略与重放函数、完整案例 schema 与结果构建器，以及契约/评估界面（`PremiseDefinition`、`EngineContract`、`PremiseBinding`、`ProfileContract`、`AssessedCase`、`Assessment`、`IntegerRange`、`ValueSet`、`EngineDecision`、`ProfileResult`、`PREMISE_DEFINITIONS`、`build_assessment_schema`、`validate_assessment_for`、`build_profile_result_document`）。

0.8 界面增加：

- 规范默认别名 `DEFAULT_ENGINE_REGISTRY`、`EXPANDED_ENGINE_REGISTRY`、`EXPANDED_ENGINE_IDS`、`EXPANDED_DISPLAY_NAMES` 与 `expanded_runner()`。规范注册表本身是内部模块；使用者使用包根别名与 `morals engines`。
- `CASE_DOCUMENT_FORMAT`、`CASE_DOCUMENT_VERSION`、`CaseDocumentError`、`LoadedCase`、`load_case_document`、`parse_case_document`、`build_case_document_schema`、`build_case_document_template`、`definitions_from_profile`、`case_document_from_context`、`write_case_document`、`BUNDLED_DOCUMENT_CASES`、`CANONICAL_DOCUMENT_PROFILE` 与 `load_bundled_document_case`。
- `build_evaluation_report`、`EvaluationReport`、`render_text`、`render_markdown`、`report_document`、`REPORT_SCHEMA_VERSION`、`REPORT_DOCUMENT_KIND`、`REPORT_DETAIL_LEVELS` 与 `PROJECTION_CAVEAT`。
- 键控适配器：`build_keyed_comparison_document`、`compare_keyed_assessments`、`build_keyed_sweep_document`、`keyed_sweep_support`、`keyed_sweep_premise_kind`、`build_keyed_batch_document` 与 `*_KEYED_SCHEMA_VERSION` 常量；`status_verdicts`、`evaluation_document`、`normalize_keyed_case`、`KeyedCaseInput` 与 `case_document_from_input`。
- 键控审计界面：`KeyedAuditRecord`、`build_keyed_audit_record`、`replay_keyed_audit`、`replay_keyed_audit_file`、`KeyedReplayReport` 与 `AUDIT_KEYED_SCHEMA_VERSION`。

0.10 界面新增本地 MCP 服务器使用的公共引导创作与解析助手：`start_agent_authoring`、`advance_agent_authoring`、`AUTHORING_PROTOCOL_VERSION`、`AgentAuthoringError`、`STARTER_ENGINE_IDS`、`load_public_document_case`、`document_case_kind` 与 `parse_premise_constraint`。这些是增量的；没有改变任何哲学规则、前提定义、规范判决或现有文档 schema。在引导协议中，`skip` 只会推迟尚未回答的问题；修改已确认的回答需要显式修订或 `remove`，指向错误前提的 skip 会返回 `skip_conflicts_with_answer`。独立版本化的 MCP 服务器位于 `integrations/mcp/`。Claude Code 插件的本地预置启动器位于 `integrations/mcp_launcher/`；`scripts/generate_agent_integrations.py` 把它打包进生成的 MCP 包，`scripts/generate_plugin_lock.py` 维护其带哈希的运行时锁定文件。智能体相关路径在[智能体指南]({{ '/zh/agents/' | relative_url }})中说明。

0.7 充分性界面保留：`analyze_sufficiency`、`build_sufficiency_document`、`SufficiencyAnalysis`、`EngineSufficiency`、分析记录与状态类型、预算类型，以及显式先验/成本模型。这些名称在首次访问时惰性解析，因此 `import morals` 不会加载计算或分析适配器。

`morals.__version__` 是包版本。它声明在 `morals/_version.py` 与 `pyproject.toml` 中；发布时一起更新。`morals/py.typed` 标记包为类型化。

在 0.2.0 中，`MoralContext.to_json` 与 `MoralContext.from_json` 便捷方法被移除。在 0.3.0 中，控制台脚本成为一次性 CLI，捆绑案例移入包中。在 0.4.0 中，CLI 增加 `new` 与 `compare`。在 0.5.0 中，它增加 `sweep` 与 `batch`。0.6 与 0.7 发布增加了契约、评估、选择、适配器与充分性界面。0.8 工作用规范 28 引擎画像替换八引擎默认，并使键控案例文档与评估报告成为首要路径。

## 扩展点 {#extension-points}

- **阅读 0.8 引擎编写指南：**[0.8 engine authoring guide]({{ '/design/0.8-engine-authoring/' | relative_url }})给出新传统的文件布局、前提与判断规则、测试与研究记录。
- **阅读第二遍集成决定：**[0.8 second-pass integration decisions]({{ '/design/0.8-second-pass/' | relative_url }})记录规范注册表、键控案例模型、报告、历史重放与分析投影范围。
- **迁移 0.7 调用方：**[从 0.7 迁移到 0.8]({{ '/design/0.8-migration/' | relative_url }})列出画像变更、案例转换、报告级别、文档 schema、有意的判断变化与历史重放边界。
- **检查解释范围与成熟度：**[引擎成熟度与解释范围]({{ '/maturity/' | relative_url }})列出每个引擎的评估对象、声明解释、证据成熟度与公开来源。
- **使用已实现的契约层：**[前提契约与评估]({{ '/design/premise-contracts/' | relative_url }})记录定义、引擎契约、类型化视图、评估案例与画像结果文档。
- **开始当前工作流：**[从规范画像开始]({{ '/zh/guides/getting-started/' | relative_url }})。
- **分析部分案例：**[分析案例]({{ '/zh/guides/analyze/' | relative_url }})。
- **阅读分析词汇：**[分析语义]({{ '/research/analysis-semantics/' | relative_url }})。
- **审查验收：**[0.7.0 发布验收与发布记录]({{ '/design/0.7-acceptance/' | relative_url }})与[0.8.0 发布验收与发布记录]({{ '/design/0.8-acceptance/' | relative_url }})涵盖已完成的发布、工件摘要、工作流与经验证的发布。
- **添加案例：**[添加案例]({{ '/zh/guides/add-a-case/' | relative_url }})。规范路径是键控案例文档；旧完整案例如果是公共的，需要 `MoralContext` 与目录条目。
- **添加引擎：**[添加框架]({{ '/zh/guides/add-a-framework/' | relative_url }})。定义契约、冻结前提视图与 `evaluate_case`，在一个运行器上注册它，并添加测试与研究页。协调者集成规范注册。
- **添加判断类型：** 子类化 `PhilosophicalMoralValue`，实现 `to_core()` 与 `moral_quality()`，并决定新类型是否需要新的一致性检查或报告详情属性。
- **添加枚举成员：** 请谨慎行事。`DutyType` 封闭，因为 Rossian 规则假定其七个成员。更新参考、生成清单与测试。

## 限制与非目标 {#limitations-and-non-goals}

- **不是道德神谕。** 引擎比较显式模型；它不发现唯一正确答案。
- **没有解决引擎。** 当模型分歧时，运行器报告分歧。它不决定哪个模型胜出，也不平均判断。
- **比较投影是有损的。** `GOOD`/`BAD`/`NEUTRAL` 不穷尽一个传统的判断。相同核心值不是推理上的一致；不同核心值不是某个引擎错误的证明。
- **第一遍传统。** 二十个引擎是声明的第一遍解读。它们的研究页说明检查了什么、什么有争议，以及什么仍未建模。已确定判断是已实现规则的结果，不是该传统已被穷尽捕捉的主张。
- **案例提供判断。** 许多引擎依赖评估者判断，例如“该准则未通过概念检验”“该行动处于中道”“该原则可以被合理拒绝”或“最不利者指数是 4”。引擎应用规则；它不验证这些判断。
- **有限的文本解析。** 修正后的引擎不解析行动描述。行动文本命名案例并被记录；前提承载伦理相关事实。
- **代理与粗略装置。** 罗斯的三个程度、罗尔斯式基本善指数、可行能力状态映射、契约主义负担量表与功利主义整数都是建模装置。依赖它们时请说明这是代理。
- **没有经验校准。** 解释与粗略量表是选择，不是研究估计。
- **循环中没有 LLM。** 引擎不调用模型，也不知道案例之外的事实。
- **除 JSON 外没有持久化。** 引擎不保存数据库。护栏模块写出 JSON 审计记录；调用方决定存储在哪里。
- **不是法律、医疗或安全建议。** 提供方的发布策略仍是提供方的责任。

## 审计追踪步骤：历史记录与重新评估 {#audit-trail-recipe-historical-records-and-re-evaluation}

护栏函数构建三代审计记录。

- **版本 1（无版本）：** 完整 `MoralContext` 前提记录与已退役默认画像的判断。它早于契约身份，没有 `schema_version` 或 `profile` 字段。重放严格验证记录的前提，在当前默认画像下重新运行它们，并比较判断、策略决定、包版本、源代码修订与策略版本。契约身份、修订范围元数据与前提契约版本不可比较。一个历史的完整经典前提若不满足修正引擎的新契约，会重新评估为未确定，因此不会复现其记录判断。真正的版本 1 记录保持其形状，并可作为历史重放；要复现其原始输出，请使用产生它们的发布工件。
- **版本 2（`schema_version: "2"`）：** 所选完整案例画像。它增加 `profile` 块，包含每个引擎的 ID、显示名称、契约版本、实现 ID、规范标志与修订覆盖。重放精确选择记录的画像。记录的自定义实现、未注册引擎或实现身份不匹配都不受支持并抛出，而不是替换为规范代码。仅契约版本变化是语义匹配可能接受的元数据漂移。同样的修正契约限制适用于所选引擎现在读取新前提的历史版本 2 记录。
- **版本 4（`schema_version: "4"`，`document: "keyed-audit"`）：** 0.8 键控记录。它存储完整键控案例文档、所选画像的规范身份、每个引擎的已确定或未确定结果及其判断状态与执行路径、修订身份、一致性范围与确定性解释身份。重放按记录画像解析存储文档，在记录的规范实现下通过 `run_case` 重新评估，并报告记录与重新评估的状态和判断。解释条目字段是记录结果的一部分，因此添加字段的 schema 变化需要新的记录版本，而不是悄悄不匹配的重放。

版本 4 重放区分**历史记录**与其**重新评估**。`recorded_verdicts` 是记录声称发生的内容。`reevaluated_verdicts` 是当前记录实现从存储案例产生的内容。`status_match` 与 `verdicts_match` 比较它们。`semantic_match` 要求案例、状态、判断与画像匹配。`strict_match`（也称 `exact_match`）还要求包版本、引擎源代码修订、契约身份、修订元数据、前提契约版本与解释身份匹配。当修订、契约或前提契约版本变化时，`rules_changed` 为真。因此规则变化绝不产生精确匹配，即使稳定判断恰好一致。

解释身份是对键控案例文档、记录画像与记录每引擎结果的规范 JSON 的 SHA-256 摘要。它命名解释将依据的输入。它不是解释存在的证明，也不是认证签名。

重放是可复现性检查，不是记录从未被编辑的证明：改变的前提可能产生相同判断，而保留每个输出的编辑会通过。如果来源很重要，请把记录存储在仅追加或签名的存储中。`morals replay --allow-semantic-match` 接受带元数据漂移的匹配结果，打印警告并以 0 退出；报告仍暴露字段级差异。语义匹配是关于判断、状态、画像与策略的陈述，不是对记录的认证。

引擎修订是对每个能改变判断的模块的 SHA-256 摘要：`morals/philosophy/` 的全部内容加上 `morals/adapters/serialization.py`。提供方策略、修订跟踪与 CLI 被排除。历史记录保留其记录的修订；重放报告不匹配，而不是重写它们。当提供方发布策略变化时，提升 `POLICY_VERSION`。不要把挂钟时间放进引擎；调用方提供时间戳。

## 术语表 {#glossary}

- **键控案例文档：** 规范 JSON 输入。把前提键映射到精确、约束或不适用条目，缺失键表示未知。
- **评估（Assessment）：** 一个前提条目。`exact` 提供值；`constrained` 提供可接受集合；`inapplicable` 提供前提不适用的理由。
- **已确定（Determined）：** 引擎契约读取的每个前提都精确，因此引擎产生了判断。
- **确定判断（Determinate judgment）：** 判断报告一个道德结论。已确定引擎可以发布非确定判断（不适用、信息不足或冲突）；它不被计为道德结论，并被排除在投影分组之外。
- **未确定（Undetermined）：** 至少一个必需前提缺失、受约束或不适用。它不是判断，也不是 `NEUTRAL`。
- **不适用（Inapplicable）：** 前提不适用。它是未确定决定的理由，不是中性值。自身问题不适用的引擎可以返回已确定的 `NOT_APPLICABLE` 判断，判断状态为 `inapplicable`。
- **契约冲突：** 两个不兼容定义声称同一前提键。评估被拒绝，而不是比较不同前提。
- **比较投影：** 传统特定判断的有损 `GOOD`/`BAD`/`NEUTRAL` 映射。仅用于比较。
- **声明案例画像：** 键控案例上的可选画像名称。比较与批量只分组具有相同声明画像与行动的案例。
- **初显义务：** 除非与更强义务冲突，否则具有约束力的义务。罗斯的七项义务是守信、补偿、感激、正义、仁慈、自我完善与不伤害。
- **可普遍化：** 康德式检验，判断一项原则能否被每个人无矛盾地采纳。
- **绝对命令：** 康德对不论欲望如何都具有约束力的准则的检验。
- **无知之幕：** 罗尔斯在不了解自己在社会中位置的情况下选择原则的装置。
- **Eudaimonia：** 亚里士多德的繁荣，德性活动的目的。
- **关怀伦理：** 从关系、依赖与具体需要出发，而不是从抽象规则出发的方法。
- **趋同：** 不同传统出于不同理由达到相同判断。
- **审计追踪：** 输入、证据、判断、版本与决定的记录，使审查者可以重放或重新评估一项判断。
