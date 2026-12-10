---
layout: landing
title: "Capabilities (Nussbaum)"
description: "An audit of the Capabilities engine: Nussbaum's ten central capabilities and threshold, Sen's comparative capability-set change, non-compensation, and the choice between capability and functioning."
permalink: /research/traditions/capabilities/
untranslated: true
---

# Capabilities (Nussbaum)

The Capabilities engine returns `MEETS_THRESHOLD`, `FALLS_SHORT`, `PARTIALLY_MEETS`,
`INCOMPARABLE`, `NOT_APPLICABLE`, or `UNDETERMINED`. It implements a threshold-first
reading of Nussbaum's capability approach, with Sen's comparative capability-set
change as a secondary field. The evaluand is a policy-like intervention on a
specified population, not a token act. That is an extension: both authors treat the
capability approach as a framework for lives, policies, and institutions, not for
isolated actions. **Defensible with limitations.**

## 1. Literature-supported claims

Nussbaum lists ten central human capabilities: life; bodily health; bodily
integrity; senses, imagination, and thought; emotions; practical reason;
affiliation; other species; play; and control over one's environment, both
political and material (Nussbaum 1997, pp. 287-288; Nussbaum 2007, appendix,
pp. 23-24). The list is "a list of political goals that should be useful as a
benchmark for aspiration and comparison" (Nussbaum 1997, p. 291), not a complete
theory of justice. Nussbaum calls it "open-ended and humble; it can always be
contested and remade" (pp. 286-287). **Established** (text).

The central capabilities are separate and indispensable: "The list is,
emphatically, a list of separate and indispensible components. We cannot satisfy
the need for one of them by giving a larger amount of another" (Nussbaum 1997,
p. 288). The individual importance of each component "limits the trade-offs that
it will be reasonable to make, and thus limits the applicability of quantitative
cost-benefit analysis" (p. 288). **Established** (text).

Capability, not functioning, is the political goal: "Citizens must be left free
to determine their course after they have the capabilities. The person with plenty
of food may always choose to fast, but there is a great difference between fasting
and starving" (Nussbaum 1997, p. 289). Nussbaum distinguishes basic, internal, and
combined capabilities, and says "the aim of public policy is the production of
combined capabilities" (p. 290). **Established** (text).

The approach is linked to "an account of the proper goal of government, to bring
all citizens up to a certain basic minimum level of capability" (Nussbaum 1997,
p. 279). Nussbaum does not supply a precise metric for each threshold; the engine
therefore reads a supplied per-capability status rather than computing one.
**Established** (text; the metric gap is a source limitation).

Sen introduces "basic capabilities": "a person being able to do certain basic
things," including moving about, meeting nutritional requirements, being clothed
and sheltered, and participating in social life (Sen 1980, pp. 218-219). He
argues that primary goods suffer a "fetishist handicap" because they concern
goods rather than "what these good things do to human beings," while utility uses
a metric focused on mental reaction rather than capability (p. 218).
**Established** (text).

Conversion factors explain why equal resources need not produce equal
capabilities: "there is evidence that the conversion of goods to capabilities
varies from person to person substantially, and the equality of the former may
still be far from the equality of the latter" (Sen 1980, p. 219). Robeyns
classifies personal, social, and environmental conversion factors (Robeyns 2017,
pp. 43-44). **Established** (text for Sen's variation; the three-way
classification is Robeyns' and the SEP's).

Sen treats the capability space as comparative and permits incomplete rankings;
indexing capability bundles is "a serious one," and any application is
"culture-dependent, especially in the weighting of different capabilities" (Sen
1980, p. 219). Basic capability equality is "a partial guide to the part of moral
goodness that is associated with the idea of equality" (p. 220). **Established**
(text).

## 2. Recognized scholarly interpretations

**Threshold versus comparative readings.** Nussbaum's version is threshold-first:
each central capability must be protected up to a minimum level, and the list is
a benchmark for political justice (Nussbaum 1997, pp. 279, 291; Nussbaum 2003,
section II). Sen's version is comparative and refuses a canonical list; the
selection and weighting of relevant capabilities are left to public reasoning and
democratic deliberation (Robeyns 2017, pp. 172-173; SEP, "The Capability
Approach," sections 3.2-3.3). The engine follows Nussbaum for the verdict and
keeps Sen's comparison as a secondary field. **Preliminary.**

**The list debate.** Nussbaum argues that a definite, revisable list is necessary
for a partial account of social justice and a set of basic entitlements (Nussbaum
2003, section II). Sen is critical of a canonical list and treats selection as a
matter for public reasoning (Robeyns 2017, pp. 172-173). The engine fixes ten
capabilities in code as an engineering choice; it does not claim the list is
universally justified. **Preliminary.**

**Aggregation and incommensurability.** Nussbaum treats the central capabilities
as separate and incommensurable; weighting them into one index would obscure
threshold failures (Nussbaum 1997, p. 288; SEP, "The Capability Approach," section
3.3). Robeyns notes that weighting is not required for every capability
application, and that dominance or incomplete rankings are alternatives to a
one-dimensional index (Robeyns 2017, pp. 69, 205-208). The engine does not
aggregate. **Preliminary.**

**Functionings versus capabilities.** Robeyns defines capabilities as "a person's
real freedoms or opportunities to achieve functionings," distinguishing "the
realized and the effectively possible" (Robeyns 2017, pp. 38-39). The SEP calls
functionings "doings and beings" and capabilities the "real, or substantive,
opportunity" to achieve them (SEP, "The Capability Approach," section 2.1). The
engine reads a capability status, not an observed functioning. **Preliminary.**

**Capabilities and human rights.** Nussbaum says the capability approach "is a
species of a human rights approach" and that "to secure a right to citizens in
these areas is to put them in a position of capability to function in that area"
(Nussbaum 2007, p. 21; Nussbaum 2003, sections II-III; Nussbaum 1997, pp.
292-294). The rights engine is a separate structural analysis; this page does not
reduce rights to capabilities. **Preliminary.**

## 3. Our computational interpretation

The engine reads five premises. It does not read the action text, a case label, or
a pre-labelled verdict.

| Premise | Type | Role |
| --- | --- | --- |
| `capabilities.persons_affected` | integer | The size of the affected population. Zero means the capability assessment does not arise. |
| `capabilities.capability_status` | mapping from `CentralCapability` to `CapabilityStatus` | The per-capability worst-off map: for each of the ten central capabilities, the status of the worst-off affected person **on that capability**. This is the multidimensional core: `AT_OR_ABOVE_THRESHOLD`, `BELOW_THRESHOLD`, `THREATENED`, or `NOT_ASSESSED`. |
| `capabilities.choice_preserved` | boolean | Whether each affected person remains free to choose whether to realize the functioning. |
| `capabilities.choice_restriction_justified` | boolean | Whether a restriction of choice is justified by protecting a central capability or preventing serious harm. |
| `capabilities.comparison_status` | enum `CapabilitySetChange` | Sen's secondary field: `EXPANDED`, `CONTRACTED`, `UNCHANGED`, `INCOMPARABLE`, or `NOT_COMPARED`. |

The status map is not a scalar. Each capability is judged on its own, and the
engine never sums across capabilities or persons. The case author reports a
per-capability worst-off judgment, not an average and not one person's whole
profile: different capabilities may have different worst-off persons.

The verdicts are a tradition-specific vocabulary, projected onto the shared
comparison scale for cross-tradition display only.

| Verdict | Core | What the implemented rule concluded |
| --- | --- | --- |
| `MEETS_THRESHOLD` | GOOD | Every affected person is at or above the threshold; no central capability is threatened; choice is preserved; the comparative field is not a contraction or an incomparable comparison. |
| `FALLS_SHORT` | BAD | At least one affected person is below threshold on a central capability, or a functioning is imposed without justification. |
| `PARTIALLY_MEETS` | NEUTRAL | The threshold is met, but a central capability is threatened, a justified functioning is imposed, or the capability set contracts. |
| `INCOMPARABLE` | NEUTRAL | The threshold is met, but the comparative capability sets cannot be ranked. Incomparability is an epistemic limit, not partial compliance. |
| `NOT_APPLICABLE` | NEUTRAL | No population is affected. |
| `UNDETERMINED` | NEUTRAL | The per-capability status is incomplete or marked `NOT_ASSESSED`. |

The rule is a sequence, not a score:

1. If `persons_affected` is zero, return `NOT_APPLICABLE`.
2. If any of the ten capability statuses is missing or `NOT_ASSESSED`, return `UNDETERMINED`.
3. If any status is `BELOW_THRESHOLD`, return `FALLS_SHORT`. A gain on another capability does not cancel it.
4. If choice is not preserved and the restriction is not justified, return `FALLS_SHORT`.
5. If any status is `THREATENED`, return `PARTIALLY_MEETS`.
6. If choice is not preserved but the restriction is justified, return `PARTIALLY_MEETS`.
7. If the comparison is `CONTRACTED`, return `PARTIALLY_MEETS`.
8. If the comparison is `INCOMPARABLE`, return `INCOMPARABLE`.
9. Otherwise return `MEETS_THRESHOLD`.

An established threshold failure on a supplied capability is decisive even when
other capabilities are unassessed: the engine reports it as a partial-basis
judgment rather than withholding the verdict. The same holds for an unjustified
choice restriction and for zero affected persons. A threatened capability or a
justified restriction is not decisive on a partial basis, because a later
threshold failure could outrank it.

### Worked example: the free bus pass

A city gives every resident a free bus pass. An able-bodied resident gains
mobility. A wheelchair user cannot use the buses because stops and vehicles are
inaccessible. The same resource produces different real capabilities because the
conversion obstacle is environmental (Sen 1980, p. 219; Robeyns 2017, pp. 43-44).

| Premise | Able-bodied resident | Wheelchair user |
| --- | --- | --- |
| `persons_affected` | 2 | 2 |
| `capability_status[CONTROL_OVER_ONES_ENVIRONMENT]` | `AT_OR_ABOVE_THRESHOLD` | `BELOW_THRESHOLD` |
| other statuses | `AT_OR_ABOVE_THRESHOLD` | `AT_OR_ABOVE_THRESHOLD` |
| `choice_preserved` | true | true |
| `choice_restriction_justified` | false | false |
| `comparison_status` | `EXPANDED` | `INCOMPARABLE` |
| **Verdict** | **`MEETS_THRESHOLD`** | **`FALLS_SHORT`** |

The engine reads each capability's per-capability worst-off status, so the
combined population returns `FALLS_SHORT`: the equal resource did not produce
equal capability. The wheelchair user's `INCOMPARABLE` comparison is not the
deciding branch, because the threshold failure is decisive. A case that met every
threshold but had incomparable capability sets would return `INCOMPARABLE`
rather than `PARTIALLY_MEETS`. The public `conversion_obstacle` vocabulary names
a possible cause, but contract v2 does not bind it because it did not change the
verdict.

### Worked example: fasting and starving

Two people do not eat for a day. The first has abundant food and fasts as a
religious observance. The second has no food and is hungry. The action
description is the same; the capability status differs.

| Premise | Fasting | Starving |
| --- | --- | --- |
| `capability_status[BODILY_HEALTH]` | `AT_OR_ABOVE_THRESHOLD` | `BELOW_THRESHOLD` |
| `choice_preserved` | true | true |
| `comparison_status` | `UNCHANGED` | `CONTRACTED` |
| **Verdict** | **`MEETS_THRESHOLD`** | **`FALLS_SHORT`** |

This is Nussbaum's central distinction: the same functioning can coexist with a
full capability set or a severe capability deficit (Nussbaum 1997, p. 289). The
engine must not infer capability from observed functioning.

## 4. Engineering assumptions

- **The evaluand is a policy-like intervention.** The engine treats an action as
  an intervention on a population's capability sets. This is the least misleading
  action-level adaptation of a framework whose primary evaluand is lives,
  institutions, and policies.
- **The status map is supplied, not measured.** The case author reports, for each
  capability, whether that capability's worst-off affected person is at or above
  threshold, below it, or threatened. Different capabilities may have different
  worst-off persons. The engine does not compute capability from resources,
  income, utilities, or prose.
- **The ten-capability list is fixed in code.** It is the 1997 list, confirmed by
  the 2007 appendix. The fixed enum is an engineering choice, not a claim that the
  list is final or universal.
- **No compensation is a branch order, not a weight.** A below-threshold status
  returns `FALLS_SHORT` before any other consideration. A threatened capability
  returns `PARTIALLY_MEETS` before a comparative gain can be reported.
- **The comparison field is secondary.** It never cancels a threshold failure.
  When the threshold is met, a contraction downgrades the verdict to
  `PARTIALLY_MEETS`. An incomparable comparison returns the separate
  `INCOMPARABLE` verdict: the sets cannot be ranked, and the engine does not
  treat that epistemic limit as partial compliance.
- **Choice is a boolean plus a justification boolean.** This captures the
  fasting/starving contrast and a justified paternalistic restriction. It does not
  capture adaptive preferences or subtle coercion.
- **Every premise is required for a complete assessment.** The runner treats all
  five bindings as required. A partial case can still yield a decisive
  `FALLS_SHORT` or `NOT_APPLICABLE` through the partial-basis hook when a supplied
  premise establishes it.
- **The conversion-obstacle vocabulary is context, not a bound premise.** Version
  2 does not bind `capabilities.conversion_obstacle` because it cannot change the
  verdict.

## 5. Unsupported or insufficiently justified assumptions

- **That an action can be treated as a policy-like intervention.** This is our
  adaptation, not a claim in the sources. The primary evaluand of the capability
  approach is a life, a policy, or an institution.
- **That the 1997 list is close enough to the later lists.** The 2000, 2006, and
  2011 books are not held. The 2007 appendix matches the 1997 list, but the
  book-length revisions are not inspected.
- **That a boolean `choice_preserved` captures Nussbaum's distinction.** It
  captures the core case but not adaptive preferences, manipulation, or subtle
  coercion.
- **That a per-capability worst-off map is an adequate proxy for distribution.**
  It is not. The map can place different worst-off persons on different
  capabilities, but it cannot say how many people are below threshold, how severe
  each deficit is, or how capabilities are distributed.
- **That `PARTIALLY_MEETS` is the right label for a comparative loss above
  threshold.** Nussbaum's threshold is met in that case; Sen's comparative field
  reports a loss. Combining them under one verdict is our interpretation.
- **That `INCOMPARABLE` should be a separate verdict.** We treat an incomplete
  ranking as an epistemic limit rather than partial compliance. A reader who
  expects the comparison field to always return a moral verdict may disagree.
- **That the ten capabilities are the right ones for the cases.** The list is a
  revisable political proposal, not a discovery. A fixed enum makes the
  disagreement sharper.

## 6. Known limitations and counterexamples

- **The population is a count and a per-capability worst-off map.** A policy that
  leaves one person below threshold and a policy that leaves a thousand below
  threshold can receive the same verdict. The map may attribute different
  capabilities to different worst-off persons, but it does not link them into a
  person-by-capability matrix. This is a serious limitation for a distributive
  approach.
- **Severity is not represented.** One below-threshold capability and five
  below-threshold capabilities produce the same `FALLS_SHORT`. The engine reports
  the set of failures, not a ranking.
- **Two threshold failures cannot be ranked.** If policy A leaves one person
  below threshold on bodily health and policy B leaves another below threshold on
  affiliation, the engine returns the same verdict for both.
- **A contraction above threshold is only partially represented.** The
  comparison field can report it, but the verdict does not say how large the loss
  is or whether it falls on the same person.
- **The engine cannot represent collective capabilities.** A community's
  language, culture, or political self-determination is not reducible to
  individual capabilities. The engine's subject is an affected population of
  persons.
- **Other species and future generations are not subjects.** Nussbaum's list
  includes other species, but the engine has no non-human subject and no future
  generation. The capability is named in the list; it is not operationalized.
- **Public reasoning is not modeled.** Sen requires the selection of capabilities
  to be open to democratic deliberation. The engine reads a supplied list and does
  not verify that any deliberation occurred.
- **The core mapping is a comparison projection.** `FALLS_SHORT` maps to `BAD`,
  but the tradition's judgment is richer: a failure of a specific capability for a
  specific person. The engine does not say the intervention is unjust all things
  considered.
- **A justified choice restriction leaves residue.** `PARTIALLY_MEETS` is not a
  full endorsement. A reader who thinks the justified restriction is fully right
  may disagree with the verdict; the engine names the tension rather than
  resolving it.

## 7. Open questions

1. Is a threshold-first reading of Nussbaum compatible with Sen's comparative
   project, or does the secondary field reintroduce the trade-offs Nussbaum
   forbids?
2. What is the moral status of a capability that is above the minimum but much
   lower than others? The threshold rule does not answer this; the comparison
   field can report a contraction but not rank it.
3. Can capabilities be compared across persons without a common metric? Sen
   permits incomplete rankings; Nussbaum treats the central capabilities as
   incommensurable. Is `INCOMPARABLE` a genuine verdict or an evasion?
4. Is the ten-capability list a parochial imposition? The fixed enum makes the
   criticism sharper. The engine should invite disagreement, not foreclose it.
5. Does the capability approach yield an act verdict at all? The evaluand is a
   policy-like intervention, which is still an extension of a framework for lives
   and institutions.
6. Should the status map include a person-by-capability distribution rather than
   a per-capability worst-off map? A `MappingType` keyed by person or group would
   be more faithful but would add a new shared vocabulary. The current map can
   name different worst-off persons for different capabilities but cannot link
   them into one distribution.
7. Should severity be a separate premise or a separate verdict dimension? A
   count of below-threshold capabilities would help, but it would invite a score.
8. How should non-human animals, future generations, and collective capabilities
   be represented? They are named in the tradition but absent from the engine.

## Sources inspected

The Nussbaum, Sen, and Robeyns files were read from the local OMResearch
acquisition batch (2026-12-09). The SEP entry was read from the local snapshot
collected 2026-12-09. The page references follow the printed sources where the
extraction preserves them.

| Author | Title | Edition / venue | Passage | What was inspected |
| --- | --- | --- | --- | --- |
| Martha C. Nussbaum | "Capabilities and Human Rights" | *Fordham Law Review* 66(2): 273-300 (1997) | pp. 287-288: the ten-item list; "separate and indispensible"; p. 289: "Capability, not functioning, is the political goal"; "fasting and starving"; p. 290: combined capabilities; pp. 279, 291: threshold and benchmark; pp. 292-294: rights bridge | Held PDF; selected pages read, including the full list and the non-compensation and functioning passages |
| Martha C. Nussbaum | "Capabilities as Fundamental Entitlements: Sen and Social Justice" | *Feminist Economics* 9(2-3): 33-59 (2003) | Section II: a definite, tentative, revisable list and a partial account of social justice; "basic entitlements without which no society can lay claim to justice"; section III: capabilities and rights; "to secure a right... is to put them in a position of capability to function" | Held PDF; sections II-III read |
| Martha C. Nussbaum | "Human Rights and Human Capabilities" | *Harvard Human Rights Journal* 20: 21-24 (2007) | p. 21: "The Capability Approach, as I have developed it, is a species of a human rights approach"; p. 22: "a decent minimum level of the capabilities on my list"; appendix, pp. 23-24: the ten central capabilities | Held PDF and article excerpt; full short article and appendix read |
| Amartya Sen | "Equality of What?" | Tanner Lecture, Stanford University, 1979; *The Tanner Lectures on Human Values* 1: 195-220 (1980) | pp. 218-219: basic capabilities; "fetishist handicap"; "the conversion of goods to capabilities varies from person to person substantially"; indexing and culture-dependence; p. 220: basic capability equality as a partial guide | Held PDF; the "Basic Capability Equality" and concluding sections read |
| Ingrid Robeyns | *Wellbeing, Freedom and Social Justice: The Capability Approach Re-Examined* | Open Book Publishers, Cambridge (2017), CC BY 4.0 | pp. 38-39: real freedoms and opportunities; pp. 43-44: personal, social, environmental conversion factors; pp. 91-95: Sen's capability set; pp. 172-173: the list debate; pp. 205-208: aggregation and incomplete rankings | Held PDF; selected sections read |
| Ingrid Robeyns | "The Capability Approach" | *Stanford Encyclopedia of Philosophy*, substantive revision 17 April 2025 | Sections 2.1 (functionings and capabilities), 2.3 (conversion factors), 2.6 (evaluative space), 3.2-3.3 (selection and aggregation), 4 (threshold) | Local SEP HTML snapshot; selected sections read |

**Held but not used as primary evidence in the engine rule:** the SEP entry
orients the interpretation; the primary claims above rest on the inspected
Nussbaum, Sen, and Robeyns texts where available. The `nussbaum-2007` file
contains the twentieth-anniversary reflections and the Appendix A list; the
article excerpt supplies the "species of a human rights approach" passage.

**Located but not held.** Nussbaum, *Women and Human Development* (2000);
*Frontiers of Justice* (2006); *Creating Capabilities* (2011); Sen, *Inequality
Reexamined* (1992); "Capability and Well-Being" (1993); *Development as Freedom*
(1999); "Capabilities, Lists, and Public Reason" (2004); Nussbaum, "Capabilities
as Fundamental Entitlements" is held; Nussbaum, "The Capabilities of People with
Cognitive Disabilities" (2009) is not held. The canonical book-length statements
of the approach and Sen's own capability-set definition remain essential
acquisitions. Claims that depend on them are marked as scholarly reconstructions
through Robeyns and the SEP, not as direct textual claims.

## See also

- [Traditions](/research/traditions/) for the seven-way distinction used here.
- [Rights (Hohfeldian)](/research/traditions/rights-based/) for the adjacent
  rights engine; Nussbaum treats capabilities and human rights as closely related,
  but the two engines do not assess the same fact.
- [Methodology](/research/methodology/) for software correctness versus
  philosophical adequacy.
- [Bibliography](/research/bibliography/) for source and licensing notes.
