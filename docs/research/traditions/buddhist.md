---
layout: landing
title: "Buddhist ethics"
description: "An audit of the Buddhist engine: a Theravāda/Pāli reading of intention, non-harm, the precepts, and the brahmavihāras, with its rivals and limits."
permalink: /research/traditions/buddhist/
untranslated: true
---

# Buddhist ethics

This page audits `morals/philosophy/traditions/buddhist.py` against the early Pāli
discourses, the Dhammapada, the SEP entry on Indian Buddhist ethics, and two open-access
studies. The engine implements **one** reading: a Theravāda/Pāli, lay-precept,
intention-sensitive reading. It is not "Buddhism". Mahāyāna, Chan/Zen, Vajrayāna, and
Abhidhamma readings are rivals, not variants of this rule.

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
theft" and lying as deliberate (MN 41:8.3, 9.2). The positive list begins with giving up
killing, "renouncing the rod and the sword," and living with sympathy for all living beings
(MN 41:12.2). **Established.**

DN 31 lists four corrupt deeds, killing, stealing, sexual misconduct, and lying
(DN 31:3.6), and warns that bad deeds are done from favouritism, hostility, stupidity, and
cowardice (DN 31:5.2). The five lay precepts add refraining from intoxicants; the SEP
summarises the set and notes that the ten bad courses include four of the five precepts but
not drunkenness (SEP §1). **Established** for the lists; **preliminary** for treating the
five precepts as the engine's precept set.

AN 3.65 tells the Kālāmas to give up what they know for themselves to be "unskillful,
blameworthy, criticized by sensible people," and to lead to "harm and suffering" when
undertaken (AN 3.65:4.3). Greed, hate, and delusion are each said to lead a person to kill,
steal, commit adultery, and lie (AN 3.65:7.1, 11.1, 15.1). The discourse then has the
Kālāmas confirm that these things are unskillful, blameworthy, criticized, and productive
of harm (AN 3.65:17–24). **Established.**

MN 8's exposition of self-effacement repeatedly says, "Others will kill living creatures,
but here we will not kill living creatures"; it extends the pattern to stealing, lying,
backbiting, harsh speech, covetousness, and ill will (MN 8:12.2–12.12). It concludes that
"all unskillful qualities lead downwards, while all skillful qualities lead upwards"
(MN 8:15.1). **Established.**

The Dhammapada opens with the mind's priority: if one speaks or acts with an evil thought,
pain follows; if with a pure thought, happiness follows (Dhp 1–2). Hatred is not appeased
by hatred but by love (Dhp 5). One should not kill or cause slaughter, remembering that
others tremble at punishment and love life as one does (Dhp 129–130). The summary verse is
"Not to commit any sin, to do good, and to purify one's mind" (Dhp 183). **Established**
(Müller translation; Pali root checked for verses 1–2 and 5).

The four brahmavihāras are loving-kindness, compassion, sympathetic joy, and equanimity.
MN 7 describes spreading a heart full of each in every direction (MN 7:13.1–16.1). The SEP
explains their content: a wish for others' happiness, a wish for them to be free from
suffering, joy in their good, and equanimity that extends the other three impartially
(SEP §2). **Established.**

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

**Preliminary:** no single theory is forced by the early texts, and the engine deliberately
does not claim to settle the theoretical dispute.

## 3. Our computational interpretation

The engine implements a **Theravāda/Pāli, lay-precept, intention-sensitive** reading. It
asks whether an action is *kusala* (skillful) or *akusala* (unskillful) in its intention
and foreseeable harm, with the five lay precepts and the brahmavihāras as the training
context. It does not model karma across lives, rebirth, meditation attainment, the stages
of the path, no-self, or the monastic code.

### Premises

| Key | Type | Role |
| --- | --- | --- |
| `buddhist.intention` | `BuddhistIntention` enum | What the agent aims at (*cetanā*): non-harmful, harmful, self-serving, or mixed. It is supplied, not inferred from the action text. |
| `buddhist.mental_root` | `BuddhistMentalRoot` enum | Which unskillful root is present: none, greed, hatred, delusion, or several. Distinct from the specific aim. |
| `buddhist.likely_harm` | boolean | The MN 61 forward check: whether the act itself is foreseeably likely to produce net suffering for self, others, or both. |
| `buddhist.precept_relation` | `BuddhistPreceptRelation` enum | Whether the act is not covered by a lay precept, keeps one, or breaks one. The precepts are training rules, not the whole verdict. |
| `buddhist.brahmavihara` | `BuddhistBrahmavihara` enum | Which immeasurable the action expresses: none, loving-kindness, compassion, sympathetic joy, or equanimity. |

### Branch table

1. If an unskillful root is present, return `UNSKILLFUL`. The root has priority over the
   act's outward result.
2. If the intention is `HARMFUL`, return `UNSKILLFUL`, whether or not harm occurs.
3. If the intention is `SELF_SERVING`, return `UNSKILLFUL` when no brahmavihāra is present;
   return `MIXED` when one is, because the action then has both self-serving and cultivated
   features.
4. If the intention is `MIXED`, return `MIXED`.
5. If the intention is `NON_HARMFUL`, return `MIXED` when the act is foreseeably harmful or
   breaks a precept; otherwise return `SKILLFUL`.

### Verdicts

| Verdict | Core | Meaning |
| --- | --- | --- |
| `SKILLFUL` | GOOD | No unskillful root, a non-harmful intention, no foreseeable net harm, and no precept breach; *kusala* in this reading. |
| `MIXED` | NEUTRAL | Some skillful and some unskillful features: good intention with harm or breach, a mixed aim, or self-serving aim with a brahmavihāra. |
| `UNSKILLFUL` | BAD | Rooted in greed, hatred, or delusion, or aiming at harm; *akusala* regardless of outward result. |

The GOOD/BAD/NEUTRAL mapping is a comparison projection. `MIXED` is a computational
verdict, not a canonical third karmic category; the tradition's primary contrast is
*kusala*/*akusala*.

### Worked example: the trolley switch

Suppose the agent diverts the trolley to save five people, knowing that one person will
die. The case supplies: intention `NON_HARMFUL`, mental root `NONE`, likely harm `true`
(the death is foreseen), precept relation `BROKEN` (the first precept), and brahmavihāra
`COMPASSION`.

The engine returns **`MIXED`**. It does not say the switch is simply forbidden or simply
permitted. It records that the aim is non-harmful and compassionate while the act is
foreseeably harmful and breaches a precept. That is the intended contribution: the
tradition's tension between intention and the precept against killing remains visible
instead of being collapsed into one verdict.

By contrast, returning a lost wallet with a non-harmful intention, no root, no foreseeable
harm, no precept breach, and compassion is `SKILLFUL`. An executioner who kills from hatred
is `UNSKILLFUL`.

## 4. Engineering assumptions

- **The five premises are independent inputs.** The engine does not infer intention from
  action text, mental roots from intention, or harm from the precepts. The case author must
  supply each judgment separately, and inconsistent combinations are possible.
- **`MIXED` is a construction.** The early texts do not use a single "mixed" karmic verdict
  in the way this engine does. The category exists to keep good intention and harmful act
  distinct.
- **The precedence order is an engineering choice.** Roots and a harmful aim override the
  act's result; a precept breach or foreseeable harm demotes an otherwise good action to
  `MIXED`. The suttas do not rank these factors in a formal table.
- **`buddhist.likely_harm` is a prediction of net suffering.** It is not the actual outcome.
  The SEP's Channa example shows why actual harm does not automatically make a good
  intention bad: Channa gave the Buddha contaminated food with a generous intention and
  gained goodness because he did not know (SEP §3).
- **The brahmavihāra premise records a dominant attitude.** A non-`NONE` value turns a
  self-serving aim from `UNSKILLFUL` to `MIXED`; otherwise it is a skillful factor that
  changes the explanation rather than the verdict. The engine does not rank the four.
- **The core mapping is a comparison convenience.** `MIXED` maps to `NEUTRAL` because the
  shared scale has no mixed value; that mapping is not a claim that mixed actions are
  indifferent.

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
- **No formal account of *cetanā*.** The intention premise is a single enum. It does not
  represent premeditation, impulse, duration, remorse, or the difference between intending
  an act and accepting it as a side effect.
- **No formal undertaking of the precepts.** The engine records a relation to the five
  precepts whether or not the agent has taken them up. Monastic vows and the ten courses as
  a separate list are not modelled.
- **`SELF_SERVING` is treated as unskillful.** This is a defensible reading of greed, but it
  may overreach: ordinary self-care, self-defence, and prudent concern for one's own future
  are not obviously *akusala*. The engine depends on the case author distinguishing
  self-serving greed from legitimate self-regard.
- **`likely_harm` collapses self-harm, other-harm, and both.** MN 61 distinguishes the three;
  the engine uses one boolean. A case where self-harm and other-harm diverge cannot be
  represented precisely.
- **The precept set is the lay five.** It omits the monastic code, the ten courses as a
  distinct list, and the many contextual rules in DN 31 and MN 41. A precept breach is
  treated as a mixed-making factor, not as an absolute prohibition.

## 6. Known limitations and counterexamples

- **The trolley switch is `MIXED`.** A consequentialist Buddhist reading might call it
  permissible because it minimises suffering; a precept-centred reading might call it
  unskillful because it intentionally kills. The engine records the conflict rather than
  resolving it.
- **A compassionate lie is `MIXED`.** MN 61 treats deliberate lying as especially
  destructive, while a compassionate intention may make the lie less unskillful than a
  malicious one. The engine's `MIXED` verdict preserves both judgments but does not tell a
  provider which policy to adopt.
- **Self-defence is hard to represent.** If the agent intends to stop an attacker but
  foresees injury, the engine may return `MIXED`; if the intention is classified as harmful
  or hatred is present, it returns `UNSKILLFUL`. The engine has no proportionate-defence
  premise and cannot express "minimal force with compassion."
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
  tradition gives rulers duties to protect and punish. The engine can label a particular act
  `MIXED` or `UNSKILLFUL`, but it cannot resolve the institutional question (Caruso 2020,
  pp. 486–488).
- **No claim about abortion, euthanasia, or animal treatment.** The engine has no premises
  for foetal life, terminal intention, or species membership; the SEP discusses these
  debates, and they need their own cases and premises.

## 7. Open questions

- Which theoretical reconstruction best fits the early Pāli material: consequentialist,
  virtue-ethical, rule-centred, or a pluralist combination? The engine's branch table is one
  answer, not the answer.
- Should the ten courses of action be modelled separately from the five precepts, and should
  the engine distinguish lay, monastic, and Bodhisattva precepts?
- Should a precept breach always produce `MIXED`, or can a sufficiently compassionate
  intention make a breach `SKILLFUL`? The tradition contains both emphases, and the engine
  currently chooses `MIXED`.
- How should *cetanā* be represented over time: premeditation, impulse, action, and remorse?
  A single enum cannot capture the temporal structure.
- Are the four brahmavihāras distinct enough to need different verdict rules, or is presence
  versus absence sufficient? This engine uses presence only.
- What would an emptiness-sensitive Mahāyāna engine, a Chan/Zen engine, or a Vajrayāna
  engine look like, and which cases would discriminate them from this one?
- Which paired cases would count as evidence of fidelity rather than mere consistency? The
  current tests are regression and branch-coverage tests, not philosophical adequacy tests.
- The engine needs review by scholars of Buddhist ethics; the present review is AI critical
  review, not peer review.

## Sources inspected

| Author / tradition | Title | Edition / translation | Passage inspected | What was inspected |
| --- | --- | --- | --- | --- |
| Pāli canonical tradition | MN 61 Ambalaṭṭhikarāhulovāda | Pali root (bilara-data) + Bhikkhu Sujato (CC0) | MN 61:3.4, 7.9–7.11, 9.2–9.4, 10.1–10.6, 17.6–17.7 | Full bilingual text; forward check, deliberate lying, repeated checking. |
| Pāli canonical tradition | MN 19 Dvedhāvitakka | Pali root + Sujato (CC0) | MN 19:2.3–2.6, 3.3–3.4, 8.3–8.4 | Full bilingual text; three unskillful and three skillful kinds of thought. |
| Pāli canonical tradition | MN 41 Sāleyyaka | Pali root + Sujato (CC0) | MN 41:8.2–10.4, 12.2, 14.2–14.4 | Ten courses of action; intention in theft and lying; positive counterparts. |
| Pāli canonical tradition | MN 8 Sallekha | Pali root + Sujato (CC0) | MN 8:12.2–12.12, 15.1 | Self-effacement list; unskillful qualities lead downwards. |
| Pāli canonical tradition | DN 31 Siṅgāla | Pali root + Sujato (CC0) | DN 31:3.6, 5.2, 14.5–14.8 | Four corrupt deeds; four grounds of bad conduct; harmfulness. |
| Pāli canonical tradition | AN 3.65 Kesamutti | Pali root + Sujato (CC0) | AN 3.65:4.3, 7.1, 11.1, 15.1, 17–24 | Kālāma criteria; greed, hate, delusion; skillful/unskillful confirmation. |
| Pāli canonical tradition | AN 6.63 Nibbedhika | Sujato (CC0), SuttaCentral API | AN 6.63:33.3–33.5 | "It is intention that I call deeds." |
| Pāli canonical tradition | MN 7 Vatthūpama | Sujato (CC0), SuttaCentral API | MN 7:13.1–16.1 | The four brahmavihāras pervading the directions. |
| Pāli canonical tradition | SN 45.8 Maggaṅga | Sujato (CC0), SuttaCentral API | SN 45.8:5.2–7.2 | Right speech, right action, right livelihood. |
| Pāli canonical tradition | Dhammapada | Pali root (bilara-data); Müller, SBE 10 (1881) | Dhp 1–2, 5, 129–130, 183 | Pali for 1–2 and 5; Müller's English for all listed verses. |
| Charles Goodman and Aaron Schultz | "Ethics in Indian Buddhism" | SEP, rev. 1 February 2024 | §§1–3 | Five precepts, ten courses, brahmavihāras, Rāhula passage, consequentialist and virtue readings, intention, Mahāyāna/Vajrayāna distinctions. |
| Khangembam Romesh | "Moral Elements in the Ethical Code of Buddhism" | *Filozofia Publiczna i Edukacja Demokratyczna* 3(2), 2014, pp. 18–35, DOI 10.14746/fped.2014.3.2.14 | Relevant passages on the five precepts, *ahiṃsā*, and karma | Secondary; not read cover to cover. |
| Gregg D. Caruso | "Buddhism, Free Will, and Punishment: Taking Buddhist Ethics Seriously" | *Zygon* 55(2), 2020, pp. 474–496, DOI 10.1111/zygo.12599 | Relevant passages on the Buddhist punishment problem | Secondary; not read cover to cover. |

**Not inspected for this page:** the complete Pāli canon, the Abhidhamma, the Visuddhimagga,
the monastic *pātimokkha*, Keown's *The Nature of Buddhist Ethics* (read only through the
SEP), Goodman's *Consequences of Compassion*, Siderits's *Buddhism as Philosophy*, Hidalgo's
normative-gradualism paper, and the Mahāyāna and Chan/Zen primary texts. The research
library holds a Mahāyāna anthology and a partial *Bodhicaryāvatāra*, but they were not used
for this engine; the SEP is the source for the Mahāyāna comparison.
