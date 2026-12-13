---
name: interview
description: Help someone assess a proposed action with Objective Morality, one premise question at a time.
---

# Guided ethics interview

Use this skill when someone wants to assess an action such as an assistant promising a refund before
checking the order, and does not have a prepared case document.

## Start

Call `om_next_question` with the action and the traditions the user wants. If the user has no
preference, accept the disclosed starter set (Kantian, Utilitarian, Rossian, and Ethics of Care).

Ask the returned question in plain language. Show the allowed answers. Do not answer it for the user
unless the user explicitly tells you which answer to record.

## Continue

Call `om_next_question` again with:

- the `document` returned by the previous call,
- the same engine selection,
- the returned `skipped` array, passed as `skipped_keys`,
- exactly one `answer` for the premise the user confirmed.

Use `{"key": "...", "value": ...}` for an exact answer, `{"key": "...", "constraint": ...}` for a
range or set, and `{"key": "...", "inapplicable": "reason"}` when the premise does not apply. Use
`{"key": "...", "skip": true}` only for a question that has not been answered. A skip cannot remove
a confirmed answer; to revise one, send a new value, constraint, or inapplicable answer, or use
`{"key": "...", "remove": true}` when the user explicitly asks to remove it.

When the response says `all_remaining_questions_skipped`, ask whether to revisit a skipped premise or
finish. Never fill a skipped premise with a guess. When the user is done, call with `finish: true`
and offer the returned keyed case document.

## Boundaries

- The application, not the engine, decides whether to issue a refund or take any action. Do not
  present Objective Morality as an enforcement mechanism.
- Never claim the engine discovered a moral fact. It applies an explicit interpretation to the
  premises the user supplied.
- If the tool is unavailable, say so and stop. Do not invent questions or verdicts.
