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
| `morals new [--case NAME]` | Write a valid, editable case template, or export a bundled public case. |
| `morals compare INPUT INPUT` | Compare two cases' premises and eight verdicts. |
| `morals sweep INPUT` | Vary one scalar premise across a range or a set of values. |
| `morals batch [INPUT ...]` | Evaluate many cases and report descriptive aggregates. |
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

## Author a case

`morals new` writes a complete, valid case document you can edit. With no options it writes the model defaults, which are a starting point and not an evaluation of a real action:

```sh
morals new
morals new -o my_case.json
morals new --case trolley_switch -o my_case.json
```

The output is always JSON. `--case NAME` exports one of the public bundled cases so you can change a single premise. Once the file exists, validate and evaluate it with the usual commands:

```sh
morals validate my_case.json
morals run my_case.json
```

`new` protects your work. Without `--force` it refuses to replace an existing file (it creates the file exclusively, so there is no check-then-write race), and it never overwrites a case that ships with the package, even in an editable install.

## Compare two cases

`morals compare` evaluates two cases and reports the observed differences. It accepts exactly one of two forms.

```sh
morals compare original.json modified.json
morals compare --case trolley_switch --case trolley_fat_man
morals compare original.json modified.json -f markdown -o comparison.md
```

The two inputs are either two file paths (with at most one `-` for standard input) or two `--case` names. Mixing a file and a bundled name is a usage error, so the left and right sides are never ambiguous. Export a bundled case first with `morals new --case NAME -o name.json` if you want to compare it with your own file. Default labels are the file stem, `stdin`, or the case name; `--label` overrides them in order.

The report contains:

- The effective premises of both cases and a structured list of the premises that differ, including nested fields such as `consequences.individual_impact.AGENT`.
- A side-by-side table of all eight verdicts, each with its GOOD/BAD/NEUTRAL core value.
- Whether each verdict changed and, separately, whether its core classification changed. A tradition can change its verdict while keeping the same core value (for example Nietzschean Master Good to Slave Good, both good).
- Cross-engine consistency notes for each case, and the engine version and source revision needed to reproduce both evaluations.

Lists are compared as ordered sequences with multiplicity. The Rossian and Nietzschean rules count entries. The current Ethics of Care implementation also adds floating-point relationship weights in list order before truncating the total, so reordering identical entries can change its verdict. That is a known numerical limitation of the algorithm, not an intended philosophical property; the comparison keeps the order so it reports the difference faithfully. The algorithm is unchanged in this release.

The comparison reports observed differences, not causes. When several premises change at once, it does not identify any one of them as the cause of a changed verdict.

## Sweep one premise

`morals sweep` holds every premise constant except one and evaluates a case across a range or a set of values. It reports each verdict, where a verdict transitions, and where it stays steady.

```sh
morals sweep --case trolley_switch --premise consequences.net_utility --from -20 --to 20 --step 1
morals sweep --case trolley_switch --premise cooperative_outcome.stable --values false,true
morals sweep --case trolley_switch --premise agent.agent_type --values STRANGER,FRIEND,FAMILY_MEMBER
```

`--premise` is a dotted path to one scalar premise. Only integers, booleans, and enums can be swept; list and dictionary premises are rejected because varying them is a combinatorial experiment. For an integer premise, give an inclusive range with `--from`, `--to`, and `--step`, or an explicit list with `--values`. Boolean and enum premises need `--values`. Enum values are the member names in capitals (`SHORT`, not `short`). Discrete values keep their order and multiplicity: a repeated value is a separate point, and transitions are reported by point index.

A single sweep is capped at 500 evaluations by default. `--max` raises the cap up to 5000, and the cap is checked before any evaluation runs.

The report separates a tradition's own verdict from its GOOD/BAD/NEUTRAL core value, exactly as `compare` does. A transition can change the verdict while leaving the core value the same. The report also lists a stable run for every engine: the consecutive tested values over which its verdict did not change.

**Read "stable" carefully.** Stability is observed across the tested values only. An untested value may produce a different verdict. These are the behavior of the implemented models under controlled premises, not a probability, a confidence interval, or a claim of philosophical certainty.

The JSON document is versioned separately (`schema_version` `"1"`) and records the base case, the tested domain, every evaluated point with its effective premises, the transitions, the stable runs, and the engine version and source revision.

## Batch evaluation

`morals batch` evaluates a collection of cases and reports descriptive counts.

```sh
morals batch case1.json case2.json case3.json
morals batch cases/*.json --format json
morals batch --bundled --format markdown
morals batch --case trolley_switch --case trolley_fat_man
```

Inputs are positional files (with at most one `-` for standard input), one or more `--case NAME` public cases, or `--bundled` for every public case. `--bundled` never includes `suicide`. The report preserves input order, and every case carries an `index` and its `source`, so two inputs with the same file stem remain distinct.

The report lists each case with its status. An invalid or unreadable case is recorded with its errors instead of aborting the run; the command exits 1 if any case failed, but still writes the full report to standard output. Input failures and evaluation failures are distinguishable: a case that validates but fails numerically during evaluation also keeps its effective premises, so the failure can be reproduced and investigated. The aggregates cover the evaluated cases only:

- The distribution of each tradition's own verdict labels.
- The distribution of GOOD, BAD, and NEUTRAL for each tradition.
- How many cases were unanimous (all eight cores equal) and how many were not.
- For each case, how the eight engines grouped by core value, including every tied plurality. The report does not pick a winner or label one group "agreement."

Agreement is a count over these cases, not a measure of correctness, and not a statistical frequency.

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
morals new --case trolley_switch -o my_case.json
morals compare my_case.json my_case.json --format json
```

`morals schema` prints JSON Schema draft-07 generated from the engine's own enums and dataclasses. `validate` uses the same rules as `run`, reports every problem at once, and rejects unknown fields. That is stricter than the Python deserializer, which ignores unknown keys and stops at the first error.

The JSON result is a versioned document:

```json
{
  "schema_version": "1",
  "case": {"name": "trolley_switch", "premises": {"action_description": "..."}},
  "engine": {"version": "0.5.0", "revision": "sha256 of the engine sources"},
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

Install the package (`python3 -m pip install objective-morality`), or use an editable checkout (`pip install -e .`), then run:

```sh
python3 cli_run.py
```

Expect:

{% include generated/cli-run-output.md %}

This second complete program authors a case and compares two evaluations:

```python
{% include_relative assets/examples/cli_compare.py %}
```

Run it the same way:

```sh
python3 cli_compare.py
```

Expect:

{% include generated/cli-compare-output.md %}

This third complete program sweeps one premise and reads the transitions:

```python
{% include_relative assets/examples/cli_sweep.py %}
```

Run it the same way:

```sh
python3 cli_sweep.py
```

Expect:

{% include generated/cli-sweep-output.md %}

This fourth complete program batch-evaluates three cases:

```python
{% include_relative assets/examples/cli_batch.py %}
```

Run it the same way:

```sh
python3 cli_batch.py
```

Expect:

{% include generated/cli-batch-output.md %}

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Success, including any moral verdict |
| 1 | Runtime error: unreadable file, invalid UTF-8, invalid or too-deeply-nested JSON, a number too large to parse or evaluate, invalid case, replay mismatch, write failure, refusing to overwrite a file without `--force`, input/output collision, or a `batch` with at least one failed case |
| 2 | Usage error: missing or conflicting input, mixed comparison inputs, an invalid sweep domain, an evaluation cap exceeded, unknown flag |

## Related pages

- [Project reference]({{ '/reference/' | relative_url }}#cli) — every command, option, and contract.
- [Write your first ethics case]({{ '/write-a-case/' | relative_url }}) — build a case in Python.
- [Add a case]({{ '/guides/add-a-case/' | relative_url }}) — the JSON-only path.
- [Integrate the engine]({{ '/guides/ai-guardrail/' | relative_url }}) — audit records and replay.
