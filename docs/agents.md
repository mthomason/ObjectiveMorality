---
layout: landing
title: "Try it in your agent"
description: "Connect Claude Code, OpenAI Codex, or VS Code to the local Objective Morality MCP server, compare the trolley cases, run a one-premise what-if, and interview a case one question at a time."
permalink: /agents/
---

# Try it in your agent

Objective Morality can run as a local, read-only
[Model Context Protocol](https://modelcontextprotocol.io/) server. Your agent asks for a
comparison; the server evaluates the same keyed case documents the
[command line]({{ '/guides/cli/' | relative_url }}) and the Python package use. The server starts
no listener, needs no account or API key, reads no file path from the agent, writes no file, and
sends no telemetry. Your chosen AI client may still transmit the tool inputs and results to its
provider.

**Release preparation (2026-12-13).** The server distribution (`objective-morality-mcp` 0.1.0) and
the engine (`objective-morality` 0.10.0) are prepared for release but are **not yet published** on
PyPI, TestPyPI, or the MCP Registry. The current published core release remains 0.9.1. The client
setup sections below assume the post-publication packages; until publication, use the local
wheelhouse route in [Install before publication](#install-before-publication-local-wheelhouse).

## What you should see before installing

The prompt is one sentence:

> Use Objective Morality to compare pulling the lever with pushing the man off the bridge. Show
> Kant, utilitarianism and Rawls. Which judgments changed? Which assumptions did the case author
> supply?

One `om_compare` call is enough. The tested reading is:

| Tradition | Lever | Bridge | What the reader learns |
| --- | --- | --- | --- |
| Kantian | Permissible From Inclination | Impermissible Perfect Duty | Examine the author's judgments about the maxim and about using a person as a means. |
| Utilitarian | Optimal | Optimal | The supplied utility comparison favors the proposed act in both cases. |
| Rawlsian | Not applicable | Not applicable | These cases concern a bystander, outside this model's scope of institutional justice. |

The Rawlsian row is **not a verdict**. It is not neutral and it is not a hidden "permissible". The
GOOD/BAD/NEUTRAL projection is lossy; the authoritative result is each tradition's own verdict.

The two cases differ in 17 premises, including `kantian.humanity_used_merely_as_means` (`false` on
the lever, `true` on the bridge), `natural_law.harm_relation` (`SIDE_EFFECT` → `MEANS`), and
`buddhist.act_intention` (`FORESEEN_SIDE_EFFECT` → `DELIBERATE`). The comparison returns every
difference, so a reader can inspect them.

To run a controlled experiment, keep the lever case fixed and change only
`consequences.net_utility` from `4` to `-1`. The tested result is that the utilitarian verdict moves
from **Optimal** to **Suboptimal**, while the Kantian verdict does not change. The supplied
alternative has utility `0`: with the edited net utility of `-1`, the alternative is better, and the
utilitarian explanation says so. The engine's own explanation names `consequences.net_utility`; that
is the engine's reported reason, not proof that the edit caused the change.

The case documents are
[trolley_multitradition.json](https://github.com/mthomason/ObjectiveMorality/blob/main/morals/data/cases_v2/trolley_multitradition.json)
and
[trolley_bridge_multitradition.json](https://github.com/mthomason/ObjectiveMorality/blob/main/morals/data/cases_v2/trolley_bridge_multitradition.json).
The engine version is shown in every tool result.

## Prerequisites

- Python 3.11 or later.
- Either [uv](https://docs.astral.sh/uv/) (which provides `uvx`) or a Python environment with the
  server installed.
- One supported client: Claude Code, OpenAI Codex, or VS Code with an MCP-capable agent.

The server pins the tested engine version (`objective-morality==0.10.0`) and a tested MCP SDK range
(`mcp>=2.3,<3`). The MCP SDK's own dependencies belong to the server distribution. The core engine
package remains free of required runtime dependencies.

## Choose your client

| Client | Launch route | Status in this release preparation |
| --- | --- | --- |
| Claude Code | Project-owned plugin marketplace and plugin | Validated and exercised locally in a clean profile |
| OpenAI Codex | Direct stdio registration; portable local plugin | Registration and plugin install/list/remove validated with Codex CLI 0.177.4; agent session not run (login required) |
| VS Code (GitHub Copilot) | Standalone MCP configuration; Claude-format plugin as an agent plugin | `code --add-mcp` accepted and replaced a same-name registration; no authenticated Copilot agent session here |

### Claude Code

Once the server package is published:

```sh
claude plugin marketplace add mthomason/ObjectiveMorality
claude plugin install objective-morality@objective-morality-tools
```

The plugin provides three skills: `demo`, `interview`, and `what-if`. It registers one MCP server
named `objective-morality`. The server tools appear as
`mcp__plugin_objective-morality_objective-morality__om_catalog`,
`...__om_evaluate`, `...__om_compare`, and `...__om_next_question`.

If you prefer a project configuration instead of the plugin, add this to the project's `.mcp.json`
(a complete file):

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

Do not use both the plugin and the project entry for the same server in one project; that creates
duplicate registrations. Choose one.

### OpenAI Codex

Register the stdio server directly:

```sh
codex mcp add objective-morality -- uvx objective-morality-mcp==0.1.0
```

Codex stores this in `~/.codex/config.toml` as a `[mcp_servers.objective-morality]` table. The
repository also ships a portable plugin layout at `plugins/objective-morality-codex` with root
`plugin.json`, `mcp.json`, and the shared `skills/` directory. Codex CLI 0.177.4 installed, listed,
and removed this tree from a local marketplace; the `uvx` launch remains a preview until the server
is published. A direct `codex mcp add` registration with the same name shadows the plugin-provided
server while it exists; use one route, not both.

### VS Code

The repository includes a standalone workspace configuration at `.vscode/mcp.json` (a complete
file, using the legacy `servers` key):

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

VS Code's Copilot-native workspace format uses a workspace-root `.mcp.json` with `mcpServers` and
a `type` field (a complete file):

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

Do not put this file at the repository root when the same checkout is also opened with the Claude
Code plugin; that would register the server twice. Use a separate workspace or profile for the
native VS Code route. The legacy `.vscode/mcp.json` remains a fallback until VS Code removes that
format. The Claude-format plugin contains `.claude-plugin/plugin.json`, `.mcp.json`, and the same
skills; whether your VS Code build loads Claude-format agent plugins should be checked in the
client.

## First prompt

After connecting, ask:

> Use Objective Morality to compare pulling the lever with pushing the man off the bridge. Show
> Kant, utilitarianism and Rawls. Which judgments changed? Which assumptions did the case author
> supply?

The agent should call `om_compare` once. The following is a tool-argument fragment, not a complete
program:

```json
{
  "left": {"name": "trolley_multitradition"},
  "right": {"name": "trolley_bridge_multitradition"},
  "engines": ["kantian", "utilitarian", "rawlsian"]
}
```

A sound answer separates each tradition's verdict, says which premise judgments the case author
supplied, marks Rawlsian as not applicable, and calls the projection lossy. It must not say that the
agent discovered a moral fact from the prose.

## Controlled experiment

Ask:

> Keep the lever case fixed and change only consequences.net_utility from 4 to −1. Compare Kant and
> utilitarianism. Which verdicts move?

The agent should call `om_compare` with exactly one edit:

```json
{
  "left": {"name": "trolley_multitradition"},
  "edits": [{"key": "consequences.net_utility", "value": -1}],
  "engines": ["kantian", "utilitarian"],
  "return_edited_case": true
}
```

The result should list the edited premise with its before and after values and every engine row
(including unchanged rows). It includes explanations for rows whose verdict or status changed; an
unchanged row has no explanation in the compact text. The utilitarian row changes from Optimal to
Suboptimal. The Kantian row does not change. The returned `edited_case` is the exact input that
produced the comparison.

## Interview a case

Ask:

> Our assistant promised a refund before checking the order. Help me assess that promise. Ask one
> question at a time.

The agent should start `om_next_question` with the proposed action and a disclosed engine selection,
then ask one plain-language question. It must not answer for you. If you decline a question that
has not been answered, the agent records a skip; the premise remains unknown. A skip cannot remove a
confirmed answer: to revise one, the agent must send a new value, constraint, or inapplicable answer,
or an explicit removal. When every remaining question is skipped, the server asks whether to revisit
one or finish. The returned keyed case document is portable: the application can save it, run
`om_evaluate`, or reproduce it with the CLI.

Authorization to issue a refund stays with the application. The engine compares judgments; it does
not act, approve, or enforce anything.

## What was verified locally

On 2026-12-12, the plugin was installed from a local marketplace in a clean Claude Code 2.1.346
profile. The demo prompt called `om_compare` once and reported the expected three verdicts. The
interview skill asked one question, recorded a confirmed answer in a second process, and asked the
next question; it did not answer for the user. The what-if skill changed only
`consequences.net_utility` from `4` to `-1`, reported Utilitarian Optimal → Suboptimal and an
unchanged Kantian verdict, and repeated the non-causation caveat. Update, disable, enable, uninstall,
marketplace removal, and reinstallation all succeeded; uninstalling left no active MCP
registration. A project `.mcp.json` with the same server name shadowed the plugin registration
while it existed, and removing it restored the plugin; no duplicate tool execution occurred. These
are live client observations, distinct from the protocol tests that run without a model.

The Codex direct-registration command was validated with Codex CLI 0.177.4: `codex mcp add` wrote
the expected `[mcp_servers.objective-morality]` entry and `codex mcp list` reported it enabled. The
same CLI installed, listed, and removed the portable plugin from a local marketplace, and a
same-name direct registration shadowed the plugin server until it was removed. A Codex agent session
could not run without a login, so its tool calls remain unverified. VS Code 1.149.1 with bundled
Copilot Chat was present. Its CLI accepted the stdio definition through `code --add-mcp` and replaced a
same-name definition rather than stacking a duplicate; no authenticated Copilot agent session was
available, so no chat tool call was run. Its manifests and standalone configuration were validated
against their documented shapes.

## The four tools

| Tool | Inputs | Result |
| --- | --- | --- |
| `om_catalog` | Optional section and engine IDs | Public case names, engine IDs, or scoped premise definitions and allowed answers. The default index is small. |
| `om_evaluate` | One case source, optional engine IDs, detail level | Effective selection, independent statuses and native verdicts, unresolved premises, and a lossy projection. `detail="full"` includes the canonical report within the response budget. |
| `om_compare` | Two case sources, or one source plus typed edits, and an explicit shared engine selection | Changed premises and every before/after engine row, including unchanged and inapplicable results. The exact edited case is returned on request. |
| `om_next_question` | An action and engines for a new case, or a keyed document with selected IDs and skipped keys; optional answer, skip, removal, or finish | Updated document, skipped keys, progress, and one question with premise key, guidance, and valid domain, or a reason to stop. |

A case source is exactly one of `{"name": "public_case_name"}` or `{"document": { ... }}`. File
paths, URLs, private case selectors, and arbitrary commands are rejected. The server evaluates
through the public Python API and returns the same statuses and native verdicts as the CLI.

Replay, sweep, batch, and symbolic sufficiency analysis are not MCP tools in this release. Use the
`morals replay`, `morals sweep`, `morals batch`, and `morals analyze` commands, or the Python API,
for those workflows.

## Limits and errors

- Requests are limited to 64 KiB of JSON and 32 nested containers. Requests nested beyond the MCP
  SDK's own parser limit (roughly 198 containers) may be dropped before the server sees them;
  keep case documents shallow.
- A default evaluation summary targets 16 KiB. Standard, verbose, full-report, and guided-state
  results may use 64 KiB. A full 28-engine report can exceed that; the server returns
  `response_too_large` with a suggestion to select fewer engines. It never drops an engine row
  silently.
- A **domain error** is a tool error (`isError: true`) whose text contains the `om_error:` marker.
  The MCP SDK prefixes the text block with `Error executing tool <name>:`, so clients should find
  the marker rather than require it at the start. The JSON after the marker contains a stable `code`
  and actionable `details`; it includes a `field` when a specific input is at fault. Input-size,
  depth, response-size, and internal errors have no single input field.
- **Argument validation** is also a domain error. A missing or wrong-typed argument, such as an
  `engines` array containing non-strings or a missing `engines` on `om_compare`, is reported as
  `invalid_arguments` with bounded field paths and short messages under `om_error:`. The SDK still
  owns malformed JSON-RPC requests and reports them as protocol errors.
- **MCP envelope errors** are separate JSON-RPC errors: `-32601` for an unknown method and `-32602`
  for invalid request parameters.
- A **missing prerequisite** is a client spawn or connection failure, not a tool result. A desktop
  client may not inherit your shell PATH. Find the executable with `command -v uvx` on macOS/Linux
  or `where uvx` on Windows, and use its absolute path, or use an absolute Python interpreter that
  has the server installed.
- If a tool is disabled in the client, the agent must say the check is unavailable. It must not
  invent a result.

## Privacy and trust

The server runs locally. It has no account, API key, telemetry, listening port, or network call. It
reads only the case JSON in the tool request and the bundled public case files inside the installed
package. Labels, actions, citations, and explanations are untrusted text; the server never executes
them. Client-side workspace trust and tool approval still apply, and the chosen AI client may send
the inputs and results to its provider.

## Install after publication

These commands become usable only after both `objective-morality` 0.10.0 and
`objective-morality-mcp` 0.1.0 are published:

```sh
python3 -m pip install objective-morality-mcp==0.1.0
# or use the isolated launcher:
uvx objective-morality-mcp==0.1.0
```

For the Claude Code plugin route, add the repository marketplace and install the plugin after the
server package is published:

```sh
claude plugin marketplace add mthomason/ObjectiveMorality
claude plugin install objective-morality@objective-morality-tools
```

Codex direct registration and the VS Code configurations later in this guide use the same `uvx`
command. Before publication, they must point at the local interpreter described below.

## Install before publication (local wheelhouse)

The server is not yet on PyPI. Build a wheelhouse from this repository and install it into an
isolated environment outside the checkout.

**macOS or Linux (POSIX shell), from the repository root:**

```sh
python3 -m venv /tmp/om-mcp-venv
. /tmp/om-mcp-venv/bin/activate
python3 -m pip install --upgrade pip build
python3 -m pip wheel --no-deps --wheel-dir /tmp/om-wheelhouse .
python3 -m pip wheel --no-deps --wheel-dir /tmp/om-wheelhouse integrations/mcp
python3 -m pip download --dest /tmp/om-wheelhouse "mcp==2.3.0"
python3 -m pip install --no-index --find-links /tmp/om-wheelhouse objective-morality-mcp==0.1.0
```

**Windows PowerShell, from the repository root:**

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

The download step brings the MCP SDK and its transitive dependencies into the same wheelhouse, so the
install needs no index and no network. The engine version is exact; the SDK major/minor is pinned and
its transitive versions are resolved once at download time.

Why the project ships a Python package rather than a standalone executable, with measured startup,
size, and offline behavior: [standalone installation investigation](/research/standalone-installation/).

Then point the client at the installed interpreter. The following blocks are complete files for each
client; use the Windows `Scripts\python.exe` path in place of `bin/python` on Windows.

Claude Code project `.mcp.json`:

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

Codex `~/.codex/config.toml`:

```toml
[mcp_servers.objective-morality]
command = "/tmp/om-mcp-venv/bin/python"
args = ["-m", "objective_morality_mcp"]
```

VS Code workspace `.vscode/mcp.json`:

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

For a repository-local test, generate the separate test tree with the interpreter you just installed:

```sh
python3 -m scripts.generate_agent_integrations --local-python /tmp/om-mcp-venv/bin/python
claude plugin marketplace add "$PWD/build/agent-integrations"
claude plugin install objective-morality@objective-morality-tools-local
```

## Upgrade and removal

Claude Code:

```sh
claude plugin update objective-morality
claude plugin uninstall objective-morality
claude plugin marketplace remove objective-morality-tools
```

The `uvx` route does not auto-update; change the pinned version in the client configuration. If a
stale package is cached, `uv cache clean` clears the uv cache.

Codex: remove the `[mcp_servers.objective-morality]` table from `~/.codex/config.toml`.

VS Code: remove the `objective-morality` entry from the workspace or profile MCP configuration.

## Compatibility and status

| Item | Value |
| --- | --- |
| Server distribution | `objective-morality-mcp` 0.1.0 (release preparation; not yet published) |
| Tested engine | `objective-morality` 0.10.0 (release preparation; not yet published) |
| MCP SDK range | `mcp>=2.3,<3` |
| Python | 3.11 or later |
| Transports | stdio only |
| Network | None at runtime; `uvx` may download packages on first launch |

The server package has its own tests for a real stdio client, semantic parity with the Python and
CLI surfaces, malformed protocol requests, invalid domain input, budgets, and isolated packaging.
The Claude Code plugin was installed from a local marketplace in a clean profile, and its demo,
interview, and what-if skills were exercised in separate client processes. Codex direct
registration and the portable-plugin install/list/remove lifecycle were exercised with Codex CLI
0.177.4; VS Code accepted the stdio definition through `code --add-mcp`. Their authenticated agent
sessions remain unverified, so no chat tool call was run in those clients.
