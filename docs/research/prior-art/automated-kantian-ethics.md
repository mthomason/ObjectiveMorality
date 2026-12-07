---
layout: landing
title: "Automated Kantian Ethics — prior art"
description: "The Isabelle/HOL formalisation of a Kantian universalisation test: foundations, what it demonstrates, limits, and relation to our Kantian engine."
permalink: /research/prior-art/automated-kantian-ethics/
untranslated: true
---

# Automated Kantian Ethics — prior art

**Evidence note.** I read the five top-level theories in
`repositories/automatedkantianethics/` (commit
`ea6936cd1599476e0985d14dcd0ec7f82d2a61a5`), the `paper/` sources, and the thesis PDF
`paper/output/Automated_Kantian_Ethics_LS_Thesis.pdf` (Lavanya Singh, Harvard, May 2022);
the top-level `output/document.pdf` is the generated Isabelle document, not the thesis. I
did not build the session or re-run a proof. arXiv:2207.10152 is **not** in the library.
**Established** = read directly; **preliminary** = inference.

## What it is, and who it is for

A proof-of-concept formalisation of Kant's Formula of Universal Law (FUL) in Isabelle/HOL.
The thesis claims it can "judge a potential action as morally obligatory, permissible, or
prohibited" given minimal facts (abstract, p. 2). Its audiences are philosophers and AI
developers; it is not a service and has no input parser. **Established.**

## Foundations

The object logic is Carmo and Jones's dyadic deontic logic (DDL), shallowly embedded in
Isabelle/HOL using Benzmüller, Farjami, and Parent's embedding. `carmojones_DDL.thy` defines
worlds `i`, propositions `t = i ⇒ bool`, the obligation constant `ob`, and axioms `ax_3a`
to `ax_5e`; validity is truth at every world. The thesis adds Korsgaard's practical
contradiction reading, O'Neill's maxim structure, and Kroy's 1976 formalisation as a
comparator. **Established.**

`carmojones_DDL_completeness.thy` develops rules, but two are left as `oops`; the thesis
attributes completeness to Benzmüller et al. and says the proof is too long to reproduce.
The name is broader than the check. **Established** for the `oops`.

## Representation and evaluation

A maxim is `(C, A, G)`: circumstances and goal are DDL terms; the act is an open sentence
over subjects. `will`, `effective`, `universalized`, and `not_universalizable` define the
test; `obligated M s` is `O{will M s | C}`. A `well_formed` maxim does not already contain
the act or goal. Per-scenario facts are lemma assumptions, not a case file.
**Established** (`thesis_3_implementation.thy`, `thesis_4_applications.thy`).

Evaluation is proof search (Sledgehammer, `blast`, `metis`, `simp`) and Nitpick
countermodels. Eight sentences are proved or refuted; Figure 1 (p. 38; Figure 4 in the arXiv
version) records:

| Implementation | Tests passed (of 8) |
| --- | ---: |
| Raw DDL (control) | 0 |
| Kroy (1976), reimplemented | 2 |
| Custom FUL (thesis) | 8 |

**Established** from the figure. **Preliminary** that this shows philosophical superiority:
the tests are author-designed; two follow from the added `no_contradictions` axiom, and one
is true by construction.

## Uncertainty, conflict, causality

No probabilistic machinery. Competing obligations are ruled out by `no_contradictions`; the
thesis analyses only perfect duties. Causality enters through `effective`: willing the maxim
is necessary and sufficient for the goal (the thesis calls this Lewis-style). The tailoring
objection is acknowledged and pushed to the human who formulates the maxim. Common-sense
facts are part of the trusted base. **Established** for the axioms; **preliminary** for
their adequacy.

## Explainability and reproducibility

Proofs are kernel-checked, and Isabelle can list the facts used. But many proofs are
semi-automatic, and an `smt` or `metis` step is not a natural-language explanation. `ROOT`
is gitignored and absent at this SHA, so `isabelle build -D .` cannot run from a clean
clone. The development file `categorical_imperative_1.thy` has `oops` and a note that its
theorems no longer hold after a bug fix; it is an artifact. **Established.**

**Execution (third pass):** the naive categorical-imperative theory was inspected but not built.
It depends on a three-theory custom embedding, has no `ROOT`, and its universalization claims are
mostly Nitpick countermodels, not checked proofs. See
[Isabelle execution](/research/prior-art/isabelle-execution/).

## Validation, strengths, limits

Validation is internal: the headline test table has eight entries, plus two applications
(lying versus joking; lying to a murderer). There is no external dataset, independent
replication, or independent expert evaluation beyond the author's readings. Strengths:
explicit logic, machine-checked derivations, and a philosophical insight (well-formed
maxims). Limits: only the first formulation; only perfect duties; no input parser; no
uncertainty; no cross-tradition comparison; no license. **Established** for scope;
**preliminary** for the assessment.

## Relationship to Objective Morality

Our Kantian engine (`morals/philosophy/traditions/kantian.py`) returns `IMPERMISSIBLE` when
`context.universalized_result.self_collapse` or `.contradiction_in_will` is true, and
`PERMISSIBLE` otherwise. Both are booleans on `UniversalizedResult`
(`morals/philosophy/premises.py`, lines 198–221), read from the premises. The engine never
represents a maxim,
circumstance, act, goal, or universalisation relation. Its docstring says "Action is wrong
if universalizing it causes contradiction," but the code reads a precomputed answer.
**Established.** **Preliminary:** this is legitimate for a comparison-and-teaching engine,
but it is not a formalisation of the categorical imperative; saying it "applies" the CI
outruns the code.

Within the library I inspected, this is the most rigorous Kantian formalisation: the only
one that machine-checks a universalisation test. The missing layer is a maxim type
(including well-formedness), a willing/effectiveness relation, a consistency constraint, and
a proof of ineffectiveness; the cost is Isabelle and per-case assumptions. The gap is a
category difference, not a bug.
**Established** that it machine-checks a universalisation test; **preliminary** that it is the
most rigorous we located, and that full integration would be disproportionate.

## Licensing and opportunities

No `LICENSE`, `COPYING`, or `NOTICE` file was found at this SHA. Public visibility is not
permission; do not copy the `.thy` files or thesis text without asking. Cite Singh,
*Automated Kantian Ethics* (Harvard, 2022), and the SHA. **Established**; not legal advice.

The reusable material is conceptual: represent a maxim explicitly; separate the
universalisation computation from the verdict; record a case's assumptions; add tests for
well-formedness, universalisation across people, and non-contradiction. A small derivation
record (maxim, world, contradiction) would let a reviewer check a claim without Isabelle.
**Preliminary.**
