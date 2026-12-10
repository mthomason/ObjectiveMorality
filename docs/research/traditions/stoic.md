---
layout: landing
title: "Stoic ethics"
description: "An audit of the Stoic engine: virtue as the only good, preferred indifferents, the dichotomy of control, perfect understanding, oikeiosis, and where the computational reading falls short."
permalink: /research/traditions/stoic/
untranslated: true
---

# Stoic ethics

The Stoic engine returns `RIGHT_ACTION`, `APPROPRIATE_ACTION`, `WRONG_ACTION`, or
`OUTSIDE_CONTROL`. Is that procedure Stoic? Yes in inputs and vocabulary, partly in decision
procedure: it keeps virtue as the only good, the distinction between a right action
(`katorthōma`) and an appropriate action (`kathēkon`), the dichotomy of control, and
`oikeiōsis` as an action-level demand. It replaces the sage's situated understanding with six
supplied facts and a fixed rule, and it requires a case-author report of the sage's perfect
understanding before it calls a fitting selection a right action. It does not model the
person-level all-or-nothing doctrine of virtue, the full theory of the passions, or the
developmental stages of `oikeiōsis`. The honest description is a **Stoic action-classifier**,
not a model of the Stoic sage. `STOIC_CONTRACT` is version 3, with maturity **defensible**.
**Preliminary.**

Two classification corrections matter. First, an event outside the agent's control is not a
moral verdict: `OUTSIDE_CONTROL` reports that the question of a virtuous use of an indifferent
does not arise, and its judgment status is `INAPPLICABLE`. Second, an appropriate action
(`kathēkon`) is a fitting act and projects to the shared `GOOD` value; only the
tradition-specific verdict distinguishes it from the sage's right action (`katorthōma`).

The default registry binds `STOIC_CONTRACT` (version 3). The bundled cases and the pinned
verdict fixture still carry the version 1 facts and await migration.

## 1. Literature-supported claims

The Stoics hold that virtue is the only good and vice the only bad; health, wealth,
reputation, pleasure, life, and their opposites are *indifferents* with respect to happiness
(Durand 2023, §4.3; Kamtekar 2025, §2.1; Marcus Aurelius, *Meditations* 6.41, trans. Long).
Among indifferents, some are preferred (`proēgmena`) as according to nature and some
dispreferred; the virtuous agent selects the preferred in ordinary circumstances, but with
reservation (`hupexairesis`), not as a condition of happiness (Durand 2023, §4.3–4.4;
Epictetus, *Discourses* 2.5.1 and 2.5.6, trans. Long).

The Stoics distinguish an *appropriate action* (`kathēkon`), for which there is a reasonable
justification and which both fools and the wise can perform, from a *right action*
(`katorthōma`), which is done from understanding and is the act of the wise person
(Kamtekar 2025, §2.1, citing Arius Didymus 8; Vogt 2024, §4.1). Virtue is the perfected
condition of reason and is identified with knowledge; it is all-or-nothing, and only the
sage possesses it fully (Durand 2023, §4.2; Siscoe 2020, §1.1).

Epictetus's dichotomy of control holds that our own acts of assent, impulse, desire, and
aversion are in our power, while body, property, reputation, and office are not (Graver
2025, §4.3–4.4; Epictetus, *Encheiridion* 1, trans. Long). Passions are false value
judgments: the passionate agent assents to the impression that an indifferent is itself good
or bad, and correcting the judgment corrects the feeling (Durand 2023, §4.7; Graver 2025,
§4.5; Marcus Aurelius, *Meditations* 4.3 and 8.47, trans. Long). The sage is not an
unfeeling statue: the Stoics recognize good feelings (`eupatheiai`) and pre-emotions
(`propatheiai`) that occur without assent (Durand 2023, §4.7; Vogt 2024, §3.2).

`Oikeiōsis` begins in self-preservation and develops into concern for others, widening
through household, city, and humanity; justice is the social development of this concern
(Durand 2023, §4.5–4.6; Kamtekar 2025, §3; Fontoura 2022). The ideal is cosmopolitan: all
rational beings are fellow-citizens of one universal city (Durand 2023, §4.5; Marcus
Aurelius, *Meditations* 4.4, 7.9, and 7.13, trans. Long).

**Established:** the textual claims above are supported by the inspected passages.
**Preliminary:** the selection of this mainstream, Roman-inflected reading as the engine's
interpretation.

## 2. Recognized scholarly interpretations

The school is internally diverse, and the engine does not represent that diversity in its
verdicts.

- **Aristo of Chios** denied that any indifferent is preferred by nature; the mainstream
  Chrysippean line rejected him (Kamtekar 2025, §2.1, citing Sextus). The engine follows the
  mainstream.
- **Middle Stoicism.** Panaetius and Posidonius are associated with developments in
  psychology and ethics, including a disputed move away from psychological monism (Vogt
  2024, §3.1). The engine keeps the monist cognitive account: a passion is a false judgment,
  not the victory of a separate non-rational part.
- **Roman Stoicism.** Seneca develops `voluntas`, distinguishes proto-emotions from full
  emotions, and stresses the difference between appropriate and correct action (Vogt 2024,
  §3.1–3.2, §4.1). Epictetus foregrounds `prohairesis` and the dichotomy of control; Marcus
  foregrounds cosmopolitan justice and the discipline of assent (Graver 2025; Kamtekar
  2025). The engine combines Epictetus and Marcus, with Chrysippus in the background.
- **Contemporary perfectionism.** Siscoe (2020) defends a reading on which only the
  perfectly virtuous sage is truly virtuous and everyone else is vicious. The engine treats
  that as a rival reading and as the source of its most important limitation: an action-level
  verdict cannot certify sagehood.
- **Indifferents.** The SEP records an "epistemic interpretation" on which preferred
  indifferents are selected because, for finite agents, that is the most epistemically
  responsible way of following nature, not because the indifferents are good (Durand 2023,
  §4.3, citing Cooper, Brennan, and Klein). The engine does not adopt this interpretation
  explicitly; its `selection` premise is compatible with either the value or the epistemic
  reading.
- **Oikeiōsis.** The SEP records three disputes: whether the descriptive claims give
  normative guidance, how self-preservation underwrites cosmopolitan justice, and how
  non-rational pursuit is analogous to the sage's attachment to virtue (Durand 2023, §4.6).
  Fontoura (2022) presents the five-stage reading and Hierocles' widening circles, which the
  engine reduces to a binary action-level condition.

## 3. Our computational interpretation

The engine reads six exact premises and returns one of four verdicts. It ignores the action
text, the case label, and the assessment source. It does not read success, utility, or
flourishing.

| Premise key | Type | What it records |
| --- | --- | --- |
| `stoic.action_within_control` | boolean | Whether the item assessed is the agent's own act of assent or choice, rather than an external event or outcome. |
| `stoic.value_judgment` | `CORRECT` / `FALSE` | Whether the agent judges the indifferent at stake to be merely preferred/dispreferred (`CORRECT`) or itself good/bad (`FALSE`). |
| `stoic.selection` | `PREFERRED_ACCORDING_TO_NATURE` / `DISPREFERRED_FOR_VIRTUE` / `DISPREFERRED_WITHOUT_VIRTUE` | What the action selects among indifferent material. |
| `stoic.reservation` | boolean | Whether the agent selects the indifferent with reservation, not staking happiness on the outcome. |
| `stoic.perfect_understanding` | boolean | Whether the action flows from the sage's perfected reason and knowledge of what is good, bad, and indifferent, so that a fitting selection is a right action. A progressor who judges correctly on this occasion without that stable understanding is reported as false. |
| `stoic.concern` | `NO_OTHERS_AFFECTED` / `INCLUDES_ALL_AFFECTED` / `EXCLUDES_SOME_AFFECTED` | Whether the agent's concern extends to everyone affected. |

| Verdict | Stoic term | Core | Gloss |
| --- | --- | --- | --- |
| `RIGHT_ACTION` | `katorthōma` | GOOD | The agent uses the indifferent correctly, with reservation, from the sage's perfect understanding, and with due concern for others. |
| `APPROPRIATE_ACTION` | `kathēkon` | GOOD | The act fits nature and is morally good, but falls short of the sage's right action: the report lacks reservation or the sage's perfect understanding. |
| `WRONG_ACTION` | `hamartēma` | BAD | False valuation, passion, or injustice. |
| `OUTSIDE_CONTROL` | not an act of the agent | NEUTRAL (inapplicable status) | The event is outside the agent's control; the question of a virtuous use of an indifferent does not arise, so this is not a moral verdict. |

### The rule

```text
if not action_within_control:
    return OUTSIDE_CONTROL   # judgment status: INAPPLICABLE, not a moral grade
if value_judgment is FALSE:
    return WRONG_ACTION
if concern is EXCLUDES_SOME_AFFECTED:
    return WRONG_ACTION
if selection is DISPREFERRED_WITHOUT_VIRTUE:
    return WRONG_ACTION
if reservation and perfect_understanding:
    return RIGHT_ACTION
if not reservation:
    return APPROPRIATE_ACTION   # projection: GOOD
return APPROPRIATE_ACTION       # projection: GOOD
```

This is an inline, non-runnable fragment. The full engine is in
`morals/philosophy/traditions/stoic.py`.

### What the rule keeps separate

1. **What the agent controls.** The control premise is about the act, not the outcome. A
   controlled act can be wrong; an uncontrolled event is not thereby right. When the item is
   outside control, the engine reports inapplicability rather than a third moral grade.
2. **What the action expresses.** The value judgment, selection, reservation, perfect
   understanding, and concern are the Stoic determinants of the *use* of an indifferent. The
   perfect-understanding premise reports the sage's perfected reason; it does not certify that
   the agent is a sage.
3. **What is merely preferred.** A preferred indifferent is material for the use, never the
   verdict. The engine has no premise that rewards a preferred outcome.

No premise is named `is_virtuous`, `is_good`, or `is_permitted`. The closest premises are
`value_judgment` and `concern`, which record the agent's judgment and the scope of the
agent's concern. The engine's rule, not a case label, decides the verdict.

### Worked example: the returned wallet

| Case | Control | Judgment | Selection | Reservation | Perfect understanding | Concern | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Returning the wallet because honesty requires it; the owner is included in concern. | true | CORRECT | PREFERRED | true | true | INCLUDES_ALL_AFFECTED | `RIGHT_ACTION` |
| The wallet is returned by a gust of wind; the agent does nothing. | false | CORRECT | PREFERRED | true | true | INCLUDES_ALL_AFFECTED | `OUTSIDE_CONTROL` (inapplicable) |
| Returning the wallet only because the reward is treated as a good. | true | FALSE | PREFERRED | false | false | INCLUDES_ALL_AFFECTED | `WRONG_ACTION` |
| Returning the wallet correctly but clinging to the reward and dreading its loss. | true | CORRECT | PREFERRED | false | true | INCLUDES_ALL_AFFECTED | `APPROPRIATE_ACTION` |
| Returning the wallet correctly and with reservation, but as a progressor without the sage's stable understanding. | true | CORRECT | PREFERRED | true | false | INCLUDES_ALL_AFFECTED | `APPROPRIATE_ACTION` |

The first two rows hold the preferred indifferent constant. The preferred result alone does
not make the action right; only the agent's use of it can. The second row is an
inapplicability finding, not a moral verdict. The third row shows that a controlled, preferred
selection can still be wrong. The fourth and fifth show the `katorthōma` / `kathēkon`
distinction: the act is fitting, but the agent either clings to the outcome (no reservation)
or lacks the sage's perfected understanding. A right action requires both. The appropriate
rows are morally good on the shared scale, but the verdict's gloss says that they fall short
of the sage's act.

## 4. Engineering assumptions

- **Boolean and enum premises.** The engine uses no lists or mappings. It cannot represent
  several affected parties or several indifferents at once.
- **No outcome premise.** Success, utility, and flourishing are absent by design. A
  preferred outcome never makes an action right.
- **No character verdict.** The engine reads a boolean report of the sage's perfected
  understanding, but it does not certify that the agent is a sage or has virtue. A
  `RIGHT_ACTION` is an action-level verdict, not a certificate of sagehood.
- **The control premise is supplied.** The engine has no causal model and does not infer
  control from the action description.
- **The comparison projection.** `RIGHT_ACTION` and `APPROPRIATE_ACTION` → GOOD;
  `WRONG_ACTION` → BAD; `OUTSIDE_CONTROL` → NEUTRAL with judgment status `INAPPLICABLE`. The
  appropriate action is a fitting act, not a morally indifferent one. The projection is a
  comparison aid, not a claim that Stoic ethics is exhausted by GOOD/BAD/NEUTRAL.
- **Action text is ignored.** The engine is invariant under a re-description of the action
  that leaves the six premises unchanged.

## 5. Unsupported or insufficiently justified assumptions

- **The understanding report is unverified.** The tradition ties a right action to the sage's
  stable knowledge. The engine requires `perfect_understanding=true`, but it trusts the case
  author's report: a progressor can receive `RIGHT_ACTION` if the report is wrong. This is the
  largest gap.
- **The understanding report is coarse.** One boolean does not represent the structure of the
  sage's knowledge, its stability across occasions, or the difference between knowing a
  particular and possessing the perfected state.
- **`APPROPRIATE_ACTION` → GOOD.** A fitting act is morally good, but a strict Stoic
  bivalence reading may call the non-sage's act vicious. The GOOD projection is a comparison
  choice, not a certified Stoic claim; the tradition-specific verdict carries the shortfall.
- **Binary concern.** The engine reduces `oikeiōsis` to whether concern includes everyone
  affected. It does not model the developmental stages, widening circles, or positive
  universal benevolence.
- **One value judgment.** The engine collapses the four passion genera, pre-emotions, and
  good feelings into a single `CORRECT`/`FALSE` premise.
- **`OUTSIDE_CONTROL` reports inapplicability.** It is a member of the verdict enum for
  compatibility and audit, but its judgment status is `INAPPLICABLE` and its gloss says the
  moral question does not arise. It is not a third moral grade beside right and wrong.
- **Interpretive premises.** A case author must decide whether a judgment is `CORRECT` or
  `FALSE` and whether concern excludes an affected person. The engine records the assessment
  but cannot validate it.

## 6. Known limitations and counterexamples

- **The progressor's fitting act.** A progressor who judges correctly on one occasion but
  lacks the sage's stable understanding is reported as `APPROPRIATE_ACTION` when the case says
  `perfect_understanding=false`. If the case says true, the engine returns `RIGHT_ACTION`, and
  a strict Stoic may deny that a non-sage performs a `katorthōma` at all. The engine cannot
  verify the report.
- **The fitting act of a fool.** `APPROPRIATE_ACTION` maps to GOOD. A strict bivalence
  reading calls the person vicious; GOOD may overstate the tradition's verdict on the agent
  even though the act is fitting.
- **Pre-emotions.** An involuntary reaction that never receives assent is not a full
  passion. If a case author marks it `FALSE`, the engine returns `WRONG_ACTION`.
- **Several indifferents.** An action that saves one person's life and destroys another's
  property forces a single `selection` value. The engine cannot weigh the trade-off.
- **Partial concern.** The binary `concern` premise cannot represent graded or divided
  concern.
- **Universal benevolence.** The engine forbids excluding an affected person, but does not
  require positive concern for unaffected strangers.
- **Animals, future generations, the cosmos.** The engine assumes human interests and does
  not model the wider Stoic extensions.
- **Physics and providence.** The engine brackets the cosmic city, the universal law of
  Zeus, fate, compatibilism, and piety.
- **Internal diversity.** Aristo, the Middle Stoa, and Seneca's innovations are not
  represented in the verdicts.
- **Sources.** The primary texts are public-domain translations from 1862 and 1888; the
  Epictetus text is OCR with errors. No Greek text or modern monograph was inspected.

## 7. Open questions

1. Can an action-level engine legitimately use `katorthōma` when the sage's understanding is
   only a supplied boolean?
2. Is `GOOD` the right projection for `APPROPRIATE_ACTION`, or should a strict bivalence
   reading project it as `BAD` because the agent is not yet a sage?
3. Should `OUTSIDE_CONTROL` be removed from the verdict enum once compatibility permits, or
   kept as an inapplicability finding with a clearer member name?
4. Should control be an enum (in control, shared, outside) rather than a boolean?
5. Can `oikeiōsis` be modeled developmentally, with Hierocles' circles, without adding
   unsupported machinery?
6. Should preferred/dispreferred status be a separate premise from the action's selection?
7. Should passions be modeled by their four genera, pre-emotions, and good feelings?
8. Does the engine help students explain which fact changed, which premise they changed, and
   why the verdict changed? This needs human novice feedback, not a fabricated claim.

## Is this Stoic?

Stoic in inputs and vocabulary, partly Stoic in decision procedure, and explicitly not a
model of the sage. It keeps the theses that virtue is the only good, that preferred
indifferents are material rather than goods, that a fitting act can fall short of a right
act, that the agent's use of an impression is what is up for assessment, and that justice
demands concern for those affected. It replaces the sage's situated understanding with six
supplied facts and a fixed rule, including a reported perfect understanding, and it reduces the
person-level all-or-nothing doctrine, the passion theory, and the development of `oikeiōsis` to
action-level approximations. A faithful model would need a verified account of the sage's
understanding, a richer account of indifferents and affected parties, a developmental theory of
concern, and a way to represent the sage's universal benevolence without turning the engine
into a maximizer. **Preliminary.**

## Sources inspected

| Author | Title | Edition / translation | Passage | What was inspected |
| --- | --- | --- | --- | --- |
| Marion Durand | "Stoicism" | *Stanford Encyclopedia of Philosophy*, 2023 | §4.2–4.7; §2.8–2.9 | Full entry text from the local SEP snapshot. |
| Margaret Graver | "Epictetus" | *Stanford Encyclopedia of Philosophy*, 2008, rev. 2025 | §4.3–4.7 | Full entry text from the local SEP snapshot. |
| Rachana Kamtekar | "Marcus Aurelius" | *Stanford Encyclopedia of Philosophy*, 2010, rev. 2025 | Introduction; §2.1; §3; §4.2 | Full entry text from the local SEP snapshot. |
| Katja Vogt | "Seneca" | *Stanford Encyclopedia of Philosophy*, 2007, rev. 2024 | §2.2; §3.1–3.2; §4.1 | Full entry text from the local SEP snapshot. |
| Epictetus | *The Discourses, with the Encheiridion and Fragments* | trans. George Long, 1888 | *Encheiridion* 1–2; *Discourses* 1.1, 2.5.1, 2.5.5–6, 2.18.24 | Public-domain OCR text; passages located and read. |
| Marcus Aurelius | *The Thoughts of Marcus Aurelius Antoninus* | trans. George Long, 1862 | *Meditations* 2.1, 4.3, 4.4, 6.41, 7.9, 7.13, 7.14, 7.16, 7.31, 8.47, 8.48, 12.22 | Project Gutenberg text; passages located and read. |
| Robert Weston Siscoe | "Stoic Virtue: A Contemporary Interpretation" | *Philosophers' Imprint* 20(18), 2020 | pp. 1–4, §1.1 | PDF text; used for the perfectionist rival reading. |
| Fernando Fontoura | "Oikeiōsis e Justiça Social" | *Ekstasis* 11(1), 2022 | pp. 264–295 | PDF text; Portuguese with English abstract; used for the stages and Hierocles' circles. |

**Not inspected.** The Greek texts; the Loeb Seneca letters; Stewart's Seneca dialogues;
Diogenes Laertius; the Long selection; Casaubon's Marcus; modern monographs by Brennan,
Graver, Inwood, Klein, Annas, Schofield, and Vogt. The SEP entries cite them; they were not
read for this first pass. The 1948 Higginson Epictetus is licensing-unresolved and was not
used.
