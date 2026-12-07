---
layout: landing
title: "Kantian ethics"
description: "An audit of the Kantian engine: what it encodes, how it relates to Kant's texts, where it simplifies or assumes, and its open questions."
permalink: /research/traditions/kantian/
untranslated: true
---

# Kantian ethics

The Kantian engine does not implement the categorical imperative; it reads a verdict a case has
already reached and maps it to one of two labels.

**Evidence and library gap.** Inspected: `books/Kant-Groundwork.txt` and
`books/Kant-Critique-of-Practical-Reason.txt`, Gutenberg texts of the Thomas Kingsmill
Abbott translations (eBooks #5682, #5683), and `references/kant-moral.html` (SEP) as
secondary. **No PDF or printed edition of either Kant work is in the library**; the files
carry no Academy pagination, so line citations rest on an unverified transcription. Also absent:
the *Metaphysics of Morals*, *Religion*, the *Lectures on Ethics*, a German text, and the
commentaries SEP cites. Those rest on SEP alone; this audit is not comprehensive.
**Established** for the files; quotations **preliminary** as textual evidence.

> **Library update (2026-12-07).** Two PDFs are now held: Pluhar's translation of the
> *Critique of Practical Reason* (Hackett, 2002), whose marginal Akademie page numbers were
> verified (AA V p. 20), and Bennett's 2017 revision of the *Groundwork*, which is not a
> scholarly edition and has no Academy pagination. Public-domain Akademie-Ausgabe volumes IV
> and V were also acquired as page scans; the *Groundwork* runs from AA IV 385 to 463 and the
> second *Critique* from AA V 1 to 163. None was used in this audit, whose line citations still
> refer to the Abbott Gutenberg texts. See the [bibliography](/research/bibliography/).

## 1. Literature-supported claims

Kant's Formula of Universal Law (FUL) directs the agent to act only on a maxim that could
become a universal law: "Act as if the maxim of thy action were to become by thy will a
universal law of nature" (`Kant-Groundwork.txt`, 1414–1415). The unit is the **maxim**, not
the outward act. In the four examples Kant separates maxims that cannot be conceived as
universal law from maxims that can be conceived but cannot be willed; these violate perfect
and imperfect duty (1509–1523; examples at 1434–1507). A
lying promise fails the first test (1450–1471); refusing to develop talents or help others
fails the second (1473–1507).

Kant also states the Formula of Humanity — treat humanity "in every case as an end withal,
never as means only" (1712–1714) — and the autonomy formula, the will as universal legislator
(1806–1809), grounded in "Autonomy then is the basis of the dignity of human and of every
rational nature" (1997–1998). He calls the formulas "at bottom only so many formulae of the
very same law" (2000–2002); the *Critique of Practical Reason* similarly grounds morality in
autonomy (1307–1311). Groundwork I locates moral worth in acting **from duty**, not mere
conformity (463–497); only a good will is good "without qualification" (285).
**Established** as readings of the inspected Abbott text.

## 2. Recognized scholarly interpretations

O'Neill and Rawls read FUL as a decision procedure (SEP, 793–808). The conception/will
distinction is standard (SEP, 810–830), but reconstruction of Kant's examples is contested;
interpreters "differ over exactly how to reconstruct the derivation" (SEP, 847–851). Whether
the formulas are equivalent in meaning, interderivable, or only convergent in generated
duties is disputed, and some doubt FUL captures the Humanity Formula's content (SEP,
1179–1249). **Established** that the disputes exist; **preliminary** which reading is correct.

## 3. Our computational interpretation

`KantianEngine.evaluate` (`morals/philosophy/traditions/kantian.py`, 13–22) returns
`IMPERMISSIBLE` if `context.universalized_result.self_collapse` or
`.contradiction_in_will` is true, else `PERMISSIBLE`; it never reads `action`.
`UniversalizedResult` (`morals/philosophy/premises.py`, 197–222) is two booleans, both
defaulting to `False`, supplied by the case. `KantianMoralValue`
(`morals/philosophy/values.py`, 246–271) has two members; `to_core()` maps `PERMISSIBLE` to
`MoralValue.GOOD` and `IMPERMISSIBLE` to `MoralValue.BAD` (254–262); `moral_quality()` says
the action passes or fails "the categorical imperative test" (264–268).

It is a two-tier OR over a precomputed judgment. The case author decides
whether universalisation collapses in conception or in will; the engine applies the verdict
table. It represents no maxim, agent, circumstance, goal, or world, and nothing checks that
the supplied result matches the action. **Established** (code). The docstring's
claim to test universalisation describes a computation the code does not perform.

## 4. Engineering assumptions

- **Booleans replace the argument.** Identifying the maxim, constructing the universalised
  world, and finding the contradiction happen outside the engine; the design is premise-driven
  (`docs/research/experiments.md`, Finding 1). **Established.**
- **Perfect and imperfect duty collapse.** The OR treats a contradiction in will like one in
  conception. Kant's imperfect duties admit exceptions and require adopting an end; the engine
  can only say "impermissible." **Established** (code and text); the cost is **preliminary.**
- **Absence is permissive.** Both default to `False`, so an empty `MoralContext()` yields
  `PERMISSIBLE` (Finding 1). **Established.**
- **The corpus cannot exercise the distinction.** In all fifteen files under
  `morals/data/cases/`, the two booleans have the same value; no test separates them. On
  shipped cases it is effectively a one-boolean classifier. **Established** (files).
- **The runner's Kantian–Contractualist check is heuristic.** `morals/philosophy/runner.py`
  (67–74) logs divergence when core verdicts differ and trust impact is small; the engines
  read different premises, so divergence is not itself inconsistency. **Established** (code);
  **preliminary** (the reading).

## 5. Unsupported or insufficiently justified assumptions

- **`self_collapse` is not a Kantian term**, and its meaning is undocumented. Reading it as
  "contradiction in conception" is inferred from its pairing with `contradiction_in_will`.
  **Preliminary.**
- **Permission is treated as goodness.** `PERMISSIBLE → GOOD` makes a merely permitted act
  indistinguishable from a morally good one; in Kant, acting in accordance with duty from
  inclination is permissible but lacks moral worth (Groundwork, 463–497). `experiments.md`
  Finding 7 records the mapping; that it distorts Kant is **preliminary.**
- **Only FUL is represented.** The humanity and autonomy formulas, and any motive or incentive
  field, are absent; the engine cannot represent divergence among the formulas.
  **Established** (absence); **preliminary** (that this yields a wrong verdict rather than
  a coarser one).
- **Moral worth is unrepresentable.** No category distinguishes acting from duty from mere
  conformity, and there is no `OBLIGATORY` verdict. **Established.**

## 6. Known limitations and counterexamples

- **The lying promise** is Kant's perfect-duty case: the maxim destroys the practice of
  promising (Groundwork, 1450–1471; SEP, 853–889). The engine says `IMPERMISSIBLE` only
  because the case sets a boolean; the argument is not in the code. **Established.**
- **Imperfect duties** — develop talents, help others — fail the contradiction-in-will test
  and yield duties that admit exceptions (Groundwork, 1473–1507; SEP, 810–830). The engine
  reports a flat `IMPERMISSIBLE`, so it cannot say "not on this occasion, but adopt the end."
  **Established** (code); the mismatch is **preliminary.**
- **A universalisable but disrespectful act** would pass this engine and fail the humanity
  formula, if one exists; because formula equivalence is disputed (SEP, 1179–1249), there is
  no fallback. **Preliminary.**

The Isabelle/HOL *Automated Kantian Ethics* formalisation, audited on the
[prior-art page](/research/prior-art/automated-kantian-ethics/), has the maxim triple,
willing predicate, effectiveness condition, and universalisation relation this engine lacks;
the gap is a category difference, not a bug.

## 7. Open questions

1. Which universalisation test should the engine implement, and is computing it feasible
   without a maxim representation?
2. Should verdicts distinguish perfect from imperfect duty, or add `OBLIGATORY` and a
   category for moral worth?
3. Should the humanity and autonomy formulas be separate tests, or is FUL sufficient given
   the disputed equivalence?
4. Should cases be validated for consistency between `universalized_result`, the action, and
   other premises?
5. Are the bundled Kantian verdicts — `trolley_switch` permissible, `trolley_fat_man`
   impermissible (`tests/test_engines.py`, 34–43) — defensible readings, or case-author
   decisions the engine repeats?

All are **preliminary**.
