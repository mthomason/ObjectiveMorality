---
layout: landing
title: "Use the command line"
description: "Evaluate a keyed case document, read the evaluation report, validate inputs, select traditions, compare, sweep, batch, and replay audit records."
permalink: /guides/cli/
---

# Use the command line

The `morals` command runs the same canonical engine profile as the Python library, one case at a
time. The profile has twenty-eight engines. Without `--engine`, every canonical engine is
evaluated; `--engine` selects a subset.

It is deterministic and offline. It never calls a model, and an unfavorable verdict is a result,
not an error. The engine does not average the verdicts into one answer; the GOOD/BAD/NEUTRAL value
shown for comparison is a lossy projection.

## Run it

From a checkout, `python3 -m morals` and the installed `morals` script behave identically. With no
arguments the command prints its help and exits 0.

```sh
morals --version
morals --help
```

The commands are:

| Command | What it does |
| --- | --- |
| `morals demo` | Show the trolley switch and footbridge side by side for 13 selected traditions. |
| `morals run INPUT` | Evaluate a keyed case document, complete case, or assessment document. `INPUT` is a JSON file, `-` for standard input, or `--case NAME` for a bundled public keyed case. |
| `morals analyze INPUT` | Report finite determination, relevance, reasons, acquisition, symbolic evidence, profile determination, and budget use. Symbolic requests currently return `UNSUPPORTED` for every canonical engine. |
| `morals validate INPUT` | Validate a keyed case document, complete case, or assessment and report readiness. |
| `morals new [--case NAME]` | Write a keyed template, export the bundled keyed case that `run --case NAME` evaluates, or author a case with `--interactive`. |
| `morals compare INPUT INPUT` | Compare two cases' premises and per-engine statuses. |
| `morals sweep INPUT` | Vary one exact scalar premise across a range or a set of values. |
| `morals batch [INPUT ...]` | Evaluate many cases and report descriptive aggregates. |
| `morals schema` | Print the keyed case document schema. `--document-format complete` prints the legacy complete-case schema. |
| `morals replay FILE [--allow-semantic-match]` | Replay a historical complete-case record or re-evaluate a keyed record. Strict by default. |
| `morals engines` | List canonical engine IDs, names, contract versions, premise counts, and verdict values. |
| `morals requirements` | Show the selected profile's premise requirements and interpretations. |
| `morals cases` | List the 35 public bundled keyed cases. |

## Read the evaluation report

`run` builds one `EvaluationReport` from the executed profile result. Every presentation form is
derived from it.

```sh
morals run --case trolley_multitradition --detail summary
morals run --case trolley_multitradition --detail standard
morals run --case trolley_multitradition --detail verbose
morals run --case trolley_multitradition --format json
morals run --case trolley_multitradition --format markdown --detail verbose
```

The text and Markdown `summary` shows the case, the profile, the determined and undetermined
engine counts, each determined engine's own verdict and meaning, each undetermined engine's
unresolved premises, the judgment-status counts, the lossy GOOD/BAD/NEUTRAL projection, divergence
notes, and the consistency scope. `standard` is the default; it adds each engine's execution
explanation, decisive and considered premises, sources, and limitations. `verbose` adds every
supplied premise and assessment state, engine metadata, and the full consistency scope. `full` is
an accepted alias for `verbose`.

The JSON form is always the complete versioned `evaluation-report` document. It identifies the
case, action, supplied premises, selected profile, per-engine statuses, judgment statuses,
execution paths, verdicts, projection groups, divergence notes, consistency data, and the engine
version and source revision. Detail changes presentation only; it never changes the JSON.

An engine with **no verdict** is not a neutral verdict. It means at least one premise the engine reads is
absent, constrained, or inapplicable. A determined engine can still publish a non-determinate
judgment such as a conflict or insufficient information; that is not a determinate moral
judgment. `run` exits 0 for a valid partial evaluation. Add `--require-determined` for a strict
gate: the report is still written, but the command exits 1 with a concise reason when any selected
engine lacks a determinate moral judgment. A produced verdict alone is not enough.

If a saved interactive case records an `interactive:...` profile, `--use-case-profile` reproduces
that engine selection explicitly. Without the flag the profile is metadata and the canonical
profile is selected.

The `suicide` case remains part of the regression tests, but it is never listed by `morals cases`
and cannot be loaded with `--case`. The current demo uses the two keyed trolley documents instead.

## Case documents and assessment documents

The keyed case document is the canonical input. It declares its family explicitly:

```json
{
  "format": "objective-morality-case",
  "version": "1",
  "label": "library_shift",
  "action": "I promised to cover a friend's library shift. I left to help a classmate study, without arranging cover.",
  "premises": {
    "duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
    "duty_assessment.duties_violated": {"value": ["FIDELITY"]},
    "rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
    "rossian.violated_degrees": {"value": {"FIDELITY": "MODERATE"}}
  }
}
```

Each premise entry is exact (`{"value": ...}`), constrained (`{"constraint": ...}`), or
inapplicable (`{"inapplicable": "reason"}`). Absence means unknown. An exact zero, `false`, empty
list, or empty mapping is a value. An entry may carry `"source": "supplied"` or `"source":
"converted"`; the source is recorded and does not affect evaluation. A `citations` object may map
assessed premise keys to source identifiers; citations are recorded metadata.

A complete case (the legacy `MoralContext` shape) is converted to an all-exact assessment. It
cannot express an absent premise. An assessment document (`format:
"objective-morality-assessment"`) carries partial premises in the same exact/constrained/
inapplicable vocabulary. The command detects the document family from `format` and `version`; a
document with a `premises` field but no family identity is an error.

`validate` accepts the same inputs and separates structural validity from readiness:

```sh
morals validate library_shift.json --engine rossian
morals validate --case rawlsian_out_of_scope --engine rawlsian
morals validate --case trolley_switch --engine rossian
```

Validation reports structural validity and declared-premise completeness. It does not execute an
engine, so an incomplete declared set is never described as "not ready" or as proof that the engine
cannot evaluate the case: a sufficient partial judgment may still be available. A structurally
valid partial case exits 0; invalid input exits 1.

## Select engines

`--engine` selects one or more engines by stable ID or exact display name. Repeat the flag or use a
comma-separated list:

```sh
morals run --case contractualist_coerced_agreement --engine contractualist,rawlsian
morals run library_shift.json --engine rossian
morals run library_shift.json --engine rossian --detail verbose
morals requirements --engine rossian --engine kantian
morals validate library_shift.json --engine rossian --require-determined
```

A selection is resolved in canonical registry order. An empty, unknown, or ambiguous token is a
usage or runtime error before evaluation. A selected engine that is undetermined is recorded with
its unresolved premise keys and is never counted as `NEUTRAL`.

## Analyze sufficiency

`morals analyze` reports what a partial case determines over an explicit finite domain or the
audited symbolic fragment. It keeps finite scans, relevance, established reasons, hypothetical
completions, acquisition, symbolic evidence, profile determination, and budget exhaustion separate.
No canonical engine currently has an audited fragment, so every symbolic request returns
`UNSUPPORTED`.
It is not a ninth verdict and not an aggregate moral answer.

```sh
morals analyze partial.json --engine kantian --reason
morals analyze partial.json --engine kantian --preset research --reason
morals analyze partial.json --engine rossian --domain domain.json
morals analyze partial.json --engine rossian --prior prior.json --costs costs.json
morals analyze partial.json --engine rossian --require-determined -f json
morals analyze partial.json --engine kantian --budget evaluations=0
```

`--domain FILE` supplies an explicit finite declaration; `--preset research` explicitly selects the
labelled research slices. They are mutually exclusive. `--prior` and `--costs` are both required
together and only with exactly one selected engine; expected cost has no default model. `--reason`
computes the reason families; `--foil VERDICT` adds foil-excluding cubes, implies reasons, and
requires one engine. `--budget NAME=VALUE` overrides a resource pool for the call.

An unsupported, conditional, incomplete, unknown, or counterexample result is a valid analysis and
exits 0. A soft budget stop writes an honest partial report and exits 0; a hard stop writes the
preserved partial report and exits 1. `--require-determined` exits 1 unless every selected engine
is unconditionally determined by a finite scan or a qualifying complete symbolic proof; no
canonical engine currently qualifies for the symbolic path. The document
is still written. The JSON format is the versioned sufficiency document (`"document":
"sufficiency"`, `"schema_version": "2"`). The full walkthrough is [Analyze a
case]({{ '/guides/analyze/' | relative_url }}).

## Discover requirements

`morals requirements` reads the actual engine contracts. It shows each selected engine's required
premise keys, types, domains, semantic descriptions, versions, definition identities, and
engine-specific interpretations. Shared premises are deduplicated by profile composition.

```sh
morals requirements
morals requirements --engine rossian --engine ethics_of_care
morals requirements --engine rawlsian -f json
```

A declared requirement is what the engine reads, not a claim that every declared premise is
logically necessary for a verdict. Premises used only by optional consistency checks are listed
separately from engine requirements.

## Author a case

`morals new` writes a keyed case document by default. With no options it writes a blank template,
which is a starting point and not an evaluation of a real action:

```sh
morals new
morals new -o my_case.json
morals new --case trolley_multitradition -o my_case.json
morals new --case trolley_switch -o exported_keyed.json
morals new --document-format complete -o legacy_template.json
```

The output is always JSON. `--case NAME` exports the same keyed document that
`morals run --case NAME` evaluates. `--document-format complete` without `--case` writes only a
blank legacy complete-case template; complete-case files remain accepted as archived input, but
the legacy bundled export is retired. `--document-case` remains a deprecated alias for `--case`
and prints a warning on standard error. `new` protects your work: without `--force` it refuses to
replace an existing file, and it never overwrites a case that ships with the package, even in an
editable install.

## Author a case interactively

`--interactive` replaces the export mode with the **Twenty Questions** authoring flow. The questions
are generated from the selected engines' premise contracts; no separate questionnaire is
maintained.

```sh
morals new --interactive
morals new --interactive -o my_case.json
morals new --interactive --engine kantian --engine rossian --report my_case.report.md
morals new --interactive --resume my_case.json
```

The flow asks for the action, a case name, and one or more traditions. It supports boolean, enum,
integer, text, list, and mapping controls with immediate validation, and it offers skip,
inapplicable, integer-range, and enum-set answers where the contract allows them. An unanswered
question starts on Skip, never on an affirmative answer or a substantive value; revising an answer
preselects the saved choice, constrained set, inapplicable reason, or mapping. Every question offers
Back; the finish menu offers review, revision, and continuing with an incomplete case. An unanswered
premise stays unknown and is never defaulted to false, zero, or an empty collection; an
intentionally empty list or mapping is recorded as an exact answer.

After each answer the selected engines are re-evaluated. A determined engine, including one whose
partial judgment was decisive, drops out of the question set. When one engine's whole contract has
natural boolean or enum domains, the existing finite minimax acquisition analysis proposes its next
premise; otherwise a deterministic order chooses among the unresolved premises. The flow does not
claim to know the total number of questions or to choose a globally optimal question for a
multi-engine profile.

The options are:

| Option | Meaning |
| --- | --- |
| `--interactive` | Run the authoring flow. Cannot be combined with `--case` or `--document-format complete`. |
| `--engine NAME` | Select a tradition by ID or exact display name; repeatable or comma-separated. Without it, the flow asks. |
| `-o/--output FILE` | Save the case to `FILE`. Existing files are protected unless `--force` is given; the flow asks before overwriting. |
| `--resume FILE` | Continue a keyed case document. The recorded `interactive:<engine-id>,...` profile restores the engine selection. Saves back to `FILE` unless `-o` names another path. |
| `--report FILE` | Also write the evaluation report. |
| `--report-format text\|markdown\|json` | Report format (default: `markdown`). |
| `--detail summary\|standard\|verbose` | Detail for the terminal and the report (default: `standard`; `full` is an alias for `verbose`). |
| `--plain` | Force the numbered-menu fallback. |
| `--force` | Replace an existing output or report file without asking. |

The saved file is the canonical `objective-morality-case` document and works with `run`, `validate`,
`compare`, `sweep`, `batch`, and `replay`. The declared profile records only the interactive engine
selection, so two saved cases with different selections are not silently compared as one profile.
A packaged public case can be opened with `--resume`, but it is read-only: saving asks for a new
path. The flow never lists or exports the nonpublic `suicide` regression case and refuses to open
its packaged file by path.

The enhanced prompts need the optional `interactive` extra. Without it, or when standard input is
not a terminal, the command prints a short note and continues with the numbered menu. The flow is
offline and does not call a model. Saving returns 0; a deliberate quit without saving returns 0; a
cancellation (Ctrl-C or end of input) returns 130 and saves a draft when an output path is known.
The [Twenty Questions guide]({{ '/guides/interactive/' | relative_url }}) is the full walkthrough.

## Compare two cases

`morals compare` evaluates two cases and reports the observed differences. It accepts two file
paths (with at most one `-` for standard input) or two bundled keyed case names. Verdict and
judgment-status differences come first; premise differences appear at standard detail. A
comparison of a case with itself says immediately that no differences were found.

```sh
morals compare library_shift.json library_shift_released.json --engine rossian
morals compare --case trolley_switch --case trolley_fat_man
morals compare original.json modified.json --format json
```

File inputs may be keyed case documents, complete cases, or assessment documents. Bundled keyed
cases need no export. The two cases
must share a declared case profile and compatible premise definitions. Default labels are the file
stem, `stdin`, or the case name; `--label` overrides them in order.

The report contains:

- The case documents, definitions, readiness, and a premise diff over keyed entries.
- A side-by-side row per engine with its determined verdict and core projection, or its
  undetermined status and unresolved keys.
- `value_changed` and `core_changed` only when both sides are determined. Otherwise the status
  difference is the observation.
- Consistency notes and reproduction metadata.

The reports never name a single premise as the cause of a changed verdict, because a comparison
may change several premises at once. The keyed form is schema version 4; the legacy complete-case
comparison families remain available for their existing callers.

## Sweep one premise

`morals sweep` holds every other assessed entry constant and varies one exact premise across a
range or a set of values.

```sh
morals sweep case.json --premise kantian.maxim_fails_conception --values false,true
morals sweep case.json --premise consequences.net_utility --from -20 --to 20 --step 1
morals sweep --case contractualist_coerced_agreement --premise contractualist.unforced --values false,true
```

Only exact integer, boolean, and enum premises are sweepable. A list, mapping, or text premise is
refused rather than given an invented finite domain. For an integer premise, give an inclusive
range with `--from`, `--to`, and `--step`, or an explicit list with `--values`. Boolean and enum
premises need `--values`; enum values are member names (`INCLINATION`, not `inclination`).

A single sweep is capped at 500 evaluations by default. `--max` raises the cap up to 5000, and the
cap is checked before any evaluation runs. The report separates each engine's own verdict from its
GOOD/BAD/NEUTRAL core, records every tested point, and reports transitions and stable runs.
Transitions are observed differences between consecutive tested values. Verdict transitions,
judgment-status transitions, and execution-status changes are reported separately. A repeated
value is a separate point.

**Read "stable" carefully.** The summary separates a stable determinate verdict from an unchanged
non-determinate outcome and from an outcome with no verdict. An engine that never returned a
determinate judgment is not described as stable on a verdict. Stability is observed across the
tested values only; an untested value may produce a different outcome. These are the behavior of the implemented models under
controlled premises, not a probability, a confidence interval, or a claim of philosophical
certainty. The keyed JSON form is schema version 4.

## Batch evaluation

`morals batch` evaluates a collection of cases and reports descriptive counts.

```sh
morals batch case1.json case2.json case3.json
morals batch --bundled --format markdown
morals batch --bundled --engine rossian
morals batch --case trolley_switch --case trolley_fat_man
```

Inputs are positional files (with at most one `-` for standard input), one or more `--case NAME`
bundled keyed cases, or `--bundled` for every public keyed case. `--bundled` evaluates the 35-case
public catalog and never includes `suicide`. File inputs may be keyed case documents, complete
cases, or assessment documents.

The keyed batch groups cases by declared case profile and action. It never pools unrelated actions
or profiles. For each group it reports per-engine determined and undetermined counts, verdict-label
distributions, and GOOD/BAD/NEUTRAL distributions. `partial` means some engines are determined and
some are undetermined for a case. An invalid or unreadable case is recorded with its errors instead
of aborting the run. A batch of successfully evaluated cases exits 0 even when some judgments are
unresolved; add `--require-determined` to exit 1 unless every engine result is a determinate
moral judgment. Genuine input or execution errors always exit 1. The full report is still written.
An engine verdict-contract failure is an implementation error and propagates. The keyed JSON form
is schema version 4.

Agreement is a count over these cases, not a measure of correctness and not a statistical
frequency.

## Replay audit records

A historical complete-case record and a 0.8 keyed record are different families. `morals replay`
reads the record's schema version and selects the matching path.

```sh
morals replay report_audit.json
morals replay report_audit.json --allow-semantic-match
```

For a version-1 or version-2 complete-case record, replay re-runs the recorded premises under the
recorded profile, re-applies the provider's policy, and reports field-level comparisons. Strict
matching is the default: verdicts, decision, profile, policy version, package version, engine
revision, engine contract identities, revision metadata, and premise-contract version must all
agree. `--allow-semantic-match` accepts matching verdicts, decision, profile, and policy with
package, revision, or contract metadata drift, prints a warning, and exits 0. A recorded custom
implementation, unregistered engine, or implementation-identity mismatch is unsupported and is
never replaced with canonical code.

For a version-4 keyed record, replay parses the stored case document against the recorded profile,
re-evaluates it through `run_case` under the recorded canonical implementations, and reports the
recorded and re-evaluated statuses and verdicts separately. A rule change never produces an exact
match, even when the stable verdicts happen to agree. `rules_changed` reports whether the revision,
contract, or premise-contract version changed.

The historical v0.5.0 record shipped in `docs/assets/examples/` is a migration check of a different
kind. Its classic premises are re-evaluated under the current profile, where the corrected engines
are undetermined because they read new premises. The recorded verdicts are therefore not
reproduced, and strict and semantic replay both fail. The record remains replayable as history; use
the 0.5.0 release artifacts to reproduce its original output. A semantic match, where available, is
reproducibility, not authentication of the record.

## For developers

`run`, `validate`, and `analyze` need exactly one input: a JSON file, `-` for standard input, or
`--case NAME`. A missing input is a usage error (exit 2); the command
will not silently wait on standard input.

```sh
morals run case.json
cat case.json | morals run -
morals run --case trolley_switch --format json --output report.json
morals run --case trolley_multitradition --format markdown --detail verbose
```

Output defaults to standard output. `-o/--output FILE` writes to a file and refuses to overwrite
the command's own input or a packaged case. Otherwise the output commands truncate and replace an
existing output file without a prompt or backup. `new` is deliberately different: it creates
exclusively and refuses an existing file unless `--force` is given.

Formats are `text` (the default), `json`, and `markdown` for `run`, `analyze`, `replay`, `demo`,
`engines`, and `cases`; `validate` supports `text` and `json`. `--detail
summary|standard|verbose` (`full` is an alias for `verbose`) is accepted by the human-facing
commands and changes presentation only. JSON is always the complete machine document.

An unfavorable verdict or an undetermined decision still exits 0. A runtime problem, malformed
input, unsupported document family, or unmet strict gate exits 1. A usage problem exits 2. With
`--format json`, a runtime or usage error appears on standard error as a JSON document with an
`error` and `error_type`, so a script can parse it. A closed downstream pipe exits 141 with no
traceback. Detail is `summary` by default; `standard` and `verbose` are explicit.

## For AI agents

Discover the cases, read the schema, validate, then run:

```sh
morals cases --format json
morals engines --format json
morals requirements --engine rossian --format json
morals schema
morals validate --case trolley_multitradition --format json
morals run --case trolley_multitradition --format json
morals new --case trolley_multitradition -o my_case.json
morals compare my_case.json my_case.json --format json
```

`morals schema` prints JSON Schema draft-07 generated from the engines' own premise definitions.
`validate` uses the same definitions as `run`, reports every problem at once, and rejects unknown
premise keys. That is stricter than the legacy Python deserializer for complete cases.

The JSON report is a versioned document:

```json
{
  "schema_version": "2",
  "document": "evaluation-report",
  "case": {"label": "library_shift", "action": "I promised...", "premises": []},
  "profile": {"contract_version": "1", "engine_ids": ["rossian"], "premise_keys": []},
  "summary": {"total": 1, "determined": 1, "undetermined": 0, "judgment_counts": {"determinate": 1}},
  "engines": [
    {
      "engine_id": "rossian",
      "display_name": "Rossian",
      "status": "determined",
      "judgment_status": "determinate",
      "partial_basis": false,
      "evaluand": "one act's prima facie status",
      "question": "Which prima facie duties does the act honor and violate?",
      "interpretation_id": "rossian.prima-facie-partial-order.v3",
      "maturity": "defensible-with-limitations",
      "premises": ["duty_assessment.duties_upheld"],
      "verdict": {"label": "Prima Facie Overridden", "member": "PRIMA_FACIE_OVERRIDDEN", "verdict_type": "RossianMoralVerdict", "quality": "...", "judgment_status": "determinate"},
      "core_projection": "BAD",
      "missing": [],
      "constrained": [],
      "inapplicable": [],
      "branch_id": "violated_duty_outweighs_upheld",
      "decisive_premises": ["rossian.violated_degrees"],
      "considered_premises": ["duty_assessment.duties_upheld"],
      "explanation": "The strongly violated duty outweighs ...",
      "sources": ["Ross, The Right and the Good (1930; reprint 2002)"],
      "public_sources": ["Ross, The Right and the Good (1930; reprint 2002)"],
      "limitations": ["The case supplies one act's prima facie assessment ..."]
    }
  ],
  "projection": {"scale": "GOOD/BAD/NEUTRAL", "groups": [{"core": "BAD", "engines": ["Rossian"]}], "caveat": "..."},
  "divergence_notes": [],
  "consistency": {"checks_run": [], "checks_skipped": [], "notes": []},
  "engine": {"version": "0.9.1", "revision": "...", "revision_scope": "builtin_engine_sources_only", "revision_authentication": false, "premise_contract_version": "1"}
}
```

The premises are echoed as the engines received them, and the engine version and source revision
are recorded, so a run can be reproduced. The `quality` text in a verdict entry explains the
implemented rule; it is not independent evidence for the tradition's broader philosophical claim.
The GOOD/BAD/NEUTRAL core is a lossy comparison projection, not a consensus or an average.
