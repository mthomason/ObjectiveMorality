---
layout: landing
title: "Start with the canonical profile"
description: "Install the engine, run a keyed case document through all 28 traditions, read determined and undetermined statuses, and use the reports, selection, comparison, sweep, batch, and replay commands."
permalink: /guides/getting-started/
---

# Start with the canonical profile

This walkthrough uses the canonical 0.8 architecture: keyed-premise case documents, the 28-engine
profile, determined and undetermined decisions, one authoritative evaluation report, and the
separate sufficiency report. A case supplies only the premises it assessed; an absent premise is
unknown.

**Version notice.** Objective Morality 0.9.1 was published on 2026-12-11. The canonical 28-engine
profile, keyed case document, and interactive authoring flow are the current workflow. Install the
published package with `python3 -m pip install objective-morality`; add the optional interactive
extra with `python3 -m pip install 'objective-morality[interactive]'`. The Homebrew formula
`brew install mthomason/tap/objective-morality` installs the interactive extra by default. The
clone below is for contributors who want the source tree and development tools. The 0.9.0, 0.8.1,
0.8.0, 0.7.0, and 0.6.0 releases remain available with their earlier workflows. Objective Morality requires
Python 3.11 or later; the engine and the existing noninteractive commands have no runtime
dependencies.

**0.10.0 release preparation (2026-12-13).** The 0.10.0 engine and `objective-morality-mcp` 0.1.0
are prepared for release but are not yet published. Until publication, the 0.9.1 install above is
the current package-index release; this guide and the source-tree clone describe the prepared 0.10.0
surface. After publication, install `python3 -m pip install objective-morality==0.10.0`; the
separate server install is in the [agent guide]({{ '/agents/' | relative_url }}).

**Prefer questions to JSON?** The interactive flow asks plain-language questions generated from the
premise contracts and saves a normal keyed case document. Install the optional extra and run:

```sh
python3 -m pip install 'objective-morality[interactive]'
morals new --interactive
```

The [Twenty Questions guide]({{ '/guides/interactive/' | relative_url }}) covers the controls, the
adaptive behavior, resuming, and the limits. The rest of this guide uses the one-shot commands.

```sh
git clone https://github.com/mthomason/ObjectiveMorality.git
cd ObjectiveMorality
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -e ".[dev]"
# Add the interactive extra while developing the prompts:
python3 -m pip install -e ".[dev,interactive]"
```

On Windows, activate the environment with `.venv\Scripts\activate` instead. The `dev` extra adds
the test and documentation tools; `interactive` adds Questionary for the enhanced prompts. Unless
a step says otherwise, run every command from the repository root.

## 1. Discover what is available

```sh
morals --help
morals engines
morals requirements --engine rossian
```

`morals engines` lists the 28 canonical IDs, display names, contract versions, premise counts,
implementation IDs, and verdict values. `morals requirements` reads the selected engine contracts
rather than a handwritten catalog. A declared requirement means "this engine reads this premise";
it is not a claim of logical sufficiency.

The generated inventories in the [reference]({{ '/reference/' | relative_url }}#the-canonical-engine-profile)
show every canonical engine and every premise definition.

## 2. Run a bundled keyed case

The package ships one public catalog of 35 keyed case documents. Start with the multi-tradition
trolley case:

```sh
morals run --case trolley_multitradition --detail summary
```

The default `summary` text report shows the case and action, the judgment-status counts, one line
per engine that returned a result, the grouped engines without a verdict, and the lossy projection.
`--detail standard` adds each engine's published reasoning and unresolved premise keys. Add
`--detail verbose` to see every supplied premise, citations, limitations, and each engine's
contract and implementation identity:

```sh
morals run --case trolley_multitradition --detail verbose
```

The JSON form is always the complete versioned `evaluation-report` document:

```sh
morals run --case trolley_multitradition --format json
```

An undetermined engine is **not** a neutral verdict. It means at least one premise that engine
reads is absent, constrained, or inapplicable. The report lists which. The command still exits 0
because a valid partial case is a valid outcome. Add `--require-determined` when a caller needs a
strict gate; the report is still written, but the command exits 1 if any selected engine is
undetermined.

## 3. Write a small keyed case

Save this as `library_shift.json`:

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

Validate and run it with the Rossian engine:

```sh
morals validate library_shift.json --engine rossian
morals run library_shift.json --engine rossian --detail verbose
```

The Rossian rule compares prima facie duties through an ordinal partial order. Fidelity is a duty
of perfect obligation; at an equal degree it outranks beneficence. The verdict is
**Prima Facie Overridden**. Change only the promise release:

```json
{
  "format": "objective-morality-case",
  "version": "1",
  "label": "library_shift_released",
  "action": "I promised to cover a friend's library shift. My friend released me from the promise, so I left to help a classmate study.",
  "premises": {
    "duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
    "duty_assessment.duties_violated": {"value": []},
    "rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
    "rossian.violated_degrees": {"value": {}}
  }
}
```

Save it as `library_shift_released.json` and run:

```sh
morals run library_shift_released.json --engine rossian
```

No listed duty is violated, so the verdict is **Not Overridden**. The changed fact entered the
premise, not the prose. That is the comparison the engine exists to make explicit.

## 4. Observe inapplicability and undetermined status

Run the bundled Rawlsian scope case:

```sh
morals run --case rawlsian_out_of_scope --engine rawlsian
```

All five institutional premises are supplied as inapplicable with a reason. The Rawlsian engine is
undetermined, and the report lists the inapplicable keys. Inapplicability is not `NEUTRAL`: the
engine has not said that the action is morally indifferent, only that justice as fairness does not
assign this object a basic-structure judgment.

Run the incomplete trolley case with all engines:

```sh
morals run --case trolley_multitradition
```

The premises the document supplies determine some engines; the rest are undetermined. Read the two
groups separately. The report never fills a missing premise with a default.

## 5. Select traditions

`--engine` is repeatable or comma-separated:

```sh
morals run --case contractualist_coerced_agreement --engine contractualist,rawlsian
morals run library_shift.json --engine rossian --engine rawlsian
```

A selected profile evaluates only those engines. The profile and report record the selected
identities in canonical registry order. In the first example the contractualist engine is
determined and returns `NOT_APPLICABLE`; the Rawlsian engine is undetermined because the case does
not supply its institutional premises. A selection that names an unknown engine fails before
evaluation; an empty or ambiguous token is a usage error.

## 6. Read the report, not a consensus

The GOOD/BAD/NEUTRAL line is a **lossy comparison projection**. Equal core values do not show that
engines agree in reasoning, and different core values do not show that one engine is wrong. The
authoritative verdict is the engine's own verdict. The report never averages the engines, ranks
them, or elects a winner.

The consistency section reports checks that ran and checks that were skipped, with the reason. A
skipped check is not a failed check. A tension between engines can be the interesting part of a
case.

## 7. Author, validate, and inspect the schema

```sh
morals new -o blank_case.json
morals new --case contractualist_coerced_agreement -o contractualist_case.json
morals new --case trolley_switch -o trolley_case.json
morals schema
morals validate contractualist_case.json
```

`morals new` writes a keyed template by default. `--case NAME` exports the same keyed document
that `morals run --case NAME` evaluates. `--document-format complete` without `--case` writes a
blank legacy complete-case template; archived complete-case files remain accepted as input.
`morals schema` prints the keyed case document's draft-07 schema; `--document-format complete`
prints the legacy schema.

A keyed entry is exactly one of `{"value": ...}` (exact), `{"constraint": ...}` (constrained), or
`{"inapplicable": "reason"}`. An absent key is unknown. The loader rejects a premise key the
selected profile does not declare; a case cannot embed a definition or silently redefine a premise.

## 8. Compare, sweep, and batch

```sh
morals compare library_shift.json library_shift_released.json --engine rossian
morals sweep contractualist_case.json --premise contractualist.unforced --values false,true
morals batch contractualist_case.json --engine contractualist
```

- `compare` evaluates both sides under the same profile and reports premise differences and
  per-engine statuses. A verdict comparison is reported only when both sides are determined;
  otherwise the status difference is the observation.
- `sweep` varies one exact integer, boolean, or enum premise and holds the rest of the assessed case
  constant. A status change counts as a transition. A list, mapping, or text premise is refused
  rather than given an invented domain.
- `batch` preserves each engine's status and groups cases by declared profile and action. It never
  pools unrelated actions, and it never counts an undetermined engine as `NEUTRAL`.

The selected-profile JSON forms are versioned. The CLI exits 1 when a batch has an error or an
undetermined case, but it still writes the full report.

## 9. Analyze sufficiency

Readiness means every premise the selected engine reads is exact. It does **not** mean the
available information is logically sufficient for a defensible verdict. The sufficiency report,
added in 0.7.0 and retained in 0.8.0, is separate. It takes an assessment document:

```json
{
  "format": "objective-morality-assessment",
  "version": "1",
  "label": "partial_kantian",
  "premises": {
    "kantian.maxim_fails_conception": {"value": false}
  }
}
```

Save that as `partial_kantian.json` and run:

```sh
morals analyze partial_kantian.json --engine kantian --reason
morals analyze partial_kantian.json --engine kantian --format json
```

The text report shows the finite domain actually examined, the scan result, the relevance of
remaining leaves, and any reason families. A finite claim is exact only for that declared domain.
See [Analyze a case]({{ '/guides/analyze/' | relative_url }}) for the walkthrough and
[Analysis semantics]({{ '/research/analysis-semantics/' | relative_url }}) for the vocabulary.

## 10. Replay an audit record

A historical complete-case record and a 0.8 keyed record are different families. Replay reads the
record's schema version and selects the matching path:

```sh
morals replay docs/assets/examples/report_audit_v0.5.0.json
morals replay docs/assets/examples/report_audit_v0.5.0.json --allow-semantic-match
```

The v0.5.0 record is a genuine historical record, not one synthesized from the current code. Its
premises are complete classic premises, and current replay re-evaluates them under the current
profile. The corrected engines read premises outside that classic set, so they are undetermined and
the recorded verdicts are not reproduced. Strict and semantic replay both fail; the record remains
replayable as history. To reproduce its original output, use the 0.5.0 release artifacts.

A version-4 keyed record stores the keyed case document, the selected profile, each engine's
determined or undetermined status and judgment status, and the revision identities. Replay re-evaluates the stored case
under the recorded canonical implementations and reports the recorded and re-evaluated statuses and
verdicts separately. A rule change never produces an exact match, even when the stable verdicts
happen to agree. A semantic match is reproducibility, not authentication of the record.

## 11. Run the Python walkthroughs

The examples below use the same keyed documents and canonical contracts as the CLI. Each is a
complete program.

### A selected-profile walkthrough

```python
{% include_relative assets/examples/getting_started.py %}
```

Run it:

```sh
python3 docs/assets/examples/getting_started.py
```

{% include generated/getting-started-output.md %}

The first report evaluates `trolley_incomplete` with Kantian, Ethics of Care, and Rawlsian: one
determined verdict and two undetermined engines. The second evaluates `rawlsian_out_of_scope` and
prints the inapplicable keys. Readiness is not logical sufficiency.

### Keyed comparison, sweep, and batch

```python
{% include_relative assets/examples/research_adapters.py %}
```

Run it:

```sh
python3 docs/assets/examples/research_adapters.py
```

{% include generated/research-adapters-output.md %}

All three adapters evaluate through `run_case` and keep each engine's determined verdict or
undetermined status. A batch groups only cases that share one declared profile and one action.

### Keyed audit replay

```python
{% include_relative assets/examples/audit_replay.py %}
```

Run it:

```sh
python3 docs/assets/examples/audit_replay.py
```

{% include generated/audit-replay-output.md %}

A fresh keyed record reproduces exactly. Editing one premise leaves the status comparison intact
but breaks the verdicts and the semantic match. Replay is reproducibility, not authentication.

### Historical names

Earlier 0.7 documentation used keys such as `universalized_result.self_collapse` and
`cooperative_outcome.societal_trust_change`, and commands such as
`morals run kantian.json --engine kantian --engine rawlsian`. Those names described the retired
classic premise set. The canonical contracts use the keys shown by `morals requirements`; the
examples above have been migrated to the keyed model.

## 12. Where to go next

- [The project reference]({{ '/reference/' | relative_url }}) for every engine, premise, status,
  report field, document family, and CLI command.
- [Premise contracts and assessments]({{ '/design/premise-contracts/' | relative_url }}) for the
  definition, assessment, and profile contract layer.
- [Use the command line]({{ '/guides/cli/' | relative_url }}) for all commands, formats, and exit
  codes.
- [Add a framework]({{ '/guides/add-a-framework/' | relative_url }}) for a typed custom engine.
- [Analyze a case]({{ '/guides/analyze/' | relative_url }}) for sufficiency reports, explicit
  domains, acquisition models, symbolic evidence (currently `UNSUPPORTED` for every canonical
  engine), and resource exhaustion.
