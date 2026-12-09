---
layout: landing
title: "Analyze a case for sufficiency"
description: "Ask which verdicts a partial case determines, which premises can still change them, what a proof covers, and what a budget exhaustion means."
permalink: /guides/analyze/
---

# Analyze a case for sufficiency

`morals analyze` and `analyze_sufficiency` answer a narrower question than a
complete-case verdict:

> Given what is known, which verdicts are determined over this declared domain,
> which premises can still change them, and what evidence supports each claim?

The report keeps finite evidence, symbolic evidence, reason families,
acquisition results, profile determination, and budget exhaustion separate. It
does not average the eight verdicts, rank the traditions, or produce one moral
answer. Unsupported, incomplete, unknown, and failed results are not verdicts.

For the vocabulary, read
[Analysis semantics]({{ '/research/analysis-semantics/' | relative_url }}).
For a first complete case, start with
[Get started]({{ '/guides/getting-started/' | relative_url }}).

## Quick start

```sh
morals analyze --case trolley_switch
morals analyze partial.json --engine kantian,rawlsian --reason
morals analyze partial.json --domain domain.json --reason
morals analyze partial.json --preset research --reason
morals analyze partial.json --engine rawlsian --prior prior.json --costs costs.json
morals analyze partial.json --engine rawlsian --require-determined -f json
```

`INPUT` is a complete case or an assessment document, a JSON file, or `-` for
standard input. `--case NAME` selects a bundled public case. `--engine` is
repeatable or comma-separated and defaults to the canonical eight.

The default output is deterministic text. `-f json` writes the full versioned
sufficiency document; `-f markdown` writes a conclusion summary table and the
same evidence as Markdown sections. `-o FILE` writes to a file and protects the input and packaged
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
  when the examination is complete. Requested through the Python API in 0.7.0;
  the CLI has no permissive option.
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

A short fragment of the actual text output (illustrative; the generated example
output is authoritative):

```text
Moral sufficiency analysis: partial_kantian
Engine version: 0.7.0; revision: <sha256>
Analysis revision: <sha256>
Termination: none

Conclusion
  Kantian: unconditionally determined IMPERMISSIBLE (BAD) over the declared finite domain.
    Finite evidence: exhaustive scan; 2 completions; no evaluation failures.
    Relevance: every remaining leaf is proven irrelevant ... Additional information: none ...
  Strict determination: met for every selected engine. This is per-engine determination ...

Engine: Kantian (kantian)

  Finite determination
    Status: supported (finite domain constructed; this is not a claim that a moral verdict is supported)
    Determination: unconditional
    Completions: 2
    Witnessed verdicts (lower bound): IMPERMISSIBLE
    Claim strength: exhaustive_declared_domain

  Verdict
    Determined verdict: IMPERMISSIBLE (BAD) — Fails the categorical imperative test

  Acquisition and expected cost
    Search outcome: determined (the acquisition search result, not a moral-verdict determination)

Budget
  Caps: max_completions=4000000, ...
  Usage: candidates=4, completions=14, ...
  Budget counts are operation counts, not time or memory guarantees.
```

## Run the command-line report

This program drives the real CLI from a temporary directory. It reads the
human-readable text report, the versioned JSON document, a symbolic-only
strict determination, and a soft budget exhaustion. The finite status stays
`unsupported` in the symbolic case; the proof is separate evidence.

```python
{% include_relative assets/examples/cli_analyze.py %}
```

```sh
python3 cli_analyze.py
```

{% include generated/cli-analyze-output.md %}

## Read a partial assessment from Python

This program analyzes a partial Kantian assessment and prints the finite scan
and relevance evidence. The finite claim is exact only for the declared domain.

```python
{% include_relative assets/examples/analysis_partial.py %}
```

```sh
python3 analysis_partial.py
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
python3 analysis_reasons.py
```

{% include generated/analysis-reasons-output.md %}

## Permissive sets from Python

Permissive-set computation is a Python API capability in 0.7.0; the CLI does not expose a
`--permissive` option. The result records which values of one leaf can be removed while preserving
the target verdict over the finite declared domain. Maximality is claimed only when the examination
completed.

```python
{% include_relative assets/examples/analysis_permissive.py %}
```

```sh
python3 analysis_permissive.py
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
python3 analysis_acquisition.py
```

{% include generated/analysis-acquisition-output.md %}

## Finite domains and research presets

The analysis never invents a bound for an infinite leaf. Supply an exact
assessment, a constrained finite value set, an explicit domain document, or a
clearly labelled research preset.

A domain document is a versioned JSON document:

```json
{
  "format": "objective-morality-domain",
  "version": "1",
  "values": {
    "cooperative_outcome.societal_trust_change": [-3, -2, -1, 0, 1, 2, 3]
  },
  "note": "reviewed explicit finite declaration"
}
```

Values are converted through each selected engine's real premise binding. A
declared leaf that no selected engine binds is an error. `--preset research`
selects the accepted research slices explicitly; it is never selected
implicitly and is labelled `EXPERIMENTAL_PRESET` in the document.

## Symbolic proofs

The audited symbolic path is narrow. It proves a target over the effective
fragment and finite leaves shown in the proof. It is separate from the finite
scan: an unsupported finite analysis stays unsupported even when a separate
symbolic proof succeeds. An unsupported fragment is recorded as unsupported,
never promoted to a verdict.

```python
{% include_relative assets/examples/analysis_symbolic.py %}
```

```sh
python3 analysis_symbolic.py
```

{% include generated/analysis-symbolic-output.md %}

## Selected profiles

A profile examines a common finite domain and reports a vector of per-engine
verdicts for a jointly successful completion. Two jointly successful vectors
are non-determination, not a tie to be averaged.

```python
{% include_relative assets/examples/analysis_profile.py %}
```

```sh
python3 analysis_profile.py
```

{% include generated/analysis-profile-output.md %}

## Budgets and exhaustion

One analysis call shares one cumulative ledger across construction, scans,
relevance, reasons, permissive sets, acquisition, symbolic proofs, and profile
determination. `--budget NAME=VALUE` overrides a pool for that call.

```sh
morals analyze partial.json --engine rawlsian --budget completions=500000
morals analyze partial.json --engine rawlsian --budget evaluations=0
```

A soft exhaustion returns an honest partial report and exits 0. A hard
exhaustion writes the preserved partial report and exits 1. A skipped
acquisition preflight charges nothing and does not terminate the ledger; the
document records the required and remaining state counts and states that the
bound is conservative, not a proof that acquisition is impossible.

## Strict determination

`--require-determined` exits 1 unless every selected engine is unconditionally
determined. A finite exhaustive scan with one verdict and no failures satisfies
it. So does a complete symbolic proof that establishes one target over the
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
Markdown conclusion states whether strict determination is met, and the JSON
document records it under `strict_determination`. This flag is about per-engine
unconditional determination; it is not the same as the existing
selected-profile readiness flag, and it is not a consensus claim.

## Exit codes and errors

| Code | Meaning |
| --- | --- |
| 0 | A valid analysis. Unsupported, conditional, incomplete, unknown, or counterexample results are valid outcomes. A soft budget stop also exits 0. |
| 1 | Invalid case or input document, unknown engine or case, malformed domain/prior/cost file, write failure, hard budget stop, or unmet `--require-determined`. |
| 2 | Usage error: conflicting inputs, `--domain` with `--preset`, prior/cost mismatch or multi-engine use, empty engine token, multi-engine foil, or an invalid budget override. |

With `-f json`, runtime errors go to standard error as `{"error": "..."}`.
The full JSON document is the versioned sufficiency family:
`"document": "sufficiency"`, `"schema_version": "1"`.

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
