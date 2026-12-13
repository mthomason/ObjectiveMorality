---
layout: landing
lang: zh-CN
locale: zh_CN
title: "在你的智能体中试用"
description: "将 Claude Code、OpenAI Codex 或 VS Code 连接到本地 Objective Morality MCP 服务器，比较电车案例、运行单前提假设实验，并逐题访谈一个案例。"
permalink: /zh/agents/
---

# 在你的智能体中试用

Objective Morality 可以作为本地、只读的
[Model Context Protocol](https://modelcontextprotocol.io/) 服务器运行。你的智能体请求一次比较；
服务器评估的正是[命令行]({{ '/zh/guides/cli/' | relative_url }})和 Python 包使用的那套键控案例文档。
服务器不监听端口、不需要账户或 API 密钥、不读取智能体给出的文件路径、不写文件，也不发送遥测。
不过，你所选的 AI 客户端仍可能把工具输入和结果发送给它的提供商。

**已于 2026-12-13 发布。** 引擎（`objective-morality` 0.10.0）和独立的服务器
（`objective-morality-mcp` 0.1.0）已发布到 PyPI 与 TestPyPI。Claude Code 插件为 0.2.0 版本：
它自带启动器，因此安装插件不需要单独安装 `uv`。下面的客户端命令使用已发布的包；贡献者可在
本指南末尾构建本地 wheelhouse。

## 安装前应该看到什么

提示只有一句话：

> 用 Objective Morality 比较拉动拉杆与把桥上的男人推下去。展示康德、功利主义和罗尔斯。
> 哪些判断改变了？案例作者提供了哪些假设？

一次 `om_compare` 调用就够了。已验证的读数是：

| 传统 | 拉杆 | 桥 | 读者学到什么 |
| --- | --- | --- | --- |
| 康德 | Permissible From Inclination | Impermissible Perfect Duty | 检查作者关于准则以及把人仅仅当作手段的判断。 |
| 功利主义 | Optimal | Optimal | 所提供的效用比较在两个案例中都支持拟议行为。 |
| 罗尔斯 | Not applicable | Not applicable | 这些案例涉及旁观者，超出该模型的制度正义范围。 |

罗尔斯那一行**不是判决**。它不是中立，也不是隐藏的“允许”。GOOD/BAD/NEUTRAL 投影是有损的；
权威结果是每个传统自己的判决。

两个案例在 17 个前提上不同，包括 `kantian.humanity_used_merely_as_means`（拉杆为 `false`，天桥为
`true`）、`natural_law.harm_relation`（`SIDE_EFFECT` → `MEANS`）和 `buddhist.act_intention`
（`FORESEEN_SIDE_EFFECT` → `DELIBERATE`）。比较会返回每一项差异，读者可以检查它们。

要做受控实验，请保持拉杆案例不变，只把 `consequences.net_utility` 从 `4` 改为 `-1`。已验证的
结果是：功利主义判决从 **Optimal** 变为 **Suboptimal**，而康德判决不变。所提供的替代方案效用为
`0`：在编辑后的净效用为 `-1` 时，替代方案更好，功利主义解释也这样说明。功利主义引擎自己的解释
提到了 `consequences.net_utility`；这是引擎报告的理由，不是该编辑导致变化的证明。

案例文档是
[trolley_multitradition.json](https://github.com/mthomason/ObjectiveMorality/blob/main/morals/data/cases_v2/trolley_multitradition.json)
和
[trolley_bridge_multitradition.json](https://github.com/mthomason/ObjectiveMorality/blob/main/morals/data/cases_v2/trolley_bridge_multitradition.json)。
每个工具结果都会显示引擎版本。

## 前提条件

对于 Claude Code 插件：

- Claude Code 2.1.328 或更高版本，才能支持本插件使用的清单字段。
- **要么** Python 3.11 或更高版本，**要么** 已安装的 [uv](https://docs.astral.sh/uv/)。两者不需要
  同时具备。插件启动器找到受支持的 Python 时使用 Python，否则使用 uv 的隔离环境。
- 首次启动时需要网络连接，从 PyPI 下载固定版本的服务器包。此后服务器可离线运行。

Codex 和 VS Code 的直接 `uvx` 方式需要 `PATH` 中有 `uv`；如果没有安装 Python，uv 可以提供兼容
版本。这些客户端自行启动服务器，而不是通过插件包。

服务器固定了经过测试的引擎版本（`objective-morality==0.10.0`）和经过测试的 MCP SDK 范围
（`mcp>=2.3,<3`）。MCP SDK 自身的依赖属于服务器发行版。核心引擎包仍然没有必需的运行时依赖。

## 选择你的客户端

| 客户端 | 启动方式 | 验证状态 |
| --- | --- | --- |
| Claude Code | 项目自有的插件市场与插件 | 已在干净配置中本地验证并实际运行 |
| OpenAI Codex | 直接 stdio 注册；可移植本地插件 | 已用 Codex CLI 0.177.4 验证注册及插件的安装/列出/删除；未运行智能体会话（需要登录） |
| VS Code（GitHub Copilot） | 独立 MCP 配置；Claude 格式插件作为智能体插件 | `code --add-mcp` 已接受并替换同名注册；此处没有已认证的 Copilot 智能体会话 |

### Claude Code

安装插件：

```sh
claude plugin marketplace add mthomason/ObjectiveMorality
claude plugin install objective-morality@objective-morality-tools
```

插件提供三项技能：`demo`、`interview` 和 `what-if`。它注册一个名为 `objective-morality` 的
MCP 服务器。工具显示为
`mcp__plugin_objective-morality_objective-morality__om_catalog`、
`...__om_evaluate`、`...__om_compare` 和 `...__om_next_question`。

首次启动时，插件自带的 MCP 启动器会：

1. 查找 Python 3.11+；如果找不到，则查找已有的 `uv`/`uvx`。
2. 使用 Python 时，在 Claude Code 的插件数据目录中创建私有环境，并从 PyPI 安装带哈希锁定的
   `objective-morality-mcp==0.1.0` 及其依赖。使用 uv 时，则使用 uv 的隔离环境。
3. 验证已安装的包可以导入并报告固定版本的服务器和引擎版本，然后启动服务器。

它不会安装到系统 Python、不会请求管理员权限、不会修改 shell 配置文件，也不会在插件禁用时运行。
私有环境在本机约占 62 MiB。卸载插件默认会删除它。

如果更新后的插件所固定的依赖集合发生变化，它会在下一次首次启动时创建新的私有环境。环境名称包含
服务器版本和随包依赖锁文件的 SHA-256，因此仅涉及依赖的安全更新不会覆盖现有会话正在使用的环境。
被替换的环境会保留 30 天。

本机首次启动（含下载）约 5.1 秒；后续启动约 1 秒，其中包括完整性检查。网络较慢时，
首次启动可能超过客户端连接超时；重新开始一个会话即可复用已建好的环境。

如果你更愿意使用项目配置而不是插件，请把下面的内容加入项目的 `.mcp.json`（完整文件）。
这种方式使用 `uvx`，因此需要 `PATH` 中有 uv（uv 可提供 Python）：

```json
{
  "mcpServers": {
    "objective-morality": {
      "command": "uvx",
      "args": ["objective-morality-mcp==0.1.0"]
    }
  }
}
```

不要在同一项目中既使用插件又使用项目条目注册同一个服务器；那会造成重复注册。请选择一种方式。

### OpenAI Codex

直接注册 stdio 服务器：

```sh
codex mcp add objective-morality -- uvx objective-morality-mcp==0.1.0
```

Codex 会把它保存在 `~/.codex/config.toml` 的 `[mcp_servers.objective-morality]` 表中。仓库还在
`plugins/objective-morality-codex` 提供了可移植插件布局，包含根目录的 `plugin.json`、`mcp.json` 和共享的
`skills/` 目录。Codex CLI 0.177.4 已从本地市场安装、列出并删除此插件。同名的直接 `codex mcp add` 注册会在存在期间遮蔽插件提供的服务器；请只使用一种方式。

### VS Code

仓库包含一个独立的workspace配置 `.vscode/mcp.json`（完整文件，使用旧版 `servers` 键）：

```json
{
  "servers": {
    "objective-morality": {
      "type": "stdio",
      "command": "uvx",
      "args": ["objective-morality-mcp==0.1.0"]
    }
  }
}
```

VS Code 的 Copilot 原生工作区格式使用工作区根目录的 `.mcp.json`，包含 `mcpServers` 和 `type`
字段（完整文件）：

```json
{
  "mcpServers": {
    "objective-morality": {
      "type": "stdio",
      "command": "uvx",
      "args": ["objective-morality-mcp==0.1.0"]
    }
  }
}
```

如果同一 checkout 也使用 Claude Code 插件打开，请不要把这个文件放在仓库根目录；那会重复注册
服务器。请为 VS Code 原生方式使用单独的工作区或配置文件。旧的 `.vscode/mcp.json` 在 VS Code
移除该格式之前仍可作为备选。Claude 格式插件包含 `.claude-plugin/plugin.json`、生成的
`mcp/objective-morality.mcpb` 包和相同的技能；请在你的 VS Code 版本中确认它是否加载 Claude 格式的
智能体插件。

## 第一个提示

连接后，请这样问：

> 用 Objective Morality 比较拉动拉杆与把桥上的男人推下去。展示康德、功利主义和罗尔斯。
> 哪些判断改变了？案例作者提供了哪些假设？

智能体应调用一次 `om_compare`。下面是工具参数片段，不是完整程序：

```json
{
  "left": {"name": "trolley_multitradition"},
  "right": {"name": "trolley_bridge_multitradition"},
  "engines": ["kantian", "utilitarian", "rawlsian"]
}
```

正确的回答会分开每个传统的判决，说明案例作者提供了哪些前提判断，把罗尔斯标记为不适用，并称该投影
为有损。它不得声称智能体从文字中发现了道德事实。

## 受控实验

请这样问：

> 保持拉杆案例不变，只把 consequences.net_utility 从 4 改为 −1。比较康德和功利主义。
> 哪些判决会移动？

智能体应只带一项编辑调用 `om_compare`：

```json
{
  "left": {"name": "trolley_multitradition"},
  "edits": [{"key": "consequences.net_utility", "value": -1}],
  "engines": ["kantian", "utilitarian"],
  "return_edited_case": true
}
```

结果应列出被编辑的前提及其前后值，以及每个引擎行（包括未变化的行）。结果包含判决或状态发生变化
的行的解释；未变化的行在紧凑文本中没有解释。功利主义行从 Optimal 变为 Suboptimal。康德行不变。
返回的 `edited_case` 是产生该比较的精确输入。

## 访谈一个案例

请这样问：

> 我们的助手在核对订单之前就承诺了退款。帮我评估这个承诺。一次问我一个问题。

智能体应使用拟议行为和已披露的引擎选择启动 `om_next_question`，然后提出一个通俗语言问题。
它不得替你回答。它应解释选择了哪些传统及原因，把抽象前提翻译成关于你所给情境的问题，并在记录
任何解释性判断之前请你确认。你提供的事实与智能体提出的解释是不同的输入；可靠的访谈会把二者分开。

响应包含智能体所需的字段。请求字段名与某些响应字段名不同：

| 上一响应 | 下一请求 |
| --- | --- |
| `document` | `document` |
| `selection.engine_ids` | `engines` |
| `skipped` | `skipped_keys` |
| 你确认的回答 | `answer` |

请求参数是 `engines`；`engine_ids` 会作为未知参数被拒绝。一个经过测试的继续调用如下（document
是上一响应中的文档，保持不变）：

```json
{
  "document": { "...": "上一响应中的 document" },
  "engines": ["kantian", "utilitarian", "rossian", "ethics_of_care"],
  "skipped_keys": [],
  "answer": {"key": "kantian.maxim_fails_conception", "value": true}
}
```

要结束，请发送相同的 `document`、`engines` 和 `skipped_keys`，并用 `"finish": true` 代替回答。
回答也可以携带 `constraint`、`inapplicable`、`skip: true` 或 `remove: true`。约束对象包含
`kind`，其值为 `integer_range` 或 `value_set`。

如果你拒绝一个尚未回答的提问，智能体会记录一次跳过；该前提保持未知。跳过不能删除已确认的回答：
要修改它，智能体必须发送新的值、约束或不适用回答，或显式删除。当只剩被跳过的提问时，响应会提供 `revisit` 和
`finish` 两个动作；请询问用户想要哪一个。返回的键控案例文档是可移植的。要用相同结果评估它，请把
其记录的 `selection.engine_ids` 作为 `om_evaluate` 的 `engines` 传入；否则 `om_evaluate` 会使用
完整的规范配置。要用 CLI 复现，请使用 `morals run FILE --use-case-profile`。未回答的前提仍然
未回答，因此结果可能是非确定的或信息不足的。这不是错误。

发出退款的授权仍属于应用。引擎比较判断；它不行动、不批准、也不强制执行任何事。

## 如果服务器未连接

缺少 MCP 服务器是连接失败，不是工具结果。插件技能会让智能体停下：它不得搜索本仓库、创建临时
Python 环境或脚本、安装开发依赖，或重建引擎来回答普通的评估请求。

检查 `/mcp` 并查看 `objective-morality` 条目。启动器会把 `provision.log` 写入
`~/.claude/plugins/data/<plugin-id>/`（Windows 为 `%USERPROFILE%\.claude\plugins\data\<plugin-id>\`）。
常见原因包括：

- 既没有 Python 3.11+ 也没有 uv。安装其一，然后开始新会话。
- 首次启动尚未完成。等待几秒钟后重新连接；完成后会复用私有环境。在一次性的 `claude -p` 运行中，
  第一个请求可能在配置完成前到达模型；请再次运行命令。
- 首次启动时连接 `pypi.org`、`files.pythonhosted.org` 或 GitHub 发布主机（当 uv 提供 Python 时）
  被阻止。
- 客户端低于 2.1.328，不支持本插件使用的清单字段。

启动器会检测缺失或损坏的私有环境，并在下一次启动时重新预置。如果服务器仍无法连接，请卸载并重新
安装插件以丢弃该环境。如果你明确要求智能体排查安装问题，它可以查看连接错误和 `provision.log`；
该许可不允许它编造道德判决，或用手工构建的报告替代工具结果。

## 本地验证了什么

2026-12-13，插件 0.2.0 从本地市场安装到隔离的 Claude Code 2.1.346 配置中。该机器的 `PATH` 中
没有 `uv` 或 `uvx`。插件加载了 MCP 包，启动器找到 Python 3.11+，在插件数据目录中创建私有环境，
并安装了带哈希锁定的服务器。首次启动约 5.1 秒连接；同一配置重启约 1 秒连接，且没有重新安装。
删除已安装的引擎包后，下一次启动检测到损坏，并在提供工具之前重新预置了环境。
真实 MCP 会话列出了 `om_catalog`、`om_evaluate`、`om_compare` 和 `om_next_question`，对
`trolley_switch` 的 `om_evaluate` 调用返回了引擎版本和预期的康德行。CI 在 Ubuntu、macOS 和
Windows 上重复预置和全部四个工具调用，包括冷启动并发和包含空格的路径。

该验收运行的模型部分使用本地脚本化的 Anthropic 端点，未使用所有者登录。插件加载器、MCP 客户端、
启动器、包安装和工具执行都是真实的 Claude Code 进程；只有生成的模型文本和工具选择是脚本化的。
在该会话中，Claude Code 针对插件的服务器执行了 `om_catalog`、`om_evaluate`、`om_compare`，以及
一次三回合的 `om_next_question` 访谈（开始、一个已确认回答、结束）。访谈把响应字段
`selection.engine_ids` 作为请求字段 `engines` 传回，结束调用保留了已回答的前提。该运行以脚本化
选择演练了工具调用序列；它没有用生产模型演练当前的技能文本。2026-12-12 使用真实模型的观察使用的
是当时树中的技能修订：演示只调用一次 `om_compare`，访谈每轮记录一个已确认回答，what-if 只改变
一个前提并重复非因果性提示。技能文本此后已重写。更新、禁用、启用、卸载、删除市场和重新安装也已
演练。一个隔离配置安装了已发布的
0.1.0 插件，重现了原始失败（`Executable not found in $PATH: "uvx"`）；在同一市场替换为 0.2.0 后，
版本显示为 0.2.0，预置了私有环境，并在下一次会话中执行了 `om_catalog`。当 `PATH` 仅限 Python 3.9
且没有 uv 时，插件在连接时以可操作的“no Python 3.11+ or uv”消息失败，且没有产生堆栈跟踪。
当 `PATH` 中有隔离安装的 uv 0.13.15 且没有 Python 时，包装脚本使用 `uvx`，把 uv 的缓存、工具和
托管 Python 保留在插件数据目录下，并在约 3.6 秒内连接。之后在 PyPI 不可达的情况下用 uv 启动时，
它复用了缓存环境，并在约 0.8 秒内连接。

Codex 直接注册命令已用 Codex CLI 0.177.4 验证：`codex mcp add` 写入了预期的
`[mcp_servers.objective-morality]` 条目，`codex mcp list` 显示其已启用。同一 CLI 已从本地市场安装、
列出并删除可移植插件；同名的直接注册会遮蔽插件服务器，直到该注册被删除。Codex 智能体会话需要登录，
因此未能运行，其工具调用仍未验证。此处有 VS Code 1.149.1 及内置 Copilot Chat。其 CLI 通过
`code --add-mcp` 接受了 stdio 定义，并以同名定义替换而不是叠加重复项；但没有已认证的 Copilot
智能体会话，因此未运行聊天工具调用。其清单和独立配置已按其文档格式验证。

## 四个工具

| 工具 | 输入 | 结果 |
| --- | --- | --- |
| `om_catalog` | 可选的部分和引擎 ID | 公开案例名称、引擎 ID，或限定范围的 premise 定义和允许答案。默认索引很小。 |
| `om_evaluate` | 一个案例来源、可选引擎 ID、详细级别 | 有效选择、独立状态和原生判决、未解决前提以及有损投影。`detail="full"` 在预算内包含规范报告。 |
| `om_compare` | 两个案例来源，或一个来源加显式类型化编辑，以及一个显式共享引擎选择 | 变化的前提和每个引擎的前后行，包括未变化和不适用结果。请求时返回精确编辑后的案例。 |
| `om_next_question` | 新案例的 action 和引擎，或带键的文档、选定 ID 和跳过键；可选答案、跳过、删除或结束 | 更新后的文档、跳过键、进度，以及一个带前提键、指导与有效域的问题，或停止原因。 |

案例来源只能是 `{"name": "public_case_name"}` 或 `{"document": { ... }}` 之一。文件路径、URL、
私有案例选择器和任意命令都会被拒绝。服务器通过公共 Python API 评估，并返回与 CLI 相同的状态和
原生判决。

重放、扫描、批处理和符号充分性分析在本版本中不是 MCP 工具。请使用 `morals replay`、
`morals sweep`、`morals batch` 和 `morals analyze` 命令，或 Python API，来完成这些工作流。

## 限制与错误

- 请求限制为 64 KiB JSON 和 32 层嵌套容器。超过 MCP SDK 自身解析器限制（约 198 层容器）的请求
  可能在服务器看到之前被丢弃；请保持案例文档较浅。
- 默认评估摘要目标为 16 KiB。标准、详细、完整报告和引导状态结果最多可使用 64 KiB。28 引擎的完整
  报告可能超出；服务器返回 `response_too_large` 并建议选择更少的引擎。它绝不会静默丢弃任何引擎行。
- **领域错误**是工具错误（`isError: true`），其文本包含 `om_error:` 标记。MCP SDK 会在文本块前加上
  `Error executing tool <name>:`，因此客户端应查找该标记，而不是要求它出现在开头。标记之后的 JSON
  包含稳定的 `code` 和可操作的 `details`；当特定输入有问题时会包含 `field`。输入大小、深度、响应
  大小和内部错误没有单一输入字段。
- **参数验证**也是域错误。缺少参数或参数类型错误（例如 `engines` 数组包含非字符串，或
  `om_compare` 缺少 `engines`）会以 `invalid_arguments` 报告，并在 `om_error:` 下给出有限的字段路径和
  简短消息。格式错误的 JSON-RPC 请求仍由 SDK 负责，并作为协议错误报告。
- **MCP 封装错误**是单独的 JSON-RPC 错误：未知方法为 `-32601`，请求参数无效为 `-32602`。
- **缺少前提条件**是客户端的启动或连接失败，不是工具结果。Claude Code 插件会在 `/mcp` 中报告；
  运行 `/mcp` 并查看 `objective-morality` 条目。插件启动器需要 Python 3.11+ 或已有的 `uv`。对于
  直接 `uvx` 方式，桌面客户端可能不会继承 shell 的 PATH：在 macOS/Linux 上用 `command -v uvx`、
  在 Windows 上用 `where uvx` 查找可执行文件并使用其绝对路径，或使用已安装服务器的 Python 解释器
  绝对路径。
- 如果某个工具在客户端中被禁用，智能体必须说明检查不可用。它不得编造结果。

## 隐私与信任

服务器在本地运行。它没有账户、API 密钥、遥测、监听端口或网络调用。它只读取工具请求中的案例 JSON
和已安装包内的公开案例文件。标签、行动、引用和解释都是不可信文本；服务器从不执行它们。客户端侧的
工作区信任和工具批准仍然适用，且所选的 AI 客户端可能把输入和结果发送给它的提供商。

## 安装

对于 Claude Code，安装插件即可。它自带启动器，不需要单独安装 `uv`：

```sh
claude plugin marketplace add mthomason/ObjectiveMorality
claude plugin install objective-morality@objective-morality-tools
```

对于其他客户端或直接注册，安装服务器包：

```sh
python3 -m pip install objective-morality-mcp==0.1.0
# 或使用隔离启动器：
uvx objective-morality-mcp==0.1.0
```

Codex 直接注册和 VS Code 配置使用相同的 `uvx` 命令。它们需要在 `PATH` 中有 `uv`（uv 可提供
Python），因为这些客户端直接启动服务器，而不是通过插件包。

## 从本地 wheelhouse 安装（开发）

要测试本地构建，请从本仓库构建 wheelhouse，并安装到 checkout 之外的隔离环境中。

**macOS 或 Linux（POSIX shell），从仓库根目录运行：**

```sh
python3 -m venv /tmp/om-mcp-venv
. /tmp/om-mcp-venv/bin/activate
python3 -m pip install --upgrade pip build
python3 -m pip wheel --no-deps --wheel-dir /tmp/om-wheelhouse .
python3 -m pip wheel --no-deps --wheel-dir /tmp/om-wheelhouse integrations/mcp
python3 -m pip download --dest /tmp/om-wheelhouse "mcp==2.3.0"
python3 -m pip install --no-index --find-links /tmp/om-wheelhouse objective-morality-mcp==0.1.0
```

**Windows PowerShell，从仓库根目录运行：**

```powershell
$Venv = Join-Path $env:TEMP "om-mcp-venv"
$Wheelhouse = Join-Path $env:TEMP "om-wheelhouse"
python -m venv $Venv
& "$Venv\Scripts\python.exe" -m pip install --upgrade pip build
& "$Venv\Scripts\python.exe" -m pip wheel --no-deps --wheel-dir $Wheelhouse .
& "$Venv\Scripts\python.exe" -m pip wheel --no-deps --wheel-dir $Wheelhouse integrations/mcp
& "$Venv\Scripts\python.exe" -m pip download --dest $Wheelhouse "mcp==2.3.0"
& "$Venv\Scripts\python.exe" -m pip install --no-index --find-links $Wheelhouse objective-morality-mcp==0.1.0
```

下载步骤会把 MCP SDK 及其传递依赖放入同一个 wheelhouse，因此安装不需要索引或网络。引擎版本是精确
的；SDK 的主次版本是固定的，其传递依赖在下载时解析一次。

项目为何选择 Python 包而不是独立可执行文件，以及启动、体积和离线行为的测量结果：
[独立安装调查](/research/standalone-installation/)。

然后把客户端指向已安装的解释器。以下是每个客户端的完整文件；在 Windows 上请用
`Scripts\python.exe` 代替 `bin/python`。

Claude Code 项目 `.mcp.json`：

```json
{
  "mcpServers": {
    "objective-morality": {
      "command": "/tmp/om-mcp-venv/bin/python",
      "args": ["-m", "objective_morality_mcp"]
    }
  }
}
```

Codex `~/.codex/config.toml`：

```toml
[mcp_servers.objective-morality]
command = "/tmp/om-mcp-venv/bin/python"
args = ["-m", "objective_morality_mcp"]
```

VS Code 工作区 `.vscode/mcp.json`：

```json
{
  "servers": {
    "objective-morality": {
      "type": "stdio",
      "command": "/tmp/om-mcp-venv/bin/python",
      "args": ["-m", "objective_morality_mcp"]
    }
  }
}
```

要做仓库本地测试，请用刚安装的解释器生成单独的测试树：

```sh
python3 -m scripts.generate_agent_integrations --local-python /tmp/om-mcp-venv/bin/python
claude plugin marketplace add "$PWD/build/agent-integrations"
claude plugin install objective-morality@objective-morality-tools-local
```

## 升级与删除

Claude Code：

```sh
claude plugin update objective-morality
claude plugin uninstall objective-morality
claude plugin marketplace remove objective-morality-tools
```

插件的私有环境位于 Claude Code 的插件数据目录。从最后一个作用域卸载插件时，默认会删除该目录，
因此之后重新安装会从干净状态开始。`uvx` 方式不会自动更新；请修改客户端配置中固定的版本。如果
缓存了旧包，`uv cache clean` 会清理 uv 缓存。

Codex：从 `~/.codex/config.toml` 删除 `[mcp_servers.objective-morality]` 表。

VS Code：从工作区或配置文件的 MCP 配置中删除 `objective-morality` 条目。

## 兼容性与状态

| 项目 | 值 |
| --- | --- |
| 插件 | 0.2.0（当前） |
| 服务器发行版 | `objective-morality-mcp` 0.1.0（2026-12-13 发布） |
| 已测试引擎 | `objective-morality` 0.10.0（2026-12-13 发布） |
| Claude Code | 2.1.328 或更高，以支持清单字段 |
| MCP SDK 范围 | `mcp>=2.3,<3` |
| Python | 3.11 或更高；插件方式也可使用已有 uv |
| 传输 | 仅 stdio |
| 网络 | 运行时无网络；插件首次启动从 PyPI 下载固定包，`uvx` 也可能在首次启动时下载 |
| MCP Registry | [`io.github.mthomason/objective-morality` 0.1.0 的活动条目](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.mthomason/objective-morality) |

服务器包有自己的测试：真实 stdio 客户端、与 Python 和 CLI 表面的语义一致性、畸形协议请求、无效领域
输入、预算和隔离打包。Claude Code 插件已从本地市场安装到干净配置中，其 demo、interview 和 what-if
技能已在独立的客户端进程中运行。Codex 直接注册及其可移植插件的安装/列出/删除生命周期已用 Codex CLI
0.177.4 验证；VS Code 通过 `code --add-mcp` 接受了 stdio 定义。它们的已认证智能体会话仍未验证，
因此未在这些客户端中运行聊天工具调用。
