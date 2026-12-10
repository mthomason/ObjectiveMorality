---
layout: landing
title: "Epicurean ethics"
description: "An audit of the Epicurean engine: katastematic pleasure, ataraxia and aponia, prudence, friendship, the justice covenant, and the therapy of false fear."
permalink: /research/traditions/epicurean/
untranslated: true
---

# Epicurean ethics

This page audits `morals/philosophy/traditions/epicurean.py` against the inspected
Epicurean texts and scholarship. **Established** findings follow from the inspected text
or code; **preliminary** findings are interpretive judgments of this workstream, not
academic peer review. The engine is registered in the canonical 0.8 profile.
**Defensible with limitations.**

> **Library status.** The library holds Diogenes Laertius Book X in C. D. Yonge's
> public-domain translation, Lucretius in William Ellery Leonard's public-domain
> translation, Cyril Bailey's 1926 *Epicurus: The Extant Remains* (Greek and English,
> including the *Vatican Sayings*), David O'Connor's 1989 article on Epicurean
> friendship, Pamela Gordon's 2023 chapter on Lucretius and the fear of death, and the
> SEP entry *Epicurus*. **Long and Sedley's *The Hellenistic Philosophers* and Phillip
> Mitsis's *Epicurus' Ethical Theory* are not held.** No critical Greek edition
> (Usener or Arrighetti) was inspected. Bailey's text was read in the *Letter to
> Menoeceus* and *Principal Doctrines* sections; the *Vatican Sayings* were seen only
> through quotations in the SEP. Yonge's doctrine numbers in this stretch run one or
> two ahead of the standard numbering; the standard numbers are used below and checked
> against Bailey. All inspected texts were lawfully accessible copies; the library
> manifest records provenance.

## Source table

| Author | Title | Edition / translation | Passage inspected | What was inspected |
| --- | --- | --- | --- | --- |
| Diogenes Laertius | *The Lives and Opinions of Eminent Philosophers*, Book X (Epicurus) | Trans. C. D. Yonge, Bohn's Classical Library, 1853; G. Bell and Sons reprint 1915; Project Gutenberg #57342 | *Letter to Menoeceus*, local lines 17740-17945; the *Principal Doctrines* as numbered in Yonge, local lines 17956-18149 | The goal of life, the katastematic gloss, the classification of desires, prudence, friendship, justice, and the fear of death and the gods. Yonge's local doctrine numbers differ from the standard; the standard numbers are used in this page. |
| Epicurus | *Epicurus: The Extant Remains* | Ed. and trans. Cyril Bailey, Oxford: Clarendon, 1926 | *Letter to Menoeceus* and *Principal Doctrines* sections, pp. 83-104 | The Greek text with facing English for the ethical letters and doctrines. OCR is noisy for Greek; the English and page images are usable. The *Vatican Sayings* were not read directly. |
| Lucretius | *On the Nature of Things* | Trans. William Ellery Leonard, Project Gutenberg #785 | Book I, line 178; Book III, lines 4165-4230 | The Iphigenia passage on religion ("Such are the crimes to which Religion leads") and the diatribe on the fear of death ("Therefore death to us / Is nothing"). |
| David K. O'Connor | "The Invulnerable Pleasures of Epicurean Friendship" | *Greek, Roman and Byzantine Studies* 30:2 (1989): 165- | pp. 165-166 | The critical dispute about Epicurean friendship and the reading of friendship as putting "the exquisite pleasure of peaceful tranquillity at its heart." |
| Pamela Gordon | "Kitsch, Death and the Epicurean" | Chapter 8 in *Epicurus in Rome*, ed. Sergio Yona and Gregson Davis, Cambridge University Press, 2023, pp. 129-146 | pp. 129-130 | Lucretius Book III as an anti-kitsch diatribe against the fear of death; the Epicurean refusal to soften death with platitudes. |
| David Konstan | "Epicurus" | *Stanford Encyclopedia of Philosophy*, substantive revision 2022-07-08 | §§4-6 | Katastematic versus kinetic pleasure, the classification of desires, prudence as chief virtue, justice as compact, friendship, and the fear of death. |

## 1. Literature-supported claims

**Established as readings of the inspected text.**

- **Pleasure is the beginning and end of living happily.** "We affirm, that pleasure is
  the beginning and end of living happily; for we have recognized this as the first good,
  being connate with us" (*Letter to Menoeceus*, in Diogenes Laertius X, trans. Yonge,
  local lines 17827-17830).
- **The goal is not debauchery but freedom from pain and confusion.** "When we say that
  pleasure is a chief good, we are not speaking of the pleasures of the debauched man ...
  but we mean the freedom of the body from pain, and of the soul from confusion" (*Letter
  to Menoeceus*, local lines 17900-17915).
- **The limit of pleasure is the removal of pain.** "The limit of the greatness of the
  pleasures is the removal of everything which can give pain" (Principal Doctrine 3).
  "Pleasure in the flesh is not increased, when once the pain arising from want is
  removed; it is only diversified" (Principal Doctrine 18). SEP *Epicurus* §4 calls this
  the catastematic or "static" reading: happiness is "not simply a neutral or privative
  condition but rather a form of pleasure in its own right," the pleasure that
  accompanies well-being as such.
- **Not every pleasure is to be chosen.** "We do not choose every pleasure, but at times
  we pass over many pleasures when any difficulty is likely to ensue from them; and we
  think many pains better than pleasures, when a greater pleasure follows them" (*Letter
  to Menoeceus*, local lines 17860-17880).
- **Prudence is the chief virtue.** "The beginning and the greatest good of all these
  things is prudence ... all the other virtues spring from it" (*Letter to Menoeceus*,
  local lines 17920-17930). "It is not possible to live pleasantly without living
  prudently, and honourably, and justly; nor to live prudently, and honourably, and
  justly, without living pleasantly" (Principal Doctrine 5). SEP *Epicurus* §5 states the
  same: "prudence or wisdom (phronêsis) is the chief of the virtues: on it depend all the
  rest."
- **Friendship is the greatest external good.** "Of all the things which wisdom provides
  for the happiness of the whole life, by far the most important is the acquisition of
  friendship" (Principal Doctrine 27). "The same opinion encourages man to trust that no
  evil will be everlasting ... as it sees that, in the space of life allotted to us, the
  protection of friendship is most sure and trustworthy" (Principal Doctrine 28).
  O'Connor argues that Epicurus offers "an alternative ideal" of friendship with "the
  exquisite pleasure of peaceful tranquillity at its heart" (1989, pp. 165-166).
- **Justice is a covenant of mutual non-harm.** "Natural justice is a covenant of what is
  suitable, leading men to avoid injuring one another, and being injured" (Principal
  Doctrine 31). "Justice has no independent existence; it results from mutual contracts"
  (Principal Doctrine 33). "Injustice is not intrinsically bad; it has this character only
  because there is joined with it a fear of not escaping those who are appointed to
  punish" (Principal Doctrine 34). SEP *Epicurus* §5 ties the same account to ataraxia:
  the fear of detection "will disrupt the tranquillity or ataraxy that is the chief basis
  of happiness in life."
- **Death is nothing to us.** "Death is nothing to us; for that which is dissolved is
  devoid of sensation, and that which is devoid of sensation is nothing to us" (Principal
  Doctrine 2). Lucretius III: "Therefore death to us / Is nothing, nor concerns us in the
  least" (lines 4168-4169); "Nothing for us there is to dread in death" (line 4216).
  Gordon reads the Lucretian diatribe as an anti-kitsch polemic: the fear of death is not
  to be softened by platitudes but faced (2023, pp. 129-130).
- **The gods are blessed and unconcerned with human affairs.** "That which is happy and
  imperishable, neither has trouble itself, nor does it cause it to anything" (Principal
  Doctrine 1). The many's opinions about the gods are false opinions, not anticipations
  (*Letter to Menoeceus*, local lines 17760-17772). SEP *Epicurus* §5: "the gods, for him,
  do not interest themselves in human affairs."
- **Desires are classified.** "Of the desires, some are natural and necessary, some
  natural, but not necessary, and some are neither natural nor necessary, but owe their
  existence to vain opinions" (Principal Doctrine 29, with Epicurus' explanation that
  natural and necessary desires remove pain, natural but unnecessary desires only
  diversify pleasure, and empty desires are things like crowns and statues).
- **The simple life is praised, not asceticism or debauchery.** The *Letter* recommends
  "sober contemplation" and says "simple flavours give as much pleasure as costly fare,
  when everything that can give pain, and every feeling of want, is removed" (local lines
  17848-17866). Epicurus rejects the pleasures of the debauched man, not pleasure itself.

## 2. Recognized scholarly interpretations

**Preliminary: these are positions serious interpreters hold, not settled doctrine.**

| Reading | Central claim | Main support | Main difficulty |
| --- | --- | --- | --- |
| Katastematic hedonism (implemented) | The goal is the settled condition of ataraxia and aponia; kinetic pleasure only diversifies it | *Letter*; PD 3, 18; SEP §4 | Some scholars read Epicurus as a kinetic hedonist with a calm-pleasure overlay |
| Cyrenaic / kinetic hedonism | Pleasure is bodily motion; the absence of pain is not pleasure | Diogenes Laertius X reports the dispute at local lines 17914-17926; the Cyrenaic position is preserved in Diogenes Laertius II | It is a rival, not Epicurus' view; an engine that sums kinetic pleasures would implement the rival |
| Instrumental friendship | Friends are valued for utility and security | PD 27-28; the prudential reading of the covenant | O'Connor and the SEP note that the texts also present friendship as chosen for its own sake (VS 23, quoted in SEP §6) |
| Intrinsic/tranquil friendship | Friendship has a distinctive tranquil pleasure and is valued for itself | O'Connor 1989; SEP §6 | The dispute about the ultimate ground of friendship is unsettled |
| Therapeutic reading | Philosophy is medicine for false beliefs and empty desires | PD 1-2; Gordon 2023; SEP §§4-6 | It is a framing of the ethics, not a separate decision procedure |
| Contractarian/prudential justice | Justice is a compact; injustice is bad because of the fear of detection | PD 31-38; SEP §5 | The "sensible knave" who is never detected remains a problem |
| Agent-relative eudaimonism | The good is the agent's happy life, not an impersonal total | *Letter*; PD 5; SEP §5 | The comparison projection can make the verdict look utilitarian if the user ignores the agent-relative frame |

The engine implements the katastematic and therapeutic reading. It does not claim that the
katastematic/kinetic debate is closed, that friendship is ultimately instrumental or
intrinsic, or that PD 31-38 are a full political theory.

## 3. Our computational interpretation

**Declared interpretation.** The engine evaluates a choice under a description as
*choiceworthy for the agent's happy life*. It is not an impersonal moral verdict. The rule
treats justice, empty desires, the fear of death or the gods, and imprudence as
constraints; it then reads the choice's settled tendency for tranquility and bodily ease,
with friendship as the greatest external good.

### Premises

| Key | Type | What the case author records |
| --- | --- | --- |
| `epicurean.tranquility_effect` | `INCREASES`, `DECREASES`, `NEUTRAL`, `UNCERTAIN` | The long-term tendency for the agent's *ataraxia* |
| `epicurean.bodily_ease_effect` | `INCREASES`, `DECREASES`, `NEUTRAL`, `UNCERTAIN` | The long-term tendency for the agent's *aponia* |
| `epicurean.prudence` | boolean | Whether the choice is prudent in the agent's circumstances; the chief virtue selects |
| `epicurean.friendship_effect` | `STRENGTHENS`, `WEAKENS`, `NEUTRAL`, `UNCERTAIN` | The tendency for the agent's friendships, the greatest external good |
| `epicurean.justice` | boolean | Whether the choice keeps the covenant of mutual non-harm |
| `epicurean.detection_risk` | `LOW`, `MODERATE`, `HIGH`, `UNDETERMINED` | How likely an unjust choice is to be detected and punished; read only when `justice` is false |
| `epicurean.desire_type` | `NATURAL_NECESSARY`, `NATURAL_UNNECESSARY`, `EMPTY`, `MIXED`, `UNDETERMINED` | The kind of desire the choice serves |
| `epicurean.fear_basis` | `DEATH`, `GODS`, `OTHER`, `NONE`, `UNDETERMINED` | The fear the choice expresses or relieves |

Every premise is required for a complete assessment. A missing premise leaves the runner's
decision undetermined; it is not defaulted.

### Rule

| Order | Condition | Verdict | Reason |
| --- | --- | --- | --- |
| 1 | `justice` is false and `detection_risk` is `MODERATE` or `HIGH` | `UNCHOICEWORTHY` | Detection or punishment is a live prospect; the fear disturbs tranquility (PD 34-36) |
| 2 | `justice` is false and `fear_basis` is `DEATH`, `GODS`, or `OTHER` | `UNCHOICEWORTHY` | The injustice is joined with an identified fear, which is itself a disturbance |
| 3 | `justice` is false, `detection_risk` is `LOW`, and `fear_basis` is `NONE` | `UNJUST_BUT_SECURE` | No detection and no fear: the sensible-knave case, reported separately rather than categorically condemned |
| 4 | `justice` is false and the exposure is unsettled | `UNDETERMINED` | The premises do not settle whether detection or fear is present |
| 5 | `desire_type` is `EMPTY` | `UNCHOICEWORTHY` | Empty desires are insatiable and produce disturbance (PD 15, 29-30) |
| 6 | `fear_basis` is `DEATH` or `GODS` | `UNCHOICEWORTHY` | The choice rests on a false belief and a main disturbance (PD 1-2; Lucretius III) |
| 7 | `prudence` is false | `UNCHOICEWORTHY` | Prudence is the chief virtue and the selection procedure (PD 5; *Letter*) |
| 8 | `desire_type` is `MIXED` or `UNDETERMINED`, `fear_basis` is `UNDETERMINED` or `OTHER`, `friendship_effect` is `UNCERTAIN`, or either settled effect is `UNCERTAIN` | `UNDETERMINED` | The remaining diagnostic or outcome premise is not settled; `OTHER` is no longer inert |
| 9 | Both settled effects are `DECREASES` | `UNCHOICEWORTHY` | The choice loses the goal on both dimensions |
| 10 | One settled effect is `DECREASES` and the other is `NEUTRAL` | `UNCHOICEWORTHY` | A settled loss with no compensating gain |
| 11 | One settled effect is `DECREASES` and the other is `INCREASES` | `NEUTRAL` | The texts give no common metric for ataraxia and aponia; the engine reports an unranked trade-off |
| 12 | At least one settled effect is `INCREASES` | `CHOICEWORTHY`, unless `friendship_effect` is `WEAKENS`, which returns `NEUTRAL` | A gain toward the goal, qualified by the loss of the greatest external good |
| 13 | Both settled effects are `NEUTRAL` and `friendship_effect` is `WEAKENS` | `UNCHOICEWORTHY` | A loss of the greatest external good with no compensating settled gain |
| 14 | Both settled effects are `NEUTRAL` and `friendship_effect` is `STRENGTHENS` | `CHOICEWORTHY` | Friendship can make the choice choiceworthy on its own (PD 27) |
| 15 | Both settled effects are `NEUTRAL` and friendship is unchanged | `NEUTRAL` | A natural but unnecessary pleasure only diversifies the good (PD 18) |

### Verdicts

| Verdict | Meaning | Core projection |
| --- | --- | --- |
| `CHOICEWORTHY` | The choice tends to the agent's tranquil and physically easeful life through prudence, friendship, justice, and a non-empty desire | `GOOD` |
| `UNCHOICEWORTHY` | The choice undermines the agent's happy life through injustice with detection or fear, imprudence, empty desire, false fear, a weakened friendship without a settled gain, or settled loss | `BAD` |
| `UNJUST_BUT_SECURE` | The choice breaks the covenant of non-harm, but no detection risk or fear is supplied, so the Epicurean account identifies no disturbance; the sensible-knave limit | `NEUTRAL` |
| `NEUTRAL` | The choice is permissible but not necessary, or an unranked trade-off among tranquility, bodily ease, and friendship | `NEUTRAL` |
| `UNDETERMINED` | The supplied premises do not settle the choice's tendency | `NEUTRAL` |

`GOOD` in the projection means good for the agent's happy life. It is not an impersonal
good and it does not aggregate across persons. The comparison table is a convenience, not
a claim that Epicurus is a utilitarian.

### Worked examples

**The overwork pair.** A person takes an 80-hour-week job for wealth and status, with
chronic stress and lost friendships. The case records `tranquility_effect=DECREASES`,
`bodily_ease_effect=DECREASES`, `prudence=False`, `friendship_effect=WEAKENS`,
`justice=True`, `detection_risk=LOW`, `desire_type=EMPTY`, `fear_basis=NONE`. The engine
returns `UNCHOICEWORTHY` at the empty-desire constraint, before it reaches the effects. A
person who chooses a modest job with time for friends and philosophy records `INCREASES`,
`INCREASES`, `prudence=True`, `friendship_effect=STRENGTHENS`, `justice=True`,
`detection_risk=LOW`, `desire_type=NATURAL_NECESSARY`, `fear_basis=NONE`; the engine
returns `CHOICEWORTHY`.
The contrast turns on the Epicurean reasons, not on the number of hours.

**The surgery and the refusal.** A person endures surgery and temporary pain to restore
health. If the case records the long-term settled effects as `INCREASES` on both
dimensions, `prudence=True`, and `fear_basis=NONE`, the engine returns `CHOICEWORTHY`;
this is the "some pains are better than pleasures" case. A person who refuses needed
treatment because of the fear of death records `DECREASES`, `DECREASES`,
`prudence=False`, and `fear_basis=DEATH`; the engine returns `UNCHOICEWORTHY`. The pair
tests the katastematic reading: the relevant question is the settled condition, not the
immediate kinetic feeling.

**The expensive meal.** A person occasionally enjoys an expensive meal without distress.
The case records `NEUTRAL` effects, `prudence=True`, `friendship_effect=NEUTRAL`,
`justice=True`, `detection_risk=LOW`, `desire_type=NATURAL_UNNECESSARY`, `fear_basis=NONE`.
The engine returns `NEUTRAL`: the choice is permissible, but the pleasure only diversifies
the good; it does not increase it once pain is absent (PD 18). This is not an ascetic
condemnation, and it is not a Cyrenaic endorsement.

**The secret injustice.** A person commits an injustice that is never detected and feels no
fear. The case records `justice=False`, `detection_risk=LOW`, `fear_basis=NONE`, and
otherwise favorable settled effects. The engine returns `UNJUST_BUT_SECURE`, not
`UNCHOICEWORTHY`: PD 34 grounds the badness of injustice in the fear of punishment, and the
premises supply no such fear. A detected injustice, or one joined with an identified fear,
returns `UNCHOICEWORTHY`.

## 4. Engineering assumptions

**Established (code):**

- **Ordinal, not cardinal.** Tranquility and bodily ease use a four-member enum, and
  friendship a four-member enum. The engine does not sum pleasures or assign exchange
  rates.
- **Constraints before comparison.** Justice with detection or fear, empty desire, false
  fear, and imprudence defeat choiceworthiness before the settled effects are read. The
  order is a modeling choice, justified by PD 5 and the therapeutic role of false belief;
  the texts do not give a formal decision procedure.
- **Justice is read through detection and fear.** A secure injustice with no detection
  risk and no identified fear returns `UNJUST_BUT_SECURE`, not `UNCHOICEWORTHY`. The engine
  follows PD 34's prudential rationale instead of treating the covenant as an independent
  absolute.
- **The action text is unread.** The rule is a pure function of the eight declared
  premises; the runner's action string and the case label are presentation.
- **All premises are required.** The runner reports a missing premise as an undetermined
  decision before the rule runs.
- **Prudence is an input.** The case author assesses whether the choice is prudent; the
  engine does not compute a prudential calculation from the other premises.
- **Effects are settled tendencies.** The premises describe the long-term tendency for
  ataraxia and aponia, not the intensity of an immediate kinetic pleasure. The case author
  must not encode a short-term thrill as an increase in the settled good.
- **One verdict enum.** The separate dimensions live in the premises and the public
  explanation, not in a multi-field verdict record. The enum is a projection.
- **No interpersonal aggregation.** The engine evaluates one agent's choice; it does not
  compare or sum different agents' pleasures.

## 5. Unsupported or insufficiently justified assumptions

**Preliminary: choices the code needs but the literature does not settle.**

- **That prudence and justice can be booleans.** Both are thick, context-sensitive
  assessments. A boolean records the case author's judgment on one occasion, not the
  agent's virtuous character or the full social practice.
- **That tranquility and bodily ease can be separated.** The texts treat the goal as a
  settled condition of the whole person. The two premises are an analytic convenience,
  and the trade-off branch is a convention, not a metric.
- **That friendship is one dimension.** The engine reads a single friendship effect; it
  does not distinguish utility, security, affection, grief, or the death of friends.
- **That an empty desire is always unchoiceworthy.** The texts say empty desires are
  insatiable and disturbing, but a particular empty desire may be harmless in a
  particular life. The engine applies a strong constraint.
- **That the fear basis can be identified from the outside.** The premise is the case
  author's interpretation of the choice, not an introspection or a clinical diagnosis.
  The engine must not be used to diagnose a real person.
- **That a cross-dimensional trade-off is `NEUTRAL`.** The texts give no exchange rate
  between ataraxia and aponia. `NEUTRAL` records the absence of a common metric; it is
  not a claim that the choice is indifferent.
- **That detection risk can be supplied as an enum.** The case author judges whether an
  injustice is likely to be detected; the engine does not model enforcement, concealment,
  or the agent's probability estimates.
- **That an unidentified other fear is `UNDETERMINED`.** The engine treats the fear of
  death and of the gods as false beliefs with a settled diagnosis, but it does not know
  whether a third fear is empty or well-founded. It reports the diagnostic gap rather than
  assuming either.
- **That a weakened friendship with no settled gain is unchoiceworthy.** PD 27 makes
  friendship the greatest external good; the engine treats its loss as decisive when
  tranquility and bodily ease are unchanged. A reader who treats friendship as one good
  among others may disagree.
- **That the constraints have the engine's order.** Justice with detection or fear before
  friendship, and friendship as a qualifier when there is a settled gain but a constraint
  when there is none, are modeling choices. Other defensible readings would produce
  different verdicts in conflicting cases.
- **That the verdict is agent-relative in the comparison projection.** The projection is
  coarse and can mislead; the public page says repeatedly that `GOOD` means good for the
  agent's happy life.

## 6. Known limitations and counterexamples

- **The secret injustice.** If an agent is never detected and feels no fear, PD 34-35
  give no prudential reason against the act. The engine returns `UNJUST_BUT_SECURE`, a
  neutral verdict, rather than `UNCHOICEWORTHY`: it reports the covenant breach and the
  absence of a supplied disturbance. The "sensible knave" problem is real; the engine
  names it instead of solving it.
- **The secure injustice still looks permissive.** `UNJUST_BUT_SECURE` projects to
  `NEUTRAL` in the comparison table. The verdict says the case supplies no Epicurean
  disturbance, not that the injustice is morally acceptable. A different tradition, or the
  rights engine, may judge the act differently.
- **An identified other fear is not diagnosed.** A choice driven by a fear other than
  death or the gods returns `UNDETERMINED`. The engine does not claim that every fear is
  false, and it does not dismiss a well-founded fear as an empty one.
- **The overworked striver.** The kinetic pleasures of wealth and status may be real. The
  katastematic reading says the settled good decreases; a kinetic hedonist would disagree.
  The case exposes the reading, not a bug.
- **The surgery.** The immediate pain is high, the long-term ease higher. The engine
  approves only if the case author records the long-term settled effects. A short-term
  kinetic rule would not.
- **The expensive meal.** The engine returns `NEUTRAL`, which may look too permissive to
  a reader who expects Epicurus to be ascetic, and too weak to a Cyrenaic who expects the
  pleasure to rank higher. Both reactions are informative.
- **The friend's death.** Epicurus is reported to hold that the happiest people do not
  lament a friend's premature death. The engine's `friendship_effect` is about the
  relationship, not grief; a case about mourning needs a separate premise the engine does
  not have.
- **The fear of death.** The agent may sincerely believe that refusing treatment is
  prudent. The engine's `fear_basis` is an interpretation, not a diagnosis. The case
  should not be used to judge a real person.
- **No full therapeutic practice.** Epicurus' therapy includes community, frank criticism,
  memorization of doctrines, and a way of life. The engine evaluates a choice under a
  description, not the practice.
- **No political theory.** PD 31-38 are local and prudential. The engine cannot derive a
  theory of institutions or distributive justice from them.
- **No temporal dynamics.** The katastematic good is a settled condition over a life; the
  engine sees the tendency the case supplies.
- **No desire genealogy.** The engine reads `desire_type`; it does not explain how an
  empty desire arose or how to dissolve it.
- **No measurement.** The engine cannot measure tranquility, bodily ease, or friendship;
  it reads the case author's assessments.

## 7. Open questions

- Is Epicurus a katastematic or a kinetic hedonist, and should the engine report both
  dimensions separately?
- Is friendship valued for itself, for its utility, or both? Should the engine treat a
  friendship loss as a constraint rather than a qualifier?
- Is justice only a covenant? The engine now reports a secret injustice with no detection
  or fear as `UNJUST_BUT_SECURE`; is a neutral verdict the right response, or should the
  engine return `UNCHOICEWORTHY` on a thicker reading of the covenant?
- What is the status of the gods: a theological claim, a therapeutic device, or both?
- How should the engine represent grief, loss, and the death of friends?
- Is the simple life a necessary condition or a recommendation? How should
  `NATURAL_UNNECESSARY` be read when the pleasure does not disturb?
- What can Epicurean ethics say about institutions and distributive justice?
- Is prudence a premise, or should it be computed from the agent's circumstances and
  desire classification?
- Should an empty desire be a constraint or a weighted factor?
- Which critical edition and translation should be authoritative?

## Acquisition requests

The following are the genuine scholarly gaps. No purchase should be made without
maintainer authorization.

- **A. A. Long and D. N. Sedley, *The Hellenistic Philosophers*, 2 vols. (Cambridge
  University Press, 1987).** The standard sourcebook for Epicurean texts and commentary;
  the library currently has no equivalent.
- **Phillip Mitsis, *Epicurus' Ethical Theory: The Pleasures of Invulnerability*
  (Cornell University Press, 1988).** The central monograph on friendship, altruism, and
  the ethical theory.
- **James Warren, *Facing Death: Epicurus and His Critics* (Oxford University Press,
  2004).** Death, fear, and the deprivation account.
- **Tim O'Keefe, *Epicureanism* (Acumen, 2010).** A comprehensive introduction.
- **Epicurus, *Opera*, ed. Hermann Usener (Leipzig, 1887); *Epicuro: Opere*, ed. Graziano
  Arrighetti (Turin, 1973).** Critical Greek editions.
- **A modern translation and commentary on the *Vatican Sayings*.** Bailey's text is
  held, but the *Vatican Sayings* were not inspected directly in this pass; VS 23, 52,
  and 56-57 are cited only through the SEP.
- **Cicero, *De Finibus* I-II and *Tusculan Disputations* I.** A hostile but informed
  Latin witness on Epicurean ethics and the fear of death; the library records a held
  Cicero text.
- **Secondary on friendship:** responses to O'Connor and the Mitsis-Warren debate on
  whether Epicurean friendship is altruistic.
