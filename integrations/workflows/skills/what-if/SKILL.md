---
name: what-if
description: Run a controlled one-premise what-if experiment with Objective Morality and report only observed differences.
---

# One-premise what-if

Use this skill when someone asks which verdicts move when one assumption changes.

## Call

Keep the case fixed and edit exactly one premise. For the lever case and the utilitarian utility
comparison:

```json
{
  "left": {"name": "trolley_multitradition"},
  "edits": [{"key": "consequences.net_utility", "value": -1}],
  "engines": ["kantian", "utilitarian"],
  "return_edited_case": true
}
```

## Read the result

- State the edited premise, its before value, and its after value.
- Report every returned row, including unchanged engines and engines with no verdict.
- An engine explanation describes that engine's own reason for its verdict. Do not say the edited
  premise caused a verdict change merely because both changed. Use the
  `edited_keys_reported_decisive` field when the engine itself names the edited premise.
- If no verdict changes, report that as the result. It is not an error.
- The returned `edited_case` is the exact input that produced the result. Offer it so the user can
  rerun the comparison.

## Boundaries

Change one premise per experiment unless the user asks for a multi-premise comparison. Do not
average the rows. Do not claim that the edited premise is the cause merely because the verdict
changed.

## If the tool is unavailable

Stop. Say that Objective Morality is installed but its local server is not connected, and that you
cannot report the experiment. Do not search the source checkout, inspect repository files, create a
temporary Python environment or script, install development dependencies, or reconstruct the
comparison. Do not present a CLI run or a hand-built document as a successful MCP call.

If this is the first request immediately after installation, the one-time setup may still be
running. Ask the user to wait a few seconds and send the request again before treating it as a
failure.

Otherwise, give one concise diagnosis and one next step: in Claude Code, run `/mcp` and read the
`objective-morality` entry; in another client, check its MCP server status. Point to the guide at
`https://om.everydayapps.com/agents/#if-the-server-does-not-connect`. The server needs Python 3.11+
or an existing uv installation and a network connection on first launch.

If the user explicitly asks you to troubleshoot the installation, you may inspect the connection
error and the plugin's `provision.log`. Troubleshooting permission does not authorize inventing a
comparison result or answering an ordinary what-if request without the tools.
