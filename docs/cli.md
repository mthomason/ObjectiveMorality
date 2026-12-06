---
layout: landing
title: "Use the command line"
description: "Evaluate a case, validate inputs, and read a machine-readable result without writing Python."
permalink: /guides/cli/
---

# Use the command line

The `morals` command runs the same eight engines as the Python library, one case at a time. It is built for three readers: a philosophy student who wants a verdict without writing code, a developer who wants a stable JSON result, and an AI agent that needs to discover the input format and check its own work.

It is deterministic and offline. It never calls a model, and an unfavorable verdict is a result, not an error.

## Run it

From a checkout, `python -m morals` and the installed `morals` script behave identically. With no arguments the command prints its help and exits 0.

```sh
morals --version
morals --help
```

The commands are:

| Command | What it does |
| --- | --- |
| `morals demo` | Run the original nine demonstration cases (text). |
| `morals run INPUT` | Evaluate one case. `INPUT` is a JSON file, `-` for standard input, or `--case NAME`. |
| `morals validate INPUT` | Validate the inputs without evaluating them. |
| `morals schema` | Print the JSON Schema for a case input. |
| `morals replay FILE` | Replay and verify a saved audit record. |
| `morals engines` | List the eight engines and their verdict values. |
| `morals cases` | List the public bundled cases. |

## For students

Start by listing the bundled cases and reading what each one is about:

```sh
morals cases
```

Pick one and evaluate it:

```sh
morals run --case trolley_switch
```

Text output shows the premises, the eight verdicts grouped by good, bad, and neutral, a per-engine explanation, and any cross-engine tensions. The original nine-case demonstration is still available:

```sh
morals demo
```

The `suicide` case is part of the demo and the regression tests, but it is never listed by `morals cases` and cannot be loaded with `--case`.

## For developers

`run` and `validate` need exactly one input: a JSON file, `-` for standard input, or `--case NAME`. A missing input is a usage error (exit 2); the command will not silently wait on standard input.

```sh
morals run case.json
cat case.json | morals run -
morals run --case trolley_switch --format json --output result.json
```

Output defaults to standard output. `-o/--output FILE` writes to a file and refuses to overwrite the command's own input. Formats are `text` (the default), `json`, and `markdown` for `run`, `replay`, `engines`, and `cases`; `validate` supports `text` and `json`. A Markdown `run` report includes the effective premises, the engine version and source revision, the verdict table, and any consistency notes, so the report is reproducible on its own.

`--case NAME` accepts a bundled public case name only. It never opens a filesystem path; `load_bundled_case` rejects paths and traversal with `ValueError`.

An unfavorable verdict still exits 0. A runtime problem exits 1. A usage problem exits 2. With `--format json`, a runtime error appears on standard error as `{"error": "..."}`, so a script can parse it.

## For AI agents

Discover the cases, read the schema, validate, then run:

```sh
morals cases --format json
morals schema
morals validate --case trolley_switch --format json
morals run --case trolley_switch --format json
```

`morals schema` prints JSON Schema draft-07 generated from the engine's own enums and dataclasses. `validate` uses the same rules as `run`, reports every problem at once, and rejects unknown fields. That is stricter than the Python deserializer, which ignores unknown keys and stops at the first error.

The JSON result is a versioned document:

```json
{
  "schema_version": "1",
  "case": {"name": "trolley_switch", "premises": {"action_description": "..."}},
  "engine": {"version": "0.3.0", "revision": "sha256 of the engine sources"},
  "verdicts": {"Kantian": {"value": "Permissible", "core": "GOOD", "quality": "..."}},
  "consistency": []
}
```

The premises are echoed as the engine received them, and the engine version and source revision are recorded, so a run can be reproduced. The `value`/`core`/`quality` keys match the audit record that `morals replay` verifies.

## The same steps from a script

This complete program runs the CLI in a subprocess and reads the result:

```python
{% include_relative assets/examples/cli_run.py %}
```

Run it with the project on the import path, or after `pip install -e .`:

```sh
python3 cli_run.py
```

Expect:

{% include generated/cli-run-output.md %}

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Success, including any moral verdict |
| 1 | Runtime error: unreadable file, invalid UTF-8, invalid or too-deeply-nested JSON, invalid case, a number too large to evaluate, replay mismatch, write failure, input/output collision |
| 2 | Usage error: missing or conflicting input, unknown flag |

## Related pages

- [Project reference]({{ '/reference/' | relative_url }}#cli) — every command, option, and contract.
- [Write your first ethics case]({{ '/write-a-case/' | relative_url }}) — build a case in Python.
- [Add a case]({{ '/guides/add-a-case/' | relative_url }}) — the JSON-only path.
- [Integrate the engine]({{ '/guides/ai-guardrail/' | relative_url }}) — audit records and replay.
