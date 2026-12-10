---
layout: landing
lang: zh-CN
locale: zh_CN
title: "使用命令行"
description: "无需编写 Python，即可评估键控案例文档、阅读评估报告、验证输入、选择传统、比较、扫描、批量评估并重放审计记录。"
permalink: /zh/guides/cli/
---

# 使用命令行

`morals` 命令一次运行一个案例，使用与 Python 库相同的规范引擎画像。该画像有二十八个引擎。
不加 `--engine` 时会评估每个规范引擎；`--engine` 选择子集。

它是确定性的、离线的。它从不调用模型，不利的判断是结果，不是错误。引擎不会把各判断平均成
一个答案；用于比较的 GOOD/BAD/NEUTRAL 是有损投影。

## 运行它

从检出副本运行 `python3 -m morals` 与已安装的 `morals` 脚本行为完全相同。不带参数时，命令打印
帮助并以 0 退出。

```sh
morals --version
morals --help
```

命令如下：

| 命令 | 作用 |
| --- | --- |
| `morals demo` | 通过 13 个选定传统运行两份键控电车演示报告（文本）。 |
| `morals run INPUT` | 评估键控案例文档、完整案例或评估文档。`INPUT` 是 JSON 文件、表示标准输入的 `-`、捆绑完整案例的 `--case NAME`，或捆绑键控文档的 `--document-case NAME`。 |
| `morals analyze INPUT` | 报告有限确定、相关性、理由、获取、符号证据、画像确定与预算使用。对于每个规范引擎，符号请求目前返回 `UNSUPPORTED`。 |
| `morals validate INPUT` | 验证键控案例文档、完整案例或评估，并报告就绪状态。 |
| `morals new [--case NAME \| --document-case NAME]` | 写出键控模板、导出捆绑完整案例或键控文档，或用 `--interactive` 交互式编写案例。 |
| `morals compare INPUT INPUT` | 比较两个案例的前提与各引擎状态。 |
| `morals sweep INPUT` | 在一个范围或一组值上改变一个精确标量前提。 |
| `morals batch [INPUT ...]` | 评估多个案例并报告描述性汇总。 |
| `morals schema` | 打印键控案例文档 schema。`--document-format complete` 打印旧完整案例 schema。 |
| `morals replay FILE [--allow-semantic-match]` | 重放历史完整案例记录，或重新评估键控记录。默认严格匹配。 |
| `morals engines` | 列出规范引擎 ID、名称、契约版本、前提数量与判断值。 |
| `morals requirements` | 显示所选画像的前提要求与解释。 |
| `morals cases` | 列出键控文档与完整案例清单。 |

## 阅读评估报告

`run` 从执行后的画像结果构建一份 `EvaluationReport`。每种呈现形式都由它派生。

```sh
morals run --document-case trolley_multitradition --detail summary
morals run --document-case trolley_multitradition --detail standard
morals run --document-case trolley_multitradition --detail verbose
morals run --document-case trolley_multitradition --format json
morals run --document-case trolley_multitradition --format markdown --detail verbose
```

文本和 Markdown 的 `summary` 显示案例、画像、已确定与未确定引擎计数、每个已确定引擎自己的判断
与含义、每个未确定引擎的未解决前提、判断状态计数、有损的 GOOD/BAD/NEUTRAL 投影、分歧说明以及
一致性范围。`standard` 是默认级别；它增加每个引擎的执行解释、决定性前提与考虑过的前提、来源与
限制。`verbose` 增加每个提供的前提及评估状态、引擎元数据与完整的一致性范围。`full` 是
`verbose` 的别名。

JSON 形式始终是完整的带版本 `evaluation-report` 文档。它标识案例、行动、提供的前提、所选画像、
每个引擎的状态、判断状态、执行路径、判断、投影分组、分歧说明、一致性数据，以及引擎版本与源代码
修订。详情级别只改变呈现，绝不改变 JSON。

**未确定**的引擎不是中性判断。它意味着该引擎读取的至少一个前提缺失、受约束或不适用。报告会
列出是哪一个。对于有效的部分评估，`run` 以 0 退出。加上 `--require-determined` 可启用严格门禁：
报告仍会写出，但任何所选引擎未确定，或其判断不是确定的，命令就以 1 退出。因此，一个已确定但为
冲突或信息不足的发现也无法通过该门禁；仅仅产生了一个判断并不够。

`suicide` 案例仍属于回归测试，但它绝不会出现在 `morals cases` 中，也不能用 `--case` 加载。
当前演示改用两份键控电车文档。

## 案例文档与评估文档

键控案例文档是规范输入。它显式声明自己的家族：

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

每个前提条目是精确的（`{"value": ...}`）、受约束的（`{"constraint": ...}`），或不适用
（`{"inapplicable": "reason"}`）。缺失表示未知。精确的零、`false`、空列表或空映射都是值。条目
可以带有 `"source": "supplied"` 或 `"source": "converted"`；来源会被记录，但不影响评估。
`citations` 对象可以把已评估的前提键映射到来源标识；引用是记录下来的元数据。

完整案例（旧的 `MoralContext` 形状）会被转换为全精确评估。它无法表达缺失的前提。评估文档
（`format: "objective-morality-assessment"`）以相同的精确/约束/不适用词汇携带部分前提。命令
根据 `format` 与 `version` 识别文档家族；有 `premises` 字段但没有家族标识的文档是错误。

`validate` 接受相同的输入，并把结构有效性与就绪分开：

```sh
morals validate library_shift.json --engine rossian
morals validate --document-case rawlsian_out_of_scope --engine rawlsian
morals validate --case trolley_switch --engine rossian
```

结构有效的部分案例即使在所选引擎未确定时也以 0 退出。无效输入以 1 退出。

## 选择引擎

`--engine` 按稳定 ID 或精确显示名称选择一个或多个引擎。可以重复该选项，或使用逗号分隔列表：

```sh
morals run --document-case contractualist_coerced_agreement --engine contractualist,rawlsian
morals run library_shift.json --engine rossian
morals run library_shift.json --engine rossian --detail verbose
morals requirements --engine rossian --engine kantian
morals validate library_shift.json --engine rossian --require-determined
```

选择按规范注册表顺序解析。空、未知或歧义的标记会在评估前成为用法错误或运行时错误。所选引擎
若未确定，会记录其未解决的前提键，绝不会被计为 `NEUTRAL`。

## 分析充分性

`morals analyze` 报告部分案例在一个显式有限域或经审计符号片段上确定了什么。它把有限扫描、
相关性、已确立理由、假设补全、获取、符号证据、画像确定与预算耗尽分开。目前没有任何规范引擎拥有
经审计的片段，所以每个符号请求都返回 `UNSUPPORTED`。它不是第九种判断，也不是聚合的道德答案。

```sh
morals analyze partial.json --engine kantian --reason
morals analyze partial.json --engine kantian --preset research --reason
morals analyze partial.json --engine rossian --domain domain.json
morals analyze partial.json --engine rossian --prior prior.json --costs costs.json
morals analyze partial.json --engine rossian --require-determined -f json
morals analyze partial.json --engine kantian --budget evaluations=0
```

`--domain FILE` 提供显式有限声明；`--preset research` 显式选择带标签的研究切片。二者互斥。
`--prior` 与 `--costs` 必须同时提供，且只能与恰好一个所选引擎一起使用；预期成本没有默认模型。
`--reason` 计算理由家族；`--foil VERDICT` 增加排除箔的立方体，蕴含理由，并要求一个引擎。
`--budget NAME=VALUE` 为本次调用覆盖一个资源池。

不支持、有条件、不完整、未知或反例结果都是有效分析，并以 0 退出。软预算停止会写出诚实的部分
报告并以 0 退出；硬停止会写出保留的部分报告并以 1 退出。除非每个所选引擎都被有限扫描或合格的
完整符号证明无条件确定，`--require-determined` 会以 1 退出；目前没有规范引擎符合符号路径。
文档仍会写出。JSON 格式是带版本的充分性文档（`"document": "sufficiency"`、
`"schema_version": "1"`）。完整演练见[分析案例]({{ '/zh/guides/analyze/' | relative_url }})。

## 查看前提要求

`morals requirements` 读取实际的引擎契约。它显示每个所选引擎要求的前提键、类型、域、语义
描述、版本、定义身份以及引擎特定的解释。共享前提会按画像组合去重。

```sh
morals requirements
morals requirements --engine rossian --engine ethics_of_care
morals requirements --engine rawlsian -f json
```

声明的需求是引擎读取的内容，而不是说每个声明的前提对于判断都在逻辑上必要。仅由可选一致性检查
使用的前提会与引擎要求分开列出。

## 编写案例

`morals new` 默认写出键控案例文档。不带选项时写出空白模板，它是一个起点，不是对真实行动的评估：

```sh
morals new
morals new -o my_case.json
morals new --document-case trolley_multitradition -o my_case.json
morals new --case trolley_switch -o exported_complete.json
morals new --document-format complete -o legacy_template.json
```

输出始终是 JSON。`--document-case NAME` 导出捆绑的键控文档；`--case NAME` 以键控形式导出捆绑
完整案例；`--document-format complete` 写出旧完整案例形状。`new` 保护你的工作：不加 `--force`
时它拒绝替换已存在的文件，而且即使在可编辑安装中，也绝不会覆盖随包发布的案例。

## 交互式编写案例

`--interactive` 用**二十问**编写流程替代导出模式。问题来自所选引擎的前提契约，而不是另一份
手写问卷：

```sh
morals new --interactive
morals new --interactive -o my_case.json
morals new --interactive --engine kantian --engine rossian --report my_case.report.md
morals new --interactive --resume my_case.json
```

流程会询问行动、案例名称与一个或多个传统。它支持布尔、枚举、整数、文本、列表与映射控件，
并进行即时校验；在契约允许时提供跳过、不适用、整数范围与枚举集合答案。未回答的问题默认停在
“跳过”，绝不会停在肯定答案或某个实质取值上；修改答案时会预选已保存的选项、受限集合、不适用
理由或映射。每个问题都有“返回”；完成菜单提供审查、修改与带着不完整案例继续。未回答的前提保持
未知，绝不会默认成假、零或空集合；有意的空列表或空映射会作为精确答案记录。

每次回答后都会重新评估所选引擎。已确定的引擎（包括由部分判断决定的引擎）会退出问题集。当
某个引擎的整个契约只有布尔或枚举取值域时，现有的有限极小极大获取分析会为它提议下一个前提；
否则使用确定性顺序。流程不声称知道问题总数，也不声称对多引擎画像是全局最优的。

选项包括：`--engine NAME`（可重复或逗号分隔）、`-o/--output FILE`、`--resume FILE`、
`--report FILE`、`--report-format text|markdown|json`、`--detail summary|standard|verbose`、
`--plain` 与 `--force`。`--interactive` 不能与 `--case`、`--document-case` 或
`--document-format complete` 组合。

保存的文件是规范的 `objective-morality-case` 文档，可用于 `run`、`validate`、`compare`、
`sweep`、`batch` 与 `replay`。声明的画像只记录交互式引擎选择。打包的公开案例可以用
`--resume` 打开，但它是只读的：保存时会要求新路径。流程从不列出或导出非公开的 `suicide`
回归案例，并拒绝按路径打开其打包文件。

增强提示需要可选的 `interactive` 额外项。缺少它，或标准输入不是终端时，命令会打印简短说明并
继续使用编号菜单。流程完全离线，不调用模型。保存返回 0；主动不保存退出返回 0；取消
（Ctrl-C 或输入结束）返回 130，并在已知输出路径时保存草稿。
[二十问指南]({{ '/zh/guides/interactive/' | relative_url }})是完整教程。

## 比较两个案例

`morals compare` 评估两个案例并报告观察到的差异。它接受两个文件路径（最多一个 `-` 表示标准
输入），或两个捆绑完整案例名称。

```sh
morals compare library_shift.json library_shift_released.json --engine rossian
morals compare --case trolley_switch --case trolley_fat_man
morals compare original.json modified.json --format json
```

文件输入可以是键控案例文档、完整案例或评估文档。捆绑键控文档可以先用
`morals new --document-case NAME -o name.json` 导出。两个案例必须共享声明的案例画像和兼容的
前提定义。默认标签是文件名主干、`stdin` 或案例名称；`--label` 按顺序覆盖它们。

报告包含：

- 案例文档、定义、就绪状态，以及针对键控条目的前提差异。
- 每个引擎的并排行，包含其已确定判断与核心投影，或其未确定状态与未解决键。
- 只有两侧都已确定时才给出 `value_changed` 与 `core_changed`。否则，状态差异就是观察结果。
- 一致性说明与复现元数据。

报告绝不会把某个前提单独命名为判断改变的原因，因为一次比较可能同时改变多个前提。键控形式是
schema 版本 4；旧完整案例的调用方仍可使用较早的比较家族。

## 扫描一个前提

`morals sweep` 保持其他所有已评估条目不变，在一个范围或一组值上改变一个精确前提。

```sh
morals sweep case.json --premise kantian.maxim_fails_conception --values false,true
morals sweep case.json --premise consequences.net_utility --from -20 --to 20 --step 1
morals sweep --document-case contractualist_coerced_agreement --premise contractualist.unforced --values false,true
```

只有精确的整数、布尔和枚举前提可以扫描。列表、映射或文本前提会被拒绝，而不是赋予一个凭空发明的
有限域。对于整数前提，用 `--from`、`--to` 和 `--step` 给出包含端点的范围，或用 `--values`
给出显式列表。布尔和枚举前提需要 `--values`；枚举值是成员名称（`INCLINATION`，而不是
`inclination`）。

单次扫描默认最多 500 次评估。`--max` 可把上限提高到 5000，且在运行任何评估之前检查该上限。
报告把每个引擎自己的判断与其 GOOD/BAD/NEUTRAL 核心分开，记录每个测试点，并报告转变与稳定区间。
转变是相邻测试值之间观察到的差异；状态变化也算一次转变。重复的值是单独的点。

**请谨慎阅读“稳定”。** 稳定性只覆盖实际测试的值。未测试的值可能产生不同判断。这些是受控前提
下已实现模型的行为，不是概率、置信区间或哲学确定性的主张。键控 JSON 形式是 schema 版本 4。

## 批量评估

`morals batch` 评估一组案例并报告描述性计数。

```sh
morals batch case1.json case2.json case3.json
morals batch --bundled --format markdown
morals batch --bundled --engine rossian
morals batch --case trolley_switch --case trolley_fat_man
```

输入是位置文件（最多一个 `-` 表示标准输入）、一个或多个 `--case NAME` 捆绑完整案例，或
`--bundled` 表示每个公共完整案例。`--bundled` 绝不包含 `suicide`。文件输入可以是键控案例
文档、完整案例或评估文档。

键控批量按声明的案例画像与行动分组。它绝不合并无关行动或画像。对于每组，它报告每个引擎的已确定
与未确定计数、判断标签分布，以及 GOOD/BAD/NEUTRAL 分布。`partial` 表示某个案例中部分引擎已
确定、部分未确定。无效或不可读的案例会连同错误一起记录，而不是中止运行；如果任何案例失败或任何
引擎未确定，命令以 1 退出，但仍写出完整报告。引擎判断契约失败是实现错误，会向外传播。键控 JSON
形式是 schema 版本 4。

一致性是这些案例上的计数，不是正确性的度量，也不是统计频率。

## 重放审计记录

历史完整案例记录与 0.8 键控记录属于不同家族。`morals replay` 读取记录的 schema 版本并选择匹配
的路径。

```sh
morals replay report_audit.json
morals replay report_audit.json --allow-semantic-match
```

对于版本 1 或版本 2 的完整案例记录，重放会在记录的画像下重新运行记录的前提，重新应用提供方的
策略，并报告逐字段比较。默认严格匹配：判断、决定、画像、策略版本、包版本、引擎修订、引擎契约
身份、修订元数据与前提契约版本都必须一致。`--allow-semantic-match` 在判断、决定、画像与策略
一致而包、修订或契约元数据发生漂移时接受匹配，打印警告并以 0 退出。记录的自定义实现、未注册
引擎或实现身份不匹配都不受支持，绝不会被替换为规范代码。

对于版本 4 的键控记录，重放会按记录的画像解析存储的案例文档，在记录的规范实现下通过 `run_case`
重新评估，并分别报告记录的状态与判断以及重新评估的状态与判断。规则变化绝不会产生精确匹配，即使
稳定判断恰好一致。`rules_changed` 报告修订、契约或前提契约版本是否改变。

`docs/assets/examples/` 中附带的 v0.5.0 历史记录是另一种迁移检查。它的经典前提会在当前画像下
重新评估，修正后的引擎因读取新前提而未确定。因此记录中的判断不会被复现，严格重放与语义重放都会
失败。该记录仍可作为历史重放；要复现其原始输出，请使用 0.5.0 发布工件。语义匹配（在可用时）是
可复现性，不是对记录的认证。

## 面向开发者

`run`、`validate` 与 `analyze` 需要恰好一个输入：JSON 文件、表示标准输入的 `-`、
`--case NAME` 或 `--document-case NAME`。缺少输入是用法错误（退出码 2）；命令不会默默等待
标准输入。

```sh
morals run case.json
cat case.json | morals run -
morals run --case trolley_switch --format json --output report.json
morals run --document-case trolley_multitradition --format markdown --detail verbose
```

输出默认到标准输出。`-o/--output FILE` 写入文件，并拒绝覆盖命令自己的输入或包内案例。其他情况
下，输出命令会截断并替换已有输出文件，不提示也不备份。`new` 刻意不同：它以独占方式创建，除非
给出 `--force`，否则拒绝已存在的文件。

`run`、`analyze`、`replay`、`engines` 与 `cases` 的格式为 `text`（默认）、`json` 和
`markdown`；`validate` 支持 `text` 与 `json`。`run` 还接受
`--detail summary|standard|verbose`（`full` 是 `verbose` 的别名），用于文本和 Markdown；
JSON 始终是完整的机器文档。

不利的判断或未确定的决定仍以 0 退出。运行时问题、格式错误的输入或不支持的文档家族以 1 退出。
用法问题以 2 退出。使用 `--format json` 时，运行时错误以 `{"error": "..."}` 出现在标准错误，
因此脚本可以解析它。

## 面向 AI 智能体

先发现案例、阅读 schema、验证，然后运行：

```sh
morals cases --format json
morals engines --format json
morals requirements --engine rossian --format json
morals schema
morals validate --document-case trolley_multitradition --format json
morals run --document-case trolley_multitradition --format json
morals new --document-case trolley_multitradition -o my_case.json
morals compare my_case.json my_case.json --format json
```

`morals schema` 打印由引擎自己的前提定义生成的 JSON Schema draft-07。`validate` 使用与 `run`
相同的定义，一次报告所有问题，并拒绝未知的前提键。这比旧完整案例的 Python 反序列化器更严格。

JSON 报告是带版本的文档：

```json
{
  "schema_version": "2",
  "document": "evaluation-report",
  "case": {"label": "library_shift", "action": "I promised...", "premises": []},
  "profile": {"contract_version": "1", "engine_ids": ["rossian"], "premise_keys": []},
  "summary": {"total": 1, "determined": 1, "undetermined": 0, "judgment_counts": {"determinate": 1}},
  "engines": [
    {
      "engine_id": "rossian",
      "display_name": "Rossian",
      "status": "determined",
      "judgment_status": "determinate",
      "partial_basis": false,
      "evaluand": "one act's prima facie status",
      "question": "Which prima facie duties does the act honor and violate?",
      "interpretation_id": "rossian.prima-facie-partial-order.v3",
      "maturity": "defensible-with-limitations",
      "premises": ["duty_assessment.duties_upheld"],
      "verdict": {"label": "Prima Facie Overridden", "member": "PRIMA_FACIE_OVERRIDDEN", "verdict_type": "RossianMoralVerdict", "quality": "...", "judgment_status": "determinate"},
      "core_projection": "BAD",
      "missing": [],
      "constrained": [],
      "inapplicable": [],
      "branch_id": "violated_duty_outweighs_upheld",
      "decisive_premises": ["rossian.violated_degrees"],
      "considered_premises": ["duty_assessment.duties_upheld"],
      "explanation": "The strongly violated duty outweighs ...",
      "sources": ["Ross, The Right and the Good (1930; reprint 2002)"],
      "public_sources": ["Ross, The Right and the Good (1930; reprint 2002)"],
      "limitations": ["The case supplies one act's prima facie assessment ..."]
    }
  ],
  "projection": {"scale": "GOOD/BAD/NEUTRAL", "groups": [{"core": "BAD", "engines": ["Rossian"]}], "caveat": "..."},
  "divergence_notes": [],
  "consistency": {"checks_run": [], "checks_skipped": [], "notes": []},
  "engine": {"version": "0.8.0", "revision": "...", "revision_scope": "builtin_engine_sources_only", "revision_authentication": false, "premise_contract_version": "1"}
}
```

前提会按引擎接收到的原样回显，引擎版本与源代码修订也会记录，因此一次运行可以被复现。判断条目中的
`quality` 文本解释已实现的规则；它不是该传统更广泛哲学主张的独立证据。GOOD/BAD/NEUTRAL 核心是
有损比较投影，不是共识或平均值。
