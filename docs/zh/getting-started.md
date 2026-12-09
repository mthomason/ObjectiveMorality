---
layout: landing
lang: zh-CN
locale: zh_CN
title: "从当前版本开始"
description: "安装最近发布的版本，查看引擎要求，编写最小评估，并运行已选画像的比较、扫描、批量分析与审计重放。"
permalink: /zh/guides/getting-started/
---

# 从当前版本开始

本教程使用 0.7 架构：类型化前提契约、评估文档、已选画像、确定与未确定的判断、已选研究适配器，以及独立的充分性报告。

**版本说明。** 本文档涵盖 Objective Morality 0.7.0，即当前已发布版本（2026-12-09）。0.6.0 是
上一个已发布版本。Objective Morality 要求 Python 3.11 或更高版本。较早的 0.5.0 包仍可用于历史
完整案例流程。下面的示例使用代码检出，以便针对源代码树运行；`python3 -m pip install
objective-morality` 会从 PyPI 安装相同的 0.7.0 包。

```sh
git clone https://github.com/mthomason/ObjectiveMorality.git
cd ObjectiveMorality
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -e ".[dev]"
```

Windows 上使用 `.venv\Scripts\activate` 激活环境。引擎没有运行时依赖；`dev` 额外安装测试与文档工具。

除非某一步另有说明，请从仓库根目录运行所有命令，并把评估 JSON 文件保存在该目录。Python 示例位于 `docs/assets/examples/`。

## 1. 查看可用内容

```sh
morals --help
morals engines
morals requirements --engine rawlsian
```

`morals engines` 列出稳定 ID、显示名、契约版本、前提数量、实现 ID 与判断值。
`morals requirements` 读取所选引擎契约，而不是手写目录。
[参考页]({{ '/zh/reference/' | relative_url }}) 中的生成清单列出所有规范引擎与前提定义。

## 2. 从一个罗尔斯前提开始

保存为 `rawlsian.json`：

```json
{
  "format": "objective-morality-assessment",
  "version": "1",
  "label": "rawlsian_trust",
  "premises": {
    "cooperative_outcome.societal_trust_change": {"value": 1}
  }
}
```

```sh
morals validate rawlsian.json --engine rawlsian
morals run rawlsian.json --engine rawlsian
```

罗尔斯实现只读取一个整数：正变化返回 `Just`，负变化返回 `Unjust`。这是实现规则的事实，
不是说罗尔斯传统只需要一个数字。这个整数是实现中的信任代理，不是正义本身。

## 3. 添加两前提的康德评估

保存为 `kantian.json`：

```json
{
  "format": "objective-morality-assessment",
  "version": "1",
  "label": "kantian_promise",
  "premises": {
    "universalized_result.self_collapse": {"value": false},
    "universalized_result.contradiction_in_will": {"value": false}
  }
}
```

```sh
morals run kantian.json --engine kantian
```

该引擎需要两个前提都是精确值。两个布尔值都为 false 时返回 `Permissible`，任一为 true 时返回
`Impermissible`。

## 4. 观察未确定判断

删除第二个前提：

```json
{
  "format": "objective-morality-assessment",
  "version": "1",
  "label": "partial_kantian",
  "premises": {
    "universalized_result.self_collapse": {"value": false}
  }
}
```

```sh
morals run partial_kantian.json --engine kantian
morals validate partial_kantian.json --engine kantian
```

结果是**未确定**，并列出缺失的 `universalized_result.contradiction_in_will`。未确定不是
`NEUTRAL`、不是错误，也不是自动批准。命令退出码为 0，因为有效的部分评估也是有效结果。

## 5. 选择多个传统

```sh
morals run kantian.json --engine kantian --engine rawlsian
```

已选画像在同一个两前提康德评估上运行两个引擎。康德是确定的，而罗尔斯未确定，因为后者需要
`cooperative_outcome.societal_trust_change`。如果这里使用 `partial_kantian.json`，两个引擎都会未确定。profile-result 文档记录每个所选引擎（无论确定与否）、
状态、未解决前提，以及运行或跳过的检查。

`--engine` 可重复或逗号分隔。没有 `--engine` 的完整案例保留版本 1 的八引擎结果文档。已选运行或
任何评估文档使用带版本的 profile-result 家族。

## 6. 就绪与充分性不同

就绪表示所选引擎读取的每个前提都是精确值，**不**表示现有信息在逻辑上足以支持一个可辩护的
判断。缺失的信息不是中性信息；0.6 的未确定判断也不证明所提供前提在哲学意义上不充分。

0.7.0 发布提供独立的充分性报告：类型化的 `analyze_sufficiency` API、`morals analyze` 与
带版本的充分性文档。它把有限扫描、相关性、已确立理由与假设补全、获取、符号证明与已选画像
确定分开保留。演练见[分析一个案例]({{ '/zh/guides/analyze/' | relative_url }})，词汇见
[分析语义]({{ '/research/analysis-semantics/' | relative_url }})（英文）。

### 分析部分案例

使用上一步的部分康德评估：

```sh
morals analyze partial_kantian.json --engine kantian --reason
```

文本报告显示实际检查的有限域、扫描结果、剩余叶子的相关性以及任何理由类别。有限主张只对声明
的域精确。使用 `-f json` 获取完整的带版本充分性文档。

## 7. 运行 Python 流程

下面的完整可执行示例使用与 CLI 相同的库调用：

```python
{% include generated/examples/getting_started.py.txt %}
```

运行：

```sh
python3 docs/assets/examples/getting_started.py
```

预期：

{% include generated/getting-started-output.md %}

## 8. 比较、扫描与批量

已选适配器在 Python 中接受 `engine_ids`，在命令行使用 `--engine`：

```sh
morals compare --case trolley_switch --case trolley_fat_man --engine kantian,rawlsian
morals sweep --case trolley_switch --premise consequences.net_utility --values=-5,0,5 --engine utilitarian
morals batch --case trolley_switch --case tell_a_lie --engine kantian
```

- 已选比较在同一画像下评估两侧，并记录所选契约与每侧一致性范围。
- 已选扫描只组合一次画像，逐点评估，并且始终评估显式扫描的前提。
- 已选批量只使用所选引擎的判断与核心值。单引擎画像会标明跨传统一致性不适用，而不是报告
  平凡的“一致”。

完整 Python 示例：

```python
{% include generated/examples/research_adapters.py.txt %}
```

运行：

```sh
python3 docs/assets/examples/research_adapters.py
```

预期：

{% include generated/research-adapters-output.md %}

## 9. 重放历史审计记录

示例中保留了 v0.5.0 发布的审计记录，未作改动。它是真实历史记录，不是用当前代码重新生成的。

```python
{% include generated/examples/audit_replay.py.txt %}
```

运行：

```sh
python3 docs/assets/examples/audit_replay.py
```

预期：

{% include generated/audit-replay-output.md %}

判断与决策可以复现，但记录的源代码修订与当前树不同，因此严格重放退出 1。显式选项接受语义
匹配并打印警告：

```sh
morals replay docs/assets/examples/report_audit_v0.5.0.json
morals replay docs/assets/examples/report_audit_v0.5.0.json --allow-semantic-match
```

语义匹配只说明判断、决策、画像与策略可复现，不构成对记录的认证，也不是对原始构建的复现。

## 10. 后续阅读

- [前提契约与评估]({{ '/design/premise-contracts/' | relative_url }})（英文）— 定义、评估与
  profile-result API。
- [使用命令行]({{ '/zh/guides/cli/' | relative_url }}) — 命令、格式与退出码。
- [添加框架]({{ '/zh/guides/add-a-framework/' | relative_url }}) — 类型化自定义引擎。
- [分析一个案例]({{ '/zh/guides/analyze/' | relative_url }}) — 充分性报告、显式域、获取模型、
  符号证明与资源耗尽。
- [前提充分性]({{ '/research/premise-sufficiency/' | relative_url }})（英文）— 研究结果确立了
  什么，以及哪些问题仍然开放。
