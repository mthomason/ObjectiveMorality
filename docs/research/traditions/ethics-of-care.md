---
layout: landing
title: "Ethics of Care"
description: "A corrected relational reading: directed care relations, particular needs, responsiveness, power, and the difference between unknown information and established non-service."
permalink: /research/traditions/ethics-of-care/
untranslated: true
---

# Ethics of Care

The engine implements a thin relational core shared by Noddings, Gilligan, Held, and
Tronto: a caring action responds to the need of a **particular cared-for person** in a
**particular relationship**, under a **power structure**, and is not established by a
care-related word or a good total. The second pass adds one evidential correction: an
absent impact entry is **unknown**, not a recorded zero, and neither an absent entry nor a
benefit to the powerful party is by itself a finding of exploitation. **Established**
findings follow from an inspected text; **preliminary** findings are interpretive or
engineering judgments that have not had academic peer review.

> **Library status.** The relational core is grounded in inspected texts: Noddings 2012
> (full article), Noddings 2019 (three interviews), Gilligan's 1977 article in the 2024
> reprint and the 2018 retrospective interview, a Held extract in Cologni 2020, a 2017
> article co-authored by Tronto, and a 2024 Tronto interview. The canonical books — Gilligan,
> *In a Different Voice*; Noddings, *Caring*; Held, *The Ethics of Care*; Tronto, *Moral
> Boundaries* — are still absent. The public page states what the available texts support and
> what only the books could settle. Acquisition requests are recorded in the private dossier;
> the canonical Care books remain essential requests E12-E15.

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
  help can be harmful (Noddings 2019, p. 114). Her earthquake example makes the point:
  clothing and food were supplied when "what the people desperately needed was building
  supplies" because no one asked.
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
  as a basic moral and political matter; the mothering relation "seemed best thought of as
  outside" the social contract, and Hobbes's contracting parties "first had to be children.
  They had to be cared for and fed" (Held extract, pp. 35-36). Nguyen, Zavoretti, and
  Tronto describe care as an ongoing social process "immersed in diverse relations of
  power" (2017, p. 202), with vulnerability and dependency "inherent" to the relation
  (p. 202); local care ideals are "rife with inequality and conflict" and a "traditional"
  cycle of care can be "built on the power of knowledge" (p. 205). The 2024 conversation
  names attentiveness, responsibility, competence, responsiveness, and solidarity as
  care's elements (accepted manuscript p. 9), adds "caring with" as the recursive,
  institutional phase (p. 13), and calls "privileged irresponsibility" a kind of bad care
  (p. 15).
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

The engine assesses each affected relationship separately. It does not sum impacts, read the
action description, or substitute a net total. For each
relationship type it uses an explicit table that names the **cared-for subject**, the
**carer** (the party the type casts as responsible for responding), and, where the relation
is asymmetrical, the **power holder**. It then reads only that cared-for subject's recorded
impact.

### Evidence states

The central correction is a five-state reading of the recorded impact. Silence is not a
zero.

| Recorded for a subject | Evidence state | What it establishes |
| --- | --- | --- |
| No entry in `individual_impact` | `UNKNOWN` | The case does not say. No conclusion about service or harm. |
| Entry equal to `0` | `ESTABLISHED_NONE` | An exact finding that the subject was neither helped nor harmed. |
| Entry greater than `0` | `ESTABLISHED_BENEFIT` | A proxy for responsiveness. |
| Entry less than `0` | `ESTABLISHED_HARM` | Harm. |
| The question does not arise | `NOT_APPLICABLE` | For example, a symmetrical relation names no power holder. |

An unknown entry is not evidence that the cared-for was not served. A recorded zero is
established non-service, but it is still not evidence that the action exploited the
cared-for.

### Per-relation assessment

For each affected relationship, let `cared_for_evidence` be the state above for that
relation's cared-for subject.

| Order | Test | Outcome |
| --- | --- | --- |
| 1 | An explicit `EXPLOITS` label, and the cared-for is not established as benefited | `EXPLOITED` |
| 2 | In an asymmetrical relation, established harm to the cared-for and established benefit to the carer or power holder | `EXPLOITED` |
| 3 | Established harm to the cared-for | `HARMED` |
| 4 | Established benefit to the cared-for | `RESPONSIVE` |
| 5 | No positive or negative cared-for impact, and `impact_type` reports `WEAKENS` or `BREACHES_TRUST` | `HARMED` |
| 6 | Established zero for the cared-for | `UNRESPONSIVE` |
| 7 | Unknown cared-for impact | `UNKNOWN` |

Positive particular evidence outranks a relation-level label: a served cared-for is
`RESPONSIVE` even if the same relation is labelled `EXPLOITS`, `WEAKENS`, or
`BREACHES_TRUST`. The engine treats concrete service as better evidence than a label that
already sounds like a verdict.

Any `EXPLOITED` or `HARMED` relation yields `UNCARING`; otherwise any `RESPONSIVE`
relation yields `CARING`; otherwise `NEUTRAL`. The projection is non-compensatory: a
benefit in one relation does not cancel harm in another. `UNKNOWN` and `UNRESPONSIVE` both
project to `NEUTRAL` because the shared verdict enum has no unknown member. In this engine
`NEUTRAL` means that the supplied premises do not establish care or harm; it is not a claim
that the action is morally indifferent.

### What the correction changes

- **Power benefit alone is not exploitation.** A parent, employer, state, teacher, or
  professional may benefit from an action without the cared-for being exploited. The engine
  no longer converts that benefit into `UNCARING` by itself.
- **Absence is not non-service.** An action that does not record a child's impact leaves
  the child's service `UNKNOWN`. It may be missing data, an oversight, or an effect the
  case author did not measure.
- **A recorded zero is non-service, not exploitation.** The case says the cared-for was
  neither helped nor harmed. That is `UNRESPONSIVE`, not `EXPLOITED`.
- **Exploitation has two evidential routes.** It is established by an explicit
  `EXPLOITS` label, or, in an asymmetrical relation, by established harm to the cared-for
  together with established benefit to the carer or power holder. The second route is a
  structural inference: the responsible or stronger party gains while the dependent party
  is harmed.
- **Responsibility is named.** Each asymmetrical relation now names the carer as well as
  the power holder. A child caring for a parent bears responsibility for the parent even
  though the engine declines to say who holds power (see the table below).

### Direction, responsibility, and power table

| Relationship | Cared-for | Carer (responsible party) | Power holder |
| --- | --- | --- | --- |
| `PARENT_CHILD` | child | parent | parent |
| `CHILD_PARENT` | parent | child | none (dependency can reverse) |
| `SPOUSE_SPOUSE` | spouse | none (mutual) | none |
| `SIBLING_SIBLING` | family member | none (mutual) | none |
| `FAMILY_MEMBER` | family member | none (mutual) | none |
| `FRIEND_FRIEND` | friend | none (mutual) | none |
| `ROMANTIC_PARTNERS` | spouse | none (mutual) | none |
| `CAREGIVER_RECEIVER` | recipient | caregiver | caregiver |
| `TEACHER_STUDENT` | student | teacher | teacher |
| `NEIGHBOR_NEIGHBOR` | community (proxy) | none | none |
| `COMMUNITY_MEMBER` | community | none | none |
| `WORK_COLLEAGUE` | employee (proxy) | none | none |
| `CITIZEN_STATE` | citizens | government | government |
| `PROFESSIONAL_CLIENT` | recipient | agent | agent |
| `STRANGER_STRANGER` | stranger | none | none |
| `HUMAN_HUMAN` | humanity | none | none |
| `EMPLOYER_EMPLOYEE` | employee | employer | employer |
| `BUSINESS_CUSTOMER` | recipient | agent | agent |

The table is an interpretation, not a dictionary fact. For example, the state is treated as
the carer and powerful party even though `CITIZEN_STATE` names citizens first, and the
professional is treated as the agent who holds professional power. A child caring for a
parent is assigned responsibility but not power because dependency can run either way.
Coarse subject mappings (`NEIGHBOR_NEIGHBOR` to community, `WORK_COLLEAGUE` to employee)
are documented rather than hidden.

### Worked examples

| Case | Premises | Verdict | Reason |
| --- | --- | --- | --- |
| Parent feeds the child | `PARENT_CHILD`, `{CHILD: 2}` | `CARING` | The cared-for is established as served. |
| Parent benefits, child's impact unknown | `PARENT_CHILD`, `{PARENT: 3}` | `NEUTRAL` | The child's service is unknown; power benefit alone is not exploitation. |
| Parent benefits, child recorded at zero | `PARENT_CHILD`, `{PARENT: 3, CHILD: 0}` | `NEUTRAL` | Established non-service, but no established harm. |
| Parent benefits, child harmed | `PARENT_CHILD`, `{PARENT: 3, CHILD: -2}` | `UNCARING` | Established harm with established carer benefit. |
| Nurturing label, no impact | `PARENT_CHILD`, `NURTURES`, `{}` | `NEUTRAL` | A positive relation label is not evidence of service. |
| Breach label, no impact | `PARENT_CHILD`, `BREACHES_TRUST`, `{}` | `UNCARING` | Explicit relational harm, not an inference from silence. |
| Agent benefits in a friendship | `FRIEND_FRIEND`, `{AGENT: 3}` | `NEUTRAL` | Symmetrical relation, no type-level power test. |
| Explicit exploitation in a friendship | `FRIEND_FRIEND`, `EXPLOITS`, `{}` | `UNCARING` | The label is an explicit relation-level finding. |

**Bundled behavior.** `tell_a_lie` remains `Uncaring`. The friend is served, but the
citizen-state relation carries an explicit `BREACHES_TRUST` label, which is relational harm
and is not outweighed under the declared harm-dominant projection. The agent's benefit and
the absence of a `CITIZENS` entry are not used as exploitation evidence. `mass_surveillance`
and `suicide` are unchanged: each records established harm to the cared-for and an explicit
`EXPLOITS` label.

## 4. Engineering assumptions

**Premise table.**

| Premise | Type | Use in the corrected rule |
| --- | --- | --- |
| `action_description` | text | Not read. Presentation text cannot change the verdict. |
| `trust_impact.impact_type` | list of enum values | `EXPLOITS` is explicit exploitation evidence. `WEAKENS` and `BREACHES_TRUST` are fallback relational-harm evidence when the cared-for has no positive or negative particular impact. Positive labels are never sufficient for `CARING`. |
| `trust_impact.relationships_affected` | list of enum values | Each entry selects the cared-for, carer, and power holder. Order and repeats do not affect the verdict. |
| `consequences.individual_impact` | subject-to-integer mapping | The per-subject evidence. An absent key is unknown; zero is established non-service; positive and negative values are established benefit and harm. |
| `consequences.net_flourishing` | integer | Not read. A positive total is not particular care. |

**Other assumptions.**

- The case author selects the relationship type whose direction matches the action. The
  premises contain no separate actor, carer, need, or response field.
- The mapping's integer values are proxies. A positive value is treated as responsiveness
  even though attention, motive, and the cared-for's acceptance are not recorded.
- An exact zero is the only way the premises can say "established none" for a subject.
  Absence of a key is always read as unknown.
- The flat `impact_type` list cannot be tied to a particular relationship. The engine
  applies harmful labels as relation-level fallback evidence, not as a claim about which
  relationship they describe.
- The engine uses exact integers and set-style membership, so relationship order cannot
  change the verdict. Duplicates are harmless.
- One enum must represent an action that may be caring in one relation and harmful in
  another. The engine projects harm-dominance onto that single verdict.

## 5. Unsupported or insufficiently justified assumptions

**Preliminary:** choices the available premises force but the literature does not supply.

- **Impact as responsiveness.** A positive impact is treated as a response to a need, but
  an accidental benefit is not care. Motivation, attention, and the cared-for's expressed
  need are not recorded.
- **No explicit need, response, or dependency premise.** The current shared contract has
  no leaf for the cared-for's expressed need, the cared-for's response, the carer's
  responsibility, or the dependency relation. The direction table is a type-level proxy.
  This is the largest remaining modelling gap.
- **Unknown cannot be expressed per subject.** The mapping can omit a subject or record a
  zero, but it cannot record "inapplicable" for one person inside an otherwise exact
  mapping. An inapplicable assessment of the whole mapping makes the case undetermined
  through the shared readiness check; the engine never sees it.
- **Direction by type.** The engine assumes the relationship type encodes who cares for
  whom. A case where the action reverses the type's direction cannot be represented.
- **Power and responsibility by type.** The table assigns power and responsibility to a
  role, not to the particular persons in the case. A powerful dependent, an irresponsible
  carer, or a relation that changes over time cannot be represented.
- **Fixed subject mappings.** The table chooses one subject per relationship type. It
  cannot represent a relationship affecting several people at once, and the group proxies
  are coarse.
- **Evaluative labels.** `EXPLOITS`, `WEAKENS`, and `BREACHES_TRUST` already sound like
  verdicts. `EXPLOITS` is used as an explicit premise, and the other two as fallback
  evidence; a case whose labels are wrong will be judged wrongly.
- **One verdict.** Care ethics resists a single decision procedure; the enum is a
  comparison projection, not the tradition's full judgment.
- **No expert validation.** The reading has not been reviewed by a care ethicist.

## 6. Known limitations and counterexamples

- **Accidental benefit.** Meeting a need by accident returns `CARING`.
- **Exploitation with a recorded benefit.** If the cared-for is recorded as served, a
  contrary `EXPLOITS` label does not override it. The engine trusts the particular impact;
  a case where exploitation and benefit coexist is not represented.
- **Exploitation without a recorded benefit.** Harm to the cared-for plus benefit to the
  carer is read as exploitation. Harm without a recorded carer benefit is read as harm.
  Both are `UNCARING`, but the engine cannot distinguish an exploitative arrangement from
  an unrelated harm when the benefit entry is missing.
- **Unknown projects to neutral.** An all-unknown case returns `NEUTRAL`. That is a
  limitation of the shared three-member verdict, not a moral judgment that nothing matters.
- **The carer's cost.** In `CHILD_PARENT` with `PARENT: 3` and the child agent at `-2`, the
  cared-for is served and the engine returns `CARING`. Unidirectional care can exploit the
  carer; this engine does not weigh that cost. The SEP records the critique.
- **Symmetric exploitation.** In a friendship, an agent who benefits while the friend is
  unserved is `NEUTRAL` unless the case supplies an explicit `EXPLOITS` label. The table
  names no power holder between equals, so the structural inference is unavailable.
- **No response or reception.** Noddings makes the cared-for's response constitutive. The
  engine records an impact, not acceptance, refusal, or silence.
- **No competence, attention, or dialogue.** These are central to Noddings 2012 and 2019;
  the premises do not record them.
- **Coarse mappings.** Neighbor, colleague, community, and customer relations use group or
  role proxies. `HUMAN_HUMAN` uses `HUMANITY`.
- **Institutions and distribution.** The engine sees institutional relationship types but
  not the social distribution of care, care chains, or who bears the labor. Those are
  central to Tronto and remain outside the rule.
- **Diachrony.** The engine has no history, continuity, or repair over time.
- **Flat label lists.** A harmful label in `impact_type` is applied to every relationship
  that lacks positive or negative particular evidence, because the shared premise does not
  pair labels with relationships.

## 7. Open questions

- **Should the shared contract add explicit relational premises?** The recommended
  revision replaces the two unused leaves with per-relation facts: carer identity,
  cared-for identity, the cared-for's expressed need, the cared-for's response,
  dependency, responsibility, power, and the particular impact. A structured per-relation
  record is a better fit than parallel flat lists, because the engine assesses several
  relations in one case. This is shared contract work for the coordinator, not an engine
  edit.
- How should the cared-for's response, refusal, or inability to respond be represented?
- How should the carer's own need and cost, and the risk of exploitative self-sacrifice,
  be weighed?
- Should the verdict be multidimensional (per relation) rather than one enum?
- How should institutional and global care chains enter a rule that still begins from a
  particular relation?
- What does "cared-for" mean for groups such as `CITIZENS`, `COMMUNITY`, and `HUMANITY`?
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
