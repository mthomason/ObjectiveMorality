---
layout: landing
title: "HERA, hera2, and causality — prior art"
description: "What the HERA toolchain demonstrates about moral planning, explanation, and causal agency, and how it relates to Objective Morality."
permalink: /research/prior-art/her/
untranslated: true
---

# HERA, hera2, and causality

HERA is a family of research prototypes, not one library. The Python repository
(`existenzquantor/ethics`) is the reference implementation; `hera2` is a Prolog
reimplementation of its principle layer; `causality` is a Prolog causal reasoner that hera2
imports. I read the code at the pinned commits and the IROS 2017 paper but did not install or
run any of the three, so runtime claims are limited to what the source makes evident.

Sources: HERA `4ab7ea9ac688d6880d6f45726aaa430f8792a8b4`; hera2
`93e486ad3812e5065c825c16ba2ae58156990c56`; causality
`6f81fd6d674097f372771e22b9b57ba30c56fcf3`; paper
`lindner-bentzen-nebel-iros2017.pdf`.

## Objectives and audience

The paper's goal is "theoretically well-founded and practically usable logic-based machine
ethics tools for implementation in robots," built for "hybrid ethical reasoning agents" that
know several moral views rather than one. The audience is robotics and machine-ethics
researchers; the robot IMMANUEL is the demonstration platform. **Established** (paper,
abstract and introduction). hera2 calls itself "work towards a Prolog reimplementation of
HERA"; causality is a standalone causal-query tool. **Established** (READMEs).

## Foundations

A HERA principle is a logical formula evaluated over a causal agency model (CAM): a boolean
DAG of actions, consequences, structural equations, intentions, utilities, and available
options. Causation is counterfactual and "inspired by" Halpern-Pearl actual causality,
restricted to acyclic boolean networks. **Established** (paper Sect. II;
`ethics/cam/semantics.py`).

Python contains nine plan-domain principles and fifteen active CAM principles, including
utilitarian, Pareto, double effect, do-no-harm, do-no-instrumental-harm, deontological
variants, and two Kantian readings. **Established** (`ethics/plans/principles.py`,
`ethics/cam/principles.py`). The paper defines three: utilitarianism, Pareto, and the
five-condition principle of double effect. **Established** (paper Sect. III). hera2 has seven
modules: deontology, utilitarianism, do-no-harm in two variants, do-no-instrumental-harm,
humanity, and double effect. **Established** (`hera2/principles/`). causality supplies but-for,
temporal, and contrastive causation plus reasons for actions, and no moral principles.
**Established** (`causality/core/causality.pl`).

## Representation and evaluation

| | HERA (Python) | hera2 | causality |
| --- | --- | --- | --- |
| Role | Planning, CAMs, principles, explanations | Prolog principle layer | Causal and reason queries |
| Input | YAML/JSON `Situation` or `CausalModel` | Prolog domain | Prolog domain |
| Output | Booleans, reason sets, plans | `true`/`false`, reason dictionary | Causes or reasons with witness programs |
| Principles | 9 plan, 15 CAM | 7 | None |
| Causation | Internal approximation or external Prolog | Imports causality | But-for, temporal, contrastive |
| Uncertainty | Paper only | None | None |
| License | MIT plus CUDD notice | None found | None found |

**Established** by inspection except the uncertainty and relationship rows discussed below.

**HERA (Python).** `Situation` reads actions with preconditions, conditional effects, and
intrinsic values, plus timed events, utilities, an `affects` map, initial state, goal, and
plan. `CausalModel` reads actions, background variables, consequences, mechanisms, utilities,
intentions, goals, and affects. **Established** (`ethics/plans/semantics.py`,
`ethics/cam/semantics.py`; `cases/plans/`, `cases/cam/`).

Plan evaluation simulates the sequence and events, then checks a principle formula.
Utilitarianism compares final utility with alternatives; Kantian humanity asks whether every
patient affected by an instrumental fact is also positively affected by a goal. CAM evaluation
interprets `Causes`, `Means`, `End`, intention, and utility comparisons. `Causes` is a but-for
check with an intervention plus a check that no sub-conjunction is a cause: a simplified
actual-causality test, not the full Halpern-Pearl account. **Established** (code). The paper's
limitation that CAMs "do not contain agents explicitly" is visible in the schema.
**Established** (paper conclusion; schema). A bounded breadth-first `Planner` searches action
sequences up to length ten; `MoralPlanner` rejects plans that fail a principle and can search
"creative alternatives." **Established** (`ethics/plans/planner.py`).

**hera2 (Prolog).** A domain declares `effect`, `init`, `goal`, `plan`, `affects`, and
`utility`; the CLI is `swipl hera.pl <domain> <principle> evaluate|explain`. Each module builds
a formula, derives `holds/1` facts for the plan, and checks satisfaction, importing causal
predicates from a sibling `causality` checkout. **Established** (`hera2/hera.pl`,
`principles/*.pl`). It has no general planner beyond a brute-force `generate_plan/3` used by
the utilitarian module, and no YAML/JSON interface. **Established** (code).
`principles/utils.pl`, named in the research brief, does not exist at this SHA; the modules
present are `deon`, `util`, `dnh`, `dnh2`, `dnih`, `humanity`, and `dde`.

**causality (Prolog).** Domains declare effects, initial state, goals, and optionally
`contrast(Action, Alternatives)`. The CLI answers "why does this fact hold?" and "why was this
action performed?" under `but_for`, `temporal_empty`, `temporal_nonempty`, and their reason
variants. Temporal causation captures a fact that would still occur but later under the
contrast; contrastive causation asks whether stealing the cake, rather than buying it, caused
the pain. **Established** (`causality/README.md`, `core/causality.pl`, `examples/`).

## Uncertainty, disagreement, causation, obligations

The paper's distinctive uncertainty proposal is the doxastic CAM: a probability distribution
over CAMs, Bayesian updating from praise or sanction observations, and "belief in
permissibility." **Established** (paper Sect. V). I found no implementation in the Python tree:
`epistemicAlternatives` and a `probability` helper are declared but unused, and there is no
doxastic class or update routine. **Established** for this revision (repository-wide search).
The capability is a paper proposal, not shipped functionality. **Preliminary** as a
characterisation, since it could exist in an unreleased branch.

Disagreement is handled by returning separate per-principle verdicts, not by aggregation; the
paper argues this lets a robot signal hesitation or model different personalities.
**Established** (paper; code returns per-principle results). Competing obligations are
conjoined within a principle (every double-effect condition must hold); there is no Rossian
weighing of prima facie duties and no cross-principle vote. **Established** (code).

Causation is the strongest technical contribution. The plan engine uses an internal
event-and-action counterfactual approximation unless the `CAUSALITY` environment variable
points at the Prolog tool, in which case it writes a temporary domain and shells out with
`temporal_empty`. **Established** (`ethics/plans/semantics.py`, `__caused`). The CAM engine
implements its own but-for check in Python. **Established** (`ethics/cam/semantics.py`).
Neither models probabilistic causation or causal learning.

## Explanation, validation, reproducibility

Explanations are computed from prime implicants and prime implicates of the principle formula,
using BDD model enumeration (pyeda) and minimal hitting sets, and returned as sufficient,
necessary, and INUS reasons. hera2 does the same style of hitting-set explanation in Prolog;
`verbalizer.py` renders a subset of formulae in English. **Established**
(`ethics/explanations.py`, `ethics/primes.py`, `hera2/explanation/`). This is more than a
verdict: it identifies which conditions were sufficient and which counterfactual changes would
flip the judgment. **Preliminary** as an assessment of explanatory quality.

Validation is illustrative. HERA ships 13 plan cases and 27 CAM cases plus tutorial scripts;
only `test/test_primes*.py` uses unittest assertions, while the plan, CAM, and explanation
tests mostly print results. No repository has CI. hera2 has four domains and no test suite;
causality has worked examples and manual `start` predicates. **Established** by inspection.
The paper's empirical human-robot claims are cited elsewhere and are not in this tree.
**Established**.

Reproducibility is weak. HERA's `setup.py` downloads CUDD 3.0.0 from SourceForge, compiles
native extensions, and installs `pyeda` and `PyYAML` without pins; the Dockerfile pins only
Ubuntu 18.04, and the cases are not in the installed package metadata. **Established**
(`setup.py`, `Dockerfile`). hera2 and causality require SWI-Prolog and a specific sibling
layout. **Established** (READMEs, relative imports).

## Strengths and limitations

Strengths: explicit logical principles; real counterfactual causation rather than a utility
proxy; a planning loop and repair suggestions; machine-generated reasons; and a small Prolog
core readable end to end. The Python and Prolog versions cross-check the principle semantics.
**Preliminary**.

Limitations: the CAM API is undocumented in the README (its CAM sections are marked "tbd"),
and the argumentation module is disconnected, with its principle classes commented out and
undefined names at the bottom. The optional Prolog path is string-templated and uses a
temporary file plus subprocess. There is no uncertainty implementation, no agent representation,
no obligation weighting, and no packaging or CI discipline. **Established** for the code facts;
**Preliminary** for the assessment.

## Relationship to Objective Morality

We share the commitment that moral reasoning should be explicit, inspectable, deterministic,
and plural: both projects return per-principle judgments rather than one averaged answer, and
both value explanation. **Preliminary**.

The differences are substantial. HERA evaluates a plan or causal model against one chosen
principle at a time; Objective Morality evaluates one action context against eight traditions
in a single run and exposes results through a stable public API, JSON schemas, audit records,
replay, comparison, sweep, and batch documents. HERA has planning, structural causal models,
intervention-based causation, and INUS explanations; Objective Morality has none of these and
does not represent action sequences or causal graphs. Conversely, our compatibility promises,
bundled public cases, provider guardrail, and replayable audit trail have no HERA counterpart.
HERA operationalises DDE, DNH, DNIH, and a humanity reading in more detail than our engines
do; our Rossian, care, contractualist, Rawlsian, Aristotelian, and Nietzschean engines have no
HERA analogue. Neither project establishes moral truth; HERA is a research prototype.

## Licensing and reuse

HERA is MIT-licensed, Copyright (c) 2019 Felix Lindner, and its `LICENCE.md` also carries the
CUDD redistribution notice (Copyright 1995-2004, Regents of the University of Colorado). Reuse
must preserve both notices; the CUDD terms also restrict use of the University of Colorado
name. **Established** (`HERA/LICENCE.md`). hera2 and causality have no license file at the
inspected SHAs, so default copyright applies and reuse is not permitted without permission.
**Established** by inspection; this is not legal advice.

Independent implementation is possible from the published definitions: optional causal-action
premises and intervention queries in Objective Morality without changing existing verdicts;
DDE, DNH, and a humanity test as separate transparent engines; an explanation layer reporting
sufficient and necessary conditions; and an independent Python implementation of but-for and
temporal causation. Copying the unlicensed Prolog code is not an option; the paper and MIT
Python code may be cited and, within the license, reused. **Preliminary**.

## Sources and open questions

I did not run anything, so I cannot confirm the README's worked outputs or the paper's tables.
The CAM documentation is incomplete, and `hera2/principles/utils.pl` was absent. Open
questions: whether the doxastic extension exists outside this revision; how the internal
`__caused` approximation compares with Prolog `temporal_empty` on the shipped cases; and
whether the explanation algorithm scales beyond the small examples. **Preliminary**.
