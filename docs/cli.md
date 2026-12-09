---
layout: landing
title: "Use the command line"
description: "Evaluate a case, validate inputs, and read a machine-readable result without writing Python."
permalink: /guides/cli/
---

# Use the command line

The `morals` command runs the same eight engines as the Python library, one case at a time. For a guided 0.6 walkthrough, start with [Start with the 0.6 release]({{ '/guides/getting-started/' | relative_url }}). It is built for three readers: a philosophy student who wants a verdict without writing code, a developer who wants a stable JSON result, and an AI agent that needs to discover the input format and check its own work.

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
| `morals run INPUT` | Evaluate one complete case or assessment document. `INPUT` is a JSON file, `-` for standard input, or `--case NAME`. |
| `morals analyze INPUT` | Report finite determination, relevance, reasons, acquisition, symbolic proofs, profile determination, and budget use. |
| `morals validate INPUT` | Validate a complete case or assessment and report readiness. |
| `morals new [--case NAME]` | Write a valid, editable case template, or export a bundled public case. |
| `morals compare INPUT INPUT` | Compare two cases' premises and verdicts. |
| `morals sweep INPUT` | Vary one scalar premise across a range or a set of values. |
| `morals batch [INPUT ...]` | Evaluate many cases and report descriptive aggregates. |
| `morals schema` | Print the JSON Schema for a case input. |
| `morals replay FILE [--allow-semantic-match]` | Replay a saved audit record; strict by default, with an explicit semantic opt-in. |
| `morals engines` | List canonical engines, IDs, contract versions, and premise counts. |
| `morals requirements` | Show the selected profile's premise requirements and interpretations. |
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

Text output shows the premises, the eight verdicts grouped into a core verdict summary by good, bad, and neutral, a per-engine explanation, and any cross-engine tensions. It also states that the verdicts apply the implemented computational rules to the supplied premises; they are not independent proof of a tradition's philosophical claims. Several quality strings name a proxy (for example, a trust-change integer for the Rawlsian rule) and should be read with that scope in mind. The original nine-case demonstration is still available:

```sh
morals demo
```

The `suicide` case is part of the demo and the regression tests, but it is never listed by `morals cases` and cannot be loaded with `--case`.

## Select engines and run partial assessments

`--engine` selects one or more engines by stable ID or exact display name. Repeat the flag or use a comma-separated list:

```sh
morals run --case trolley_switch --engine rawlsian
morals run partial.json --engine kantian,rawlsian
morals run partial.json --engine rawlsian --require-determined
morals requirements --engine rawlsian --engine kantian
```

Without `--engine`, a complete case keeps the canonical eight-engine result document. With `--engine`, or for an assessment document, `run` writes the versioned profile-result document (`"document": "profile-result"`).

An assessment document is the partial form. It declares its family explicitly:

```json
{
  "format": "objective-morality-assessment",
  "version": "1",
  "label": "mixed",
  "premises": {
    "universalized_result.self_collapse": {"value": false},
    "universalized_result.contradiction_in_will": {"value": true},
    "cooperative_outcome.societal_trust_change": {"value": -2}
  }
}
```

A premise entry is exact (`{"value": ...}`), constrained (`{"constraint": ...}`), or inapplicable (`{"inapplicable": "reason"}`). Absence means unknown. An exact zero is a value, not an unknown; it does not by itself imply a neutral verdict. Each entry may carry `"source": "supplied"` or `"source": "converted"`.

An engine whose required premises are not all exact is **undetermined** for that run. Undetermined is a valid outcome, not an error or a neutral verdict: `run` exits 0, the document has no `value` or `core` for that engine, and the readiness block lists the missing, constrained, or inapplicable premises. The evaluator does not
claim the supplied premises are logically insufficient; the separate `morals analyze` report
examines finite and symbolic sufficiency when you need that question.

A caller that needs a strict gate can add `--require-determined`. The result document is still written, but the command exits 1 if any selected engine is undetermined. Without the flag, a valid partial evaluation exits 0.

The command detects the document family from `format` and `version`. A document with the wrong family or version, or with a `premises` field but no family identity, is an error; it is never parsed silently as a complete case.

`validate` accepts the same document families and `--engine` selection. It separates structural validity from readiness:

```sh
morals validate partial.json --engine rawlsian --engine kantian
morals validate --case trolley_switch --engine rawlsian
```

A structurally valid partial assessment exits 0 even when selected engines are undetermined. Invalid input exits 1.

## Analyze sufficiency

`morals analyze` reports what a partial case determines over an explicit finite domain or the
audited symbolic fragment. It keeps finite scans, relevance, established reasons, hypothetical
completions, acquisition, symbolic proofs, profile determination, and budget exhaustion separate.
It is not a ninth verdict or an aggregate moral answer.

```sh
morals analyze partial.json --engine kantian --reason
morals analyze partial.json --engine rawlsian --preset research --reason
morals analyze partial.json --engine rawlsian --domain domain.json
morals analyze partial.json --engine rawlsian --prior prior.json --costs costs.json
morals analyze partial.json --engine rawlsian --require-determined -f json
morals analyze partial.json --engine kantian --budget evaluations=0
```

`--domain FILE` supplies an explicit finite declaration; `--preset research` explicitly selects the
labelled research slices. They are mutually exclusive. `--prior` and `--costs` are both required
together and only with exactly one selected engine; expected cost has no default model.
`--reason` computes the reason families; `--foil VERDICT` adds foil-excluding cubes, implies
reasons, and requires one engine. `--budget NAME=VALUE` overrides a resource pool for the call.

An unsupported, conditional, incomplete, unknown, or counterexample result is a valid analysis and
exits 0. A soft budget stop writes an honest partial report and exits 0; a hard stop writes the
preserved partial report and exits 1. `--require-determined` exits 1 unless every selected engine
is unconditionally determined by a finite scan or a qualifying complete symbolic proof; a proof does
not qualify when an exact assessment is outside the declared finite domain or the assessment and
declaration intersect emptily. The document is still written. The JSON format is the versioned sufficiency document
(`"document": "sufficiency"`, `"schema_version": "1"`). Text and Markdown render the same evidence
with separate sections and scope caveats. Both start with an evidence-derived conclusion, and the
JSON document records strict determination under `strict_determination`.

The full walkthrough is [Analyze a case]({{ '/guides/analyze/' | relative_url }}). The vocabulary is
in [Analysis semantics]({{ '/research/analysis-semantics/' | relative_url }}).

## Discover requirements

`morals requirements` reads the actual engine contracts. It shows each selected engine's required premise keys, types, domains, semantic descriptions, versions, definition identities, and engine-specific interpretations. Shared premises are deduplicated by profile composition.

```sh
morals requirements
morals requirements --engine aristotelian --engine ethics_of_care
morals requirements --engine rawlsian -f json
```

A declared requirement is what the engine reads, not a claim that every declared premise is logically necessary for a verdict. Premises used only by optional consistency checks are listed separately from engine requirements; for a selected profile where a check cannot run, its extra premises are not listed.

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
morals compare original.json modified.json --engine kantian,rawlsian
morals compare original.json modified.json -f markdown -o comparison.md
```

The two inputs are either two file paths (with at most one `-` for standard input) or two `--case` names. Mixing a file and a bundled name is a usage error, so the left and right sides are never ambiguous. Export a bundled case first with `morals new --case NAME -o name.json` if you want to compare it with your own file. Default labels are the file stem, `stdin`, or the case name; `--label` overrides them in order.

The report contains:

- The effective premises of both cases and a structured list of the premises that differ, including nested fields such as `consequences.individual_impact.AGENT`.
- A side-by-side table of the selected verdicts (all eight without `--engine`), each with its GOOD/BAD/NEUTRAL core value.
- Whether each verdict changed and, separately, whether its core classification changed. A tradition can change its verdict while keeping the same core value (for example Nietzschean Master Good to Slave Good, both good).
- Cross-engine consistency notes for each case, and the engine version and source revision needed to reproduce both evaluations.

Lists are compared as ordered sequences with multiplicity. The Rossian and Nietzschean rules count entries. The current Ethics of Care implementation also adds floating-point relationship weights in list order before truncating the total, so reordering identical entries can change its verdict. That is a known numerical limitation of the algorithm, not an intended philosophical property; the comparison keeps the order so it reports the difference faithfully. The algorithm is unchanged in this release.

With `--engine`, both sides use the same selected profile and the JSON `schema_version` becomes `"2"` with a `profile` block and per-side consistency scope. Without it, the version-1 shape is unchanged.

The comparison reports observed differences, not causes. When several premises change at once, it does not identify any one of them as the cause of a changed verdict.

## Sweep one premise

`morals sweep` holds every premise constant except one and evaluates a case across a range or a set of values. It reports each verdict, where a verdict transitions, and where it stays steady.

```sh
morals sweep --case trolley_switch --premise consequences.net_utility --from -20 --to 20 --step 1
morals sweep --case trolley_switch --premise cooperative_outcome.stable --values false,true
morals sweep --case trolley_switch --premise agent.agent_type --values STRANGER,FRIEND,FAMILY_MEMBER
morals sweep --case trolley_switch --premise consequences.net_utility --values 0,4,8 --engine utilitarian
```

`--premise` is a dotted path to one scalar premise. Only integers, booleans, and enums can be swept; list and dictionary premises are rejected because varying them is a combinatorial experiment. For an integer premise, give an inclusive range with `--from`, `--to`, and `--step`, or an explicit list with `--values`. Boolean and enum premises need `--values`. Enum values are the member names in capitals (`SHORT`, not `short`). Discrete values keep their order and multiplicity: a repeated value is a separate point, and transitions are reported by point index.

A single sweep is capped at 500 evaluations by default. `--max` raises the cap up to 5000, and the cap is checked before any evaluation runs.

The report separates a tradition's own verdict from its GOOD/BAD/NEUTRAL core value, exactly as `compare` does. A transition can change the verdict while leaving the core value the same. The report also lists a stable run for every engine: the consecutive tested values over which its verdict did not change.

**Read "stable" carefully.** Stability is observed across the tested values only. An untested value may produce a different verdict. These are the behavior of the implemented models under controlled premises, not a probability, a confidence interval, or a claim of philosophical certainty.

The JSON document is versioned separately (`schema_version` `"1"`) and records the base case, the tested domain, every evaluated point with its effective premises, the transitions, the stable runs, and the engine version and source revision. With `--engine`, the document uses `schema_version` `"2"` and adds the selected profile and one consistency scope. The explicitly swept premise is always evaluated, even when no selected engine reads it; the report then truthfully shows no transition.

## Batch evaluation

`morals batch` evaluates a collection of cases and reports descriptive counts.

```sh
morals batch case1.json case2.json case3.json
morals batch cases/*.json --format json
morals batch --bundled --format markdown
morals batch --case trolley_switch --case trolley_fat_man
morals batch --bundled --engine rawlsian
```

Inputs are positional files (with at most one `-` for standard input), one or more `--case NAME` public cases, or `--bundled` for every public case. `--bundled` never includes `suicide`.

The forms can be mixed. The report always uses this order, regardless of the order the flags appear on the command line: `--bundled` cases in catalog order, then repeated `--case` names in the order given, then positional files in command-line order. Every case carries an `index` and its `source`, so two inputs with the same file stem or a repeated case remain distinct.

The report lists each case with its status. An invalid or unreadable case is recorded with its errors instead of aborting the run; the command exits 1 if any case failed, but still writes the full report to standard output. Input failures and evaluation failures are distinguishable: a case that validates but fails numerically during evaluation also keeps its effective premises, so the failure can be reproduced and investigated. The aggregates cover the evaluated cases only:

- The distribution of each selected tradition's own verdict labels.
- The distribution of GOOD, BAD, and NEUTRAL for each selected tradition.
- How many cases were unanimous (all selected cores equal) and how many were not.
- For each case, how the selected engines grouped by core value, including every tied plurality. The report does not pick a winner or label one group "agreement."

With `--engine`, the JSON `schema_version` becomes `"2"` and each case embeds a profile-result document. Distributions and agreement use only the selected engines. A one-engine profile sets `single_engine: true`, `cross_tradition_agreement_applicable: false`, and `agreement_scope: "not_applicable_single_engine"`; it reports individual verdict and core distributions but no unanimity or grouping statistics. An undetermined selected engine is recorded and counted separately, never as `NEUTRAL`. A malformed case is isolated to its own entry and does not discard other results. Without `--engine`, the version-1 eight-engine shape is unchanged.

Agreement is a count over these cases, not a measure of correctness, and not a statistical frequency.

## Replay audit records

`morals replay FILE` re-runs the recorded premises under the recorded profile, re-applies the provider's
policy, and reports field-level comparisons. Strict matching is the default: verdicts, decision,
profile, policy version, package version, engine revision, engine contract identities, revision
metadata, and premise-contract version must all agree.

```sh
morals replay report_audit.json
morals replay report_audit.json --allow-semantic-match
```

`--allow-semantic-match` accepts matching verdicts, decision, profile, and policy with package,
revision, or contract metadata drift, prints a warning, and exits 0. A semantic mismatch or an
invalid/unsupported record fails in both modes. A recorded custom implementation, unregistered
engine, or implementation identity mismatch is unsupported and is never replaced with canonical
code. The historical v0.5.0 record shipped in `docs/assets/examples/` is a useful migration check:
strict replay exits 1 because its source revision differs, while the opt-in accepts the semantic
match with a warning.

Replay validates recorded premises strictly and requires an exact complete-case round trip. A
semantic match is reproducibility, not authentication of the record.

## For developers

`run` and `validate` need exactly one input: a JSON file, `-` for standard input, or `--case NAME`. A missing input is a usage error (exit 2); the command will not silently wait on standard input.

```sh
morals run case.json
cat case.json | morals run -
morals run --case trolley_switch --format json --output result.json
```

Output defaults to standard output. `-o/--output FILE` writes to a file and refuses to overwrite the command's own input or a packaged case. Otherwise `run`, `compare`, `sweep`, and `batch` truncate and replace an existing output file without a prompt or backup, and write directly rather than via an atomic rename. `new` is deliberately different: it creates exclusively and refuses an existing file unless `--force` is given. Choose a distinct output path when you need to keep an earlier report.

Formats are `text` (the default), `json`, and `markdown` for `run`, `analyze`, `replay`, `engines`, and `cases`; `validate` supports `text` and `json`. A Markdown `run` report includes the effective premises, the engine version and source revision, the verdict table, any consistency notes, and a rule-scope caveat, so the report is reproducible on its own. Profile-result Markdown ends with a newline, like the other report formats. `analyze -f json` is the full versioned sufficiency document; text and Markdown are deterministic views of that evidence.

`--case NAME` accepts a bundled public case name only. It never opens a filesystem path; `load_bundled_case` rejects paths and traversal with `ValueError`.

`run` and `validate` accept a complete case or an assessment document. A complete case without `--engine` keeps the version-1 result shape. A selected profile, or any assessment document, uses the profile-result shape, which records the action, case label, effective assessment, readiness, selected identities, premise definitions, determined and undetermined decisions, and consistency scope. Its Markdown report also includes the package version, engine source revision, revision scope, authentication status, premise-contract version, and revision coverage of each selected implementation. The revision identifies built-in source files; it is not an authentication signature and does not cover arbitrary custom code.

An unfavorable verdict or an undetermined decision still exits 0. A runtime problem, malformed input, or unsupported document family exits 1. A usage problem exits 2. With `--format json`, a runtime error appears on standard error as `{"error": "..."}`, so a script can parse it.

## For AI agents

Discover the cases, read the schema, validate, then run:

```sh
morals cases --format json
morals engines --format json
morals requirements --engine rawlsian --format json
morals schema
morals validate --case trolley_switch --format json
morals run --case trolley_switch --format json
morals run partial.json --engine rawlsian --format json
morals new --case trolley_switch -o my_case.json
morals compare my_case.json my_case.json --format json
```

`morals schema` prints JSON Schema draft-07 generated from the engine's own enums and dataclasses. `validate` uses the same rules as `run`, reports every problem at once, and rejects unknown fields. That is stricter than the Python deserializer, which ignores unknown keys and stops at the first error.

The JSON result is a versioned document:

```json
{
  "schema_version": "1",
  "case": {"name": "trolley_switch", "premises": {"action_description": "..."}},
  "engine": {"version": "0.7.0", "revision": "sha256 of the engine sources"},
  "verdicts": {"Kantian": {"value": "Permissible", "core": "GOOD", "quality": "..."}},
  "consistency": []
}
```

The premises are echoed as the engine received them, and the engine version and source revision are recorded, so a run can be reproduced. The `value`/`core`/`quality` keys match the audit record that `morals replay` verifies. The `quality` text explains the implemented rule; it is not independent evidence for the tradition's broader philosophical claim. The same caveat applies to Rawlsian, Kantian, Contractualist, and Nietzschean explanations in particular.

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
| 0 | Valid evaluation, including any moral verdict and any undetermined decision; also a valid analysis with unsupported, conditional, incomplete, unknown, or counterexample evidence, and a soft analysis budget stop |
| 1 | Runtime error: unreadable file, invalid UTF-8, invalid or too-deeply-nested JSON, a number too large to parse or evaluate, invalid case, assessment, domain, prior, or cost document, unsupported document family or version, unknown engine selection, replay mismatch, write failure, refusing to overwrite a file without `--force`, input/output collision, a sweep that cannot be built, a `batch` with at least one failed or undetermined case, a hard analysis budget stop, or an unmet `analyze --require-determined` |
| 2 | Usage error: missing or conflicting input, mixed comparison inputs, an empty `--engine` token, an invalid sweep domain, an evaluation cap exceeded, unknown flag, conflicting analysis inputs, `--domain` with `--preset`, prior/cost mismatch or multi-engine use, multi-engine foil, or an invalid `--budget` override |

## Related pages

- [Project reference]({{ '/reference/' | relative_url }}#cli) — every command, option, and contract.
- [Analyze a case]({{ '/guides/analyze/' | relative_url }}) — sufficiency reports, explicit
  domains, acquisition models, symbolic proofs, and resource exhaustion.
- [Write your first ethics case]({{ '/write-a-case/' | relative_url }}) — build a case in Python.
- [Add a case]({{ '/guides/add-a-case/' | relative_url }}) — the JSON-only path.
- [Integrate the engine]({{ '/guides/ai-guardrail/' | relative_url }}) — audit records and replay.
