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

Say that Objective Morality is not connected and that you cannot report its result. Do not invent
verdicts or reconstruct them from memory. Point to the guide at `/agents/`.
