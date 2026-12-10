---
layout: landing
title: "Contractualism"
description: "A corrected Scanlonian contractualist engine: principles, the Complaint Model, per-person objections, standing, and the informed, unforced, general agreement test."
permalink: /research/traditions/contractualist/
untranslated: true
---

# Contractualism

This page records the corrected Contractualist implementation. The earlier version was a
two-premise trust classifier: it returned `IMPERMISSIBLE` when a breach flag was true or an
aggregate social-trust integer was negative. That rule asked a cooperation question, not
Scanlon's justification question. The corrected engine implements a simplified Scanlonian
Complaint Model over a principle and its best alternative. **Established** means a fact stated
in an inspected passage or in the code; **preliminary** means an interpretive or modeling
judgment.

## Implementation status

The corrected rule is `ContractualistEngine` in
`morals/philosophy/traditions/contractualist.py`. It defines its own premise contract
(`CONTRACTUALIST_CONTRACT`, version 3), typed premise view, and verdict enum. The engine ID
`contractualist` and display name `Contractualist` are preserved.

**Contract.** The evaluand is a principle permitting an action, compared with its best
alternative under Scanlon's Complaint Model. The question is whether any affected person
with a personal and reasonable objection could reasonably reject the principle, given the
strongest complaint against the best alternative. The interpretation identifier is
`contractualist.scanlon-complaint-model.v3`; the declared maturity is `preview`. Public
sources are Scanlon, *What We Owe to Each Other* (1998), pp. 5, 153, 229-230, and 239-240;
Scanlon, "Contractualism and Utilitarianism" (1982), pp. 103-128; and the SEP entry
"Contractualism".

Version 3 adds `contractualist.objection_reasonableness`, a per-person judgment supplied
in the same order as standing. Standing records who may object; reasonableness records
whether the objection is a reasonable basis for rejecting the principle. A personal but
unreasonable or irrelevant objection no longer grounds `UNJUSTIFIABLE`, and the verdict
glosses no longer call every strongest personal burden a reasonable rejection. The
all-affected alternative maximum is unchanged.

The version 1 trust premises (`trust_impact.breach` and
`cooperative_outcome.societal_trust_change`) are no longer bound. The default registry binds
this version 3 contract, and the package root exports `CONTRACTUALIST_CONTRACT` and the
version 3 `ContractualistMoralValue`. The bundled cases and the pinned verdict fixture still
carry the version 1 case facts and await migration by the coordinator. The keyed trolley
documents have been migrated to version 3; other hand-built cases that omit the new
reasonableness premise are reported undetermined rather than guessed.

## 1. Literature-supported claims

Scanlon states the test at *What We Owe to Each Other*, p. 153: "an act is wrong if its
performance under the circumstances would be disallowed by any set of principles for the
general regulation of behavior that no one could reasonably reject as a basis for informed,
unforced general agreement." The formula is principle-directed, and it tests rejection rather
than acceptance. **Established** (text).

The same passage and the 1982 article make three qualifications explicit. "Informed
agreement" excludes agreement based on "superstition or false belief about the consequences";
"unforced" excludes coercion and "being forced to accept an agreement by being in a weak
bargaining position"; and the agreement is "general," a basis for the general regulation of
behavior. The 1982 article calls its own statement "only an approximation." **Established**
(1998 text; 1982 OCR, pp. 110-111).

Scanlon disclaims the bargaining picture: "'contract' and its cognates seem to many people to
suggest a process of self-interested bargaining that is foreign to my account" (p. 5). The
parties are "moved by the aim of finding principles that others, similarly motivated, could
not reasonably reject" (p. 5). The formula is therefore not Gauthier's mutual-advantage
bargain, nor Hare's preference maximization, nor Rawls's veil of ignorance; Scanlon discusses
all three as contrasts at pp. 190-191. **Established** (text).

The Complaint Model is stated at p. 229: "a person's complaint against a principle must have
to do with its effects on him or her, and someone can reasonably reject a principle if there
is some alternative to which no other person has a complaint that is as strong." Scanlon
immediately notes two departures: he allows rejection on grounds of unfair treatment that does
not make the person worse off, and he holds that principles are assessed within a framework of
background principles. **Established** (text).

Contractualism does not aggregate. Scanlon says the "sum of the smaller benefits to others has
no justificatory weight, since there is no individual who enjoys these benefits and would have
to forgo them if the policy were disallowed" (pp. 229-230). SEP summarizes: contractualism
"does not aggregate, but rather focuses on the standpoint of individual persons"; only
"various individuals' reasons for objecting to that principle and alternatives to it" count
(SEP, *Contractualism*, section 3.1, quoting p. 229). **Established** (primary and secondary).

The anti-aggregation commitment is qualified, not absolute. Scanlon explores a relation of
moral "relevance" between harms: if a lesser harm is serious enough to be morally relevant to a
greater one, it may be appropriate to take the number of harms into account; if it is not
relevant, "we do not need to take the number of people who would suffer these two harms into
account" (pp. 239-240). He says he is "not certain" how far this argument can be incorporated
into contractualism. Tomlin calls this the Limited Aggregation view and quotes the same
passage (Tomlin 2017, section I, quoting Scanlon 1998, pp. 239-240). **Established** (text):
the strict Complaint Model is one reading among others, and Scanlon himself leaves room for
relevance-limited aggregation.

SEP separates contractualism from contractarianism. "Under contractarianism, I seek to maximise
my own interests in a bargain with others. Under contractualism, I seek to pursue my interests
in a way that I can justify to others who have their own interests to pursue" (SEP,
*Contractualism*, section 2). Gauthier is the leading modern contractarian: his solution is
"minimax relative concession," equivalent to "maximin relative benefit" as a proportion of
each person's stake (*Morals by Agreement*, p. 14); compliance is explained by "constrained
maximization" (pp. 14-15), and the initial position is governed by a Lockean proviso (SEP,
*Contractarianism*, section 3; Gauthier, p. 15). **Established** (primary and secondary): this
is a different theory with a different currency.

SEP distinguishes the permissibility of an act from blame and responsibility. Intentions and
agents' responsibility affect "the meaning of actions, and thereby affect the ways that it is
appropriate for others to respond to the agent," not the permissibility of the act (SEP,
*Contractualism*, section 4.2, drawing on Scanlon 2015). **Established** (secondary;
Scanlon's chapter 6 was not read in full).

Risk is a live challenge. SEP asks whether contractualist justification is ex post or ex ante;
Scanlon's 1998 book favors ex post justification, while "most contractualists (including
Scanlon himself) now favour either ex ante contractualism or some hybrid view" (SEP,
*Contractualism*, section 11). Steuwer argues for "objective ex ante contractualism": in cases
such as *Dust*, where uncertainty concerns the identity of the victim rather than the
objective chance each person faces, contractualists should use descriptions that reveal the
objective risks individuals face (Steuwer 2021, pp. 111-113, 122-125). **Established**
(secondary and article): the engine's burden model has no risk representation.

## 2. Recognized scholarly interpretations

The 1998 book's formula is itself an "approximation" (1982, p. 110, OCR), and the Complaint
Model is a summary Scanlon both adopts and qualifies (1998, p. 229). A reader should therefore
expect several defensible contractualist engines, not one uniquely correct code path.
**Established** (text).

The aggregation debate is unresolved. SEP presents Taurek's Rocks case: six swimmers, five on
one rock and one on the other, and asks why saving the five is required if contractualism
refuses to aggregate. SEP refers to Reibetanz, Norcross, Kumar, and Fried as responses
(section 8). Reibetanz argues that the general account must accommodate at least some moral
relevance of numbers (1998, pp. 296-298). Scanlon's relevance view and Tomlin's Limited
Aggregation are responses of a different shape: aggregation is permitted only among claims
that are relevant to one another. **Established** (as a dispute).

Interpersonal comparison is a modeling problem. Contractualism is individualist, but it does
not by itself supply a cardinal scale on which one person's burden can be compared with
another's. Scanlon allows reasons beyond well-being, including fairness, status, and
entitlements (1998, pp. 229-230; SEP sections 3.1-3.2). A single integer per person is a
teaching simplification, not a measurement. **Preliminary.**

Standing is also structured. SEP says individuals must object "on their own behalf and not on
behalf of a group" (section 3.1). Scanlon's account ties standing to personal reasons and to
the aim of finding principles no one could reasonably reject. A two-member enum
(`PERSONAL_COMPLAINT` / `NO_STANDING`) records the distinction but not its full structure.
**Preliminary.**

Gauthier's contractarianism has its own internal dispute. The 1986 theory uses minimax
relative concession and constrained maximization; Gauthier's later revision rejects the
bargaining frame and treats the parties as Pareto-optimizers (SEP, *Contractarianism*).
Mixing either version into the Scanlonian engine would conflate two traditions. **Established**
(as a distinction).

## 3. Our computational interpretation

The evaluand is an **act under a principle**. The case author supplies the principle that
permits the act and the best alternative principle under consideration. The engine tests the
permitting principle, not the act's consequences for social trust. It does not generate or
interpret principles; it compares the objections the author describes.

The verdict type is `ContractualistMoralValue`:

| Member | Meaning | Core projection |
| --- | --- | --- |
| `JUSTIFIABLE` | No person with a personal and reasonable objection has a complaint against the principle stronger than the strongest complaint against the alternative. The act is not wrong on this test. | `GOOD` |
| `UNJUSTIFIABLE` | A person with a personal and reasonable objection has a complaint stronger than every complaint against the alternative. On the supplied reasonableness judgment the principle could reasonably be rejected; the act is wrong on this test. | `BAD` |
| `UNDETERMINED` | The premises do not permit the comparison: blank principle or alternative, empty or non-parallel lists, no standing objector, or a negative burden. This is an epistemic/model state, not a permission. | `NEUTRAL` |
| `NOT_APPLICABLE` | The agreement is not informed, not unforced, or not general. The contractualist test does not get a grip. This is not a permission either. | `NEUTRAL` |

The rule reads nine premises:

| Premise key | Type | What the case author supplies |
| --- | --- | --- |
| `contractualist.principle` | Text | The principle permitting the act, stated for general regulation. |
| `contractualist.alternative_principle` | Text | The best alternative principle under consideration. |
| `contractualist.objection_burdens` | List of integers | Each affected person's burden under the permitting principle. |
| `contractualist.alternative_burdens` | List of integers | The same person's burden under the alternative principle. |
| `contractualist.standing` | List of `ComplaintStanding` | Whether each person's objection is a personal complaint. |
| `contractualist.objection_reasonableness` | List of `ComplaintReasonableness` | Whether each personal objection is a reasonable basis for rejecting the principle. |
| `contractualist.informed` | Boolean | Whether the agreement is informed rather than based on false belief. |
| `contractualist.unforced` | Boolean | Whether the agreement is unforced rather than coerced or extracted from weakness. |
| `contractualist.general` | Boolean | Whether the principle is for the general regulation of behavior, not a one-off exception. |

The first six entries are parallel: entry `i` in the two burden lists, the standing list, and
the reasonableness list refers to the same person. The lists carry no names or group
identities; a person is an entry. The burden integers are on one common teaching scale and
must be non-negative. The engine does not measure them.

The rule is a short decision tree:

| Order | Condition | Verdict |
| --- | --- | --- |
| 1 | `informed`, `unforced`, or `general` is false | `NOT_APPLICABLE` |
| 2 | Either principle is blank; either burden list is empty; the four parallel lists are mismatched; or a burden is negative | `UNDETERMINED` |
| 3 | No entry has `PERSONAL_COMPLAINT` standing | `UNDETERMINED` |
| 4 | No standing entry has `REASONABLE_BASIS` | `JUSTIFIABLE` |
| 5 | Some standing, reasonable objector's burden is greater than the maximum alternative burden over everyone affected by the alternative | `UNJUSTIFIABLE` |
| 6 | Otherwise | `JUSTIFIABLE` |

This is the Complaint Model, not a sum. The alternative maximum is compared one-to-one with
each standing, reasonable objection. A million people with a burden of 1 do not outweigh one
person with a burden of 100. Equality is not enough for rejection: a complaint must be
strictly stronger than every complaint against the alternative, so a tie is `JUSTIFIABLE`.

Standing and reasonableness are separate gates. Standing answers who may object; a personal
complaint that is recorded as `NOT_A_REASONABLE_BASIS` is excluded from the comparison. If
every personal objection is unreasonable, the principle survives the supplied test and the
verdict is `JUSTIFIABLE`; if no one has standing, the comparison has not been made and the
verdict is `UNDETERMINED`. The engine cannot assess reasonableness, so the case author must
supply that judgment and defend it.

### Execution branches

| Branch ID | Condition | Verdict |
| --- | --- | --- |
| `preconditions_not_applicable` | A failed agreement qualification | `NOT_APPLICABLE` |
| `malformed_comparison` | A blank object, an empty or non-parallel list, or a negative burden | `UNDETERMINED` |
| `no_standing_objector` | No personal complaint is recorded | `UNDETERMINED` |
| `no_reasonable_objection` | Personal complaints exist, but none is a reasonable basis | `JUSTIFIABLE` |
| `reasonable_rejection` | A standing, reasonable objection exceeds the alternative maximum | `UNJUSTIFIABLE` |
| `no_reasonable_rejection` | Otherwise | `JUSTIFIABLE` |

A supplied false agreement qualification is also a partial-basis judgment: the qualifications
are checked before the comparison, so the runner can report `NOT_APPLICABLE` before the
remaining premises are supplied.

The benchmark is the maximum alternative burden over **everyone affected by the alternative**,
not only over the people with standing against the assessed principle. A person who cannot object
to the principle can still be burdened by its alternative; that burden is part of the comparison
even though the person's objection is not. Reasonableness is recorded only for objections to the
assessed principle; it does not filter the alternative maximum. This preserves Scanlon's
all-affected benchmark while excluding personal but unreasonable objections from grounding
rejection.

### Worked example: a justified breach and an unjustified breach

| Case | Premises | Verdict |
| --- | --- | --- |
| Minor promise, drowning child | Principle: "break a minor promise to save a drowning child." Alternative: "keep the promise." Objections `[1]` (promisee), alternatives `[100]` (child), standing `[PERSONAL_COMPLAINT]`, reasonableness `[REASONABLE_BASIS]`, all agreements true. | `JUSTIFIABLE` |
| Serious promise, minor inconvenience | Principle: "break a serious promise to avoid a minor inconvenience." Alternative: "keep the promise." Objections `[50]` (promisee), alternatives `[1]` (agent), standing `[PERSONAL_COMPLAINT]`, reasonableness `[REASONABLE_BASIS]`, all agreements true. | `UNJUSTIFIABLE` |
| Personal but unreasonable objection | Objections `[10]`, alternatives `[5]`, standing `[PERSONAL_COMPLAINT]`, reasonableness `[NOT_A_REASONABLE_BASIS]`, all agreements true. | `JUSTIFIABLE` |

Both promise cases break a promise. The old engine returned `IMPERMISSIBLE` for both whenever
the breach flag was true. The corrected engine distinguishes them by the strength of the
promisee's complaint against the alternative. The third case shows the final refinement: a
personal burden that the case author records as unreasonable or irrelevant cannot make the
principle `UNJUSTIFIABLE`. The engine reports `JUSTIFIABLE` with the `no_reasonable_objection`
branch and says that the result is a determination for the principle, not an absence of a
comparison.

### Worked example: aggregation versus individual complaint

| Case | Premises | Verdict |
| --- | --- | --- |
| Concentrated burden, many beneficiaries | Objections `[100, 0, 0, ...]`; alternatives `[10, 1, 1, ...]`; all standing and reasonable. The principle burdens one person by 100 and leaves 1,000 others at 0; the alternative burdens the first by 10 and each of the others by 1. The summed burden under the principle (100) is lower than under the alternative (1,010), but the first person's complaint is 100 against an alternative maximum of 10. | `UNJUSTIFIABLE` |
| Spread burdens | Objections `[5, 5]`; alternatives `[10, 10]`; both standing and reasonable. No individual complaint exceeds the alternative maximum. | `JUSTIFIABLE` |

The first pair isolates the anti-aggregation commitment. The engine does not read a total
social-trust change, a net benefit, or a sum of burdens. It reads the strongest individual
complaint.

The benchmark also includes burdens borne by people without standing. Suppose the objections are
`[100, 0]`, the alternatives are `[10, 50]`, and standing is `[PERSONAL_COMPLAINT, NO_STANDING]`.
The second person may not object to the principle, but the alternative burdens that person by 50,
so the alternative maximum is 50; the first person's complaint of 100 still makes the principle
`UNJUSTIFIABLE`. Standing governs who may object, not whose alternative burden counts.

### Wrongness is not blame

The engine returns a verdict about the principle's justifiability. It does not return a verdict
about the agent's blameworthiness, responsibility, motive, or character. A person can act
wrongly without being blameworthy (for example, through excusable ignorance), and a
blameworthy person can act permissibly. `JUSTIFIABLE` therefore does not mean "praiseworthy,"
and `UNJUSTIFIABLE` does not mean "blameworthy." Scanlon's distinction between the
permissibility of an act and moral reaction responsibility is recorded in SEP section 4.2; the
engine's two-member standing enum is not an agent-responsibility channel.

## 4. Engineering assumptions

- **One common scale.** The burden integers are comparable across persons and across the two
  principles. Contractualism does not supply this scale; the case author does.
- **The comparison set is supplied.** The engine does not discover feasible alternatives or
  rank them. The author names the best alternative.
- **The principle is supplied.** The engine does not generate principles, parse their text, or
  verify that they are general. The `general` boolean records the author's judgment.
- **The lists are parallel.** Position is personal identity across the two burden lists, the
  standing list, and the reasonableness list. A mismatch is a data error, not a different moral
  result.
- **The alternative maximum is the benchmark.** The rule takes the strongest alternative burden
  over everyone affected by the alternative and compares every standing, reasonable objection
  with it. A non-standing person does not object, but the burden the alternative imposes on that
  person still counts in the benchmark. This is the formal device for Scanlon's "no other person
  has a complaint that is as strong."
- **Standing and reasonableness are separate.** Standing answers who may object. Reasonableness
  answers whether a personal objection is a basis for rejection. The case author supplies both
  judgments, and the engine cannot derive either from the principle text or the burdens.
- **Equality is not rejection.** A complaint equal to the alternative maximum is not stronger
  than it, so the principle is justifiable. This is a modeling choice; the open question is
  recorded below.
- **All premises are required.** A case that omits one is undetermined by the runner; the
  engine is not called. The engine's own `UNDETERMINED` covers a malformed but complete
  comparison.
- **The action text is a label.** The verdict depends on the principle, alternative, burdens,
  standing, and agreement premises, never on the wording of the action description.

## 5. Unsupported or insufficiently justified assumptions

- **A single integer cannot carry the pluralism of personal reasons.** Scanlon allows
  rejection on grounds of fairness, status, rights, and entitlements, not only well-being
  (1998, pp. 229-230; SEP section 3.2). Two persons with the same burden integer may have
  different kinds of complaint. **Preliminary.**
- **Interpersonal comparability is assumed.** The teaching scale compares burdens across
  persons. Scanlon's view is individualist but does not thereby supply a cardinal interpersonal
  scale. **Preliminary.**
- **Strict non-aggregation is one response to a contested problem.** Scanlon himself explores
  relevance-limited aggregation at pp. 239-240 and is uncertain about it. Tomlin, Voorhoeve,
  Kamm, and Otsuka defend limited-aggregation views; Reibetanz argues that numbers must matter
  in some cases. The engine implements the strict Complaint Model and cannot represent
  relevance, numbers, or a threshold. **Preliminary.**
- **Risk and uncertainty are absent.** The burdens are treated as certain costs. SEP section 11
  and Steuwer 2021 show that ex ante, ex post, and objective-risk descriptions can yield
  different contractualist verdicts. The engine has no probability, chance, or ex ante
  premise. **Preliminary.**
- **Future people and non-human animals are absent.** The burdens are borne by the listed
  persons. SEP sections 12-13 discuss the challenge; the engine has no representation for
  parties who cannot reciprocate or bargain. **Preliminary.**
- **The agreement qualifications are coarse booleans.** An agreement can be partially
  informed or subtly coerced. The engine treats each qualification as categorical. The
  `general` premise is an operationalization of the formula's "general agreement"; the engine
  cannot inspect the principle's actual form. **Preliminary.**
- **The principle text can be tendentious.** The author can frame the principle and the
  alternative so that the comparison favors a conclusion. The engine does not check that the
  alternative is the best one or that the burdens are honest estimates. **Preliminary.**
- **Reasonableness is asserted, not assessed.** The author marks each objection as a reasonable
  basis or not. The engine cannot test whether an objection is one others similarly motivated
  could not reasonably dismiss. A tendentious author can exclude a genuine objection by marking
  it unreasonable, or inflate a weak objection by marking it reasonable. The premise makes the
  judgment explicit and reviewable; it does not establish it. **Preliminary.**
- **The 1982 text was inspected through OCR.** The held PDF has no text layer; the OCR
  companion is usable but is not a scholarly edition. The page citations at pp. 110-111 are
  OCR-derived. Scanlon's chapter 6 on responsibility was not read in full. **Preliminary.**

## 6. Known limitations and counterexamples

- **Rescue cases.** In Taurek's Rocks, saving five people rather than one looks required. The
  strict Complaint Model can treat the individual complaints as evenly balanced and fail to
  explain the numbers. The engine will return `JUSTIFIABLE` for a principle that saves the one
  when the per-person alternative burdens are equal, because no complaint is stronger. This is
  the central unresolved aggregation objection, not an implementation bug.
- **Personal but unreasonable objections do not defeat a principle.** A person with standing
  whose objection is recorded as `NOT_A_REASONABLE_BASIS` does not count in the rejection
  comparison. If every personal objection is unreasonable, the verdict is `JUSTIFIABLE`, not
  `UNDETERMINED`. The judgment of reasonableness is the author's, and the engine cannot check
  it.
- **Non-standing objections do not defeat a principle.** A person who objects on behalf of
  others, or who has no personal complaint, does not count as a standing objector. The burden the
  alternative imposes on that person still enters the alternative maximum, so the engine does not
  simply ignore the person. The two-member enum cannot represent how a group-directed objection
  should count.
- **A large burden without standing does not defeat a principle.** This follows from the
  standing rule, but it can look counterintuitive when the non-standing person is the one who
  bears the most.
- **Undetermined and not applicable are not permissions.** A caller that maps a non-`BAD`
  value to "allowed" would misread the engine. The core projection maps both to `NEUTRAL` for
  comparison only; their `moral_quality()` glosses say the test was not determined or not
  applicable.
- **The old version's counterexamples no longer apply to this rule.** A one-unit trust drop no
  longer makes an act impermissible, and a breach no longer overrides a positive aggregate.
  The converse is also true: the corrected engine no longer recognizes trust consequences at
  all.
- **The bundled cases have not migrated.** The default registry binds the version 3 contract,
  and the package root exports it, but the bundled cases are still complete `MoralContext`
  inputs. A complete context supplies none of the new premises, so those cases cannot be
  evaluated by the corrected rule without case migration and a pinned-fixture update. Hand-built
  cases that carry the first-pass contractualist premises but omit
  `contractualist.objection_reasonableness` are undetermined until they are migrated.

## 7. Open questions

- **Which aggregation rule?** Strict Complaint Model, relevance-limited aggregation, ex ante
  aggregation, or a hybrid? The engine implements one; the literature defends several.
- **How should reasons beyond well-being be represented?** A single integer cannot distinguish
  harm, unfairness, disrespect, and rights violation.
- **How should reasonableness be assessed?** The engine accepts a per-person judgment. A
  richer model might represent the kind of reason, its relevance to the principle, and whether
  others similarly motivated could dismiss it.
- **What is the interpersonal scale?** Is there a defensible common measure, or must the model
  stay ordinal or comparative?
- **How should risk, uncertainty, future people, and animals enter?** The engine has no
  premises for them; SEP sections 11-13 and Steuwer 2021 are starting points.
- **Should the engine generate or interpret principles?** It currently accepts text and
  compares supplied burdens.
- **How should ties work?** This implementation treats equality as justifiable because no
  complaint is stronger. A different reading might treat a tie as undetermined.
- **Should wrongness and blame be separate verdicts?** The engine states the distinction but
  has no agent-responsibility channel.
- **Should Gauthier's contractarianism be a separate engine?** It would need bargaining
  positions, relative concessions, compliance, and the Lockean proviso, and would return
  verdicts such as constrained maximizer or free rider, not `JUSTIFIABLE`/`UNJUSTIFIABLE`.

## Sources inspected

| Author | Work and edition | Passage inspected | Use |
| --- | --- | --- | --- |
| T. M. Scanlon | *What We Owe to Each Other* (Belknap/Harvard, 1998), OCR-derived text | Introduction, p. 5 (anti-bargaining; the parties' shared aim); p. 153 (the formula); pp. 190-191 (contrasts with Gauthier, Hare, and Rawls); p. 229 (the Complaint Model and its two departures); pp. 229-230 (anti-aggregation); pp. 239-240 (relevance-limited aggregation) | The principle-level test, the Complaint Model, non-aggregation, and the contrast with contractarianism |
| T. M. Scanlon | "Contractualism and Utilitarianism" (1982), pp. 103-128, OCR companion | pp. 110-111 (the formula; "only an approximation"; informed, unforced, general; reasonableness of rejecting rather than accepting) | The 1982 formulation and its qualifications |
| SEP | *Contractualism* | sections 2, 3.1, 4.2, 8, and 11 | The contractualism/contractarianism contrast, non-aggregation and standing, blame and responsibility, the Taurek challenge, and risk |
| SEP | *Contractarianism* | sections on minimax relative concession, constrained maximization, the Lockean proviso, and Gauthier's 2013 revision | The contractarian rival |
| David Gauthier | *Morals by Agreement* (Clarendon, 1986) | Introduction, pp. 14-16 (minimax relative concession, maximin relative benefit, constrained maximization, the Archimedean point) | The contrast with the Scanlonian test |
| Bastian Steuwer | "Contractualism, Complaints, and Risk," *JESP* 19(2) (2021): 111-147 | pp. 111-113 (the largest-complaint formulation; *Dust*); pp. 122-125 (epistemic versus objective risk; objective ex ante contractualism) | The risk limitation |
| Patrick Tomlin | "On Limited Aggregation," *Philosophy & Public Affairs* 45(3) (2017): 232-260 | section I (Pure Aggregation, Anti-Aggregation, Limited Aggregation; the Scanlon relevance quotation) | The aggregation-debate limitation |
| Sophia Reibetanz | "Contractualism and Aggregation," *Ethics* 108 (1998): 296-311 | pp. 296-298 (the numbers challenge and the general account) | The aggregation-debate limitation; the held copy's licensing is unresolved |

**Held but not inspected in full:** Scanlon, *What We Owe to Each Other*, chapter 6 (responsibility
and blame); Gauthier, *Morals by Agreement*, chapters V-VII; Reibetanz beyond the opening pages.
**Not held:** Norcross, Kumar, and Fried on aggregation; the secondary literature on Scanlonian
blame; Gauthier's 2013 revision article. These gaps are the reason the page marks the aggregation
and blame discussions **preliminary**.
