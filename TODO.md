# Objective Morality — TODO

The public roadmap, with the reasoning and the "what it would take" notes, is at
[docs/roadmap.md](docs/roadmap.md) and on the site at
<https://om.everydayapps.com/roadmap/>. This file is the short developer
checklist.

## Done

- [x] Typed `MoralContext` and nested dataclasses
- [x] Eight moral engines
- [x] JSON input and output
- [x] Nine-case CLI demo
- [x] Generated trolley, gallery, enum, value, and case data
- [x] Beginner guide with two browser-only worked cases
- [x] Comprehensive project reference
- [x] Curated public case selection; `suicide` stays out of public surfaces
- [x] MIT license; the prior Unlicense grant preserved in Git history
- [x] Packaging, tests, local lint/type checks, and CI tests
- [x] Authorization guardrail, audit record, and replay
- [x] One-shot CLI with case authoring (`new`) and comparison (`compare`)
- [x] Deterministic sensitivity analysis (`sweep`) with a versioned contract
- [x] Batch evaluation (`batch`) with a versioned contract
- [x] Release engineering: changelog, versioning policy, build/verify workflow, release procedure
- [x] First formal publication of 0.5.0: immutable GitHub Release, TestPyPI, and PyPI
- [x] Post-publication installation documentation in English, Chinese, and Spanish
- [x] 18 premise definitions, eight engine contracts, typed premise views, and profile composition
- [x] Assessment documents, `AssessedCase`, exact/constrained/inapplicable/absent premises, and provenance
- [x] Engine selection, per-runner instances, scoped consistency, determined/undetermined decisions
- [x] Profile-result documents and selected-profile compare/sweep/batch adapters
- [x] Version-2 audit records and strict/semantic replay, including the historical v0.5.0 fixture
- [x] 0.6 documentation, generated engine/premise inventories, executables, and localization updates
- [x] Dedicated 0.6 performance review; see `research/benchmarks/2026-12-07-performance-review.md`
- [x] 0.9 CLI usability: one `--case` resolver over the keyed catalog, retired bundled complete cases,
  judgment-first summaries, progressive detail, shared terminal presentation, structured errors,
  graceful broken pipes, and an explicit `--require-determined` batch gate

## 0.7 — sufficiency, relevance, and adaptive acquisition

- [x] Sufficiency analysis over partial premises, with a public typed API and versioned document
- [x] Relevance and explanation of why a premise matters
- [x] Adaptive premise acquisition under an explicit cost and uncertainty model
- [x] Keep the distinction between readiness and philosophical sufficiency explicit
- [x] `morals analyze`, lazy additive root exports, examples, localization, and measured budgets
- [x] Correlated-prior memory gate; deferred to 0.8 because both interpreter measurements exceeded
  the approved ceiling
- [x] 0.7.0 release preparation: version/changelog, release-runtime `analyze` and API smoke,
  distribution inspection, and fresh-install verification
- [x] Maintainer acceptance, tag, GitHub Release, TestPyPI/PyPI publication, and versioned-site
  promotion completed on 2026-12-09

## 0.8 — philosophical foundations (published 2026-12-10)

- [x] Canonical 28-engine registry: the corrected eight and twenty expansion traditions
- [x] Keyed `objective-morality-case` document as the primary input
- [x] `JudgmentStatus`, determined non-determinate outcomes, and partial-basis records
- [x] Execution-derived explanations for all 28 engines; 22 completion-checked partial hooks
- [x] `EvaluationReport` schema 2 with summary, standard, and verbose levels
- [x] Keyed comparison, sweep, batch, and audit documents at schema 4
- [x] Historical case reconstruction and the 0.8 source-grounded case library
- [x] Five labelled experimental research presets; symbolic requests honestly unsupported
- [x] 0.8.0 version transition, changelog, migration guidance, and release preparation
- [x] Maintainer acceptance, tag, GitHub Release, TestPyPI/PyPI publication, and versioned-site
  promotion completed on 2026-12-10
- [x] Published and tested the Homebrew formula against the immutable 0.8.0 artifact and its
  verified digest

## 0.8.1 — interactive case authoring (next)

- [ ] **Twenty Questions:** create and evaluate a case interactively over the existing premise
  contracts, enum choices, validation, partial judgments, and information-acquisition machinery
- [ ] Keep `morals new` documented as a noninteractive template generator and exporter
- [ ] Record focused implementation observations from the 0.8 release preparation before starting

## Later — philosophical and integration work

- [ ] Resolution or guidance engine
- [ ] Probabilistic uncertainty modeling (deterministic `sweep` does not complete this)
- [ ] Per-case citations
- [ ] Deeper readings of the twenty first-pass traditions

## Documentation and typing follow-up

- [x] Version the stable and development website documentation before the next substantial
  development cycle.
- [ ] Continue reducing unnecessary `Any` usage and improve typed internal document interfaces.

## Acceptance follow-up (not blockers for 0.6)

- [ ] Separate action text from the case label in assessment documents and human-readable output.
- [ ] Improve first-use discoverability and general usability beyond the current guides.
- [ ] Reduce selected-profile adapter overhead; the default complete path remains faster per
  point/case for high-volume selected sweeps and batches.
- [ ] Design more precise, explicitly versioned philosophical explanation contracts, without
  changing the established audit-record `quality` strings in place.

## Later — integration

- [ ] MCP server or tool definition
- [ ] Web playground
- [ ] Formal versioned JSON Schema for `AuditRecord` (the case schema is already versioned)
- [ ] Markdown export for a case report

_Do good work, not evil. Leave a positive impact upon society._
