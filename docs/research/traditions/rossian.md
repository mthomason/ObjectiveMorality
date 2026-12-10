---
layout: landing
title: "Rossian ethics"
description: "The corrected Rossian engine: prima facie duties, degree-free cross-duty constraints, a partial order instead of cardinal weights, and the difference between required, permitted, and missing information."
permalink: /research/traditions/rossian/
untranslated: true
---

# Rossian ethics

The corrected Rossian engine returns `NOT_OVERRIDDEN`, `PRIMA_FACIE_OVERRIDDEN`,
`JUDGMENT_REQUIRED`, or `INSUFFICIENT_INFORMATION`. It represents each upheld and violated
prima facie duty with an ordinal degree and compares the two sides by a partial order. It does
not add weights, does not compare a score with a threshold, and does not treat a close result as
a moral dilemma. `NOT_OVERRIDDEN` and `PRIMA_FACIE_OVERRIDDEN` report prima facie status only;
they do not assert Ross's all-things-considered actual duty. **Preliminary.**

> **Status.** `CorrectedRossianEngine` and its local contract `CORRECTED_ROSSIAN_CONTRACT`
> (version 3) are the canonical `rossian` registration; the published name `RossianEngine`
> refers to the same class. The evaluand is one act's prima facie status. The contract
> interpretation is `rossian.prima-facie-partial-order.v3`, maturity **defensible with
> limitations**. `assess_case` returns the branch, case-specific explanation, decisive and
> considered premises, sources, and limitations; `evaluate_case` derives from it.

## 1. Literature-supported claims

A prima facie duty is not a duty proper. Ross introduces the term for "the characteristic
(quite distinct from that of being a duty proper) which an act has, in virtue of being of a
certain kind (e.g. the keeping of a promise), of being an act which would be a duty proper if it
were not at the same time of another kind which is morally significant" (*The Right and the
Good*, p. 20). The SEP states the same point: prima facie duties "do not state our actual
obligation or duty proper"; each "specifies a consideration counting in favour of or against an
act" (§4.1). **Established** (text and SEP).

Ross offers a provisional list of seven duties: fidelity, reparation, gratitude, justice,
beneficence, self-improvement, and non-maleficence. He gives the division "without claiming
completeness or finality for it" (p. 20). The SEP enumerates five basic duties -- fidelity,
reparation, gratitude, beneficence, and non-maleficence -- and treats justice and
self-improvement as subsumed by the duty to produce good (§4.1). **Established** (text); the
count is disputed.

Non-maleficence is weightier than beneficence. Ross says non-maleficence "is apprehended as a
duty distinct from that of beneficence, and as a duty of a more stringent character" (pp. 21-22),
and that it is "prima facie more binding" (p. 22). He adds: "We should not in general consider
it justifiable to kill one person in order to keep another alive, or to steal from one in order
to give alms to another" (p. 22). This is an ordering, not a cardinal ratio. **Established**
(text).

Actual duty is comparative over all open acts. Right acts are those "which, of all those
possible for the agent in the circumstances, have the greatest balance of prima facie rightness,
in those respects in which they are prima facie right, over their prima facie wrongness, in
those respects in which they are prima facie wrong" (p. 41). **Established** (text).

The comparison is not codifiable. "For the estimation of the comparative stringency of these
prima facie obligations no general rules can, so far as I can see, be laid down" (p. 41). Ross
allows one further comparative remark: "a great deal of stringency belongs to the duties of
'perfect obligation' -- the duties of keeping our promises, of repairing wrongs we have done,
and of returning the equivalent of services we have received" (pp. 41-42). Beyond that, the SEP
records "the lack of a rigid hierarchy amongst the duties" and says "it is always possible for
any one duty to outweigh any other" (§4.2). **Established** (text and SEP).

Particular judgment is fallible. "This sense of our particular duty in particular
circumstances, preceded and informed by the fullest reflection we can bestow on the act in all
its bearings, is highly fallible, but it is the only guide we have to our duty" (p. 42). The
SEP adds that the decision "rests with perception" (§5). **Established** (text and SEP).

Rightness is distinct from moral goodness and blame. Ross asks whether, in moving from the act
that is in fact right to the act the agent reasonably thinks right, he is "passing from the
question 'what is right' to the question 'what is morally good'" (p. 31). An act is morally
good only if it is done "for that reason, or from some other morally good motive" (p. 31).
**Established** (text); the engine does not model this distinction.

## 2. Recognized scholarly interpretations

**Ordinal or partial-order readings.** Ross's refusal of general comparative rules and the SEP's
"lack of a rigid hierarchy" support a reading on which duties are compared case by case, not on
a common cardinal scale. The engine implements a partial order: it encodes only the comparisons
the inspected text licenses and leaves the rest to judgment. This is an interpretive choice, not
a quotation from Ross. **Preliminary.**

**Cardinal or proportionalist readings.** A reader might treat the stringency of duties as a
quantity and seek fixed ratios. The v1 engine did this with weights from 12 to 5 and a threshold.
Nothing in the inspected passages supplies units, equal intervals, or ratios; Ross explicitly
denies general rules for comparative stringency (p. 41). A cardinal model can be a teaching
approximation, but it is not a reading the text supports. **Preliminary.**

**Lexical hierarchy readings.** One might rank non-maleficence above justice, justice above
fidelity, and so on. Ross endorses non-maleficence over beneficence and the weightiness of
perfect obligations, but not a complete lexical order; the SEP stresses that any duty can
outweigh any other. A full hierarchy would make the engine unable to represent that point.
**Preliminary.**

**Particularism.** A particularist reading denies that general prima facie principles do any
work. Ross is not a particularist: the general principles are self-evident, while particular
judgments are fallible and not logically deduced from them (pp. 28-30; SEP §5). The engine keeps
the principles as premises and refuses to codify their comparative stringency. **Preliminary.**

**Genuine dilemmas versus epistemic uncertainty.** Ross's uncertainty about particular duty is
epistemic: there is an actual duty, but our judgment of it is fallible (pp. 41-42). Whether there
are situations with no unique right answer is a separate metaethical question. The engine's
`JUDGMENT_REQUIRED` names the model's inability to rank the listed tendencies; it does not assert
that the situation has no right answer. **Preliminary.**

**The Rawls objection.** Rawls complains that without an account of how the principles are
weighed by "reasonable ethical criteria, the means of rational discussion have come to an end"
(SEP §4.1, quoting Rawls 1971, 41). The engine's answer is not to invent the missing criteria:
it reports where the partial order runs out. Whether that is an adequate answer is contested.
**Preliminary.**

## 3. Our computational interpretation

The engine reads four premises. The duty lists are the existing Rossian inputs; the degree
mappings were introduced in contract version 2 and are carried by the current version 3.
Every listed duty must have a degree.

| Premise | Type | Role |
| --- | --- | --- |
| `duty_assessment.duties_upheld` | list of `DutyType` | The prima facie duties the action honors. Order and repeats do not add weight. |
| `duty_assessment.duties_violated` | list of `DutyType` | The prima facie duties the action breaks. Order and repeats do not add weight. |
| `rossian.upheld_degrees` | mapping `DutyType -> DutyDegree` | `SLIGHT`, `MODERATE`, or `SERIOUS` for each upheld duty. A missing entry is incomplete information. |
| `rossian.violated_degrees` | mapping `DutyType -> DutyDegree` | `SLIGHT`, `MODERATE`, or `SERIOUS` for each violated duty. A missing entry is incomplete information. |

The degree is a case author's prima facie assessment of how serious the duty is in this
situation. The engine does not infer it from outcomes, utility, agent type, time horizon, or
relationships. The three degrees are a coarse modeling device; Ross does not supply a three-point
scale.

The verdicts are a tradition-specific vocabulary, projected onto the shared comparison scale for
cross-tradition display only.

| Verdict | Core | What the implemented rule concluded |
| --- | --- | --- |
| `NOT_OVERRIDDEN` | GOOD | No listed violated duty outweighs the upheld duties. The act is prima facie right: when a perfect obligation is honored and nothing is violated, the act includes a prima facie required component; otherwise it is prima facie permitted. The component does not make the whole act required. It is not all-things-considered right. |
| `PRIMA_FACIE_OVERRIDDEN` | BAD | A listed violated duty outweighs the upheld duties, or no upheld duty is listed; the act is prima facie wrong, not necessarily blameworthy. |
| `JUDGMENT_REQUIRED` | NEUTRAL | Both sides contain duties and the partial order cannot rank them; Rossian judgment about the particular case is required. |
| `INSUFFICIENT_INFORMATION` | NEUTRAL | The duty lists or their degree mappings are missing or incomplete; no prima facie verdict can be derived. |

The partial order licenses exactly three kinds of comparison. A tendency is the pair of a duty
and its degree.

1. **Same duty, higher degree.** A violated `FIDELITY` at `SERIOUS` is weightier than an upheld
   `FIDELITY` at `MODERATE`.
2. **Non-maleficence over beneficence.** A `NON_MALEFICENCE` tendency is weightier than a
   `BENEFICENCE` tendency (pp. 21-22). The constraint has no degree condition.
3. **Perfect obligation over the positive duties.** A `FIDELITY`, `REPARATION`, or `GRATITUDE`
   tendency is weightier than a `BENEFICENCE` or `SELF_IMPROVEMENT` tendency (pp. 41-42). The
   constraint has no degree condition.

The two cross-duty constraints carry no degree condition because Ross states them without one,
and his refusal of general rules for comparative stringency does not license a threshold the
text does not give (p. 41). Degrees still rank the same duty against itself. A slight
non-maleficence violation is therefore weightier than a serious beneficence fulfillment under
this partial order: that is the literal constraint, and the open questions record the rival
reading.

No other cross-duty comparison is licensed. Non-maleficence is not ranked against fidelity,
justice is not ranked against fidelity, and beneficence is not ranked against self-improvement.
Those comparisons require judgment. The rule never sums, never uses a threshold, and never lets
the same duty cancel across sides.

The verdict enum is case-neutral, so `evaluate_rossian_case` returns a case-specific
explanation. For `NOT_OVERRIDDEN` it distinguishes three cases: no violated duty and at least
one perfect obligation upheld means the act **includes a prima facie required component**; no
violated duty otherwise gives a prima facie **permitted** act; and violations outweighed by
upheld duties give a prima facie **permitted** act. The required-component phrasing is
deliberate: an act may keep a promise and do more, so honoring one perfect obligation does not
make the whole act required. The explanation never asserts all-things-considered actual duty.

The branch order is:

1. If a listed duty lacks a degree, return `INSUFFICIENT_INFORMATION`.
2. If both lists are empty, return `INSUFFICIENT_INFORMATION`.
3. If no duty is violated, return `NOT_OVERRIDDEN`.
4. If no duty is upheld, return `PRIMA_FACIE_OVERRIDDEN`.
5. If both sides are nonempty and every violated tendency is weightier than every upheld
   tendency, return `PRIMA_FACIE_OVERRIDDEN`.
6. If every upheld tendency is weightier than every violated tendency, return
   `NOT_OVERRIDDEN`.
7. Otherwise return `JUDGMENT_REQUIRED`.

`assess_case` publishes this branch order as a stable execution record.

| Branch ID | Condition | Verdict |
| --- | --- | --- |
| `incomplete_upheld_degrees` | A listed upheld duty lacks a degree | `INSUFFICIENT_INFORMATION` |
| `incomplete_violated_degrees` | A listed violated duty lacks a degree | `INSUFFICIENT_INFORMATION` |
| `no_duties_listed` | Both duty lists are empty | `INSUFFICIENT_INFORMATION` |
| `no_duties_violated` | No violated duty is listed | `NOT_OVERRIDDEN` |
| `no_duties_upheld` | No upheld duty is listed | `PRIMA_FACIE_OVERRIDDEN` |
| `violated_tendencies_outweigh_upheld` | Every violated tendency is weightier | `PRIMA_FACIE_OVERRIDDEN` |
| `upheld_tendencies_outweigh_violated` | Every upheld tendency is weightier | `NOT_OVERRIDDEN` |
| `unranked_duties_require_judgment` | Both sides are nonempty and unranked | `JUDGMENT_REQUIRED` |

### Worked example: within-duty degrees and a degree-free cross-duty constraint

| Case | Upheld | Violated | Verdict |
| --- | --- | --- | --- |
| Same duty, violation more serious | `FIDELITY: MODERATE` | `FIDELITY: SERIOUS` | `PRIMA_FACIE_OVERRIDDEN` |
| Same duty, fulfillment more serious | `FIDELITY: SERIOUS` | `FIDELITY: MODERATE` | `NOT_OVERRIDDEN` |
| Cross-duty, degree-free | `BENEFICENCE: SERIOUS` | `NON_MALEFICENCE: SLIGHT` | `PRIMA_FACIE_OVERRIDDEN` |

In the first two rows only the degree changes, and the degree ranks the same duty against
itself. In the third row the violated duty is less serious than the upheld duty, but
non-maleficence is weightier than beneficence without a degree condition, so the act is
prima facie wrong. A degree threshold would be a rule Ross does not state (p. 41).

### Worked example: adding a duty

Start with `BENEFICENCE: MODERATE` upheld and `NON_MALEFICENCE: SERIOUS` violated. The engine
returns `PRIMA_FACIE_OVERRIDDEN`. Add `SELF_IMPROVEMENT: SLIGHT` to the upheld side. The verdict
becomes `JUDGMENT_REQUIRED`, not because a count raised a threshold, but because non-maleficence
is not ranked against self-improvement by any general rule. The new duty creates a new unranked
comparison. This is the corrected explanation of the old engine's threshold artifact.

## 4. Engineering assumptions

- **Ordinal, not cardinal.** The degree scale is `SLIGHT < MODERATE < SERIOUS`. There are no
  ratios, intervals, sums, or thresholds. The only arithmetic is the comparison of ranks.
- **Dominance, not a total order.** The engine returns a determinate prima facie verdict only
  when every tendency on one side is weightier than every tendency on the other. Otherwise it
  reports judgment required. This is deliberately conservative.
- **The case author supplies the degrees.** A degree is a prima facie assessment, not an outcome
  measurement. The engine does not compute it, so the premises do the hardest normative work.
- **The duty lists are sets in effect.** Order and repeats do not add weight. Duplicate entries
  are harmless because the rule never sums.
- **No action-text premise.** The engine receives the action string but does not read it.
  Presentation does not change a premise-based verdict.
- **Every binding is required.** The runner treats a missing premise as undetermined. A supplied
  but incomplete degree mapping is handled by the engine as `INSUFFICIENT_INFORMATION`.
- **A one-sided empty list is a negative assessment.** An exact empty `duties_upheld` or
  `duties_violated` list is read as the assessor's finding that no duty falls on that side. The
  premise vocabulary has no completeness flag, so the engine cannot distinguish that finding
  from a side the assessor supplied empty without assessing. An absent list is the runner's
  missing-premise case.
- **One act, not alternatives.** The premises describe one act's prima facie profile. The engine
  cannot compare every act open to the agent, so it does not return actual duty.
- **The seven-member `DutyType` is closed by project rule.** The engine cannot add veracity,
  equity, or self-respect, and it does not claim the seven are Ross's final list.

## 5. Unsupported or insufficiently justified assumptions

- **The three degrees are not Ross's.** Ross denies general rules for comparative stringency
  (p. 41); he does not give a three-point scale. `SLIGHT`, `MODERATE`, and `SERIOUS` are a
  modeling device for the contextual variation he insists on. A finer scale would not by itself
  be more faithful, and a coarser one would lose distinctions the text clearly allows.
- **The partial order is incomplete.** It encodes only the constraints the inspected passages
  license. Many ordinary conflicts, including justice against fidelity and non-maleficence
  against fidelity, return `JUDGMENT_REQUIRED`. This is principled, but it means the engine is
  silent about much of what a phronimos would decide.
- **The weightiness of perfect obligations is only partly formalized.** Ross says a great deal of
  stringency belongs to fidelity, reparation, and gratitude (pp. 41-42). The engine licenses
  those duties over beneficence and self-improvement, but does not rank them against each other,
  against justice, or against non-maleficence. The extension to self-improvement is an
  interpretive reading of "a great deal of stringency"; the inspected passage names the perfect
  duties but does not itself run that comparison.
- **The cross-duty constraints are degree-free.** The engine says non-maleficence outweighs
  beneficence, and a perfect obligation outweighs beneficence or self-improvement, regardless
  of the degrees supplied. This is the literal form of the constraints Ross states, and he gives
  no degree condition (p. 41). It can look strong: a slight non-maleficence violation defeats a
  serious beneficence fulfillment. A degree threshold would be a general comparative rule of
  exactly the kind Ross declines to give; whether one is defensible is an open question.
- **The same duty on both sides is not fully modeled.** Two tendencies can represent keeping one
  commitment and breaking another, but the engine cannot distinguish the content, recipient, or
  bindingness of the two commitments. Equal degrees produce `JUDGMENT_REQUIRED`.
- **Actual duty is not computed.** The engine reports prima facie status. Ross's actual duty is
  the greatest balance among all open acts (p. 41); the premise view has no alternatives. A
  future judgment model would need an alternative-act representation.
- **Blame and moral goodness are out of scope.** Ross distinguishes the right act from the
  morally good action and from the blameless wrong act (pp. 30-31). The four-member verdict enum
  cannot carry a separate blame dimension, so an act that is `PRIMA_FACIE_OVERRIDDEN` may still
  be blameless.
- **The relational structure of special obligations is absent.** Ross's duties arise from
  promisee, creditor, spouse, friend, and fellow-countryman relations (pp. 20-21). The engine
  has duty types, not the relations that give them their point.
- **Self-evidence and fallibility are not modeled.** The engine treats the duty assessments as
  given. It does not represent Ross's claim that general principles are self-evident while
  particular judgments are fallible (pp. 28-30, 42).

## 6. Known limitations and counterexamples

- **Many cases return `JUDGMENT_REQUIRED`.** A user who expects one verdict may read this as a
  failure. It is the intended consequence of refusing to invent a hierarchy. The alternative is
  the v1 engine's unsupported cardinal ranking.
- **Degree granularity can change the verdict.** `MODERATE` versus `SERIOUS` is a coarse
  judgment; reasonable case authors may disagree. The engine inherits the disagreement rather
  than resolving it.
- **A determinate verdict is only as good as the degree mappings.** `NOT_OVERRIDDEN` means the
  listed tendencies do not defeat the upheld duties under the partial order, not that the act is
  permitted all things considered.
- **Empty lists are not neutrality.** An empty assessment returns `INSUFFICIENT_INFORMATION`,
  not `NOT_OVERRIDDEN` and not `JUDGMENT_REQUIRED`. The absence of a duty claim is not a claim
  that there is no duty.
- **A one-sided empty list is a suppressed completeness question.** With one list nonempty and
  the other empty, the engine returns a determinate verdict on the reading that the empty side
  is a complete negative assessment. A case author who leaves a side empty without assessing it
  cannot express that distinction, and the engine cannot detect it.
- **A missing premise is not a verdict.** The runner returns an undetermined decision when a
  required binding is absent; the engine returns `INSUFFICIENT_INFORMATION` only when the
  premise is present but its duty facts are incomplete. The two states are distinct.
- **No "close score."** The engine has no score to be close. A tie between the same duty at the
  same degree is a genuine unranked conflict and returns `JUDGMENT_REQUIRED`.
- **Duplicate entries do not count twice.** The list representation cannot turn one duty into
  extra weight. This removes a v1 artifact, but it also means the engine cannot represent two
  distinct promises of the same type.
- **The seven-duty list is provisional.** Ross offers it without completeness or finality
  (p. 20); the SEP lists five. The engine's closed enum is an engineering constraint, not a
  philosophical conclusion.
- **The engine cannot represent moral uncertainty about the duty assessments.** If the case
  author is unsure whether a duty is upheld or violated, the premise model has no way to say so
  except by omitting information.
- **No genuine-dilemma verdict.** `JUDGMENT_REQUIRED` is a model state. Whether the situation has
  a unique right answer is left open.
- **The legacy verdict enum remains exported.** The package root still exports
  `RossianMoralValue` for compatibility, but the canonical engine returns
  `RossianMoralVerdict`. `RossianEngine` refers to `CorrectedRossianEngine`; there is no second
  rule in the module. The bundled cases and pinned fixture still carry v1 facts and await
  migration.

## 7. Open questions

1. Is an ordinal partial order the best formalization of Ross's comparative judgment, or does
   even a partial order impose more structure than the text allows?
2. Should the degree scale be finer, or should degrees be supplied with a separate rationale
   premise?
3. Which cross-duty constraints beyond non-maleficence/beneficence and perfect
   obligation/positive duty, if any, are textually defensible?
4. How should the same duty on both sides be represented when the two commitments differ in
   content, recipient, or bindingness?
5. Can a multi-act comparison represent Ross's greatest-balance criterion without collapsing
   into a cardinal score?
6. Should actual duty be a separate verdict from prima facie status, and when may the engine
   assert it?
7. Should blame and moral goodness be a separate judgment dimension, given Ross's distinction
   between the right act and the morally good action (pp. 30-31)?
8. How should the relational structure of special obligations enter the premise view?
9. Is the seven-member `DutyType` enumeration adequate, or does the project need a larger
   provisional list?
10. Does the engine's `JUDGMENT_REQUIRED` match what Ross means by perception, or only the input
    to perception?

## Sources inspected

The Ross text is the partial scan held in the research library: front matter and Chapter II of
*The Right and the Good*, edited by Philip Stratton-Lake (Oxford: Clarendon, 1930; reprint 2002),
pp. 16-47. The local text is OCR-derived and contains errors; quotations are short and were
checked against the visible page headers and the sense of the passage. The complete 1930
microfilm is held but licensing-unresolved and was not used. The SEP entry was read from the
local HTML snapshot, first published 12 August 2010, substantive revision 2 March 2022.

| Author | Title | Edition / translation | Passage | What was inspected |
| --- | --- | --- | --- | --- |
| W. D. Ross | *The Right and the Good* | ed. Philip Stratton-Lake, Clarendon/Oxford, 1930; reprint 2002 | pp. 19-20: prima facie duty is "quite distinct from that of being a duty proper"; the term names a consideration that would be a duty proper but for another morally significant kind | The definition and the terminological apology |
| W. D. Ross | same | same | pp. 20-22: the seven-duty division "without claiming completeness or finality"; non-maleficence "a duty distinct from that of beneficence, and ... of a more stringent character"; "prima facie more binding"; the kill/steal examples | The list and the one endorsed cross-duty constraint |
| W. D. Ross | same | same | p. 25: the distinction between parti-resultant and toti-resultant attributes; breaking a promise tends to be wrong, relieving distress tends to be right; actual duty depends on the whole nature of the act | The tendency/whole-act distinction |
| W. D. Ross | same | same | pp. 28-31: particular judgments are not self-evident and not logical conclusions from general principles; "more or less probable opinions"; the right act versus the morally good action and blame | The fallibility of judgment and the rightness/blame distinction |
| W. D. Ross | same | same | p. 41: right acts are those which, "of all those possible for the agent in the circumstances, have the greatest balance" of prima facie rightness over wrongness; "no general rules can, so far as I can see, be laid down"; pp. 41-42: "a great deal of stringency belongs to the duties of 'perfect obligation'" | The actual-duty criterion, the denial of codified comparison, and the weightiness of perfect obligations |
| W. D. Ross | same | same | p. 42: the sense of particular duty "is highly fallible, but it is the only guide we have to our duty" | The fallibility of particular judgment |
| Mark Murphy | "William David Ross" | *Stanford Encyclopedia of Philosophy*, first published 2010, substantive revision 2 March 2022 | §4.1: five basic duties; prima facie duties "do not state our actual obligation or duty proper"; each is "a consideration counting in favour of or against an act"; Rawls's "reasonable ethical criteria" objection; §4.2: "the lack of a rigid hierarchy amongst the duties"; "it is always possible for any one duty to outweigh any other"; §5: the decision "rests with perception"; particular judgments are fallible | The SEP's enumeration, the anti-hierarchy point, the perception passage, and the Rawls objection |

**Read but not relied on.** The same partial scan includes Ross's remarks on the good and on
rightness at pp. 34-47; the engine's claims do not depend on those chapters. The complete 1930
microfilm, *The Foundations of Ethics* (1939), *Kant's Ethical Theory* (1954), *Some Problems in
Ethics* (1930), Rawls's *A Theory of Justice*, and the secondary literature on Rossian ethics
(Phillips, Stratton-Lake, Audi, McNaughton, Hurka) were not inspected. Claims about them are
recorded as second-hand through the SEP and are not used to defend the rule.

## See also

- [Traditions](/research/traditions/) for the seven-way distinction used here.
- [Methodology](/research/methodology/) for software correctness versus philosophical adequacy.
- [Bibliography](/research/bibliography/) for source and licensing notes.
