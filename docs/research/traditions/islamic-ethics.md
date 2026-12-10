---
layout: landing
title: "Islamic (Ashʿarī)"
description: "An audit of the Islamic (Ashʿarī) engine: divine command, the five jurisprudential categories, reason and revelation, the Muʿtazilī rival, and what the engine does not decide."
permalink: /research/traditions/islamic-ethics/
untranslated: true
---

# Islamic (Ashʿarī)

"Islamic ethics" is not one theory. It names overlapping projects: Ashʿarī and
Muʿtazilī kalām, falsafa, Sufi virtue ethics, and jurisprudential reasoning
(fiqh and uṣūl al-fiqh), with the Māturīdī school as a middle position. This
engine implements **one school**: an early Ashʿarī divine-command reading of an
act's deontic status, using the five jurisprudential categories. It is not "the
Islamic view," and a verdict is not a fatwa. **Maturity: preview.** The primary
kalām and uṣūl al-fiqh texts are not held, and the category-to-verdict mapping is
a modelling construction.

> **Library status.** The Qur'an in Rodwell's translation, al-Ghazālī's
> *Alchemy of Happiness* in Field's abridged translation, Ibn Rushd's *Decisive
> Discourse* in the 1921 Jamil-ur-Rahman translation, SAET's "Ethics in Islam,"
> and the SEP entries on al-Ghazālī and Ibn Rushd were inspected. The primary
> kalām texts, a complete *Iḥyāʾ*, an uṣūl al-fiqh manual, and the standard
> studies by Hourani, Fakhry, Vasalou, and Reinhart are **not held**. The
> account of Ashʿarī and Muʿtazilī ethics is therefore secondary. See the
> [bibliography](/research/bibliography/).

## 1. Literature-supported claims

**Established by primary inspection.**

- **The Qur'an commands justice, beneficence, and fair dealing.** "Verily, God
  enjoineth justice and the doing of good and gifts to kindred, and he forbiddeth
  wickedness and wrong and oppression" (Q 16:90, Rodwell). "Verily, God enjoineth
  you to give back your trusts to their owners, and when ye judge between men, to
  judge with fairness" (Q 4:58, Rodwell).
- **The Qur'an denies that God commands indecency.** When the wicked say God
  commanded a filthy deed, the reply is "God enjoineth not filthy deeds" (Q 7:28,
  Rodwell). This is the scriptural content constraint.
- **The Qur'an grounds obligation in revelation.** "We never punished until we
  had first sent an apostle" (Q 17:15, Rodwell). This is the Ashʿarī proof text
  for no obligation without prophecy.
- **The Qur'an rejects compulsion in religion.** "Let there be no compulsion in
  Religion. Now is the right way made distinct from error" (Q 2:256, Rodwell).
- **The Qur'an recommends consultation and equal dignity.** Q 3:159 and Q 42:38
  describe the believers' affairs as guided by mutual counsel; Q 49:13 says the
  most honoured are those who fear God most, not those of highest tribal status.
- **Ibn Rushd holds that truth cannot contradict truth.** "We Muslims should
  believe that rational investigation is not contrary to Law, for truth cannot
  contradict truth, but verifies it and bears testimony to it" (*Decisive
  Discourse*, 1921 trans., p. 26). An apparent conflict between the Law and a
  demonstrated truth is resolved by interpretation (*taʾwīl*), subject to the
  canons of Arabic (pp. 26–27).

**Established by secondary inspection.**

- **The Ashʿarī position is a divine command theory.** "The mind was incapable of
  determining good and evil on its own, and ... stood in need of the light of
  prophecy and revealed law (*sharʿ*). ... The good (*khayr*) was simply what God
  instructed us to carry out and perform, while evil (*sharr*) was what He
  instructed us to leave and avoid. Moreover, had God so willed, He could have
  instructed us to do what He had prohibited and, conversely, prohibited us from
  doing what He had instructed. In either case, the good was simply His
  prescriptive command (*al-amr al-taklīfī*)" (SAET §4.2, reporting the school).
- **There is no obligation (*taklīf*) without prophecy.** The Ashʿarīs held that
  those not reached by revelation were excused, citing Q 17:15 (SAET §4.3,
  reporting al-Bājūrī). The Muʿtazilīs read the "messenger" in that verse as
  reason itself (ʿaql).
- **The Muʿtazilī rival is rationalist, not secular.** The human mind can discern
  the moral value of an act independent of God's guidance; the good is objectively
  real; a true religion "simply confirmed and reinforced" what reason knows. Every
  person has a moral compass rooted in ʿaql that functions "as a type of
  prophecy"; God cannot command evil or injustice (SAET §4.1, §5).
- **The Māturīdī middle position.** Objective values are real and rationally
  knowable in a rudimentary way, but revelation is necessary to clarify them;
  God could have created different values (SAET §4.3).
- **Al-Ghazālī subordinates the act's value to revelation and adds maṣlaḥa.**
  "Good actions are those that are rewarded in the afterlife and bad actions are
  those that are punished," and the connection between acts and reward "can only
  be learned from revelation" (SEP al-Ghazālī §5, quoting Ghazālī). His five
  necessities are religion, life, intellect, offspring, and property; whatever
  protects them is *maṣlaḥa*, and a *maṣlaḥa mursala* not mentioned in the text
  is a valid source of legislation (SEP §5).
- **The Qur'an is not a code.** Only about 500 of its more than 6,000 verses deal
  with rules, and it often gives general ethical orientation rather than specific
  rules (SAET §2.3, citing Reinhart).
- **Sufi ethics evaluates the heart, not the act's deontic status.** The moral
  worth of an act depends on the state of the heart and the intention; al-Ghazālī
  distinguishes motives by their mixture (SAET §3.3). Falsafa evaluates the
  agent's perfection and the virtuous city (SEP Ibn Rushd §8).

## 2. Recognized scholarly interpretations

**Preliminary: these are positions serious interpreters hold, not settled doctrine.**

- **Early and later Ashʿarism differ.** The engine models the early position as
  SAET reports it. Later Ashʿarites, especially Fakhr al-Dīn al-Rāzī and
  al-Ghazālī, gave reason a more privileged interpretive role (SAET §4.2). The
  engine's `reason_judgment` premise is not a claim that the whole school held
  one view of reason.
- **Muʿtazilī rationalism is theologically grounded.** It is not "reason alone"
  or autonomous secular morality: it rests on divine unity and justice, and God
  cannot command injustice (SAET §4.1, §5). The engine declares this rival but
  does not implement it.
- **Māturīdism is a middle position.** It preserves objective values and a
  rudimentary rational knowledge of them while insisting that revelation is
  necessary and that God could have created different values (SAET §4.3). A
  third parameter is possible; it is not implemented.
- **Falsafa is a rival evaluand.** Ibn Rushd's practical science divides into a
  theoretical part (virtues and dispositions) and a practical part (how virtues
  are established in souls and cities); the goal of ethical inquiry is "the
  governance of cities," and the highest happiness is theoretical perfection
  (SEP Ibn Rushd §8). That is not the deontic status of an isolated act.
- **Sufi ethics is a rival evaluand.** It evaluates character, intention, and the
  state of the heart. The same outward act can have different moral worth
  depending on intention (SAET §3.3). An act-verdict engine cannot carry that.
- **Jurisprudential legalism is a caricature.** The five categories are
  jurisprudential; the Qur'an's ethical content is broader, and the jurists
  themselves distinguish law from ethics (SAET §2.3, §3).
- **The Shīʿī schools are absent.** Imāmī, Ismāʿīlī, and Zaydī kalām and
  jurisprudence are not covered. This is a Sunnī-focused map and a gap, not a
  judgment that Shīʿī ethics is a variant of Sunnī ethics.

## 3. Our computational interpretation

**Declared interpretation.** The engine implements one declared reading: an early
Ashʿarī divine-command classification of an act under five jurisprudential
categories. The revealed ruling category determines the category; the epistemic
strength of the evidence qualifies its confidence; reason does not independently
obligate. The Muʿtazilī rationalist contrast is declared and left unimplemented.

The engine reads three premises (contract version 3) and returns one
tradition-specific verdict:

| Key | Type | Role |
| --- | --- | --- |
| `islamic.ruling_category` | `OBLIGATORY`, `RECOMMENDED`, `PERMITTED`, `DISAPPROVED`, `FORBIDDEN`, `SILENT`, `UNKNOWN` | The application's juristic assessment of the category the revealed evidence establishes. |
| `islamic.epistemic_strength` | `DEFINITIVE`, `PROBABLE`, `UNKNOWN` | The assessed strength of the evidence (*qaṭʿī* or *ẓannī*). Strength qualifies confidence; it does not change the category. |
| `islamic.reason_judgment` | `CONFIRMS`, `OPPOSES`, `SILENT`, `UNKNOWN` | What unaided reason is assessed to deliver. It neither grounds nor removes an obligation, and it does not create an interpretive conflict on this school. |

The combined `islamic.text_status` and the provenance premise `islamic.text_source`
remain public vocabulary but are not bound. The combined status encouraged the
first-pass error of equating probable transmission with recommendation; the
corrected contract reads the category and the strength separately.

| Verdict | Core | What the implemented rule concluded |
| --- | --- | --- |
| `OBLIGATORY` | GOOD | Required by the assessed revealed ruling (*farḍ/wājib*); the confidence is reported separately. |
| `RECOMMENDED` | GOOD | Recommended by the assessed revealed ruling; not required (*mustaḥabb*), whatever the strength of the evidence. |
| `PERMITTED` | NEUTRAL | Explicitly allowed, or left permitted because no revealed ruling applies (*mubāḥ*). |
| `DISAPPROVED` | NEUTRAL | Disapproved by the assessed revealed ruling; not forbidden (*makrūh*). |
| `FORBIDDEN` | BAD | Forbidden by the assessed revealed ruling (*ḥarām*); the confidence is reported separately. |
| `INTERPRETIVE_CONFLICT` | NEUTRAL | Retained public vocabulary. The corrected rule does not produce it: an opposing reason judgment does not create an interpretive conflict on the declared Ashʿarī reading. |
| `UNDETERMINED` | NEUTRAL | The ruling category or the epistemic strength is unknown; the engine does not substitute a default. |

The rule is a short ordered sequence:

1. If `islamic.ruling_category` is `UNKNOWN`, return `UNDETERMINED`.
2. `SILENT` yields `PERMITTED`. Silence is the absence of a revealed ruling, not
   a probable command, and it creates no obligation (Q 17:15). It does not depend
   on the strength assessment.
3. `PERMITTED` yields `PERMITTED`. Permission is not obligation, whatever the
   strength of the evidence.
4. For the remaining categories, an `UNKNOWN` epistemic strength yields
   `UNDETERMINED`; the engine does not assume definitive evidence.
5. `OBLIGATORY`, `RECOMMENDED`, `DISAPPROVED`, and `FORBIDDEN` yield their
   matching verdicts. The explanation reports the strength as definitive (qaṭʿī)
   or probable (ẓannī). A probable command is still `OBLIGATORY`, not
   `RECOMMENDED`.
6. An opposing reason judgment never changes the category. The explanation notes
   the tension and the limitation states that *taʾwīl* or juristic reasoning is
   outside the engine.

### Worked example: returning a trust

Q 4:58 commands returning trusts and judging fairly. Suppose the application
assesses the revealed ruling as obligatory on probable evidence, and reason
concurs.

| Premise | Value |
| --- | --- |
| `islamic.ruling_category` | `OBLIGATORY` |
| `islamic.epistemic_strength` | `PROBABLE` |
| `islamic.reason_judgment` | `CONFIRMS` |
| **Verdict** | **`OBLIGATORY`** |

The probable strength is not a recommendation: the category is obligation, and
the explanation reports probable (*ẓannī*) confidence. Changing the ruling to
`RECOMMENDED` yields `RECOMMENDED` even with definitive evidence; changing the
evidence to `PROBABLE` does not change the category. If the ruling is `SILENT`,
the engine returns `PERMITTED` even when reason is assessed as `CONFIRMS` or
`OPPOSES`: reason does not obligate. If a definitive obligation meets an
opposing reason judgment, the engine still returns `OBLIGATORY` and records the
apparent tension rather than inventing an Ashʿarī interpretive conflict.

## 4. Engineering assumptions

- **The ruling and strength are inputs.** `islamic.ruling_category` and
  `islamic.epistemic_strength` are results of juristic reasoning, not the text
  itself. The engine takes both as given and does not derive one from the other.
- **Category and strength are separate.** The third-pass contract replaces the
  combined `islamic.text_status` with a ruling category and an epistemic
  strength. A probable command is `OBLIGATORY` with probable confidence, not
  `RECOMMENDED`. The combined status and `islamic.text_source` remain public
  vocabulary but are not bound.
- **The source is not a bound premise.** Contract v2 removed
  `islamic.text_source` because it did not change the verdict or explanation;
  contract v3 keeps it unbound. The route by which an assessment was reached is
  documented outside the rule rather than silently recorded as a premise.
- **Reason is not a second source of obligation.** It is read only for the
  explanation and limitation. An opposing reason judgment does not overturn the
  revealed category and does not create an interpretive conflict. This is
  faithful to the declared early Ashʿarī position, not to Muʿtazilism or to
  later Ashʿarism.
- **The five-category vocabulary is jurisprudential.** The five *aḥkām* are the
  verdict vocabulary, not a claim that the Qur'an is a code. The engine does not
  derive them.
- **One verdict enum.** The comparison projection to `GOOD`/`NEUTRAL`/`BAD` is
  coarse. `OBLIGATORY` and `RECOMMENDED` both project to `GOOD`, but they differ
  in kind; `PERMITTED` and `DISAPPROVED` both project to `NEUTRAL`, but one is
  allowed and the other is disapproved.
- **The action text is unread.** The engine receives the action string but does
  not parse it. Presentation should not change a premise-based verdict.
- **Every bound premise is required.** The runner's contract treats all bindings
  as required. A case must supply a reason judgment even though the Ashʿarī rule
  does not use it to obligate; `UNKNOWN` is available when the application has no
  assessment.
- **No ijtihād, ḥadīth grading, abrogation, madhhab, or maṣlaḥa.** These remain
  external. The engine is not a muftī and a verdict is not a fatwa.
- **`INTERPRETIVE_CONFLICT` is retained, not produced.** The member remains in
  the public enum for compatibility, but the corrected rule never returns it. An
  opposing reason judgment is recorded in the explanation and limitations.

## 5. Unsupported or insufficiently justified assumptions

- **The early Ashʿarī position may be a heresiographical simplification.** The
  primary kalām texts (al-Ashʿarī, al-Bāqillānī, al-Juwaynī, al-Ghazālī's
  *al-Iqtiṣād*) were not inspected. The engine relies on SAET's report.
- **The branch table is a modelling construction.** No inspected source states
  it in this form. Mapping a supplied ruling category and epistemic strength to
  the five verdicts is this workstream's simplification, not a juristic
  derivation.
- **The five-category enumeration was not verified in an uṣūl al-fiqh manual.**
  The five *aḥkām* are standard jurisprudential vocabulary, but the inspected
  SAET and SEP passages do not enumerate them. Hallaq's *History of Islamic Legal
  Theories* is the acquisition request.
- **The definitive/probable distinction is binary.** Real uṣūl al-fiqh weighs
  transmission, context, abrogation, specification, consensus, and analogy. The
  engine has one ordinal strength premise and no probability scale; a false
  precision would be worse than the discrete label.
- **`reason_judgment` is a supplied assessment, not a faculty.** It records what
  the application takes reason to deliver; it is not a claim that there is a
  universal moral faculty or that the Muʿtazilī theory has been modeled. It also
  does not create an interpretive conflict: the school's revealed category
  stands, and the engine notes the tension.
- **The content constraint is external.** Q 7:28 says God does not command
  indecency, but the engine does not verify the content of a supplied
  `OBLIGATORY` ruling. A case could supply an obligatory ruling to do an
  indecent act and receive `OBLIGATORY`; the application must apply the
  scriptural constraint when it assesses the ruling.
- **The Ashʿarī position invites the Euthyphro objection.** If God could command
  otherwise, the good is contingent on the divine will. The engine makes the
  contingency explicit: the verdict depends on the supplied revealed assessment,
  not on an independent moral order. It displays the problem; it does not solve
  it.
- **The Muʿtazilī contrast is declared, not implemented.** The tests document the
  Ashʿarī treatment of the same premises; they do not run a Muʿtazilī engine.
- **The Qur'an translation is Victorian and sometimes tendentious.** Rodwell's
  verse numbering sometimes differs from the standard Egyptian text. A critical
  translation is an acquisition request.
- **Al-Ghazālī's *Alchemy* is an abridged, indirect witness.** Field translated
  a Hindustani version, not the Persian or Arabic original. It is used for broad
  Sufi themes, not close textual claims.

## 6. Known limitations and counterexamples

- **One school is not "Islam."** Māturīdī, Muʿtazilī, Shīʿī, falsafa, and Sufi
  positions are not represented. Calling the column "Islamic ethics" without the
  school would misrepresent the tradition.
- **A verdict is not a fatwa.** The engine does not know the madhhab, the
  occasion of revelation, the abrogating and abrogated verses, the ḥadīth
  gradings, the consensus, or the jurist's reasoning.
- **The same act can receive different rulings under different schools.** The
  engine cannot adjudicate among them; the application supplies one assessment.
- **A misclassified ruling or strength passes through.** An obligation from a
  weak report, or a recommendation from a strong one, receives the category and
  strength the application supplies. The engine cannot grade the report.
- **A probable command is still an obligation.** If the application supplies
  `OBLIGATORY` with `PROBABLE` strength, the verdict is `OBLIGATORY` with a
  confidence note. A reader who treats probable confidence as permission is
  misusing the verdict.
- **An `OBLIGATORY` ruling to an indecent act returns `OBLIGATORY`.** The content
  filter Q 7:28 is not implemented as a premise. This is a deliberate scope
  choice, not a claim that the act is good.
- **The engine cannot judge intention or character.** A `FORBIDDEN` verdict does
  not mean the agent is wicked; a `RECOMMENDED` verdict does not mean the agent
  is virtuous. Sufi ethics evaluates the heart, which the engine cannot see.
- **Falsafa is not an act-verdict theory.** Ibn Rushd's perfection and political
  ethics are not represented by a deontic column.
- **Maqāṣid are not ranked.** The five necessities (religion, life, intellect,
  offspring, property) are not a single scale; a policy that protects life but
  harms property is not automatically permitted or forbidden. The engine does not
  model this.
- **No Shīʿī schools.** This is a Sunnī-focused map.
- **The projection is not the tradition's judgment.** `NEUTRAL` for `PERMITTED`
  and `DISAPPROVED` is a comparison device; it does not say the two are the same
  kind of value.

## 7. Open questions

1. Should the Muʿtazilī contrast be a separate engine, a parameter of this one,
   or only a declared rival? A separate engine would make the school contrast
   executable; a parameter would risk blending the schools.
2. Should the Ashʿarī engine have a distinct `NO_TAKLIF` verdict for silence
   instead of returning `PERMITTED`? The five-category vocabulary and the
   no-obligation doctrine pull in different directions.
3. Should `reason_judgment` be a premise at all, given that the Ashʿarī rule does
   not use reason to obligate? It earns its place only through the definitive
   conflict branch.
4. Should Q 7:28 be a `content_permits` premise, an application-level check, or a
   separate `INTERPRETIVE_CONFLICT` trigger? Adding it would import a standard
   the Ashʿarī core does not itself derive.
5. How should the engine represent abrogation, specification, the occasion of
   revelation, and the madhhab? A faithful model needs the uṣūl al-fiqh machinery,
   not only its output.
6. How should a maqāṣid engine handle conflicts among the five necessities? The
   engine should refuse to rank them without a juristic theory.
7. Should the ḥadīth grading (mutawātir/āḥād) be a premise, audit metadata, or a
   separate confidence dimension? The public `text_source` vocabulary records
   provenance but does not grade it, and contract v3 does not bind it. The
   `islamic.epistemic_strength` premise records the assessed confidence, not the
   transmission route that produced it.
8. What would count as evidence of fidelity? Not a test suite and not a
   benchmark. Expert review that reports disagreement, plus a transparent source
   trace, is the best available evidence. This page is a first step, not that
   evidence.

## Sources inspected

The SAET article is CC BY-NC and was read from a local snapshot. The SEP entries
are free public access but not open-licensed; quotations are short and
attributed. The Qur'an and the 1921 Averroes volume are public domain in the
United States. The al-Ghazālī volume is a public-domain abridgement.

| Author | Title | Edition / translation | Passage | What was inspected |
| --- | --- | --- | --- | --- |
| Qur'an | *The Koran (Al-Qur'an)* | Trans. J. M. Rodwell, Project Gutenberg #2800 (1861 translation) | Q 2:256; 4:58; 7:28; 16:90; 17:15; 49:13 | The listed verses in the running text; Rodwell's wording. |
| Atif Khalil | "Ethics in Islam" | *St Andrews Encyclopaedia of Theology*, 2025 | §2.3; §3.3; §4.1–4.3; §5 | Full article. The Ashʿarī/Muʿtazilī/Māturīdī map; the no-*taklīf* report; Muʿtazilī ʿaql; Sufi intention. |
| Frank Griffel | "al-Ghazālī" | *Stanford Encyclopedia of Philosophy*, rev. 15 January 2026 | §5 | The *Iḥyāʾ*, the reward/punishment passage, the five necessities, *maṣlaḥa mursala*. |
| Fouad Ben Ahmed and Robert Pasnau | "Ibn Rushd [Averroes]" | *Stanford Encyclopedia of Philosophy*, rev. 20 August 2025 | §6.2; §8 | The *Decisive Treatise*; "truth does not oppose truth"; ethics as the governance of cities; theoretical perfection. |
| Ibn Rushd | *The Philosophy and Theology of Averroes* | Trans. Mohammad Jamil-ur-Rahman, Baroda, 1921 | *Decisive Discourse*, pp. 26–27 | "Truth cannot contradict truth"; interpretation (*taʾwīl*) subject to the canons of Arabic. |
| al-Ghazālī | *The Alchemy of Happiness* | Trans. Claud Field, London, 1910 (abridged from a Hindustani version) | Ch. I, pp. 19–21; ch. VIII, pp. 100–101 | Self-knowledge as the key to knowledge of God; the soul's nourishment in knowledge and love of God. |
| Shiojiri Kazuko | "Reason and Revealed Law in Muʿtazilite Ethics" | *哲学・思想論叢* 18 (2000): 106–116 | Opening and abstract | Muʿtazilī values knowable by reason; al-Ashʿarī's command/prohibition account. |
| Sophia Vasalou | "Ethics as Medicine" | *Archiv für Geschichte der Philosophie* 104(3) (2022): 468–508 | Abstract and §1 | Al-Ghazālī's medical analogy, virtue, and moral education. |

**Not inspected.** A complete *Iḥyāʾ ʿulūm al-dīn*; a critical *Faṣl al-maqāl*
(Hourani 1961 or Butterworth 2001); Ibn Rushd's *Distinguished Jurist's Primer*;
any uṣūl al-fiqh manual; any ḥadīth collection with grading; Hourani, Fakhry,
Vasalou's *Moral Agents and Their Deserts*, Reinhart, Sachedina, Hallaq, or the
Oxford/Cambridge companions. The acquisition requests are recorded in the
research dossier.

## See also

- [Traditions](/research/traditions/) for the seven-way distinction used here.
- [Methodology](/research/methodology/) for software correctness versus
  philosophical adequacy.
- [Bibliography](/research/bibliography/) for source and licensing notes.
