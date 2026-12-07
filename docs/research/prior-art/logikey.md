---
layout: landing
title: "LogiKEy — prior art"
description: "LogiKEy's logic-pluralistic approach to normative reasoning: foundations, formalisations, what it demonstrates, and how it relates to Objective Morality."
permalink: /research/prior-art/logikey/
untranslated: true
---

# LogiKEy — prior art

**Evidence note.** I read Benzmüller, Parent, and van der Torre's 2020 paper (`papers/Designing Normative Theories for Ethical and Legal Reasoning/pdf/1903.10187v6.txt`) and its LaTeX
source, plus the README and selected `.thy` files at commit `34f2369cc779d0b35b363a40459286ddd2749013`. The first pass did not
build the theories or run Isabelle, and did not inspect all 450 `.thy` files in the 1.1 GB
checkout; the third pass built `SDL.thy` under Isabelle2026 (see
[Isabelle execution](/research/prior-art/isabelle-execution/)). **Established** = read in the cited
source; **preliminary** = inferred from this sample.

## Purpose and audience

LogiKEy is a workbench for formalising and testing normative theories, not an ethics engine with a
fixed verdict vocabulary. Its README calls it "a logic-pluralistic framework and methodology"; its
audience is logicians, knowledge-representation and legal-AI researchers, and students.
**Established.**

## Foundations

The meta-logic is Church's simply typed higher-order logic with Henkin semantics. Object logics are
shallowly embedded in HOL, so Isabelle/HOL, Leo-III, Sledgehammer, and Nitpick are reused rather
than reimplemented (§2.1–2.2). The portfolio includes SDL, Åqvist's E, Carmo and Jones's DDL,
Input/Output logic, and preference logics (`Deontic-Logics/`, `Preference-Logics/`). **Established.**

Pluralism is logical, not moral: the paper rejects "a unique and standard deontic logic" while
proposing HOL as "a unique and formal framework" (§8.3). Nothing inspected claims the eight
traditions are commensurable. **Established; the moral contrast is my reading.**

## Representation and evaluation

Actions are predicates, not records: `process_lawfully d` (`Deontic-Logics/ddl/GDPR_E.thy`), `ActsOnPurpose` and `InterferesWith` (`Deontic-Logics/Gewirth/GewirthArgument.thy`). A scenario is a set of axioms and
definitions; a judgment is a formula such as an obligation or legal decision. There is no standard
case object or output schema. **Established.**

Evaluation is query-driven: the user states a lemma; provers attempt proof, or Nitpick searches for
a model or countermodel. `GDPR_E.thy` gets a model for consistency, no proof of falsum, and a countermodel to
"kill Mary." The paper lists compliance, entailment, and consistency (§5.1); there is no single
algorithm or automatic verdict. **Established.**

## Uncertainty, disagreement, conflict, causality

**Preliminary:** I found no probabilistic or decision-theoretic machinery. Uncertainty appears as
alternative formalisations; open texture is handled by human explication (§7.4); model finding
checks consistency and exhibits countermodels. Legal-balancing files check either party's decision
against a plaintiff's theory and facts (`Preference-Logics/EncodingLegalBalancing/Conti.thy`). A newer `ImplicitDisagreement/` session formalises agreement and
disagreement between argumentation frameworks (`ID_Disagreement.thy`). I read the files, not the associated papers;
models untested.

Competing obligations are first-class: dyadic operators express conditional obligation, and
contrary-to-duty cases motivate them. `{O p, O ¬p}` can be consistent in a conflict-tolerant logic; `{O p, ¬O p}` is not
(§5.1; verified in LaTeX). Causality is not built in; actions and outcomes are atomic predicates,
and a causal theory would need axioms. **Established for conflict; preliminary for causality.**

## Explainability, reproducibility, validation

Proofs are kernel-checked; the paper stresses readable steps and inspectable countermodels (§8.2).
But the repository ships theory sources, not a serialised audit record or replay command;
reproduction means rebuilding with a compatible Isabelle. The DataInBrief HTML is labelled
Isabelle2019; `ImplicitDisagreement/README.md` targets Isabelle2025-2. **Established for versions; reproducibility is
preliminary.**

**Execution (third pass):** `Deontic-Logics/sdl/SDL.thy` builds unchanged under Isabelle2026,
and its three theorems are genuinely proof-checked (seriality from axiom `D`, Barcan, Converse
Barcan); the two `oops` goals are not theorems, and the only deontic assumption is axiom `D`.
See [Isabelle execution](/research/prior-art/isabelle-execution/).

Validation is the DataInBrief workbench: hand-written `.thy` files in three categories, tested by
consistency checks and proofs. The paper concedes that no competing implementation or benchmark
existed for Carmo and Jones's logic, so performance is not compared (§7.1 n.16; DataInBrief PDF).
This validates the formalisation and toolchain, not ethics. **Established.**

## Strengths and limits

Strengths: expressive object logics without writing provers, logic combinations, machine-checked
derivations and countermodels, and faithfulness proofs. Limits: logic and Isabelle expertise,
undecidability, no public API, versioned result schema, fixed verdict model, or multi-tradition
output; no probabilistic uncertainty; open texture unsolved; no license. **Established; severity
preliminary.**

## Relationship to Objective Morality

LogiKEy asks what follows from a chosen logic and theory and lets a user check it; Objective
Morality asks what eight hand-coded traditions say about one case and returns a reproducible
comparison. In our reading, LogiKEy is stronger on semantic foundations and proof; ours on
accessibility, output contracts, comparison, and audit replay. **Preliminary** for the
comparison; the feature contrast is established.

Verification would buy proofs that the runner is total and deterministic, engines return declared
values, decision tables satisfy invariants such as monotonicity, and premises are consistent; model
finding could generate counterexamples. Proof-carrying audit records would let a reviewer check a
derivation rather than trust code. It would not buy fidelity of the English-to-formal translation,
the truth of case facts, or moral correctness. LogiKEy's faithfulness theorem relates an object
logic to HOL, not a moral theory to the world (§4.3, §8.3). Its Gewirth file proves the Principle of
Generic Consistency (PGC) from its premises, not the premises (`GewirthArgument.thy`, theorem `PGC`). **Preliminary as a
programme for our code; the distinction is established in their texts.**

## Licensing and attribution

At this SHA no `LICENSE`, `COPYING`, or `NOTICE` is tracked among 995 files (450 `.thy`). Public visibility is not
permission. The DataInBrief "Value of the Data" section encourages reuse, but the local PDF has no
explicit dataset license; article prose is not a repository license. The arXiv paper has a perpetual
non-exclusive license; the journal version's terms are separate and unverified. AFP entries may have
separate licenses, uninspected. **Established for the repository; unverified for the AFP.**

Opportunity: independently implement a proof-carrying audit layer or counterexample search; copy no
code or prose, and ask before direct reuse.

## Scope limits

I did not read the other papers cited in the README, the AFP entries, newer data sets, or
remaining theories. The third pass ran an Isabelle session for `SDL.thy` only; claims here are
limited to named files.
