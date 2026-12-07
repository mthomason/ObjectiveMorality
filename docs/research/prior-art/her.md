---
layout: landing
title: "HERA, hera2, and causality — prior art"
description: "What the HERA toolchain demonstrates about moral planning, explanation, and causal agency, and how it relates to Objective Morality."
permalink: /research/prior-art/her/
untranslated: true
---

# HERA, hera2, and causality

HERA is a research family: Python `existenzquantor/ethics` (reference implementation), `hera2`
(Prolog principles), and `causality` (Prolog causal reasoner imported by hera2). I read the code
and the IROS 2017 paper and ran nothing; the third pass executed the Prolog implementations
([HERA execution](/research/prior-art/her-execution/)). Inspected SHAs: HERA
`4ab7ea9ac688d6880d6f45726aaa430f8792a8b4`, hera2
`93e486ad3812e5065c825c16ba2ae58156990c56`, causality
`6f81fd6d674097f372771e22b9b57ba30c56fcf3`; paper `lindner-bentzen-nebel-iros2017.pdf`.

## Purpose and formalism

The paper aims at "theoretically well-founded and practically usable" logic-based machine
ethics tools for robots and multi-principle agents. The audience is machine-ethics and robotics
researchers. **Established** (paper; READMEs).

A principle is a logical formula over a causal agency model (CAM): a boolean DAG of actions,
consequences, structural equations, intentions, utilities, and options. Causation is
counterfactual and "inspired by" Halpern-Pearl actual causality, restricted to acyclic
networks. **Established** (paper Sect. II; `ethics/cam/semantics.py`).

Python has nine plan-domain principle classes and seventeen CAM principle classes (sixteen
distinct behaviors: utilitarian, Pareto, double
effect, do-no-harm, do-no-instrumental-harm, deontological variants, two Kantian readings); the
paper defines utilitarian, Pareto, and five-condition double effect. **Established**
(`ethics/plans/principles.py`, `ethics/cam/principles.py`; paper Sect. III). hera2 has seven
modules; causality has no moral principles. **Established** (`hera2/principles/`,
`causality/core/causality.pl`).

## Representation and evaluation

**HERA (Python).** `Situation` reads a YAML/JSON plan scenario; `CausalModel` reads a CAM.
**Established** (`ethics/plans/semantics.py`, `ethics/cam/semantics.py`). Evaluation simulates
the plan then checks a formula: utilitarianism compares final utility; Kantian humanity tests
instrumental patients against goals. CAM evaluation interprets causal and intentional
predicates; `Causes` is a but-for intervention plus a sub-conjunction check. **Established**
(code). A planner searches to length ten (`ethics/plans/planner.py`).

**hera2 (Prolog).** Domains declare `effect`, `init`, `goal`, `plan`, `affects`, and `utility`;
the CLI is `swipl hera.pl <domain> <principle> evaluate|explain`. Modules build a formula,
derive `holds/1`, and check satisfaction, importing causality from a sibling checkout.
**Established** (`hera2/hera.pl`, `principles/*.pl`). No general planner or YAML/JSON
interface. `principles/utils.pl`, named in the brief, is absent; the modules are `deon`,
`util`, `dnh`, `dnh2`, `dnih`, `humanity`, and `dde`.

**causality (Prolog).** Domains declare effects, initial state, goals, and optional
`contrast(Action, Alternatives)`. The CLI answers why a fact holds or an action was performed
under `but_for`, `temporal_empty`, `temporal_nonempty`, and reason variants. Temporal causation
captures later occurrence; contrastive causation asks whether stealing, rather than buying,
caused the pain. **Established** (`causality/README.md`, `core/causality.pl`).

## Uncertainty, disagreement, causation, obligations

The paper proposes doxastic CAMs: a distribution over CAMs, Bayesian updating from praise or
sanction, and "belief in permissibility" (**Established**; paper Sect. V). No implementation
exists: `epistemicAlternatives` and a `probability` helper are unused (**Established** here);
the capability is a paper proposal (**Preliminary**).

Disagreement appears as separate per-principle verdicts, not aggregation. Obligations are
conjoined within a principle (every double-effect condition must hold); there is no Rossian
weighing or cross-principle vote (**Established**; paper and code).

In our reading, causation is the strongest contribution. The plan engine uses an internal approximation unless
`CAUSALITY` points at the Prolog tool, when it shells out with `temporal_empty`; the CAM engine
has its own but-for check. **Established** (`ethics/plans/semantics.py`,
`ethics/cam/semantics.py`). Neither models probabilistic causation.

## Explanation, validation, reproducibility

Explanations use prime implicants/implicates, BDD enumeration, and minimal hitting sets,
returning sufficient, necessary, and INUS reasons; hera2 repeats this in Prolog.
**Established** (`ethics/explanations.py`, `ethics/primes.py`). They show what was sufficient
and what would flip it. **Preliminary**.

Validation is illustrative: 13 plan cases, 27 CAM cases, and tutorials; only
`test/test_primes.py` asserts; others mostly print. No repository has CI. hera2 has four
domains and no suite; causality has examples. **Established** (inspection).

Execution (third pass) sharpens this. The causality README examples reproduce, but the bundled
`examples/tests/` are not a runner: three of four exit with an error. hera2's README `necc`
output is **not** reproduced — the actual `necc` contains non-minimal clauses because the code
restricts minimal hitting sets and only deduplicates, so two incomparable sets can restrict to
comparable clauses — and ten of 28 domain × principle runs print
`ERROR` yet still exit 0 with a verdict. The commands and outputs are on
[HERA execution](/research/prior-art/her-execution/). **Established** (executed).

Reproducibility is weak: `setup.py` downloads CUDD 3.0.0, compiles native extensions, and
installs `pyeda` and `PyYAML` unpinned; the Dockerfile pins only Ubuntu 18.04; cases are not in
the installed metadata. Both Prolog repositories need SWI-Prolog; hera2 also expects a sibling
causality checkout. **Established** (`setup.py`, `Dockerfile`, READMEs).

## Strengths and limitations

Strengths: explicit principles; counterfactual causation rather than a utility proxy; planning
and repair; machine-generated reasons; a small readable Prolog core. **Preliminary**.

Limitations: CAM documentation is marked "tbd"; the argumentation module is disconnected, with
a commented-out import and undefined names in its demo block; the Prolog path is string-templated
and uses a subprocess; there is no uncertainty implementation, agent representation, obligation
weighting, Prolog packaging, or CI. **Established** (code); **Preliminary** (assessment).

## Relationship to Objective Morality

We share explicit, inspectable, deterministic, plural reasoning: both return per-principle
judgments rather than one average, and both value explanation. **Preliminary**.

HERA evaluates a plan or CAM against one principle at a time; Objective Morality evaluates one
action context against eight traditions and exposes a stable API, schemas, audit, replay, and
batch. HERA has planning, causal DAGs, interventions, and INUS explanations; we have none and
do not represent action sequences or causal graphs. Our curated public-case inventory,
compatibility promises, and audit trail have no HERA counterpart. HERA operationalises DDE, DNH, DNIH, and humanity;
our engines do not isolate these tests. **Preliminary**.

## Licensing, reuse, opportunities

HERA is MIT, Copyright (c) 2019 Felix Lindner, with a CUDD redistribution notice (Copyright
1995-2004, Regents of the University of Colorado); reuse must preserve both; the CUDD terms
also restrict use of the university name. **Established** (`HERA/LICENCE.md`). hera2 and
causality have no license file at these SHAs, so default copyright applies and reuse requires
permission.
**Established**; not legal advice.

Independent implementation: causal-action premises and intervention queries; DDE/DNH/humanity
engines; an explanation layer; and an independent Python causal implementation. Do not copy
the unlicensed Prolog code; the MIT Python code may be reused with attribution.
**Preliminary**.

## Sources and open questions

The first pass ran nothing, so README outputs and paper tables were unconfirmed. The third pass
reproduced the Prolog examples and found the hera2 `necc` divergence (see
[HERA execution](/research/prior-art/her-execution/)); the paper's tables remain unreproduced.
CAM docs are incomplete and `hera2/principles/utils.pl` was absent. Whether the doxastic
extension exists elsewhere is open. **Preliminary**.
