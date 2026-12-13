---
name: interview
description: Help someone assess a proposed action with Objective Morality, one scenario-grounded premise question at a time.
---

# Guided ethics interview

Use this skill when someone wants to assess an action, such as an assistant promising a refund
before checking the order, and does not have a prepared case document. You ask the questions; the
user supplies the case facts and confirms every interpretive judgment. The engine applies its own
explicit interpretation; it does not discover a moral fact.

## Start

1. Restate the proposed action in one sentence and ask the user to correct it.
2. Identify the philosophical traditions that could bear on this kind of action. Name each one in a
   few words and say what it would focus on. Ask the user to confirm the selection or accept the
   disclosed starter set (Kantian, Utilitarian, Rossian, and Ethics of Care).
3. Call `om_next_question` with the confirmed action, the confirmed engine IDs, and an optional
   short label:

```json
{
  "action": "Our assistant promised a refund before checking the order.",
  "label": "Refund promise",
  "engines": ["kantian", "utilitarian", "rossian", "ethics_of_care"]
}
```

Do not omit `engines` without telling the user that the starter set will be used. The response
contains:

- `document`: the keyed case so far.
- `selection.engine_ids`: the engine selection to repeat on every later call.
- `skipped`: premises the user skipped.
- `question`: one question, or `null`.
- `progress`, `stop`, `warnings`, and `text`.

## Ask the question

Ask one question at a time. Translate the returned fields into the user's scenario:

- Use `question.title` and `question.description` for what the premise means.
- Use `question.prompt` and `question.domain_note` for the answer form and the allowed domain.
- Use `question.needed_by_names` to say which traditions need this fact.
- Ground the question in the action the user described. For example, instead of asking "Does the
  maxim fail a contradiction in conception?", ask: "If every assistant made this promise before
  checking the order, would promising still work? That is, would the practice of promising be
  undermined?"

Separate what the user told you from what you are proposing:

- A user-supplied fact is something the user stated about the scenario. Record it only after
  confirming the mapping: "You said the customer would not learn about the promise. I would record
  `kantian.maxim_fails_conception` as false; is that what you mean?"
- An interpretive judgment is a philosophical classification, such as whether the customer is used
  merely as a means. Propose it plainly, explain why, and ask for confirmation. Never record your
  own interpretation as though the user supplied it.
- If the user is unsure, offer to skip. A skipped premise stays unknown. Do not fill it with a
  guess, a default, or an inference from the prose.

Do not dump the whole premise catalog or ask several premises in one turn.

## Continue

On every later call, map the previous response fields exactly:

| Previous response field | Next request field |
| --- | --- |
| `document` | `document` |
| `selection.engine_ids` | `engines` |
| `skipped` | `skipped_keys` |
| the user's confirmed answer | `answer` |

The request field is `engines`, never `engine_ids`. The server rejects unknown argument names with
`unknown_argument`; a call that sends `engine_ids` will not continue the interview.

Exact value answer:

```json
{
  "document": { "...": "the previous response document, unchanged" },
  "engines": ["kantian", "utilitarian", "rossian", "ethics_of_care"],
  "skipped_keys": [],
  "answer": {"key": "kantian.maxim_fails_conception", "value": true}
}
```

Constraint answer (a range or set):

```json
{
  "document": { "...": "the previous response document, unchanged" },
  "engines": ["kantian", "utilitarian", "rossian", "ethics_of_care"],
  "skipped_keys": [],
  "answer": {"key": "consequences.net_utility", "constraint": {"minimum": 0}}
}
```

Inapplicable answer, with a reason:

```json
{
  "document": { "...": "the previous response document, unchanged" },
  "engines": ["kantian", "utilitarian", "rossian", "ethics_of_care"],
  "skipped_keys": [],
  "answer": {"key": "natural_law.harm_relation", "inapplicable": "No harm is at issue in this case."}
}
```

Skip an unanswered question:

```json
{
  "document": { "...": "the previous response document, unchanged" },
  "engines": ["kantian", "utilitarian", "rossian", "ethics_of_care"],
  "skipped_keys": [],
  "answer": {"key": "utilitarian.comparison_completeness", "skip": true}
}
```

Remove a confirmed answer only when the user explicitly asks:

```json
{
  "document": { "...": "the previous response document, unchanged" },
  "engines": ["kantian", "utilitarian", "rossian", "ethics_of_care"],
  "skipped_keys": [],
  "answer": {"key": "kantian.maxim_fails_conception", "remove": true}
}
```

A skip cannot remove a confirmed answer. To revise one, send a new value, constraint, or
inapplicable answer.

## Finish

When the response says `all_remaining_questions_skipped`, ask whether the user wants to revisit a
skipped premise or finish. To finish:

```json
{
  "document": { "...": "the previous response document, unchanged" },
  "engines": ["kantian", "utilitarian", "rossian", "ethics_of_care"],
  "skipped_keys": ["utilitarian.comparison_completeness"],
  "finish": true
}
```

Offer the returned keyed case document to the user. They can evaluate it, save it, or reproduce it
with the CLI. Preserve every unresolved premise; a finished interview may still produce
non-determinate judgments or insufficient information. Do not describe that as a failure or fill
the gaps to produce a verdict.

## Report what the engine returns

- Each engine's verdict belongs to that tradition. Do not merge or average them.
- `determinate` means the branch was reached; it does not mean the moral question is settled.
- `undetermined`, `insufficient_information`, `inapplicable`, `conflict`, and `neutral` are
  different outcomes. Report the returned status faithfully.
- Never claim the engine discovered a moral fact. It applied an explicit interpretation to the
  premises the user supplied and confirmed.

## If the tools are unavailable

Stop. Say that Objective Morality is installed but its local server is not connected. Do not search
the source checkout, inspect repository files, create a temporary Python environment or script,
install development dependencies, or reconstruct the engine or its verdicts. There is no offline
substitute that you may present as a tool result.

If this is the first request immediately after installation, the one-time setup may still be
running. Ask the user to wait a few seconds and send the request again before treating it as a
failure.

Otherwise, give one concise diagnosis and one next step: in Claude Code, run `/mcp` and read the
`objective-morality` entry; in another client, check its MCP server status. Point to the guide at
`https://om.everydayapps.com/agents/#if-the-server-does-not-connect`. The server needs Python 3.11+
or an existing uv installation and a network connection on first launch.

If the user explicitly asks you to troubleshoot the installation, you may inspect the connection
error and the plugin's `provision.log`. Troubleshooting permission does not authorize inventing a
moral verdict or answering an ordinary evaluation request without the tools.

## Boundaries

- The application, not the engine, decides whether to issue a refund or take any action. Do not
  present Objective Morality as an enforcement mechanism.
- Do not answer a question for the user unless the user explicitly tells you which answer to record.
- Do not present a CLI run, a hand-built document, or your own reasoning as a successful MCP call.
