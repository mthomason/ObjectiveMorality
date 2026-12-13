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
| Keyed-premise case documents | Exact values, constraints, inapplicability reasons, and absent-as-unknown premises |
| Legacy complete-case model | Typed `MoralContext` and nested dataclasses, retained for compatibility and historical records |
| Twenty-eight canonical engines | One implementation per tradition, from Kantian and Utilitarian through Epicurean, with a generated identity inventory |
| JSON round-trip | Save a case, reload it, and reproduce the comparison |
| One-shot CLI | `morals` runs `demo`, `run`, `analyze`, `validate`, `new`, `compare`, `sweep`, `batch`, `schema`, `replay`, `engines`, and `cases`; no arguments prints a quick start, and `--help` prints the full reference |
| Case authoring | `morals new` writes a valid, editable template or exports the bundled keyed case that `run --case` evaluates, with overwrite protection |
| Comparative analysis | `morals compare` reports premise differences, side-by-side verdicts, verdict and core-value changes, consistency notes, and reproduction data |
| Sensitivity analysis | `morals sweep` varies one scalar premise across a range or discrete values and reports verdict transitions, stable runs, and the tested-values-only scope |
| Batch evaluation | `morals batch` evaluates a collection of cases, prints one line per case, and reports non-pooled distributions and judgment statuses without declaring a winner |
| Versioned contracts | A JSON Schema for inputs and a versioned JSON result document, reusable outside the CLI |
| Packaged bundled cases | The 36 keyed case documents (35 public plus the nonpublic regression reconstruction) ship in the wheel; `morals run --case NAME` works without a checkout |
| Generated data | Trolley table, gallery data, enum/value/case inventories, and example output |
| Beginner guide | Two worked cases, a keyed case document, and the command-line path |
| Light/dark documentation site | Readable code and prose in both themes |
| Curated case gallery | Public comparisons with inspectable premises; `suicide` stays out of public surfaces |
| Packaging | PyPI and Homebrew installation, `pip install -e .`, a `morals` console script, and `dev` and `interactive` extras |
| Tests and CI | pytest, generated-doc checks, the optional interactive extra, and Python 3.11–3.15, with experimental 3.16 |
| Release engineering | A changelog, a pre-1.0 versioning policy, a build-and-verify workflow, and a maintainer release procedure |
| Release status | Objective Morality 0.9.1 was published on 2026-12-11 as an immutable [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.9.1), on TestPyPI, and on PyPI, with a verified Homebrew formula in `mthomason/tap` that includes the interactive extra. The 0.9.0, 0.8.1, 0.8.0, 0.7.0, and 0.6.0 releases remain available, and the immutable 0.5.0 release retains its historical Python 3.9 compatibility. Objective Morality 0.10.0 and `objective-morality-mcp` 0.1.0 are prepared for release but are not yet published |
| Guardrail and replay | Authorization policy, audit records, engine revision, and strict/semantic replay |
| Interactive authoring | Twenty Questions: typed questions generated from the premise contracts, adaptive re-evaluation, review and revision, canonical case save/resume, and a dependency-free numbered fallback |
| Premise contracts and typed views | 175 distinct premise definitions across 176 bindings in 28 engine contracts, typed engine premise views, and profile composition |
| Keyed case documents and reports | `objective-morality-case` version 1, the bundled keyed document gallery, the `evaluation-report` text/Markdown/JSON document, and keyed comparison/sweep/batch adapters |
| Keyed audit records | Version-4 records that store the keyed case, selected profile, statuses, and explanation identity, and re-evaluate rather than only replay |
| Corrected eight engines | Kantian, Utilitarian, Aristotelian, Contractualist, Rossian, Nietzschean, Ethics of Care, and Rawlsian now implement the 0.8 research readings |
| Assessments and profile results | Assessment documents with exact, constrained, inapplicable, and absent premises; determined and undetermined decisions; readiness distinct from sufficiency |
| Engine selection | Stable engine IDs, per-runner instances, selected profiles, scoped consistency checks, and `--engine` on `run`, `validate`, `compare`, `sweep`, and `batch` |
| Selected research adapters | Version-2 comparison, sweep, and batch documents with contract identities, per-side or sweep consistency scope, selected-engine distributions, and single-engine agreement applicability |
| Audit profile and replay | Version-2 selected-profile audit records, strict versus semantic replay, implementation-availability checks, and `--allow-semantic-match` |
| Sufficiency analysis | Typed `analyze_sufficiency` API and `morals analyze` CLI over an explicit finite domain or audited symbolic fragment; separate finite, relevance, reason, acquisition, symbolic, and profile evidence |
| Versioned sufficiency document | `"document": "sufficiency"`, schema `"2"`, exact rational fields, explicit claim-strength scope, and honest soft/hard termination records |
| Relevance and explanations | Established constraints versus hypothetical compatible completions; foil and permissive sets; axis-parallel relevance with witness pairs and failure scope |
| Adaptive acquisition | Model-free minimax plus explicit-prior expected cost, with probability-one-under-model kept distinct from unconditional determination |
| Symbolic proof machinery | An audited fragment executor with replay-verified proof documents and explicit unsupported, incomplete, and counterexample results. After the 0.8 corrections no canonical engine has an audited fragment, so every symbolic request returns `UNSUPPORTED`; general symbolic analysis is not available |
| Selected-profile determination | Common finite domain, jointly successful vectors, completion status, and explicit no-consensus scope |
| Shared-ledger benchmarks | Measured end-to-end analysis workloads, cumulative resource defaults, cold-import/document-build measurements, and a correlated-prior release decision |
| Comprehensive reference | Every class, field, enum, engine rule, JSON field, script, and limitation |
| Localized documentation | English, Simplified Chinese, and Spanish mirrors of the core user journey with a shared language switcher; detailed scholarly research pages remain English with translated summaries |

## Next

The 0.6.0 release implemented the premise, assessment, selection, adapter, and replay layer. The
0.7.0 release, published on 2026-12-09, implemented the sufficiency product surface. The 0.8.0
release, published on 2026-12-10, completes the canonical philosophical foundation. The 0.8.1
release, published on 2026-12-10, adds interactive case authoring. The 0.9.0 release, published on
2026-12-11, unifies case selection, separates computational determination from moral judgment, and
makes the default human output concise. The 0.9.1 release, published on 2026-12-11, is a
patch-level maintenance correction to validation diagnostics, write protection, and partial-basis
presentation. The 0.10.0 release preparation adds public guided-authoring helpers and a local,
read-only MCP server with Claude Code, OpenAI Codex, and VS Code integrations. No 0.10.0 tag,
package, Homebrew formula, or registry entry exists yet; web integration remains later work.

### 0.7 — sufficiency, relevance, and adaptive acquisition

Released in 0.7.0. Readiness in the 0.6 evaluation path still means the selected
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

0.8.0 was published on 2026-12-10.

### 0.8 — philosophical improvement (published)

#### Case and gallery follow-up

The 0.7 analysis work surfaced these case and gallery issues; they are deliberately
deferred rather than changed in the analysis release:

- The gallery is now a checked-in 0.7-era historical record from the retired eight-engine rules.
  It is not regenerated and is not a re-evaluation under 0.8. The current gallery is the bundled
  keyed-document set.
- The cook pair differs only in prose. Its 0.7 verdicts are historical, and a current keyed case
  would need explicit premises for each engine.
- The 0.8 promise exercise is encoded as duty lists plus ordinal degrees; relationships and impact
  remain independent lists, and epistemic and foreknowledge premises are still absent.
- The corrected Ethics of Care engine no longer parses keywords or accumulates floating-point
  relationship weights in list order. The unregistered `EthicsOfCareEngineBasic` retains the old
  label-only behavior for the published API.
- Keyed documents support per-premise citation metadata; citations are recorded, not verified.

#### A resolution or guidance engine

**What it would take:** a policy layer that combines the selected canonical verdicts into a recommendation, with explicit weights, a disagreement rule, and a sensitivity report.

**Why it matters:** the current runner reports disagreement but does not decide. A provider still has to write that policy.

#### Deeper readings of the first-pass traditions

**What it would take:** research revisions for the twenty first-pass engines comparable to the corrected eight, each with a verdict type, a documented rule, tests, and updated public limitations.

**Why it matters:** the canonical profile already spans twenty-eight traditions; deeper readings make convergence and divergence more informative without adding columns.

### 0.8.1 — Twenty Questions (published)

The 0.8.1 release was published on 2026-12-10. It adds **Twenty Questions**, an interactive
authoring flow over the existing premise contracts, enum choices, validation, partial judgments,
and finite acquisition machinery. The [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.8.1)
records the immutable artifacts, and the [changelog](https://github.com/mthomason/ObjectiveMorality/blob/main/CHANGELOG.md)
records the digests and workflow runs.

- `morals new --interactive` asks for an action, a case name, and one or more traditions, then
  generates typed questions from the selected engines' own premise contracts.
- Boolean, enum, integer, text, list, and mapping controls carry short explanations; skip,
  inapplicable, integer-range, and enum-set answers remain distinct.
- The selected engines are re-evaluated after every answer, so a determined engine drops out. The
  finite minimax analysis proposes a next premise for wholly finite contracts; a deterministic
  order covers the rest.
- Answers can be reviewed, revised, and skipped; an incomplete case can be evaluated and saved.
- The saved artifact is the canonical keyed case document. `--resume` continues it, and
  `--report` writes text, Markdown, or JSON.
- The enhanced experience is the optional `objective-morality[interactive]` extra; the engine and
  all existing one-shot commands remain dependency-free, and a numbered-menu fallback works without
  Questionary or a terminal.

The release is numbered 0.8.1 by maintainer decision even though the pre-1.0 convention would count
an additive feature as a MINOR release. That decision applies to this release only; the general
policy in [RELEASING.md](https://github.com/mthomason/ObjectiveMorality/blob/main/RELEASING.md) is
unchanged.

### 0.9.1 — Review Corrections (published)

The 0.9.1 release was published on 2026-12-11. It is a patch-level maintenance correction:
assessment validation reports every independent defect, writes fail closed when file identity
cannot be established, and concise summaries label authoritative partial-basis judgments. No
philosophical rule, premise definition, canonical verdict, case selection, or document schema
changed. The [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.9.1)
records the immutable artifacts.

- Assessment diagnostics merge schema and constraint errors; an unconstructible range is no longer
  hidden behind an unrelated error.
- Noninteractive and interactive writes refuse when path identity is unknown, including circular
  symbolic links, hard links, and packaged-case aliases.
- Default text and Markdown summaries annotate `[partial basis]` once, using the authoritative
  `partial_basis` field.

### 0.9.0 — The Human Condition (published)

The 0.9.0 release was published on 2026-12-11. It makes `--case` the single bundled-case selector,
retires the legacy complete-case inventory from the wheel while preserving archived input and
replay, separates computational determination from philosophical judgment, and makes the default
human output concise and width-aware. The [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.9.0)
records the immutable artifacts.

- `run`, `analyze`, `validate`, `new`, `compare`, `sweep`, and `batch` share the public keyed case
  catalog; `--document-case` remains a deprecated alias.
- Summary-by-default output (`--detail summary|standard|verbose`) and a `demo` that compares the
  switch and footbridge cases side by side.
- `analyze` distinguishes computational determination from a determinate moral judgment, and
  `--require-determined` is consistent across `run`, `analyze`, and `batch`.
- `analyze --reason` and `--foil` show their principal results in the default summary, and
  `requirements --engine` lists the selected engine's premise keys and types.
- The sufficiency document is schema `"2"`; `satisfied` is the philosophical gate and
  `computational_satisfied` preserves the earlier computational meaning.

### Release preparation — local agent integration

#### A local MCP server and agent skills

**Prepared for release in 0.10.0; not yet published.** The separately versioned
`objective-morality-mcp` package in `integrations/mcp/` exposes four read-only stdio tools:
`om_catalog`, `om_evaluate`, `om_compare`, and `om_next_question`. It reuses the public runner and
evaluation report, never averages verdicts, and needs no account, API key, telemetry, or listening
port. Claude Code, OpenAI Codex, and VS Code manifests and the shared `demo`, `interview`, and
`what-if` skills are generated from one launch specification. See the
[agent guide]({{ '/agents/' | relative_url }}).

Publication is pending the core 0.10.0 release. The server wheel and MCP Registry metadata are
prepared for a separate `mcp-v0.1.0` release; PyPI, the registry entry, and the Homebrew formula are
not yet published.

### Later — web integration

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

- **Empirical convergence study.** `morals batch` now provides the measurement tool: it reports status-aware agreement counts over a curated set without pooling unrelated cases. The research question — how often the twenty-eight models agree by domain and premise type, and what that means — remains open.
- **Expert calibration.** Ask philosophers or ethics instructors to score a sample and compare the engine's labels with the panel.
- **Cross-cultural validation.** Test whether the premises and verdict vocabularies travel across traditions and languages.
- **Explainability reports.** Produce a human-readable account of which premises and rule branches drove each verdict.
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
