---
layout: landing
title: "Aristotelian virtue ethics"
description: "An audit of the corrected Aristotelian engine: action quality, character on an occasion, the conditions for virtue, continence and incontinence, and the mean as an expert input."
permalink: /research/traditions/aristotelian/
untranslated: true
---

# Aristotelian virtue ethics

This page audits the corrected engine in `morals/philosophy/traditions/aristotelian.py`
against the *Nicomachean Ethics*, the *Eudemian Ethics*, the *Magna Moralia*, and recent
open-access scholarship. **Established** findings follow from the inspected text or code;
**preliminary** findings are this workstream's interpretive judgments, not peer review.

> **Status.** `CorrectedAristotelianEngine` and its local contract
> `CORRECTED_ARISTOTELIAN_CONTRACT` (version 4) are the canonical `aristotelian` registration;
> the published name `AristotelianEngine` refers to the same class. The evaluand is an agent's
> character as expressed on one occasion; action quality is reported as a separate dimension.
> The contract interpretation is `aristotelian.character-on-an-occasion.v4`, maturity
> **defensible with limitations**. The bundled cases and the pinned verdict fixture still carry
> the version 1 outcome facts and await migration. The old outcome branches are not part of the
> corrected reading.

## Source table

| Author | Title | Edition or translation | Passages inspected | What was inspected |
| --- | --- | --- | --- | --- |
| Aristotle | *Nicomachean Ethics* | Bartlett and Collins (University of Chicago Press, 2011) | I.7, 1098a16-20; II.4, 1105a28-b; II.6, 1106a36-1107a; VI.13, 1144b-1145a; VII.1, 1145a15-b; VII.8, 1151a | Translation with Bekker numbers. The volume's Introduction and Interpretive Essay are not in the scan. |
| Aristotle | *Nicomachean Ethics* | Project Gutenberg eBook #8438; translator not named in the file | Books I, II, VI, and VII, continuous reading around the cited passages | Complete English text used to read the surrounding argument; it lacks Bekker numbers and is not used for standard citation. |
| Aristotle | *Magna Moralia* | St. George Stock, in W. D. Ross (ed.), *The Works of Aristotle* IX (Oxford: Clarendon, 1915) | I.4, 1184b-1185a | Public-domain translation. Authorship of the *Magna Moralia* is disputed; it is used only as corroboration. |
| Aristotle | *Eudemian Ethics* | J. Solomon, in W. D. Ross (ed.), *The Works of Aristotle* IX (Oxford: Clarendon, 1915) | II.11, 1227b | Public-domain translation; the definition of moral virtue as a habit of choosing the mean and the claim that virtue makes the aim right. |
| SEP, Richard Kraut | "Aristotle's Ethics" | Stanford Encyclopedia of Philosophy | Sections 5.1-5.2, 6, and 7 | The mean relative to us, the no-decision-procedure claim, the reciprocity of virtue and *phronesis*, and *akrasia*. |
| SEP, Rosalind Hursthouse and Glen Pettigrove | "Virtue Ethics" | Stanford Encyclopedia of Philosophy | Section 1.1 | Virtue as a disposition "well entrenched in its possessor"; the agent-centered framing. |
| Glen Koehn | "The Archer and Aristotle's Doctrine of the Mean" | *Peitho. Examina Antiqua* 1(3) (2012): 155-168; CC BY 4.0 | The abstract, Hursthouse's "false doctrine" objection, the sufficiency account, and the archer section | A defense of the mean as sufficiency for an objective rather than an arithmetic average or a balance of opposites. |
| Jonas Holst | "Rationality, Virtue and Practical Wisdom in Aristotle's *Nicomachean Ethics*" | *Topoi* 43(3) (2024): 857-866; CC BY 4.0 | Abstract, introduction, the account of the soul's bipartition, and the discussion of virtue and *phronesis* integration | An argument that the rational/non-rational partition is less stable than the standard reading assumes and that deliberate choice and *phronesis* are integrated. |
| Carlo Natali | "Bonheur et unification des vertus chez Aristote" | *Journal of Ancient Philosophy* 1(1) (2007): 1-24; CC BY 4.0 | English abstract and sections I-II.a | The *Eudemian Ethics* unifies the virtues through *kalokagathia*; the *Nicomachean Ethics* unifies them through their connection to the best and most perfect life; the strategies are compatible. |
| Angelo Antonio Pires de Oliveira | "Nicomachean Ethics VI.9: Good Deliberation and Phronesis" | *Princípios* 24(44) (2017): 9-41; CC BY-NC-SA 4.0 | Abstract, introduction, and conclusion (pp. 9-11, 30-32) | Good deliberation concerns what conduces to the end; *phronesis* presupposes a good end but does not provide it. |

Not inspected: a critical Greek edition with apparatus; the complete Bartlett and Collins
Introduction and Interpretive Essay; Broadie, Hursthouse, McDowell, or Irwin on the mean and
the unity thesis; a current monograph on Aristotelian particularism. Chong, "Wisdom,
Political Expertise and the Unity of Virtues in Aristotle" (*Phronesis*, 2024), is
access-located but was not acquired or inspected.

The engine's coercion premise definition cites NE III.1, 1109b30-1111b3. That passage was not
separately inspected for this page; the coercion row reports the engine's recorded semantics,
together with the NE II.4 condition on choice that the inspected text supports.

## 1. Literature-supported claims

- **The human good is an activity of soul in accordance with virtue, over a complete life.**
  "The human good becomes an activity of soul in accord with virtue, and if there are several
  virtues, then in accord with the best and most complete one. But, in addition, in a
  complete life. For one swallow does not make a spring" (NE I.7, 1098a16-20). **Established
  as text.**
- **Virtue is a characteristic marked by choice, in the mean relative to us, defined by the
  prudent person.** "Virtue, therefore, is a characteristic marked by choice, residing in the
  mean relative to us, a characteristic defined by reason and as the prudent person would
  define it" (NE II.6, 1106b36-1107a). **Established as text.**
- **Virtuous action requires knowledge, choice for its own sake, and a stable state.**
  Deeds "are not done justly or moderately if they are merely in a certain state, but only if
  he who does those deeds is in a certain state as well: first, if he acts knowingly; second,
  if he acts by choosing and by choosing the actions in question for their own sake; and,
  third, if he acts while being in a steady and unwavering state" (NE II.4, 1105a28-b).
  **Established as text.**
- **Continence is praiseworthy and incontinence blameworthy.** "Self-restraint and
  steadfastness seem to fall among things serious and praiseworthy, lack of self-restraint as
  well as softness among things base and blameworthy"; the incontinent person "knowing that
  what he does is base, acts on account of his passion, while the self-restrained person,
  knowing that his desires are base, does not follow them, on account of his reason"
  (NE VII.1, 1145b). **Established as text.**
- **Vice is in accord with choice; incontinence is contrary to it.** "Lack of self-restraint
  is not vice (but perhaps it is in a certain way): lack of self-restraint is contrary to
  one's choice, vice in accord with one's choice"; the licentious person "is not
  characterized by regret," while every person lacking self-restraint "is apt to feel regret"
  (NE VII.8, 1151a). **Established as text.**
- **Virtue and practical wisdom imply each other.** "It is not possible to be good in the
  authoritative sense in the absence of prudence, nor is it possible to be prudent in the
  absence of moral virtue"; "all the virtues will be present when the one virtue, prudence,
  is present" (NE VI.13, 1144b-1145a). **Established as text; the strength of the unity
  thesis is disputed.**
- **The mean is relative to the agent and situation, not an arithmetic average.** The mean
  relative to us "is that which neither takes too much nor is deficient," and it is not one
  thing for all, as the trainer does not prescribe the same food to Milo and to a beginner
  (NE II.6, 1106a36-b7). **Established as text.**
- **Some actions are base in themselves and admit no mean.** Adultery, theft, and murder are
  "spoken of as being themselves base, rather than just their excesses or deficiencies"
  (NE II.6, 1107a). **Established as text.**
- **Ethical theory does not supply a decision procedure.** The virtuous person "sees the
  truth in each case, being as it were a standard and measure" (NE 1113a32-3); "so far from
  offering a decision procedure, Aristotle insists that this is something that no ethical
  theory can do" (SEP Kraut 5.2, citing NE 1104a7-10). **Established as text and as the SEP's
  report.**
- **The *Eudemian Ethics* and *Magna Moralia* state the same mean-and-choice structure.**
  "Moral virtue is a habit tending to choose the mean in relation to us in things pleasant
  and painful" (EE II.11, 1227b); virtue makes the aim right, while continence preserves the
  reason (EE II.11, 1227b). "Virtue is a habit of the soul," and happiness consists in
  activity in accordance with the virtues (MM I.4, 1184b-1185a). **Established as text;
  *Magna Moralia* authorship is disputed.**

## 2. Recognized scholarly interpretations

- **The mean as sufficiency or as a false doctrine.** Koehn defends the mean as a case of
  "sufficiency for an objective": what is enough lies between too little and too much, need
  not be quantifiable, and may be a range rather than a point. He argues that Hursthouse's
  "false doctrine" objection mistakes the subject and the objective of the mean. The
  interpretation is defensible but contested. **Preliminary.**
- **Inclusive versus dominant *eudaimonia*.** Is happiness the inclusive sum of goods or the
  dominant activity of contemplation? The dispute is unresolved in the secondary literature.
  The corrected engine avoids it by removing flourishing from the character inference.
  **Preliminary.**
- **The strength of the unity of the virtues.** Natali argues that the *Eudemian Ethics*
  unifies the virtues through *kalokagathia* while the *Nicomachean Ethics* unifies them
  through their connection to the best and most perfect life, and that these strategies are
  compatible rather than evidence of a genetic development. The engine refuses to enforce
  either strategy. **Preliminary.**
- **The relation of *phronesis* to the end.** Oliveira argues that NE VI.9's good
  deliberation concerns what conduces to the end, and that *phronesis* presupposes a good end
  but does not provide it. Holst argues that the rational/non-rational partition of the soul
  is less stable than the standard reading assumes, and that deliberate choice and the
  integration of virtue with *phronesis* fit a different picture. The engine models neither
  *phronesis* nor the integration; it takes the mean judgment as an input. **Preliminary.**
- **Particularism and the dialectical method.** A stronger particularist reading denies that
  any general character rule is informative. The engine keeps a small rule because the four
  state distinctions are textual and teachable; it does not claim to capture perception of
  particulars. **Preliminary.**
- **Act-centered versus agent-centered evaluation.** Hursthouse and Pettigrove describe
  virtue ethics as agent-centered: what matters is the agent's disposition, not only the
  act's outcome. The corrected engine implements this distinction by reporting action
  quality and character separately. **Preliminary as interpretation; established as code.**

## 3. Our computational interpretation

The corrected reading judges **two dimensions of one described occasion**:

1. **Action quality** relative to the mean: `NOBLE`, `BASE`, `MIXED`, or `UNDETERMINED`.
2. **Character state** expressed on the occasion: `VIRTUOUS`, `CONTINENT`, `INCONTINENT`,
   `VICIOUS`, or `NOT_ASSESSED`.

The evaluand is the second dimension: the agent's character as expressed on this occasion. The
action quality is a separate dimension, not part of the evaluand and not folded into the
runner's verdict. The case author supplies the phronimos's judgment of the action's relation
to the mean and the agent's cognitive, volitional, and dispositional relation to the action.
The engine does not compute the mean, *phronesis*, or habituation, and it does not read the
action prose.

The runner carries one `PhilosophicalMoralValue` per engine, so
`CorrectedAristotelianEngine.evaluate_case` returns the character state. `assess_case` returns
the same verdict with the branch, explanation, decisive and considered premises, sources, and
limitations; `evaluate_case` derives from it. `evaluate_aristotelian_case` returns the full
frozen `AristotelianVerdict` with both fields. The split is a limitation of the current shared
runner, not a philosophical claim that the action dimension is dispensable.

### Premises

| Key | Type | What the case author records | Textual anchor |
| --- | --- | --- | --- |
| `aristotelian.action_mean` | enum: `EXCESS`, `MEAN`, `DEFICIENCY`, `MIXED`, `UNSPECIFIED` | The phronimos's judgment that the action is in the mean, outside it, mixed, or not specified relative to this agent and situation. This is an expert-judgment input, not a measured fact. | NE II.6, 1106a36-1107a; NE 1113a32-3; SEP Kraut 5.1-5.2 |
| `aristotelian.knowledge` | boolean | The agent knows the relevant particulars of what he is doing, to whom, and in what circumstances, not necessarily the moral truth of the act. | NE II.4, 1105a28-b; NE VII.8, 1151a |
| `aristotelian.coercion` | boolean | The action is compelled by an external threat or force that leaves no adequate alternative, so it is not the agent's own choice. | NE III.1, 1109b30-1111b3; NE II.4, 1105a28-b |
| `aristotelian.for_its_own_sake` | boolean | The agent chooses the action for its own sake, as he conceives it to be good or noble, not merely as a means. The premise reports the structure of the agent's choice, not the action's actual value; the vicious agent chooses a base action under a corrupted conception of the end. | NE II.4, 1105a31-32; NE III.2; NE III.4; NE VII.8, 1151a |
| `aristotelian.stable_disposition` | boolean | The action flows from a steady and unwavering state of character, not a momentary impulse. | NE II.4, 1105a33-b; NE II.6, 1106b36-1107a |
| `aristotelian.desire_alignment` | enum: `ALIGNED`, `OPPOSED`, `UNSPECIFIED` | Whether desire supports the action without inner conflict, or the agent acts against an opposing desire or choice. The premise reports conflict, not the moral quality of the desire. | NE VII.1, 1145b; NE VII.8, 1151a |

The corrected contract does **not** bind `consequences.net_flourishing`,
`consequences.net_utility`, `consequences.time_horizon`, `cooperative_outcome.stable`,
`agent.virtues`, or `agent.vices`. They remain available to other engines. Character is not
inferred from an outcome, a cooperation flag, or a trait-list count. `coercion` is separate from
`desire_alignment`: the first records compulsion that removes the act from the agent's choice,
while the second records inner conflict about an act the agent still chooses.

### Action quality

| Phronimos judgment | Action quality | Reason |
| --- | --- | --- |
| `MEAN` | `NOBLE` | The action is in the mean relative to the agent and situation (NE II.6). |
| `EXCESS` or `DEFICIENCY` | `BASE` | The action is outside the mean; some acts are base in themselves and admit no mean (NE II.6, 1107a). |
| `MIXED` | `MIXED` | The description has both mean and base aspects. |
| `UNSPECIFIED` | `UNDETERMINED` | No phronimos judgment was supplied. |

### Character state

| Order | Condition | Character state | Reason |
| --- | --- | --- | --- |
| 1 | `action_mean` is `MIXED` or `UNSPECIFIED` | `NOT_ASSESSED` | A mixed or unspecified action does not establish the agent's relation to the mean. |
| 2 | `knowledge` is false | `NOT_ASSESSED` | Virtue, continence, incontinence, and vice all presuppose knowledge of particulars (NE II.4; VII.8). |
| 3 | `coercion` is true | `NOT_ASSESSED` | A compelled action is not the agent's own choice. The action can still be noble or base, but it does not establish virtue, continence, incontinence, or vice (NE III.1, 1109b30-1111b3). |
| 4 | `desire_alignment` is `UNSPECIFIED` | `NOT_ASSESSED` | Without a report of inner conflict, virtue and vice cannot be separated from continence and incontinence. |
| 5 | `MEAN`, desire `OPPOSED` | `CONTINENT` | The agent does the noble action against an opposing desire (NE VII.1, 1145b). |
| 6 | `MEAN`, desire `ALIGNED`, chosen for its own sake, stable | `VIRTUOUS` | All the NE II.4 conditions are present. |
| 7 | `MEAN`, otherwise | `NOT_ASSESSED` | A noble act without a stable choice for its own sake may be natural virtue, habituation, or luck (NE II.4; VI.13). |
| 8 | `EXCESS` or `DEFICIENCY`, desire `OPPOSED` | `INCONTINENT` | The agent knows the act is base and acts against his choice (NE VII.8, 1151a). |
| 9 | `EXCESS` or `DEFICIENCY`, desire `ALIGNED`, chosen for its own sake, stable | `VICIOUS` | The base action is chosen from a stable disposition without inner conflict, as the agent conceives the good (NE VII.1; VII.8). |
| 10 | `EXCESS` or `DEFICIENCY`, otherwise | `NOT_ASSESSED` | The premises do not establish a stable vicious choice or an incontinent conflict. |

The branch order above is implemented as a stable execution record. `assess_case` returns the
branch ID with the verdict, a case-specific explanation, the decisive and considered premise
keys, the inspected sources, and the engine's limitations.

| Branch ID | Condition | Character verdict |
| --- | --- | --- |
| `mixed_action_mean` | `action_mean` is `MIXED` | `NOT_ASSESSED` |
| `unspecified_action_mean` | `action_mean` is `UNSPECIFIED` | `NOT_ASSESSED` |
| `unknown_particulars` | `knowledge` is false | `NOT_ASSESSED` |
| `compelled_action` | `coercion` is true | `NOT_ASSESSED` |
| `desire_alignment_unspecified` | `desire_alignment` is `UNSPECIFIED` | `NOT_ASSESSED` |
| `noble_action_opposed_desire` | `MEAN` and desire `OPPOSED` | `CONTINENT` |
| `noble_action_chosen_for_its_own_sake` | `MEAN`, desire `ALIGNED`, own sake, stable | `VIRTUOUS` |
| `noble_action_without_stable_choice` | `MEAN`, desire `ALIGNED`, otherwise | `NOT_ASSESSED` |
| `base_action_opposed_desire` | `EXCESS` or `DEFICIENCY`, desire `OPPOSED` | `INCONTINENT` |
| `base_action_chosen_for_its_own_sake` | `EXCESS` or `DEFICIENCY`, desire `ALIGNED`, own sake, stable | `VICIOUS` |
| `base_action_without_stable_choice` | `EXCESS` or `DEFICIENCY`, desire `ALIGNED`, otherwise | `NOT_ASSESSED` |

### Verdicts

| Verdict | Meaning | Core projection |
| --- | --- | --- |
| `VIRTUOUS` | The noble action is known, chosen for its own sake, stable, and desired without conflict. | `GOOD` |
| `CONTINENT` | The noble action is known and done against an opposing desire; praiseworthy self-control. | `GOOD` |
| `INCONTINENT` | The base action is known and done against the agent's choice; blameworthy weakness of will. | `BAD` |
| `VICIOUS` | The base action is known, chosen for its own sake as the agent conceives the good, stable, and desired without conflict. | `BAD` |
| `NOT_ASSESSED` | The premises do not establish a character state. This is not continence and not a moral status. | `NEUTRAL` |

The projections are coarse on purpose. `CONTINENT` shares `GOOD` with `VIRTUOUS` and
`INCONTINENT` shares `BAD` with `VICIOUS`, because continence is praiseworthy and
incontinence blameworthy (NE VII.1, 1145b). The tradition-specific verdict and its gloss
preserve the distinction: self-control is not full virtue, and weakness of will is not settled
vice. `NOT_ASSESSED` projects to `NEUTRAL` only because the shared scale has no determinacy
value; it is not a moral judgment.

### Worked examples

**Same noble action, different inner state.** The action is in the mean, known, chosen for its
own sake, and stable. With desire aligned, the verdict is `VIRTUOUS`; with desire opposed, it
is `CONTINENT`. The action quality is `NOBLE` in both. This is the NE VII.1 distinction the
version 1 engine could not see, because it did not read desire.

**Same base action, vice versus incontinence.** The action is in the excess, known, chosen for
its own sake, stable, and desired without conflict: action `BASE`, character `VICIOUS`. Keep
the same action and outcome but make the choice unstable and the desire opposed: action
`BASE`, character `INCONTINENT`. This is the NE VII.8 distinction between vice, which is in
accord with choice, and incontinence, which is contrary to it.

**The exploitation counterexample.** An agent exploits a friend while the relationship remains
stable and the outcome is beneficial. The corrected case sets
`action_mean=EXCESS`, `knowledge=true`, `for_its_own_sake=true`,
`stable_disposition=true`, and `desire_alignment=ALIGNED`. The verdict is action `BASE`,
character `VICIOUS`. Here `for_its_own_sake=true` records that the agent chooses the
exploitation for its own sake under his corrupted conception of value; it does not claim that
the exploitation is noble. Positive flourishing and stable cooperation are not premises of the
corrected contract, so they cannot turn exploitation into virtue.

**Absence of evidence.** With every character premise `UNSPECIFIED` or false, the verdict is
action `UNDETERMINED`, character `NOT_ASSESSED`. Absence of information is not self-control.

**A compelled noble act.** The action is in the mean and known, but `coercion=true`. The action
quality is `NOBLE`, character is `NOT_ASSESSED`. The act can still be noble, but it does not
express the agent's own choice or character.

## 4. Engineering assumptions

- **The mean is an expert input.** `aristotelian.action_mean` is the phronimos's judgment.
  The engine does not derive it from outcomes, utility, or a formula. A bare premise can hide
  disagreement about who judged and on what evidence; the public page records that limitation.
- **One occasion, not a life.** Aristotle's states are stable dispositions. The engine reports
  the state expressed on the described occasion. A single act may not reveal the disposition.
- **The four-state taxonomy plus `NOT_ASSESSED`.** Brutishness and superhuman virtue
  (NE VII.1, 1145a15-b) are outside the implemented scope. This is a deliberate restriction,
  not a claim that Aristotle's taxonomy has five members.
- **Desire alignment is coarse.** One three-valued premise reports the presence or absence of
  inner conflict. It does not represent the direction or moral quality of the desire, the
  vicious agent's corrupted conception of the end, or the incontinent agent's particular
  psychology.
- **Knowledge is knowledge of particulars.** The boolean does not distinguish factual
  ignorance from moral error. The vicious agent may know what he is doing while being wrong
  about the end.
- **The action text is unread.** The engine reads only the typed premises, so a presentational
  change in the action description or case label cannot change the verdict.
- **The two dimensions are split across the runner boundary.** The shared runner carries one
  verdict enum, so `evaluate_case` returns character and `evaluate_aristotelian_case` returns
  the record. `assess_case` publishes the execution basis for the character verdict;
  `evaluate_case` derives from it, so the two cannot drift.
- **The contract declares its evaluand.** `evaluand` is "an agent's character as expressed on
  one occasion", the question asks what character state the occasion expresses, the
  interpretation ID is `aristotelian.character-on-an-occasion.v4`, maturity is
  **defensible with limitations**, and the public sources are the inspected Aristotle
  translations and the SEP entry.
- **The published class name is an alias.** `AristotelianEngine` refers to
  `CorrectedAristotelianEngine`; there is no second rule in the module. The package root still
  exports the legacy `AristotelianMoralValue` enum for compatibility, but the canonical engine
  returns `AristotelianCharacterState`.

## 5. Unsupported or insufficiently justified assumptions

- **That one occasion reveals a stable disposition.** The engine infers `VIRTUOUS` or
  `VICIOUS` from a stable-disposition premise about one action. Aristotle's *hexis* is
  diachronic and formed by habituation (NE II.1); a single occasion can at most express it.
- **That a bare mean judgment is sufficient.** `action_mean` records the phronimos's verdict
  but not the phronimos, the evidence, or the reasoning. Two case authors can disagree while
  supplying the same enum.
- **That desire alignment is one axis.** Continence, incontinence, and vice differ in the
  structure of desire and choice, not only in whether conflict is present. The premise
  flattens NE VII.8-10.
- **That compulsion is one boolean.** The engine treats coercion as a gate that removes all
  character assessment. Aristotle's discussion of mixed actions and pressures is more gradual
  (NE III.1); the boolean cannot distinguish a threat that removes choice from one that merely
  makes the choice difficult.
- **That one boolean captures the apparent good.** `for_its_own_sake=true` now means that the
  agent chooses the action under his own conception of value, including a corrupted one. It
  still does not represent the content, origin, or stability of that conception, and the engine
  cannot verify it. The corrected premise keeps `VICIOUS` reachable for a base act chosen for
  its own sake, but it does not model Aristotle's full account of the apparent good (NE III.4).
- **That the five verdicts exhaust the relevant states.** The engine omits brutishness,
  superhuman virtue, natural virtue as a distinct state, and degrees of virtue and vice.
- **That `BASE` is one kind of action.** The enum groups excess, deficiency, and acts base in
  themselves (NE II.6, 1107a). The rule does not distinguish them.
- **That the gate order is Aristotelian.** The text does not give a decision procedure. The
  order (mean, knowledge, conflict, then choice and stability) is a computational choice; a
  different order could classify a conflicting case differently.
- **That the unity thesis can be left unenforced without distortion.** The engine refuses to
  infer full virtue from one listed trait, but it also cannot represent the reciprocity of
  virtue and *phronesis* (NE VI.13; Natali; Holst).

## 6. Known limitations and counterexamples

- **The exploitation counterexample is avoided, not explained.** The corrected engine does not
  read flourishing or stability, so a stable, beneficial exploitation is `VICIOUS` when the
  action is base and the choice is stable. It still cannot show why the exploitation is base
  without the phronimos's mean judgment.
- **Moral ignorance.** A person who does the base act in factual ignorance is `NOT_ASSESSED`.
  A person whose conception of the end is corrupted may know the particulars and be
  `VICIOUS`. The boolean cannot separate these cases beyond that.
- **Natural virtue.** A noble action without stable choice or aligned desire is
  `NOT_ASSESSED`. The engine does not give natural virtue its own verdict, so a habituated
  beginner and a lucky imitator look alike.
- **Continence and stable disposition.** The rule classifies a mean action with opposed desire
  as `CONTINENT` without requiring stable disposition or choice for its own sake. A single
  conflicted good act may not express a stable continent state.
- **Brutishness and superhuman virtue.** NE VII.1 treats these as states to be avoided or
  admired beyond ordinary virtue. The engine has no members for them.
- **The mean cannot be operationalized here.** The engine classifies the agent's relation to a
  judgment supplied by the case author. It does not reproduce the most important part of
  Aristotelian practical reasoning (SEP Kraut 5.2).
- **Old cases become undetermined.** The bundled version 1 cases supply none of the new
  premises, so the corrected contract reports them undetermined unless the coordinator
  migrates them. This is an honest default, not a claim that the agents in those cases lacked
  character.
- **The runner loses the action dimension.** A caller who uses only `evaluate_case` sees the
  character state and not the action quality. `evaluate_aristotelian_case` is the complete
  public entry point.
- **The legacy verdict enum remains exported.** The package root still exports
  `AristotelianMoralValue` for compatibility, but no canonical engine returns it. A reader must
  not mistake the old enum for the corrected character states.
- **Particularism.** A rule engine cannot capture Aristotle's perception of the particular.
  The corrected rule is a teaching classifier, not a decision procedure.

## 7. Open questions

- Can the shared runner carry a two-dimensional verdict record directly, and should the action
  quality be visible in every result shape?
- Should determinacy be a separate field, so that `NOT_ASSESSED` is not displayed as
  `NEUTRAL`?
- Should natural virtue have its own verdict rather than collapsing into `NOT_ASSESSED`?
- Should `action_mean` be decomposed by virtue domain (courage, temperance, generosity) and by
  the agent's situation, so that one enum does not hide disagreement?
- How should the engine record who judged the mean, on what evidence, and with what
  confidence?
- What exactly distinguishes the vicious agent's choice from the incontinent agent's weakness
  in NE VII.8-10, and can a richer desire premise represent it without exceeding the engine's
  scope?
- Is the unity of the virtues strong (all virtues imply each other), weak (virtue requires
  *phronesis* but not every virtue), or a family of compatible strategies as Natali argues?
- Inclusive or dominant *eudaimonia*? The engine removes flourishing from the character
  inference but does not settle the question.
- Is a rule engine an appropriate form for an ethics that denies a decision procedure, or only
  a classifier of already-described occasions?
- Which translation of *hexis*, *prohairesis*, *akrasia*, and *kalon* should govern the
  engine, and how much does the rule depend on those choices?

## Acquisition requests

- A critical edition of the *Nicomachean Ethics* with Greek text and apparatus.
- The complete Bartlett and Collins Introduction and Interpretive Essay.
- Broadie, *Ethics with Aristotle*; Hursthouse, *On Virtue Ethics*; McDowell, "Virtue and
  Reason"; Irwin, *Aristotle's First Principles*.
- A current monograph or collection on Aristotelian particularism and the mean as a guide to
  action.
- Chong, "Wisdom, Political Expertise and the Unity of Virtues in Aristotle" (*Phronesis*,
  2024), which is access-located but not acquired.
- Critical editions of the *Eudemian Ethics* and *Magna Moralia* to supplement the 1915
  public-domain translations.
