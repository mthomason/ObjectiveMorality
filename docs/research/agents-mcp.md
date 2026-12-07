---
layout: landing
title: Agents and MCP
description: "How an agent could use Objective Morality without knowing its implementation, and which responsibilities must stay separate."
permalink: /research/agents-mcp/
untranslated: true
---

# Agents and MCP

An AI provider that calls Objective Morality should not have to know that the Rawlsian engine
reads one integer or that the Care engine reads keywords in `action_description`. This page
sketches the interaction the [premise-sufficiency](/research/premise-sufficiency/) analysis makes
possible, and the responsibilities that must stay separate. It is a research sketch, not a
production design or an MCP implementation.

## The workflow

1. **Select traditions.** The caller names the engines it wants (for example, Kantian, Rawlsian,
   and Contractualist).
2. **Identify available premises.** The system reports which of those engines' premise leaves the
   caller has already supplied.
3. **Determine what is already settled.** Using the sufficiency rules, it reports which verdicts
   the current partial premises already determine, and which remain open.
4. **Request only what is needed.** It asks for an additional premise only where a leaf can still
   change a verdict. Choosing the *best* next question is an expected-information problem that
   needs probabilities; the current research only gives a minimax depth.
5. **Continue until determined or exhausted.** Evaluation stops when every selected verdict is
   determined, or when the available evidence is exhausted; the latter is reported as unresolved,
   not guessed.
6. **Report.** It returns the verdicts, the premises each relied on, the unresolved questions,
   and any disagreement among the selected traditions.

The premise-sufficiency probe shows the shape: from no premises, the Rawlsian verdict needs one
assessment, while the Kantian and Contractualist verdicts need at most two. A caller that supplies
`self_collapse=True` needs no further Kantian assessment.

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
- `MoralEngineRunner` evaluates all eight engines by default. Its constructor accepts a custom
  engine dictionary; the consistency checks read several default engine names, so at the time of
  this analysis a strict subset raised `KeyError` (reproduced by the premise probe). Engine
  selection was a future implementation task; milestone 3 below resolves it.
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

## What it lacks

- **Engine selection in the runner.** Addressed in 0.6 milestone 3: the runner selects a profile,
  records skipped checks, and no longer reads an unselected engine's result.
- **Native assessment execution.** Partial premises can now be represented without defaults, but
  the runner still consumes `MoralContext`.
- **A sufficiency report.** The engine does not say "this verdict is determined by these
  premises" or "this verdict is underdetermined."
- **An agent-facing refusal path.** The contract layer distinguishes unknown from assessed, but the
  current runner has no execution path that consumes that distinction.

## A minimal research protocol

The following is a sketch, not an API:

- `requirements(engines) -> {engine: [leaf]}` — the declared premise leaves per engine.
- `sufficiency(engine, partial) -> {verdict?, determined: bool, relevant: [leaf]}` — what the
  partial premises already settle, and which leaves can still change the verdict.
- `next_question(engines, partial) -> leaf` — the highest-information unassessed leaf.
- `evaluate(engines, partial) -> {verdicts, used_premises, unresolved}` — evaluation that records
  which premises were assessed and which were defaulted.

The first item is now largely implemented by `compose_engine_contracts` and the engine contracts.
The sufficiency and evaluation items remain future work.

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
