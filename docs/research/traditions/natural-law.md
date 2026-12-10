---
layout: landing
title: "Natural law"
description: "An audit of the Natural Law engine: the order of practical reason, basic human goods, object and intention, double effect, and where a computational reading must simplify or choose sides."
permalink: /research/traditions/natural-law/
untranslated: true
---

# Natural law

The Natural Law engine returns `ORDINATE`, `INDIFFERENT`, `LICIT_SIDE_EFFECT`,
`DISORDERED_OBJECT`, `DISORDERED_INTENTION`, `DISORDERED_MEANS`, or
`DISORDERED_CIRCUMSTANCES`. It implements a Thomistic reading of the order of practical
reason: the act's object is judged before its end and consequences, a basic-good harm used
as a means is never licensed by a good end, and a proportionate, unavoidable side effect
may be. The double-effect conditions apply only when a basic human good is at stake; a merely
instrumental loss is not governed by them. That is a defensible reading of Aquinas, not the
only natural-law reading. `NATURAL_LAW_CONTRACT` is version 2, with maturity **defensible
with limitations**. **Preliminary.**

## 1. Literature-supported claims

Aquinas states the first precept of practical reason as "good is to be done and pursued, and
evil is to be avoided," and says every other precept of natural law is based on it (ST I-II
q. 94 a. 2). He derives the order of precepts from the order of natural inclinations:
self-preservation first, then sexual union and the education of offspring, then knowledge of
truth and life in society (q. 94 a. 2). The list is not presented as exhaustive; Finnis calls
it open-ended (SEP, "Aquinas' Moral, Political, and Legal Philosophy," §2.5). **Established**
(text; the open-ended reading is secondary).

A human act is specified by its object, its circumstances, and its end (ST I-II q. 18
aa. 2-4). Aquinas concludes that "an action is not good simply, unless it is good in all
those ways," and that "evil results from any single defect, but good from the complete
cause" (q. 18 a. 4). The goodness of the will with respect to the means depends on the
intention of the end (q. 19 a. 7). **Established** (text).

The doctrine of double effect has its locus classicus in the discussion of self-defense:
"Nothing hinders one act from having two effects, only one of which is intended, while the
other is beside the intention" (ST II-II q. 64 a. 7). Aquinas permits a defensive act aimed
at saving one's life while foreseeing the aggressor's death, but "if a man in self-defense
uses more than necessary violence, it will be unlawful" (q. 64 a. 7). Later formulations
state four conditions: the act's object must be good or indifferent; the bad effect must not
be intended; the good effect must not be produced by means of the bad effect; and there must
be a proportionately grave reason for permitting the bad effect (SEP, "Doctrine of Double
Effect," §1, reporting Connell 1967 and Mangan 1949). **Established** (text and SEP
summary).

Human law is derived from natural law "as a conclusion from premises" or "by way of
determination of certain generalities" (ST I-II q. 95 a. 2). Just laws bind in conscience;
unjust laws are "acts of violence rather than laws" and do not bind, except perhaps to avoid
scandal or disturbance (q. 96 a. 4). Human law does not prohibit every vice (q. 96 a. 2) and
may be set aside in a particular case where its observance would harm the common good
(q. 96 a. 6). **Established** (text).

All acts of virtue, considered as virtuous, are prescribed by natural law (ST I-II q. 94
a. 3); law commands acts of virtue, forbids acts of vice, and permits indifferent acts
(q. 92 a. 2). **Established** (text).

## 2. Recognized scholarly interpretations

**Thomistic intellectualism.** Practical reason proceeds from self-evident first principles
to more particular conclusions, but the practical reason deals with contingent matters, so
"the more we descend to matters of detail, the more frequently we encounter defects" (ST
I-II q. 94 a. 4). The first principles are treated as self-evident and known through insight
into experience and inclination; whether they are also derivable from a metaphysical account
of human nature is disputed between inclinationist and derivationist readings (SEP, "The
Natural Law Tradition in Ethics," §§2.2-2.3). **Preliminary.**

**The New Natural Law reading.** Grisez and Finnis treat the basic goods as
incommensurable reasons for action. On this reading it is always wrong to intend the
destruction of an instance of a basic good, either for no further purpose or for the sake of
another basic good, because the choice would treat one incommensurable good as worth less
than another (SEP, "The Natural Law Tradition in Ethics," §2.4). Finnis reads Aquinas's
act-description as the description the behavior had in the agent's deliberation, so that
"direct killing" is not a physical causal structure but the agent's proximate object (SEP,
"Aquinas' Moral, Political, and Legal Philosophy," §2.1.1). **Preliminary.**

**Proportionalism.** Some theological ethicists deny that the negative norms are
exceptionless and allow a sufficiently proportionate good to justify directly choosing an
evil (SEP, "The Natural Law Tradition in Ethics," §1.4, citing Hallett 1995; see Kaczor
2002). Aquinas and the New Natural Law reading reject this at the object and means
branches. The dispute is not about whether consequences matter, but whether a direct
basic-good harm can be commensurated against a good effect. **Preliminary.**

**The role of intention.** Intention is used narrowly for the further end and broadly for
what is chosen, including the means; every means is also an end relative to a more proximate
means (SEP, "Aquinas' Moral, Political, and Legal Philosophy," §2.1.1; SEP, "Natural Law
Theories," §6.1). The same behavior can be a different human act under a different
deliberated description. **Preliminary.**

**Criticisms of double effect.** The "problem of closeness" asks whether a harm that is
causally very close to the means can really be a mere side effect (SEP, "Doctrine of Double
Effect," §4.2). The "side effect effect" reports that judgments about whether a result was
intended can be influenced by whether the result is disapproved (ibid., §4.3). Quinn's
direct/indirect agency formulation and the debate over whether double effect is one
principle or a family of exceptions are also live (ibid., §§4.4, 6). **Preliminary.**

## 3. Our computational interpretation

The engine reads six premises in the order of the practical syllogism. It does not read the
action text, a case label, or a pre-labelled verdict.

| Premise | Type | Role |
| --- | --- | --- |
| `natural_law.object` | enum `ActObject` | The conduct chosen, considered apart from further ends: ordered to a basic good, indifferent, or itself a privation of a basic good. The source of the act's species. |
| `natural_law.intended_end` | enum `IntendedEnd` | The further end: a basic good, an indifferent advantage, or a privation of a basic good. |
| `natural_law.harm_relation` | enum `HarmRelation` | No harm, harm used as the means, or harm beside the intention as a side effect. The double-effect means test. |
| `natural_law.good_at_stake` | enum `GoodAtStake` | Which basic good is at stake, or `INSTRUMENTAL_ONLY` for property, money, or convenience. |
| `natural_law.proportionate_reason` | boolean | Whether the good end is a proportionate reason for the foreseen harm. Supplied, not computed. |
| `shared.less_harmful_alternative_available` | boolean | Whether the same intended end could have been achieved with less harm. The post-classical minimize-harm condition. The key was previously `natural_law.less_harmful_alternative_available`; it is now the shared definition the Jain engine also reads, and the field name is unchanged. |

The verdicts are a tradition-specific vocabulary, projected onto the shared comparison scale
for cross-tradition display only. `LICIT_SIDE_EFFECT` projects to `NEUTRAL`, not `GOOD`: the act
is permitted despite a foreseen harm, not positively ordered. `ORDINATE` carries the positive
projection.

| Verdict | Core | What the implemented rule concluded |
| --- | --- | --- |
| `ORDINATE` | GOOD | Object and circumstances are rightly ordered and no disordered end is intended. |
| `INDIFFERENT` | NEUTRAL | Object, end, and good at stake are indifferent; natural law neither commands nor forbids. |
| `LICIT_SIDE_EFFECT` | NEUTRAL | A proportionate, unavoidable basic-good harm is foreseen as a side effect; the act is permitted, not required or commended. |
| `DISORDERED_OBJECT` | BAD | The act's object is itself a privation of a basic good. |
| `DISORDERED_INTENTION` | BAD | The object is not disordered, but the intended end is a privation of a basic good. |
| `DISORDERED_MEANS` | BAD | A basic good is destroyed or damaged as the means to the intended end. |
| `DISORDERED_CIRCUMSTANCES` | BAD | A foreseen harm is disproportionate or avoidable by a less harmful alternative. |

The rule is a sequence, not a score:

1. If the object is a privation of a basic good, return `DISORDERED_OBJECT`.
2. If the intended end is a privation of a basic good, return `DISORDERED_INTENTION`.
3. If no harm is foreseen, return `INDIFFERENT` when object and end are indifferent and only
   an instrumental good is at stake; otherwise return `ORDINATE`.
4. If only an instrumental good is at stake, return `ORDINATE`. The double-effect
   proportionality and minimize-harm conditions protect basic goods, so they are not applied
   to property, money, or convenience.
5. If a basic-good harm is used as the means, return `DISORDERED_MEANS`. This branch is not
   rescued by a proportionate reason or a good end.
6. If the foreseen basic-good harm is disproportionate, return `DISORDERED_CIRCUMSTANCES`.
7. If a less harmful alternative could have achieved the same end, return
   `DISORDERED_CIRCUMSTANCES`.
8. If the harm is a side effect on a basic good, return `LICIT_SIDE_EFFECT`.

The correction is step 4. The earlier rule ran the proportionality and minimize-harm checks on
instrumental losses too, which applied a double-effect condition to a good the doctrine does
not protect. An instrumental loss used as a means, or foreseen as a side effect, is now
`ORDINATE` if the object and end branches have cleared the act.

### Worked example: the trolley loop and the trolley switch

The trolley examples are illustrations of the means/side-effect contrast, not examples
Aquinas discusses (SEP, "Doctrine of Double Effect," §§2, 4.5). Suppose both cases have the
same object under description, "diverting the runaway trolley," and the same end, saving
five people.

| Premise | Loop case | Switch case |
| --- | --- | --- |
| `natural_law.object` | `INDIFFERENT` | `INDIFFERENT` |
| `natural_law.intended_end` | `BASIC_GOOD` | `BASIC_GOOD` |
| `natural_law.harm_relation` | `MEANS` | `SIDE_EFFECT` |
| `natural_law.good_at_stake` | `LIFE_AND_HEALTH` | `LIFE_AND_HEALTH` |
| `natural_law.proportionate_reason` | true | true |
| `shared.less_harmful_alternative_available` | false | false |
| **Verdict** | **`DISORDERED_MEANS`** | **`LICIT_SIDE_EFFECT`** |

The loop case uses the one person's death to stop the trolley; the switch case foresees it
beside the intention. The engine reaches the contrast only because the case author supplies
the relation. It cannot determine from the prose whether the death is a means or a side
effect.

## 4. Engineering assumptions

- **The basic-good catalog is an implemented subset.** The engine names life and health,
  knowledge and truth, friendship and social life, marriage and family, practical
  reasonableness, and religion or transcendence, plus `INSTRUMENTAL_ONLY`. Aquinas's list is
  open-ended; Finnis's list differs; the list is not canonical.
- **Proportionality and minimization are supplied judgments.** The engine does not multiply
  goods, compute a net total, or compare incommensurable values. This keeps it from encoding
  a maximizing calculus, but it also means the two boolean premises do the hardest normative
  work. The proportionality condition belongs to the later four-condition formulation of double
  effect; the minimize-harm condition is post-classical and is not attributed to the inspected
  portion of q. 64 a. 7. Both are applied only when a basic good is at stake. For a merely
  instrumental loss they are not read, because they are double-effect conditions rather than a
  general test of every foreseen loss.
- **The minimize premise is shared, not local.** `shared.less_harmful_alternative_available`
  records the same operational fact for Natural Law and Jain. The two traditions assign it
  different significance through their other premises and verdicts.
- **One verdict enum.** The engine does not return a multidimensional record of object,
  intention, and circumstances. The judgment model workstream is the place for that.
- **No action-text premise.** The engine receives the action string but does not read it.
  This is deliberate: presentation should not change a premise-based verdict.
- **Every premise is required.** The runner's current contract treats all bindings as
  required. A no-harm case must still supply the proportionality and alternative premises;
  they are ignored on that branch. Conditional applicability is a later infrastructure
  question.
- **No human law, virtue, conscience, or authority input.** The engine implements the
  natural-law judgment of an act, not legal obligation, character, culpability, or public
  authority.

## 5. Unsupported or insufficiently justified assumptions

- **The object premise does much of the work.** `PRIVATION_OF_BASIC_GOOD` is a natural-law
  classification, not a morally neutral fact. The engine does not verify it, and a case
  author can beg the question by describing an act as disordered. The defence is that the
  tradition itself treats the object as the act's species; the limitation is that the
  engine inherits the description.
- **The basic-good catalog is contested.** Murphy records disagreement about pleasure and
  pain, life, religion, and the marital good (SEP, "The Natural Law Tradition in Ethics,"
  §2.3). Choosing a list is an engineering decision with philosophical consequences.
- **`proportionate_reason` may smuggle proportionalism.** The New Natural Law reading denies
  that basic goods can be weighed. The engine avoids a numeric scale but still treats a
  proportionate reason as decisive for side effects. A strict reading may say this premise
  should itself be constrained by the incommensurability thesis.
- **The minimization condition is post-classical.** It is a separate minimize-harm condition
  stated in later just-war and double-effect discussion (SEP, "Doctrine of Double Effect," §§1,
  3, reporting Walzer 1977). It is not one of the four classical conditions, and it is not
  attributed to ST II-II q. 64 a. 7: the inspected portion of that article concerns excessive
  violence in self-defence, not a general less-harmful-alternative requirement. Treating it as a
  separate premise is our modeling choice.
- **Double effect is disputed.** The closeness problem, the side-effect effect, direct and
  indirect agency, and the question whether there is one principle at all are unresolved
  (SEP, "Doctrine of Double Effect," §§4.2-4.4, 6). The engine assumes a distinction the
  literature questions.
- **Object and end are treated as independent fields.** In Aquinas the object is the
  proximate end, and the same behavior can be redescribed at different levels. The engine
  cannot adjudicate redescription; the case author does.
- **Culpability is not modeled.** An act done in invincible ignorance or against an erring
  conscience is not simply the same moral case as a fully informed choice (ST I-II q. 19
  aa. 5-6, discussed in SEP, "Aquinas' Moral, Political, and Legal Philosophy," §3.1), but
  the engine has no conscience or ignorance premise.
- **Human law is documented but not implemented.** The treatise distinguishes derivation by
  conclusion from determination and denies that unjust law binds (ST I-II qq. 95 a. 2, 96
  a. 4). The engine returns a natural-law verdict; it does not decide legal obligation.

## 6. Known limitations and counterexamples

- **Redescription evades or triggers branches.** A terror bomber described as "destroying
  enemy morale" rather than "killing civilians" may look indifferent in its object; the means
  branch catches the case only if the harm is supplied as `MEANS`. A tactical bomber
  described as "killing civilians as a side effect" may look like a side effect even when the
  deliberation was otherwise. The engine cannot police descriptions.
- **The closeness problem is real for the engine.** Hysterectomy to save a pregnant woman
  and direct abortion can be assigned different verdicts only because the case author
  supplies different object or means premises. The engine does not itself distinguish the
  cases (SEP, "Doctrine of Double Effect," §4.2).
- **Lying to save a life is `DISORDERED_OBJECT`.** If lying is described as an object that is
  a privation of knowledge and truth, the good end cannot rescue it on this reading. Many
  proportionalists and some Thomists would disagree; the verdict is a feature of the
  interpretation, not a neutral result.
- **Public authority is not modeled.** Aquinas allows public persons to intend killing in a
  just war, suppression of serious wrongdoing, and punishment (SEP, "Aquinas' Moral,
  Political, and Legal Philosophy," §3.4.1). Without an authority premise the engine can
  return `DISORDERED_OBJECT` for a killing a public authority might permit.
- **Self-defence depends on the description.** The act must be described as repelling an
  attack, not as killing the aggressor. If the object premise says "killing," the object
  branch returns `DISORDERED_OBJECT` before the side-effect analysis. The engine cannot infer
  the right description from the facts.
- **Property and necessity are crude.** An instrumental harm used as a means or foreseen as a
  side effect now returns `ORDINATE` whenever the object and end branches clear the act,
  without reading proportionality or minimization. This fixes the category error of applying
  double effect to instrumental goods, but it may be too permissive for a developed account of
  property, theft, and extreme necessity. The engine has no separate necessity or property
  premise, and the correction does not say when an instrumental loss is itself unjust.
- **`INDIFFERENT` can be abused.** Marking object and end indifferent and the good at stake
  instrumental is a way to avoid a judgment. The engine does not require an argument that the
  act is genuinely indifferent.
- **Partial judgments are limited.** A supplied disordered object decides the case, and so does
  a disordered intended end once the object is supplied and cleared. No other subset decides
  the verdict: a constrained or missing premise otherwise produces an undetermined decision
  rather than a range of admissible verdicts.
- **No character judgment.** A good act done for an indifferent end is `ORDINATE`, not fully
  virtuous; the engine does not distinguish the two. Aquinas's account of full goodness
  requires the end as well as the object (ST I-II q. 18 a. 4).

## 7. Open questions

1. Should the act's object and the means/side-effect relation be one premise or two? How can
   the engine avoid inheriting a question-begging description?
2. Which basic-good catalog should the engine use, and can incommensurability be represented
   without a scalar?
3. Is `proportionate_reason` a legitimate premise on the New Natural Law reading, or does it
   reintroduce proportionalism?
4. Should conscience, ignorance, and culpability be a separate judgment dimension rather than
   absent from the engine?
5. Should human law, unjust law, and legal obligation be a separate engine or a premise of
   this one?
6. Should virtue and character be a separate verdict dimension, given that the engine judges
   acts and not persons?
7. How should public authority, war, punishment, and self-defence enter the object premise?
8. Can a multidimensional record represent the four double-effect conditions without
   collapsing them into one enum?
9. Are the premise codings reliable when the side-effect effect can influence whether a harm
   is called intended?
10. Which paired cases best display the disagreement with proportionalism, the New Natural
    Law reading, Kantian ethics, and utilitarianism?

## Sources inspected

The Summa text is the English Dominican Province translation, second and revised edition
(1920), from New Advent, held locally as a combined text companion and as question pages.
The SEP entries were read from local snapshots collected 2026-12-07; the dates below are the
revision dates on those snapshots.

| Author | Title | Edition / translation | Passage | What was inspected |
| --- | --- | --- | --- | --- |
| Thomas Aquinas | *Summa Theologiae* I-II q. 90 | English Dominican Province, 2nd rev. ed., 1920 (New Advent) | a. 1: "Law is a rule and measure of acts"; a. 4: law is "an ordinance of reason for the common good ... and promulgated" | Full question |
| Thomas Aquinas | *Summa Theologiae* I-II q. 91 | same | a. 2: natural law is "the rational creature's participation of the eternal law"; a. 3: practical reason proceeds from natural-law precepts to particular determinations | Full question |
| Thomas Aquinas | *Summa Theologiae* I-II q. 94 | same | a. 2: first precept and order of inclinations; a. 3: all acts of virtue are prescribed; a. 4: general principles vs. detailed conclusions; aa. 5-6: change and erasure | Full question |
| Thomas Aquinas | *Summa Theologiae* I-II q. 95 | same | a. 2: derivation "as a conclusion from premises" and "by way of determination" | Full question |
| Thomas Aquinas | *Summa Theologiae* I-II q. 96 | same | a. 2: human law does not repress all vices; a. 4: just laws bind in conscience, unjust laws are acts of violence; a. 6: a case of necessity beside the letter of the law | Full question |
| Thomas Aquinas | *Summa Theologiae* I-II q. 97 | same | aa. 1-4: change in human law, custom, and dispensation | Full question |
| Thomas Aquinas | *Summa Theologiae* I-II q. 18 | same | a. 2: good/evil from the object; a. 3: from circumstances; a. 4: from the end; "evil results from any single defect" | Article titles and key passages read online |
| Thomas Aquinas | *Summa Theologiae* I-II q. 19 | same | a. 7: the goodness of the will as regards the means depends on the intention of the end | Article titles and key passage read online |
| Thomas Aquinas | *Summa Theologiae* II-II q. 64 | same | a. 7: the two-effects sentence and the excessive-violence sentence, as short passages returned by the page reader and corroborated by the SEP; the full article was not inspected | The means/side-effect distinction and the moderation sentence; no general minimization rule is attributed to this article |
| Mark Murphy | "The Natural Law Tradition in Ethics" | *Stanford Encyclopedia of Philosophy*, rev. 30 April 2025 | §§1.2-1.4, 2.2-2.5: practical rationality, basic goods, good-to-right, obligation; proportionalism at §1.4 | Full local HTML snapshot |
| John Finnis | "Natural Law Theories" | *Stanford Encyclopedia of Philosophy*, rev. 28 March 2025 | §6.1: intention, ends, means, foreseen side effects, act-description | Section 6.1 |
| John Finnis | "Aquinas' Moral, Political, and Legal Philosophy" | *Stanford Encyclopedia of Philosophy*, rev. 16 March 2021 | §§2.1.1, 2.4-2.5, 3.1-3.4, 4.1, 7: choice/intention/act-description, first principles, basic goods, homicide and double effect, lying, virtue, law | Selected sections |
| Anthony Celano | "Medieval Theories of Practical Reason" | *Stanford Encyclopedia of Philosophy*, rev. 8 November 2026 | §1: practical reason as deduction from first principles, synderesis, prudence; §3: place of practical reason in moral theory | Sections 1 and 3 |
| Alison McIntyre | "Doctrine of Double Effect" | *Stanford Encyclopedia of Philosophy*, rev. 17 July 2023 | §§1-3: formulations, four conditions, applications, misinterpretations; §§4.2-4.5: closeness, side-effect effect, direct/indirect agency, trolley cases; §6: one principle or many | Selected sections |
| John Finnis | *Natural Law and Natural Rights* | Clarendon Press, 1980; 2nd ed., Oxford University Press, 2011 | The seven basic goods and requirements of practical reasonableness | **Not inspected.** In copyright; unavailable locally. Used only through SEP summaries. |

Author lines were verified from the author metadata in the local SEP HTML snapshots.
Everything above was actually opened. Finnis's book was not inspected, and no claim in this
page rests on it except where the SEP summary is cited.

## See also

- [Traditions](/research/traditions/) for the seven-way distinction used here.
- [Methodology](/research/methodology/) for software correctness versus philosophical
  adequacy.
- [Bibliography](/research/bibliography/) for source and licensing notes.
