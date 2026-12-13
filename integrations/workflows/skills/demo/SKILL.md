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

Stop. Say that Objective Morality is installed but its local server is not connected, and that you
cannot report its result. Do not search the source checkout, inspect repository files, create a
temporary Python environment or script, install development dependencies, or reconstruct the
engine or its verdicts. Do not present a CLI run or a hand-built document as a successful MCP call.

If this is the first request immediately after installation, the one-time setup may still be
running. Ask the user to wait a few seconds and send the request again before treating it as a
failure.

Otherwise, give one concise diagnosis and one next step: in Claude Code, run `/mcp` and read the
`objective-morality` entry; in another client, check its MCP server status. Point to the guide at
`https://om.everydayapps.com/agents/#if-the-server-does-not-connect`. The server needs Python 3.11+
or an existing uv installation and a network connection on first launch.

If the user explicitly asks you to troubleshoot the installation, you may inspect the connection
error and the plugin's `provision.log`. Troubleshooting permission does not authorize inventing a
verdict or answering an ordinary comparison request without the tools.
