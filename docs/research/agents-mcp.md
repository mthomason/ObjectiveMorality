---
layout: landing
title: Agents and MCP
description: "How an agent could use Objective Morality without knowing its implementation, and which responsibilities must stay separate."
permalink: /research/agents-mcp/
untranslated: true
---

# Agents and MCP

> **0.8 status note (2026-12-10).** This is a 0.7-era research sketch. The canonical 0.8 engines
> read namespaced, typed premises and no engine reads keywords from `action_description`; the
> workflow below still shows the division of responsibilities an agent integration needs.

An AI provider that calls Objective Morality should not have to know which premise leaves an
engine binds. This page sketches the interaction the
[premise-sufficiency](/research/premise-sufficiency/) analysis makes possible, and the
responsibilities that must stay separate. It is a research sketch, not a production design or an
MCP implementation.

## The workflow

1. **Select traditions.** The caller names the engines it wants (for example, Kantian, Rawlsian,
   and Contractualist).
2. **Identify available premises.** The system reports which of those engines' premise leaves the
   caller has already supplied.
3. **Determine what is already settled.** The 0.7.0 release provides the finite and symbolic
   sufficiency report; it reports which verdicts the current partial premises determine over the
   declared domain or audited fragment, and which remain open.
4. **Request only what is needed.** It asks for an additional premise only where a leaf can still
   change a verdict. `analyze_sufficiency` reports model-free minimax depth and, when the caller
   supplies an explicit prior and cost model, expected cost and information gain. No model is
   implicit.
5. **Continue until determined or exhausted.** Evaluation stops when every selected verdict is
   determined, or when the available evidence is exhausted; the latter is reported as unresolved,
   not guessed.
6. **Report.** It returns the verdicts, the premises each relied on, the unresolved questions,
   and any disagreement among the selected traditions.

The 0.7 premise-sufficiency probe showed the shape: from no premises, the Rawlsian verdict needed
one assessment, while the Kantian and Contractualist verdicts needed at most two. In the 0.8
contracts those leaves are namespaced and typed, but the division of labor is the same: the caller
supplies the premises an engine declares, and the engine reports what remains unresolved.

## Separate responsibilities

| Responsibility | Owner | What it must not do |
| --- | --- | --- |
| Premise acquisition | Caller / agent | Invent a moral assessment |
| Philosophical assessment | Caller or a human expert | Claim the engine verified the assessment |
| Deterministic evaluation | Objective Morality | Read fields the engine does not declare |
| Explanation | Objective Morality | Claim that computational sufficiency is philosophical sufficiency |
| Decision policy | Provider | Hide the disagreement or the missing premises |

This separation lets the engine stay what it is — a deterministic comparator — while an agent
supplies the facts and an expert owns the judgment.

## What the current API supports

- `MoralContext` carries explicit premises and validates their types.
- `MoralEngineRunner` evaluates the selected profile through `run_case`; the default profile is
  the 28-engine canonical profile. The 0.7-era eight-engine default and the strict-subset
  `KeyError` described below are historical; milestone 3 resolved the selection problem, and 0.8
  replaced the default profile.
- `build_result_document`, `compare_premises`, `build_sweep_document`, and
  `build_batch_document` (and the `morals sweep` and `morals batch` commands) provide reproducible
  outputs.
- The sufficiency analysis is research code in `docs/assets/examples/research_premises.py`, not a
  public API.

**Milestone 1 update (2026-12-07).** The contract and assessment foundation is now public:
`PREMISE_DEFINITIONS`, `EngineContract`, `compose_engine_contracts`, `AssessedCase`, `Assessment`,
and the versioned assessment document with generated schema and validation. The eight engines still
evaluate `MoralContext`; the runner does not yet execute a selected profile from an
`AssessedCase`.

**Milestone 3 update (2026-12-07).** The runner now has an immutable default registry, `select`,
`run_case`, and scoped consistency checks. A one-engine profile runs without the old `KeyError`;
checks whose engines or premises are unavailable are recorded as skipped with a reason. The
complete-case `run_engines` adapter uses the same evaluation core.

**0.6 completion update (2026-12-07).** Native assessment execution is implemented:
`run_case` consumes an `AssessedCase`, records determined and undetermined decisions, and exposes
the unresolved premise keys. The selected comparison, sweep, and batch adapters and the version-2
audit record are available.

**0.7.0 release update (2026-12-09).** The sufficiency report is now a public additive API and
CLI path. The historical statement above that sufficiency is only research code describes the
pre-0.7 state. `analyze_sufficiency` and `morals analyze` provide finite and audited-symbolic
sufficiency, relevance, reasons, permissive sets, acquisition, symbolic proofs, and selected-profile
determination over an explicit finite domain and explicit models. Those are analysis reports, not a
replacement for readiness or a consensus verdict.

## What it lacks

- **An MCP server or tool definition.** The Python and CLI surfaces are available; the protocol
  below is a research sketch, not a shipped API.
- **Global profile explanation and all-vector enumeration.** Selected-profile determination reports
  a jointly successful vector or an honest non-determination; it does not explain every vector or
  aggregate the engines.
- **Shared-premise acquisition and general symbolic execution.** These remain deferred work; the
  current acquisition is single-engine, and the symbolic path covers only audited fragments.

## A minimal research protocol

The following is a sketch, not an API:

- `requirements(engines) -> {engine: [leaf]}` — the declared premise leaves per engine.
- `sufficiency(engine, partial) -> {verdict?, determined: bool, relevant: [leaf]}` — what the
  partial premises already settle, and which leaves can still change the verdict.
- `next_question(engines, partial) -> leaf` — the highest-information unassessed leaf.
- `evaluate(engines, partial) -> {verdicts, used_premises, unresolved}` — evaluation that records
  which premises were assessed and which were defaulted.

The first item is implemented by `compose_engine_contracts` and the engine contracts. The
`evaluate` item is implemented by `run_case` with determined/undetermined decisions and unresolved
keys. The sufficiency and next-question items are implemented by `analyze_sufficiency` and
`morals analyze` for the explicit domain, model, and audited-fragment cases those surfaces cover.
An MCP wrapper remains a research sketch rather than a shipped API.

A future MCP tool could expose `requirements`, `sufficiency`, and `evaluate` as three tools, with
a schema that marks each premise as assessed, defaulted, or unknown. That is a production change
and is deliberately out of scope for this workstream.

## The hard rule

**The engine must not silently invent missing moral assessments.** If a premise is unknown, the
engine should say so, not substitute a default and report the resulting verdict as if the premise
had been assessed. This is a design constraint, not a formatting preference: it is the difference
between a comparator that reports its inputs and one that manufactures them.

## Open questions

- Should a partial-premise input be a new type, or a `MoralContext` with an explicit "assessed"
  set?
- Should sufficiency be a public, versioned contract per engine?
- How should the engine report a verdict that is determined but rests on a proxy premise?
- Can the agent workflow be built without changing the premise-driven architecture? The sketch
  above suggests yes, by adding a requirements/sufficiency layer rather than replacing the
  engines.
