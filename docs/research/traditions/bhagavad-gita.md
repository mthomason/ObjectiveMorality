---
layout: landing
title: "Bhagavad Gītā ethics"
description: "An audit of the Bhagavad Gītā (Nishkama Karma) engine: svadharma, detachment, guṇa, lokasaṃgraha, the Arjuna conflict, and the caste and war limitations it does not resolve."
permalink: /research/traditions/bhagavad-gita/
untranslated: true
---

# Bhagavad Gītā ethics

This audits `morals/philosophy/traditions/bhagavad_gita.py` against the Sanskrit Gītā,
Telang's translation, Śaṅkara's commentary, and the secondary literature. **Established**
findings follow from the inspected text or code; **preliminary** findings are interpretive
judgments of this workstream, not academic peer review. The engine is a corrected second-pass
implementation registered in the canonical 0.8 profile under `bhagavad_gita`. **Maturity:
defensible with limitations.**

> **Library status.** The local holdings contain the complete Sanskrit transcription, Telang's
> 1882 SBE translation, Śaṅkara's *Gītābhāṣya* in Sastri's 1901 English translation, two
> open-access articles from 2017 and 2021, and the research dossier's records for Shunmugam
> and Sukdaven (2024) and Howard (2023). No critical edition, no Rāmānuja or Madhva commentary,
> and no modern philosophical monograph was inspected. The varṇa/caste and war passages are a
> live normative problem, not a settled background.

## Source table

| Author | Title | Edition or translation | Passages inspected | What was inspected |
| --- | --- | --- | --- | --- |
| Gītā | *Bhagavadgītā* | Sanskrit Wikisource transcription, complete 18 chapters | 2.45–55, 3.8–27, 18.41–48, 18.63–66 read directly; 2.31–38, 3.3–35, 4.13–20, 5.10–12, 6.1, 14.5–18, 18.2–25 through the dossier's inspection record | Sanskrit text and verse numbering; not a critical edition. |
| K. T. Telang | *The Bhagavadgītā with the Sanatsujātīya and the Anugītā* | Sacred Books of the East 8 (Clarendon, 1882), public domain | 2.47–48, 3.35, 18.41–48, 18.63–66 read directly; other verses through the dossier | Translation; Victorian and sometimes paraphrastic. |
| Śaṅkara | *The Bhagavad-Gītā with the Commentary of Śrī Śaṅkarācārya* | A. Mahadeva Sastri (trans.), 2nd ed. (1901), public domain | Commentary on 2.47–51, 18.41–48, 18.63–66 read directly | Advaita commentary; it grounds svadharma in varṇa and reads 18.66 as renunciation of all works. |
| Mathias Y. Shunmugam and Maniraj Sukdaven | "Understanding the moral and ethical dimensions of the Bhagavad Gita" | *Theologia Viatorum* 48(1):223 (2024), CC BY 4.0 | pp. 1–8, through the dossier's inspection record | The deontology, utilitarianism, and particularism dispute; the Ranganathan, Patra, and Frazier citations are second-hand. |
| Veena R. Howard | "The Nonviolence Conundrum" | *Religions* 14(2):178 (2023), CC BY 4.0 | pp. 1–7, through the dossier's inspection record | Hindu dharma/varṇa and war context; the Gītā passage at 2.37. |
| Ithamar Theodor | "Rebirth According to the Bhagavad Gītā: Epistemology, Ontology and Ethics" | *Religions* 8(8):148 (2017), CC BY 4.0 | Abstract and pp. 1–9, read directly | "Ethics of equanimity" and "ethics of enlightened action"; svadharma offered in devotion. |
| Supratik Sen | "The Eco-Theology of the Bhagavad Gītā: A Multi-Layered Ethical Theory" | *Religions* 12(4):241 (2021), CC BY 4.0 | Abstract and §§1–3, read directly | The "ethical ladder of motives"; the lower tier read as agent-relative consequentialism, the higher as duty for duty's sake. |

## 1. Literature-supported claims

- **Svadharma is the primary action premise.** "One's own duty, though defective, is better
  than another's duty well performed. Death in (performing) one's own duty is preferable; the
  (performance of the) duty of others is dangerous" (3.35, Telang). 18.47 repeats the
  comparison and adds that one who performs the duty ordained by nature "does not incur sin."
  Śaṅkara glosses this with the image of the worm born in poison: the duty that fits one's own
  nature does not injure the agent (commentary on 18.47). **Established** as text.
- **The agent's authority is over action, not fruits.** "Your business is with action alone;
  not by any means with fruit. Let not the fruit of action be your motive" (2.47, Telang;
  Sanskrit: कर्मण्येवाधिकारस्ते मा फलेषु कदाचन). 2.48 asks for equanimity in success and
  failure; 2.50 says yoga is skill in action. **Established** as text.
- **Renunciation is of the fruit, not the action.** 18.5 says sacrifice, gift, and penance are
  not to be abandoned; 18.11 says the embodied cannot abandon action entirely, and the one who
  abandons the fruit is called the renouncer. Śaṅkara reads this as the path of works for the
  ignorant and the path of knowledge for the wise. **Established** as text.
- **Guṇa is a quality typology.** 18.23 calls action sāttvika when it is prescribed, free of
  attachment, done without desire or aversion by one not seeking the fruit; 18.24 calls it
  rājasika when it is performed with desire and ego; 18.25 calls it tāmasika when it is
  undertaken through delusion "without regard to consequences, loss, injury, or capacity."
  **Established** as text (the dossier records the Sanskrit and Telang).
- **Lokasaṃgraha is a public orientation.** 3.20 says Janaka and others attained perfection
  through action, and "even considering the holding-together of the world, you ought to act."
  3.21 says whatever the best person does, others follow. 3.25 says the wise act without
  attachment, wishing to hold the world together. **Established** as text.
- **The Gītā's own case is a righteous war.** 2.31–38 tells Arjuna that a kṣatriya has no
  better work than a righteous war and promises heaven to the killed warrior. 18.41–48 divides
  the four varṇas' duties by qualities born of nature. Śaṅkara reads the division as the
  duties of the four castes, assigned according to sattva, rajas, and tamas. **Established**
  as text; the normative evaluation is contested.
- **The text invites reflection and choice.** 18.63: "Ponder over it thoroughly, and then act
  as you like" (Telang; Sanskrit: विमृश्यैतदशेषेण यथेच्छसि तथा कुरु). Śaṅkara reads this as
  "reflect thou over it all and act as thou pleasest." **Established** as text.
- **The final instruction is devotional.** 18.66: "Forsaking all duties come to me as (your)
  sole refuge. I will release you from all sins" (Telang). Śaṅkara reads "all righteous deeds"
  as including unrighteous deeds and as teaching renunciation of all works. **Established** as
  text; its relation to the dharma teaching is contested.

## 2. Recognized scholarly interpretations

- **Deontological karma yoga.** Ranganathan, as quoted by Shunmugam and Sukdaven, calls the
  Gītā's contribution "the Gita's version of Deontology, called karma yoga, a practice of
  one's natural duty" (Shunmugam 2024:4). This captures svadharma and detachment but not the
  role-relative and devotional structure. **Preliminary.**
- **Kantian comparison.** Patra, as quoted by Shunmugam and Sukdaven, says niṣkāma karma
  "mirrors Immanuel Kant's 'ethics of "Duty for duties sake"'" (2024:6). The comparison captures
  the detachment condition but not the varṇa and cosmic teleology. **Preliminary.**
- **Utilitarian or agent-relative consequentialist reading.** Frazier, as quoted by Shunmugam
  and Sukdaven, says the Gītā has "no universal intrinsically valuable goal or Good, but aims
  only to sustain the world" (2024:5). Sen 2021 argues that the lower tier of the Gītā is a
  version of agent-relative consequentialism, while the higher tier is duty for duty's sake.
  This captures lokasaṃgraha but not 2.47–48 or 18.5–11. **Preliminary.**
- **Perfectionist or virtue reading.** Theodor 2017 reads the ethics as an "ethics of
  equanimity" grounded in rebirth and an "ethics of enlightened action" in which one fulfils
  one's sacred and social duty and upholds the world order. The *sthitaprajña* portrait
  (2.54–72) supports an agent-perfectionist reading. **Preliminary.**
- **Varṇa-traditionalist reading.** Śaṅkara's commentary treats the four varṇas' duties as
  assigned by nature and the scripture; Howard 2023 shows how the varṇāśramadharma framework
  authorizes rulers and warriors to use force. This is the reading with the gravest normative
  risk. **Preliminary.**
- **Moral particularism.** Shunmugam and Sukdaven report a particularist reading on which
  morality is "not constant but applicable under certain contexts" (2024:6). The dialogue form
  supports contextual application, but the text also has general duty categories. **Preliminary.**
- **Devotional supersession.** 18.66 is the Gītā's final instruction; Śaṅkara reads it as
  renunciation of all works and refuge in the Self. A complete Gītā ethics may therefore be
  devotional rather than dharma-based. **Preliminary.**

## 3. Our computational interpretation

The engine implements **Svadharma–Niṣkāma Karma**: a duty-centered, agent-perfectionist
reading in which the agent's own station or role duty is primary, detachment from fruits is
the performance condition, the guṇa mode is derived from explicit markers, and lokasaṃgraha
is a secondary public orientation. A station-independent universal duty is exempt from the
svadharma priority: it is not another person's vocational duty, and performing it is not
paradharma. Consequences enter through the content of dharma, not as a maximand. The case
supplies the duty; the engine refuses to derive it from birth or caste, and a universal-dharma
conflict branch blocks a harmful claimed duty.

### Premises

| Key | Type | What the case author records | Textual anchor |
| --- | --- | --- | --- |
| `gita.svadharma_status` | enum: `OWN_DUTY`, `OTHER_DUTY`, `UNIVERSAL_DUTY`, `NO_DUTY_SPECIFIED` | Whether the act is the agent's own station or role duty, another's vocational duty, a duty binding on everyone, or unspecified. | 3.35; 18.47–48; the universal-duty status is a modern distinction |
| `gita.universal_dharma_conflict` | boolean | Whether the claimed duty violates a universal dharma such as non-harm, truth, or justice. | A modern critical constraint; 18.25 and 18.47 supply the contrast |
| `gita.attachment_to_fruits` | enum: `NONE`, `PARTIAL`, `DOMINANT` | How strongly the agent clings to the outcome. | 2.47–48; 18.5–11 |
| `gita.egoistic_desire_aversion` | boolean | Whether desire, aversion, anger, fear, or ego drives the act. | 18.23–24 |
| `gita.harm_disregard` | boolean | Whether harm, loss, or injury is disregarded. | 18.25 |
| `gita.lokasangraha_orientation` | boolean | Whether the act is oriented to holding the world together. | 3.20–25 |

Each premise is an input, not a conclusion. `svadharma_status` records the case's duty, never
a birth-derived status. `UNIVERSAL_DUTY` is the corrected status that distinguishes a duty
binding on everyone (non-harm, truth, justice) from another person's vocational duty; it is
exempt from the svadharma priority. `lokasangraha_orientation` is a boolean, not a welfare
quantity.

The former `gita.guna_quality` premise has been removed from the contract. The guṇa mode is
now derived from the explicit markers: `harm_disregard` gives the tāmasic mode, and
`attachment_to_fruits` or `egoistic_desire_aversion` gives the rajasic mode. The
`GunaQuality` enum and the `GUNA_QUALITY` definition remain exported for public-API
compatibility, but the engine does not read them. This removes a premise whose values
restated the verdict. The contract version is 2: a case written for version 1 must drop its
`gita.guna_quality` entry, and a case that reports another's vocational duty can now report
`UNIVERSAL_DUTY` instead when the duty binds everyone.

### Rule

| Order | Condition | Verdict | Reason |
| ---: | --- | --- | --- |
| 1 | `svadharma_status = NO_DUTY_SPECIFIED` | `UNDETERMINED` | The rule cannot assess an act with no station, role, or universal duty. |
| 2 | `universal_dharma_conflict` is true | `DHARMA_CONFLICT` | A harmful claimed duty is not justified by svadharma; the anti-atrocity constraint. |
| 3 | `svadharma_status = OTHER_DUTY` | `DHARMA_NEGLECTED` | 3.35 and 18.47 prioritize one's own vocational duty, however defective. A `UNIVERSAL_DUTY` does not take this branch. |
| 4 | `harm_disregard` | `DHARMA_NEGLECTED` | 18.25: the tāmasic marker is derived from disregard for consequences, loss, injury, or capacity. |
| 5 | `attachment_to_fruits` is not `NONE` | `ATTACHED_ACTION` | 2.47–48 and 18.24: clinging to the fruit is rajasic. |
| 6 | `egoistic_desire_aversion` | `ATTACHED_ACTION` | 18.24: desire and ego are rajasic even without a particular fruit. |
| 7 | detached and non-egoistic, with `lokasangraha_orientation` | `DHARMA_FULFILLED_FOR_WORLD` | 3.20–25: the public orientation of the exemplar, whether the duty is own or universal. |
| 8 | otherwise detached and non-egoistic | `DHARMA_FULFILLED` | 18.23: prescribed, detached, fruitless action, whether the duty is own or universal. |

The assessment publishes a distinct branch for an own duty and for a universal duty, so the
explanation says which exemption or priority was applied. The verdict vocabulary does not add
a universal-duty member; the distinction is visible in the status premise, the branch, and the
explanation.

### Verdicts

| Verdict | Meaning | Core projection |
| --- | --- | --- |
| `DHARMA_FULFILLED` | Own or universal duty performed with detachment and without disregard for harm. | `GOOD` |
| `DHARMA_FULFILLED_FOR_WORLD` | As above, with an explicit lokasaṃgraha orientation. | `GOOD` |
| `DHARMA_NEGLECTED` | Another's vocational duty, or a tamasic disregard of harm and consequence. | `BAD` |
| `ATTACHED_ACTION` | Own or universal duty performed with attachment, desire, aversion, or ego. | `NEUTRAL` |
| `DHARMA_CONFLICT` | The claimed duty violates universal dharma; the rule refuses to justify it. | `NEUTRAL` |
| `UNDETERMINED` | No station, role, or universal duty is specified by the case. | `NEUTRAL` |

The `NEUTRAL` projection is coarse. `ATTACHED_ACTION` names a defective performance of the
right duty, not a claim that the act harms anyone. `DHARMA_CONFLICT` is unresolved rather than
forbidden; the engine reports the conflict, not a permission to disobey.

### Worked example: Arjuna at Kurukṣetra

The case supplies Arjuna's svadharma as a kṣatriya's duty to fight a righteous war
(2.31–38), no universal-dharma conflict, dominant attachment to the outcome, egoistic desire
and aversion, no disregard for harm, and a lokasaṃgraha orientation. The engine returns
`ATTACHED_ACTION`. Changing only the attachment to `NONE` and the egoistic motive to false
returns `DHARMA_FULFILLED_FOR_WORLD`. Changing only `universal_dharma_conflict` to true returns
`DHARMA_CONFLICT`. The first contrast is the niṣkāma karma condition; the second is the
engine's explicit refusal to justify the war by svadharma when the case stipulates that the war
violates universal dharma.

### Worked contrast: own vocational duty and universal duty

A case reports that an act is another person's vocational duty. The engine returns
`DHARMA_NEGLECTED` under 3.35 and 18.47, even if the act is carefully performed. A second case
reports the same outward act as a universal duty, for example refusing to bear false witness.
The engine does not treat that as paradharma; with detachment and no disregard for harm it
returns `DHARMA_FULFILLED`. The contrast is the correction: the enum now distinguishes
another's vocational duty from a duty that binds everyone.

## 4. Engineering assumptions

- **Thick premises are supplied, not derived.** The engine cannot inspect Arjuna's grief, the
  agent's attachments, the guṇa quality, or the war's justice. The case author bears the
  interpretive burden.
- **Precedence is lexicographic.** The text gives no decision procedure. The engine checks the
  missing duty, then universal conflict, then paradharma, then harm-disregard, then attachment,
  then egoistic motive, then the fulfilled branches. A test pins the order.
- **The universal-dharma conflict is a modern construction.** The Gītā does not state a
  universal-dharma check; 2.31–38 and 18.41–48 point the other way. The engine uses the premise
  to reject a harmful station duty, and the public page records this as a normative choice.
- **Guṇa is derived, not supplied.** The engine no longer reads a `guna_quality` premise; it
  derives the tāmasic mode from `harm_disregard` and the rajasic mode from attachment or
  egoistic desire and aversion. This removes the circular label, but the derivation still uses
  the same markers the verdict uses, so the quality is not an independent measurement.
- **Consequences are not a maximand.** The only consequence-related premise is
  `harm_disregard`, the 18.25 tāmasic marker. There is no net-utility premise, no weighing of
  outcomes, and no aggregation of persons.
- **Lokasaṃgraha is a boolean orientation.** It distinguishes the public fulfillment from the
  private one; it is not a welfare total and cannot be summed across persons.
- **The verdict vocabulary is a comparison projection.** `DHARMA_FULFILLED` and the other
  members are not the Gītā's own labels; `to_core()` is a coarse mapping for comparison.
- **The universal-duty status is a modern distinction.** The engine adds `UNIVERSAL_DUTY` so
  that a station-independent duty is not penalized as paradharma. The text's contrast in 3.35
  and 18.47 is between one's own and another's vocational duty, so the exemption is a
  reconstruction, not a Gītā category.
- **The engine's declared maturity is "defensible with limitations."** It is in the canonical
  0.8 profile under `bhagavad_gita`; that registry membership is not a claim of scholarly
  completeness.

## 5. Unsupported or insufficiently justified assumptions

- That svadharma can be detached from varṇa without losing the text's meaning. 18.41–48
  grounds the division of duties in guṇa and station; Śaṅkara reads the duties as caste duties.
  The engine's abstraction to a case-supplied role duty is a modern reconstruction.
- That a universal duty can be identified and exempted without importing a modern liberal
  morality. The text does not recognize a station-independent duty as a separate category, and
  a case author could label a contested act universal to escape the svadharma priority.
- That the derived guṇa mode is independent of the verdict. The rule derives the mode from the
  same attachment, motive, and harm-disregard markers that decide the verdict; the derivation
  removes the duplicate premise but not the underlying circularity.
- That lokasaṃgraha is a role-model reason rather than a proto-consequentialist goal. The text
  is not explicit, and Frazier's utilitarian reading is a genuine rival.
- That the anti-atrocity constraint is legitimate rather than an imposition of modern just-war
  morality. The Gītā's own case is a war, and 2.31–38 promises heaven to the killed warrior.
- That 18.66 is a limit case rather than the Gītā's real ethics. Śaṅkara reads it as
  renunciation of all works; a dharma engine may be a preliminary reading.
- That the six-verdict vocabulary captures the text's multidimensional judgment. The Gītā
  distinguishes knowledge, action, and agent (18.14–19), and the engine collapses them into one
  action verdict.
- That a responsible agent is the right unit of assessment. 18.14–17 lists five causes of
  action and says the self is not the sole agent; the engine assumes a responsible agent.

## 6. Known limitations and counterexamples

- **Varṇa and caste.** 18.41–48 and Śaṅkara's commentary ground duties in the four varṇas. The
  engine refuses birth-based derivation and adds a universal-dharma conflict branch. This is a
  normative rejection of the text's social content, not a neutral reading; it may distort the
  tradition beyond recognition.
- **War.** The Gītā's paradigm case is a righteous war, and 2.31–38 promises heaven to the
  killed. The engine can justify Arjuna's war when the case stipulates that it is righteous; the
  `universal_dharma_conflict` premise is the only brake. A modern war of aggression would have
  to be marked as a conflict by the case author, and a provider could mark it falsely.
- **The detached killer.** 18.17 says the detached agent "even though he kills (all) these
  people, kills not, is not fettered" (Telang). The engine's `harm_disregard` premise blocks a
  careless killer, but a detached killer who does not disregard harm may still satisfy the
  fulfilled branches. This is the gravest counterexample.
- **The false universal duty.** `UNIVERSAL_DUTY` is supplied by the case. A provider could
  report a vocational or partisan duty as universal to escape the paradharma penalty. The
  engine has no independent test of whether a duty really binds everyone.
- **Arjuna's compassion.** Arjuna's refusal is motivated by compassion for kin. The rule calls
  it `ATTACHED_ACTION`; a modern reader may see it as morally admirable. The verdict is
  tradition-internal, not a moral endorsement.
- **The soldier ordered to massacre.** If the soldier's svadharma is obedience and the order is
  a massacre, the rule returns `DHARMA_CONFLICT`. It reports the conflict; it does not affirm
  that the soldier ought to refuse.
- **The devotional renouncer.** 18.66 seems to license abandoning social duties. The rule treats
  it as a limit case and cannot model it.
- **Unverifiable inner states.** Attachment, desire, aversion, and guṇa quality are supplied by
  the case. A provider could supply a false premise.
- **Missing context.** The full Mahābhārata, Rāmānuja and Madhva, modern monographs, and
  Dalit, feminist, and postcolonial critiques were not inspected. The page is a first-pass
  reconstruction, not a scholarly survey.

## 7. Open questions

- Can a non-caste svadharma be defended from the text, or is the engine's abstraction a modern
  reconstruction that leaves the Gītā behind?
- Is the Gītā's ethics deontological, perfectionist, or a hybrid? The dossier's reading is a
  duty-centered perfectionism; Ranganathan, Patra, Frazier, and Theodor disagree.
- What is the status of 18.66? Is it a theological overlay, a rival ethics of devotion, or the
  culmination that reinterprets the earlier duties?
- How should the Gītā's sanction of war be handled? Is the universal-dharma conflict check a
  legitimate critical constraint or an imposition of modern just-war morality?
- What is lokasaṃgraha? Is it a social-order value, a role-model reason, or a
  proto-consequentialist goal?
- Can a universal duty be distinguished from another's vocational duty without importing a
  modern liberal morality, and can the status be supplied without manipulation?
- Can the derived guṇa mode be made independent of the markers that decide the verdict, or is
  the circularity inherent in the typology?
- Should the engine compare actions or only assess one action? The Gītā compares svadharma with
  paradharma and sattvic with tamasic action.
- Which commentary tradition should control: Śaṅkara's non-dualist reading, Rāmānuja's
  theistic reading, or Madhva's dualist reading?

## Acquisition requests

- Rāmānuja, *Gītābhāṣya*, and Madhva, *Gītābhāṣya*, in reliable English translations.
- The BORI critical edition of the Mahābhārata, at least the Udyoga and Bhīṣma parvas.
- Modern philosophical monographs on Gītā ethics, svadharma, and niṣkāma karma.
- B. R. Ambedkar's critique of the Gītā and the varṇa system, and Dalit and feminist readings.
- A critical edition of the Gītā with variant readings.

These are purchase-or-library requests. None of these works was inspected for this page, and no
purchase was made.
