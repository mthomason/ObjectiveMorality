---
layout: landing
title: "Roadmap"
description: "What Objective Morality has shipped, what could come next, and what the project will not do."
permalink: /roadmap/
---

# Roadmap

Objective Morality has two goals: make convergence and disagreement between ethical traditions testable, and give an AI provider a deterministic check with an audit trail. This page describes the **post-overhaul** status. It records what has shipped, what could come next, and what the project deliberately will not do. It names capabilities, not release dates or version numbers.

The developer checklist lives in [TODO.md](https://github.com/mthomason/ObjectiveMorality/blob/main/TODO.md). This page is the public version.

## Done

| Capability | What it gives you |
| --- | --- |
| Typed `MoralContext` and nested dataclasses | Explicit, validated premises instead of loose dictionaries |
| Eight engines | Kantian, Utilitarian, Aristotelian, Contractualist, Rossian, Nietzschean, Ethics of Care, Rawlsian |
| JSON round-trip | Save a case, reload it, and reproduce the comparison |
| One-shot CLI | `morals` runs `demo`, `run`, `analyze`, `validate`, `new`, `compare`, `sweep`, `batch`, `schema`, `replay`, `engines`, and `cases`; no arguments prints help |
| Case authoring | `morals new` writes a valid, editable template or exports a bundled case, with overwrite protection |
| Comparative analysis | `morals compare` reports premise differences, side-by-side verdicts, verdict and core-value changes, consistency notes, and reproduction data |
| Sensitivity analysis | `morals sweep` varies one scalar premise across a range or discrete values and reports verdict transitions, stable runs, and the tested-values-only scope |
| Batch evaluation | `morals batch` evaluates a collection of cases and reports verdict and core distributions, unanimity counts, and core groupings without declaring a winner |
| Versioned contracts | A JSON Schema for inputs and a versioned JSON result document, reusable outside the CLI |
| Packaged bundled cases | The 15 case files ship in the wheel; `morals run --case NAME` works without a checkout |
| Generated data | Trolley table, gallery data, enum/value/case inventories, and example output |
| Beginner guide | Two browser-only worked cases, then the typed Python path |
| Light/dark documentation site | Readable code and prose in both themes |
| Curated case gallery | Public comparisons with inspectable premises; `suicide` stays out of public surfaces |
| Packaging | `pip install -e .`, a `morals` console script, and a `dev` extra |
| Tests and CI | pytest, generated-doc checks, and Python 3.11–3.15, with experimental 3.16 |
| Release engineering | A changelog, a pre-1.0 versioning policy, a build-and-verify workflow, and a maintainer release procedure |
| Release status | Objective Morality 0.7.0 is the version documented here; 0.6.0 was the previous published release. Check the release page for current publication status. The immutable 0.5.0 [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.5.0) remains available with verified provenance and identical TestPyPI/PyPI digests |
| Guardrail and replay | Authorization policy, audit records, engine revision, and strict/semantic replay |
| Premise contracts and typed views | 18 versioned premise definitions, eight engine contracts, typed engine premise views, and profile composition |
| Assessments and profile results | Assessment documents with exact, constrained, inapplicable, and absent premises; determined and undetermined decisions; readiness distinct from sufficiency |
| Engine selection | Stable engine IDs, per-runner instances, selected profiles, scoped consistency checks, and `--engine` on `run`, `validate`, `compare`, `sweep`, and `batch` |
| Selected research adapters | Version-2 comparison, sweep, and batch documents with contract identities, per-side or sweep consistency scope, selected-engine distributions, and single-engine agreement applicability |
| Audit profile and replay | Version-2 selected-profile audit records, strict versus semantic replay, implementation-availability checks, and `--allow-semantic-match` |
| Sufficiency analysis | Typed `analyze_sufficiency` API and `morals analyze` CLI over an explicit finite domain or audited symbolic fragment; separate finite, relevance, reason, acquisition, symbolic, and profile evidence |
| Versioned sufficiency document | `"document": "sufficiency"`, schema `"1"`, exact rational fields, explicit claim-strength scope, and honest soft/hard termination records |
| Relevance and explanations | Established constraints versus hypothetical compatible completions; foil and permissive sets; axis-parallel relevance with witness pairs and failure scope |
| Adaptive acquisition | Model-free minimax plus explicit-prior expected cost, with probability-one-under-model kept distinct from unconditional determination |
| Symbolic threshold proofs | Audited Rawlsian and Contractualist fragments with replay-verified proofs, counterexamples, and unsupported/incomplete results |
| Selected-profile determination | Common finite domain, jointly successful vectors, completion status, and explicit no-consensus scope |
| Shared-ledger benchmarks | Measured end-to-end analysis workloads, cumulative resource defaults, cold-import/document-build measurements, and a correlated-prior release decision |
| Comprehensive reference | Every class, field, enum, engine rule, JSON field, script, and limitation |
| Localized documentation | English, Simplified Chinese, and Spanish page mirrors with a shared language switcher |

## Next

The 0.6.0 release implements the premise, assessment, selection, adapter,
and replay layer. The 0.7.0 release preparation implements the sufficiency product surface. The
remaining work is split deliberately: 0.8 philosophical improvement and later integration.

### 0.7 — sufficiency, relevance, and adaptive acquisition

Implemented in the 0.7.0 release preparation. Readiness in the 0.6 evaluation path still means the selected
engines' required premises are exact; the new `analyze` path adds a separate sufficiency report.
Read the [analysis semantics]({{ '/research/analysis-semantics/' | relative_url }}) for the
vocabulary and the [guided walkthrough]({{ '/guides/analyze/' | relative_url }}) for runnable
examples.

- **Sufficiency analysis.** Report which verdicts a partial premise set determines over a declared
  finite domain or audited symbolic fragment, which leaves can still change them, and which
  evidence is incomplete or unsupported.
- **Relevance and explanation.** Report witness pairs, proven irrelevance, established constraints,
  hypothetical completions, foil-excluding cubes, and permissive sets without merging them.
- **Adaptive acquisition.** Report model-free minimax depth and explicit-prior expected cost.
  Probability one under a model is not unconditional determination over admissible completions.
- **Selected-profile determination.** Report a jointly successful vector, or an honest
  non-determination or unknown result, never a consensus score or aggregate verdict.
- **Public product surface.** The typed Python API, `morals analyze`, the versioned sufficiency
  document, runnable examples, measured resource defaults, and localized documentation.

The 0.6.0 release was the previous published release; check the release page for the current status of
0.7.0. The release engagement is separate from this documentation and implementation work.

### 0.8 — philosophical improvement

#### Case and gallery follow-up

The 0.7 analysis work surfaced these case and gallery issues; they are deliberately
deferred rather than changed in the analysis release:

- Gallery links point at mutable `main` case files; the gallery records no provenance, core, or
  readiness.
- Static gallery prose can drift from the generated case data.
- The cook pair differs only in prose, and the trolley pair is not a controlled one-premise
  comparison.
- The Ethics of Care keyword heuristic and its floating-point/order truncation remain known
  limitations.
- The promise release is encoded as a duty conclusion; relationships and impact are independent
  lists; epistemic and foreknowledge premises are absent.
- Per-case citations remain deferred.

#### A resolution or guidance engine

**What it would take:** a policy layer that combines the eight verdicts into a recommendation, with explicit weights, a disagreement rule, and a sensitivity report.

**Why it matters:** the current runner reports disagreement but does not decide. A provider still has to write that policy.

- **More traditions**

**What it would take:** Divine Command Theory, Existentialist ethics, and Buddhist ethics, each with a verdict type, a rule, tests, and documentation.

**Why it matters:** more independent traditions make convergence and divergence more informative.

### Later — agent and web integration

#### An MCP server or tool definition

**What it would take:** a small MCP server that exposes `run_engines` and `replay_audit` as tools, plus a tool schema and an example agent configuration.

**Why it matters:** an agent framework can call the engine without a custom integration.

#### A web playground

**What it would take:** a static or server-backed page that edits an assessment, runs selected engines, and shows the verdicts, profile result, and JSON.

**Why it matters:** a student can experiment without a local Python install.

### Research directions

#### Probabilistic uncertainty modeling

**What it would take:** a model that assigns probabilities or confidence intervals to premises and report how those propagate to verdicts, rather than the deterministic, tested-values-only sweep that `morals sweep` already provides.

**Why it matters:** it turns "the model says X across these tested values" into "the model says X with this confidence." The deterministic sensitivity analysis does not complete this research objective: it reports observed behavior under controlled premises, with no probability claim.

#### Per-case citations

**What it would take:** a citation field or companion file for each case, with the philosophical source and the author's rationale.

**Why it matters:** a student can trace a premise to a reading instead of treating the case as an oracle.

## Later / research

- **Empirical convergence study.** `morals batch` now provides the measurement tool: it reports agreement counts over a curated set. The research question — how often the eight models agree by domain and premise type, and what that means — remains open.
- **Expert calibration.** Ask philosophers or ethics instructors to score a sample and compare the engine's labels with the panel.
- **Cross-cultural validation.** Test whether the premises and verdict vocabularies travel across traditions and languages.
- **Explainability reports.** Produce a human-readable account of which fields drove each verdict, including the weights and thresholds.
- **A model card.** Document intended use, limitations, training data (none), and evaluation.
- **A benchmark suite.** A stable set of cases with expected verdicts, used to detect unintended changes.
- **Runtime enum localization.** The site and the student guide are translated into Simplified Chinese and Spanish; the engine's verdict labels remain English so saved cases, JSON, and audit records stay stable. Localizing runtime labels would need a versioned label catalog and tests that keep the public values unchanged.

## Non-goals

- **A moral oracle.** The engine does not discover a single correct answer.
- **Replacing human judgment.** The provider owns the policy; the reviewer owns the final judgment.
- **Hidden LLM calls.** The engine is deterministic and offline.
- **Training on user data.** The project does not collect or train on cases supplied by users.

## How to propose work

Open an issue at [github.com/mthomason/ObjectiveMorality/issues](https://github.com/mthomason/ObjectiveMorality/issues) with the problem, the case or integration it affects, and the smallest useful version. If you want to implement it, read [AGENTS.md](https://github.com/mthomason/ObjectiveMorality/blob/main/AGENTS.md) and [Contributing]({{ '/contributing/' | relative_url }}) first.
