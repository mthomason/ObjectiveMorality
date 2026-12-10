---
layout: landing
title: "Jain ethics"
description: "An audit of the Jain (Ahimsa) engine: graded non-harm, carefulness, intention, the three modes of harm, lay and monastic vows, anekāntavāda, and the corpus limits it does not resolve."
permalink: /research/traditions/jain/
untranslated: true
---

# Jain ethics

This audits `morals/philosophy/traditions/jain.py` against the *Ācārāṅga Sūtra*, the *Kalpa
Sūtra*, the *Uttarādhyayana* and *Sūtrakṛtāṅga*, the *Tattvārthasūtra*, and the secondary
literature. **Established** findings follow from the inspected text or code; **preliminary**
findings are interpretive judgments of this workstream, not academic peer review. The engine is
a corrected second-pass implementation registered in the canonical 0.8 profile under `jain`.
**Maturity: preview.**

> **Library status.** The local holdings contain Jacobi's 1884 SBE 22 (*Ācārāṅga* and *Kalpa*),
> Jacobi's 1895 SBE 45 (*Uttarādhyayana* and *Sūtrakṛtāṅga*), Jaini's 1920 *Tattvārthādhigama
> Sūtra*, the Sanskrit *Tattvārthasūtra* transcription, and open-access work by Donaldson
> (2019, 2022) and Howard (2023). No *Sarvārthasiddhi* or other commentary, no Digambara
> primary text, and no book-length modern monograph (Dundas, Jaini's *The Jaina Path of
> Purification*, Chapple, Vallely, Laidlaw) was inspected. The corpus is Śvetāmbara-leaning and
> thin.

## Source table

| Author | Title | Edition or translation | Passages inspected | What was inspected |
| --- | --- | --- | --- | --- |
| Jain canon | *Ācārāṅga Sūtra* and *Kalpa Sūtra* | Hermann Jacobi (trans.), Sacred Books of the East 22 (Clarendon, 1884), public domain | *Ācārāṅga* I.1.1–6, I.2.3.4, I.4.1.5, I.5.3.1; *Kalpa Sūtra*, "Lives of the Ginas" and the opening of the "Rules for Yatis" | The "Knowledge of the Weapon," the three modes of injury, the value of life, the careful/careless contrast, and the monastic rule. |
| Jain canon | *Uttarādhyayana Sūtra* and *Sūtrakṛtāṅga Sūtra* | Hermann Jacobi (trans.), Sacred Books of the East 45 (Clarendon, 1895), public domain | *Sūtrakṛtāṅga* 1.1.1.3; *Uttarādhyayana* 6.25, 12.12–13 | Killing, causing, and consenting; abstention from injury; the five great vows; compassion on all beings. |
| Umāsvāti | *Tattvārthādhigama Sūtra* | J. L. Jaini (trans.), Sacred Books of the Jainas II (1920), public domain | 1.1–1.3, 5.29, 7.1–7.2, 7.13, 7.20–7.21, 7.24 | The path to liberation, the five vows, the partial and full vows, the definition of injury, the householder's vows. |
| Umāsvāti | *Tattvārthasūtra* | Sanskrit Wikisource transcription | 1.1–1.6, 5.29, 7.1, 7.13, 7.20, 7.24 | Sanskrit control for the Jaini translation; not a critical edition. |
| Marie-Hélène Gorisse | "Jaina Philosophy" | *Stanford Encyclopedia of Philosophy*, 2023 | §§1.2, 2.4, 3.4.2, 3.4.4, through the dossier's inspection record | The early/later development of intention, the perspectival stance, and *nayavāda* as meta-epistemology. |
| Brianne Donaldson | "Bioethics and Jainism: From Ahiṃsā to an Applied Ethics of Carefulness" | *Religions* 10(4):243 (2019), CC BY 4.0 | pp. 1–11, read directly | *Apramatta*; the four tools of carefulness; care versus intention; Granoff's and Sīlānka's arguments; the graded monastic restraints at ĀS I.4.4.1. |
| Brianne Donaldson | "Jain Medical Professionals' 'Reflexive Ethical Orientation'" | *Religions* 13(11):1123 (2022), CC BY 4.0 | Abstract and §7, read directly | "Adaptive absolutes"; the many-sided viewpoint; the grading of harm by life-form; concern for five-sensed beings. |
| Veena R. Howard | "The Nonviolence Conundrum" | *Religions* 14(2):178 (2023), CC BY 4.0 | pp. 1–6, through the dossier's inspection record | Lay *aṇuvratas* and necessary violence; *virodhi-hiṃsā*; the orientation to one's own soul (quoting Jaini 2004). |

## 1. Literature-supported claims

- **Ahiṃsā is the first vow and the central constraint.** TS 7.1 lists freedom from injury,
  falsehood, theft, unchastity, and possession. The *Ācārāṅga* opens with the "Knowledge of the
  Weapon," whose subject is "the comprehension and renunciation of everything that hurts other
  beings" (Jacobi's note). **Established** as text.
- **Injury is defined through passional or careless activity.** TS 7.13:
  प्रमत्तयोगात्प्राणव्यपरोपणं हिंसा — "By passional vibrations, the hurting of the vitalities,
  (is) injury" (Jaini). Injury is not merely the external act; the agent's *pramattayoga* is
  part of the definition. **Established** as text.
- **Harm is triply modal.** The *Ācārāṅga* says a man "acts sinfully towards animals, or causes
  others to act so, or allows others to act so" (I.1.3–4). The *Sūtrakṛtāṅga*: "If a man kills
  living beings, or causes other men to kill them, or consents to their killing them, his
  iniquity will go on increasing" (1.1.1.3). **Established** as text.
- **All life is valuable.** "All beings are fond of life, like pleasure, hate pain, shun
  destruction, like life, long to live. To all life is dear" (Ācārāṅga I.2.3.4). **Established**
  as text.
- **Carefulness is the operative norm.** "The careless stand outside, the careful lead a
  religious life" (Ācārāṅga I.4.1.5). Donaldson 2019 shows that *apramatta* is the applied
  practice by which mendicants approximate the *ahiṃsā* ideal, and that it is distinct from the
  Buddhist *cetanā*: Sīlānka and Haribhadra hold that ignorance and carelessness can themselves
  constitute an intent to harm. **Established** as text and scholarly report.
- **Vows are partial or full.** TS 7.2 distinguishes the *aṇuvrata* (partial) from the
  *mahāvrata* (full). TS 7.20 calls the partial-vow observer a householder. Howard 2023 shows
  that lay Jains take *aṇuvratas* that permit necessary violence in boiling water, cooking, and
  cleaning. **Established** as text and scholarly report.
- **The full vows are stricter.** The *Uttarādhyayana* says one should keep the five great vows:
  not to kill, to speak the truth, not to steal, to be chaste, to have no property (12.12), and
  that a monk should have compassion on all beings and abstain from everything sinful (12.13).
  **Established** as text.
- **Anekāntavāda is epistemic.** TS 1.3 says knowledge is through *pramāṇa* and *naya*; TS 1.6
  lists the seven standpoints. The SEP, as recorded in the dossier, treats *nayavāda* as a
  meta-epistemology: different perspectives capture different aspects of a complex object. The
  ethical use of the doctrine as a perspective premise is a modeling choice. **Established** as
  text and scholarly report; **preliminary** as an ethical inference.
- **Karma is a mechanism, not a score.** Donaldson 2022 describes karma as material that accrues
  to the *jīva* through damaging thoughts, speech, or action, with the amount relative to the
  kind of being injured. Howard 2023, quoting Jaini 2004, says the orientation of Jain *ahiṃsā*
  "proceeds from the perspective of one's own soul and not so much from the standpoint of the
  protection of other beings or the welfare of humanity as a whole." **Established** as
  scholarly report; the engine models moral quality, not karma.
- **Harm is graded by life-form.** Donaldson 2022: one accrues more karma for harming a
  five-sensed being than a one-sensed being, both because more senses are violated and because
  of the mental intention and effort required. **Established** as scholarly report.

## 2. Recognized scholarly interpretations

- **Absolute pacifism versus graded lay ethics.** A strict reading treats *ahiṃsā* as an
  absolute prohibition. Howard 2023 shows lay Jains take *aṇuvratas* that permit necessary
  violence and that the tradition is not simply pacifist; Jain literature sanctions
  *virodhi-hiṃsā*, countering violence with violence as a final resort. The engine implements
  the graded reading. **Preliminary.**
- **Pure intentionalism versus carefulness.** A Buddhist-style *cetanā* reading would excuse
  unintentional harm. Donaldson 2019 shows that Jain authors reject this: carelessness and
  ignorance can constitute intent, and the careless agent is culpable. The engine keeps a care
  premise distinct from intention. **Preliminary.**
- **Consequentialist minimization versus a constraint.** A utilitarian reading would minimize
  aggregate sentient harm. Jain *ahiṃsā* is a constraint and an agent-purification practice, not
  an aggregation; the life-form taxonomy is not a utility scale. The engine refuses aggregation.
  **Preliminary.**
- **Anekāntavāda as relativism versus epistemic humility.** A relativist reading would permit
  any action from some perspective. The SEP and Donaldson show the doctrine is epistemic; the
  engine defers only the otherwise careful, non-intentional case. **Preliminary.**
- **Monastic rigorism versus a distinct lay ethics.** A rigorist reading applies the
  *mahāvratas* to everyone. TS 7.20–21 and Howard 2023 give the householder a distinct standard.
  The engine's vow-level premise implements the distinction. **Preliminary.**
- **Early act-centered versus later passion-centered Jainism.** The SEP describes a development
  from violent acts as the only direct factors of bondage to a role for passions and intention.
  The engine models both through the care and intention premises rather than choosing one
  historical layer. **Preliminary.**
- **Śvetāmbara versus Digambara.** The inspected canon is Śvetāmbara. The Digambara canon,
  Kundakunda, and the *Ratnakāraṇḍa Śrāvakācāra* were not inspected. The engine must not present
  one sect's canon as the whole tradition. **Preliminary.**

## 3. Our computational interpretation

The engine implements **intention-sensitive graded non-harm under carefulness (apramatta)**.
Ahiṃsā is the central constraint, grounded in the value of every *jīva*. The operative
distinction is careful versus careless activity, not merely intended versus unintended harm.
Harm is graded by life-form, level, mode, vow level, necessity, and available alternatives.
Anekāntavāda is an epistemic premise; karma is the mechanism, not a score. The engine returns a
moral-quality verdict, not a karmic quantity.

The lay *aṇuvrata* permits the necessary, careful residue of harm to one-sensed life; it does
not permit a foreseen or negligent killing of a mobile two-to-four- or five-sensed being. The
monastic *mahāvrata* is stricter still. A careless or negligent act that completes no injury is
`CARELESS_ACTION`, not `CAREFUL_NONHARM`, because the tradition's standard is the mode of the
act and not only its result.

### Premises

| Key | Type | What the case author records | Textual anchor |
| --- | --- | --- | --- |
| `jain.harm_level` | enum: `NONE`, `MINIMAL`, `SIGNIFICANT`, `LETHAL` | The level of injury caused. | TS 7.13; Donaldson 2022 |
| `jain.life_form` | enum: `NONE`, `ONE_SENSED`, `TWO_TO_FOUR_SENSED`, `FIVE_SENSED` | The kind of being harmed. | Ācārāṅga I.1; Donaldson 2022 |
| `jain.intentionality` | enum: `NONE`, `FORESEEN`, `NEGLIGENT`, `INTENDED` | How the harm stands to intention and foresight. | TS 7.13; Donaldson 2019 |
| `jain.care_level` | enum: `CAREFUL`, `ORDINARY`, `CARELESS` | How carefully the agent acts. | Ācārāṅga I.4.1.5; Donaldson 2019 |
| `jain.mode` | enum: `DIRECT`, `CAUSED`, `APPROVED` | Whether the agent does, causes, or approves harm. | Ācārāṅga I.1.3–4; Sūtrakṛtāṅga 1.1.1.3 |
| `jain.vow_level` | enum: `ANUVRATA`, `MAHAVRATA` | The lay or full vow standard. | TS 7.2, 7.20; Howard 2023 |
| `jain.necessity` | boolean | Whether the harm is necessary for a legitimate end. | Howard 2023; Donaldson 2019 |
| `shared.less_harmful_alternative_available` | boolean | Whether the same intended end could have been achieved with less harm. | Donaldson 2019; shared with Natural Law |
| `jain.perspective_clarity` | enum: `CLEAR`, `UNRESOLVED` | Whether the harm classification is settled. | TS 1.3, 1.6; SEP |

Each premise is an input, not a conclusion. `care_level` must be judged from independent
markers: knowledge of the situation, control of mind, speech, and body, attention to direct and
indirect harm, and ongoing effort to reduce harm. The engine does not infer it from the verdict.
`harm_level` and `life_form` are coarse; they do not encode the full one-sensed to five-sensed
taxonomy or the earth/water/fire/air/plant/animal bodies.

`shared.less_harmful_alternative_available` is the shared definition also read by Natural Law's
double-effect condition. The operational fact is the same -- another feasible means to the same
end would have caused less harm -- while the two traditions assign it different moral
significance. The former `jain.less_harmful_alternative_available` key is retained only as a
compatibility alias in the module, not as the contract's key.

### Rule

| Order | Condition | Verdict | Reason |
| ---: | --- | --- | --- |
| 1 | `intentionality = INTENDED` or `mode = APPROVED` | `VIOLENT_INTENTION` | Intended harm is the paradigm violation; approving another's harm is consent to it. Neither care nor perspective excuses it. |
| 2 | `harm_level = NONE` and care/intention are negligent or careless | `CARELESS_ACTION` | No injury is completed, but the act fails *apramatta*. The no-harm branch is gated on care and intentionality. |
| 3 | `harm_level = NONE` and care is careful with no negligence | `CAREFUL_NONHARM` | No injury and no failure of carefulness: the act does not violate ahiṃsā. |
| 4 | `vow_level = MAHAVRATA` and harm to a two-to-four- or five-sensed being, or significant or lethal harm, or an avoidable or unnecessary harm | `VOW_VIOLATION` | The full vow requires abstention; only the minimal unavoidable one-sensed residue falls through. |
| 5 | `vow_level = ANUVRATA`, lethal harm to a mobile being, and a foreseen or negligent death | `VOW_VIOLATION` | The lay vow permits one-sensed residue, not the killing of a mobile being. |
| 6 | `intentionality = NEGLIGENT` or `care_level` is not `CAREFUL` | `CARELESS_HARM` | TS 7.13: passional or careless activity is injury; ignorance does not excuse violence. |
| 7 | `perspective_clarity = UNRESOLVED` | `PERSPECTIVE_UNDETERMINED` | Anekāntavāda defers only the otherwise careful, non-intentional case. |
| 8 | `intentionality = NONE` | `CAREFUL_NONHARM` | A careful agent who neither intended nor foresaw the harm has not violated the care standard. |
| 9 | `necessity` is false or a less harmful alternative was available | `CARELESS_HARM` | The applied carefulness condition requires minimizing harm within the context. |
| 10 | otherwise | `GRADED_HARM` | A foreseen, necessary, carefully minimized harm under the lay standard, or the monastic one-sensed residue. |

### Verdicts

| Verdict | Meaning | Core projection |
| --- | --- | --- |
| `CAREFUL_NONHARM` | No harm, or harm neither intended nor foreseen under careful action. | `GOOD` |
| `CARELESS_ACTION` | The act fails carefulness through negligence or insufficient care, although no injury was completed. | `BAD` |
| `GRADED_HARM` | A foreseen, necessary, carefully minimized, non-intended harm; permitted under the lay standard, still karmically imperfect. | `NEUTRAL` |
| `CARELESS_HARM` | Harm through negligence, insufficient care, unnecessary action, or an available alternative. | `BAD` |
| `VIOLENT_INTENTION` | The agent intends the harm, or consents to it by approving it. | `BAD` |
| `VOW_VIOLATION` | A harm that violates the undertaken vow: under the full vow, sentient or significant or avoidable harm; under the lay vow, a foreseen or negligent killing of a mobile being. | `BAD` |
| `PERSPECTIVE_UNDETERMINED` | The harm classification depends on an unresolved perspective. | `NEUTRAL` |

The `NEUTRAL` projection of `GRADED_HARM` is coarse: the act is permitted under the lay
standard but is not pure, and the tradition would still regard it as karmically imperfect. The
`NEUTRAL` projection of `PERSPECTIVE_UNDETERMINED` records an epistemic limit, not a permission.
`CARELESS_ACTION` projects to `BAD`: it names a real failure of the care standard even when no
injury follows.

### Worked example: boiling water

A layperson boils water to drink. Water-borne one-sensed life is killed; the harm is minimal,
foreseen, not intended, performed directly, under the *aṇuvrata*, necessary for safe drinking,
with no less harmful alternative available, and the classification is clear. The engine returns
`GRADED_HARM`. The same act under the *mahāvrata*, with boiled water available from laypeople,
returns `VOW_VIOLATION`. If the monk has no alternative and the harm is the minimal one-sensed
residue of careful embodied action, the engine returns `GRADED_HARM`. The first contrast is the
role-differentiated standard; the second is the engine's modeling choice about the unavoidable
ascetic residue.

### Worked contrast: lay killing and the careless near-miss

A layperson foresees that an act will kill a five-sensed animal and performs it carefully and
necessarily. The engine returns `VOW_VIOLATION`, not `GRADED_HARM`: the lay vow permits the
residue of one-sensed harm, not a foreseen killing of a mobile being. A wholly unforeseen,
careful killing does not reach that branch and is assessed under the care standard. Separately,
a driver who looks away from the road and completes no injury returns `CARELESS_ACTION`, not
`CAREFUL_NONHARM`; a careful driver in the same near-miss returns `CAREFUL_NONHARM`.

## 4. Engineering assumptions

- **Thick premises are supplied, not derived.** The engine cannot inspect the agent's care, the
  beings affected, or the perspective. The case author bears the interpretive burden.
- **Precedence is lexicographic.** The texts give no decision procedure. The engine checks
  intention and approval, then no-harm with its care gate, then the full vow, then the lay
  mobile-killing bar, then carelessness, then perspective, then unforeseeability, then
  necessity and alternatives, then graded harm. A test pins the order.
- **The lay/monastic distinction is ideal-typical.** Real Jain communities have multiple stages
  of lay and monastic discipline (the *pratimās*, the *guṇasthānas*). The engine uses two vow
  levels and models the lay vow as barring mobile-being killing rather than as a general
  permission for necessary harm.
- **The one-sensed residue branch is a modeling choice.** The dossier's Rule J1 treats every
  harm under the *mahāvrata* as a violation. The engine follows Donaldson's account of graded
  ascetic restraint (ĀS I.4.4.1: ahiṃsā restraints of "low, high, and highest degree") and
  treats the minimal unavoidable one-sensed harm as the residue of carefulness, not as a
  permission. The stricter reading is a genuine rival.
- **The less-harmful-alternative premise is shared.** It is the same operational fact as
  Natural Law's double-effect condition, not a Jain-owned quantity. The traditions differ in
  what they infer from it.
- **Anekāntavāda is a perspective premise, not a verdict or a permission.** The engine defers
  only the otherwise careful, non-intentional case. It cannot validate a claimed perspective.
- **Karma is not modeled.** The engine returns a moral-quality verdict; it does not compute
  karmic matter, bondage, or rebirth.
- **The verdict vocabulary is a comparison projection.** The members are not the tradition's
  own soteriological labels; `to_core()` is a coarse mapping.
- **The corpus is Śvetāmbara-leaning.** The engine does not represent the Digambara canon or
  the full Jain tradition.
- **The engine's declared maturity is "preview."** It is in the canonical 0.8 profile under
  `jain`; that registry membership is not a claim of scholarly completeness. The thin corpus
  and the unresolved lay/monastic modeling questions are why it remains a preview.

## 5. Unsupported or insufficiently justified assumptions

- That care_level is independent of intentionality. Donaldson 2019 shows that Jain authors treat
  ignorance and carelessness as constitutive of intent; the two premises may double-count the
  same fact.
- That the coarse harm_level and life_form taxonomy captures the doctrinal detail. The tradition
  grades one-sensed to five-sensed beings and earth-, water-, fire-, air-, plant-, and
  animal-bodies; the engine loses that detail.
- That the lay *aṇuvratas* are a distinct standard rather than a concession. Howard 2023
  presents a distinct lay ethics; a stricter reading sees a compromise. The engine now treats
  the lay vow as barring foreseen or negligent mobile-being killing, which is narrower than the
  earlier "necessary, careful harm" reading but still broader than strict pacifism.
- That the one-sensed residue branch is faithful. The earliest canon prohibits medicine for
  monks; later practice permits it under carefulness. The engine's residue branch is a
  reconstruction, not a settled textual rule.
- That anekāntavāda can bear ethical weight as a perspective premise. The doctrine is
  epistemological; using it to defer a borderline action is a modeling choice and risks making
  the engine too permissive.
- That a Śvetāmbara-leaning corpus can speak for "Jain" ethics. The Digambara canon and the
  *Ratnakāraṇḍa Śrāvakācāra* were not inspected.
- That the seven-verdict vocabulary captures the tradition's soteriology. The ultimate aim is
  liberation, not moral rightness; the engine's verdicts are action-quality labels.

## 6. Known limitations and counterexamples

- **Sallekhanā.** The voluntary end-of-life fast is central to Jain practice and is treated as
  disciplined and non-attached. The engine would classify it as `INTENDED_HARM` or
  `VIOLENT_INTENTION` if the fast is intended. The engine does not model it and the public page
  records the omission.
- **Monastic medicine.** The earliest canon prohibits medicine for monks; later practice
  permits it under carefulness (Donaldson 2019). The engine treats significant medical harm to a
  monk as `VOW_VIOLATION`, so the later practice is a known failure of the rule.
- **The careless benefactor.** A person who tries to help but harms through ignorance is
  classified as `CARELESS_HARM`, even if the intention was good. A careless near-miss with no
  injury is `CARELESS_ACTION`. This is the Jain position, but it conflicts with common moral
  intuitions.
- **The lay killing bar.** A layperson's foreseen, careful, necessary killing of a mobile being
  is `VOW_VIOLATION`, not `GRADED_HARM`. The rule still depends on the supplied life-form and
  harm-level premises, and it does not distinguish killing a human from killing an animal within
  the five-sensed class.
- **The careful killer.** A person who kills with full care and no passion but still intends
  death is blocked by the `INTENDED` branch. The rule depends entirely on the intention premise,
  which the case supplies.
- **Systemic harm.** Agriculture, construction, and medicine involve diffuse harm to invisible
  beings. The individual-action premises cannot capture cumulative or institutional harm.
- **The trolley case.** The standard trolley switch depends on whether the death is intended or
  foreseen. The engine cannot resolve that question by itself.
- **The ascetic ideal.** The full-vow standard may classify almost all embodied action as a
  violation. The one-sensed residue branch softens the tradition's rigor; a stricter reader may
  reject that softening.
- **The lay exceptions.** Howard 2023 documents *virodhi-hiṃsā* and lay accommodation; the
  engine's `GRADED_HARM` branch can model a necessary, carefully minimized use of force, but
  the tradition's political ethics is not fully captured.- **Missing corpus.** No *Sarvārthasiddhi*, no Digambara texts, no Dundas or Jaini monograph,
  and no critical edition of the *Ācārāṅga* were inspected. The interpretation is a first-pass
  reconstruction.

## 7. Open questions

- Is the early/later development a contradiction or a refinement? The *Ācārāṅga* is
  act-centered; the TS defines injury through passional or careless activity; the SEP describes
  a shift in which intention and passions become central.
- What exactly is *pramattayoga*? Does it include ordinary inattention or only passion-driven
  action? The commentaries would decide; they were not inspected.
- How does carefulness relate to intention? Is the care premise a separate fact or the same
  fact as intentionality under another description?
- How should *anekāntavāda* bear on ethics? Does it support cross-perspective moral criticism,
  or only humility?
- What is the normative status of the lay *aṇuvratas*? Are they a lower standard, a different
  standard, or a concession?
- How do Śvetāmbara and Digambara ethics differ? The inspected canon is Śvetāmbara.
- How should *sallekhanā* be modeled? The engine excludes it.
- How should the monastic-medicine case be resolved? The earliest canon prohibits it; later
  practice permits it.
- Can care_level be operationalized without circularity? The current markers are close to the
  verdict.
- Should the engine model karma at all, or is a moral-quality verdict enough?

## Acquisition requests

- A complete *Tattvārthasūtra* with a scholarly commentary: the *Sarvārthasiddhi* of
  Pūjyapāda, the *Tattvārtharājavārtika* of Akalaṅka, or Sukhlal Sanghvi's edition.
- Kundakunda, *Pravacanasāra*, *Samayasāra*, and *Niyamasāra*, in reliable translations.
- The *Ratnakāraṇḍa Śrāvakācāra* (lay ethics).
- Paul Dundas, *The Jains* (Routledge, 2002).
- Padmanabh S. Jaini, *The Jaina Path of Purification* and *Collected Papers on Jaina Studies*.
- Christopher Key Chapple, *Nonviolence to Animals, Earth, and Self in Asian Traditions* and
  *Jainism and Ecology*.
- Anne Vallely, *Guardians of the Transcendent*; James Laidlaw, *Riches and Renunciation*.
- Brianne Donaldson and Ana Bajželj, *Insistent Life: Foundations for Bioethics in Jainism*.
- A critical edition of the *Ācārāṅga* and a modern scholarly translation.

These are purchase-or-library requests. None of these works was inspected for this page, and no
purchase was made.
