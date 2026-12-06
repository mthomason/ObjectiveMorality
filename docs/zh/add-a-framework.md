---
layout: landing
lang: zh-CN
locale: zh_CN
title: "添加框架"
description: "实现一个新的道德引擎，为它提供判断类型，并在运行器上注册它。"
permalink: /zh/guides/add-a-framework/
---

# 添加框架

一个引擎是一个只做一件事的小类：读取 `MoralContext` 并返回一个判断。判断是一个 `PhilosophicalMoralValue` 子类，它知道如何把自己映射到共享的 `GOOD`/`BAD`/`NEUTRAL` 核心，并解释自己的标签。

## 契约

引擎继承 `MoralEngine` 并实现：

```python
def evaluate(self, action: str, context: MoralContext) -> PhilosophicalMoralValue: ...
```

判断类型继承 `PhilosophicalMoralValue` 并实现：

```python
def to_core(self) -> MoralValue: ...


def moral_quality(self) -> str: ...
```

运行器存储 `value_obj`（你的枚举成员）、`value_str`（它的显示标签）、`quality`（你的解释）和 `core`（共享值）。除此之外没有别的要求。

## 完整示例

下面的示例定义了一个 Stoic（斯多葛式）判断类型和一个 Stoic 引擎，在一个运行器上注册该引擎，并打印它的判断。它不修改包的注册表。

```python
{% include generated/examples/add_framework.py.txt %}
```

从项目文件夹运行它：

```sh
python3 add_framework.py
```

预期：

{% include generated/add-framework-output.md %}

该案例返回 `INDIFFERENT`，因为行动的净繁荣为零且合作稳定。Stoic 引擎把这视为行动者控制之外的事情。不同的规则会返回不同的标签；要点在于引擎明确说明它读取哪些前提。

## 把引擎加入包

要让引擎成为默认的“八加”注册表的一部分：

1. **实现它**，放在 `morals/philosophy/traditions/` 下以该传统命名的新文件中。
2. **添加判断类型**，加入 `morals/philosophy/values.py` 及其 `__all__`。
3. **重新导出引擎类**，从 `morals/philosophy/traditions/__init__.py`、`morals/philosophy/__init__.py` 和包根 `morals/__init__.py` 导出。
4. **注册它**，在 `MoralEngineRunner.engines` 中用稳定的名称。该名称是 JSON、文档和下游代码使用的公共键；以后不要重命名它。
5. **加入修订清单**，在 `morals/adapters/revision.py` 中。若缺少哲学模块，`tests/test_revision.py` 会失败。
6. **添加测试**，覆盖引擎可能返回的每个判断、一个检验每个分支的案例，以及一个确认默认注册表顺序仍符合预期的测试。
7. **更新文档**：引擎表、参考规则、枚举清单以及任何生成的数据。
8. **重新生成**，运行 `python3 -m scripts.generate_docs`，并运行 `python3 -m scripts.check`。

对于一次性实验，`runner.register_engine("Stoic", StoicEngine())` 就足够了。注册是按运行器进行的；它不会修改类默认值，因此测试和其他调用者不受影响。

## 不要随意添加义务

`DutyType` 是有意封闭的。它的七个成员是 W. D. Ross 的 prima facie duties（初始义务），而 Rossian 权重恰好假定这些义务。在没有匹配权重、测试和文档的情况下添加成员，会静默改变 Rossian 模型。如果你的引擎需要一种新的义务，请给你的引擎自己的字段或判断词汇，而不是扩展 `DutyType`。

`RelationshipType` 和 `ImpactSubject` 更开放，但它们会进入 Ethics of Care（关怀伦理）规则。没有权重的新关系会回退到 0.5。添加一个关系时，要同时添加权重、测试和参考条目。

## 一致性检查

运行器默认记录四种张力。新引擎不需要检查，但如果它提出的主张应当与另一个模型比较，请在 `_perform_consistency_checks` 中添加检查。让检查保持信息性：日志是给人类的提示，不是错误。

## 检查清单

- [ ] 引擎返回一个 `PhilosophicalMoralValue`，而不是字符串。
- [ ] `to_core()` 把每个成员映射到 `GOOD`、`BAD` 或 `NEUTRAL`。
- [ ] `moral_quality()` 用引擎自己的词汇解释标签。
- [ ] 引擎只读取它记录在案的字段。
- [ ] 注册表名称稳定且唯一。
- [ ] 测试覆盖每个返回值以及注册表顺序。
- [ ] 参考文档、生成的清单和文档都已更新。
- [ ] `python3 -m scripts.check` 通过。

## 相关页面

- [项目参考]({{ '/zh/reference/' | relative_url }})——运行器、结果形状以及每条现有规则。
- [添加案例]({{ '/zh/guides/add-a-case/' | relative_url }})——输入侧。
- [参与贡献]({{ '/zh/contributing/' | relative_url }})——环境设置和标准。
