<!-- mcp-name: io.github.mthomason/objective-morality -->

# Objective Morality MCP server

A local, read-only [Model Context Protocol](https://modelcontextprotocol.io/) server for the
[Objective Morality](https://om.everydayapps.com/) ethics engine. It exposes four tools over stdio:

| Tool | Purpose |
| --- | --- |
| `om_catalog` | Public case names, canonical engine IDs, and scoped premise definitions with allowed answers. |
| `om_evaluate` | One case under an explicit engine selection; independent statuses and native verdicts. |
| `om_compare` | Two cases, or one case with typed premise edits, with every engine row. |
| `om_next_question` | One guided premise question at a time, with portable case state across calls; a skip defers only an unanswered question, and confirmed answers require an explicit revision or removal. |

The server runs on your machine. It starts no listener, reads no source file path or URL, writes no
file, and sends no telemetry. Replay, sweep, batch, and symbolic sufficiency analysis are available
in the `morals` CLI and Python API but are not exposed as MCP tools in this release. Objective Morality itself needs no account or API key. Your chosen AI
client may still send the tool inputs and results to its provider; that is the client's data flow,
not the server's.

## Status

`objective-morality-mcp` 0.1.0 was published on 2026-12-13 as an immutable
[GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/mcp-v0.1.0), on
TestPyPI, and on PyPI. It pins the tested engine version in `pyproject.toml`
(`objective-morality==0.10.0`). The server distribution is independent of the core package;
installing it never adds a runtime dependency to `objective-morality`. The repository's
[agent guide](https://om.everydayapps.com/agents/) documents the published client setup.

The [MCP Registry listing](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.mthomason/objective-morality)
is active with version 0.1.0.

The server was exercised locally on 2026-12-12 with MCP Python SDK 2.3.0, Claude Code 2.1.346, and
Python 3.13.9 on macOS. The CI workflow is configured to validate Linux, macOS, and Windows on
Python 3.11 and 3.13; local and CI evidence are reported separately. Claude Code plugin 0.2.0 was
installed from a local marketplace in an isolated 2.1.346 profile with no uv on `PATH`; its launcher
created a private environment, installed this pinned server, and connected in about 5.4 seconds. Codex
CLI 0.177.4 accepted the direct registration and installed, listed, and removed
the portable plugin from a local marketplace; its agent session requires a login and was not run.
VS Code 1.149.1 accepted the stdio definition through `code --add-mcp` and replaced a same-name
definition rather than stacking a duplicate; its Copilot agent session was not authenticated, so no
chat tool call was run. The
[standalone installation investigation](https://om.everydayapps.com/research/standalone-installation/)
records the measured tradeoff between the Python package and a self-contained executable.

## Requirements

- Python 3.11 or later.
- The pinned `objective-morality` release.
- The tested MCP Python SDK range, `mcp>=2.3,<3`, and Pydantic 2.x for its tool-argument
  validation.
- An MCP client that supports stdio tool calls.

The Python MCP SDK brings its own dependencies (Pydantic, AnyIO, HTTP transport libraries, and
cryptography). They belong to the server distribution, not the core engine.

## Install

```sh
python3 -m pip install objective-morality-mcp==0.1.0
```

`uvx objective-morality-mcp==0.1.0` is the equivalent one-shot launcher and is the command used by
the generated Codex and VS Code manifests. The Claude Code plugin does not require a separate uv
installation: its generated MCP bundle ships a launcher that creates a private environment and
installs the same pinned package.

## Install from a local wheelhouse (development)

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install --no-index --find-links /path/to/wheelhouse objective-morality-mcp==0.1.0
```

The console script is `objective-morality-mcp`; `python3 -m objective_morality_mcp` is equivalent.
The process speaks the protocol on stdout and logs only to stderr. Set
`OBJECTIVE_MORALITY_MCP_LOG_LEVEL=DEBUG` for diagnostics.

## Configure a client

Replace `/absolute/path/to/python` with the Python that has the server installed.

Claude Code project `.mcp.json`:

```json
{
  "mcpServers": {
    "objective-morality": {
      "command": "/absolute/path/to/python",
      "args": ["-m", "objective_morality_mcp"]
    }
  }
}
```

OpenAI Codex direct registration:

```sh
codex mcp add objective-morality -- /absolute/path/to/python -m objective_morality_mcp
```

VS Code `.vscode/mcp.json`:

```json
{
  "servers": {
    "objective-morality": {
      "type": "stdio",
      "command": "/absolute/path/to/python",
      "args": ["-m", "objective_morality_mcp"]
    }
  }
}
```

For a client that launches the server directly, an isolated `uvx objective-morality-mcp==0.1.0`
launch is the simplest route. Otherwise use the absolute path to the installed executable or Python
interpreter.

## First calls

```json
{
  "left": {"name": "trolley_multitradition"},
  "right": {"name": "trolley_bridge_multitradition"},
  "engines": ["kantian", "utilitarian", "rawlsian"]
}
```

Call `om_compare` with those arguments. Kantian and utilitarian return their own verdicts; the
Rawlsian engine returns no verdict because these cases concern a bystander, outside its
institutional scope. The server never averages the rows.

A controlled experiment keeps the lever case fixed and edits one premise:

```json
{
  "left": {"name": "trolley_multitradition"},
  "edits": [{"key": "consequences.net_utility", "value": -1}],
  "engines": ["kantian", "utilitarian"],
  "return_edited_case": true
}
```

## Limits and safety

- Inputs are limited to 64 KiB of JSON and 32 nested containers.
- Default results target 16 KiB; an evaluation `detail="full"` and a guided case state may use
  64 KiB. An oversized result returns `response_too_large` with a narrower-selection suggestion;
  the server never drops an engine row silently.
- Case sources are exactly one public case name or one inline keyed document. File paths, URLs,
  private case selectors, and arbitrary commands are rejected.
- Labels, actions, citations, and explanations are untrusted text. The server does not execute
  them.
- The tools are annotated read-only and are implemented without writes or network access.

## Test

From this directory, with the engine and test dependencies installed:

```sh
python3 -m pytest
```

The suite includes a real stdio client session, semantic parity with the Python and CLI surfaces,
malformed protocol requests, invalid domain input, budgets, and isolated packaging checks. Every
tool error is serialized through one bounded path: reflected input is compacted, and an error that
had to shorten details or text carries `truncated: true` on the error or its details, with the
affected fields where available.

## License

MIT. Copyright (c) 2025-2026 Michael Thomason.
