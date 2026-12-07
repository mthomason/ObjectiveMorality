---
layout: landing
lang: zh-CN
locale: zh_CN
title: "添加框架"
description: "使用前提定义、前提视图、引擎契约、判断类型、注册与评估案例构建类型化引擎。"
permalink: /zh/guides/add-a-framework/
---

# 添加框架

引擎读取一个小型、类型化的前提视图并返回判断。前提契约是公开的：它列出引擎读取的每个叶子、
验证值的定义，以及引擎对其含义的解释。

本指南扩展哲学模型，不要求读者理解运行器内部。完整示例使用开发树中的 0.6 API。

## 组成部分

1. **判断类型**继承 `PhilosophicalMoralValue`，把每个成员映射到共享的
   `GOOD`/`BAD`/`NEUTRAL`。
2. **前提定义**是引擎读取叶子的稳定 `PremiseDefinition`。当键、类型、域、所有者与
   `semantics_id` 一致时复用内置定义；含义不同时定义新的前提。
3. **类型化前提视图**是一个冻结 dataclass，只包含引擎读取的叶子。
4. **引擎契约**把每个视图字段绑定到定义，并声明视图与判断类型。
5. **引擎**在视图上实现 `evaluate_case(action, premises)`。

## 完整示例

斯多葛示例复用共享的 `consequences.net_flourishing`，并添加一个自定义布尔前提
`custom.stoic_control`。没有内置定义能表达“结果是否在行动者控制之内”，所以需要新的前提。

```python
{% include generated/examples/add_framework.py.txt %}
```

运行：

```sh
python3 docs/assets/examples/add_framework.py
```

预期：

{% include generated/add-framework-output.md %}

引擎在类上声明契约。只在当前 runner 上注册，不修改包注册表：

```python
runner = MoralEngineRunner()
runner.register_engine("Stoic", StoicEngine())
runner.select(["stoic"])
```

`run_case` 通过类型化视图评估 `AssessedCase`。示例同时提供共享前提与自定义前提的精确值；
缺少自定义前提时，引擎会是未确定，而不是凭空产生值。

## 共享前提与不同定义

当键、版本、值类型、域约束、所有者与 `semantics_id` 一致时，定义是兼容的。只有在引擎使用相同
代理含义时才复用 `PREMISE_NET_FLOURISHING`。若含义、类型、域或所有者不同，请定义不同的键与
`semantics_id`；组合会拒绝不兼容的内置前提重定义。

构造或验证评估时必须提供自定义定义：

```python
case = AssessedCase.from_entries(
	"returned_wallet",
	{...},
	[PREMISE_NET_FLOURISHING, CONTROL],
)
```

## 实现身份

自定义引擎只在单个 runner 上注册，在 profile-result 文档中 `canonical: false`。实现 ID 标识
类（脚本中通常是 `__main__:StoicEngine`）。包源代码修订只覆盖内置引擎文件，因此该引擎的
`revision_covered: false`。复现需要提供指定的实现与自定义定义；修订号不是认证签名。

## 加入软件包

要把引擎加入规范包：

1. 在 `morals/philosophy/contracts.py` 添加新前提定义。
2. 在 `morals/philosophy/premise_views.py` 添加类型化视图。
3. 在 `morals/philosophy/values.py` 添加判断类型。
4. 在 `morals/philosophy/contracts.py` 定义 `EngineContract`。
5. 在 `morals/philosophy/traditions/` 实现引擎并声明契约。
6. 通过 traditions 包、`morals/philosophy/__init__.py` 和包根导出。
7. 在 `DEFAULT_ENGINE_REGISTRY` 添加带稳定实现 ID 的 `EngineRegistration`。
8. 在 `morals/adapters/revision.py` 的 `ENGINE_FILES` 添加模块。
9. 为每个判断、契约/视图一致性、注册表顺序、选择与生成文档添加测试。
10. 运行 `python3 -m scripts.generate_docs` 与 `python3 -m scripts.check`。

引擎 ID 与显示名会成为公开身份，发布后不要重命名。

## 不要随意扩展义务

`DutyType` 是封闭的：七个成员是罗斯的表面义务，罗尔斯权重依赖它们。引擎需要其他义务时，给它
自己的前提与字段，而不是扩展 `DutyType`。

`RelationshipType` 与 `ImpactSubject` 服务于关怀伦理规则。新增关系没有权重时会回退到 0.5；
请有意添加权重、测试与参考条目。

## 一致性检查

规范一致性检查位于 `morals/philosophy/consistency.py`，并声明所需的引擎与前提。自定义引擎
不必有检查；若它需要与其他模型比较，在那里添加检查，并保持信息性而非错误。

## 检查清单

- [ ] 引擎返回声明的判断类型，而非字符串或 `None`。
- [ ] `to_core()` 把每个成员映射到 `GOOD`、`BAD` 或 `NEUTRAL`。
- [ ] 视图只包含文档化叶子，并与契约绑定一致。
- [ ] 仅在含义真正共享时复用定义。
- [ ] 构造与验证评估时提供自定义定义。
- [ ] 注册与选择有测试。
- [ ] 如实说明实现身份与修订覆盖范围。
- [ ] `python3 -m scripts.check` 通过。

## 相关页面

- [前提契约与评估]({{ '/design/premise-contracts/' | relative_url }})（英文）
- [从 0.6 开发版本开始]({{ '/zh/guides/getting-started/' | relative_url }})
- [项目参考]({{ '/zh/reference/' | relative_url }})
