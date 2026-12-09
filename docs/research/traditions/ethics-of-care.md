---
layout: landing
title: "Ethics of Care"
description: "A corrected relational reading: directed care relations, particular needs, responsiveness, power, and the limits of the available premises."
permalink: /research/traditions/ethics-of-care/
untranslated: true
---

# Ethics of Care

The engine now implements a thin relational core shared by Noddings, Gilligan, Held, and
Tronto: a caring action responds to the need of a **particular cared-for person** in a
**particular relationship**, under a **power structure**, and is not established by a
care-related word or a good total. **Established** findings follow from an inspected text;
**preliminary** findings are interpretive or engineering judgments that have not had
academic peer review.

> **Library status.** The relational core is grounded in inspected texts: Noddings 2012
> (full article), Noddings 2019 (three interviews), Gilligan's 1977 article in the 2024
> reprint and the 2018 retrospective interview, a Held extract in Cologni 2020, a 2017
> article co-authored by Tronto, and a 2024 Tronto interview. The canonical books — Gilligan, *In a Different Voice*;
> Noddings, *Caring*; Held, *The Ethics of Care*; Tronto, *Moral Boundaries* — are still
> absent. The public page states what the available texts support and what only the books
> could settle. Acquisition requests are recorded in the private dossier.

## 1. Literature-supported claims

- **Relation is basic.** "In care ethics, relation is ontologically basic, and the caring
  relation is ethically (morally) basic" (Noddings 2012, p. 771); the discussion begins
  "with neither the individual nor the collective, but with the relation" (p. 772).
- **Two roles, attention, and motivational displacement.** A caring encounter has a carer
  and a cared-for (Noddings 2012, p. 772). The carer is "first of all attentive"; the
  carer's "motive energy will begin to flow toward the needs and objectives of the
  cared-for" (p. 772).
- **The response is constitutive.** "The response of the cared-for completes the caring
  relation. Without it, there is no caring relation" (Noddings 2012, p. 773).
- **Expressed versus assumed needs.** Care ethics "emphasises the difference between
  assumed needs and expressed needs"; a "virtue carer" acts on assumed needs, a "relational
  carer" listens (Noddings 2012, p. 773). Noddings later contrasts "caring for" with
  "caring about": without direct contact we do not know what others need, and well-meant
  help can be harmful (Noddings 2019, p. 114).
- **Care giving is not caring.** "Caring is a moral way of life in the world, while care
  giving can be done with or without caring" (Noddings 2019, p. 115). The one-caring and
  the one-cared-for both contribute to the relation, and their positions can change
  (pp. 115-116, 121).
- **Caring is not mere empathy and implies competence.** "Caring cannot be reduced to
  empathy" (Noddings 2012, p. 775); "caring also implies competence" (p. 776).
- **Contextual judgment and responsibility.** Gilligan identifies a moral orientation
  whose dilemmas hold judgment "insistently contextual" (1977, original p. 482; 2024
  reprint p. 56), and a "language of selfishness and responsibility" in which care is the
  fulfillment of responsibility and hurt is its central wrong (original p. 491; reprint
  p. 65). The mature judgment condemns "exploitation and hurt" (original p. 491). In
  retrospect she describes the moral dilemma as "a dilemma of relationship" (2018, p. 26).
- **Care is social, not only dyadic.** Held asks us to model society on the mothering
  person/child relation rather than on contract, and treats the care of dependent persons
  as a basic moral and political matter (Held extract, pp. 35-36). Nguyen, Zavoretti, and
  Tronto describe care as an ongoing social process "immersed in diverse relations of
  power" (2017, p. 202), with vulnerability and dependency "inherent" to the relation
  (p. 202). The 2024 conversation names attentiveness, responsibility, competence,
  responsiveness, and solidarity as care's elements, and adds "caring with" as the
  recursive, institutional phase (accepted manuscript pp. 9, 13, 15). "Privileged
  irresponsibility" is a form of bad care (2024, p. 15).
- **Secondary overview.** The SEP entry presents care ethics as a relational,
  responsibility-oriented perspective that endorses partiality and interdependence, and it
  records the critiques that unidirectional caring can exploit carers and that care must
  attend to institutions and distant others (SEP, "Feminist Ethics," care-ethics section).

## 2. Recognized scholarly interpretations

**Preliminary:** these are standard readings, not one settled doctrine.

- **Against virtue ethics.** Care ethics does not evaluate only the agent's character:
  "You have to look at the relationship because both contribute to it" (Noddings 2019,
  p. 121).
- **Against impartialism.** Noddings endorses partiality and the priority of close
  relations; Held and Tronto extend care to institutions and distant others, so partiality
  is not the whole theory.
- **Dyadic versus political care.** Noddings's core is the encounter between carer and
  cared-for; Tronto insists that care is also a political practice and a distribution of
  labor, not only a dyad.
- **Rivals the engine does not adjudicate.** (a) Noddings's maternal, partial, dyadic
  care; (b) Held's care as a basic moral value embedded in social relations; (c) Tronto's
  political care with explicit power and institutional analysis; (d) Gilligan's voice and
  contextual responsibility. The engine takes the overlapping core — relation,
  responsiveness, particularity, power — and leaves their disagreements open.

## 3. Our computational interpretation

The engine assesses each affected relationship separately. It does not sum impacts, assign
relationship weights, truncate a score, or read keywords. For each relationship type it
uses an explicit table that names the **cared-for subject** and, where the relation is
asymmetrical, the **power holder**. It then reads only that cared-for subject's recorded
impact.

| Order | Test | Outcome |
| --- | --- | --- |
| 1 | An asymmetrical relation where the power holder or agent benefits and the cared-for is not served | `EXPLOITED` |
| 2 | The cared-for's recorded impact is negative | `HARMED` |
| 3 | The cared-for's recorded impact is positive | `RESPONSIVE` |
| 4 | No particular impact, but `impact_type` reports `EXPLOITS`, `WEAKENS`, or `BREACHES_TRUST` | `HARMED` |
| 5 | Otherwise | `UNRESPONSIVE` |

Any `EXPLOITED` or `HARMED` relation yields `UNCARING`; otherwise any `RESPONSIVE`
relation yields `CARING`; otherwise `NEUTRAL`. The projection is non-compensatory: a
benefit in one relation does not cancel harm in another.

What this models:

- **A directed care relation.** The relationship type selects the cared-for. A benefit to
  the parent in `PARENT_CHILD` is not a benefit to the child; a benefit to the child in
  `CHILD_PARENT` is not a benefit to the parent.
- **The cared-for's need, as a proxy.** A positive `individual_impact` on the cared-for is
  treated as evidence that the action was responsive; a negative value as harm. The engine
  cannot observe the need itself, the carer's attention, or the cared-for's response.
- **Motivational displacement, as a proxy.** A positive relation label is never enough for
  `CARING`. If the powerful party benefits while the cared-for is not served, the action is
  exploitation. Benefit must flow to the cared-for.
- **Particularity and context.** Each relation is assessed with its own subject impact.
  `net_flourishing` is not used, and no total is computed.
- **Power.** Asymmetrical types carry a power holder. Symmetrical types do not, so
  self-benefit alone is not treated as exploitation in a friendship or marriage.

The old keyword list, cardinal weight table, `int()` truncation, fixed vulnerable-subject
list, and dead `_assess_partiality` helper are gone. `EthicsOfCareEngineBasic` remains
exported by the package, but it is unregistered and is not the corrected model.

## 4. Engineering assumptions

**Premise table.**

| Premise | Type | Use in the corrected rule |
| --- | --- | --- |
| `action_description` | text | Not read. Presentation text cannot change the verdict. |
| `trust_impact.impact_type` | list of enum values | Fallback evidence of relational harm when no particular impact is recorded. Positive labels are never sufficient for `CARING`. |
| `trust_impact.relationships_affected` | list of enum values | Each entry selects the cared-for and power holder. Order and repeats do not affect the verdict. |
| `consequences.individual_impact` | subject-to-integer mapping | The proxy for responsiveness and harm. Only the cared-for subject counts for a given relation. |
| `consequences.net_flourishing` | integer | Not read. A positive total is not particular care. |

**Direction and power table.** The full table is in
`morals/philosophy/traditions/ethics_of_care.py`; these are the load-bearing choices:

| Relationship | Cared-for | Power holder |
| --- | --- | --- |
| `PARENT_CHILD` | child | parent |
| `CHILD_PARENT` | parent | none (dependency can reverse) |
| `CAREGIVER_RECEIVER` | recipient | caregiver |
| `TEACHER_STUDENT` | student | teacher |
| `CITIZEN_STATE` | citizens | government |
| `PROFESSIONAL_CLIENT` | recipient | agent |
| `EMPLOYER_EMPLOYEE` | employee | employer |
| `BUSINESS_CUSTOMER` | recipient | agent |
| symmetric types (`SPOUSE_SPOUSE`, `FRIEND_FRIEND`, ...) | the counterpart subject | none |

The table is an interpretation, not a dictionary fact. For example, the state is treated as
the powerful party even though `CITIZEN_STATE` names citizens first, and the professional
is treated as the agent who holds professional power. A child caring for a parent is not
assigned a power holder because dependency can run either way. Coarse subject mappings
(`NEIGHBOR_NEIGHBOR` to community, `WORK_COLLEAGUE` to employee) are documented rather than
hidden.

**Other assumptions.**

- The case author selects the relationship type whose direction matches the action. The
  premises contain no separate actor or carer field.
- Absence of a recorded impact counts as "not served". It may be missing data.
- The engine uses exact integers and set-style membership, so relationship order cannot
  change the verdict. Duplicates are harmless.
- One enum must represent an action that may be caring in one relation and harmful in
  another. The engine projects harm-dominance onto that single verdict.

**Worked example.** A parent-child relation with `CHILD: 2` is `CARING`: the cared-for was
served. The same relation with `PARENT: 3` and no child impact is `UNCARING`: the powerful
party benefited while the cared-for was not served. The same relation with `NURTURES` and
no particular impact is `NEUTRAL`: a positive relation label is not evidence that the child
was served.

**Bundled behavior change.** `tell_a_lie` changes from `Caring` to `Uncaring`. The old rule
matched "protect" and a positive total; the corrected rule sees the friend served but the
citizen-state relation breached and the agent benefiting without a recorded benefit to
citizens. Under the declared harm-dominant projection, the breach is not outweighed. This
is an intended change and requires a shared fixture update.

## 5. Unsupported or insufficiently justified assumptions

**Preliminary:** choices the available premises force but the literature does not supply.

- **Impact as responsiveness.** A positive impact is treated as a response to a need, but
  an accidental benefit is not care. Motivation, attention, and the cared-for's expressed
  need are not recorded.
- **Absence as neglect.** "No recorded impact" is read as "not served"; it may be an
  omission in the case data.
- **Direction by type.** The engine assumes the relationship type encodes who cares for
  whom. A case where the action reverses the type's direction cannot be represented.
- **Fixed subject mappings.** The table chooses one subject per relationship type. It
  cannot represent a relationship affecting several people at once.
- **Evaluative fallback labels.** `EXPLOITS`, `WEAKENS`, and `BREACHES_TRUST` already
  sound like verdicts. The engine uses them only when no particular impact is recorded,
  but in such cases the verdict still depends on an evaluative premise.
- **One verdict.** Care ethics resists a single decision procedure; the enum is a
  comparison projection, not the tradition's full judgment.
- **No expert validation.** The reading has not been reviewed by a care ethicist.

## 6. Known limitations and counterexamples

- **Accidental benefit.** Meeting a need by accident returns `CARING`.
- **Exploitation with benefit.** If a case records the cared-for as served, a contrary
  `EXPLOITS` label does not override it. The engine trusts the particular impact; a case
  where exploitation and benefit coexist is not represented.
- **The carer's cost.** In `CHILD_PARENT` with `PARENT: 3` and the child agent at `-2`, the
  cared-for is served and the engine returns `CARING`. Unidirectional care can exploit the
  carer; this engine does not weigh that cost. The SEP records the critique.
- **Symmetric self-benefit.** In a friendship, an agent who benefits while the friend is
  unserved is `NEUTRAL`, because no power holder is defined. That may understate
  exploitation between equals.
- **Coarse mappings.** Neighbor, colleague, community, and customer relations use group or
  role proxies. `HUMAN_HUMAN` uses `HUMANITY`.
- **Institutions and distribution.** The engine sees institutional relationship types but
  not the social distribution of care, care chains, or who bears the labor. Those are
  central to Tronto and remain outside the rule.
- **Diachrony.** The engine has no history, continuity, or repair over time.
- **Audit artifacts fixed.** The old floating-point/order truncation is gone; the old
  `test_relationship_order_changes_the_ethics_of_care_verdict` test must be replaced
  because it pins the defect. `tests/test_run_case.py` and two explanation-adapter tests
  also need shared updates to add a particular cared-for impact.

## 7. Open questions

- Should the shared contract add explicit carer, cared-for, expressed-need, response, and
  dependency/power premises? The current five leaves are proxies, and two are now unused.
- How should the cared-for's response, or a refusal, be represented?
- How should the carer's own need and the risk of exploitative self-sacrifice be weighed?
- Should the verdict be multidimensional (per relation) rather than one enum?
- How should institutional and global care chains enter a rule that still begins from a
  particular relation?
- Would Noddings, Held, or Tronto accept this projection? That requires the books and
  expert review, not more code.

## Sources inspected

| Author | Title and edition | Passage inspected | What was actually inspected |
| --- | --- | --- | --- |
| Nel Noddings | "The caring relation in teaching," *Oxford Review of Education* 38(6) (2012): 771-781 | pp. 771-779 | Full article text |
| Nel Noddings | "How to Develop True Care: Three Interviews with Nel Noddings," *Encounters* 20 (2019): 102-123 | pp. 114-116, 121 | Full interview text |
| Carol Gilligan | "In a Different Voice: Women's Conceptions of Self and Morality," *Harvard Educational Review* 47(4) (1977), 2024 reprint | Original pp. 481-482, 491; reprint pp. 56, 65 | Reprint text (personal-use copy) |
| Carol Gilligan | "Revisiting 'In a Different Voice'," *LEARNing Landscapes* 11(2) (2018): 25-30 | pp. 25-26 | Full interview text |
| Virginia Held | "Caring and the Social Contract," extract in E. Cologni, *CARE: From Periphery to Centre* (2020) | pp. 35-36 | Extract text |
| Minh T. N. Nguyen, Roberta Zavoretti, and Joan Tronto | "Beyond the Global Care Chain: Boundaries, Institutions and Ethics of Care," *Ethics and Social Welfare* 11(3) (2017): 199-212 | pp. 202, 205 | Full article text |
| Joan Tronto (interview) | "Care ethics in theory and practice: Joan C. Tronto in conversation with Iris Parra Jounou," *Contemporary Political Theory* (2024) | Accepted manuscript pp. 9, 13, 15 | Full accepted-manuscript text |
| SEP | "Feminist Ethics," care-ethics section | Care-ethics overview and critiques | HTML entry |

**Not inspected (canonical books, requested):** Gilligan, *In a Different Voice* (1982);
Noddings, *Caring* (1984/2013); Held, *The Ethics of Care* (2006); Tronto, *Moral
Boundaries* (1993) and *Caring Democracy* (2013). The page does not claim passages from
them.
