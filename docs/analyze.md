---
layout: landing
title: "Analyze a case for sufficiency"
description: "Ask which verdicts a partial case determines, which premises can still change them, what a proof covers, and what a budget exhaustion means."
permalink: /guides/analyze/
---

# Analyze a case for sufficiency

`morals analyze` and `analyze_sufficiency` answer a narrower question than an
evaluation report:

> Given what is known, which verdicts are determined over this declared domain,
> which premises can still change them, and what evidence supports each claim?

The report keeps finite evidence, symbolic evidence, reason families,
acquisition results, profile determination, and budget exhaustion separate. It
does not average the selected engines' verdicts, rank the traditions, or produce
one moral answer. Unsupported, incomplete, unknown, and failed results are not
verdicts.

For the vocabulary, read
[Analysis semantics]({{ '/research/analysis-semantics/' | relative_url }}).
For a first case, start with
[Get started]({{ '/guides/getting-started/' | relative_url }}).

## Quick start

```sh
morals analyze --case trolley_incomplete --engine kantian --reason
morals analyze partial_kantian.json --engine kantian,rawlsian --reason
morals analyze partial_kantian.json --domain domain.json --reason
morals analyze --case contractualist_coerced_agreement --engine contractualist --domain domain.json --reason
morals analyze partial_kantian.json --engine rawlsian --prior prior.json --costs costs.json
morals analyze partial_kantian.json --engine rawlsian --require-determined -f json
```

`INPUT` is a complete case, a keyed case document, or an assessment document, as
a JSON file or `-` for standard input. `--case NAME` selects a bundled public
keyed case. `--document-case` remains a deprecated alias for `--case`.
`--engine` is repeatable or comma-separated and defaults to all 28 canonical
engines. Select an engine when you want a focused report: the default profile
spends the shared budget across every engine.

The default output is deterministic text at `--detail summary`: the conclusion,
finite scope, judgment status, strict-gate result, and completion state.
`--detail standard` adds the retained evidence sections; `--detail verbose` adds
the full revisions. `-f json` writes the full versioned sufficiency document;
`-f markdown` writes a conclusion summary table and the same evidence as
Markdown sections. `-o FILE` writes to a file and protects the input and packaged
cases from overwrite.

## Read the report

The text and Markdown reports begin with the same evidence-derived conclusion and then use these
sections:

- **Conclusion** — established verdicts, determination status, remaining uncertainty, the next
  known question, and the strict-determination result, before the detailed evidence.
- **Finite determination** — the declared finite domain, scan status,
  completions, evaluation failures, witnessed verdicts, upper bound, and claim
  strength. `supported` means the finite domain was constructed; it is not a
  claim that a moral verdict is supported. A finite claim is exact only over
  the domain shown.
- **Verdict and implemented-rule gloss** — the engine verdict, its
  `GOOD`/`BAD`/`NEUTRAL` core mapping, and the existing fixed
  `moral_quality()` text. The gloss describes the implemented rule, not a
  philosophical proof.
- **Relevance** — fixed and unresolved leaves, `RELEVANT`,
  `IRRELEVANT_PROVEN`, or `UNKNOWN`, and the witness pair or failure scope.
  Relevance is axis-parallel.
- **Reasons** — established constraints and compatible completions in separate
  families. A compatible completion is hypothetical; it is not something the
  assessment establishes.
- **Foil** — foil reachability, foil-excluding cubes, vacuous reasons, and the
  multi-valued caveat. Foil reasoning requires a complete point case.
- **Permissive sets** — finite declared domain only; maximality is claimed only
  when the examination is complete. Available through the Python API; the CLI
  has no permissive option.
- **Acquisition** — model-free minimax depth and questions, reported as a
  search outcome rather than a moral-verdict determination. Expected cost and
  information gain appear only under the named prior and cost model.
  Probability one under the model is kept distinct from unconditional
  determination over admissible completions.
- **Symbolic proof** — fragment, effective domain, status, claim strength,
  completeness, and a replay-verified target or counterexample. `UNSUPPORTED`,
  `INCOMPLETE`, and `UNKNOWN` are not verdicts.
- **Selected-profile determination** — the common finite domain, successful
  vector or vectors, evidence source, jointly successful witnesses, failure
  components, and completeness. It is not a consensus or aggregate verdict.
- **Budget** — cumulative operation counts, any termination pool, and whether
  the stop was soft or hard. Operation counts are not time or memory
  guarantees.

A short fragment of an actual text report (illustrative; the generated example
output is authoritative):

```text
Moral sufficiency analysis: partial_kantian
Engine version: 0.9.1
Termination: none

Conclusion
  Kantian: computationally determined IMPERMISSIBLE_PERFECT_DUTY (BAD) ...
    Finite evidence: exhaustive scan; 48 completions; no evaluation failures.
      The established outcome is a determinate moral judgment.
  Strict determination (--require-determined): met; every selected engine has a
    computationally unconditional outcome and every established outcome is a
    determinate moral judgment.

Engine: Kantian (kantian)

  Finite determination
    Status: supported (finite domain constructed; this is not a claim that a moral verdict is supported)
    Determination: unconditional
    Completions: 48
    Witnessed verdicts (lower bound): IMPERMISSIBLE_PERFECT_DUTY
    Claim strength: exhaustive_declared_domain

  Verdict
    Determined verdict: IMPERMISSIBLE_PERFECT_DUTY (BAD) — Forbidden by a perfect duty ...

Budget
  Caps: max_completions=4000000, ...
  Usage: candidates=..., completions=48, ...
  Budget counts are operation counts, not time or memory guarantees.
```

## Run the command-line report

This program drives the real CLI from a temporary directory. It reads the
human-readable text report, the versioned JSON document, a strict-determination
request, a refused symbolic proof, and a soft budget exhaustion. The first two
calls declare an explicit boolean domain and report unconditional determination.
The strict request succeeds on the finite evidence (exit 0) while separately
recording the symbolic proof as `unsupported`; after the 0.8 corrections a
symbolic request is not a proof. The budget call sets `evaluations=0` and
returns a soft, partial report.

```python
{% include_relative assets/examples/cli_analyze.py %}
```

```sh
python3 docs/assets/examples/cli_analyze.py
```

{% include generated/cli-analyze-output.md %}

## Read a partial assessment from Python

This program analyzes a partial Kantian assessment and prints the finite scan
and relevance evidence. The finite claim is exact only for the declared domain.

```python
{% include_relative assets/examples/analysis_partial.py %}
```

```sh
python3 docs/assets/examples/analysis_partial.py
```

{% include generated/analysis-partial-output.md %}

## Established reasons versus hypothetical completions

An established constraint reason uses the assessment's own value-sets. A
compatible completion chooses point values inside a multi-valued supplied
constraint and is labelled hypothetical. The two families are never merged.

```python
{% include_relative assets/examples/analysis_reasons.py %}
```

```sh
python3 docs/assets/examples/analysis_reasons.py
```

{% include generated/analysis-reasons-output.md %}

## Permissive sets from Python

Permissive-set computation is a Python API capability; the CLI does not expose a
`--permissive` option. The result records which values of one leaf can be removed while preserving
the target verdict over the finite declared domain. Maximality is claimed only when the examination
completed.

```python
{% include_relative assets/examples/analysis_permissive.py %}
```

```sh
python3 docs/assets/examples/analysis_permissive.py
```

{% include generated/analysis-permissive-output.md %}

## Acquisition with an explicit model

Minimax acquisition is prior-free. Expected cost requires an explicit `Prior`
and `CostModel`; there is no implicit uniform prior or unit cost. The result
keeps model probability and unconditional determination separate.

```python
{% include_relative assets/examples/analysis_acquisition.py %}
```

```sh
python3 docs/assets/examples/analysis_acquisition.py
```

{% include generated/analysis-acquisition-output.md %}

## Finite domains and research presets

The analysis never invents a bound for an infinite leaf. Supply an exact
assessment, a constrained finite value set, or an explicit domain document.

A domain document is a versioned JSON document:

```json
{
  "format": "objective-morality-domain",
  "version": "1",
  "values": {
    "rawlsian.least_advantaged_position": [0, 1, 2],
    "rawlsian.best_alternative_least_advantaged_position": [0, 1, 2]
  },
  "note": "reviewed explicit finite declaration"
}
```

Values are converted through each selected engine's real premise binding. A
declared leaf that no selected engine binds is an error.

`--preset research` explicitly selects a labelled `EXPERIMENTAL_PRESET` for one
of the five corrected contracts whose bindings are finite: Kantian (96 declared
completions), Aristotelian (240), Buddhist (576), Nietzschean (2916), and
Rawlsian (72; the three Boolean principle findings plus both primary-goods
indices declared as `{0, 1, 2}`, with larger integers remaining unsupported). A
preset follows the current contract binding order, reports its per-leaf and
total sizes, and is never selected automatically. No preset is registered for a contract with a text, list, or
mapping leaf; for those engines supply an explicit `--domain` document, or the
analysis reports `UNSUPPORTED`.

## Symbolic proofs

The audited symbolic path is deliberately narrow: it would prove a target over
the effective fragment and finite leaves shown in the proof, separately from the
finite scan. The fragment admits only ordering comparisons (`<`, `<=`, `>`,
`>=`) between one symbolic integer and an exact integer constant, finite
boolean and enum leaves, and returns. Equality, arithmetic, conversions,
formatting, truthiness, iteration, indexing, attribute access, and
symbolic-versus-symbolic comparison are refused.

After the 0.8 philosophical corrections, **no canonical engine has an audited
symbolic fragment**. Only four canonical contracts bind an unbounded integer,
and each fails the fragment: the corrected Rawlsian rule compares its two
primary-goods indices with each other and formats them with `str()`; the
Utilitarian rule compares its act utility with `max()` over a list leaf and
formats it; the Mohist rule tests `== 0`; the Capabilities rule tests
`persons_affected == 0`, iterates a capability mapping, and has no finite
contract domain for that mapping. Every other contract has no symbolic leaf.
A symbolic request is therefore recorded as `unsupported` with a reason and a
remedy. An unsupported fragment is never promoted to a verdict or a proof, and
an unsupported finite analysis stays unsupported. The manifest machinery is
retained for a future deliberate audit.

```python
{% include_relative assets/examples/analysis_symbolic.py %}
```

```sh
python3 docs/assets/examples/analysis_symbolic.py
```

{% include generated/analysis-symbolic-output.md %}

The example proves the absence of an audited canonical fragment. It does not prove
the target, and an unsupported request is never promoted to a verdict or a proof.
The Rawlsian finite scan can be `supported` while its symbolic request is
`unsupported`; the two evidence paths stay separate.

## Selected profiles

A profile examines a common finite domain and reports a vector of per-engine
verdicts for a jointly successful completion. Two jointly successful vectors
are non-determination, not a tie to be averaged.

```python
{% include_relative assets/examples/analysis_profile.py %}
```

```sh
python3 docs/assets/examples/analysis_profile.py
```

{% include generated/analysis-profile-output.md %}

## Budgets and exhaustion

One analysis call shares one cumulative ledger across construction, scans,
relevance, reasons, permissive sets, acquisition, symbolic evidence, and profile
determination. `--budget NAME=VALUE` overrides a pool for that call.

```sh
morals analyze partial.json --engine rawlsian --budget completions=500000
morals analyze partial.json --engine rawlsian --budget evaluations=0
```

The defaults for `scans` and `candidates` are 200, large enough for the
documented elementary research-preset foil analysis with headroom. A soft
exhaustion returns an honest partial report and exits 0. A hard exhaustion
writes the preserved partial report and exits 1. When a budget is exhausted, the
conclusion names the limiting pool and gives an actionable `--budget` example;
an incomplete search is never presented as a proven conclusion. A skipped
acquisition preflight charges nothing and does not terminate the ledger; the
document records the required and remaining state counts and states that the
bound is conservative, not a proof that acquisition is impossible.

## Strict determination

`--require-determined` exits 1 unless every selected engine is computationally
unconditionally determined **and** every established outcome is a determinate
moral judgment. A finite proof that an engine invariably returns `NOT_ASSESSED`
proves the computational outcome, not a determinate judgment: its status is
insufficient information and the strict gate is not met. A finite exhaustive
scan with one determinate verdict and no failures satisfies it. So does a complete symbolic proof that establishes one target over the
applicable assessment and requested finite declaration with no narrowing claim
constraint. A conditional scan, a failure, an unsupported engine, a
counterexample, an incomplete proof, a proof over a narrower claim, or a
complete proof that names a different target than the finite evidence does not
satisfy it. An exact assessment outside the declared finite domain or an empty
assessment/declaration intersection also does not satisfy it, even when a
symbolic proof is complete. A finite analysis that is unsupported only because
the applicable domain is unbounded may be certified by a qualifying symbolic
proof.

The document is still written when strict determination is unmet. The text and
Markdown conclusion states whether strict determination is met. Schema version 2
makes the machine contract explicit: `strict_determination.satisfied` is the
philosophical gate and matches `--require-determined`; it requires a determinate
moral judgment for every selected engine. `strict_determination.computational_satisfied`
records per-engine unconditional finite or symbolic determination and may be true
while `satisfied` is false, for example for an invariant `NOT_ASSESSED` outcome.
The record also includes `computationally_undetermined_engine_ids`,
`non_determinate_judgment_engine_ids`, and the two scopes. Neither field is a
selected-profile consensus or an aggregate verdict.

## Exit codes and errors

| Code | Meaning |
| --- | --- |
| 0 | A valid analysis. Unsupported, conditional, incomplete, unknown, or counterexample results are valid outcomes. A soft budget stop also exits 0. |
| 1 | Invalid case or input document, unknown engine or case, malformed domain/prior/cost file, write failure, hard budget stop, or unmet `--require-determined`. |
| 2 | Usage error: conflicting inputs, `--domain` with `--preset`, prior/cost mismatch or multi-engine use, empty engine token, multi-engine foil, or an invalid budget override. |

With `-f json`, runtime errors go to standard error as `{"error": "..."}`.
The full JSON document is the versioned sufficiency family:
`"document": "sufficiency"`, `"schema_version": "2"`.

## Scope

- Finite claims are exact only over the declared finite domain actually
  examined.
- Symbolic claims apply only to the audited fragment and effective domain
  shown.
- Unsupported, incomplete, unknown, and evaluation failures are not verdicts.
- Established reasons use supplied values; compatible completions are
  hypothetical.
- A selected profile is not a consensus, average, ranking, or aggregate moral
  verdict.
- Budgets count operations, not time or memory.
- No explanation text is generated by a model.
