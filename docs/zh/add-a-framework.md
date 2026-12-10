---
layout: landing
lang: zh-CN
locale: zh_CN
title: "添加框架"
description: "使用前提定义、前提视图、引擎契约、判断类型、注册与键控案例评估构建类型化引擎。"
permalink: /zh/guides/add-a-framework/
---

# 添加框架

引擎读取一个小型、类型化的前提视图并返回判断。前提契约是公开的：它列出引擎读取的每个叶子、
验证值的定义，以及引擎对其含义的解释。

本指南扩展哲学模型，不要求读者理解运行器内部。完整示例使用规范的 0.8 契约和键控案例文档。

## 组成部分

1. **判断类型**继承 `PhilosophicalMoralValue`，把每个成员映射到共享的
   `GOOD`/`BAD`/`NEUTRAL`。
2. **前提定义**是引擎读取叶子的稳定 `PremiseDefinition`。当键、类型、域、所有者与
   `semantics_id` 一致时复用内置定义；含义不同时定义新的前提。
3. **类型化前提视图**是一个冻结 dataclass，只包含引擎读取的叶子。
4. **引擎契约**把每个视图字段绑定到定义，并声明视图与判断类型。
5. **引擎**在视图上实现 `evaluate_case(action, premises)`。

## 完整示例

这个示例引擎**不是**规范的斯多葛传统。它复用共享的 `PREMISE_NET_UTILITY` 定义，添加一个自定义
布尔前提 `custom.stoic_control`，并返回自己的小型判断类型。自定义键让这个示例规则与规范斯多葛
契约保持区分；后者以自己的斯多葛语义声明 `stoic.action_within_control` 前提。

```python
{% include generated/examples/add_framework.py.txt %}
```

从项目根目录运行它：

```sh
python3 docs/assets/examples/add_framework.py
```

预期：

{% include generated/add-framework-output.md %}

引擎在类上声明契约。只在当前 runner 上注册，不修改包注册表：

```python
runner = MoralEngineRunner()
runner.register_engine("Stoic Control", StoicControlEngine())
runner.select(["stoic_control"])
```

`parse_case_document` 会根据 runner 当前选中的画像验证键控文档，`run_case` 通过类型化视图评估它。
示例同时提供共享前提的精确值（`consequences.net_utility = 3`）与自定义前提的精确值
（`custom.stoic_control = true`）。缺少自定义前提时，这个引擎会是未确定，而不是凭空产生值。

## 共享前提与不同定义

当键、版本、值类型、域约束、所有者与 `semantics_id` 一致时，定义是兼容的。只有在引擎使用相同
代理含义时才复用 `PREMISE_NET_UTILITY`。若含义、类型、域或所有者不同，请定义不同的键与
`semantics_id`；组合会拒绝不兼容的内置前提重定义。

自定义定义随引擎契约一起提供。先注册并选择引擎，再解析案例，这样画像就会声明自定义键：

```python
runner = MoralEngineRunner()
runner.register_engine("Stoic Control", StoicControlEngine())
runner.select(["stoic_control"])
loaded = parse_case_document(DOCUMENT, runner.profile)
```

键控案例文档不能嵌入定义：它的前提键必须由所选画像声明。低层级的
`AssessedCase.from_entries` 路径也可以显式接受自定义定义，但带所选画像的键控文档才是规范输入。

## 实现身份

自定义引擎只在单个 runner 上注册，在 profile-result 文档中 `canonical: false`。实现 ID 标识
类（本脚本中是 `__main__:StoicControlEngine`）。包源代码修订只覆盖内置引擎文件，因此该引擎的
`revision_covered: false`。复现需要提供指定的实现与自定义定义；修订号不是认证签名。

## 加入软件包

要把引擎加入规范包：

1. 把新前提定义加入引擎模块；共享定义加入 `morals/philosophy/contracts.py`。
2. 把类型化视图放在引擎声明它的地方；共享视图放在 `morals/philosophy/premise_views.py`。
3. 把判断类型加入引擎模块或 `morals/philosophy/values.py`。
4. 在 `morals/philosophy/traditions/` 定义 `EngineContract` 并实现引擎，声明契约。
5. 通过 traditions 包和相关 `__all__` 列表导出。
6. 在 `morals/philosophy/canonical.py` 的 `CANONICAL_ENGINE_REGISTRY` 添加带稳定实现 ID 的
   `EngineRegistration`。
7. 为每个判断、契约/视图一致性、注册表顺序、选择与生成文档添加测试。
8. 运行 `python3 -m scripts.generate_docs` 与 `python3 -m scripts.check`。

引擎 ID 与显示名会成为公开身份，发布后不要重命名。引擎修订会自动发现每个哲学模块，因此新的
传统模块不需要第二条清单。

## 不要随意扩展义务

`DutyType` 是封闭的：七个成员是 W. D. Ross 的表面义务，Rossian 权重依赖它们。引擎需要其他
义务时，给它自己的前提与字段，而不是扩展 `DutyType`。

`RelationshipType` 与 `ImpactSubject` 服务于关怀伦理规则。修正后的引擎在
`morals/philosophy/traditions/ethics_of_care.py` 中使用显式关系表：每个关系类型都有声明的
被关怀对象。新增关系意味着有意添加表项、测试与参考条目；不存在静默的权重回退。

## 一致性检查

规范一致性检查位于 `morals/philosophy/consistency.py`，并声明所需的引擎与前提。自定义引擎
不必有检查；若它需要与其他模型比较，在那里添加检查，并保持信息性而非错误。

## 检查清单

- [ ] 引擎返回声明的判断类型，而非字符串或 `None`。
- [ ] `to_core()` 把每个成员映射到 `GOOD`、`BAD` 或 `NEUTRAL`。
- [ ] 视图只包含文档化叶子，并与契约绑定一致。
- [ ] 仅在含义真正共享时复用定义。
- [ ] 所选画像在解析案例之前声明了自定义定义。
- [ ] 注册与选择有测试。
- [ ] 如实说明实现身份与修订覆盖范围。
- [ ] `python3 -m scripts.check` 通过。

## 相关页面

- [前提契约与评估]({{ '/design/premise-contracts/' | relative_url }})（英文）——定义、评估与
  profile-result API。
- [从规范画像开始]({{ '/zh/guides/getting-started/' | relative_url }})——入门流程。
- [项目参考]({{ '/zh/reference/' | relative_url }})——每个现有契约与规则。
