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
| One-shot CLI | `morals` runs `demo`, `run`, `validate`, `new`, `compare`, `sweep`, `batch`, `schema`, `replay`, `engines`, and `cases`; no arguments prints help |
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
| Tests and CI | pytest, generated-doc checks, and Python 3.9/3.12/3.13 |
| Release engineering | A changelog, a pre-1.0 versioning policy, a build-and-verify workflow, and a maintainer release procedure; publication is pending approval |
| Guardrail and replay | Authorization policy, audit records, engine revision, and `scripts.replay_audit` |
| Comprehensive reference | Every class, field, enum, engine rule, JSON field, script, and limitation |
| Localized documentation | English, Simplified Chinese, and Spanish page mirrors with a shared language switcher |

## Next

These are the highest-value additions that are not implemented yet. Each entry says what it would take and why it matters.

### A resolution or guidance engine

**What it would take:** a policy layer that combines the eight verdicts into a recommendation, with explicit weights, a disagreement rule, and a sensitivity report.

**Why it matters:** the current runner reports disagreement but does not decide. A provider still has to write that policy.

### More traditions

**What it would take:** Divine Command Theory, Existentialist ethics, and Buddhist ethics, each with a verdict type, a rule, tests, and documentation.

**Why it matters:** more independent traditions make convergence and divergence more informative.

### A PyPI release

**Status:** the release workflow, versioning policy, changelog, and Trusted Publishing configuration are in place, including a separately dispatched workflow that publishes an existing verified GitHub Release. The first publication awaits maintainer approval; the package is not yet available on PyPI and its name is not reserved.

**Why it matters:** once published and verified, `pip install objective-morality` would be a lower-friction path than cloning the repository.

### An MCP server or tool definition

**What it would take:** a small MCP server that exposes `run_engines` and `replay_audit` as tools, plus a tool schema and an example agent configuration.

**Why it matters:** an agent framework can call the engine without a custom integration.

### A web playground

**What it would take:** a static or server-backed page that edits a `MoralContext`, runs the engine, and shows the verdicts and JSON.

**Why it matters:** a student can experiment without a local Python install.

### Probabilistic uncertainty modeling

**What it would take:** a model that assigns probabilities or confidence intervals to premises and report how those propagate to verdicts, rather than the deterministic, tested-values-only sweep that `morals sweep` already provides.

**Why it matters:** it turns "the model says X across these tested values" into "the model says X with this confidence." The deterministic sensitivity analysis does not complete this research objective: it reports observed behavior under controlled premises, with no probability claim.

### Per-case citations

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
