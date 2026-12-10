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
evaluates institutions and policies rather than acts. This second pass makes three changes:
scope is reported as inapplicability rather than as a neutral verdict; the verdict names the
principle that failed; and the page states how much of the judgment remains with the
assessor. **Established** means a code or verified-text fact; **preliminary** means an
interpretive assessment that has not been peer-reviewed.

## Implementation status

The corrected rule is `RawlsianJusticeAsFairnessEngine` in
`morals/philosophy/traditions/rawlsian.py`. Its contract has version 4 and five premises. The
canonical 0.8 registry binds it under the engine ID `rawlsian` with the display name
"Rawlsian". The published name `RawlsianEngine` is an alias for the corrected class, not a
second trust-sign proxy. The legacy `RawlsianMoralValue` enum remains exported for
compatibility, but the canonical engine returns `RawlsianInstitutionalVerdict`. The v1
trust-sign rule is preserved in the immutable 0.7.0 release.

The evaluand is a basic-structure institution or policy arrangement. The contract
interpretation is `rawlsian.institutional-lexical-maximin.v4`, maturity **preview**.
`assess_case` returns the branch, case-specific explanation, decisive and considered
premises, sources, and limitations; `evaluate_case` derives from it.

The first-pass `OUTSIDE_BASIC_STRUCTURE` verdict member has been removed. An object outside
the basic structure is now represented by inapplicable assessments, and the runner returns
an undetermined decision with the inapplicable premise keys and no value. The engine no
longer projects scope onto the shared `NEUTRAL` comparison value. The generated enum, value,
engine, and premise inventories; the shared registry premise assertion; the complete-context
fixture decision; and the pinned engine revision still need the coordinator's regeneration;
this page and the engine's tests are current.

## 1. Literature-supported claims

Rawls's 1958 article confines the inquiry to institutions: "Throughout I consider justice
only as a virtue of social institutions, or what I shall call practices"; "Justice as a
virtue of particular actions or of persons I do not take up at all" (pp. 164–165). It judges
the system of practices rather than isolated transactions: "It is the system of practices
which is to be judged, and judged from a general point of view" (p. 167). **Established**
(OCR text; page images held).

The 1971 excerpt of *A Theory of Justice* says that "the primary subject of justice is the
basic structure of society" and lists "the political constitution and the principal economic
and social arrangements" as major institutions (p. 7). It distinguishes particular actions,
which may be called just or unjust, from the topic of social justice (p. 7). The two
principles require equality in basic rights and duties and permit social and economic
inequalities only if they produce "compensating benefits for everyone, and in particular for
the least advantaged members of society" (pp. 14–15). The principles "rule out justifying
institutions on the grounds that the hardships of some are offset by a greater good in the
aggregate" (p. 15). The parties choose behind "a veil of ignorance" in a "purely
hypothetical" original position (p. 12). **Established** (excerpt text; the revised edition is separately inspected below).

The revised edition (1999) is now held and inspected. Its preface distinguishes the equal
basic liberties from **their fair value** and says the first principle includes both: the equal
political liberties, "including their fair value (an idea introduced in §36)," are to insure
that the exercise of the moral powers is free, informed, and effective (pp. xi–xii). Section
36 treats the fair value of political liberty as a requirement of the first principle: private
wealth must not be allowed to control public debate, political parties must be independent of
private economic interests, and "compensating steps must ... be taken to preserve the fair
value for all of the equal political liberties" (pp. 197–198). The revised preface also
characterizes primary goods as what citizens need in their status as free and equal persons,
not merely what they desire (pp. xii–xiii), and presents the difference principle as a
principle of reciprocity in a property-owning democracy or liberal socialist regime rather
than a welfare-state transfer rule (pp. xiv–xv). **Established** (revised edition text).

The 1985 article states the two principles in their later form: equal basic rights and
liberties; offices open to all "under conditions of fair equality of opportunity"; and
inequalities "to the greatest benefit of the least advantaged members of society" (p. 227).
It adds that "each of these principles applies to a different part of the basic structure"
and that "the two principles together, when the first is given priority over the second,
regulate the basic institutions which realize these values" (p. 228). It also says that "the
primary subject of justice is the basic structure of society" (p. 232) and that justice as
fairness is "framed to apply to what I have called the 'basic structure' of a modern
constitutional democracy" (p. 224). The article treats a "fair index of primary goods" as
the measure of citizens' claims (p. 243). **Established** (text).

The SEP entry states the same two principles and the lexical order explicitly: "Fulfillment
of the first principle takes priority over fulfillment of the second principle, and within
the second principle fair equality of opportunity takes priority over the difference
principle" (§4.3). It describes the difference principle as selecting the distribution in
which the least-advantaged group does best, and gives the four-economy illustration in which
economy C is selected because its least-advantaged group receives the highest share (§4.3).
It lists the primary goods as basic rights and liberties, freedom of movement and occupation,
powers of office, income and wealth, and the social bases of self-respect (§4.4). It reports
that Rawls rejects welfare-state capitalism and favors a property-owning democracy or liberal
democratic socialism (§4.9, summarizing *Justice as Fairness: A Restatement*, pp. 137–140).
**Established** as a secondary source; the Restatement itself was not inspected.

The 1997 public-reason article and the SEP "Public Reason" entry add a distinct standard.
Public reason belongs to "a conception of a well ordered constitutional democratic society"
(1997, p. 765) and applies to fundamental political questions, especially "constitutional
essentials and matters of basic justice" (1997, pp. 765–766, 776). It does not apply to the
background culture (1997, p. 766) or to all political discussion (1997, p. 767). Its
legitimacy criterion is reciprocity: political power is proper only when the reasons offered
could reasonably be accepted by other citizens (1997, p. 770). The SEP entry presents public
reason as a standard of justifiability distinct from both consent and truth (Quong, §1).
This is a **legitimacy** standard, not the basic-structure justice standard the engine
implements. **Established** for the inspected passages; not modeled.

## 2. Recognized scholarly interpretations

The 1958 article, *A Theory of Justice* (1971), the 1985 article, *Political Liberalism*
(1993), and *Justice as Fairness: A Restatement* (2001) are not interchangeable. The 1958
second principle is mutual advantage: "every party must gain from the inequality" (p. 167).
The later difference principle selects the arrangement that does best for the least
advantaged. The 1985 article recasts justice as fairness as a political conception, not a
comprehensive moral doctrine, addressed to the basic structure of a constitutional democracy
(pp. 223–224, 245). **Established** for the inspected texts; **preliminary** for the emphasis
of the unread books.

The institutional/act distinction is not a denial that acts can be just or unjust. Rawls
sets act-level justice aside as a different subject, and the 1958 article discusses fair play
in a way that might connect conduct to fair institutions (pp. 178–180). Natural duty and
political obligation are further routes in *A Theory of Justice*. None of these is modeled
here. **Preliminary.**

The political-liberalism reading adds legitimacy, public reason, and overlapping consensus.
Justice as fairness is then one freestanding political conception among reasonable
comprehensive doctrines, and legitimacy is a weaker standard than justice. The 1997 article
confines public reason to constitutional essentials and matters of basic justice and to the
public political forum; the SEP entry distinguishes public reason from consent and truth.
The engine models the justice standard only. **Preliminary** for the books; **established**
for the inspected article and SEP entry.

The property-owning-democracy reading treats the difference principle as requiring a
particular institutional background: widespread ownership of productive assets, broad access
to education and training, and limits on the political power of concentrated wealth. The
engine is neutral among institutional forms that satisfy its premises; it does not certify a
regime type. **Preliminary.**

The capability critique holds that a single primary-goods index may miss heterogeneity,
conversion factors, and the difference between resources and effective freedom. It is not
modeled and no capability source was inspected in this pass. **Preliminary.**

## 3. Our computational interpretation

The implemented reading is **institutional justice as fairness**. The evaluand is a
basic-structure institution or policy: a constitution, a legal rule, an economic arrangement,
a family structure, or another major institution that distributes fundamental rights and
duties. The engine applies the first principle before the second, and fair equality of
opportunity before the difference principle. It implements the difference principle as a
maximin comparison: the least advantaged must be at least as well off as under the best
feasible alternative arrangement that satisfies the prior principles.

The verdict type is `RawlsianInstitutionalVerdict`:

| Member | Meaning | Core projection |
| --- | --- | --- |
| `JUST_BASIC_STRUCTURE` | The basic structure satisfies both principles. | `GOOD` |
| `VIOLATES_EQUAL_BASIC_LIBERTIES` | The first principle is violated because the same secure basic liberties are not secured for every citizen. | `BAD` |
| `VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES` | The formal political liberties are equal, but they lack their fair value. | `BAD` |
| `VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY` | Fair equality of opportunity is violated. | `BAD` |
| `VIOLATES_DIFFERENCE_PRINCIPLE` | No prior principle is violated, but the least advantaged are below the best feasible alternative. | `BAD` |

There is no determined scope member. An object outside the basic structure is reported as
**inapplicable**: the assessor marks the institutional premises inapplicable, the runner
returns `UNDETERMINED` with those premise keys, and there is no `value` or `core` entry. That
is a decision about applicability, not a neutral moral judgment.

The rule reads five premises:

| Premise key | Type | What the assessor supplies |
| --- | --- | --- |
| `rawlsian.equal_basic_liberties` | Boolean | Whether every citizen is secure in the same scheme of basic liberties. |
| `rawlsian.fair_value_of_political_liberties` | Boolean | Whether the equal political liberties have their fair value, so that political influence is not controlled by private wealth. |
| `rawlsian.fair_equality_of_opportunity` | Boolean | Whether class origin fails to determine educational and economic prospects. |
| `rawlsian.least_advantaged_position` | Non-negative integer | The least advantaged group's primary-goods index under the assessed institution. |
| `rawlsian.best_alternative_least_advantaged_position` | Non-negative integer | The highest index attainable under a feasible alternative arrangement, other than the assessed arrangement, that satisfies the prior principles. |

The boolean premises are dimension facts, not the final justice verdict: the rule adds the
lexical order. The integer premises are one ordinal index, not a monetary measure.

### Branch table

| Equal basic liberties | Fair value | Fair equality of opportunity | Least vs best alternative | Verdict |
| --- | --- | --- | --- | --- |
| false | any | any | any | `VIOLATES_EQUAL_BASIC_LIBERTIES` |
| true | false | any | any | `VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES` |
| true | true | false | any | `VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY` |
| true | true | true | least < best | `VIOLATES_DIFFERENCE_PRINCIPLE` |
| true | true | true | least >= best | `JUST_BASIC_STRUCTURE` |

The order is the philosophical content: first principle, fair opportunity, difference
principle. The rule never trades a prior principle for a better distributional comparison.

### Partial judgment (conditional readiness)

The first two principles have an early-conclusion structure: a supplied violation of either is
decisive on its own. The engine therefore publishes `partial_judgment`. When the case is not
fully ready, the runner passes it the exact supplied premises, and an exact false finding for
equal basic liberties or fair equality of opportunity yields a determined verdict with
`partial_basis=true`, the decisive premise keys, and the unrelated facts marked absent.

| Supplied exact facts | Verdict | Basis and limitation |
| --- | --- | --- |
| `equal_basic_liberties=false` | `VIOLATES_EQUAL_BASIC_LIBERTIES` | The first principle is lexically decisive. Fair value, opportunity, and distribution facts are not assessed. |
| `equal_basic_liberties=true`, `fair_value_of_political_liberties=false` | `VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES` | Fair value is part of the first principle; the opportunity and distribution facts are not assessed. |
| `equal_basic_liberties=true`, `fair_value=true`, `fair_equality_of_opportunity=false` | `VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY` | The opportunity violation is prior to the difference principle. The distribution facts are not assessed. |
| `fair_value=false`, equal basic liberties absent | undetermined | A lexically prior equal-liberties violation could give a different first-principle verdict. |
| `fair_equality_of_opportunity=false`, first principle or fair value absent | undetermined | A lexically prior first-principle violation could give a different verdict. |
| First principle and fair value true, distribution facts missing | undetermined | The difference principle has no early-conclusion structure; it requires both indices and the prior principles. |

A partial decision is not a scope finding and not a neutral verdict. The runner records the
unrelated premise keys as missing, and the verdict remains the principle violation the supplied
facts establish.

### Worked example

A constitutional order secures the same basic liberties for every citizen and their fair value.
Fair equality of opportunity is secured. The least advantaged are at index 16; the best feasible alternative
that satisfies the prior principles is at index 15. The assessed order does better for the
least advantaged than any distinct feasible alternative, so the verdict is
`JUST_BASIC_STRUCTURE`.

Change only the least-advantaged index to 12 while the best alternative remains 15. The
prior principles are still satisfied, but a feasible alternative does better for the least
advantaged, so the verdict is `VIOLATES_DIFFERENCE_PRINCIPLE`. Change only equal basic
liberties to false and keep the least-advantaged index at 99 with the best alternative at 0.
The first principle is violated, and the favorable distribution cannot offset it, so the
verdict is `VIOLATES_EQUAL_BASIC_LIBERTIES`. If the two distribution facts are omitted while
equal basic liberties are false, the partial judgment still returns
`VIOLATES_EQUAL_BASIC_LIBERTIES` with `partial_basis=true`; the missing distribution facts are
recorded, not defaulted.

### What the engine does and does not assess

| Question | Who answers it |
| --- | --- |
| Is the object a basic-structure institution? | The assessor, by supplying or marking inapplicable the institutional premises. The engine does not classify objects. |
| Which liberties are basic, and is the scheme equally secure? | The assessor. The engine takes a boolean. |
| Do the equal political liberties have their fair value? | The assessor. The engine takes a boolean; it does not measure wealth, influence, or party finance. |
| Is fair equality of opportunity secured? | The assessor. The engine takes a boolean. |
| Which primary goods belong in the index, with what weights and aggregation? | The assessor. The engine takes one ordinal integer. |
| Who are the least advantaged? | The assessor. The engine does not identify the group. |
| Which alternative arrangements are feasible? | The assessor. The engine does not enumerate them. |
| Does the best alternative satisfy the prior principles? | The assessor. The engine cannot verify it. |
| Does the assessed institution satisfy the prior principles? | The engine applies the supplied booleans in lexical order. |
| Does an assessed institution at least match the best alternative for the least advantaged? | The engine compares the two supplied integers. |
| Which principle failed? | The engine, from the exact premises or from a decisive prior-principle partial finding. |
| Is the institution legitimate, or are its public reasons acceptable? | Neither the assessor nor the engine: public reason and legitimacy are outside this rule. |

The engine is therefore a small decision rule at the end of a large assessor judgment. It
does not measure primary goods, identify the worst off, or decide feasibility. The public
page states this so that a verdict is not mistaken for a measurement.

## 4. Engineering assumptions

- **One common ordinal scale.** The least-advantaged index is comparable across the assessed
  institution and its feasible alternatives. A different index would produce a different
  comparison.
- **The comparison set is supplied.** The assessor, not the engine, identifies the feasible
  alternatives that satisfy equal basic liberties and fair equality of opportunity, and
  supplies the maximum. A feasible equal distribution is one candidate.
- **The best alternative is distinct from the assessed arrangement.** The comparison asks
  whether any other feasible arrangement does better for the least advantaged. A tie
  satisfies the difference principle.
- **The difference principle is maximin, not mere improvement.** A position below the best
  feasible alternative violates the principle even if it improves on the status quo. The
  engine has no status-quo premise and does not assume that any improvement is sufficient.
- **The rule is lexically ordered.** The first principle is applied before the second, and
  fair equality of opportunity before the difference principle. The engine returns the first
  failure it finds.
- **Ideal theory, one shot.** The engine evaluates a described arrangement, not a transition,
  a history, a constitution-making process, or a non-ideal circumstance.
- **The action string is a label.** The verdict depends on the institutional premises, not on
  the wording of the action or policy description.
- **Scope is expressed by assessment kinds.** An out-of-scope object is marked inapplicable,
  not given a determined neutral verdict. If the assessor supplies exact dimension facts for
  an object that is not a basic-structure institution, the engine cannot detect the error.
- **Conditional readiness is expressed through `partial_judgment`, not conditional bindings.**
  A conventional full evaluation still requires all five premises to be exact. When readiness
  fails, the runner offers the exact supplied subset to the engine's `partial_judgment`; an
  exact false first-principle or opportunity finding returns the violation verdict with
  `partial_basis=true`, decisive premises, and the unrelated facts marked absent. The
  difference principle has no partial hook and still requires full readiness. This is a
  deliberate early-conclusion structure, not a general relaxation of readiness.

## 5. Unsupported or insufficiently justified assumptions

- The full lexical formulation in *A Theory of Justice* §§11–13 was not inspected. The
  priority claims rest on the 1985 article and the SEP summary. **Preliminary.**
- The primary-goods index is a coarse operationalization. Rawls's list includes income and
  wealth, powers of office, the social bases of self-respect, and the basic liberties
  themselves; a single integer does not carry that structure, the weights, or conversion
  factors. **Preliminary.**
- The best-alternative premise asks the assessor to identify a maximum among feasible
  alternatives satisfying the prior principles. That judgment is not derived by the engine
  and can encode contested feasibility assumptions. **Preliminary.**
- Equal basic liberties, their fair value, and fair equality of opportunity are booleans. They do not represent
  the fair value of the political liberties, partial liberty restrictions, degrees of
  opportunity, or which specific liberties are at stake. **Preliminary.**
- The engine does not verify that the supplied best alternative satisfies the prior
  principles. A careless or strategic assessor can make the comparison mean something other
  than the difference principle. **Preliminary.**
- The original position and veil of ignorance are not computed. The engine takes the two
  principles as the output of the Rawlsian argument and applies them. **Established**
  (implementation); **preliminary** that no further veil model is needed for this evaluand.
- Legitimacy, public reason, and overlapping consensus are not modeled. The 1997 article and
  the SEP entry treat public reason as a distinct standard for constitutional essentials and
  matters of basic justice; the engine returns a justice verdict, not a legitimacy verdict.
  **Established** (implementation).
- Property-owning democracy is not a premise or a regime check. The engine can evaluate
  arrangements that realize it, but it does not require that form. **Preliminary.**
- The canonical 0.8 registry binds the corrected rule under the engine ID `rawlsian`, and
  `RawlsianEngine` is an alias for `RawlsianJusticeAsFairnessEngine`. The v1 trust-sign rule
  exists only in the immutable 0.7.0 release; it is not the corrected judgment. **Established**
  (implementation).

## 6. Known limitations and counterexamples

- **No act-level verdict.** A user asking whether a lie, a promise, or a rescue is just gets
  no Rawlsian verdict from this engine. That is a deliberate scope limit, not an oversight.
  Act-level obligations would need a theory of fair play, natural duty, or institutional
  responsibility that this pass does not implement.
- **Large inequalities can be just.** If basic liberties and fair opportunity are secured and
  the least advantaged are at the maximin position, the engine returns a just verdict even
  when the most advantaged are far ahead. That is the difference principle, not a coding
  error.
- **An equal but poor arrangement can be unjust.** If a feasible alternative would improve
  the least advantaged's position while satisfying the prior principles, an equal
  distribution below that position fails the maximin comparison.
- **The assessor controls the comparison.** Choosing a low best alternative can make almost
  any institution look just; choosing an unrealistically high one can make it look unjust.
  Supplying the assessed institution's own index as the "alternative" makes the comparison
  vacuous. The engine records the premise but does not audit feasibility or good faith.
- **The assessor controls the index.** A single integer can hide which primary goods were
  counted, how they were weighted, and whose position was measured. The engine cannot detect a
  bad-faith or careless index.
- **Coarse dimensions.** A constitutional rule that weakens one liberty for one group, or a
  school system that improves opportunity without equalizing it, may not be captured by a
  boolean.
- **Fair value is an assessor boolean.** The rule distinguishes formal equal liberties from
  their fair value, but it does not measure wealth, campaign finance, party independence, or
  political influence. The assessor supplies both findings.
- **The difference principle is not tied to a regime type.** Rawls presents it as a principle
  of reciprocity in a property-owning democracy or liberal socialist regime. The engine's
  maximin comparison does not distinguish those regimes from a welfare state or assess the
  background institutions that disperse productive assets.
- **No non-ideal theory.** The engine does not model civil disobedience, just war, transition,
  compensation for past injustice, or the legitimacy of an unjust but stable order.
- **Scope errors are invisible once exact facts are supplied.** The engine trusts the
  assessor's dimension facts. Marking the premises inapplicable is the honest way to report
  an out-of-scope object.
- **Inapplicability still enumerates every required premise.** Because the runner has no
  conditional bindings, an out-of-scope case reports all five premise keys as inapplicable.
  No institutional or economic values are required, but the assessor must mark each binding.
  A future binding condition or a scope-gate engine would reduce this to one marker.
- **A partial-basis verdict names the highest established violation, not necessarily the
  highest that obtains.** When the opportunity finding is false and the first principle is
  unassessed, the engine returns `VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY` and records the first
  principle as missing. A lexically prior liberty violation may also obtain, but it was not
  supplied.
- **The partial hook covers the first principle and fair equality of opportunity only.** A
  fair-value finding is not decisive unless equal basic liberties are supplied true, because a
  lexically prior equal-liberties violation would give a different first-principle verdict. It
  does not decide the difference principle from one index, and it does not infer a principle
  violation from a distribution fact.

## 7. Open questions

- Which primary-goods index should the engine use: income and wealth alone, a composite of
  the five primary goods, or a capability index? The capability critique of primary goods is
  not modeled in this pass.
- Who identifies the feasible alternatives and their compliance with the prior principles,
  and how are contested feasibility assumptions audited?
- Is the `partial_judgment` hook sufficient for lexically prior violations, or should
  readiness itself become conditional? Should a scope gate reduce an out-of-scope object to
  one inapplicability marker rather than five?
- Should the verdict record more detail, such as which specific liberty or opportunity
  dimension failed, or is one member per principle the right granularity?
- Should property-owning democracy or liberal democratic socialism be modeled as an
  institutional form, or is the engine correctly neutral among forms?
- How should an assessor operationalize the fair value of the political liberties: campaign
  finance, party independence, unequal political influence, or a composite index? The current
  premise is a boolean.
- Can fair play or natural duty supply a defensible act-level Rawlsian verdict without
  collapsing into a different tradition?
- How should the engine represent legitimate but unjust institutions, if at all?
- Should public reason or legitimacy ever be a separate engine or verdict, given that the
  1997 article treats them as standards distinct from justice?

## Sources

| Author | Work | Edition / translation | Passages inspected | Status |
| --- | --- | --- | --- | --- |
| Rawls, John | "Justice as Fairness" | *The Philosophical Review* 67(2), April 1958, pp. 164–194 | pp. 164–165 (institutions only; particular actions set aside), p. 167 (every party must gain; judge the system of practices), pp. 178–180 (fair play; not modeled) | Inspected: PDF, OCR, and page images in the research library |
| Rawls, John | *A Theory of Justice* | Excerpt, pp. 3–23, 1971 | p. 3 (justice as first virtue), p. 7 (basic structure as primary subject; particular actions distinguished), p. 12 (veil of ignorance; hypothetical original position), pp. 14–15 (two principles; least advantaged; no aggregation) | Inspected: PDF and OCR excerpt; revised edition separately inspected below |
| Rawls, John | "Justice as Fairness: Political not Metaphysical" | *Philosophy & Public Affairs* 14(3), Summer 1985, pp. 223–251 | pp. 223–224 (political conception; basic structure of a constitutional democracy), p. 227 (two principles with fair equality of opportunity and the least advantaged), p. 228 (first principle priority; principles apply to different parts of the basic structure), p. 232 (basic structure as primary subject), p. 243 (fair index of primary goods) | Inspected: PDF and text |
| Rawls, John | "The Idea of Public Reason Revisited" | *University of Chicago Law Review* 64(3), Summer 1997, pp. 765–807 | pp. 765–767 (public reason belongs to a constitutional democracy; five aspects; constitutional essentials and matters of basic justice; not the background culture or all political discussion), p. 770 (legitimacy and the criterion of reciprocity), p. 776 (reasonable answer to constitutional essentials and matters of basic justice) | Inspected: held PDF, selected sections; licensing unresolved; research use only |
| Wenar, Leif | "John Rawls" | *Stanford Encyclopedia of Philosophy*, revised 3 September 2025 | §§4.1 (basic structure), 4.3 (two principles, lexical priority, difference principle, four economies), 4.4 (primary goods), 4.9 (property-owning democracy and liberal socialism) | Inspected: local HTML copy (secondary source) |
| Quong, Jonathan | "Public Reason" | *Stanford Encyclopedia of Philosophy*, substantive revision 20 April 2022 | §1 (public reason as justifiability to those subject to the rules; distinct from consent and truth), §2 (scope: constitutional essentials and matters of basic justice) | Inspected: local HTML copy (secondary source) |
| Rawls, John | *A Theory of Justice* | Revised edition, Harvard University Press, 1999 | Preface pp. xi–xv (fair value; primary goods; property-owning democracy); §§11–13 (the two principles and their priority); §36 pp. 197–198 (fair value of political liberty) | Inspected: PDF and text companion |
| Rawls, John | *Justice as Fairness: A Restatement* | 2001 | Not inspected; SEP §4.9 summarizes pp. 137–140 | Not held; essential acquisition E2 |
| Rawls, John | *Political Liberalism* | 1993; expanded edition 2005 | Not inspected | Not held; high-value acquisition H1 |

No passage in this table is quoted from an uninspected source. E1 is now held and the
revised edition's fair-value, primary-goods, and property-owning-democracy passages are
inspected. The fuller Restatement account (E2) and *Political Liberalism* remain unread, so
claims that depend on those texts stay preliminary.
