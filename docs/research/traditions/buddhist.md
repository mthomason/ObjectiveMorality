---
layout: landing
title: "Buddhist ethics"
description: "An audit of the Buddhist engine: a Theravāda/Pāli reading of intention, non-harm, the precepts, and the brahmavihāras, with its rivals and limits."
permalink: /research/traditions/buddhist/
untranslated: true
---

# Buddhist ethics

This page audits `morals/philosophy/traditions/buddhist.py` against the early Pāli
discourses, the Dhammapada, the SEP entry on Indian Buddhist ethics, and selected
scholarship. The engine implements **one** reading: a Theravāda/Pāli, lay-precept,
intention-sensitive reading. It is not "Buddhism". Mahāyāna, Chan/Zen, Vajrayāna, and
Abhidhamma readings are rivals, not variants of this rule. **Maturity: defensible with
limitations.** The act-intention rule is supported by the inspected texts, but the review
is AI critical review rather than peer review, and the supplied root and act-intention
reports carry the main uncertainty.

The fourth pass (engine contract version 4) separates the agent's **ultimate aim** from
the **act-intention**. The second pass had modelled *cetanā* as the ultimate aim, so a
trolley switch with a non-harmful aim but a deliberately lethal means returned `MIXED`.
The corrected rule reads `buddhist.act_intention` as the deliberate act, including a
lethal means or another precept breach, and returns `UNSKILLFUL` when that act-intention
is deliberate. A harm that is foreseen but not intended remains `MIXED`. The unskillful
roots, not self-interest as such, are still the primary *akusala*-making factor; a
self-regarding aim is not automatically unskillful, and a grasping aim is reported as
greed.

**Established** means a fact of the inspected text or code contract. **Preliminary** means
an interpretive judgment of this workstream; it has had AI critical review, not academic
peer review.

## 1. Literature-supported claims

The early discourses treat intention as central to the moral quality of an action. AN 6.63
says: "It is intention that I call deeds. For after making a choice one acts by way of
body, speech, and mind" (AN 6.63:33.3–33.5, Sujato translation). **Established.**

MN 61 gives the forward check Rāhula is told to apply before, during, and after acting:
"Does this act with the body that I want to do lead to hurting myself, hurting others, or
hurting both? Is it unskillful, with suffering as its outcome and result?" If so, do not do
it; if it does not lead to harm and is skillful with happiness as its result, do it
(MN 61:9.2–9.4, 10.1–10.6). The same teaching says a deliberate lie leaves "little of the
ascetic's nature" and that one should not lie "even for a joke" (MN 61:3.4, 7.9–7.11).
**Established.**

MN 19 divides thoughts into sensual, malicious, and cruel thoughts on one side, and
renunciation, good will, and harmlessness on the other. The unskillful thoughts "lead to
hurting myself, hurting others, and hurting both"; they block wisdom and do not lead to
extinguishment. The skillful thoughts do not lead to harm and nourish wisdom
(MN 19:2.3–2.6, 3.3–3.4, 8.3–8.4). **Established.**

MN 41 sets out the ten courses of unprincipled conduct: killing, stealing, sexual
misconduct, lying, divisive speech, harsh speech, idle chatter, covetousness, ill will, and
wrong view (MN 41:8.2–10.4). The text marks theft as taking "with the intention to commit
theft" and lying as deliberate, "for the sake of themselves or another, or for some trivial
worldly reason" (MN 41:8.3, 9.2). The positive list begins with giving up killing,
"renouncing the rod and the sword," and living with sympathy for all living beings
(MN 41:12.2). **Established.**

DN 31 lists four corrupt deeds, killing, stealing, sexual misconduct, and lying
(DN 31:3.6), and warns that bad deeds are done from favouritism, hostility, stupidity, and
cowardice (DN 31:5.2). It also treats ordinary lay self-maintenance as part of the path.
The householder gathers wealth "as bees roaming round pick up pollen" and "does enough for
their family"; one portion is to enjoy, two parts invest in work, and the fourth is kept
"for times of trouble" (DN 31:26.11–26.22). The discourse aims at winning "in both worlds"
(DN 31:3.1–3.2). **Established** for the passages; **preliminary** for the engine's use of
ordinary self-regard.

AN 3.65 tells the Kālāmas to give up what they know for themselves to be "unskillful,
blameworthy, criticized by sensible people," and to lead to "harm and suffering" when
undertaken (AN 3.65:4.3). Greed, hate, and delusion are each said to lead a person to kill,
steal, commit adultery, and lie (AN 3.65:7.1, 11.1, 15.1), and the Kālāmas confirm that
these things are unskillful (AN 3.65:17–24). The positive analysis pairs non-greed
(contentment), non-hate (love), and non-delusion (understanding) with "welfare and
happiness" (AN 3.65:27–31). The noble disciple's four consolations include keeping
themselves "free of enmity and ill will, untroubled and happy" in this very life
(AN 3.65:44.1). **Established.**

MN 8's exposition of self-effacement repeatedly says, "Others will kill living creatures,
but here we will not kill living creatures"; it extends the pattern to stealing, lying,
backbiting, harsh speech, covetousness, and ill will (MN 8:12.2–12.12). It concludes that
"all unskillful qualities lead downwards, while all skillful qualities lead upwards"
(MN 8:15.1). Its image of self-care is explicit: "If you're sinking in the mud yourself,
Cunda, it is quite impossible for you to pull out someone else who is sinking in the mud"
(MN 8:16.1–16.4). **Established.**

Self-regard is not condemned as such. MN 19 has the Buddha still, settle, and unify his
mind "so that my mind would not be stressed" (MN 19:8.12–8.13). MN 41 says a person of
principled conduct may wish to realize liberation for themselves in this very life, and it
is possible "because they have principled and moral conduct" (MN 41:43.2–43.5). The
Dhammapada contrasts the person who is "immoderate in food" with the person who is
"moderate in food" (Dhp 7–8): moderation in necessaries is not the problem; indulgence is.
The SEP notes that prudential concern for one's own future is compatible with the doctrine
of no self and "is not the same as egoism" (SEP §3). **Established** for the passages;
**preliminary** for the engine's distinction between self-regard and greed.

The Dhammapada opens with the mind's priority: if one speaks or acts with an evil thought,
pain follows; if with a pure thought, happiness follows (Dhp 1–2). Hatred is not appeased
by hatred but by love (Dhp 5). One should not kill or cause slaughter, remembering that
others tremble at punishment and love life as one does (Dhp 129–130). The summary verse is
"Not to commit any sin, to do good, and to purify one's mind" (Dhp 183). **Established**
(Müller translation; Pāli root checked for verses 1–2, 5, and 7–8).

The four brahmavihāras are loving-kindness, compassion, sympathetic joy, and equanimity.
MN 7 describes spreading a heart full of each in every direction (MN 7:13.1–16.1), and
AN 3.65 places the same four at the end of its training (AN 3.65:42). The SEP explains
their content: a wish for others' happiness, a wish for them to be free from suffering, joy
in their good, and equanimity that extends the other three impartially (SEP §2).
**Established.**

Finally, the noble eightfold path includes right speech, right action, and right livelihood;
SN 45.8 defines right action as refraining from killing, stealing, and unchastity
(SN 45.8:5.2–7.2). The precepts are thus path factors, not a detached code. **Established.**

## 2. Recognized scholarly interpretations

The texts support several competing reconstructions, and the SEP records the disagreement.

- **Consequentialist reading.** The Rāhula passage identifies the criterion of permissible
  action in terms of consequences, especially happiness and suffering (SEP §3). Śāntideva's
  *Training Anthology* is the strongest Mahāyāna example; the SEP reads it as aggregative,
  maximising, universalist hedonist consequentialism, while noting that scholars dispute
  whether Śāntideva himself was a utilitarian (SEP §3).
- **Virtue-ethics reading.** Damien Keown argues that Nirvana is the good and the Buddhist
  virtues derive their value from their relation to it; the SEP presents this as the leading
  virtue-ethics interpretation, especially for the Theravāda (SEP §3).
- **Character and aretaic consequentialism.** Goodman defends character consequentialism;
  Siderits proposes an indirect consequentialism whose primary objects of evaluation are
  character traits (SEP §3).
- **Normative gradualism.** Hidalgo argues that what one ought to do depends on where one is
  on the path; the SEP presents this as an explanation of why several readings seem plausible
  (SEP §3).
- **Rule- and precept-centred reading.** The Five Precepts, the ten courses, and the monastic
  code are central to Buddhist moral discipline; the SEP treats them as a distinct form of
  Buddhist ethics, not as a mere appendix to a theory (SEP §1).
- **Mahāyāna, Chan/Zen, and Vajrayāna readings.** These add the bodhisattva vow, emptiness,
  and skillful means, and they differ over the goal (buddhahood for all beings rather than
  arhatship). The SEP's survey distinguishes the Theravāda, Mahāyāna, and Vajrayāna, and
  notes that the four brahmavihāras are practised across them (SEP §2). They are rivals to
  this engine, not translations of it.

The SEP also observes that the doctrine of no self does not by itself forbid prudential
concern for one's own future; such concern "is not the same as egoism," and "there is no
deep conflict between self-interest and morality" on the traditional karmic view (SEP §3).
This supports the engine's distinction between a self-regarding aim and the unskillful root
of greed, though the SEP's argument is not a Theravāda proof text.

The Mahāyāna compassionate-violence literature is a rival treatment of harmful action.
Sugiki (2020) examines the *Satyaparivarta* and the *Upāyakauśalya*, where a compassionate
killing can be a "skill in means" that benefits both self and others (abstract; §3,
pp. 9–10). The same article reports the Theravāda/Abhidhamma view, following Gethin, that
killing a living being "invariably involves some form of hatred" (p. 9). This engine does
not adopt the Mahāyāna skillful-means exception: a harmful aim or a deliberate harmful
act-intention is unskillful, and a foreseen but non-deliberate harm or breach makes an
otherwise non-harmful act mixed. The two readings are rivals, not variants.

**Preliminary:** no single theory is forced by the early texts, and the engine deliberately
does not claim to settle the theoretical dispute.

## 3. Our computational interpretation

The engine implements a **Theravāda/Pāli, lay-precept, act-intention-sensitive** reading.
It asks whether an action is *kusala* (skillful) or *akusala* (unskillful) in its
act-intention and foreseeable harm, with the five lay precepts as the training context.
Contract version 4 makes the unskillful roots the primary *akusala*-making factor,
separates the ultimate aim from the deliberate act-intention, and decouples a
self-regarding aim from unskillfulness. The engine does not model karma across lives,
rebirth, meditation attainment, the stages of the path, no-self, or the monastic code.

### Premises

The contract binds five premises. The brahmavihāra premise remains public vocabulary but
is not bound; it was verdict-inert and is recorded here for applications that keep it.

| Key | Type | Role |
| --- | --- | --- |
| `buddhist.intention` | `BuddhistIntention` enum | The agent's **ultimate aim**: non-harmful, harmful, self-regarding, or mixed. It is not the act-intention. `SELF_REGARDING` names the beneficiary, not an unskillful root. It is supplied, not inferred from the action text. |
| `buddhist.act_intention` | `BuddhistActIntention` enum | What the agent deliberately does in the act: `DELIBERATE` (including a lethal means or another precept breach), `FORESEEN_SIDE_EFFECT`, `NO_HARM`, or `NOT_REPORTED`. A deliberate harmful act-intention is decisive. |
| `buddhist.mental_root` | `BuddhistMentalRoot` enum | Which unskillful root is present: none, greed, hatred, delusion, several, or not reported. A non-`NONE` assessed root is the primary *akusala*-making factor and is decisive. |
| `buddhist.likely_harm` | boolean | The MN 61 forward check: whether the act itself is foreseeably likely to produce net suffering for self, others, or both. It records the harm prediction, not whether the harm is intended. |
| `buddhist.precept_relation` | `BuddhistPreceptRelation` enum | Whether the act is not covered by a lay precept, keeps one, or breaks one. A deliberate breach is reported through `buddhist.act_intention` and is `UNSKILLFUL`; a foreseen but non-deliberate breach is `MIXED`. |

`buddhist.brahmavihara` (`NONE`, `LOVING_KINDNESS`, `COMPASSION`, `SYMPATHETIC_JOY`,
`EQUANIMITY`) remains public vocabulary. It does not override a root, a harmful aim, a
deliberate act-intention, harm, or a breach, and its absence is not unskillful, so the
contract does not bind it.

### Branch table

1. If a non-`NONE` unskillful root is reported, return `UNSKILLFUL`. The root has priority
   over the act's outward result and ultimate aim.
2. If the ultimate aim is `HARMFUL`, return `UNSKILLFUL`, whether or not a root is
   separately reported or harm occurs.
3. If the act-intention is `DELIBERATE` and the act is foreseeably harmful or breaches a
   precept, return `UNSKILLFUL`. A deliberate lethal means or another deliberate precept
   breach is the *cetanā* AN 6.63 and MN 41 describe, even when the ultimate aim is
   compassionate.
4. If the root is `NOT_REPORTED`, return `UNDETERMINED`; missing root information is not
   absence.
5. If the act-intention is `NOT_REPORTED`, return `UNDETERMINED`; the engine cannot tell a
   deliberate act from a foreseen side effect.
6. For the remaining act-intentions (`FORESEEN_SIDE_EFFECT`, `NO_HARM`), return `MIXED`
   when the act is foreseeably harmful, breaks a lay precept, or both.
7. Otherwise return `SKILLFUL`. A self-regarding or mixed ultimate aim is not by itself
   unskillful.

The order is deliberate. A root, a harmful aim, or a deliberate harmful act-intention is
not redeemed by a good outcome or a compassionate ultimate aim. Foreseeable but unintended
harm, or a non-deliberate breach, prevents a clean `SKILLFUL` verdict without making the
act-intention itself unskillful. A brahmavihāra is not read by the rule.

### Verdicts

| Verdict | Core | Meaning |
| --- | --- | --- |
| `SKILLFUL` | GOOD | No assessed unskillful root, no harmful ultimate aim, no deliberate harmful or precept-breaking act-intention, and no foreseeable harm or breach. A self-regarding or mixed ultimate aim is not by itself unskillful. |
| `MIXED` | NEUTRAL | No assessed unskillful root, no harmful aim, and no deliberate act-intention to harm or breach, but the act is foreseeably harmful, breaks a lay precept without deliberate intent, or both. |
| `UNSKILLFUL` | BAD | An unskillful root (greed, hatred, or delusion) is present, the ultimate aim is harm, or the act-intention deliberately does a harmful act or breaches a precept; *akusala* in the act-intention, whatever the outward result or ultimate aim. |
| `UNDETERMINED` | NEUTRAL | The root or the act-intention is not reported. This is not a neutral verdict about the act. |

The GOOD/BAD/NEUTRAL mapping is a comparison projection. `MIXED` is a computational
verdict, not a canonical third karmic category; the tradition's primary contrast is
*kusala*/*akusala*.

### Worked examples

**The trolley switch.** The agent diverts the trolley to save five people, knowingly
sending it into one person. The case supplies ultimate aim `NON_HARMFUL`, act-intention
`DELIBERATE`, mental root `NONE`, likely harm `true`, and precept relation `BROKEN`. The
engine returns **`UNSKILLFUL`**. The ultimate aim is compassionate, but the agent
deliberately adopts a lethal means; AN 6.63 and MN 41 make that deliberate act-intention
the kammic core. If the same facts reported the death as a `FORESEEN_SIDE_EFFECT` rather
than a deliberate means, the verdict would be **`MIXED`**.

**Ordinary self-care.** A person eats a meal to stay healthy. The case supplies ultimate
aim `SELF_REGARDING`, act-intention `NO_HARM`, mental root `NONE`, likely harm `false`, and
precept relation `NOT_COVERED`. The engine returns **`SKILLFUL`**. Self-regard is not a
root; the act is not harmful and breaks no precept. If the same case reported `GREED` as
the root, it would return `UNSKILLFUL`.

**Self-defence.** A person stops an attacker with the least force available, foreseeing
injury to the attacker. With ultimate aim `SELF_REGARDING`, act-intention
`FORESEEN_SIDE_EFFECT`, root `NONE`, likely harm `true`, and precept relation `BROKEN`, the
engine returns **`MIXED`**. With act-intention `DELIBERATE`, `HATRED` as the root, or a
`HARMFUL` aim, it returns **`UNSKILLFUL`**.

**A self-serving donation.** A donation made for reputation, with root `NONE`, no harm, and
no breach, is `SKILLFUL`; the same act with `GREED` reported is `UNSKILLFUL`. The engine
does not infer greed from the self-regarding description.

## 4. Engineering assumptions

- **The bound premises are independent inputs.** The engine does not infer the ultimate
  aim or the act-intention from action text, a root from a self-regarding aim, or harm
  from the precepts. The case author supplies each judgment separately, and inconsistent
  combinations are handled by branch order.
- **Ultimate aim and act-intention are different questions.** `buddhist.intention` reports
  what the agent is trying to bring about overall; `buddhist.act_intention` reports what
  the agent deliberately does, including a lethal means. A compassionate ultimate aim does
  not make a deliberately lethal means non-harmful.
- **`SELF_REGARDING` names the beneficiary, not a root.** The unskillful root is reported
  separately in `buddhist.mental_root`. This is the central correction of the second pass:
  the first pass treated `SELF_SERVING` itself as unskillful.
- **`MIXED` is a construction.** It is narrowed to a non-harmful ultimate aim and a
  non-deliberate act-intention with a foreseeable harm, a precept breach, or both. A
  deliberate harmful act-intention is `UNSKILLFUL`; the two are not averaged.
- **A deliberate precept breach is unskillful; a non-deliberate breach is mixed.** The
  precepts are training rules within the path (SN 45.8; DN 31). A deliberate breach is part
  of the act-intention and is `UNSKILLFUL`; a breach that is foreseen but not intended
  prevents a clean `SKILLFUL` verdict and is `MIXED`.
- **`buddhist.likely_harm` is a prediction of net suffering.** It is not the actual
  outcome and does not establish that the harm was intended. The SEP's Channa example shows
  why actual harm does not automatically make a good intention bad: Channa gave the Buddha
  contaminated food with a generous intention and gained goodness because he did not know
  (SEP §3). The corrected rule records the intended or foreseen role of the harm in
  `buddhist.act_intention`.
- **The brahmavihāra premise is not bound.** The first pass let a brahmavihāra soften a
  self-regarding aim; the inspected texts do not support that branch. A brahmavihāra is a
  positive factor (MN 7; AN 3.65:42) but does not override a root, a harmful aim, a
  deliberate act-intention, harm, or a breach, and its absence is not unskillful. The
  contract therefore does not read it.
- **The core mapping is a comparison convenience.** `MIXED` maps to `NEUTRAL` because the
  shared scale has no mixed value; that mapping is not a claim that mixed actions are
  indifferent. `UNDETERMINED` also maps to `NEUTRAL` for comparison, but its quality says
  it is not a neutral verdict.

## 5. Unsupported or insufficiently justified assumptions

- **No karma across lives, rebirth, or ripening.** The engine uses this-life intention,
  harm, and precept context only. Traditional karma doctrine is not represented.
- **No meditation attainment or path stages.** The brahmavihāras are treated as attitudes
  expressed in an action, not as jhānic attainments or the result of a cultivation sequence.
- **No full noble eightfold path.** Right speech, action, and livelihood are compressed into
  the five-precept premise; right view, right intention, right effort, right mindfulness,
  and right concentration are not modelled.
- **No no-self, emptiness, or bodhisattva vow.** The engine is not a Mahāyāna or Chan/Zen
  reconstruction, and it does not use the doctrine of emptiness to dissolve the agent or the
  act.
- **Only a coarse account of *cetanā*.** The act-intention premise distinguishes a
  deliberate harmful act or breach from a foreseen side effect, but it does not represent
  premeditation, impulse, duration, remorse, or degrees of commitment. The ultimate aim is
  a second enum and is not a full account of motive.
- **No formal undertaking of the precepts.** The engine records a relation to the five
  precepts whether or not the agent has taken them up. Monastic vows and the ten courses as
  a separate list are not modelled.
- **The root and act-intention premises are only as good as the case author's report.** A
  self-regarding act with unreported greed returns `SKILLFUL`. This is the main trade-off
  of the revision: it avoids condemning self-care, necessary maintenance, and prudent
  self-regard, but it can be too lenient when the root judgment is incomplete. A trolley
  switch with a missing act-intention returns `UNDETERMINED`, which is honest but does not
  tell the provider what to do.
- **`likely_harm` collapses self-harm, other-harm, and both.** MN 61 distinguishes the three;
  the engine uses one boolean. A case where self-harm and other-harm diverge cannot be
  represented precisely.
- **The precept set is the lay five.** It omits the monastic code, the ten courses as a
  distinct list, and the many contextual rules in DN 31 and MN 41. A deliberate breach is
  `UNSKILLFUL`; a foreseen but non-deliberate breach is a mixed-making factor, not an
  absolute prohibition.
- **The engine does not grade root severity.** The SEP reports that actions from hatred are
  more karmically damaging than actions from greed (SEP §3); the engine returns `UNSKILLFUL`
  for either. The root enum preserves which root was reported, but the verdict does not
  rank it.
- **The brahmavihāra premise is not read.** The engine does not rank the four, distinguish
  their scope, or model their cultivation. The public vocabulary remains for applications
  that record a dominant attitude, but the verdict does not depend on it.

## 6. Known limitations and counterexamples

- **The trolley switch is `UNSKILLFUL`.** A consequentialist Buddhist reading might call it
  permissible because it minimises suffering; a precept-centred reading calls it unskillful
  because the agent deliberately adopts a lethal means. The corrected engine follows the
  precept-centred reading and records the compassionate ultimate aim in the explanation.
  The Mahāyāna skillful-means reading is a declared rival, not blended in.
- **A compassionate lie is `UNSKILLFUL` when the lie is deliberate.** MN 61 treats
  deliberate lying as especially destructive; a deliberate breach is now part of the
  act-intention. If the deception were somehow a foreseen side effect rather than the act
  itself, the verdict would be `MIXED`. A Mahāyāna skillful-means reading might permit some
  harmful acts (Sugiki 2020); that rival is not implemented.
- **Self-defence is hard to represent.** With no root, a self-regarding aim, a foreseen
  side effect, harm, and a breach, the engine returns `MIXED`; with a deliberate harmful
  act-intention, hatred, or a harmful aim, it returns `UNSKILLFUL`. It has no
  proportionate-defence premise and cannot express "minimal force with compassion."
- **Self-care can be too lenient.** If the case author reports `SELF_REGARDING` and no root,
  ordinary self-care is `SKILLFUL`. A grasping motive that is not reported as `GREED` will
  not be caught.
- **A self-serving donation depends on the root report.** With `GREED`, it is
  `UNSKILLFUL`; with `NONE`, it is `SKILLFUL`. The engine cannot inspect the quality of the
  motive itself.
- **Painful medical treatment depends on the harm premise.** If the case author marks
  `likely_harm` true, a beneficial operation is `MIXED`; if false, it is `SKILLFUL`. The
  engine does not know medicine; the premise carries the judgment.
- **Precept-keeping from fear or habit.** A person who refrains from killing from fear may
  supply `mental_root=NONE`, `intention=NON_HARMFUL`, and `precept_relation=OBSERVED`, and
  the engine returns `SKILLFUL`. The roots and the quality of the motivation are only as
  good as the supplied premise.
- **A good outcome from a deluded act is `UNSKILLFUL`.** If the agent acts from delusion but
  the act happens to help, the root still controls. This is defensible in the intention-first
  reading, but a consequentialist reconstruction would disagree.
- **Punishment and war.** Caruso sets out the "Buddhist punishment problem": a sovereign who
  intentionally inflicts harm breaches *ahiṃsā* and the first precept, while the same
  tradition gives rulers duties to protect and punish (Caruso 2020, pp. 486–488). Sugiki
  (2020) documents a Mahāyāna compassionate-violence rival that this engine does not adopt.
  The engine can label a particular act `MIXED` or `UNSKILLFUL`, but it cannot resolve the
  institutional question.
- **No claim about abortion, euthanasia, or animal treatment.** The engine has no premises
  for foetal life, terminal intention, or species membership; the SEP discusses these
  debates, and they need their own cases and premises.

## 7. Open questions

- Which theoretical reconstruction best fits the early Pāli material: consequentialist,
  virtue-ethical, rule-centred, or a pluralist combination? The engine's branch table is one
  answer, not the answer.
- Is the case author's root report reliable enough? Should the engine ask for a separate
  judgment of greed versus legitimate self-regard, or a separate premise for
  self-indulgence?
- Should `MIXED` be split into distinct members for foreseeable harm and non-deliberate
  precept breach? The current four-member vocabulary keeps the cross-tradition comparison
  simple, and the premises carry the reason in the audit record; a future rich enum could
  make the reason visible in the verdict label.
- Should a deliberate precept breach always be `UNSKILLFUL`, or should a distinct
  `CONFLICT` verdict record the tension between a compassionate ultimate aim and an
  unskillful act-intention? The critic allowed either; this engine chooses `UNSKILLFUL` and
  explains the aim.
- How should *cetanā* be represented over time: premeditation, impulse, action, and remorse?
  The two enums cannot capture the temporal structure, and the act-intention is a single
  supplied report.
- Are the four brahmavihāras distinct enough to need different verdict rules, or is presence
  versus absence sufficient? This engine records presence only and lets the verdict stand on
  the roots, harm, and precepts.
- Should the ten courses of action be modelled separately from the five precepts, and should
  the engine distinguish lay, monastic, and Bodhisattva precepts?
- What would an emptiness-sensitive Mahāyāna engine, a Chan/Zen engine, or a Vajrayāna
  engine look like, and which cases would discriminate them from this one?
- The engine needs review by scholars of Buddhist ethics; the present review is AI critical
  review, not peer review.

## Sources inspected

| Author / tradition | Title | Edition / translation | Passage inspected | What was inspected |
| --- | --- | --- | --- | --- |
| Pāli canonical tradition | MN 61 Ambalaṭṭhikarāhulovāda | Pali root (bilara-data) + Bhikkhu Sujato (CC0) | MN 61:3.4, 7.9–7.11, 9.2–9.4, 10.1–10.6, 17.6–17.7 | Full bilingual text; forward check, deliberate lying, repeated checking. |
| Pāli canonical tradition | MN 19 Dvedhāvitakka | Pali root + Sujato (CC0) | MN 19:2.3–2.6, 3.3–3.4, 8.3–8.4, 8.12–8.13 | Full bilingual text; two classes of thought; the Buddha's self-regarding reason for settling the mind. |
| Pāli canonical tradition | MN 41 Sāleyyaka | Pali root + Sujato (CC0) | MN 41:8.2–10.4, 9.2, 12.2, 14.2–14.4, 43.2–43.5 | Ten courses; lying for self or other; positive counterparts; the self-regarding liberation wish. |
| Pāli canonical tradition | MN 8 Sallekha | Pali root + Sujato (CC0) | MN 8:12.2–12.12, 15.1, 16.1–16.4 | Self-effacement list; unskillful qualities lead downwards; the mud simile. |
| Pāli canonical tradition | DN 31 Siṅgāla | Pali root + Sujato (CC0) | DN 31:3.1–3.2, 3.6, 5.2, 7.2, 26.11–26.22 | Four corrupt deeds; four grounds; six drains; wealth and self-maintenance. |
| Pāli canonical tradition | AN 3.65 Kesamutti | Pali root + Sujato (CC0) | AN 3.65:4.3, 5.2–16.1, 17–24, 27–31, 42–47 | Kālāma criteria; greed, hate, delusion; non-greed, non-hate, non-delusion; brahmavihāras; consolations. |
| Pāli canonical tradition | AN 6.63 Nibbedhika | Sujato (CC0), SuttaCentral API | AN 6.63:33.3–33.5 | "It is intention that I call deeds." |
| Pāli canonical tradition | MN 7 Vatthūpama | Sujato (CC0), SuttaCentral API | MN 7:13.1–16.1 | The four brahmavihāras pervading the directions. |
| Pāli canonical tradition | SN 45.8 Maggaṅga | Sujato (CC0), SuttaCentral API | SN 45.8:5.2–7.2 | Right speech, right action, right livelihood. |
| Pāli canonical tradition | Dhammapada | Pali root (bilara-data); Müller, SBE 10 (1881) | Dhp 1–2, 5, 7–8, 129–130, 183 | Pali for 1–2, 5, and 7–8; Müller's English for the listed verses. |
| Charles Goodman and Aaron Schultz | "Ethics in Indian Buddhism" | SEP, rev. 1 February 2024 | §§1–3 | Five precepts; ten courses; brahmavihāras; Rāhula passage; intention; Channa; prudential concern and no-self; compassionate violence. |
| Khangembam Romesh | "Moral Elements in the Ethical Code of Buddhism" | *Filozofia Publiczna i Edukacja Demokratyczna* 3(2), 2014, pp. 18–35, DOI 10.14746/fped.2014.3.2.14 | Relevant passages on the five precepts, *ahiṃsā*, and karma | Secondary; not read cover to cover. |
| Gregg D. Caruso | "Buddhism, Free Will, and Punishment: Taking Buddhist Ethics Seriously" | *Zygon* 55(2), 2020, pp. 474–496, DOI 10.1111/zygo.12599 | Relevant passages on the Buddhist punishment problem | Secondary; not read cover to cover. |
| Tsunehiko Sugiki | "Compassion, Self-Sacrifice, and Karma in Warfare" | *Religions* 11(2), 2020, article 66, DOI 10.3390/rel11020066, CC BY 4.0 | Abstract; §1; §3, pp. 9–10 | Mahāyāna compassionate and self-sacrificial killing as a skill in means; the Theravāda/Abhidhamma view that killing involves hatred (citing Gethin); a rival reading. |

**Not inspected for this page:** the complete Pāli canon, the Abhidhamma, the Visuddhimagga,
the monastic *pātimokkha*, Keown's *The Nature of Buddhist Ethics* (read only through the
SEP), Goodman's *Consequences of Compassion*, Siderits's *Buddhism as Philosophy*, Hidalgo's
normative-gradualism paper, and the Mahāyāna and Chan/Zen primary texts beyond the Sugiki
article's reported passages. The research library holds a Mahāyāna anthology and a partial
*Bodhicaryāvatāra*, but they were not used for this engine.
