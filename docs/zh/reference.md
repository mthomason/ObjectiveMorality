---
layout: landing
lang: zh-CN
locale: zh_CN
title: "项目参考"
description: "Objective Morality 的每一个部分：架构、数据模型、枚举、引擎、运行器、JSON、CLI、脚本、打包、扩展点、限制以及审计追踪。"
permalink: /zh/reference/
---

> **版本提示（0.8.0）。** 本页是 0.7 文档的翻译，描述八个引擎。准备好的 0.8.0 使用 28 引擎规范画像
> 与按前提键的案例文档。在翻译更新之前，请查阅[对应的英文页面]({{ '/reference/' | relative_url }})以获取 0.8.0 的权威说明。


# 项目参考 {#project-reference}

本页解释整个项目。当你想知道某个字段是什么意思、哪个模型读取它、一个判断如何产生，或者应当在哪里做修改时，就该读这一页。它假定你能阅读 Python，但不假定你以前见过这个仓库。

## 目录 {#contents}

- [项目是什么](#what-this-project-is)
- [设计原则](#design-principles)
- [仓库结构](#repository-map)
- [执行流程](#execution-flow)
- [数据模型](#the-data-model)
- [枚举](#enums)
- [八种引擎](#the-eight-engines)
- [0.6 前提、评估与选择](#premise-contracts-and-selection)
- [0.7 充分性分析](#sufficiency-analysis)
- [运行器](#the-runner)
- [JSON 格式](#json-format)
- [CLI](#cli)
- [脚本与生成的文档](#scripts-and-generated-docs)
- [打包与 Python API](#packaging-and-python-api)
- [扩展点](#extension-points)
- [限制与非目标](#limitations-and-non-goals)
- [审计追踪步骤](#audit-trail-recipe)
- [术语表](#glossary)

## 项目是什么 {#what-this-project-is}

Objective Morality 有两个目标。

1. **让道德分歧可检验。** 大多数哲学家并非在所有事情上都一致，但不同传统常常基于不同理由在某个特定案例上趋同。本项目让八种传统评估相同的结构化前提，因此学生可以追问它们在哪里趋同，以及哪个假设解释了一项分歧。
2. **给 AI 提供方一个可以指向的东西。** 应用可以在助手回答或行动之前调用引擎，把提供方自己的策略应用于判断，并保留一条审计记录，涵盖前提、判断、引擎版本、引擎修订、策略版本和决策。审查者随后可以重放该记录，把“引擎判断了这件事”与“提供方选择了这件事”区分开。

这里的“客观”并不意味着引擎发现了单一的道德真理。它意味着输入是明确的，规则是确定性的且可检查的，并且两个人可以复现同一个比较。

## 设计原则 {#design-principles}

- **明确的前提。** 大多数模型只读取结构化字段。Ethics of Care（关怀伦理）还会读取 `action_description` 中与关怀相关的关键词。改变的事实应当编码为改变的前提；两个措辞不同的用户问题可以复用同一个保存的案例，但改写案例描述就是不同的输入。
- **可复现性。** 相同的完整输入、引擎配置和引擎修订会产生相同的判断。重放检查记录的版本和输出；它并不证明记录从未被编辑。
- **独立的传统。** 每个引擎都是一个独立的模型，有自己的问题和词汇。运行器比较它们，而不是把它们平均成一个分数。
- **比较高于共识。** 一致是信息；分歧也是信息。一致性报告指出张力，而不把它们称为错误。
- **确定性的规则。** 给定相同的上下文和相同的引擎修订，判断就相同。没有网络，没有隐藏的模型调用，没有随机性。
- **可审计的记录。** 护栏模块记录前提、证据、判断、版本和决策，以便第三方可以重放它们。
- **人类判断保持可见。** 权重、前提、案例选择和发布策略都是选择。文档会说明这一点。

## 仓库结构 {#repository-map}

```text
ObjectiveMorality/
├── morals/                        The engine package
│   ├── README.md                  Package navigation and reading order
│   ├── __init__.py                Public API re-exports
│   ├── _version.py                Runtime version (keep in sync with pyproject.toml)
│   ├── philosophy/                The coded philosophy: no I/O, no policy
│   │   ├── premises.py            Input model: enums and frozen dataclasses
│   │   ├── values.py              Verdict types and GOOD/BAD/NEUTRAL mapping
│   │   ├── engine.py              EngineResult and MoralEngine abstraction
│   │   ├── runner.py              Runs the eight engines, consistency checks
│   │   └── traditions/            One file per ethical tradition
│   ├── application/               Provider policy
│   │   └── guardrail.py           Authorization policy, audit record, replay
│   ├── adapters/                  Serialization, schema, results, provenance
│   │   ├── serialization.py       JSON save/load manager
│   │   ├── schema.py              JSON Schema, template, and validator
│   │   ├── results.py             Versioned structured result document
│   │   ├── comparison.py          Versioned two-case comparison document
│   │   └── revision.py            Deterministic engine source hash
│   ├── data/                      Bundled cases and the public catalog
│   │   ├── catalog.py             BUNDLED_CASES, PUBLIC_GALLERY_CASES, ...
│   │   ├── cases.py               load_bundled_case, bundled_case_names
│   │   └── cases/                 The 15 bundled case JSON files
│   ├── cli/                       Command-line surfaces
│   │   ├── main.py                One-shot CLI: arguments and dispatch
│   │   ├── reporting.py           Text, Markdown, and JSON presentation
│   │   ├── demo.py                Nine-case demo (`morals demo`)
│   │   └── render.py              Human-readable demo output
│   ├── __main__.py                `python3 -m morals`
│   └── py.typed                   Typed-package marker
├── scripts/                       Generators, checks, and the replay CLI
├── docs/                          Jekyll site
├── tests/                         Pytest suite and regression fixtures
├── AGENTS.md                      Engineering standards for humans and agents
├── CLAUDE.md                      Imports AGENTS.md
├── pyproject.toml                 Packaging, ruff, mypy, pytest configuration
├── LICENSE                        MIT
├── CHANGELOG.md                   Development milestones and release notes
└── RELEASING.md                   Maintainer release procedure and versioning policy
```

## 执行流程 {#execution-flow}

```text
story
  → MoralContext (structured premises)
  → MoralEngineRunner.run_engines(action, context)
  → eight engines evaluate the same context
  → PhilosophicalMoralValue objects
  → EngineResult dictionary (value_obj, value_str, quality, core)
  → cli/render.display_results(), or
  → guardrail audit record → JSON → replay
```

## 数据模型 {#the-data-model}

`MoralContext` 是一个冻结的数据类（frozen dataclass）。它把六个嵌套前提与一个人可读的描述结合起来。每个嵌套前提也都是带有默认值的冻结数据类，因此调用者可以只提供某个特定论证用到的字段。

| `MoralContext` 字段 | 类型 | 默认值 | 含义 |
| --- | --- | --- | --- |
| `universalized_result` | `UniversalizedResult` | 全部为 false | Kantian（康德式）普遍化前提 |
| `consequences` | `Consequences` | 零值、中等时间跨度、无影响 | 后果主义与品格指标 |
| `cooperative_outcome` | `CooperativeOutcome` | 稳定、信任无变化 | 合作与社会信任前提 |
| `trust_impact` | `TrustImpact` | 无违背、无关系、无影响 | 关系与信任前提 |
| `agent` | `Agent` | `STRANGER`、无德性或恶习 | 谁行动了以及他们展现了什么品格 |
| `duty_assessment` | `DutyAssessment` | 没有履行或违反的义务 | Rossian（罗斯式）义务前提 |
| `action_description` | `str` | `"An action was performed."` | 人可读的标签；除关怀关键词外，模型不解析它 |

### `UniversalizedResult` {#universalizedresult}

| 字段 | 类型 | 默认值 | 含义 |
| --- | --- | --- | --- |
| `self_collapse` | `bool` | `False` | 普遍采纳会使该实践本身失效 |
| `contradiction_in_will` | `bool` | `False` | 理性行动者无法意欲普遍采纳 |

### `Consequences` {#consequences}

| 字段 | 类型 | 默认值 | 含义 |
| --- | --- | --- | --- |
| `net_flourishing` | `int` | `0` | 对人类繁荣的总体影响 |
| `net_utility` | `int` | `0` | 时间折现之前对福祉的总体影响 |
| `power_expression` | `int` | `0` | 用于能动性与生命肯定（life-affirmation）的尼采式指标 |
| `time_horizon` | `TimeHorizon` | `MEDIUM` | 估计向前看多远 |
| `individual_impact` | `dict[ImpactSubject, int]` | `{}` | 按主体划分的影响；正数有帮助，负数有害 |

`effective_utility()` 应用时间跨度：`SHORT` 保留原值，`MEDIUM` 乘以 0.8，`LONG` 乘以 0.6，并截断为整数。

### `CooperativeOutcome` {#cooperativeoutcome}

| 字段 | 类型 | 默认值 | 含义 |
| --- | --- | --- | --- |
| `stable` | `bool` | `True` | 合作是否保持稳定 |
| `societal_trust_change` | `int` | `0` | 正数增强信任，负数削弱信任 |

### `TrustImpact` {#trustimpact}

| 字段 | 类型 | 默认值 | 含义 |
| --- | --- | --- | --- |
| `breach` | `bool` | `False` | 信任是否遭到违背 |
| `relationships_affected` | `list[RelationshipType]` | `[]` | 行动触及了哪些关系 |
| `impact_type` | `list[RelationshipImpact]` | `[]` | 它如何触及这些关系 |

### `Agent` {#agent}

| 字段 | 类型 | 默认值 | 含义 |
| --- | --- | --- | --- |
| `agent_type` | `AgentType` | `STRANGER` | 行动者的角色或关系 |
| `virtues` | `list[Virtue]` | `[]` | 表现出的正面品格特质 |
| `vices` | `list[Vice]` | `[]` | 表现出的负面品格特质 |

### `DutyAssessment` {#dutyassessment}

| 字段 | 类型 | 默认值 | 含义 |
| --- | --- | --- | --- |
| `duties_upheld` | `list[DutyType]` | `[]` | 行动所履行的 Rossian（罗斯式）义务 |
| `duties_violated` | `list[DutyType]` | `[]` | 行动所违反的 Rossian（罗斯式）义务 |

### 校验与序列化 {#validation-and-serialization}

每个数据类都在 `__post_init__` 中校验自己的字段，并在类型错误时抛出 `TypeError`。`MoralContext.to_dict()` 与 `from_dict()` 在对象和 JSON 形状的字典之间转换。`to_json(path)` 与 `from_json(path)` 执行文件 I/O。`MoralContextManager` 封装文件操作：

```python
from morals import MoralContextManager

manager = MoralContextManager("moral_data")
case = manager.load_context("library_shift")
manager.save_context(case, "my_library_shift")
print(manager.list_contexts())  # sorted names without .json
print(manager.context_exists("library_shift"))
```

`from_dict` 中除 `Consequences.individual_impact` 外所有键都是必需的，后者默认为 `{}`。在 JSON 中，枚举名称是区分大小写的字符串。

15 个捆绑案例随包发布在 `morals/data/cases/` 中，因此无论当前工作目录如何，都能从已安装的 wheel 加载。`load_bundled_case(name)` 返回一个 `MoralContext`，`bundled_case_names()` 列出它们。它只接受捆绑案例名称：路径、带路径分隔符或 `..` 的名称，以及显式目录之外的任何名称都会抛出 `ValueError`。`MoralContextManager` 仍用于可写目录：演示和示例会写入它们在运行时创建的 `moral_data` 文件夹。

## 枚举 {#enums}

引擎使用枚举而不是松散字符串，这样拼错的义务或关系会尽早失败。`MoralEnumBase.from_str()` 是 JSON 边界：它按名称查找成员，并在名称未知时抛出 `ValueError`。

<details>
<summary>完整成员清单（生成的）</summary>

{% include generated/enum-inventory.md %}

</details>

`DutyType` 是有意封闭的。它的七个成员是 W. D. Ross 的 prima facie duties（初始义务），而 Rossian 权重恰好假定这些义务。不要在没有匹配权重、测试和文档的情况下添加成员。

### 判断类型与核心映射 {#verdict-types-and-the-core-mapping}

每个哲学判断都映射到三个核心值之一：`GOOD`、`BAD` 或 `NEUTRAL`。下面生成的表格通过调用每个判断自身的 `to_core()` 与 `moral_quality()` 方法产生。本表统一使用“自制”翻译亚里士多德的 Continent，指行动正确但欲望错误的自制状态。

{% include generated/value-table.zh.md %}

## 八种引擎 {#the-eight-engines}

每个引擎都继承 `MoralEngine`，在类型化前提视图上实现 `evaluate_case(action, premises) -> PhilosophicalMoralValue`；继承的 `evaluate(action, context)` 是完整上下文兼容路径。引擎注册表顺序是稳定的：Kantian、Utilitarian、Aristotelian、Contractualist、Rossian、Nietzschean、Ethics of Care、Rawlsian。

### Kantian（康德式） {#kantian}

**问题：** 每个人都能无矛盾地按照这条原则行动吗？

**读取：** `universalized_result.self_collapse`、`universalized_result.contradiction_in_will`。

**规则：** 如果任一标志为 true，返回 `IMPERMISSIBLE`；否则返回 `PERMISSIBLE`。

**核心：** Impermissible（不可允许）是 `BAD`；Permissible（可允许）是 `GOOD`。

**示例：** 在捆绑的前提中，电车转轨案例通过该项检验；天桥案例未通过。

### Utilitarian（功利主义） {#utilitarian}

**问题：** 在给定时间跨度内，对福祉的净影响是什么？

**读取：** `consequences.effective_utility()`。如果该值为零，则回退到 `consequences.net_flourishing`。

**规则：** 正数 → `PERMISSIBLE`；负数 → `IMPERMISSIBLE`；零 → `NEUTRAL`。

**核心：** Permissible `GOOD`，Impermissible `BAD`，Neutral（中性）`NEUTRAL`。

**注意：** 时间折现作用于 `net_utility`；回退到 `net_flourishing` 时不应用第二次折现。

### Aristotelian（亚里士多德式） {#aristotelian}

**问题：** 行动和行动者的倾向说明了他们什么样的品格？

**读取：** `consequences.net_flourishing`、`consequences.time_horizon`、`consequences.effective_utility()`、`cooperative_outcome.stable`、`agent.virtues`、`agent.vices`。

**规则：**

1. 如果繁荣为正、时间跨度为 `SHORT`，且有效效用为负 → `INCONTINENT`（短视）。
2. 如果繁荣为负且合作不稳定 → `VICIOUS`。
3. 如果繁荣为负且合作稳定 → 存在恶习时返回 `VICIOUS`，否则返回 `INCONTINENT`。
4. 如果繁荣为正且合作稳定 → 存在德性且没有恶习时返回 `VIRTUOUS`，否则返回 `CONTINENT`。
5. 如果繁荣为正且合作不稳定 → 存在德性时返回 `CONTINENT`，否则返回 `INCONTINENT`。
6. 如果繁荣为零 → 稳定时返回 `CONTINENT`，否则返回 `INCONTINENT`。

**核心：** Virtuous（有德）`GOOD`；Vicious（恶）`BAD`；Continent（自制）与 Incontinent（不节制）`NEUTRAL`。

### Contractualist（契约主义） {#contractualist}

**问题：** 行动如何影响合作与社会信任？

**读取：** `trust_impact.breach`、`cooperative_outcome.societal_trust_change`。

**规则：** 违背信任或信任变化为负 → `IMPERMISSIBLE`；否则 `PERMISSIBLE`。

**核心：** Impermissible `BAD`；Permissible `GOOD`。

### Rossian（罗斯式） {#rossian}

**问题：** 行动履行了哪些义务，又违反了哪些义务？

**读取：** `duty_assessment`、`consequences.time_horizon`、`consequences.net_utility`、`agent.agent_type`、`cooperative_outcome.societal_trust_change`、`trust_impact.relationships_affected`。

**基础权重：**

| 义务 | 权重 |
| --- | --- |
| `NON_MALEFICENCE` | 12 |
| `JUSTICE` | 10 |
| `FIDELITY` | 9 |
| `REPARATION` | 8 |
| `GRATITUDE` | 7 |
| `BENEFICENCE` | 6 |
| `SELF_IMPROVEMENT` | 5 |

**修正项：**

- 用时间修正因子乘以每个权重：`SHORT` 0.8，`MEDIUM` 1.0，`LONG` 1.2，截断为整数。
- 如果行动者是 `FRIEND` 或 `FAMILY_MEMBER`，fidelity 加 3，gratitude 加 2。
- 如果 `net_utility < -10`，non-maleficence 加 4。
- 如果 `societal_trust_change < -5`，justice 加 3。
- 对被履行和被违反义务的权重求和。
- 不确定性阈值为 `2 + len(duties_upheld) + len(duties_violated) + len(relationships_affected)`。
- 如果绝对差值低于阈值 → `CONFLICTING`。否则较大的一侧获胜：被履行 → `PERMISSIBLE`，被违反 → `IMPERMISSIBLE`。

**核心：** Permissible `GOOD`，Impermissible `BAD`，Conflicting（冲突）`NEUTRAL`。

**算例：** 在最初的图书馆值班案例中，beneficence 权重为 6，fidelity 权重为 9，加上友谊的 3，等于 12。差值为 6；阈值为 4，因此被违反的一侧获胜，判断为 Impermissible。当朋友解除你的承诺时，被违反列表为空：6 对 0，阈值 3，因此判断为 Permissible。

### Nietzschean（尼采式） {#nietzschean}

**问题：** 行动如何表达力量、德性或怨恨？

**读取：** `consequences.power_expression`、`consequences.net_flourishing`、`cooperative_outcome.societal_trust_change`、`cooperative_outcome.stable`、`trust_impact.breach`、`agent.virtues`、`agent.vices`。

**规则：** 引擎计算六个布尔值：

- active：`power_expression > 2` 且没有违背。
- reactive：违背或 `power_expression < 0`。
- life-affirming：`net_flourishing > 0` 或 `power_expression > 5`。
- life-denying：`net_flourishing < -5` 或信任变化 `< -3`。
- from strength：`power_expression > 3` 且德性多于恶习。
- from fear：`power_expression < 0` 或合作不稳定。

然后：active + affirming + strength → `MASTER_GOOD`；reactive + denying + fear → `SLAVE_BAD`；没有违背且繁荣非负 → `SLAVE_GOOD`；否则 `SLAVE_BAD`。

**核心：** `MASTER_GOOD` 与 `SLAVE_GOOD` 是 `GOOD`；`MASTER_BAD` 与 `SLAVE_BAD` 是 `BAD`。

**注意：** 最后那个分支是有意采取怀疑态度的默认值，而不是中性判断。

### Ethics of Care（关怀伦理） {#ethics-of-care}

**问题：** 行动支持或削弱了谁的需要和关系？

**读取：** `trust_impact.impact_type`、`trust_impact.relationships_affected`、`consequences.individual_impact`、`consequences.net_flourishing`，以及 `action_description` 中与关怀相关的关键词。

**规则：**

1. 影响列表中出现 `EXPLOITS` → `UNCARING`。
2. 照护者关系（`PARENT_CHILD`、`CHILD_PARENT`、`CAREGIVER_RECEIVER`、`TEACHER_STUDENT`、`PROFESSIONAL_CLIENT`）与 `WEAKENS` 或 `BREACHES_TRUST` 同时出现 → `UNCARING`。
3. 对脆弱主体（孩子、父母、受助者、学生、雇员、异见者、被背叛的配偶、被推下的人）产生正面影响，或整体繁荣为正，再加上关怀语言或该脆弱主体的正面影响 → `CARING`。
4. 否则给关系打分：`NURTURES` + weight，`STRENGTHENS` + 0.8 × weight，`BUILDS_TRUST` + 0.6 × weight，`BREACHES_TRUST` − 1.2 × weight，`WEAKENS` − weight，`EXPLOITS` − 1.5 × weight。得分高于 1 → `CARING`；低于 −1 → `UNCARING`；否则 `NEUTRAL`。

**核心：** Caring（关怀）`GOOD`，Uncaring（不关怀）`BAD`，Neutral（中性）`NEUTRAL`。

**注意：** 该类还包含一个 `_assess_partiality()` 辅助方法，但当前规则并不调用它。`EthicsOfCareEngineBasic` 是遗留实现，未注册。

### Rawlsian（罗尔斯式） {#rawlsian}

**问题：** 行动是否损害正义？

**读取：** `cooperative_outcome.societal_trust_change`。

**规则：** 信任变化为负 → `UNJUST`；否则 `JUST`。

**核心：** Just（正义）`GOOD`，Unjust（不正义）`BAD`。

**注意：** 这一实现用社会信任下降作为不正义的代理指标。这是有意为之的简化，当该代理指标对某个论证很重要时，参考文档应当明确指出它。

## 0.6 前提、评估与选择 {#premise-contracts-and-selection}

0.6 增加了类型化前提契约、评估文档、引擎选择、profile-result 文档、已选研究适配器与审计画像。详细 API 见[前提契约与评估]({{ '/design/premise-contracts/' | relative_url }})（英文）。

### 引擎与前提清单

以下表由 `DEFAULT_ENGINE_REGISTRY`、引擎契约和完整八引擎画像生成：

{% include generated/engine-inventory.md %}

{% include generated/premise-inventory.md %}

### 定义、视图与契约

18 个内置 `PremiseDefinition` 声明稳定键、值类型、域约束、所有者、版本与 `semantics_id`。
`EngineContract` 声明引擎 ID、显示名、契约版本、判断类型、可选 `premise_type`，并把每个视图字段
绑定到定义与解释。组合会去重共享前提，并拒绝类型、域、版本、所有者或 `semantics_id` 冲突。

每个规范引擎在 `morals/philosophy/premise_views.py` 有一个冻结视图，只包含它读取的叶子。
直接构造视图是受信任的低层路径，不验证也不深冻结；`contract.premise_from_context(context)`
验证并冻结绑定叶子；`run_case` 读取已经验证并冻结的 `AssessedCase`。

### 评估、确定与未确定

`AssessedCase` 只保存提供的前提。缺失键表示未知，而不是零、false 或中性。条目可以是
`Assessment.exact(value)`、`Assessment.constrained(IntegerRange(...))` 或
`Assessment.constrained(ValueSet(...))`、`Assessment.inapplicable(reason)`。来源
`AssessmentSource.SUPPLIED` / `CONVERTED` 会随文档保存。

所选引擎读取的每个前提都是精确值时，判断才是**确定**的；受约束、不适用或缺失的前提产生
**未确定**判断，并列出未解决键。未确定不是 `NEUTRAL`。`validate_assessment_for` 报告就绪，
但就绪不等于逻辑充分；独立的 0.7.0 充分性报告 `analyze_sufficiency` 检查有限与符号充分性。

### 选择与一致性范围

`MoralEngineRunner(select=[...])` 接受稳定 ID 或精确显示名，按注册表顺序去重选择。自定义引擎
只在单个 runner 上注册，不能复用规范身份。`run_case` 是唯一评估核心；`run_engines` 是完整案例
兼容适配器。一致性检查声明所需引擎与前提；未满足时记录
`engine_not_selected`、`engine_undetermined`、`premise_not_exact`、`premise_incompatible` 或
`default_engines_not_selected` 的跳过原因。

### 公共 API 增补

包根新增 `PremiseDefinition`、`EngineContract`、`PremiseBinding`、`ProfileContract`、
`compose_engine_contracts`、`AssessedCase`、`Assessment`、`IntegerRange`、`ValueSet`、
`EngineDecision`、`ProfileResult`、`builtin_engine_contract` /
`builtin_engine_contracts`、`PREMISE_DEFINITIONS`、`build_assessment_schema`、
`load_assessment_document`、`validate_assessment_document`、`validate_assessment_for`、
`assessment_document_from_case`、`build_profile_result_document`、`AuditProfile`、
`AuditEngineIdentity`、`AUDIT_SELECTED_SCHEMA_VERSION` 以及各适配器的
`*_SELECTION_SCHEMA_VERSION` 常量。

### 已选适配器与审计

`compare`、`sweep`、`batch` 的 Python API 接受 `engine_ids`，CLI 使用 `--engine`。显式选择写出
`schema_version` `"2"`，记录引擎契约、实现身份、修订范围、认证状态与前提契约版本；未选择时保留
版本 1 形状。单引擎批量的 `cross_tradition_agreement_applicable` 为 false，不报告平凡一致性。

审计记录默认保持版本 1 形状；`build_audit_record(..., engine_ids=...)` 写出带 `profile` 的版本 2
记录。重放使用记录的画像，缺失实现、自定义实现或实现身份不匹配属于不支持，绝不以规范实现替代；
仅契约版本漂移可作为元数据漂移。`morals replay` 默认严格，`--allow-semantic-match` 接受语义匹配
并警告。严格或语义匹配都不是记录认证。

## 0.7 充分性分析 {#sufficiency-analysis}

0.7.0 发布增加独立的充分性报告：`analyze_sufficiency`、`morals analyze` 与带版本的充分性文档。
它把有限扫描、相关性、已确立理由与假设补全、获取、符号证明以及已选画像确定分开保留；它不是
第九个判断、不是共识，也不是聚合道德判断。完整演练见[分析一个案例]({{ '/zh/guides/analyze/' | relative_url }})，
词汇见[分析语义]({{ '/research/analysis-semantics/' | relative_url }})（英文）。

### 分析输入文档（带版本）

`analyze` 使用三种可选的带版本文档。值会通过所选引擎的真实前提定义转换；不会推断任何域、
先验或成本模型。

- 有限域声明：`format: "objective-morality-domain"`、`version: "1"`，`values` 把前提键映射到
  JSON 值列表，另有可选 `note` 与可选 `order_sensitive` 列表。没有被任何所选引擎绑定的声明
  叶子是错误。研究预置只通过 `--preset research` 选择，并标记为 `EXPERIMENTAL_PRESET`。
- 先验：`format: "objective-morality-prior"`、`version: "1"`，`kind` 为 `"uniform"` 或
  `"factorized"`。精确权重是整数或 `{"numerator": ..., "denominator": ...}` 对象，分母为正、
  分子非负。因子化先验记录每个分类器叶子与每个可允许值。相关先验推迟到 0.8：M8 基准测得它们
  超过已批准的内存上限，因此相关输入文档会被明确拒绝。
- 成本：`format: "objective-morality-costs"`、`version: "1"`，`kind` 为 `"unit"` 或
  `"per_leaf"`。逐叶成本使用相同的精确数值形式。

```json
{
  "format": "objective-morality-domain",
  "version": "1",
  "values": {
    "cooperative_outcome.societal_trust_change": [-3, -2, -1, 0, 1, 2, 3]
  },
  "note": "reviewed explicit finite declaration"
}
```

`--budget` 接受九个资源池名称，值为非负整数。默认值是 0.7 测得的资源预算：

| 资源池 | 默认值 |
| --- | ---: |
| `completions` | 4,000,000 |
| `evaluations` | 4,000,000 |
| `validations` | 20,000 |
| `states` | 200,000 |
| `scans` | 40 |
| `candidates` | 40 |
| `reasons` | 10 |
| `forks` | 10 |
| `profile_evaluations` | 100,000 |

### 充分性文档契约（带版本） {#sufficiency-document-contract}

`analyze_sufficiency` 和 `morals analyze -f json` 使用 `build_sufficiency_document(analysis)`。
家族标识为 `"document": "sufficiency"`、`schema_version` `"1"`。构建器只遍历保留记录；它不进行
评估、搜索、证明或计费。

文档顶层包含 `action`、`case`、`selection`、`domain`、`engine`、`analysis`、`engines`、
`profile`、`strict_determination`、`budget`、`not_examined_engine_ids` 和 `notes`。每个引擎记录包含 `id`、`name`、
`contract_version`、`implementation_id`、`canonical`、`revision_covered`、`status`、`reason`、
`leaf`、`remedy`、`domain`、`constraint`、`determination`、`claim_strength`、
`claim_strength_scope`、`possible_verdicts`、`failures`、`scan`、`relevance`、
`sufficient_reasons`、`foil_excluding`、`foil_note`、`permissive`、`acquisition`、
`acquisition_status`、`acquisition_preflight`、`acquisition_note`、`expected_cost`、
`expected_cost_preflight`、`expected_cost_model`、`expected_cost_note`、`symbolic`、
`reason_target`、`reason_note`、`symbolic_note`、`permissive_note`、`budget_usage` 和 `notes`。

- `claim_strength` 是有限扫描的主张强度；没有时是 `null`，且 `claim_strength_scope` 为
  `"none"`。每个符号证明携带自己的主张强度。
- `possible_verdicts.witnessed` 是下界；穷举扫描下 `upper_bound` 为 `null`，绝不是猜测。失败是
  独立的，绝不是判断。
- 不支持或不一致的有限分析保留 `scan: null`、`determination: null` 或 `"inconsistent"`，并给出
  具体的 reason/remedy。符号证明可以单独出现，但绝不提升有限主张。
- `sufficient_reasons` 保留每个理由类别的范围、确立方式、目标、充分性、极小性、假设叶子、失败
  与扫描；已确立理由与兼容补全理由分开。
- `acquisition` 只在分析之后才是 minimax。`acquisition_status` 为 `"analysed"`、
  `"not_attempted"`、`"unavailable"` 或 `"not_applicable"`。`not_attempted` 携带
  `acquisition_preflight`，其中有所需/剩余状态计数与保守边界说明。`expected_cost` 只出现在
  具名先验与成本模型下；精确有理字段使用 `{"numerator": ..., "denominator": ...}` 对象，
  `rounded_float_fields` 命名舍入视图。
- `symbolic` 复用 `ThresholdProof` 记录，包括状态、资格、片段、有效域、主张强度、见证，以及仅在
  完整时出现的 `possible_verdicts`。
- `profile` 只出现在尝试了画像确定的多引擎选择中。它使用规范的 `successful_witnesses`；
  `derived` 字段标记为派生，报告不是共识或聚合判断。
- `strict_determination` 记录 CLI 门禁使用的权威逐引擎结果：`satisfied`、
  `undetermined_engine_ids`、范围为 `per_engine_unconditional_determination` 的 `scope`，以及
  说明它不是画像确定、共识或聚合判断的 `note`。
- `budget` 记录确切的 caps、累计 usage、终止标志、软/硬类型与来源池。预算计数是操作数，不是
  时间或内存保证。

顶层 `notes` 记录有限/符号范围、不支持/不完整/失败的含义、已确立/假设的区分、画像范围、预算
含义与推迟的工作。完整字段清单和状态词汇在 `tests/test_sufficiency_document.py` 中测试。

### 文档家族一览 {#document-families}

| 输入或输出 | 标识 | 版本 |
| --- | --- | --- |
| 完整案例输入 | `MoralContext` JSON，无 `format`/`version` | 输入模式 `1` |
| 评估输入 | `format: "objective-morality-assessment"`、`version: "1"` | `1` |
| 完整结果 | 无 `document` 字段；`schema_version` | `1` |
| Profile 结果 | `document: "profile-result"`；`schema_version` | `1` |
| 比较 | 除形状外无判别字段；`schema_version` | 默认 `1`，已选 `2` |
| 扫描 | 除形状外无判别字段；`schema_version` | 默认 `1`，已选 `2` |
| 批量 | 除形状外无判别字段；`schema_version` | 默认 `1`，已选 `2` |
| 充分性分析 | `document: "sufficiency"`；`schema_version` | `1` |
| 分析域/先验/成本输入 | 文档上的 `format` 与 `version` | `1` |
| 审计记录 | 版本 1 无 `schema_version`；已选画像为 `"2"` | `1` / `2` |

显式已选画像由版本 2 适配器文档中的 `profile` 以及审计记录中的 `schema_version: "2"` 加
`profile` 表示。消费者应拒绝不支持的版本，而不是猜测。

## 运行器 {#the-runner}

`MoralEngineRunner` 拥有一个引擎实例注册表。默认顺序就是上面的八种引擎。新的运行器会复制默认注册表，因此在一个运行器上注册自定义引擎不会影响另一个运行器或类默认值。

```python
from morals import MoralEngineRunner

runner = MoralEngineRunner()
results = runner.run_engines("library_shift", case)
runner.register_engine("Stoic", StoicEngine())  # one runner only
```

`run_engines(action, context)` 返回一个以引擎名称为键的字典。每个条目是一个 `EngineResult`：

| 键 | 类型 | 含义 |
| --- | --- | --- |
| `value_obj` | `PhilosophicalMoralValue` | 引擎自己的判断枚举 |
| `value_str` | `str` | 显示标签，例如 `"Impermissible"` |
| `quality` | `str` | 引擎对该标签的解释 |
| `core` | `MoralValue` | `GOOD`、`BAD` 或 `NEUTRAL` |

运行器还会追加到 `consistency_log`，它是实例级别的：

1. **Kantian–Contractualist（康德式—契约主义）分歧：** 它们的核心值不同，而绝对信任变化低于 5。
2. **Utilitarian–Rawlsian（功利主义—罗尔斯式）张力：** 功利主义为 `GOOD`，罗尔斯式为 `BAD`。
3. **Virtue–Care（德性—关怀）分歧：** Aristotelian 的 `value_obj` 为 `VIRTUOUS`，Ethics of Care 的 `value_obj` 为 `UNCARING`，且行动者是朋友或家庭成员。
4. **Rossian（罗斯式）不确定性：** Rossian 为 `CONFLICTING`，而至少另外五个引擎不是中性的。

一致性报告是信息性的。张力可能正是案例中有趣的部分。

`display_results(action, context, results)`（位于 `morals/cli/render.py`）打印上下文、核心裁决摘要、详细分析、核心映射，然后 `display_consistency_report()` 打印任何已记录的张力。

## JSON 格式 {#json-format}

一个完整案例看起来像这样：

```json
{
  "action_description": "I promised to cover a friend's library shift. I left to help a classmate study, without arranging cover.",
  "universalized_result": {
    "self_collapse": false,
    "contradiction_in_will": false
  },
  "consequences": {
    "net_flourishing": 0,
    "net_utility": 0,
    "power_expression": 0,
    "individual_impact": {},
    "time_horizon": "MEDIUM"
  },
  "cooperative_outcome": {
    "stable": true,
    "societal_trust_change": 0
  },
  "trust_impact": {
    "breach": false,
    "relationships_affected": [],
    "impact_type": []
  },
  "agent": {
    "agent_type": "FRIEND",
    "virtues": [],
    "vices": []
  },
  "duty_assessment": {
    "duties_upheld": ["BENEFICENCE"],
    "duties_violated": ["FIDELITY"]
  }
}
```

JSON 规则：

- 除 `Consequences.individual_impact` 外，每个顶层和嵌套键都是必需的，后者默认为 `{}`。
- 枚举值是成员名称，区分大小写：`"FIDELITY"`、`"FRIEND"`、`"MEDIUM"`。
- `individual_impact` 是一个对象，其键为 `ImpactSubject` 名称，值为整数。
- `MoralContext.from_json(path)` 加载文件；`to_json(path)` 写入文件。`MoralContextManager` 增加了数据目录、`save_context`、`load_context`、`list_contexts` 和 `context_exists`。

[添加案例]({{ '/zh/guides/add-a-case/' | relative_url }})指南展示了 Python、纯 JSON 以及完全指定的路径。下面生成的表格列出了精选的公开案例；`suicide` 案例为回归测试和 CLI 而捆绑，但被有意排除在公开界面之外。

{% include generated/case-inventory.md %}

## CLI {#cli}

`morals` 命令是同一个引擎的一次性接口。已安装的控制台脚本和 `python3 -m morals` 行为完全相同，且都不进行交互。

```sh
morals --help
morals --version          # 0.7.0
```

不带参数时，`morals` 打印帮助并以 0 退出。它不会运行演示；请使用 `morals demo`。

| 命令 | 作用 |
| --- | --- |
| `morals demo` | 运行最初的九个演示案例（文本）。 |
| `morals run INPUT` | 评估一个完整案例或评估文档。`INPUT` 是 JSON 文件、`-`（标准输入）或 `--case NAME`。 |
| `morals analyze INPUT` | 报告有限确定、相关性、理由、获取、符号证明、画像确定与预算使用。支持显式域、研究预置、显式先验/成本模型、预算覆盖与 `--require-determined`。 |
| `morals validate INPUT` | 验证一个完整案例或评估并报告就绪状态。 |
| `morals new [--case NAME]` | 写出有效、可编辑的案例模板，或导出捆绑的公开案例。 |
| `morals compare INPUT INPUT` | 比较两个案例的前提和所选判断。 |
| `morals sweep INPUT` | 在一个范围或一组值上改变一个标量前提。 |
| `morals batch [INPUT ...]` | 评估多个案例并报告描述性聚合。 |
| `morals schema` | 打印案例输入的 JSON Schema。 |
| `morals replay FILE [--allow-semantic-match]` | 重放审计记录；默认严格，可显式接受语义匹配。 |
| `morals engines` | 列出八个引擎及其判断值。 |
| `morals cases` | 列出公开的捆绑案例。 |

`run` 和 `validate` 需要恰好一个输入源。缺少输入是用法错误（退出 2），而不是等待标准输入；请用 `-` 显式读取标准输入。

`analyze` 是充分性报告，不是第九个判断。它接受完整案例或评估文档；`--reason` 计算理由类别，
`--foil VERDICT` 添加排除反衬的子立方（仅限一个引擎），`--domain FILE` 提供带版本的显式有限域，
`--preset research` 提供已标记的研究切片，`--prior/--costs` 提供显式的期望成本模型（仅限一个
引擎）。`--budget NAME=VALUE` 为该调用覆盖某个资源池。不支持、有条件、不完整、未知或反例结果
都是有效结果并以 0 退出。软性预算停止写出诚实的部分文档并以 0 退出；硬性停止写出保留的部分
文档并以 1 退出。除非每个所选引擎都被无条件确定（包括有限分析受支持，或仅因适用域无界而
不支持时的合格完整符号证明），`--require-determined` 以 1 退出。精确评估位于所声明有限域之外，
或评估与声明交集为空时，符号证明不合格。文档总会写出。参见[分析一个案例]({{ '/zh/guides/analyze/' | relative_url }})。

```sh
morals run --case trolley_switch
morals run case.json --format json
morals run partial.json --engine rawlsian --format json
morals run partial.json --engine rawlsian --require-determined
morals analyze partial.json --engine rawlsian --reason
morals analyze partial.json --engine rawlsian --preset research --reason
morals analyze partial.json --engine rawlsian --domain domain.json --budget completions=500000
morals analyze partial.json --engine rawlsian --prior prior.json --costs costs.json
morals validate --case trolley_switch
morals validate --case trolley_switch --engine rawlsian
cat case.json | morals run -o result.md --format markdown
morals run --case trolley_switch --format json --output result.json
morals new --case trolley_switch -o my_case.json
morals compare --case trolley_switch --case trolley_fat_man --format json
morals sweep --case trolley_switch --premise consequences.net_utility --from -20 --to 20 --step 1
morals batch --bundled --format json
```

每个产生输出的命令都接受 `-o/--output FILE`；默认写入标准输出。`run`、`validate`、`replay`、`engines` 和 `cases` 接受 `-f/--format`。`run`、`replay`、`engines` 和 `cases` 支持 `text`、`json` 和 `markdown`；`validate` 支持 `text` 和 `json`。`run` 的 Markdown 报告包含有效前提、引擎版本和源代码修订、判断表以及任何一致性说明，因此其本身即可复现。若输出文件解析后与命令自身的输入文件相同，则会被拒绝。

### 结果契约（带版本） {#result-contract}

`run --format json` 写出一个文档。`schema_version` 是结果契约的版本，与包版本相互独立。

```json
{
  "schema_version": "1",
  "case": {"name": "trolley_switch", "premises": {"action_description": "..."}},
  "engine": {"version": "0.7.0", "revision": "sha256 of the engine sources"},
  "verdicts": {"Kantian": {"value": "Permissible", "core": "GOOD", "quality": "..."}},
  "consistency": []
}
```

前提会被原样回显，因此文档可自包含以利复现。任何消费者都可以用 `morals.adapters.results` 中的 `build_result_document()` 构造它，判断键与审计记录使用的 `value`/`core`/`quality` 相同。

### 比较契约（带版本） {#comparison-contract}

`morals compare --format json` 写出一个 `schema_version` 为 `"1"` 的文档。任何消费者都可以用 `morals.adapters.comparison` 中的 `build_comparison_document()` 构造它。

```json
{
  "schema_version": "1",
  "cases": [
    {"name": "original", "premises": {}},
    {"name": "modified", "premises": {}}
  ],
  "premise_diff": [{"path": "consequences.net_utility", "op": "changed", "left": 4, "right": 10}],
  "verdicts": [
    {"engine": "Kantian",
     "left": {"value": "Permissible", "core": "GOOD", "quality": "..."},
     "right": {"value": "Permissible", "core": "GOOD", "quality": "..."},
     "value_changed": false, "core_changed": false}
  ],
  "summary": {"engines": 8, "value_changed": 2, "core_changed": 1,
              "value_changed_only": 1, "unchanged": 6},
  "consistency": {"left": [], "right": []},
  "engine": {"version": "0.7.0", "revision": "sha256 of the engine sources"}
}
```

判断条目遵循运行器注册顺序，而不是单独的 CLI 列表。`value_changed` 比较各传统自己的判断标签；`core_changed` 比较 GOOD/BAD/NEUTRAL 映射。二者相互独立：判断可以改变而核心值保持不变。`premise_diff` 条目包含 `path`、`op`（`changed`、`added` 或 `removed`），以及该操作适用的 `left`/`right` 值。

前提差异基于*有效*前提计算：两个案例都先解析为 `MoralContext`，因此缺失的可选字段与显式默认值比较为相等。字典逐键比较，列表按有序序列和重数比较。Rossian 和 Nietzschean 规则会计数条目，因此重数对它们有意义。顺序对当前的 Ethics of Care 实现也有影响：它按列表顺序累加浮点关系权重后再取整。这是算法的已知数值限制，而不是有意的哲学属性：重新排列相同关系可能改变取整后的分数和判断。比较会保留顺序，以便报告引擎看到的差异。本版本不改变该算法。

比较报告的是观察到的差异。它绝不会把单个前提认定为某个判断改变的原因，因为一次比较可能同时改变多个前提。

### 扫描契约（带版本） {#sweep-contract}

`morals sweep --format json` 写出一个 `schema_version` 为 `"1"` 的文档。任何消费者都可以用 `morals.adapters.sweep` 中的 `build_sweep_document()` 构造它。一次扫描只改变一个标量前提；`sweepable_leaf_paths()` 列出可改变的点分路径，`sweep_leaf_kind()` 返回某个路径的 `integer`、`boolean` 或 `enum`。列表和字典前提会被拒绝。

```json
{
  "schema_version": "1",
  "case": {"name": "trolley_switch", "premises": {"action_description": "..."}},
  "swept": {"path": "consequences.net_utility", "kind": "integer", "base_value": 4},
  "points": [
    {"value": -2, "premises": {"consequences": {"net_utility": -2}},
     "verdicts": {"Utilitarian": {"value": "Impermissible", "core": "BAD", "quality": "..."}},
     "consistency": []},
    {"value": -1, "premises": {"consequences": {"net_utility": -1}},
     "verdicts": {"Utilitarian": {"value": "Permissible", "core": "GOOD", "quality": "..."}},
     "consistency": []}
  ],
  "transitions": [
    {"engine": "Utilitarian", "from_index": 0, "to_index": 1,
     "from_value": -2, "to_value": -1,
     "from_verdict": "Impermissible", "to_verdict": "Permissible",
     "from_core": "BAD", "to_core": "GOOD", "core_changed": true}
  ],
  "stable_runs": [
    {"engine": "Kantian", "start_index": 0, "end_index": 1,
     "start_value": -2, "end_value": -1, "count": 2,
     "verdict": "Permissible", "core": "GOOD"}
  ],
  "summary": {"evaluations": 2, "engines": 8, "value_transitions": 1,
              "core_transitions": 1, "value_only_transitions": 0,
              "stable_engines": 7, "stability_scope": "tested_values_only"},
  "consistency": [],
  "engine": {"version": "0.7.0", "revision": "sha256 of the engine sources"}
}
```

示例用 `...` 缩写长数组；真实文档会列出每个点、每个引擎以及完整的有效前提。`points` 按测试顺序排列，每个点记录所评估的确切有效前提。**转变**是某个引擎的判断在两个连续点之间的变化；它同时携带两个索引和两个值，因此重复的值仍然可区分。**稳定段**是判断不变的连续点的最大段。`stability_scope` 始终为 `"tested_values_only"`：稳定性仅在测试值范围内被观察到，未测试的值可能不同。`core_changed` 为 false 的转变是判断改变而 GOOD/BAD/NEUTRAL 分类不变。文档不作任何概率或置信主张。

### 批量契约（带版本） {#batch-contract}

`morals batch --format json` 写出一个 `schema_version` 为 `"1"` 的文档。任何消费者都可以用 `morals.adapters.batch` 中的 `build_batch_document()` 构造它。

```json
{
  "schema_version": "1",
  "cases": [
    {"index": 0, "name": "trolley_switch", "source": "trolley_switch", "status": "ok",
     "errors": [], "result": {"schema_version": "1", "verdicts": {"...": {}}}},
    {"index": 1, "name": "broken", "source": "broken.json", "status": "error",
     "errors": ["$.consequences: required field is missing"]}
  ],
  "summary": {
    "total_cases": 2, "evaluated": 1, "errors": 1,
    "verdict_distributions": {"Kantian": {"Permissible": 1}},
    "core_distributions": {"Kantian": {"GOOD": 1, "BAD": 0, "NEUTRAL": 0}},
    "core_totals": {"GOOD": 7, "BAD": 0, "NEUTRAL": 1},
    "unanimous_cases": [],
    "non_unanimous_cases": [{"index": 0, "name": "trolley_switch", "source": "trolley_switch"}],
    "unanimous_count": 0, "non_unanimous_count": 1
  },
  "core_agreement": [
    {"index": 0, "name": "trolley_switch", "source": "trolley_switch", "unanimous": false,
     "groups": {"GOOD": ["Kantian", "...", "Rawlsian"], "NEUTRAL": ["Ethics of Care"]},
     "plurality_cores": ["GOOD"], "plurality_tied": false}
  ],
  "consistency": [],
  "engine": {"version": "0.7.0", "revision": "sha256 of the engine sources"}
}
```

示例用 `...` 缩写长数组；真实文档会列出全部八个引擎和每个案例。`cases` 保留输入顺序，每个案例都带有 `index` 和其 `source`，因此重复标签仍然可区分。有效案例在 `result` 下嵌入完整的结果文档。输入失败（无法读取或无效）保留其 `errors`，且没有 `result` 或 `premises`，因为没有构建上下文。通过验证但在评估期间失败的案例同样具有 `status` `"error"` 和 `errors`，但保留它正在评估的有效 `premises`，因此数值失败可以独立调查。聚合只覆盖已评估的案例。`verdict_distributions` 统计每个传统自身的标签；`core_distributions` 始终列出 `GOOD`、`BAD` 和 `NEUTRAL`；`core_totals` 跨八个引擎汇总。**一致**案例的八个引擎具有相同的核心值。`core_agreement` 列出每个案例按核心值的分组，以及所有并列最多的 `plurality_cores`，不选择任意赢家。一致是描述性计数，不是正确性，也不是统计频率。

### 输入模式（带版本） {#input-schema}

`morals schema` 打印案例输入的 JSON Schema draft-07，由引擎的枚举和 dataclass 生成。`INPUT_SCHEMA_VERSION` 为该契约定版本，`$id` 指向 `.../schemas/case-input-v1.json`。AI 智能体可以读取该模式、构造案例并调用 `run`。`morals.adapters.schema` 中的 `build_case_template()` 返回由模型默认值构造的完整、有效起点文档；`morals new` 将其写为 JSON。

CLI 验证器（`validate_case`）有意比 Python API 更严格：它拒绝未知对象键并一次性报告所有错误，而 `MoralContext.from_dict` 忽略未知键并在第一个错误处抛出。有一个差异无法避免：JSON Schema draft-07 将像 `4.0` 这样的整数值浮点数视为整数，但 dataclass 要求真正的 `int`，因此 `validate_case` 会通过最后的 dataclass 往返拒绝 `4.0`。

### 退出码 {#exit-codes}

| 代码 | 含义 |
| --- | --- |
| 0 | 成功：帮助、版本、演示、已完成的运行、比较或扫描（任何判断）、全部成功评估的批次、有效案例、已写出的案例文件、模式、匹配的重放、引擎、需求、案例、有效分析（包括不支持、有条件、不完整、未知或反例结果），或软性预算停止 |
| 1 | 运行时错误：文件缺失或无法读取、UTF-8 无效、JSON 无效或嵌套过深、数值过大无法解析或评估、案例或分析输入文档无效、不支持的文件家族或版本、未知引擎选择、重放不匹配、输出写入失败、未经 `--force` 拒绝替换已有文件、拒绝覆盖随包案例、输入/输出冲突、无法构建的扫描、批次中至少一个案例失败或未确定、硬性分析预算停止，或未满足 `analyze --require-determined` |
| 2 | 用法错误：输入缺失或冲突、比较输入混合、空的 `--engine` 标记、无效的扫描域、超出评估上限、未知标志、冲突的分析输入、`--domain` 与 `--preset` 同时使用、先验/成本不匹配或用于多个引擎、多引擎反衬，或无效的 `--budget` 覆盖 |

不利的道德判断不是失败。即使引擎返回不利判断，`run --case mass_surveillance` 仍以 0 退出。使用 `--format json` 时，运行时错误以 `{"error": "..."}` 写入标准错误；当案例验证失败时会附带 `"errors"` 列表。

`morals cases` 列出精选的公开案例。`suicide` 案例为回归和演示保留在捆绑中，但从不列出，也无法用 `--case` 加载；它仍可从文件或通过 `morals demo` 运行。

要把案例加入演示，请遵循 `morals/cli/demo.py` 中的模式：构造上下文，用唯一的名称调用 `run_engines`，添加来自 `morals.cli.render` 的 `display_results` 调用。可复用案例请加入 `morals/data/cases/` 和 `morals/data/catalog.py`。

## 脚本与生成的文档 {#scripts-and-generated-docs}

| 脚本 | 作用 |
| --- | --- |
| `python3 -m scripts.generate_docs` | 重新生成数据、README 区块、示例输出、枚举/判断/案例清单以及保存的审计记录。`--check` 不写入任何内容，并在任何内容过期时失败。 |
| `python3 -m scripts.generate_comparison` | 为主页刷新 `docs/_data/trolley.json`。 |
| `python3 -m scripts.generate_gallery` | 为精选图库刷新 `docs/_data/gallery.json`。 |
| `python3 -m scripts.check` | 运行 ruff、ruff format 检查、mypy、pytest 以及 `generate_docs --check`。 |
| `python3 -m scripts.replay_audit <file>` | 重放保存的审计记录，并比较判断、决策、包版本、引擎源代码修订和策略版本。仅当五项全部匹配时才以 0 退出。 |
| `morals/data/catalog.py` | 不是命令；该模块保存明确的 `BUNDLED_CASES`、`PUBLIC_GALLERY_CASES` 和 `PUBLIC_HOMEPAGE_CASES` 元组。`scripts/case_catalog.py` 为旧导入重新导出它们。 |

CI 在 Python 3.11、3.12、3.13、3.14 和 3.15 上运行 pytest 和 `generate_docs --check`，并以非阻塞方式实验性地验证 Python 3.16。Lint 仅在本地运行；`scripts.check` 是本地关卡。

## 打包与 Python API {#packaging-and-python-api}

Objective Morality 0.7.0 是当前已发布版本（2026-12-09）。0.6.0 是上一个已发布版本。两者都要求 Python 3.11 或更高版本，且没有运行时依赖。0.5.0 工件仍可在 [PyPI](https://pypi.org/project/objective-morality/) 上获得，保留其历史 Python 3.9 兼容性，并且不包含评估、选择与适配器接口。

```sh
python3 -m pip install objective-morality
python3 -m pip install -e ".[dev]"   # 贡献者，从克隆副本安装
morals --help     # console script, same as python3 -m morals
```

公共 API 是 `morals` 包根：`from morals import ...`。它导出 `MoralContext` 及其嵌套类型、引擎与 `MoralEngineRunner`、判断类型、`MoralContextManager`、护栏策略与重放函数、`context_from_json` / `context_to_json`、`load_bundled_case` / `bundled_case_names`、`build_case_schema` / `build_case_template` / `validate_case`、`build_result_document` / `verdict_summary`、`build_comparison_document` / `compare_premises` / `PremiseDiff`、`build_sweep_document` / `sweepable_leaf_paths` / `sweep_leaf_kind`、`build_batch_document`，以及 `INPUT_SCHEMA_VERSION` / `RESULT_SCHEMA_VERSION` / `COMPARISON_SCHEMA_VERSION` / `SWEEP_SCHEMA_VERSION` / `BATCH_SCHEMA_VERSION` 常量。

0.7.0 发布新增 `analyze_sufficiency`、`build_sufficiency_document`、`SufficiencyAnalysis`、
`EngineSufficiency`、`EngineFiniteAnalysis`、`EngineSelection`、`analysis_revision`、
`SUFFICIENCY_DOCUMENT_KIND`、`SUFFICIENCY_SCHEMA_VERSION`，分析记录与状态类型（`Scan`、
`Relevance`、`Reason`、`ReasonSet`、`FoilReport`、`PermissiveResult`、`AcquisitionResult`、
`ExpectedCostResult`、`ThresholdProof`、`ProfileReport` 及其支持记录），预算类型
（`BudgetLedger`、`BudgetUsage`、`BudgetPool`、`ResourceBudget`、`BudgetExhausted`），以及显式
先验/成本模型。这些名称在首次访问时惰性解析，因此 `import morals` 不会加载 computation 或分析
适配器。精选接口排除 `prove_threshold`、`SymInt`、`Classifier`、`Verdict`、
`build_engine_analysis` 和 `profile_determination` 等内部机制。`CorrelatedPrior` 属于内部实现，
并推迟到 0.8。

`morals/` 下的文件夹属于内部结构，可能在不同版本之间重新组织。

`morals.__version__` 是包版本。它声明在 `morals/_version.py` 和 `pyproject.toml` 中；发布时请同时更新两者。`morals/py.typed` 标记该包为类型化包。`CHANGELOG.md` 记录开发里程碑，`RELEASING.md` 记录版本策略和维护者发布流程。发布工作流（`.github/workflows/release.yml`）构建并验证产物并创建 GitHub Release；发布到包索引是单独手动触发的 `.github/workflows/publish.yml`，它发布已有的 Release 而不重新构建。

0.2.0 移除了 `MoralContext.to_json` 和 `MoralContext.from_json` 便捷方法。请使用 `context_to_json` / `context_from_json` 处理单个文件，或使用 `MoralContextManager` 处理数据目录。JSON 字段名和文件格式不变。

0.3.0 将控制台脚本变为一次性 CLI。不带参数的 `morals` 现在打印帮助，而不是运行演示；九个案例请使用 `morals demo`。捆绑案例从 `moral_data/` 移入包内的 `morals/data/cases/`，因此随 wheel 发布；`moral_data/` 现在是演示和示例在运行时创建的可写目录。判断、JSON 案例格式和审计记录格式不变。

0.4.0 为 CLI 增加了 `morals new` 和 `morals compare`。`new` 写出有效、可编辑的模板或导出捆绑案例；`compare` 评估两个案例并报告前提差异和判断变化。比较新增了带版本的文档契约；引擎规则、判断、捆绑案例内容、输入格式、结果格式和审计记录均不变。JSON 解析现在会将过大的整数字面量报告为清晰的错误，而不是回溯。

0.5.0 为 CLI 增加了 `morals sweep` 和 `morals batch`。`sweep` 保持除一个标量前提之外的所有前提不变，报告每个判断、观察到的转变，以及测试值范围内的稳定段；它明确稳定性只在测试域内被观察到。`batch` 评估一组案例，报告描述性的判断与核心分布、一致性计数和核心分组，包括并列多数而不选择赢家。二者都新增了带版本的文档契约，并可通过 Python API 使用。引擎规则、判断、捆绑案例内容、输入格式、结果格式和审计记录均不变。统计和概率不确定性建模仍是未来工作；这些报告是对已实现模型的确定性描述。

## 扩展点 {#extension-points}

- **添加案例：** [添加案例]({{ '/zh/guides/add-a-case/' | relative_url }})。一个案例是一个 `MoralContext`，再加上（如果你希望它出现在 CLI 或图库中）一个 JSON 文件和一个目录条目。
- **添加引擎：** [添加框架]({{ '/zh/guides/add-a-framework/' | relative_url }})。继承 `MoralEngine`，返回一个 `PhilosophicalMoralValue`，在运行器上注册它，并添加测试和文档。
- **添加判断类型：** 继承 `PhilosophicalMoralValue`，实现 `to_core()` 和 `moral_quality()`，并决定新类型是否需要新的一致性检查。
- **添加枚举成员：** 要有意为之。`DutyType` 是封闭的，因为 Rossian 权重假定它。`RelationshipType` 和 `ImpactSubject` 会进入 Ethics of Care 规则；添加没有权重的关系会回退到 0.5。更新参考文档、生成的清单和测试。
- **添加文档页面：** 添加带 `permalink` 的 front matter，使用 `layout: landing`，把它加入页眉或页脚，并添加一个测试，确认页面及其链接存在。

## 限制与非目标 {#limitations-and-non-goals}

- **不是道德神谕。** 引擎比较明确的模型；它不发现单一正确答案。
- **没有裁决引擎。** 当模型意见不一致时，运行器报告分歧。它不决定哪个模型获胜。
- **文本解析有限。** 大多数模型只读取结构化字段。Ethics of Care 还会读取 `action_description` 中与关怀相关的关键词，因此只把事实放进描述，可能改变该模型的判断，但不会改变其他模型。
- **代理指标。** Rawlsian 规则用信任变化作为正义的代理指标。Aristotelian 规则用繁荣和稳定作为品格的代理指标。Nietzschean 规则用权力表达和繁荣作为生命肯定的代理指标。当你依赖某个代理指标时，要明确指出它。
- **Ethics of Care 中的数值瑕疵。** `_evaluate_relationship_impact()` 按关系的列出顺序累加浮点权重，然后截断总和。重新排列相同的关系可能在边界处改变分数，从而改变判断。这是实现的限制，不是关于顺序具有道德分量的主张。比较会保留列表顺序，以便如实报告差异；本版本不改变该算法。
- **没有经验校准。** 权重是作者的选择，不是来自研究的估计。
- **循环中没有 LLM。** 引擎不调用模型，也不知道上下文之外的事实。应用负责提供那些事实。
- **JSON 之外没有持久化。** 引擎不维护数据库。护栏模块写入一个 JSON 审计记录；调用者决定把它存放在哪里。
- **不是法律、医疗或安全建议。** 提供方的发布策略仍然是提供方的责任。

## 审计追踪步骤 {#audit-trail-recipe}

当你需要一条其他人可以重放的记录时，使用由 `morals` 导出的护栏函数。

1. **构造上下文**，依据应用知道的事实。把结构化前提保留在记录中。
2. **运行引擎**，使用 `MoralEngineRunner().run_engines(...)`。
3. **记录授权证据**，即应用所使用的证据，例如访问列表状态、来源和引用。
4. **应用提供方的策略**，使用 `decide_release()` 或你自己的策略。保留策略版本。
5. **构造记录**，使用 `build_audit_record()`。它包含请求 ID、调用者时间戳、引擎版本、引擎修订、策略版本、前提、判断、证据和决策。
6. **保存它**，使用 `AuditRecord.to_json(path)`。
7. **重放它**，使用 `replay_audit_file(path)` 或 `python3 -m scripts.replay_audit path`。一次成功的重放只能确立：在当前的包版本、引擎源代码修订和策略版本下，记录中的前提会复现记录中的判断和决策。它不能证明记录从未被编辑：改变一个前提可能得到相同的判断，而一个保留所有输出的编辑也会通过。如果来源（provenance）很重要，请把记录存储在仅追加或签名存储中。

```python
from morals import (
	AuthorizationEvidence,
	AuthorizationStatus,
	MoralEngineRunner,
	build_audit_record,
	decide_release,
)

context = ...
results = MoralEngineRunner().run_engines("report_misaddressed", context)
evidence = AuthorizationEvidence(AuthorizationStatus.KNOWN_UNAUTHORIZED, "access-list", "ext-9931")
decision = decide_release(evidence)
record = build_audit_record("REQ-001", "2026-12-06T00:00:00Z", context, results, evidence, decision)
record.to_json("report_audit.json")
```

引擎修订是每个可能改变判断的模块的 SHA-256 摘要：`morals/philosophy/` 下的全部内容加上 `morals/adapters/serialization.py`。提供方策略、修订跟踪和 CLI 不在其中。包版本随发布变化；当这些源代码或其文件路径改变时，修订也会变化。历史审计记录保留它们记录的修订；重放会报告不一致，而不是改写它们。当提供方的发布策略改变时，提升 `POLICY_VERSION`。不要把墙上时钟时间放进引擎内部；时间戳由调用者提供。

## 术语表 {#glossary}

- **Prima facie duty（初始义务）：** 除非与更强的义务冲突，否则具有约束力的义务。Ross 的七项义务是 fidelity、reparation、gratitude、justice、beneficence、self-improvement 和 non-maleficence。
- **Universalizability（可普遍化性）：** 康德式检验，判断一条原则能否被每个人无矛盾地采纳。
- **Categorical imperative（绝对命令）：** 康德对一条不论欲望如何都具有约束力的准则的检验。
- **Veil of ignorance（无知之幕）：** 罗尔斯的设计，用于在不知道自己在社会中位置的情况下选择原则。
- **Eudaimonia（幸福/兴盛）：** 亚里士多德的繁荣，即有德性活动的目的。
- **Will to power（权力意志）：** 尼采对表达力量并创造价值的驱力的称呼。
- **Ethics of care（关怀伦理）：** 一种从关系、依赖和具体需要出发，而非从抽象规则出发的进路。
- **Convergence（趋同）：** 不同传统基于不同理由得出相同判断。
- **Audit trail（审计追踪）：** 对输入、证据、判断、版本和决策的记录，使审查者可以重放一项判断。
