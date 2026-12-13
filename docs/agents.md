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

**Published 2026-12-13.** The engine (`objective-morality` 0.10.0) and the separate server
(`objective-morality-mcp` 0.1.0) are published on PyPI and TestPyPI. The Claude Code plugin is at
version 0.2.0: it bundles a launcher, so installing the plugin does not require a separate `uv`
installation. The client setup sections below use the published packages; contributors can build a
local wheelhouse as described at the end of this guide.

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

For the Claude Code plugin:

- Claude Code 2.1.328 or later, which supports the plugin manifest fields this plugin uses.
- **Either** Python 3.11 or later **or** an existing [uv](https://docs.astral.sh/uv/) installation.
  You do not need both. The plugin's launcher uses Python when it finds a supported interpreter and
  otherwise uses uv's isolated environment.
- A network connection on the first launch, to download the pinned server packages from PyPI. After
  that, the server runs offline.

The direct `uvx` routes for Codex and VS Code require `uv` on `PATH`; uv can provide a compatible
Python if none is installed. Those clients launch the server themselves rather than through the
plugin bundle.

The server pins the tested engine version (`objective-morality==0.10.0`) and a tested MCP SDK range
(`mcp>=2.3,<3`). The MCP SDK's own dependencies belong to the server distribution. The core engine
package remains free of required runtime dependencies.

## Choose your client

| Client | Launch route | Verification status |
| --- | --- | --- |
| Claude Code | Project-owned plugin marketplace and plugin | Validated and exercised locally in a clean profile |
| OpenAI Codex | Direct stdio registration; portable local plugin | Registration and plugin install/list/remove validated with Codex CLI 0.177.4; agent session not run (login required) |
| VS Code (GitHub Copilot) | Standalone MCP configuration; Claude-format plugin as an agent plugin | `code --add-mcp` accepted and replaced a same-name registration; no authenticated Copilot agent session here |

### Claude Code

Install the plugin:

```sh
claude plugin marketplace add mthomason/ObjectiveMorality
claude plugin install objective-morality@objective-morality-tools
```

The plugin provides three skills: `demo`, `interview`, and `what-if`. It registers one MCP server
named `objective-morality`. The server tools appear as
`mcp__plugin_objective-morality_objective-morality__om_catalog`,
`...__om_evaluate`, `...__om_compare`, and `...__om_next_question`.

On first launch, the plugin's bundled MCP launcher:

1. Looks for Python 3.11+ and, if none is found, for an existing `uv`/`uvx`.
2. With Python, creates a private environment under Claude Code's plugin data directory and installs
   the hash-pinned `objective-morality-mcp==0.1.0` and its dependencies from PyPI. With uv, uses
   uv's isolated environment.
3. Verifies that the installed packages import and report the pinned server and engine versions,
   then starts the server.

It does not install into the system Python, request administrator rights, edit a shell profile, or
run when the plugin is disabled. The private environment is about 62 MiB on this machine.
Uninstalling the plugin removes it by default.

An updated plugin whose pinned dependency closure changed provisions a new private environment on
its next first launch. The environment is named for the server version and the SHA-256 of the
bundled dependency lock, so a dependency-only security update does not install over the environment
an existing session is using. Superseded environments are kept for 30 days.

The first launch on this machine took about 5.1 seconds including the download; later launches took
about one second, including the integrity check. A slow network can make the first launch exceed the
client's connection timeout;
start a new session and the completed environment is reused.

If you prefer a project configuration instead of the plugin, add this to the project's `.mcp.json`
(a complete file). This route uses `uvx`, so it needs uv on `PATH` (uv can provide Python):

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
and removed this tree from a local marketplace. A direct `codex mcp add` registration with the same name shadows the plugin-provided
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
format. The Claude-format plugin contains `.claude-plugin/plugin.json`, its generated
`mcp/objective-morality.mcpb` bundle, and the same skills; whether your VS Code build loads
Claude-format agent plugins should be checked in the client.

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
then ask one plain-language question. It must not answer for you. It should explain which traditions
it selected and why, translate each abstract premise into a question about your scenario, and ask you
to confirm any interpretive judgment before recording it. A fact you supplied and an interpretation
the agent proposed are different inputs; a sound interview keeps them separate.

The response contains the fields the agent needs. The request field names differ from some response
field names:

| Previous response | Next request |
| --- | --- |
| `document` | `document` |
| `selection.engine_ids` | `engines` |
| `skipped` | `skipped_keys` |
| your confirmed answer | `answer` |

The request argument is `engines`; `engine_ids` is rejected as an unknown argument. A tested
continuation call looks like this (the document is the previous response's document, unchanged):

```json
{
  "document": { "...": "the previous response document" },
  "engines": ["kantian", "utilitarian", "rossian", "ethics_of_care"],
  "skipped_keys": [],
  "answer": {"key": "kantian.maxim_fails_conception", "value": true}
}
```

To finish, send the same `document`, `engines`, and `skipped_keys` with `"finish": true` instead of
an answer. An answer can also carry `constraint`, `inapplicable`, `skip: true`, or `remove: true`. A
constraint object includes a `kind` of `integer_range` or `value_set`.

If you decline a question that has not been answered, the agent records a skip; the premise remains
unknown. A skip cannot remove a confirmed answer: to revise one, the agent must send a new value,
constraint, or inapplicable answer, or an explicit removal. When every remaining question is skipped,
the response offers `revisit` and `finish` actions; ask the user which one they want. The returned
keyed case document is portable. To evaluate it with the same result, pass its recorded
`selection.engine_ids` as `om_evaluate`'s `engines`; without that, `om_evaluate` uses the full
canonical profile. To reproduce it with the CLI, use `morals run FILE --use-case-profile`.
Unanswered premises remain unanswered, so the result may be non-determinate or insufficient. That is
not an error.

Authorization to issue a refund stays with the application. The engine compares judgments; it does
not act, approve, or enforce anything.

## If the server does not connect

A missing MCP server is a connection failure, not a tool result. The plugin skills tell the agent to
stop: it must not search this repository, create a temporary Python environment or script, install
development dependencies, or reconstruct the engine to answer an ordinary evaluation request.

Check `/mcp` and read the `objective-morality` entry. The launcher writes `provision.log` under
`~/.claude/plugins/data/<plugin-id>/` (`%USERPROFILE%\.claude\plugins\data\<plugin-id>\` on Windows).
Common causes are:

- No Python 3.11+ and no uv. Install one, then start a new session.
- A first launch that has not finished. Wait a few seconds and reconnect; the private environment is
  reused after it completes. In a one-shot `claude -p` run, the first request may reach the model
  before setup finishes; run the command again.
- A blocked connection to `pypi.org`, `files.pythonhosted.org`, or GitHub's release hosts (when uv
  provides Python) on first launch.
- A client older than 2.1.328, which does not support the fields this plugin uses.

The launcher detects a missing or damaged private environment and reprovisions it on the next
launch. If the server still does not connect, uninstall and reinstall the plugin to discard the
environment. If you explicitly ask an agent to troubleshoot, it may inspect the connection error
and `provision.log`; that permission does not let it invent a moral verdict or substitute a
hand-built report for a tool result.

## What was verified locally

On 2026-12-13, plugin 0.2.0 was installed from a local marketplace in an isolated Claude Code
2.1.346 profile. The machine had no `uv` or `uvx` on `PATH`. The plugin loaded its MCP bundle, the
launcher found Python 3.11+, created a private environment under the plugin data directory, and
installed the hash-pinned server. The first launch connected in about 5.1 seconds; a restart in the
same profile connected in about one second and did not reinstall. Removing the installed engine
packages made the next launch detect the damage and reprovision the environment before serving
tools. The live MCP session listed `om_catalog`, `om_evaluate`, `om_compare`, and
`om_next_question`, and an `om_evaluate` call on `trolley_switch` returned the engine version and
the expected Kantian row. CI repeats the provisioning and all four tool calls on Ubuntu, macOS, and
Windows, including a cold concurrent launch and a path containing spaces.

The model side of that acceptance run used a local scripted Anthropic endpoint so the owner's login
was not used. The plugin loader, MCP client, launcher, package installation, and tool execution were
the real Claude Code processes; only the generated model text and tool choices were scripted. In that
session Claude Code executed `om_catalog`, `om_evaluate`, `om_compare`, and a three-turn
`om_next_question` interview (start, one confirmed answer, finish) against the plugin's server. The
interview's response field `selection.engine_ids` was passed back as the request field `engines`, and
the finish call retained the answered premise. That run exercised the tool-call sequence with
scripted choices; it did not exercise the current skill text with a production model. Earlier
2026-12-12 observations with a live model used the skill revision then in the tree: the demo called
`om_compare` once, the interview recorded one confirmed answer per turn, and the what-if changed one
premise and repeated the non-causation caveat. The skill text has since been rewritten. Update, disable, enable, uninstall, marketplace removal, and reinstallation
were also exercised. An isolated profile with the published 0.1.0 plugin reproduced the original
failure (`Executable not found in $PATH: "uvx"`); replacing it with 0.2.0 in the same marketplace
showed version 0.2.0, provisioned the private environment, and executed `om_catalog` on the next
session. With `PATH` restricted to a Python 3.9 installation and no uv, the plugin failed at
connection with the actionable “no Python 3.11+ or uv” message and produced no traceback. With an
isolated uv 0.13.15 installation on `PATH` and no Python, the wrapper used `uvx`, kept uv's cache,
tools, and managed Python under the plugin data directory, and connected in about 3.6 seconds. A
later uv launch with PyPI unreachable reused the cached environment and connected in about 0.8
seconds.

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
- A **missing prerequisite** is a client spawn or connection failure, not a tool result. The Claude
  Code plugin reports it in `/mcp`; run `/mcp` and read the `objective-morality` entry. The plugin
  launcher needs Python 3.11+ or an existing `uv`. For a direct `uvx` route, a desktop client may not
  inherit your shell `PATH`: find the executable with `command -v uvx` on macOS/Linux or `where uvx`
  on Windows and use its absolute path, or use an absolute Python interpreter that has the server
  installed.
- If a tool is disabled in the client, the agent must say the check is unavailable. It must not
  invent a result.

## Privacy and trust

The server runs locally. It has no account, API key, telemetry, listening port, or network call. It
reads only the case JSON in the tool request and the bundled public case files inside the installed
package. Labels, actions, citations, and explanations are untrusted text; the server never executes
them. Client-side workspace trust and tool approval still apply, and the chosen AI client may send
the inputs and results to its provider.

## Install

For Claude Code, install the plugin. It brings its own launcher and needs no separate `uv`
installation:

```sh
claude plugin marketplace add mthomason/ObjectiveMorality
claude plugin install objective-morality@objective-morality-tools
```

For another client, or for a direct registration, install the server package:

```sh
python3 -m pip install objective-morality-mcp==0.1.0
# or use the isolated launcher:
uvx objective-morality-mcp==0.1.0
```

Codex direct registration and the VS Code configurations later in this guide use the same `uvx`
command. They need `uv` on `PATH` (uv can provide Python), because those clients launch the server
directly rather than through the plugin bundle.

## Install from a local wheelhouse (development)

To test a local build, construct a wheelhouse from this repository and install it into an isolated
environment outside the checkout.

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

The plugin's private environment lives in Claude Code's plugin data directory. Uninstalling the
plugin from its last scope removes that directory by default, so a later reinstall starts clean. The
`uvx` route does not auto-update; change the pinned version in the client configuration. If a stale
package is cached, `uv cache clean` clears the uv cache.

Codex: remove the `[mcp_servers.objective-morality]` table from `~/.codex/config.toml`.

VS Code: remove the `objective-morality` entry from the workspace or profile MCP configuration.

## Compatibility and status

| Item | Value |
| --- | --- |
| Plugin | 0.2.0 (current) |
| Server distribution | `objective-morality-mcp` 0.1.0 (published 2026-12-13) |
| Tested engine | `objective-morality` 0.10.0 (published 2026-12-13) |
| Claude Code | 2.1.328 or later, for the manifest fields |
| MCP SDK range | `mcp>=2.3,<3` |
| Python | 3.11 or later, or an existing uv installation for the plugin route |
| Transports | stdio only |
| Network | None at runtime; the plugin downloads pinned packages from PyPI on first launch, and `uvx` may download on first launch |
| MCP Registry | [Active listing](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.mthomason/objective-morality) for `io.github.mthomason/objective-morality` 0.1.0 |

The server package has its own tests for a real stdio client, semantic parity with the Python and
CLI surfaces, malformed protocol requests, invalid domain input, budgets, and isolated packaging.
The Claude Code plugin was installed from a local marketplace in a clean profile, and its demo,
interview, and what-if skills were exercised in separate client processes. Codex direct
registration and the portable-plugin install/list/remove lifecycle were exercised with Codex CLI
0.177.4; VS Code accepted the stdio definition through `code --add-mcp`. Their authenticated agent
sessions remain unverified, so no chat tool call was run in those clients.
