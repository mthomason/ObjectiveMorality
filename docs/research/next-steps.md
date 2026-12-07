---
layout: landing
title: Next steps
description: "The prioritized sources and tools that would most improve the Objective Morality research, and the questions that remain open."
permalink: /research/next-steps/
untranslated: true
---

# Next steps

The research is deliberately partial. This page records what would most improve it, in priority
order, so the maintainer or a research assistant can locate authorized copies, verify
bibliographic details, and supply download commands. It also notes the tools that would let us
move from static inspection to reproduction, and the questions that remain open.

## Prioritized source requests

**1. Care-ethics primary texts.** Carol Gilligan, *In a Different Voice* (Harvard University
Press, 1982), ch. 1–3; Nel Noddings, *Caring: A Feminine Approach to Ethics and Moral Education*
(University of California Press, 1984; 2nd ed. 2013), ch. 1–2 (we hold only Noddings's 2012
article); Virginia Held, *The Ethics of Care* (Oxford University Press, 2006), ch. 1–3; Joan
Tronto, *Moral Boundaries* (Routledge, 1993), ch. 4. *Question:* does care ethics forbid any
quantitative representation of relationships, and what would a faithful computational model
require? *Why:* the Ethics of Care audit is now grounded in Noddings 2012, but the book-length and
institutional sources (Gilligan, Held, Tronto, Noddings's *Caring*) are absent.

**2. Rawls after 1958.** John Rawls, *A Theory of Justice* (Harvard University Press, 1971),
§§1–4, 11–13 (original position, veil of ignorance, two principles, difference principle), and
*Justice as Fairness: A Restatement* (2001), §§12–13. *Question:* what action-level verdict, if
any, follows from justice as fairness (fair play, natural duty), and is the engine's
institutional/individual mismatch fatal? *Why:* the Rawlsian engine is an action-level sign test,
and the audit uses the 1958 paper, the 1971 excerpt, and the 1985 paper; the full 1971 book is
still absent.

**3. Contractualism versus contractarianism.** T. M. Scanlon, *What We Owe to Each Other*
(Harvard University Press, 1998), ch. 5 (the contractualist formula and reasonable rejection);
Thomas Hobbes, *Leviathan* (1651), ch. 13–15; David Gauthier, *Morals by Agreement* (Oxford
University Press, 1986), ch. 1–2. *Question:* what distinguishes Scanlonian contractualism from
mutual-advantage contractarianism, and which does the engine resemble? *Why:* the engine's
docstring conflates the two; Scanlon 1982 and Hobbes are present, but Scanlon's 1998 book and
Gauthier remain absent.

**4. Critical editions of the core texts.** Kant, *Groundwork of the Metaphysics of Morals*, with
Akademie-Ausgabe pagination (for example the Cambridge edition, ed. and trans. Mary Gregor and
Jens Timmermann, 2012); Aristotle, *Nicomachean Ethics*, a critical edition with Bekker numbers
(for example the Oxford Classical Text, ed. Ingram Bywater, 1894, or the Irwin translation);
Bentham, *An Introduction to the Principles of Morals and Legislation*, a scholarly edition (for
example the Oxford edition, ed. J. H. Burns and H. L. A. Hart, 1996). *Why:* the current
Gutenberg and OCR texts lack standard pagination, so their citations cannot be verified against
the scholarly literature.

**5. The full Ross and Nietzsche texts.** Ross, *The Right and the Good* (we hold only
pp. 16–54) and *The Foundations of Ethics* (1939); Nietzsche, a critical edition (for example
*Beyond Good and Evil*, ed. and trans. Rolf-Peter Horstmann and Judith Norman, Cambridge, 2002;
*On the Genealogy of Morality*, ed. Keith Ansell-Pearson, trans. Carol Diethe, Cambridge, 2006)
and Leiter, *Nietzsche on Morality* (Routledge, 2002). *Why:* the audits rest on public-domain
translations and a partial scan.

**6. The ETHICS dataset, selectively.** A licensed subset for construct-validity inspection.
*Why:* the critique is central to the benchmark's limits, and we could test it directly rather
than report it second-hand. Licensing terms must be checked first.

## Tools now available

The maintainer installed SWI-Prolog 11.0.1, Isabelle2026, Z3 5.5.0, Tesseract, OCRmyPDF, QPDF,
Poppler, and MacTeX. The third pass used them: the causality and hera2 examples run, LogiKEy SDL
builds and is proof-checked, and Z3 cross-checks the sufficiency results. What remains is to
extend the reproduction beyond the small slice on
[HERA execution](/research/prior-art/her-execution/) and
[Isabelle execution](/research/prior-art/isabelle-execution/), and to obtain the ETHICS dataset.
None of these tools is a runtime dependency of Objective Morality.

## Concrete ideas to reimplement

These are actionable, and none requires copying third-party code.

- **Seeded case generator and consistency probe** (switchyard, MIT). A typed generator that
  emits a machine-readable dilemma, plus a reframing probe with a measured noise floor.
  Reimplement in Python under the MIT terms.
- **Causal agency model with but-for and INUS explanations** (HERA, MIT-style). A boolean DAG of
  actions, consequences, and intentions; counterfactual but-for checks; sufficient/necessary
  reason sets. The idea is reimplementable without HERA's CUDD dependency.
- **Maxim and universalisation types** (automated Kantian, no license). A `(circumstance, act,
  goal)` maxim, a willing predicate, and a universalisation relation. Reimplement the structure,
  not the Isabelle code.
- **Runner invariants as property tests** (a LogiKEy idea, no license to reuse). Totality and
  determinism, a declared return value per engine, monotonicity where the design claims it, and
  premise consistency.
- **Expected choice-worthiness as an optional policy layer** (deliberatio; the theory is
  MacAskill, Bykvist, and Ord). Keep it out of the core engine; state the intertheoretic scale
  explicitly and version the output.
- **Adversarial filtering and a contentious set** (ETHICS, MIT code; the dataset license is
  separate). Borrow the construction method, not the labels as moral truth.

The data structures that recur: an alternatives set (to make the engines comparative), a
distribution with a worst-off position (Rawls), credence intervals (moral uncertainty), a
directed relationship relation (care), and degrees of duty (Ross).

## Future implementation tasks (not done in this workstream)

- **Engine selection.** `MoralEngineRunner` accepts a custom engine dictionary, but its consistency
  checks read default engine names, so a one-engine runner raises `KeyError: 'Contractualist'`.
  Selecting a subset needs a guard in the consistency checks and tests for partial profiles.
- **Requirements manifest and partial-premise input.** A public, versioned declaration of the
  leaves each engine reads, and an input type distinguishing assessed, defaulted, and unknown.
- **Sufficiency layer.** A public function reporting which verdicts a partial premise set
  determines and which leaves can still change them.

## Open questions

- Which of the eight engines are defensibly described by the tradition's name, and which should
  be relabeled a heuristic until a more faithful model exists?
- Should the shared `GOOD`/`BAD`/`NEUTRAL` scale separate "permitted" from "good"?
- Can the Care truncation be fixed without changing a recorded verdict, and are the Rossian
  threshold and the Utilitarian fallback defects or design choices?
- Which missing capabilities — maxims, distributions, causal structure, credences — are worth the
  representational cost, and in what order?
- Does a premise-driven comparator need a premise-quality check (for example, rejecting a
  context whose `universalized_result` contradicts its action)?

## What this workstream did not do

It did not change an engine, a contract, a case, a fixture, or the version. It did not run the
external projects that need toolchains we did not install. It did not treat AI-agent review as
academic peer review. Those limits are recorded so the next session can pick up precisely.
