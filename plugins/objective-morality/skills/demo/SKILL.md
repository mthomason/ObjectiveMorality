---
name: demo
description: Compare the trolley lever and footbridge cases with Objective Morality and explain which judgments changed.
---

# Objective Morality demo

Use this skill when someone asks how different ethical traditions judge the trolley problem, or wants
to see what the Objective Morality tools do before installing anything.

## Call

Use the `om_compare` tool once with exactly these arguments:

```json
{
  "left": {"name": "trolley_multitradition"},
  "right": {"name": "trolley_bridge_multitradition"},
  "engines": ["kantian", "utilitarian", "rawlsian"]
}
```

## Read the result

- Report each engine's own verdict. Do not merge the rows into one answer.
- The Kantian verdict changes between the lever and the bridge. Say that the case author supplied
  the maxim and means judgments; the engine did not discover a moral fact from the prose.
- The utilitarian verdict is the same because both cases assign the same positive net utility.
- Rawlsian returns no verdict: these cases concern a bystander, outside the model's institutional
  scope. Say "not applicable", not "neutral".
- Mention that the GOOD/BAD/NEUTRAL projection is lossy and is not a decision.

## If the tool is unavailable

Stop. Say that the Objective Morality tool is unavailable (the local server is not connected, or the
tool is disabled in the client), and that you cannot report its result. Do not search the source
checkout, inspect repository files, create a temporary Python environment or script, install
development dependencies, or reconstruct the engine or its verdicts. Do not present a CLI run or a
hand-built document as a successful MCP call.

If this is the first request immediately after installation, the one-time setup may still be
running. Ask the user to wait a few seconds and start a new session (or rerun the one-shot command)
before treating it as a failure.

Otherwise, give one concise diagnosis and one next step: in Claude Code, run `/mcp` and read the
`objective-morality` entry; in another client, check its MCP server status. Point to the guide at
`https://om.everydayapps.com/agents/#if-the-server-does-not-connect`. Check the prerequisite for the
user's client: the Claude Code plugin needs Python 3.11+ or uv; a direct `uvx` route needs uv. The
first launch also needs a network connection.

If the user explicitly asks you to troubleshoot the installation, you may inspect the connection
error and the plugin's `provision.log`. Troubleshooting permission does not authorize inventing a
verdict or answering an ordinary comparison request without the tools.
