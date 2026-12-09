---
layout: landing
title: "Rawlsian justice as fairness"
description: "An institutional reading of Rawls: the basic structure, equal basic liberties, fair equality of opportunity, the difference principle, and the position of the least advantaged."
permalink: /research/traditions/rawlsian/
untranslated: true
---

# Rawlsian justice as fairness

This page records the corrected Rawlsian implementation. The earlier version judged an
individual action by the sign of one social-trust integer. Every inspected Rawls text takes
the basic structure of society as the primary subject of justice, so the corrected engine
evaluates institutions and policies rather than acts. **Established** means a code or
verified-text fact; **preliminary** means an interpretive assessment that has not been
peer-reviewed.

## Implementation status

The corrected rule is `RawlsianJusticeAsFairnessEngine` in
`morals/philosophy/traditions/rawlsian.py`. It defines its own premise contract and verdict
enum for the 0.8 first pass. The version 1 registry still binds the older
`RawlsianEngine`, a trust-sign proxy retained for compatibility; that class is not the
corrected judgment. Registering the corrected engine, migrating the shared verdict enum, and
updating the pinned verdict fixture are integration work, not part of this first pass.

## 1. Literature-supported claims

Rawls's 1958 article confines the inquiry to institutions: "Throughout I consider justice
only as a virtue of social institutions, or what I shall call practices"; "Justice as a
virtue of particular actions or of persons I do not take up at all" (pp. 164–165). It also
judges the system of practices rather than isolated transactions: "It is the system of
practices which is to be judged, and judged from a general point of view" (p. 167).
**Established** (page images and OCR).

The 1971 excerpt of *A Theory of Justice* says that "the primary subject of justice is the
basic structure of society" and lists "the political constitution and the principal economic
and social arrangements" as major institutions (p. 7). It distinguishes particular actions,
which may be called just or unjust, from the topic of social justice (p. 7). The two
principles require equality in basic rights and duties, and permit social and economic
inequalities only if they produce "compensating benefits for everyone, and in particular for
the least advantaged members of society" (pp. 14–15). The parties choose behind "a veil of
ignorance" in a "purely hypothetical" original position (p. 12). **Established** (text).

The 1985 article states the two principles in their later form: equal basic rights and
liberties; offices open to all "under conditions of fair equality of opportunity"; and
inequalities "to the greatest benefit of the least advantaged members of society" (p. 227).
It adds that the first principle has priority over the second, and that "the two principles
together, when the first is given priority over the second, regulate the basic institutions"
(p. 228). It also says that "the primary subject of justice is the basic structure of
society" (p. 232) and that justice as fairness is "framed to apply to what I have called the
'basic structure' of a modern constitutional democracy" (p. 224). **Established** (text).

The SEP entry states the same two principles and the lexical order explicitly: the first
principle takes priority over the second, and within the second principle fair equality of
opportunity takes priority over the difference principle (§4.3). It describes the difference
principle as selecting the distribution in which the least-advantaged group does best, and
gives the four-economy illustration in which economy C is selected because its least
advantaged group receives the highest share (§4.3). It lists the primary goods as basic
rights and liberties, freedom of movement and occupation, powers of office, income and
wealth, and the social bases of self-respect (§4.4). **Established** (secondary source).

The SEP also reports that Rawls rejects welfare-state capitalism and favors either a
property-owning democracy or liberal democratic socialism, because those arrangements
disburse ownership and opportunity widely enough to support the fair value of political
liberties and fair opportunity (§4.9, summarizing *Justice as Fairness: A Restatement*,
pp. 137–140). The Restatement itself was not inspected, so this is **preliminary** as a
primary-text claim.

## 2. Recognized scholarly interpretations

The 1958 article, *A Theory of Justice* (1971), the 1985 article, *Political Liberalism*
(1993), and *Justice as Fairness: A Restatement* (2001) are not interchangeable. The 1958
second principle is mutual advantage: "every party must gain from the inequality" (p. 167).
The later difference principle selects the arrangement that does best for the least
advantaged. The 1985 article recasts justice as fairness as a political conception, not a
comprehensive moral doctrine, addressed to the basic structure of a constitutional
democracy (pp. 223–224, 245). **Established** for the inspected texts; **preliminary** for
the emphasis of the unread books.

The institutional/act distinction is not a denial that acts can be just or unjust. Rawls
sets act-level justice aside as a different subject, and the 1958 article discusses fair
play in a way that might connect conduct to fair institutions (pp. 178–180). Natural duty and
political obligation are further routes in *A Theory of Justice*. None of these is modeled
here. **Preliminary.**

The political-liberalism reading adds legitimacy, public reason, and overlapping consensus.
Justice as fairness is then one freestanding political conception among reasonable
comprehensive doctrines, and legitimacy is a weaker standard than justice. The engine models
the justice standard only. **Preliminary.**

The property-owning-democracy reading treats the difference principle as requiring a
particular institutional background: widespread ownership of productive assets, broad access
to education and training, and limits on the political power of concentrated wealth. The
engine is neutral among institutional forms that satisfy its premises; it does not certify a
regime type. **Preliminary.**

## 3. Our computational interpretation

The implemented reading is **institutional justice as fairness**. The evaluand is a
basic-structure institution or policy: a constitution, a legal rule, an economic arrangement,
a family structure, or another major institution that distributes fundamental rights and
duties. The engine applies the first principle before the second, and fair equality of
opportunity before the difference principle. It implements the difference principle as a
maximin comparison: the least advantaged must be at least as well off as under the best
feasible alternative that satisfies the prior principles.

The verdict type is `RawlsianInstitutionalVerdict`:

| Member | Meaning | Core projection |
| --- | --- | --- |
| `JUST_BASIC_STRUCTURE` | The basic structure satisfies the two principles. | `GOOD` |
| `UNJUST_BASIC_STRUCTURE` | The basic structure violates a principle. | `BAD` |
| `OUTSIDE_BASIC_STRUCTURE` | The object is not a basic-structure institution; no justice verdict applies. | `NEUTRAL` |

The rule reads five premises:

| Premise key | Type | What the assessor supplies |
| --- | --- | --- |
| `rawlsian.basic_structure` | Boolean | Whether the object is a basic-structure institution. |
| `rawlsian.equal_basic_liberties` | Boolean | Whether every citizen is secure in the same basic liberties. |
| `rawlsian.fair_equality_of_opportunity` | Boolean | Whether class origin fails to determine educational and economic prospects. |
| `rawlsian.least_advantaged_position` | Non-negative integer | The least advantaged group's primary-goods index under the assessed institution. |
| `rawlsian.best_alternative_least_advantaged_position` | Non-negative integer | The highest index attainable under a feasible alternative that satisfies the prior principles. |

The boolean premises are dimension facts, not the final justice verdict: the rule adds the
lexical order and the distributional comparison. The integer premises are an ordinal index,
not a monetary measure. The engine does not infer them from a complete context.

An individual act is not a basic-structure institution. If the assessor marks
`rawlsian.basic_structure` inapplicable, or omits the institutional premises, the runner
returns an undetermined or inapplicable decision with no verdict. The engine does not fall
back to a trust proxy. If the assessor asserts `basic_structure = false`, the engine returns
`OUTSIDE_BASIC_STRUCTURE` as an explicit scope verdict.

## 4. Engineering assumptions

- **One common scale.** The least-advantaged index is comparable across the assessed
  institution and its feasible alternatives. A different index would produce a different
  comparison.
- **The comparison set is supplied.** The assessor, not the engine, identifies the feasible
  alternatives that satisfy equal basic liberties and fair equality of opportunity.
- **The difference principle is maximin.** Equality is the baseline; an institution below the
  best feasible position for the least advantaged is unjust, even if it contains no
  inequalities.
- **Ideal theory, one shot.** The engine evaluates a described arrangement, not a transition,
  a history, a constitution-making process, or a non-ideal circumstance.
- **The action string is a label.** The verdict depends on the institutional premises, not on
  the wording of the action or policy description.
- **Scope is explicit.** A non-basic-structure object receives a scope verdict or an
  inapplicable decision rather than a justice verdict.

## 5. Unsupported or insufficiently justified assumptions

- The full lexical formulation in *A Theory of Justice* §§11–13 was not inspected. The
  priority claims rest on the 1985 article and the SEP summary. **Preliminary.**
- The primary-goods index is a coarse operationalization. Rawls's list includes income and
  wealth, powers of office, the social bases of self-respect, and the basic liberties
  themselves; a single integer does not carry that structure. **Preliminary.**
- The best-alternative premise asks the assessor to identify a maximum among feasible
  alternatives satisfying the prior principles. That judgment is not derived by the engine
  and can encode contested feasibility assumptions. **Preliminary.**
- Equal basic liberties and fair equality of opportunity are booleans. They do not represent
  the fair value of the political liberties, partial liberty restrictions, or degrees of
  opportunity. **Preliminary.**
- The original position and veil of ignorance are not computed. The engine takes the two
  principles as the output of the Rawlsian argument and applies them. **Established**
  (implementation); **preliminary** that no further veil model is needed for this evaluand.
- Legitimacy, public reason, and overlapping consensus are not modeled. The engine returns a
  justice verdict, not a legitimacy verdict. **Established** (implementation).
- Property-owning democracy is not a premise or a regime check. The engine can evaluate
  arrangements that realize it, but it does not require that form. **Preliminary.**
- The version 1 registry still binds the trust-sign proxy. Until integration, the default
  runner's Rawlsian output is not the corrected judgment. **Established** (implementation).

## 6. Known limitations and counterexamples

- **No act-level verdict.** A user asking whether a lie, a promise, or a rescue is just gets
  no Rawlsian verdict from this engine. That is a deliberate scope limit, not an oversight.
  Act-level obligations would need a theory of fair play, natural duty, or institutional
  responsibility that this first pass does not implement.
- **Large inequalities can be just.** If basic liberties and fair opportunity are secured and
  the least advantaged are at the maximin position, the engine returns a just verdict even
  when the most advantaged are far ahead. That is the difference principle, not a coding
  error.
- **An equal but poor arrangement can be unjust.** If a feasible alternative would improve
  the least advantaged's position while satisfying the prior principles, an equal
  distribution below that position fails the maximin comparison.
- **The assessor controls the comparison.** Choosing a low best alternative can make almost
  any institution look just; choosing an unrealistically high one can make it look unjust.
  The engine records the premise but does not audit feasibility.
- **Coarse dimensions.** A constitutional rule that weakens one liberty for one group, or a
  school system that improves opportunity without equalizing it, may not be captured by a
  boolean.
- **No non-ideal theory.** The engine does not model civil disobedience, just war, transition,
  compensation for past injustice, or the legitimacy of an unjust but stable order.
- **No fair value of political liberties.** The first principle's fair-value requirement is
  absorbed into the general liberties boolean at most; it is not separately tested.

## 7. Open questions

- Should the verdict record which principle failed, so that a liberties violation is
  distinguishable from a distributional failure?
- Should `OUTSIDE_BASIC_STRUCTURE` be a verdict at all, or should scope be handled only by
  the runner's inapplicability status?
- Should the corrected engine extend the shared `RawlsianMoralValue` with a scope member, or
  keep a separate institutional verdict type?
- Which primary-goods index should the engine use: income and wealth alone, a composite of
  the five primary goods, or a capability index? The capability critique of primary goods is
  not modeled in this pass.
- Should the comparison be to a feasible best alternative, to an equal distribution, or to
  the status quo? The current rule uses the best feasible alternative satisfying the prior
  principles.
- Should property-owning democracy or liberal democratic socialism be modeled as an
  institutional form, or is the engine correctly neutral among forms?
- Can fair play or natural duty supply a defensible act-level Rawlsian verdict without
  collapsing into a different tradition?
- How should the engine represent legitimate but unjust institutions, if at all?

## Sources

| Author | Work | Edition / translation | Passages inspected | Status |
| --- | --- | --- | --- | --- |
| Rawls, John | "Justice as Fairness" | *The Philosophical Review* 67(2), April 1958, pp. 164–194 | pp. 164–165 (institutions only; particular actions set aside), p. 167 (every party must gain; judge the system of practices), p. 171 (general position; future circumstances unknown) | Inspected: PDF, OCR, and page images in the research library |
| Rawls, John | *A Theory of Justice* | Excerpt, pp. 3–23, 1971 | p. 3 (justice as first virtue), p. 7 (basic structure as primary subject; particular actions distinguished), p. 12 (veil of ignorance; hypothetical original position), pp. 14–15 (two principles; least advantaged; no aggregation) | Inspected: PDF and OCR excerpt; full book not held |
| Rawls, John | "Justice as Fairness: Political not Metaphysical" | *Philosophy & Public Affairs* 14(3), Summer 1985, pp. 223–251 | pp. 223–224 (political conception; basic structure of a constitutional democracy), p. 227 (two principles with fair equality of opportunity and the least advantaged), p. 228 (first principle priority), p. 232 (basic structure as primary subject), p. 237 (original position as a device of representation) | Inspected: PDF and text |
| Wenar, Leif | "John Rawls" | *Stanford Encyclopedia of Philosophy*, revised 3 September 2025 | §§3.4 (political conceptions), 4.1 (basic structure), 4.3 (two principles, lexical priority, difference principle), 4.4 (primary goods), 4.9 (property-owning democracy and liberal socialism) | Inspected: local HTML copy (secondary source) |
| Rawls, John | *Political Liberalism* | 1993; expanded edition 2005 | Not inspected | Not held; acquisition requested |
| Rawls, John | *Justice as Fairness: A Restatement* | 2001 | Not inspected; SEP §4.9 summarizes pp. 137–140 | Not held; acquisition requested |
| Rawls, John | *A Theory of Justice* | Full 1971 or revised 1999 edition | Not inspected beyond pp. 3–23 | Not held; acquisition requested |
| Rawls, John | "The Idea of Public Reason Revisited" | 1997 | Not inspected for this correction | Held; licensing unresolved; not needed for the institutional rule |

No passage in this table is quoted from an uninspected source. The property-owning-democracy
and fair-value claims are marked as summaries of secondary reports until the Restatement and
*Political Liberalism* are acquired.
