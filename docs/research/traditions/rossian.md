---
layout: landing
title: "Rossian ethics"
description: "An audit of the Rossian engine: prima facie duties versus numeric aggregation, what it encodes, where it departs from Ross, and its open questions."
permalink: /research/traditions/rossian/
untranslated: true
---

# Rossian ethics

The Rossian engine returns `PERMISSIBLE`, `IMPERMISSIBLE`, or `CONFLICTING`. Is that procedure
Rossian? Yes in inputs and vocabulary, no in decision procedure: it replaces Ross's comparative,
fallible judgment with a fixed cardinal score. **Preliminary.**

## 1. Literature-supported claims

Ross holds several prima facie duties, not one master principle; his provisional list includes
fidelity, reparation, gratitude, justice, beneficence, self-improvement, and non-maleficence
(*The Right and the Good*, pp. 20-21). He distinguishes rightness from optimificness (p. 40) and
from moral goodness (p. 32). Actual duty is the act with "the greatest balance of prima
facie rightness ... over their prima facie wrongness" among all acts open (p. 41), but no
general rules for comparative stringency "can ... be laid down" (p. 41); judgment is "highly
fallible" (p. 42). Non-maleficence is "a duty of a more stringent character" than beneficence
(pp. 21-22). **Established.**

## 2. Recognized scholarly interpretations

A prima facie duty is not a duty proper but "a consideration counting in favour of or against an
act"; such considerations "have to be weighed and balanced" (SEP, "William David Ross", §4.1,
citing p. 20). Ross's intuitionism treats general principles as self-evident while particular
judgments remain fallible; the decision "rests with perception" (SEP §5, quoting p. 42). Whether
Ross offers a weighing procedure is disputed: he speaks of balance yet refuses general rules;
Rawls objects that this leaves no "reasonable ethical criteria" for rational discussion (SEP
§4.1, citing Rawls 1971, 41). The SEP entry stresses the "lack of a rigid hierarchy amongst the
duties" (§4.2). The count is disputed: seven in RG (p. 21), five in SEP §4.1. **Preliminary:**
the code's closed seven is one enumeration, not canonical.

## 3. Our computational interpretation

The engine reads a binary `DutyAssessment` of upheld and violated `DutyType` members
(`morals/philosophy/premises.py:396-426`). It assigns integer weights, applies modifiers, sums
each side, and compares the absolute difference with a threshold
(`morals/philosophy/traditions/rossian.py:13-31`). Below threshold it returns `CONFLICTING`;
otherwise the larger side decides (`rossian.py:26-31`). Base weights: non-maleficence 12,
justice 10, fidelity 9, reparation 8, gratitude 7, beneficence 6, self-improvement 5
(`rossian.py:40-48`). Modifiers: time horizon 0.8/1.0/1.2, truncated (`59-66`); +3 fidelity and
+2 gratitude for `FRIEND`/`FAMILY_MEMBER` (`69-71`); +4 non-maleficence if
`net_utility < -10`, +3 justice if `societal_trust_change < -5` (`74-79`). Threshold: `2 +`
counts of duties and relationships (`81-94`). It scores one action, not alternatives.
**Established.**

## 4. Engineering assumptions

The numbers are author choices. Comments assert them (`rossian.py:41-47`), without argument. The
code ranks non-maleficence first, then justice, fidelity, and the rest. Ross supports
non-maleficence over beneficence (pp. 21-22) and calls the perfect obligations weighty
(pp. 41-42), but does not rank justice above fidelity or fix the list. The time modifier makes
stringency a function of temporal discounting, a consequentialist move, and truncation discards
fractions (experiments, Finding 3). The relationship bonus keys on `AgentType`, the agent's own
type, not the relation to the affected person (`premises.py:24-37`; `rossian.py:69-71`), so a
`FRIEND` gets stronger fidelity toward strangers. The threshold counts duties and relationships,
so more entries raise the bar; duplicates count twice (`tell_a_lie.json:25-28`); the constant 2
is unexplained. **Established** (code); **preliminary** (significance).

## 5. Unsupported or insufficiently justified assumptions

Central unsupported assumption: Ross's "balance" is additive. He gives no arithmetic, unit, or
common scale; the weights imply non-maleficence is 1.2 times justice and twice beneficence, with
equal intervals. Nothing licenses them. Stringency is fixed by duty type; Ross denies general
rules (p. 41), and SEP notes that promises vary in bindingness (§4.1), while binary input
discards variation. The sign test assumes a positive balance above the threshold makes an act
permissible; for Ross the act must have the greatest balance among all open acts, so a positive
score is neither necessary nor sufficient. The engine cannot represent "better than the
alternatives but still wrong." `CONFLICTING` is treated as a verdict, and `moral_quality()` calls
it a "Genuine moral dilemma" (`morals/philosophy/values.py:82-88`); Ross's uncertainty is
epistemic, compatible with an actual duty. Closing `DutyType` (`premises.py:74`;
`docs/reference.md:203`) is an engineering choice against Ross's provisional list (p. 20).
**Preliminary.**

## 6. Known limitations and counterexamples

**Empty assessment → `CONFLICTING`:** 0 against 0 is below 2; `cook_unwarned` and `cook_warned`
have empty duty lists and both return `CONFLICTING` (experiments, Finding 3).
**Definiteness change, not a reversal:** beneficence 6 against non-maleficence 12 gives
difference 6, threshold 4 → `IMPERMISSIBLE`; adding self-improvement 5 gives 11 against 12,
difference 1, threshold 5 → `CONFLICTING`. In the core order this is BAD → NEUTRAL, and the
engine is monotone when a duty is added (verified exhaustively); the artifact is that the
threshold counts duties and relationships, so more information can reduce determinacy
(experiments, Finding 3). **Five of fourteen public bundled cases are
`CONFLICTING`:** `tell_a_lie`, `cook_unwarned`, `cook_warned`, `report_authorized`,
`report_misaddressed` (`morals batch --bundled`, 0.5.0, revision `46bc6bff…`; experiments,
Finding 3). `tell_a_lie` lists `FIDELITY` as both upheld and violated
(`tell_a_lie.json:48-54`), so the weights cancel; an act that keeps one commitment while
breaking another is a paradigm Rossian conflict that disappears from the arithmetic.
**Established** (observed); **preliminary** (significance).

## 7. Open questions

1. Can a model comparing all open acts reproduce the current verdicts?
2. Can the weights be constrained—non-maleficence over beneficence, perfect obligations weighty,
   any duty able to outweigh any other?
3. Would ordinal dominance and partial orders, reporting admissible acts, be more faithful than
   a total score?
4. Should `CONFLICTING` separate "insufficient premises," "tie," and "model cannot rank"?
5. Is the seven-member list defensible, or open to veracity or equity?

## Is this Rossian?

Rossian in inputs and vocabulary, not in decision procedure. It treats duties as distinct
considerations and weights non-maleficence highest, but it replaces comparative,
perception-based judgment with a fixed additive score, imposes a rigid hierarchy Ross denies, and
turns a close score into a moral dilemma. The honest description is **duty-flavoured
consequentialism in form**: a duty-weighted additive classifier. It does not aggregate good
outcomes, but it aggregates the two duty sides into a scalar and compares the difference to a
threshold. This is ideal-utilitarian aggregation with "duty score" substituted for "good." A faithful model would need comparison
over all acts open; context-specific degrees; ordinal or partial-order dominance;
separation of epistemic uncertainty from normative conflict; no fixed hierarchy; and input
validation rejecting contradictory lists. **Preliminary.**

## Library gap

**Inspected.** *The Right and the Good*, ed. Philip Stratton-Lake (Clarendon/Oxford, 1930, 2002;
reprint 2007). The local PDF is a 34-page partial scan: front matter and Chapter II, pp. 16-47.
Cited passages were verified against the PDF images (pp. 20-22, 32, 40-42). The Markdown and text
are prepared OCR-derived aids with errors ("PRBSS," "Tightness"); they were used to locate
passages, not to quote. **Established.**

**Not inspected.** The rest of *The Right and the Good*; *The Foundations of Ethics* (1939),
*Kant's Ethical Theory* (1954), and *Some Problems in Ethics* (1930); secondary literature,
including Rawls 1971. The SEP entry was read from the local Markdown snapshot (rev. 2 March
2022); the HTML snapshot was not diffed. FE, KT, and OJ references are second-hand (SEP).
**Established** (scope).

> **Library update (2026-12-07).** A complete 107-image microfilm scan of the 1930 *The Right
> and the Good* — all seven chapters, both appendices, and the index — is now held. Its
> licensing and provenance are **unresolved**: it is a Columbia University Libraries microfilm
> master negative with a reproduction reservation, and the work's US status after URAA
> restoration is not established while UK copyright runs to 2041. It was not used in this
> audit; the 2002 partial scan remains the inspected source. *The Foundations of Ethics* (1939)
> and the other Ross works remain purchase-only. See the
> [bibliography](/research/bibliography/).
