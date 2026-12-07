---
layout: landing
title: "Rawlsian justice"
description: "An audit of the Rawlsian engine: the veil of ignorance and difference principle versus a single trust proxy, institutional versus individual justice, and open questions."
permalink: /research/traditions/rawlsian/
untranslated: true
---

# Rawlsian justice

This audits `morals/philosophy/traditions/rawlsian.py` against the 1958 paper, the 1971 excerpt,
the 1985 paper, and the SEP. **Established** = code or verified-text fact; **preliminary** =
interpretive assessment (AI-reviewed, not peer-reviewed).

## 1. Literature-supported claims

Rawls's 1958 paper says: "Throughout I consider justice only as a virtue of social institutions"
(p. 164), and "Justice as a virtue of particular actions or of persons I do not take up at all"
(pp. 164–165). **Established** (PDF pages).

The two principles (p. 165) require equal liberty and allow inequalities only if they benefit
everyone and their offices are open. The second is mutual advantage, not the later difference
principle: "every party must gain from the inequality" (p. 167). Parties in the general position choose
principles without knowing "future circumstances the peculiarities of which cannot be known"
(p. 171); this anticipates the veil, but the phrase does not occur. **Established** (text; absence
checked).

From the 1971 excerpt of *A Theory of Justice* (pp. 3–23, inspected): "Justice is the first
virtue of social institutions" (p. 3); "the primary subject of justice is the basic structure of
society" (p. 7); particular actions are mentioned only to be set aside (p. 7). The two principles
require equal basic rights and duties, and inequalities "are just only if they result in
compensating benefits for everyone, and in particular for the least advantaged members of society"
(pp. 14–15); the principles "rule out justifying institutions on the grounds that the hardships of
some are offset by a greater good in the aggregate" (p. 15). The parties choose "behind a veil of
ignorance" (p. 12), and the original position is "purely hypothetical" (p. 21). **Established**
(text).

From the 1985 paper "Justice as Fairness: Political not Metaphysical" (inspected): the conception
is "political, not metaphysical" (p. 223) and is "framed to apply to ... the 'basic structure' of
a modern constitutional democracy" (p. 224); the original position is "simply a device of
representation" (p. 237); and it is "not ... intended as a comprehensive moral doctrine" (p. 245).
**Established** (text).

## 2. Recognized scholarly interpretations

The 1958 paper, *A Theory of Justice* (1971), and *Political Liberalism* (1993) are not
interchangeable. The paper gives a concept, a mutual-advantage second principle, and a
general-position argument, but not the later difference principle or veil terminology. The 1971
excerpt systematizes the original position, veil, and difference principle; the 1985 paper
recasts the theory as political and not metaphysical, with the original position as a device of
representation. *Political Liberalism* (1993) remains unread. **Established** (sequence and the
1971/1985 texts); **preliminary** (book emphasis).

Does the veil select principles for institutions, or also yield verdicts on acts? The SEP has it
selecting principles for the basic structure (§§4.1, 4.6); applying them to an action needs a
theory of fair play, natural duty, or institutional obligation that the paper begins but does not
complete. **Preliminary.**

## 3. Our computational interpretation

The engine is a sign test: if `context.cooperative_outcome.societal_trust_change < 0` it returns
`UNJUST`, otherwise `JUST` (`morals/philosophy/traditions/rawlsian.py:16–19`). The comment claims
inequality or harm to the least advantaged, then calls the field "a proxy for social
stability/justice" (lines 14–15). The field is an unconstrained integer ("e.g., +1 for
strengthens, -1 for weakens"; `morals/philosophy/premises.py:295–296`); the schema only requires
an integer (`morals/adapters/schema.py:142`).

The implemented rule is therefore: **negative trust change is unjust; zero or positive is just.**
The engine never returns `NEUTRAL`, although the enum defines it
(`morals/philosophy/values.py:218–243`). It does not read the action text,
`consequences.individual_impact`, `duty_assessment`, `agent`, or `cooperative_outcome.stable`.
**Established** (code).

## 4. Engineering assumptions

- Only the sign matters: −1 and −20 are identical; 0 and +2 are identical. Bundled cases span
  −20 to +2. **Established** (`morals/data/cases/*.json`; code).
- An empty `MoralContext` (trust 0) is `JUST`; absence of an adverse premise reads as positive.
  **Established** (`docs/research/experiments.md:44–56`).
- Trust sits in `CooperativeOutcome` (game theory/Aristotle), not a justice structure. There is no
  distribution, worst-off position, or institution in the input. **Established**
  (`morals/philosophy/premises.py:289–302`).
- The shared scale maps `JUST` to `GOOD` and `UNJUST` to `BAD`
  (`morals/philosophy/values.py:227–234`), displaying a justice verdict as an action endorsement.
- The runner's Utilitarian–Rawlsian check says "Utility achieved through unjust distribution"
  (`morals/philosophy/runner.py:76–84`), but the Rawlsian engine reads neither; the runner reads
  `net_utility` only for the message. The message attributes a finding the engine did not
  compute. **Established.**

## 5. Unsupported or insufficiently justified assumptions

The proxy is not derived from Rawls in the code or docs; the reference calls it "a deliberate
simplification"
(`docs/reference.md:346`). **Established** (documentation); **preliminary** that no Rawlsian
argument licenses it.

There is no veil, original position, or informational constraint; the engine has full information
and applies a lookup rule. There are no two principles, lexical priority, equal basic liberties,
or fair equality of opportunity. There is no difference principle because the input has no
distribution; `individual_impact` is unread. **Established** (code and input model).

Most seriously, the engine evaluates one action while every inspected Rawls text takes
institutions as the subject: the 1958 paper sets aside "justice as a virtue of particular
actions" (pp. 164–165), the 1971 excerpt calls the basic structure "the primary subject of
justice" (p. 7), and the 1985 paper says the conception applies "to ... the 'basic structure'"
(p. 224). The enum docstring claims fairness "from behind the veil of ignorance"
(`morals/philosophy/values.py:220`), but no veil is implemented. **Established** (mismatch);
**preliminary** that this is fatal.

No test asserts the engine's two return values directly; coverage is through the bundled fixture
and integration checks. **Established.**

## 6. Known limitations and counterexamples

A hypothetical pair exposes the proxy: an action that lowers trust by one unit by documenting an
entrenched injustice is `UNJUST`; one that leaves trust at zero while preserving that hierarchy is
`JUST`. The first may be defensible otherwise, but is not a difference-principle judgment; the
second is what Rawls criticizes. **Preliminary** (philosophy); **established** (output).

The Contractualist engine is the sharpest discriminant-validity problem: `IMPERMISSIBLE` iff
`trust_impact.breach or societal_trust_change < 0`
(`morals/philosophy/traditions/contractualist.py:18–20`). Both share the driving premise and differ
only on `breach`; the probe agrees on three of four rows (Experiments, Finding 5).
Neither has a veil, so the labels do not do independent work.
**Established** (behavior); **preliminary** (significance).

Can an engine mapping the sign of one trust integer to "just/unjust" be called Rawlsian? **No,
not substantively.** It is a trust-stability heuristic, not justice as fairness: not a simplified
difference principle (no distributional comparison) and not the 1958 second principle (no
requirement that every party gain). The institutional/individual mismatch compounds this.
**Preliminary** (judgment); code facts **established**.

## 7. Open questions

- What action-level verdict, if any, is defensible? Fair play (1958, §5) and natural duty are
  candidate routes, but both need a theory linking conduct to institutions.
- Could `individual_impact` support a worst-off proxy, and with which index — primary goods,
  income and wealth, opportunities? This needs a new optional distribution premise.
- Should the engine be relabeled a trust-stability heuristic until an institutional mode exists?
- What paired cases would count as evidence of fidelity? A distribution-sensitive test needs two
  cases differing only in the position of the least advantaged.

## Sources and library gap

**Inspected:** Rawls, "Justice as Fairness," *The Philosophical Review* 67(2), April 1958,
pp. 164–194 (`books/John Rawls - Justice As Fairness/`; an image scan, with quotations checked
against page images and the OCR copy). Rawls, *A Theory of Justice*, excerpt (pp. 3–23), 1971
(`papers/A Theory of Justice Excerpt/`). Rawls, "Justice as Fairness: Political not
Metaphysical," *Philosophy and Public Affairs* 14(3), Summer 1985, pp. 223–251
(`papers/Justice as Fairness Political not Metaphysical/`). SEP, "John Rawls," Leif Wenar,
rev. 3 September 2025, `references/rawls.html`, §§4.1, 4.3, 4.6 (secondary).

**Not inspected:** the rest of *A Theory of Justice* (the excerpt is pp. 3–23),
*Political Liberalism* (1993), *The Law of Peoples* (1999), and *Justice as Fairness: A
Restatement* (2001).

> **Library update (2026-12-07).** The 1958 article, the 1971 excerpt, and the 1985 paper
> remain the inspected Rawls sources. The full 1971 book, *Political Liberalism*, and
> *Justice as Fairness: A Restatement* were not acquired; they remain purchase-only. The
> bibliographic distinction between the 1958 article, the 1971 book, the 1985 article,
> *Political Liberalism*, and the 2001 restatement is recorded on the
> [bibliography](/research/bibliography/). No finding in this audit changed.
