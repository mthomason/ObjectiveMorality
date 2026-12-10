---
layout: landing
lang: zh-CN
locale: zh_CN
title: "分析案例的充分性"
description: "追问一个部分案例确定了哪些判断、哪些前提仍能改变它们、证明覆盖了什么，以及预算耗尽意味着什么。"
permalink: /zh/guides/analyze/
---

# 分析案例的充分性

`morals analyze` 和 `analyze_sufficiency` 回答的问题比一份评估报告更窄：

> 根据已知信息，在这个声明的域内哪些判断是确定的，哪些前提仍能改变它们，以及每项主张有什么
> 证据支持？

报告将有限证据、符号证据、理由类别、获取结果、画像确定与预算耗尽分开保留。它不会把所选引擎的
判断平均、给传统排名，或给出一个单一的道德答案。不支持、不完整、未知和失败的结果都不是判断。

关于词汇，请阅读[分析语义]({{ '/research/analysis-semantics/' | relative_url }})（英文）。
若要从一个案例开始，请先阅读[从规范画像开始]({{ '/zh/guides/getting-started/' | relative_url }})。

## 快速开始

```sh
morals analyze --document-case trolley_incomplete --engine kantian --reason
morals analyze partial_kantian.json --engine kantian,rawlsian --reason
morals analyze partial_kantian.json --domain domain.json --reason
morals analyze --document-case contractualist_coerced_agreement --engine contractualist --domain domain.json --reason
morals analyze partial_kantian.json --engine rawlsian --prior prior.json --costs costs.json
morals analyze partial_kantian.json --engine rawlsian --require-determined -f json
```

`INPUT` 是完整案例、键控案例文档或评估文档，可以是 JSON 文件，或用 `-` 表示标准输入。
`--case NAME` 选择捆绑的公开完整案例；`--document-case NAME` 选择捆绑的键控文档。`--engine`
可重复或用逗号分隔，默认使用全部 28 个规范引擎。想要聚焦报告时请选择引擎：默认画像会把共享
预算花在每个引擎上。

默认输出是确定性文本。`-f json` 写出完整的带版本充分性文档；`-f markdown` 写出结论摘要表，
并用 Markdown 章节呈现相同的证据。`-o FILE` 写入文件，并保护输入和随包发布的案例不被覆盖。

## 阅读报告

文本和 Markdown 报告以相同的、由证据推导出的结论开头，然后使用这些章节：

- **结论** —— 已确立的判断、确定状态、剩余不确定性、下一个已知问题与严格确定结果，位于详细
  证据之前。
- **有限确定** —— 所声明的有限域、扫描状态、补全、评估失败、见证到的判断、上界与主张强度。
  `supported` 表示有限域已构造；它不是“道德判断得到支持”的主张。有限主张只在所示域内精确。
- **判断与实现规则释义** —— 引擎判断、其 `GOOD`/`BAD`/`NEUTRAL` 核心映射，以及现有的固定
  `moral_quality()` 文本。释义描述的是实现的规则，不是哲学证明。
- **相关性** —— 已固定与未解决的叶子、`RELEVANT`、`IRRELEVANT_PROVEN` 或 `UNKNOWN`，以及
  见证对或失败范围。相关性是轴平行的。
- **理由** —— 分属不同类别的已确立约束与兼容补全。兼容补全只是假设；它不是评估所确立的东西。
- **反衬** —— 反衬可达性、排除反衬的子立方、空洞理由与多值注意事项。反衬推理需要完整的点值
  案例。
- **许可集** —— 仅限所声明的有限域；只有检查完成时才主张极大性。通过 Python API 请求；CLI
  没有许可集选项。
- **获取** —— 无模型的 minimax 深度与问题，报告为搜索结局而不是道德判断。期望成本与信息增益
  只在指定的先验和成本模型下出现。模型下的概率为一与对可允许补全的无条件确定保持区分。
- **符号证明** —— 片段、有效域、状态、主张强度、完整性，以及经过重放验证的目标或反例。
  `UNSUPPORTED`、`INCOMPLETE` 和 `UNKNOWN` 都不是判断。
- **已选画像确定** —— 公共有限域、成功向量（一个或多个）、证据来源、共同成功的见证、失败
  组成部分与完整性。它不是共识，也不是聚合判断。
- **预算** —— 累计操作计数、任何终止池，以及停止是软性还是硬性。操作计数不是时间或内存
  保证。

下面是一份真实文本报告的短片段（仅作示例；生成示例输出才是权威）：

```text
Moral sufficiency analysis: partial_kantian
Engine version: 0.8.1; revision: <sha256>
Analysis revision: <sha256>
Termination: none

Conclusion
  Kantian: unconditionally determined IMPERMISSIBLE_PERFECT_DUTY (BAD) ...
    Finite evidence: exhaustive scan; 48 completions; no evaluation failures.
    Relevance: every remaining leaf is proven irrelevant over the declared finite domain ...
  Strict determination: met for every selected engine. This is per-engine unconditional
    determination, not selected-profile determination or a consensus.

Engine: Kantian (kantian)

  Finite determination
    Status: supported (finite domain constructed; this is not a claim that a moral verdict is supported)
    Determination: unconditional
    Completions: 48
    Witnessed verdicts (lower bound): IMPERMISSIBLE_PERFECT_DUTY
    Claim strength: exhaustive_declared_domain

  Verdict
    Determined verdict: IMPERMISSIBLE_PERFECT_DUTY (BAD) — Forbidden by a perfect duty ...

Budget
  Caps: max_completions=4000000, ...
  Usage: candidates=..., completions=48, ...
  Budget counts are operation counts, not time or memory guarantees.
```

## 运行命令行报告

下面的程序在临时目录中驱动真实的命令行。它读取人类可读的文本报告、带版本的 JSON 文档、一次
严格确定请求、一次被拒绝的符号证明，以及软性预算耗尽。前两次调用声明显式的布尔域并报告无条件
确定。严格请求以有限证据成功（退出码 0），同时单独把符号证明记录为 `unsupported`；在 0.8
修正之后，符号请求不是证明。预算调用设置 `evaluations=0`，返回软性的部分报告。

```python
{% include generated/examples/cli_analyze.py.txt %}
```

```sh
python3 docs/assets/examples/cli_analyze.py
```

{% include generated/cli-analyze-output.md %}

## 从 Python 读取部分评估

下面的程序分析一个部分康德案例，并打印有限扫描与相关性证据。有限主张只在所声明的域内精确。

```python
{% include generated/examples/analysis_partial.py.txt %}
```

```sh
python3 docs/assets/examples/analysis_partial.py
```

{% include generated/analysis-partial-output.md %}

## 已确立理由与假设补全

已确立约束理由使用评估自身的值集。兼容补全在一个多值的供给约束内部选择点值，并被标记为假设。
这两个类别从不合并。

```python
{% include generated/examples/analysis_reasons.py.txt %}
```

```sh
python3 docs/assets/examples/analysis_reasons.py
```

{% include generated/analysis-reasons-output.md %}

## 从 Python 请求许可集

许可集计算是 Python API 能力；CLI 不提供 `--permissive` 选项。结果记录在有限声明域上移除某个
叶子的哪些值仍能保持目标判断。只有检查完成时才主张极大性。

```python
{% include generated/examples/analysis_permissive.py.txt %}
```

```sh
python3 docs/assets/examples/analysis_permissive.py
```

{% include generated/analysis-permissive-output.md %}

## 使用显式模型进行获取

minimax 获取不依赖先验。期望成本需要显式的 `Prior` 和 `CostModel`；不存在隐式的均匀先验或
单位成本。结果将模型概率与无条件确定保持区分。

```python
{% include generated/examples/analysis_acquisition.py.txt %}
```

```sh
python3 docs/assets/examples/analysis_acquisition.py
```

{% include generated/analysis-acquisition-output.md %}

## 有限域与研究预设

分析从不为无限叶子臆造边界。请提供精确评估、受约束的有限值集或显式域文档。

域文档是一个带版本的 JSON 文档：

```json
{
  "format": "objective-morality-domain",
  "version": "1",
  "values": {
    "rawlsian.least_advantaged_position": [0, 1, 2],
    "rawlsian.best_alternative_least_advantaged_position": [0, 1, 2]
  },
  "note": "reviewed explicit finite declaration"
}
```

值会通过每个所选引擎的真实前提绑定进行转换。如果某个已声明叶子没有被任何所选引擎绑定，那就是
一个错误。

`--preset research` 会显式选择一个带标签的 `EXPERIMENTAL_PRESET`，适用于绑定确实有限的五个
修正后契约：Kantian（96 个声明完成）、Aristotelian（240）、Buddhist（576）、Nietzschean
（2916）和 Rawlsian（72；三个布尔原则结论加上两个基本善指数都显式声明为 `{0, 1, 2}`，更大的整数仍不受支持）。
预置遵循当前契约绑定顺序，报告各叶子与总数，绝不会自动选择。带文本、列表或映射叶子的契约没有
注册预置；对此类引擎请提供显式的 `--domain` 文档，否则分析报告 `UNSUPPORTED`。

## 符号证明

经过审计的符号路径刻意保持狭窄：它会在证明中所示的有效片段与有限叶子上证明一个目标，并与有限
扫描分开。该片段只允许一个符号整数与精确整数常量之间的排序比较（`<`、`<=`、`>`、`>=`）、有限
布尔或枚举叶子以及返回。相等、算术、转换、格式化、真值判断、迭代、索引、属性访问和符号对符号
比较都会被拒绝。经过 0.8 哲学修正后，**没有任何规范引擎拥有经过审计的符号片段**：只有四个规范
契约绑定无界整数，而它们都包含片段之外的运算（Rawlsian 比较两个指数并使用 `str()`；
Utilitarian 对列表使用 `max()`；Mohist 使用 `== 0`；Capabilities 使用 `== 0`、迭代能力映射，
且该映射没有有限契约域）。因此符号请求会被记录为 `unsupported`，并带原因与补救说明。不支持的
片段绝不会被提升为判断或证明，不支持的有限分析也保持不支持。清单机制保留，供未来有意审计时使用。

```python
{% include generated/examples/analysis_symbolic.py.txt %}
```

```sh
python3 docs/assets/examples/analysis_symbolic.py
```

{% include generated/analysis-symbolic-output.md %}

这个示例证明的是不存在经过审计的规范片段，而不是目标本身。它不会证明目标，不支持的请求绝不会
被提升为判断或证明。Rawlsian 的有限扫描可以是 `supported`，而它的符号请求是 `unsupported`；
两条证据路径保持分离。

## 已选画像

画像检查一个公共有限域，并为共同成功的补全报告每个引擎判断组成的向量。两个共同成功的向量属于
未确定，而不是需要平均的平局。

```python
{% include generated/examples/analysis_profile.py.txt %}
```

```sh
python3 docs/assets/examples/analysis_profile.py
```

{% include generated/analysis-profile-output.md %}

## 预算与耗尽

一次分析调用在构造、扫描、相关性、理由、许可集、获取、符号证明与画像确定之间共享一个累计账本。
`--budget NAME=VALUE` 为该调用覆盖某个池。

```sh
morals analyze partial_kantian.json --engine rawlsian --budget completions=500000
morals analyze partial_kantian.json --engine rawlsian --budget evaluations=0
```

软性耗尽返回诚实的部分报告并以 0 退出。硬性耗尽写出保留的部分报告并以 1 退出。被跳过的获取
预检不消耗任何操作，也不终止账本；文档记录所需与剩余的状态计数，并说明该边界是保守的，而不是
获取不可能的证明。

## 严格确定

`--require-determined` 以 1 退出，除非每个所选引擎都被无条件确定。一次只产生一个判断且没有
失败的有限穷举扫描满足它。在适用评估和所请求的有限声明上确立一个目标、且没有收窄主张约束的
完整符号证明也满足它。条件扫描、失败、不支持的引擎、反例、不完整证明、在更窄主张上的证明，或
命名的目标与有限证据不同的完整证明，都不满足它。精确评估位于所声明有限域之外，或评估与声明的
交集为空，也不满足它，即使符号证明完整。只有因为适用域无界而有限分析不支持时，合格的完整符号
证明才可以满足它。

即使未满足严格确定，文档仍会写出。文本与 Markdown 结论会说明是否满足严格确定，JSON 文档在
`strict_determination` 下记录它。此标志针对每个引擎的无条件确定；它不同于现有的已选画像就绪
标志，也不是共识主张。

## 退出码与错误

| 代码 | 含义 |
| --- | --- |
| 0 | 有效的分析。不支持、有条件、不完整、未知或反例结果都是有效结果。软性预算停止也以 0 退出。 |
| 1 | 无效的案例或输入文档、未知引擎或案例、格式错误的域/先验/成本文件、写入失败、硬性预算停止，或未满足 `--require-determined`。 |
| 2 | 用法错误：输入冲突、`--domain` 与 `--preset` 同时使用、先验/成本不匹配或用于多个引擎、空的引擎标记、多引擎反衬，或无效的预算覆盖。 |

使用 `-f json` 时，运行时错误以 `{"error": "..."}` 写入标准错误。完整 JSON 文档属于带版本的
充分性家族：`"document": "sufficiency"`、`"schema_version": "1"`。

## 范围

- 有限主张只在实际检查的已声明有限域内精确。
- 符号主张只适用于所示的经过审计的片段和有效域。
- 不支持、不完整、未知与评估失败都不是判断。
- 已确立理由使用已提供的值；兼容补全是假设性的。
- 已选画像不是共识、平均、排名或聚合道德判断。
- 预算统计操作，不统计时间或内存。
- 不生成由模型撰写的解释文本。
