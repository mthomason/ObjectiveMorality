---
layout: landing
lang: zh-CN
locale: zh_CN
title: "参与贡献"
description: "设置项目、运行检查，并贡献一个案例、一个引擎或一处文档修复。"
permalink: /zh/contributing/
---

# 参与贡献

原始的引擎和文档由 **Michael Thomason 亲手、用心编写**。当前的维护工作在人工审查下由 AI 编码智能体完成。欢迎学生、哲学家、工程师和审查者参与贡献。

你不需要成为 Python 专家才能参与贡献。一个论证充分的案例、一个被纠正的前提、一个更清晰的解释，或一个哲学上的反对意见，都和代码改动一样有用。

## 环境设置

需要 Python 3.11 或更高版本。引擎没有运行时依赖；开发工具位于 `dev` 附加项中。

如果你只想使用这个包，请从 [PyPI](https://pypi.org/project/objective-morality/) 安装：

```sh
python3 -m pip install objective-morality
```

以下步骤面向在仓库中工作的贡献者。

```sh
git clone https://github.com/mthomason/ObjectiveMorality.git
cd ObjectiveMorality
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
python3 -m pip install -e ".[dev]"
python3 -m pytest
python3 -m scripts.generate_docs --check
```

运行演示和 CLI 帮助以确认安装：

```sh
morals demo
morals --help
```

## 可以做什么

- **一个案例。** 添加一份键控 `objective-morality-case` 文档、一个旧版 `MoralContext` 或一项比较。参见[添加案例]({{ '/zh/guides/add-a-case/' | relative_url }})。
- **一个引擎。** 添加一个传统，包括判断类型、规则、测试和文档。参见[添加框架]({{ '/zh/guides/add-a-framework/' | relative_url }})。
- **文档。** 修正解释、添加示例或改进一个已解案例。每个可运行示例都必须检入 `docs/assets/examples/` 下，并由测试覆盖。
- **一处翻译。** 让简体中文和西班牙语镜像与英文保持一致，把 README 翻译放在 `translations/` 中，并用 `python3 -m scripts.generate_docs` 刷新生成的标签和 README 区块。
- **一个测试。** 添加回归案例、往返测试或一致性检查。
- **一次哲学审查。** 质疑一个权重、一个前提或一个代理指标。提交一个 issue，附上案例及其依赖的阅读材料。

## 标准

阅读 [AGENTS.md](https://github.com/mthomason/ObjectiveMorality/blob/main/AGENTS.md)。不可妥协的事项是：

- **Python 中使用制表符。** 编辑器配置和 `ruff format` 会强制执行。
- **为一切添加类型。** 新函数、方法和数据结构都要有注解。
- **保持公共 API。** 引擎键、判断标签、JSON 字段名、枚举名、CLI 区块和 URL 都是兼容性承诺。
- **不要静默改变判断。** 添加测试、记录原因，并更新生成的数据。
- **每个有文档的示例都能运行。** 修改案例、引擎或示例后运行 `python3 -m scripts.generate_docs`。
- **在本地做 lint，不在 CI 中。** 打开拉取请求前运行 `python3 -m scripts.check`。CI 运行测试和生成文档检查。

## 拉取请求

1. 从 `main` 分支出来，并使用描述性名称，例如 `docs/explain-rossian-weights` 或 `feat/buddhist-engine`。
2. 让改动保持聚焦。把无关工作拆开。
3. 运行 `python3 -m scripts.check`。
4. 把生成的文件与源改动一起提交。
5. 打开拉取请求，说明问题、改动以及你运行的测试。
6. 不要合并你自己的拉取请求。维护者会审查并合并。

在本仓库工作的智能体必须在报告完成前运行测试和生成文档检查，并且不得合并拉取请求。

## 贡献的许可证

通过参与贡献，你同意你的贡献以 [MIT License](https://github.com/mthomason/ObjectiveMorality/blob/main/LICENSE) 授权。项目早期修订版本（截至提交 `26b824a`）曾在 Unlicense 下发布到公有领域；该授权保留在 [历史 Unlicense 文本](https://github.com/mthomason/ObjectiveMorality/blob/26b824a42cd8cf14f9b54a8595b701c71b0263f0/LICENSE) 中。平实的解释见[许可证页面]({{ '/zh/license/' | relative_url }})。

## 相关页面

- [项目参考]({{ '/zh/reference/' | relative_url }})——架构以及每一条规则。
- [添加案例]({{ '/zh/guides/add-a-case/' | relative_url }})——输入侧。
- [添加框架]({{ '/zh/guides/add-a-framework/' | relative_url }})——引擎侧。
- [路线图]({{ '/zh/roadmap/' | relative_url }})——接下来可能做什么。
