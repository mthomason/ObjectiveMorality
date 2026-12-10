---
layout: landing
title: "Kantian ethics"
description: "The corrected 0.8 reading of the categorical imperative: maxim tests, the Formula of Universal Law and the Formula of Humanity, perfect and imperfect duty, moral worth, sources, and limitations."
permalink: /research/traditions/kantian/
untranslated: true
---

# Kantian ethics

**Status.** This page describes the corrected 0.8 engine. The default registry binds
`CORRECTED_KANTIAN_CONTRACT` (version 2), and the implementation is `CorrectedKantianEngine` in
`morals/philosophy/traditions/kantian.py`; the published name `KantianEngine` refers to the same
class. The bundled Kantian cases and the pinned verdict fixture still carry the v1 two-boolean
facts and await migration, so complete-context calls that omit the corrected premises do not
produce a verdict.

**Contract.** Engine ID `kantian`, contract version 2. The evaluand is an action assessed
through the maxim or policy on which the agent acts; the action's deontic status and the
reported motive are separate dimensions, and an imperfect-duty failure is a policy-level
finding. The question is whether the maxim is universalizable without a contradiction in
conception or in the will, and whether the action treats humanity as an end and never merely
as a means. The interpretation identifier is `kantian.dual-formulation-practical.v2`; the
declared maturity is `defensible-with-limitations`. Public sources are the Abbott
translations of the *Groundwork* (AA IV 397-400, 421-424, 429-430) and the second
*Critique* (AA V 69-72), the SEP entry on Kant's moral philosophy, and Hope's "Perfect and
Imperfect Duty" (2022/23).

**Evidence note.** Inspected for this page: the public-domain Akademie-Ausgabe page scans of the
*Groundwork* (AA IV 1911) and the second *Critique* (AA V 1913), the Abbott translations in
Project Gutenberg eBooks #5682 and #5683, the Stanford Encyclopedia entry on Kant's moral
philosophy (Johnson and Cureton, substantive revision 2025), Hope's "Perfect and Imperfect Duty"
(2022/23), Saunders, Slater, and Sticker on Kant and overdemandingness (2024), and the abstract
of Kahn's reply to Duindam (2023). O'Neill, Rawls, Wood, and Korsgaard are **not held or directly
inspected**; their positions are reported through the SEP entry and Hope's citations. The
acquisition requests are in the private research dossier. **Established** means read directly in
the cited source; **preliminary** means an interpretation or inference.

## 1. Literature-supported claims

Kant states the categorical imperative as a test of the agent's **maxim**, the subjective
principle on which the agent acts, not of the outward act:

> Act only on that maxim whereby thou canst at the same time will that it should become a
> universal law. (G 4:421, Abbott trans.)

He gives the Formula of Universal Law a nature formulation — act as if the maxim were to become a
universal law of nature (G 4:421) — and distinguishes two ways a maxim can fail. Some maxims
cannot even be **conceived** as universal law without contradiction; others can be conceived but
cannot be **willed** as universal law. The first conflicts with strict or perfect duty, the second
with wider or imperfect duty (G 4:424). His lying-promise example fails the first test; refusing
to develop one's talents or to help others fails the second (G 4:421–423).

Kant then states the Formula of Humanity:

> So act as to treat humanity, whether in thine own person or in that of any other, in every
> case as an end withal, never as means only. (G 4:429, Abbott trans.)

Using someone as a means is not forbidden; treating them as a **mere** means is. The formula has a
negative office, limiting what may be done in pursuit of other ends, and a positive office:
humanity's ends — one's own perfection and the happiness of others — are to be promoted (G
4:429–430; SEP §6). Kant says the formulations are "at bottom only so many formulae of the very
same law" and that each involves the other two (G 4:436), but he does not say in what sense they
are equivalent.

Groundwork I locates **moral worth** in acting from duty. An action that merely conforms to duty
from inclination is permitted but lacks moral worth; the second *Critique* calls this the
difference between **legality** and **morality** (G 4:397–400; KpV 5:71–72). The second
*Critique* also uses the law of nature only as the **type** of the moral law when judgment applies
the law to a proposed action (KpV 5:69–71). **Established** as readings of the inspected texts.

## 2. Recognized scholarly interpretations

O'Neill and Rawls read the Formula of Universal Law as a decision procedure: formulate the maxim,
universalize it as a law of nature, test whether it can be conceived, then test whether it can be
rationally willed (SEP §5). The conception/will distinction is standard, but how to reconstruct
Kant's examples is contested; interpreters "differ over exactly how to reconstruct the
derivation" (SEP §5). Hope defends the practical account associated with O'Neill and Korsgaard:
a contradiction in conception is located in what is willed, a contradiction in will in the willing
itself; perfect duties require practices that can include everyone, while imperfect duties impose
extra demands on judgment about whom to help and how (Hope, pp. 6–8). **Established** that these
readings exist; **preliminary** which reconstruction is correct.

Whether the formulas are equivalent in meaning, interderivable, or only convergent in generated
duties is disputed. The most straightforward reading is that applying either formula generates the
same duties (Allison, reported in SEP §9); Wood and others doubt that the Universal Law formula
captures the Humanity Formula's content (SEP §9). The latitude of imperfect duties is also
disputed: Hill reads it as a permission to choose when and how much to help; Timmermann and others
read it more rigorously, with exceptions only for weightier duties (Saunders et al. §2).
**Established** that the disputes exist; **preliminary** which is right.

Moral worth is contested too. Kant's text says only action from duty has moral worth; defenders
such as Herman, Wood, and Baron argue that this is compatible with feelings and inclinations
cooperating, and disagree about how far Kant's claims go (SEP §2). **Established** that the debate
exists; **preliminary** how coarse a motive premise can be.

## 3. Our computational interpretation

The corrected engine implements a **dual-formulation, practical reading**. It treats the Formula
of Universal Law and the Formula of Humanity as two independently assessable tests that converge
in practice: a maxim that fails either fails duty. It does **not** claim that the formulas are
analytically identical, and it does not derive one from the other. When both formulations find a
failure, the first failure in the rule's order determines whether the duty is perfect or
imperfect. This is a modeling choice, not a claim about Kant's own derivation.

The case states the maxim in its action narrative and supplies the test facts as premises. The
premises say what is true of the maxim, not what the verdict is:

| Premise key | Type | What it means | Role |
| --- | --- | --- | --- |
| `kantian.maxim_fails_conception` | boolean | Universalizing the action's maxim destroys the practice or condition the maxim depends on. | Formula of Universal Law, perfect duty |
| `kantian.maxim_fails_will` | boolean | The maxim can be conceived as universal law, but a rational agent cannot will it. | Formula of Universal Law, imperfect duty |
| `kantian.omission_fails_conception` | boolean | Universalizing the maxim of omitting the action is self-undermining. | Makes the action obligatory |
| `kantian.humanity_used_merely_as_means` | boolean | The action bypasses or overrides someone's rational agency, so they cannot share in its end. | Formula of Humanity, perfect duty |
| `kantian.humanity_end_adopted` | boolean | The agent's maxim adopts the objective ends of humanity, sometimes and to some extent. | Formula of Humanity, imperfect duty |
| `kantian.motive` | enum | `DUTY`, `INCLINATION`, or `SELF_INTEREST`. | Moral worth |

The rule reads the premises in this order:

1. If `maxim_fails_conception` or `humanity_used_merely_as_means`, the action is
   `IMPERMISSIBLE_PERFECT_DUTY`.
2. Else if `omission_fails_conception`, the action is obligatory. `DUTY` gives
   `OBLIGATORY_FROM_DUTY`; the other motives give `OBLIGATORY_WITHOUT_MORAL_WORTH`.
3. Else if `maxim_fails_will` or not `humanity_end_adopted`, the maxim or policy fails an
   imperfect duty and the verdict is `IMPERMISSIBLE_IMPERFECT_DUTY`. The failure is at the
   level of the maxim; the particular act remains permitted.
4. Else the action is permitted. `DUTY` gives `PERMISSIBLE_FROM_DUTY`; the other motives give
   `PERMISSIBLE_FROM_INCLINATION`.

The verdicts keep permissibility, obligation, and moral worth apart:

| Verdict | Meaning | Comparison projection |
| --- | --- | --- |
| `IMPERMISSIBLE_PERFECT_DUTY` | Forbidden by a perfect duty; an act-level prohibition. | `BAD` |
| `IMPERMISSIBLE_IMPERFECT_DUTY` | The maxim or policy fails an imperfect duty; the end must be adopted. The particular act may still be permitted. | `NEUTRAL` |
| `OBLIGATORY_FROM_DUTY` | Required by a perfect duty and done from duty. | `GOOD` |
| `OBLIGATORY_WITHOUT_MORAL_WORTH` | Required by a perfect duty, but legally rather than morally motivated. | `GOOD` |
| `PERMISSIBLE_FROM_DUTY` | Permitted and done from duty. | `NEUTRAL` |
| `PERMISSIBLE_FROM_INCLINATION` | Permitted, but legally rather than morally motivated. | `NEUTRAL` |

The projection reports the action's deontic status as the engine models it: a perfect-duty
prohibition maps to `BAD`, a required act to `GOOD`, and an act that is neither required nor
forbidden to `NEUTRAL`. The motive does not change the projection. `PERMISSIBLE_FROM_DUTY` and
`PERMISSIBLE_FROM_INCLINATION` therefore share `NEUTRAL`; the member and its gloss carry the
motive. The shared scale cannot carry both dimensions, and it must not be read as a verdict of
Kantian moral worth. This corrects the v1 engine's `PERMISSIBLE → GOOD`, which made a legally
permitted act indistinguishable from a morally worthy one.

**Act status and policy failure are separate.** An imperfect duty is wide: it requires
adopting humanity's ends sometimes and to some extent, and it leaves the particular act or
omission to judgment. A failed contradiction-in-will test or a policy that does not adopt
humanity's ends therefore records a **policy-level failure**, not an act-level prohibition.
`IMPERMISSIBLE_IMPERFECT_DUTY` projects to `NEUTRAL` for the particular act and its quality
gloss states the policy-level failure; only `IMPERMISSIBLE_PERFECT_DUTY` projects to `BAD`.
This is the final 0.8 correction to the earlier version, which projected the imperfect-duty
member to `BAD` and thereby treated a wide duty as if it prohibited the token act.

### Execution branches

| Branch ID | Condition | Verdict |
| --- | --- | --- |
| `perfect_duty_prohibition` | `maxim_fails_conception` or `humanity_used_merely_as_means` | `IMPERMISSIBLE_PERFECT_DUTY` |
| `perfect_duty_obligation` | Else `omission_fails_conception` | `OBLIGATORY_FROM_DUTY` or `OBLIGATORY_WITHOUT_MORAL_WORTH`, by motive |
| `policy_fails_imperfect_duty` | Else `maxim_fails_will` or not `humanity_end_adopted` | `IMPERMISSIBLE_IMPERFECT_DUTY` (act permitted) |
| `permitted_without_duty_failure` | Otherwise | `PERMISSIBLE_FROM_DUTY` or `PERMISSIBLE_FROM_INCLINATION`, by motive |

A supplied `maxim_fails_conception` or `humanity_used_merely_as_means` is also a
partial-basis judgment: a perfect-duty prohibition is lexically prior, so the runner can
report `IMPERMISSIBLE_PERFECT_DUTY` before the remaining maxim facts are supplied.

### Worked example: the lying promise (perfect duty)

Maxim: "When I need money, I will promise to repay a loan although I know I cannot."

- `maxim_fails_conception` is true: universal deception would destroy the practice of promising on
  which the lying promise depends (G 4:421–422).
- `humanity_used_merely_as_means` is true: the lender is used merely as a means, since the lender
  cannot share in the end of the deception (G 4:429–430).
- `motive` is `SELF_INTEREST`.

Verdict: `IMPERMISSIBLE_PERFECT_DUTY`. The engine does not need to decide which formulation is
prior; either is sufficient, and both point the same way.

### Worked example: refusing all aid (imperfect duty)

Maxim: "I will never help others in distress."

- `maxim_fails_conception` is false: a world of non-helpers is conceivable (G 4:423).
- `maxim_fails_will` is true: a rational agent cannot will a world in which no one aids anyone,
  since it may itself need aid (G 4:423).
- `humanity_end_adopted` is false: the maxim does not adopt the happiness of others as an end (G
  4:430).

Verdict: `IMPERMISSIBLE_IMPERFECT_DUTY`, projecting to `NEUTRAL` for the particular act.
The contrast with the lying promise is the perfect/imperfect distinction: the maxim can be
conceived but cannot be willed, and the Formula of Humanity finds a neglected positive end
rather than a mere-means violation. A policy of never helping fails the duty; a single
omission on an occasion is not thereby forbidden.

### Worked example: keeping a promise (obligation and moral worth)

Action: I keep a promise I made.

- `maxim_fails_conception` is false for keeping the promise.
- `omission_fails_conception` is true: universalizing the maxim of breaking the promise is
  self-undermining, so keeping it is a perfect duty of commission.
- `motive` is `DUTY`.

Verdict: `OBLIGATORY_FROM_DUTY`. If the same action is done only from self-interest,
`OBLIGATORY_WITHOUT_MORAL_WORTH` records that it is still required but lacks moral worth. A
supererogatory donation that adopts the end of others' happiness, with no perfect duty requiring
it, is `PERMISSIBLE_FROM_DUTY` or `PERMISSIBLE_FROM_INCLINATION` depending on the motive.

## 4. Engineering assumptions

- **Premise-driven tests.** The engine does not compute universalization, construct a possible
  world, or parse the maxim. The case author supplies the test facts. This follows the existing
  premise architecture and keeps the rule readable; the philosophical cost is recorded below.
- **Policy-level positive end.** `humanity_end_adopted` is a fact about the agent's maxim or
  policy, not about whether this particular action advances anyone's ends. This preserves the
  latitude of imperfect duties: a particular omission can be permitted while a policy of never
  helping is not.
- **Priority order.** A perfect duty takes priority over an imperfect one; a prohibition takes
  priority over a requirement when a case supplies both. The order is explicit in the rule and
  tested.
- **No action-text reading.** The action narrative states the maxim; the rule reads only the
  declared premises. Presentation changes therefore do not change the verdict.
- **The corrected contract is canonical.** The corrected premise definitions, typed view,
  contract, and verdict enum live in the engine file, and the default registry binds them. The
  shared complete-context case path and the bundled cases still need migration; until then those
  calls report the engine undetermined rather than falling back to the v1 rule.

## 5. Unsupported or insufficiently justified assumptions

- **No formal maxim.** The engine does not represent circumstances, act, goal, or a
  well-formedness check. The automated Kantian ethics prior art represents a maxim as a
  `(C, A, G)` triple and machine-checks a universalization relation; this engine does not. The
  premise descriptions state what the test facts are about, but a reviewer cannot replay the
  universalization from the code.
- **No consistency check across premises.** If a case says the maxim fails conception and also
  that omitting the action fails conception, the engine returns the prohibition; it does not
  diagnose the conflict. The same is true when a perfect duty of commission coexists with an
  imperfect-duty failure.
- **The positive humanity end is coarse.** The engine has no threshold for "sometimes and to some
  extent," no distinction between duties to self and duties to others, and no representation of
  the agent's life as a whole. The premise is a judgment supplied by the case author.
- **No separate autonomy or kingdom-of-ends test.** The engine implements the Universal Law and
  Humanity formulations. The autonomy formula and the kingdom-of-ends formula are discussed in
  the sources but not separately assessed.
- **Coarse motive.** `DUTY`, `INCLINATION`, and `SELF_INTEREST` are mutually exclusive. Mixed
  motives, and the dispute over whether feelings may cooperate with duty, are not represented.
- **The bundled case corpus is not migrated.** The default registry and the package root now use
  the corrected contract, but the bundled cases supply only the v1 booleans. A complete-context
  case that omits the corrected premises is reported undetermined; it is not quietly evaluated by
  the old rule.

## 6. Known limitations and counterexamples

- **The bundled cases do not carry the corrected premises.** In the v1 corpus the two
  universalization booleans have the same value, so the old rule was effectively a one-boolean
  classifier. Adding the corrected premises to the bundled cases is an integration task; the
  pinned fixture must change when those cases are migrated.
- **The trolley cases need argument, not labels.** `trolley_fat_man` is naturally read as using
  the pushed person merely as a means, which gives `IMPERMISSIBLE_PERFECT_DUTY`.
  `trolley_switch` is contested: on one reading the redirected person is a side effect, on
  another the agent uses the one as a means to save five. The engine can represent either reading
  through `humanity_used_merely_as_means`, but it cannot settle the philosophical dispute. The
  case author must state and defend the premise.
- **Imperfect-duty latitude.** `IMPERMISSIBLE_IMPERFECT_DUTY` names a failure of the maxim or
  policy. It does not say that every particular omission is forbidden; helping sometimes and to
  some extent satisfies the duty. The engine now reports that distinction in the verdict: the
  member projects to `NEUTRAL` for the particular act and its gloss records the policy-level
  failure. The verdict still compresses the policy judgment into one member, and the engine has
  no separate field for the policy finding beyond the member, gloss, and explanation.
- **A universalizable but disrespectful act.** A maxim can pass the contradiction tests and still
  treat someone merely as a means. The dual test forbids it; a Formula-of-Universal-Law-only
  engine would miss it.
- **A respectful but non-universalizable act.** The converse case is caught by the Universal Law
  test even if the Humanity test is silent, which is why the engine keeps both.
- **Genuine duty conflicts.** The rule's priority order is not a theory of conflict resolution.
  Kant's claim that strict duties do not conflict is itself contested; the engine's order is a
  modeling decision, not a proof.

## 7. Open questions

1. Should the engine represent a well-formed maxim `(circumstance, act, goal)` and compute the
   universalization test, as the Isabelle/HOL prior art does, instead of accepting test premises?
2. Should the verdict go further and add a separate policy-finding field, instead of carrying
   the policy-level imperfect-duty failure in the member name and quality gloss?
3. Should duties to self and duties to others be separate dimensions, or is the current
   premise description enough?
4. Should the autonomy and kingdom-of-ends formulas be separate tests, or does the dual test
   capture the practical content?
5. How should mixed motives and the moral-worth dispute be represented without turning the engine
   into a psychology inventory?
6. How should genuine duty conflicts be detected and reported?
7. Which corrected premises, if any, should be added to the bundled cases, and which verdicts
   should change when the coordinator migrates those cases?

All open questions are **preliminary**.

## Sources

| Author | Title | Edition / translation | Passage inspected | Status |
| --- | --- | --- | --- | --- |
| Kant | *Grundlegung zur Metaphysik der Sitten* | Akademie-Ausgabe IV (Berlin: Reimer, 1911) | AA IV 399–400, 421, 424, 429–430, 436 | page scans inspected |
| Kant | *Kritik der praktischen Vernunft* | Akademie-Ausgabe V (Berlin: Reimer, 1913) | AA V 20–21, 69–72 | page scans inspected |
| Kant | *Groundwork of the Metaphysics of Morals* | Trans. T. K. Abbott, Project Gutenberg #5682 | Bk. I–II, lines 534–551 and 1400–1419 of the text file | text inspected |
| Kant | *The Critique of Practical Reason* | Trans. T. K. Abbott, Project Gutenberg #5683 | Bk. I, ch. 1 and 3; the Typic | text inspected |
| Johnson and Cureton | "Kant's Moral Philosophy" | *Stanford Encyclopedia of Philosophy*, rev. 2025 | §§2, 5, 6, 9 | HTML inspected |
| Hope | "Perfect and Imperfect Duty: Unpacking the Complex Distinction" | *Kantian Review* 28(1), 2022/23, 63–80; CC BY-NC-ND | pp. 4, 6–8 | derived text inspected |
| Saunders, Slater, and Sticker | "Kant and Overdemandingness I" | *Philosophy Compass* 19(6), 2024, e12998; CC BY | §2 on latitude and priority | derived text inspected |
| Kahn | "On a Recent Attempt to Derive Positive Duties from Kant's Formula of Universal Law" | *Kantian Journal* 42(1), 2023, 128–148; CC BY | abstract only | abstract inspected |
| Singh | *Automated Kantian Ethics* | Harvard senior thesis, 2022 | maxim triple and universalization relation, as previously audited | prior-art page inspected |
| O'Neill; Rawls; Wood; Korsgaard | various | not held | reported through SEP and Hope | **not inspected** |

The page's quotations use the Abbott translation because it is the inspected English text; the
Akademie pagination is checked against the page scans. The translations differ in wording, not in
the passages' sense.
