---
layout: landing
title: "Utilitarianism"
description: "A comparative act-utilitarian engine: alternative utilities, comparison completeness, declared value theory and aggregation, trivial optimality, and unsupported-metric outcomes."
permalink: /research/traditions/utilitarian/
untranslated: true
---

# Utilitarianism

The corrected Utilitarian engine implements maximizing act utilitarianism as a comparison
over a supplied feasible set. It does not judge an act by the sign of its own utility. An act
is `OPTIMAL` when it is strictly best in a complete feasible set, `TIED_OPTIMAL` when it ties
the best alternative in a complete set, `TRIVIALLY_OPTIMAL` when it is the sole feasible act in
a complete set, `SUBOPTIMAL` when a supplied alternative is better, and `UNDETERMINED` when the
comparison set is partial or unspecified or the declared value theory or aggregation rule is
unsupported. **Established** means a code or inspected-text fact; **preliminary** marks an
interpretive judgment of this workstream.

## Implementation status

The one implementation is `UtilitarianEngine` in
`morals/philosophy/traditions/utilitarian.py`. It defines its own version 2 contract,
`UTILITARIAN_CONTRACT`, its typed view `UtilitarianPremises`, and the verdict enum
`UtilitarianMoralValue`. The engine ID `utilitarian` and display name `Utilitarian` are
preserved. The earlier sign test, the `net_flourishing` fallback, and the fixed 0.8/0.6
time-horizon discount are removed from the criterion; there is no second implementation.

**Contract.** The evaluand is an act compared with the complete set of incompatible feasible
alternatives available to the agent on the occasion. The question is whether the act's net
good equals or exceeds the net good of every incompatible feasible alternative under the
declared value theory and aggregation rule. The interpretation identifier is
`utilitarian.act-maximizing.v2`; the declared maturity is `defensible-with-limitations`.
Public sources are Mill, *Utilitarianism* (7th ed., 1879), ch. 2; Sidgwick, *The Methods of
Ethics* (7th ed., 1907), IV.1 §2; Bentham, *An Introduction to the Principles of Morals and
Legislation* (1823), ch. IV; and the SEP entry "Consequentialism", §1.

The final 0.8 refinement moves the nonempty-better-alternative check before the completeness
gate. A supplied feasible alternative with greater net good proves that the act is not
maximizing even when the list is marked `UNSPECIFIED`; completeness is needed only to
establish that no better alternative exists. An unsupported value theory or aggregation rule
still withholds the comparison, because the engine cannot state what the integers mean.

The shared `consequences.net_utility` definition is reused. The corrected Aristotelian and
Rossian rules no longer bind it, but other engines may read the same supplied fact for
different purposes. Its shared description still mentions time discounting; the Utilitarian
binding reinterprets the integer as act utility before comparison and does not discount it. The engine is the canonical
`utilitarian` registration. The bundled cases, the pinned verdict fixture, and complete-context
callers still need migration: they do not supply the alternative list or the declarations, so
the engine reports those calls undetermined rather than guessing.

## 1. Literature-supported claims

- **Established.** Mill states the standard as a proportional promotion of happiness:
  "actions are right in proportion as they tend to promote happiness, wrong as they tend to
  produce the reverse of happiness." Happiness is "pleasure, and the absence of pain"
  (*Utilitarianism*, ch. 2; local text lines 291-295). The standard is "the greatest amount of
  happiness altogether", not the agent's own (455-467), and each person's happiness counts
  equally, with allowance for kind (2434-2451).
- **Established.** Mill separates the rule of action from the motive: "the motive has nothing
  to do with the morality of the action, though much with the worth of the agent"
  (ch. 2, 725-728). The engine therefore judges an act, not an agent.
- **Established.** Sidgwick defines the Greatest Happiness as "the greatest possible surplus of
  pleasure over pain" and states the assumption that pleasures and pains "are capable of being
  compared quantitatively" (*The Methods of Ethics*, IV.1 §2; lines 16980-16995). From the
  "point of view of the Universe", one person's good is of no more importance than another's
  (Book III, lines 15850-15852).
- **Established.** Bentham's calculus lists intensity, duration, certainty, propinquity,
  fecundity, purity, and extent, sums pleasures and pains within a person, and repeats the
  process across persons (*An Introduction to the Principles of Morals and Legislation*,
  ch. IV; lines 5600-5804). Propinquity is one dimension of the calculus, not a two-bracket
  time multiplier.
- **Established.** The criterion is comparative. SEP formulates act consequentialism as
  maximizing net good over "any incompatible act available to the agent on that occasion"
  (*Consequentialism*, §1; secondary source). Moore states the same structure for absolute
  rightness: it asserts "that more good or less evil will exist in the world, if it be
  adopted, than if anything else be done instead" (*Principia Ethica*, §16; lines 1926-1960).
- **Established.** The inspected classical texts are hedonistic, but Moore holds that "many
  different things are good and evil in themselves" (*Principia Ethica*, preface and §16).
  A single utility integer therefore cannot represent every value theory without a declared
  choice.

## 2. Recognized scholarly interpretations

- **Established (as a dispute).** Whether Mill is an act- or rule/indirect utilitarian is
  contested. Mill defends "secondary principles" and warns against trying "to test each
  individual action directly by the first principle" (ch. 2, 940-967). The engine chooses the
  act-level maximizing reconstruction and records the indirect reading as a rival.
- **Established (as a dispute).** Rule-utilitarianism evaluates rules or codes, not isolated
  acts. Hooker's fixed-rate version evaluates the code whose internalization by 90% of people
  has the greatest expected value, and replies to Ridge's variable-rate alternative
  (Hooker and Fletcher 2008, abstract and §I). Mokriski defends rule utilitarianism through the
  eligibility theory of meaning (2020, abstract and opening). Neither is implemented here.
- **Established (as a taxonomy).** Hedonistic, preference, and objective-list or ideal values
  are distinct theories. The inspected Bentham, Mill, and Sidgwick texts are hedonistic; Moore's
  ideal utilitarianism is pluralist. The engine does not settle the choice; it requires the
  case author to declare it.
- **Established (as a dispute).** Total and average aggregation are different theories. The
  classical Greatest Happiness is a total surplus (Sidgwick, IV.1 §2), while average
  utilitarianism divides by the number of persons. Prioritarianism weights gains by how badly
  off the recipient is (Otsuka 2015, opening; Tännsjö 2015, introduction). The engine records
  the aggregation rule and does not compute either variant from individual impacts.
- **Established (as a dispute).** The separateness-of-persons and aggregation objections deny
  that losses to one person may be compensated by gains to others. Gustafsson argues that
  utilitarian evaluations can be justified without moral aggregation through the Argument for
  Best Outcomes (2021, abstract and §1); Tomlin surveys pure aggregation, anti-aggregation, and
  limited-aggregation views (2017, introduction, pp. 232-234). The engine's scalar hides this
  dispute rather than resolving it.
- **Preliminary.** Mill's punishment condition, as SEP reports it, treats an act as morally
  wrong only when it fails to maximize and the agent is liable to punishment (§6, citing Mill
  1861). The engine's `SUBOPTIMAL` means only "not the maximizing choice"; it is not a
  blameworthiness verdict.

## 3. Our computational interpretation

The evaluand is one action considered together with the set of incompatible actions available
to the agent on that occasion. The case author supplies the act's total net good, the total net
good of each supplied alternative, and a completeness statement. The rule returns one of five
verdicts:

| Member | Meaning | Core projection | Public gloss |
| --- | --- | --- | --- |
| `OPTIMAL` | The act is strictly best in a complete feasible set. | `GOOD` | The act maximizes net good among the complete feasible alternatives. |
| `TIED_OPTIMAL` | The act equals the best alternative in a complete feasible set. | `GOOD` | The act ties for the greatest net good. |
| `TRIVIALLY_OPTIMAL` | The act is the only feasible act in a complete set. | `GOOD` | The act satisfies the maximizing criterion trivially; the outcome may still be harmful, so this is not a claim that the consequences are good. |
| `SUBOPTIMAL` | A supplied alternative has greater net good. | `BAD` | The act is not the maximizing choice. |
| `UNDETERMINED` | The comparison set is partial or unspecified without a better supplied alternative, or the declared metric is unsupported. | `NEUTRAL` | Optimality is not established. |

The core projection is a comparison device. It does not say that a suboptimal act is vicious,
that a blameless agent is bad, or that a right act with a bad outcome is good in every respect.
In particular, `UNDETERMINED` projects to `NEUTRAL` with a gloss of "not established", not
"neutral in value".

The rule reads five premises:

| Premise key | Type | What the assessor supplies |
| --- | --- | --- |
| `consequences.net_utility` | Integer | The act's total net good under the declared value theory and aggregation rule. |
| `utilitarian.alternative_utilities` | List of integers | The total net good of each incompatible feasible alternative. |
| `utilitarian.comparison_completeness` | Enum: `COMPLETE`, `PARTIAL`, `UNSPECIFIED` | Whether the alternative list is the complete feasible set, some of it, or not specified. |
| `utilitarian.value_theory` | Enum: `HEDONISTIC`, `PREFERENCE`, `OBJECTIVE_LIST`, `UNSUPPORTED` | Which value theory the integers represent, or that the case relies on one the engine does not implement. |
| `utilitarian.aggregation_rule` | Enum: `TOTAL`, `AVERAGE`, `UNSUPPORTED` | Whether the integers are totals or averages across persons, or an unsupported rule such as prioritarian weighting. |

The rule is a small decision tree:

| Order | Condition | Verdict |
| --- | --- | --- |
| 1 | `value_theory` or `aggregation_rule` is `UNSUPPORTED` | `UNDETERMINED` |
| 2 | A nonempty alternative list has a maximum above the act's utility | `SUBOPTIMAL` |
| 3 | `comparison_completeness` is `UNSPECIFIED` | `UNDETERMINED` |
| 4 | No alternatives and completeness is `COMPLETE` | `TRIVIALLY_OPTIMAL` (the act is the only feasible act) |
| 5 | No alternatives and completeness is `PARTIAL` | `UNDETERMINED` |
| 6 | The act equals the maximum, completeness is `COMPLETE` | `TIED_OPTIMAL` |
| 7 | The act exceeds the maximum, completeness is `COMPLETE` | `OPTIMAL` |
| 8 | The act is at least the maximum, completeness is `PARTIAL` | `UNDETERMINED` |

A supplied better alternative is sufficient for `SUBOPTIMAL` even in a partial or unspecified
list: the act is not the maximizing choice whatever unlisted alternatives may exist.
Completeness is needed only to establish that no better alternative exists. The check is
therefore prior to the completeness gate.

### Execution branches

| Branch ID | Condition | Verdict |
| --- | --- | --- |
| `unsupported_value_theory` | `value_theory` is `UNSUPPORTED` | `UNDETERMINED` |
| `unsupported_aggregation_rule` | `aggregation_rule` is `UNSUPPORTED` | `UNDETERMINED` |
| `supplied_better_alternative` | A supplied alternative has greater net good | `SUBOPTIMAL` |
| `unspecified_comparison` | `UNSPECIFIED` and no better supplied alternative | `UNDETERMINED` |
| `sole_feasible_act` | No alternatives and `COMPLETE` | `TRIVIALLY_OPTIMAL` |
| `partial_comparison_without_alternatives` | No alternatives and `PARTIAL` | `UNDETERMINED` |
| `tied_optimal` | Equals the maximum and `COMPLETE` | `TIED_OPTIMAL` |
| `strictly_optimal` | Exceeds the maximum and `COMPLETE` | `OPTIMAL` |
| `partial_comparison_not_decisive` | At least the maximum and `PARTIAL` | `UNDETERMINED` |

A supplied better alternative alone is also a partial-basis judgment: the runner can report
`SUBOPTIMAL` before the completeness declaration and the metric declarations are supplied,
unless a supplied metric declaration is `UNSUPPORTED`.

Worked cases under hedonistic total utilitarianism:

| Case | Act utility | Alternatives | Completeness | Verdict | Why |
| --- | --- | --- | --- | --- | --- |
| Positive but not maximizing | 10 | `[100]` | `COMPLETE` | `SUBOPTIMAL` | A better feasible act exists. |
| All options harmful | -10 | `[-100]` | `COMPLETE` | `OPTIMAL` | The act is the least bad feasible choice. |
| Tie for best | 10 | `[10]` | `COMPLETE` | `TIED_OPTIMAL` | The act is one of the acts tied for best. |
| Only feasible act | -5 | `[]` | `COMPLETE` | `TRIVIALLY_OPTIMAL` | A trivial maximizing verdict; the outcome is still harmful. |
| Partial list, act looks best | 10 | `[0]` | `PARTIAL` | `UNDETERMINED` | An unlisted alternative may be better. |
| Unspecified list | 10 | `[]` | `UNSPECIFIED` | `UNDETERMINED` | No comparison set is asserted and no better alternative is supplied. |
| Unspecified list with a better alternative | 10 | `[100]` | `UNSPECIFIED` | `SUBOPTIMAL` | One supplied feasible alternative already proves the act is not maximizing. |
| Unsupported value theory | 10 | `[0]` | `COMPLETE` | `UNDETERMINED` | The engine will not compare integers under a metric it cannot state. |

The value-theory and aggregation premises do not change the arithmetic; they declare what the
integers mean. The engine compares integers only within one declaration and never substitutes
a hedonistic score for an objective-list score or a total for an average. An `UNSUPPORTED`
value theory or aggregation rule yields `UNDETERMINED` rather than a comparison whose metric the
engine cannot state. It cannot verify the declaration or detect a mixed list; that remains the
case author's responsibility.

## 4. Engineering assumptions

- **One common cardinal scale.** Act and alternative utilities are comparable integers. The
  engine cannot check that they were measured the same way.
- **The comparison set is supplied.** The assessor, not the engine, identifies the incompatible
  feasible alternatives and states whether the list is complete.
- **The utility integer is an author-supplied measurement.** The engine does not measure,
  predict, aggregate persons, or compute an average from `individual_impact`.
- **Value theory and aggregation are declarations.** They record the metric rather than
  triggering a different calculation. An unsupported declaration is not mapped onto an
  implemented theory; it returns `UNDETERMINED`. A separate engine per theory would make the
  distinction more visible.
- **The action text is a label.** The verdict depends only on the five premises, so a change of
  wording or case label does not change the result.
- **No time discount.** A near-term and a long-term consequence of equal net utility are
  treated alike. Bentham's propinquity and the other calculus dimensions are not represented.
- **Act-level evaluation.** Rule-utilitarian and indirect readings are not modeled.

## 5. Unsupported or insufficiently justified assumptions

- The engine does not justify hedonism over preference or objective-list value. It requires a
  declaration and then treats the integers as authoritative. **Preliminary.**
- The engine does not justify total over average aggregation, or interpersonal aggregation at
  all. The separateness-of-persons objection is not answered. **Preliminary.**
- A single scalar cannot represent distribution. A +10 act concentrated on one person and a
  +10 act spread across many are indistinguishable unless the case supplies different totals.
  **Established** (implementation).
- The completeness flag is a modeling device. A case author can state `COMPLETE` falsely, and
  the engine cannot detect an omitted alternative. **Established** (implementation).
- The unsupported-metric branch is not a comparison. A case that declares a value theory or
  aggregation rule outside the implemented members gets `UNDETERMINED`, not a fallback to total
  hedonism. **Established** (implementation).
- `TRIVIALLY_OPTIMAL` records permission under the maximizing criterion when no alternative
  exists; it does not say that the sole act's outcome is good. **Established** (implementation).
- Cardinal commensurability is assumed. Sidgwick states the assumption explicitly; Mill's
  qualitative hedonism complicates it; ordinal preferences and incommensurable values are not
  representable. **Preliminary.**
- Moore's plural intrinsic goods cannot be carried by one integer without a contested
  aggregation. Declaring `OBJECTIVE_LIST` does not solve the measurement problem.
  **Preliminary.**
- An `UNSPECIFIED` list withholds optimality, not a supplied comparison. A nonempty supplied
  alternative with greater net good is sufficient for `SUBOPTIMAL` regardless of the flag; only
  the branch that would claim the act is optimal needs the completeness assertion. The engine
  still cannot detect an omitted alternative that would be better than the act. **Preliminary**
  (modeling decision).
- The engine does not represent uncertainty, risk, probabilities, variable populations, or
  moral uncertainty. Expected-value and population-ethics treatments are absent.
  **Established** (scope).
- The complete-context compatibility path cannot supply the four new premises. Until the
  shared schema is migrated, `run_engines` and complete `MoralContext` callers cannot obtain a
  corrected verdict. **Established** (integration status).

## 6. Known limitations and counterexamples

- **A positive act can be wrong.** Net +10 against a feasible +100 is `SUBOPTIMAL`; a sign test
  would have permitted it.
- **A negative act can be right.** Net -10 against a feasible -100 is `OPTIMAL`; a sign test
  would have rejected every option.
- **A sole feasible act can be harmful.** `TRIVIALLY_OPTIMAL` with a negative utility still
  records the act as permitted under the criterion. The gloss denies that the outcome is good,
  but a reader who sees only the core `GOOD` may overread it.
- **The assessor controls the comparison.** Choosing a low or incomplete alternative list can
  make an act look optimal; the completeness flag records but does not audit the choice.
- **Distribution disappears.** The scalar already sums or averages persons. The engine cannot
  show who bears the harm or gains the benefit.
- **Metric mixing is undetectable.** A hedonistic act value compared with an objective-list
  alternative value is invalid input, but the types cannot distinguish them.
- **Time is flat.** A long-delayed harm counts as much as an immediate one of the same
  magnitude. The removed 0.8/0.6 multipliers were arbitrary, but removing them leaves
  propinquity and certainty unrepresented rather than solved.
- **Uncertainty is absent.** The rule compares point estimates, not expected values or
  distributions.
- **Rule utilitarianism is absent.** Mill's secondary-principle passage supports an indirect
  reading that this act-level engine does not implement.
- **Blame is absent.** `SUBOPTIMAL` is not a finding of culpability, punishability, or bad
  character.
- **Presentation may mislead.** The shared `MoralValue.NEUTRAL` label can read as "neutral in
  value" even though the engine's gloss says "not established". A separate determinacy channel
  would be clearer.

## 7. Open questions

- Should hedonistic, preference, and objective-list utilitarianism be one declared-premise
  engine or three engines with different measurement and aggregation rules?
- Should average utilitarianism be a separate engine so the theoretical difference is visible?
- Should the engine report a degree of suboptimality, or only the comparative verdict? A degree
  field could help teaching but must not become a hidden cardinal scale.
- Should `individual_impact` become a first-class premise, with the engine computing total or
  average? That would expose distribution but require resolving the separateness-of-persons
  objection.
- How should the engine treat ties when the agent may choose among several optimal acts: as a
  permission, an underdetermination, or a separate choice set?
- Should the engine distinguish "wrong" from "suboptimal but excused" in Mill's punitive sense?
  That needs a theory of blame and a separate agent-standing channel.
- How should uncertainty, risk, and variable populations be represented? MacAskill, Bykvist, and
  Ord's *Moral Uncertainty* is held but was not inspected for this correction.
- Should the act-level engine be paired with a rule-utilitarian engine rather than treated as
  the whole utilitarian reading?
- Which aggregation view should the project implement beyond total and average: prioritarian
  weighting, limited aggregation, or a claim-based alternative? The held articles record the
  dispute but the engine does not model it.

## Sources

| Author | Work | Edition / translation | Passages inspected | Status |
| --- | --- | --- | --- | --- |
| Mill, John Stuart | *Utilitarianism* | 7th ed., London: Longmans, Green, 1879; Project Gutenberg text | ch. 2, lines 291-295 (Greatest Happiness Principle; pleasure and absence of pain), 455-474 (greatest amount altogether), 710-744 (rule of action vs motive and worth of agent), 925-967 (secondary principles; warning against testing each act directly); ch. 5, lines 2434-2451 ("everybody to count for one") | Inspected: public-domain text; no critical apparatus |
| Bentham, Jeremy | *An Introduction to the Principles of Morals and Legislation* | Corrected 1823 edition; World Public Library OCR, with the 1823 Pickering two-volume text also held | ch. I, lines 3150-3168 (greatest happiness of all whose interest is in question); ch. IV, lines 5588-5657 (intensity, duration, certainty, propinquity, fecundity, purity, extent); lines 5755-5804 (sum within and across persons); lines 5806-5817 (the process need not be strictly pursued before every judgment) | Inspected: OCR is corrupted in places; used only for the dimension list and summation procedure; Burns and Hart edition not held |
| Sidgwick, Henry | *The Methods of Ethics* | 7th ed., London: Macmillan, 1907; Project Gutenberg text | Book III, lines 10528-10545 (universal impartial benevolence; each person's happiness equally important as an element of the total), 15842-15861 (the point of view of the Universe); Book IV, ch. I §2, lines 16972-17001 (greatest possible surplus; quantitative commensurability); Concluding Chapter, lines 20478-20500 (dualism of practical reason) | Inspected: public-domain text; no critical apparatus |
| Moore, G. E. | *Principia Ethica* | London: Macmillan, 1903, first edition; Project Gutenberg eBook #53430 | §16, lines 1926-1960 (absolute rightness as the greatest balance of intrinsic value over any possible alternative; action plus consequences compared as a whole); preface on the plurality of intrinsic goods | Inspected: public-domain text; only §16-17 read in detail, not the full chapter on ideal goods |
| Hooker, Brad, and Guy Fletcher | "Variable versus Fixed-Rate Rule-Utilitarianism" | *The Philosophical Quarterly* 58(231), April 2008, pp. 344-352, doi:10.1111/j.1467-9213.2007.518.x | Abstract; §I (fixed-rate rule-utilitarianism evaluates the code whose internalization by 90% of people has the greatest expected value; reply to Ridge) | Inspected: author-deposited published PDF; not used in the implemented rule |
| Mokriski, David | "The Eligibility of Rule Utilitarianism" | *Journal of Ethics and Social Philosophy* 17(3), June 2020, pp. 259-284, doi:10.26556/jesp.v17i3.792 | Abstract and opening (eligibility theory of meaning; rule utilitarianism compared with act utilitarianism and Rossian pluralism) | Inspected: PDF and derived text, opening only; not used in the implemented rule |
| Gustafsson, Johan E. | "Utilitarianism without Moral Aggregation" | *Canadian Journal of Philosophy* 51(4), 2021, pp. 256-269, doi:10.1017/can.2021.20 | Abstract; §1 (the Total Principle, the Objection from Moral Aggregation, the Individualist Restriction, the Argument for Best Outcomes) | Inspected: PDF and derived text, abstract and §1; aggregation limitation only |
| Tännsjö, Torbjörn | "Utilitarianism or Prioritarianism?" | *Utilitas* 27(2), June 2015, pp. 240-250 | Abstract; introduction and rationale (hedonistic utilitarianism maximizes the sum total of happiness; prioritarianism weights happiness; separateness-of-persons objection) | Inspected: OA PDF, abstract and opening sections; aggregation context only |
| Otsuka, Michael | "Prioritarianism and the Measure of Utility" | *The Journal of Political Philosophy* 23(1), 2015, pp. 1-22 | Opening (prioritarianism and diminishing marginal moral importance; utility as well-being; cardinal scale and interpersonal comparability) | Inspected: author's submitted PDF, opening; measurement limitation only |
| Tomlin, Patrick | "On Limited Aggregation" | *Philosophy & Public Affairs* 45(3), 2017, pp. 232-260, doi:10.1111/papa.12097 | Introduction, pp. 232-234 (pure aggregation, anti-aggregation, limited aggregation, relevant claims) | Inspected: accepted manuscript, introduction; aggregation limitation only |
| SEP | "Consequentialism" | Stanford Encyclopedia of Philosophy, local snapshot | §1 (act consequentialism maximizes net good over any incompatible act available), §5 (aggregation), §6 (demandingness; Mill's punishment condition) | Inspected: secondary source; orientation, not primary text |

Held but not inspected for this correction: MacAskill, Bykvist, and Ord, *Moral Uncertainty*;
the remaining aggregation and prioritarian articles in the 2026-12-09 batch. Not held: the
Burns and Hart edition of Bentham, critical editions of Mill and Sidgwick, Rawls's *A Theory of
Justice*, Parfit, and the Williams/Smart collection. The separateness-of-persons formulation is
therefore reported through SEP and the held articles, not through Rawls's text. No quotation
above is attributed to an edition that was not inspected.
