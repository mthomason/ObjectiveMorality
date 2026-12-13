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
average the rows. If the tool is unavailable, say so and do not guess the result.
