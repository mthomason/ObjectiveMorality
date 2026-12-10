---
layout: landing
title: "Confucian role ethics"
description: "An audit of the Confucian engine: ren, li, yi, xiao, graded love, role relations, cultivation, and the Mencian and Xunzian readings it does not implement."
permalink: /research/traditions/confucian/
untranslated: true
---

# Confucian role ethics

This audits `morals/philosophy/traditions/confucian.py` against the *Analects*, the
*Mencius*, the *Xunzi*, and the secondary literature. **Established** findings follow from
the inspected text or code; **preliminary** findings are interpretive judgments of this
workstream, not academic peer review. The engine is the canonical `confucian` registration
(`CONFUCIAN_CONTRACT`, version 2). Its maturity is **defensible with limitations**. The bundled
cases and the pinned verdict fixture do not yet carry its premises and await migration.

> **Library status.** The local holdings contain Legge's public-domain translations of the
> *Analects* (1893) and *Mencius* (1895), Dubs's partial *Xunzi* (1928), the Wikisource
> Chinese originals of all three, four SEP entries, and three open-access articles. No
> critical scholarly edition, no complete modern translation of the *Xunzi*, and no
> book-length secondary study was inspected. Dubs translates Books 1-2, 4-11, 15-23 but not
> Book 29, so the *Xunzi* 29.2 claim about remonstrating with a father rests on the SEP's
> report, not on a primary translation inspected here.

## Source table

| Author | Title | Edition or translation | Passages inspected | What was inspected |
| --- | --- | --- | --- | --- |
| Confucius | *Analects* | Legge, *The Chinese Classics* I (1893), public domain | 1.2, 2.3, 2.7, 3.3, 3.26, 4.10, 4.16, 6.18, 6.30, 7.30, 9.11, 12.1, 12.2, 12.11, 12.22, 13.18, 13.23, 15.18, 17.2, 17.11 | Translation and Chinese original; Legge's chapter numbering differs in places, and modern numbers are used here. |
| Mencius | *Mencius* | Legge, *The Chinese Classics* II (1895), public domain | 1A7, 2A6, 3A5, 3B9, 4A17, 4A27, 6A6, 6A10, 7A15, 7A35, 7A45, 7A46, 7B31 | Translation and Chinese original. |
| Xunzi | *Xunzi* | Dubs, *The Works of Hsüntze* (1928), public domain, partial | Books 1, 9, 19, 23 | Translation and Chinese original; Book 29 was not available in this translation. |
| Mark Csikszentmihalyi | "Confucius" | *Stanford Encyclopedia of Philosophy*, rev. 2024 | Full entry, especially §§3-5 | Secondary synthesis with cited passages. |
| Bryan W. Van Norden | "Mencius" | *Stanford Encyclopedia of Philosophy*, rev. 2024 | Full entry, especially §§2-4 | Secondary synthesis with cited passages. |
| Paul R. Goldin | "Xunzi" | *Stanford Encyclopedia of Philosophy*, rev. 2025 | Full entry, especially §§2-3 | Secondary synthesis with cited passages. |
| David B. Wong | "Chinese Ethics" | *Stanford Encyclopedia of Philosophy*, rev. 2023 | §§2.1-2.6, 3.1-3.2 | Confucian and Mohist sections. |
| Zhongjiang Wang | "The Multiple Dimensions of Confucian Relational Ethics and the 'Way of Being With'" | *Religions* 13 (2022): 922, CC BY | Abstract and introduction | Relational-ethics interpretation and its critique of the "hierarchy of association" reading. |
| Ting-mien Lee | "Interstate Relational Ethics: Mengzi and Later Mohists in Dialogue" | *Religions* 14 (2023): 659, CC BY | Abstract and introduction | Revisionist reading of the Mengzi-Mohist dispute. |
| Rouzhu Wang | "For the Common Good: The Symbiosis between Individual and Community in the Philosophy of Xunzi" | *Religions* 14 (2023): 553, CC BY | Abstract and introduction | Xunzian account of desire, social division, and ritual formation. |

## 1. Literature-supported claims

- **Ren is both comprehensive excellence and care for others.** In 12.22 Confucius answers
  "What is ren?" with "It is to love others." In 6.30 he describes the humane person as
  wishing to establish himself and establishing others, and wishing to be distinguished and
  helping others to be distinguished. In 7.30 he asks whether ren is far off: "I wish to be
  humane, and lo! humanity is at hand." **Established** as text (Legge; Chinese original).
- **Ren is rooted in filial and elder conduct.** You Ruo says filial piety and fraternal
  submission are "the root of all benevolent actions" (1.2). Mencius 4A27 says the richest
  fruit of benevolence is serving one's parents and the richest fruit of righteousness is
  obeying one's elder brothers. **Established** as text.
- **Li is not mere ritual furniture.** Confucius says a person without ren has nothing to do
  with the rites (3.3); rites performed without reverence and mourning without sorrow are
  unbearable (3.26); "Are gems and silk all that is meant by propriety?" (17.11). In 12.1 he
  tells Yan Yuan that to subdue oneself and return to propriety is ren, and lists the four
  things contrary to propriety that one should not look at, listen to, speak, or move
  toward. **Established** as text.
- **Li and humane substance must be blended.** Analects 6.18: "Where the solid qualities are
  in excess of accomplishments, we have rusticity; where the accomplishments are in excess of
  the solid qualities, we have the manners of a clerk. When the accomplishments and solid
  qualities are equally blended, we then have the man of virtue." 9.11 describes the teacher
  broadening the student with culture and restraining him with li. **Established** as text.
- **Yi is the fitting course, contrasted with gain.** The junzi "does not set his mind either
  for anything, or against anything; what is right he will follow" (4.10); "The superior man
  is conversant with righteousness; the mind of the mean man is conversant with gain" (4.16);
  the superior man "in everything considers righteousness to be essential" and performs it
  according to li (15.18). Mencius 6A10 chooses righteousness over life when the two cannot
  be kept together. **Established** as text.
- **Xiao requires reverence, not merely support.** "The filial piety of now-a-days means the
  support of one's parents. But dogs and horses likewise are able to do something in the way
  of support; without reverence, what is there to distinguish?" (2.7). Parents are served,
  buried, and sacrificed to according to propriety (2.5); one remonstrates gently when they
  are wrong (4.18). Mencius 7A15 says children carried in arms all know to love their
  parents and, when grown, to respect their elder brothers; filial affection is the working
  of benevolence and respect for elders the working of righteousness. **Established** as text.
- **Care is graded and then extended.** Mencius 7A45: the superior man is kind to creatures
  but not loving, loving to people generally but not affectionate; he is affectionate to his
  parents and lovingly disposed to people generally, and lovingly disposed to people
  generally and kind to creatures. 7A46: the benevolent embrace all in their love but are
  most earnest about kin and the worthy. 7B31: extend the feeling that cannot bear one thing
  to what one can bear. 3A5 asks whether one's affection for a nephew is like one's affection
  for a neighbor's infant and charges the Mohist with giving things "two roots." Mencius
  1A7 extends treatment of one's own elders and young to the elders and young of others.
  **Established** as text.
- **Roles are constitutive of the normative order.** Analects 12.11: government obtains when
  "the prince is prince, and the minister is minister; when the father is father, and the son
  is son." Xunzi 9 grounds human social organization in distinctions (fen) and yi: people can
  form groups because of distinctions, and distinctions are carried out through yi. Xunzi 19
  says the former kings established li and yi because unregulated desire leads to contention.
  **Established** as text.
- **Cultivation is practice, learning, and formation.** Analects 17.2: "By nature, men are
  nearly alike; by practice, they get to be wide apart." 2.3 contrasts government by law and
  punishment with government by virtue and li, which gives people a sense of shame. Xunzi 1:
  "Study should never stop"; blue dye comes from indigo but is bluer; the superior man
  broadens his learning and daily examines himself. Xunzi 23: "The nature of man is evil; his
  goodness is only acquired"; crooked wood must be steamed and straightened, and people need
  teachers, laws, li, and yi. **Established** as text.

## 2. Recognized scholarly interpretations

- **Virtue ethics versus role ethics versus relational ethics.** The SEP treats the virtue
  reading as common but contested: Confucian texts discuss virtues and ideals of the person,
  yet may not give character traits explanatory priority over right action in the way a
  modern virtue ethic does (§2.1). Ames and Rosemont defend a role-ethics reading in which
  prescribed social roles are the normative guide. Wang 2022 argues that Confucian ethics is a
  universal relational ethics of "being with" others, not merely a hierarchy of association
  that cannot reach strangers. These are live disagreements, not settled doctrine.
  **Preliminary.**
- **Ritual: instrumental or definitional?** The SEP distinguishes an instrumental reading,
  on which li cultivates and expresses a ren already present, from a definitional reading, on
  which li is constitutive of ren (§2.2, citing Shun and Chenyang Li). The engine treats li as
  a separable input, which is closer to the instrumental side; the page records this as a
  choice, not a resolution. **Preliminary.**
- **Mencius versus Xunzi on human nature and cultivation.** Mencius holds that people have
  incipient tendencies toward benevolence, righteousness, propriety, and wisdom, and that
  cultivation extends these sprouts (2A6, 6A6, 7B31; SEP "Mencius" §§2-3). Xunzi holds that
  human nature is bad and goodness is acquired through conscious activity, teachers, laws,
  li, and yi (Xunzi 23; SEP "Xunzi" §§2-3). The SEP notes that the two may partly talk past
  each other because they use different senses of *xing*; even so, Mencius emphasizes
  extending what is innate, while Xunzi emphasizes transforming it. **Established** as
  scholarly report; **preliminary** as a characterization of the disagreement.
- **Graded love versus impartial care.** Mencius criticizes Mozi's *jian ai* as denying the
  father (3B9) and argues that affection for a nephew is not the same as affection for a
  neighbor's infant (3A5). The SEP's "Chinese Ethics" surveys the dispute and notes that
  modern scholarship disagrees about whether Mohist *jian ai* requires equal care or only
  inclusive concern (§3.1-3.2). Lee 2023 argues that the Mengzi-Mohist dispute is
  substantially about relations between states, not only individuals. The engine implements
  the Mencian graded reading and does not adjudicate the Mohist dispute. **Preliminary.**
- **The "Confucian" label and the text.** The SEP's "Confucius" entry stresses that the
  historical sources are plural and that the *Analects* is a selection from a larger
  circulating corpus (§§1-2). The engine selects a coherent textual author centered on the
  *Analects*; it does not claim to recover the historical Kongzi. **Established** as
  scholarly report; **preliminary** as a modeling choice.
- **Situational judgment over rules.** The SEP's "Chinese Ethics" emphasizes that the
  *Analects* and *Mencius* present practical, dialogical judgments and that Mencian rightness
  is a matter of timeliness and judgment in the situation (§§1, 2.5). A rule engine is a
  reconstruction, not a claim that the tradition has a decision procedure. **Preliminary.**

## 3. Our computational interpretation

The engine implements a **role-and-cultivation reading centered on the Analects**, with
Mencian graded love and Xunzian ritual formation. An action is exemplary when it is moved by
humane concern, carried in fitting ritual and role form, chosen for rightness rather than
advantage, honors filial and elder obligations where they bear on the case, and gives kin the
priority that graded love requires before care is extended outward. The order of care is
**role-relative**: a public office may impose an impartial duty that overrides kin preference.
The engine does not reduce the tradition to a slogan: each premise records a distinct
dimension, and each branch has a textual anchor.

### Premises

| Key | Type | What the case author records | Textual anchor |
| --- | --- | --- | --- |
| `confucian.humane_concern` | boolean | The action is moved by concern for the affected person's good, not merely appearance, obedience, or advantage. | 4.3, 6.30, 12.22 |
| `confucian.ritual_fit` | boolean | The action's outward form and manner fit the agent's role and the occasion. | 3.3, 3.26, 12.1, 17.11 |
| `confucian.rightness_over_advantage` | boolean | The action is chosen because it is fitting, not because it is advantageous. | 4.10, 4.16, 15.18; Mencius 6A10 |
| `confucian.filial_conduct` | enum: `HONORED`, `VIOLATED`, `NOT_AT_ISSUE` | How the action treats parents and elders where their claims bear on the case. | 1.2, 2.5-2.8, 4.18-4.21; Mencius 4A27, 7A15 |
| `confucian.care_order` | enum: `KIN_FIRST`, `EQUAL_CARE`, `KIN_LAST`, `NOT_AT_ISSUE` | How the action orders care among kin and non-kin when their claims compete, or that no such competition arises. It is read together with public duty: in a public office, kin-last or equal care may be the fitting impartial order. | Mencius 3A5, 7A45, 7B31; Analects 13.18 |
| `confucian.public_duty` | enum: `NOT_AT_ISSUE`, `UPHELD`, `VIOLATED` | Whether the action gives an impartial public duty its due where the agent's office imposes one. `VIOLATED` records private or kin advantage overriding the role; `UPHELD` records recusal or equal application of the role's rules. | Analects 12.11; Xunzi 9; yi in 4.10, 4.16, 15.18 |

Each premise is an input, not a conclusion. `humane_concern` and
`rightness_over_advantage` record motives; `ritual_fit` records the fit of form;
`filial_conduct`, `care_order`, and `public_duty` record the relational and role shape of the
action. `NOT_AT_ISSUE` is the honest label when no kin claim competes with a non-kin claim,
such as saving one of two strangers, or when no public office bears on the case. `KIN_FIRST`
is only for a genuine private competition. The case author should not invent a conflict, and
the engine does not treat an absent kin claim as equal care. The rule then applies the
declared reading.

### Rule

| Order | Condition | Verdict | Reason |
| --- | --- | --- | --- |
| 1 | `rightness_over_advantage` is false | `PETTY` | The junzi understands yi; the petty person understands gain (4.16). A gain-driven act cannot be exemplary even if it looks humane or ritually correct. |
| 2 | `public_duty` is `VIOLATED` | `PUBLIC_DUTY_VIOLATED` | An office that requires impartiality is used for private or kin advantage. Yi in a role is not satisfied by filial feeling or a private kin-first order. |
| 3 | `filial_conduct` is `VIOLATED` | `UNFILIAL` | Xiao is the root of ren (1.2) and the substance of ren and yi (Mencius 4A27). |
| 4 | `public_duty` is `NOT_AT_ISSUE` and `care_order` is `EQUAL_CARE` or `KIN_LAST` | `UNGRADED_CARE` | The implemented Mencian reading requires graded care when kin and non-kin claims genuinely compete (7A45, 7B31); equal care is the Mohist rival, and inverted private care is disordered. With a public duty at issue, the role redefines the fitting order. |
| 5 | `humane_concern` and `ritual_fit` | `EXEMPLARY` | Substance and form are blended (6.18). |
| 6 | `humane_concern` only | `UNREFINED` | Substance exceeds form; the person is good but unformed (6.18). |
| 7 | `ritual_fit` only | `RITUALISTIC` | Form exceeds substance; the rites lack the humane heart (3.3, 3.26). |
| 8 | neither | `UNFORMED` | A correct aim without humane concern or ritual form is not yet a Confucian excellence. |

`NOT_AT_ISSUE` is not a failure. Saving one of two strangers, or an act that affects only kin,
raises no order-of-care question. The engine does not convert the absence of a kin claim into
`UNGRADED_CARE`. Neither does it convert a magistrate's recusal into inverted private care:
when `public_duty` is `UPHELD`, the private graded-care gate does not fire. A magistrate who
favors his son returns `PUBLIC_DUTY_VIOLATED`, not `EXEMPLARY`.

### Verdicts

| Verdict | Meaning | Core projection |
| --- | --- | --- |
| `EXEMPLARY` | Humane, ritually fitting, right, filial where relevant, and graded in care. | `GOOD` |
| `RITUALISTIC` | Correct ritual and role form without humane concern. | `NEUTRAL` |
| `UNREFINED` | Humane concern and rightness without fitting ritual form. | `NEUTRAL` |
| `PETTY` | Advantage chosen over rightness. | `BAD` |
| `UNFILIAL` | A direct failure of filial or elder conduct. | `BAD` |
| `PUBLIC_DUTY_VIOLATED` | An impartial public duty is overridden by private or kin advantage. | `BAD` |
| `UNGRADED_CARE` | Private care not ordered from kin outward as the implemented reading requires. | `NEUTRAL` |
| `UNFORMED` | Right aim without humane concern or ritual form. | `NEUTRAL` |

The `NEUTRAL` projection is coarse. It marks a defective or incomplete action that the
engine does not claim harms anyone; it is not a claim of moral indifference.

### Worked example

The ruler of She tells Confucius that a son who reports his father's sheep theft is upright.
Confucius replies that in his part of the country fathers conceal their sons' misconduct and
sons conceal their fathers', and that uprightness is found in this (Analects 13.18). A case
author can encode the concealment as `humane_concern=True`, `ritual_fit=True`,
`rightness_over_advantage=True`, `filial_conduct=HONORED`, `care_order=KIN_FIRST`, and the
engine returns `EXEMPLARY`. Changing only `filial_conduct` to `VIOLATED` and
`care_order` to `KIN_LAST` returns `UNFILIAL`. Changing only `care_order` from `KIN_FIRST` to
`EQUAL_CARE` returns `UNGRADED_CARE`. The contrast pair is the tradition's own: the first
change is the filial root of ren, and the second is the Mencian rejection of equal care.

When no kin claim arises, the order-of-care gate does not fire. Saving one of two strangers can
be encoded with `care_order=NOT_AT_ISSUE`; if the other premises fit, the engine can return
`EXEMPLARY` rather than treating the situation as equal care.

The role-relative correction is best shown by holding the private facts constant. A magistrate
who favors his son can be encoded with `humane_concern=True`, `ritual_fit=True`,
`rightness_over_advantage=True`, `filial_conduct=HONORED`, `care_order=KIN_FIRST`, and
`public_duty=VIOLATED`; the engine returns `PUBLIC_DUTY_VIOLATED`, not `EXEMPLARY`. With
`public_duty=NOT_AT_ISSUE`, the same private facts return `EXEMPLARY` for a private act. A
magistrate who recuses himself because his son is a party can be encoded with
`public_duty=UPHELD` and `care_order=KIN_LAST`; the engine returns `EXEMPLARY`, not
`UNGRADED_CARE`, because the public duty redefines the fitting order.

## 4. Engineering assumptions

- **Thick premises are supplied, not derived.** `humane_concern`, `ritual_fit`,
  `filial_conduct`, and `care_order` are judgments about a described action. The engine
  cannot verify motives, read the agent's history, or inspect the situation. The case author
  bears the interpretive burden.
- **Precedence is lexicographic.** The texts do not give a decision order. The engine checks
  rightness first, then public duty, then filial conduct, then the private order of care, then
  the ren/li matrix. This is a computational choice; other orders would produce different
  verdicts in conflicting cases. A test pins the chosen precedence.
- **The order of care is role-relative.** Private graded love and a public office's
  impartiality are recorded by separate premises. The engine does not infer the office, its
  duties, or the agent's role from the action text.
- **Li and ren are separable inputs.** The engine can return `RITUALISTIC` (li without ren)
  and `UNREFINED` (ren without li). On a strict reading of 3.26 and 17.11, reverence is
  constitutive of proper li, so "li without ren" may be a diagnostic abstraction rather than
  a possible full performance of li.
- **Graded love is reduced to kin versus non-kin.** Mencius 7A45 gives a three-level order
  (parents, people, creatures) and 7A46 adds the worthy; the engine reads `KIN_FIRST`,
  `EQUAL_CARE`, `KIN_LAST`, and the no-competition label `NOT_AT_ISSUE`. It does not model
  degrees within kinship or the people-versus-creatures distinction.
- **The action text is unread.** The engine reads only the typed premises, so a
  presentational change in the action description or case label cannot change the verdict.
- **One action, not a life.** The engine has no representation of habituation, learning,
  reflection, moral stages, or the long formation Xunzi describes. `EXEMPLARY` names an
  action-context that fits the ideal, not a person who has achieved it.
- **No relational-self metaphysics.** The engine records relation-shaped facts and a care
  order. It does not represent the self as constituted by roles, the five relationships, or
  the family-state continuum.
- **No ritual content.** It does not model mourning periods, music, sacrifice, sumptuary
  rules, or the aesthetics of ritual performance. `ritual_fit` is a single boolean.

## 5. Unsupported or insufficiently justified assumptions

- That ren can be a boolean motive input. In the *Analects* ren is a comprehensive,
  cultivated excellence, sometimes a particular virtue, and sometimes the whole of ethical
  excellence (SEP "Confucius" §4; "Chinese Ethics" §2.1). A boolean records one occasion's
  motive, not the virtue.
- That xiao can be judged action by action. The tradition treats filial piety as a lifelong
  relation with mourning, remembrance, and remonstrance (2.5, 2.7, 4.18-4.21; Mencius 4A27,
  7A15). One enum cannot carry that history.
- That a lexicographic precedence is Confucian. The tradition stresses situational judgment
  and the fittingness of yi (SEP "Chinese Ethics" §§1, 2.5; Mencius 4A17, 5A2). A fixed order
  is a programmatic simplification.
- That `rightness_over_advantage` captures yi. Yi is both the agent's reason and the
  objective fittingness of the act; the premise records only the agent's governing reason.
- That `ritual_fit` and `humane_concern` are independent. The texts make reverence and grief
  part of proper ritual (3.26, 17.11), so the separation is analytic convenience.
- That the Mencian graded reading is the Confucian reading. Xunzi and later Neo-Confucians
  develop different accounts of nature, ritual, and moral psychology; the engine selects one
  strand.
- That `EQUAL_CARE` is a single position. The Mohist *jian ai* is disputed: it may require
  equal care, inclusive concern, or a division of moral labor (SEP "Chinese Ethics"
  §§3.1-3.2; Lee 2023). The engine's enum flattens that debate.
- That a general public-duty premise is Confucian. The inspected texts treat roles and yi as
  constitutive of the normative order (Analects 12.11; Xunzi 9), but they do not state a
  general rule of official impartiality. `public_duty` is an interpretive extension of role
  fit and yi; the engine cannot derive the office's duties from the action.

## 6. Known limitations and counterexamples

- **The drowning sister-in-law (Mencius 4A17).** Mencius says the customary rule against
  physical contact between men and women is suspended to rescue a drowning sister-in-law;
  the rescue is right. The engine's `ritual_fit=False` would return `UNREFINED` if humane
  concern and rightness are true, but the case is better described as li rightly overridden,
  not li absent. The boolean cannot distinguish the two.
- **Shun's marriage and his father (Mencius 5A2, 7A35).** Mencius defends Shun's marriage
  without informing his parents and his willingness to carry his father into hiding and
  abandon the empire. A case author can encode these as `filial_conduct=HONORED`, but a
  surface reading would mark them `VIOLATED`. The engine cannot derive the Mencian judgment.
- **The father-son concealment (Analects 13.18).** The engine can return `EXEMPLARY` for
  concealment in a private case. That fits the passage, but it ignores the theft victim, the
  possibility of restitution, the rule of law, and the Xunzian tradition that a son should
  follow yi rather than a father's disgraceful wish (Xunzi 29.2, cited in SEP "Chinese
  Ethics" §2.4 from a translation not inspected here). If the son or father holds a public
  office, `public_duty` can record the role's impartiality, but the engine cannot infer it
  from the relationship.
- **Ritual without humane concern.** `RITUALISTIC` projects to `NEUTRAL`, but Confucius says
  rites without reverence are unbearable (3.26). The core projection understates the text's
  severity; the verdict gloss carries the criticism.
- **Beneficial but gain-driven action.** `PETTY` is returned whenever the governing reason is
  advantage, even if the action benefits others. The engine has no consequence premise and
  does not weigh outcomes.
- **Impartial care.** `UNGRADED_CARE` projects to `NEUTRAL` and its gloss says the act does
  not fit the implemented reading. It is not a refutation of Mohism, and a reader should not
  treat the verdict as one.
- **No cultivation.** A single action cannot show a cultivated character. The engine cannot
  distinguish a habituated sage from a lucky beginner who performs the same act once.
- **No relational self.** Wang 2022 argues that Confucian ethics is a universal relational
  ethics of "being with" others; the engine reads a care order and role fit but does not model
  persons as relationally constituted.
- **Public duty is a single supplied premise.** It does not distinguish a judge, a magistrate,
  a minister, a teacher, or a family head, and it does not say what the office requires. A case
  author can overstate impartiality where the role actually permits partiality, or understate
  it where the role forbids it.
- **Gender and hierarchy.** The classical texts assume roles and hierarchies the engine does
  not examine; the SEP discusses both the positive and the patriarchal readings of the
  tradition ("Chinese Ethics" §§2.10-2.11). The engine is silent on them.

## 7. Open questions

- Should `ritual_fit` distinguish "no fitting form" from "the usual form is rightly
  overridden," as in the drowning sister-in-law case?
- Should the order of care be a degree or a scale (parents, siblings, kin, community,
  strangers, creatures) rather than a tripartite enum?
- Should public duty be split by office (judge, minister, teacher, family head) so that the
  role's impartiality is stated rather than compressed into one enum?
- Should xiao be split into relation-specific premises (parent, elder sibling, ruler) so that
  the Shun cases can be modeled without collapsing them into one enum?
- Should the Mencius-Xunzi disagreement be two engines, a parameter, or a comparison note?
- Can cultivation be modeled diachronically without turning the action-level verdict into a
  character score?
- Is a lexicographic rule defensible for a tradition that treats yi as situational fittingness
  and gives no decision procedure (SEP "Chinese Ethics" §§1, 2.5)?
- Should Mohist equal care be a separate engine and a comparison, rather than an
  `UNGRADED_CARE` verdict inside this one?
- Which critical edition and complete translation should be authoritative, and can the
  Legge OCR be replaced with a verified text?

## Acquisition requests

- Knoblock, *Xunzi: A Translation and Study of the Complete Works* (3 vols.) or Hutton,
  *Xunzi: The Complete Text* — for Book 29 and a complete primary basis.
- Slingerland, *Confucius: Analects* (with traditional commentaries) or Ames and Rosemont,
  *The Analects of Confucius: A Philosophical Translation* — for a modern translation and
  commentary.
- Van Norden, *Mengzi: With Selections from Traditional Commentaries*.
- Shun, *Mencius and Early Chinese Thought*; Ivanhoe, *Confucian Moral Self Cultivation*;
  Ames and Rosemont, *Confucian Role Ethics*; Fingarette, *Confucius: The Secular as Sacred*.
- A verified Chinese text edition (Yang Bojun, *Lunyu yizhu*; or a critical *Mengzi* and
  *Xunzi* edition) to replace OCR-dependent chapter checks.
