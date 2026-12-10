---
layout: landing
title: "The 0.8 case library"
description: "The source-grounded keyed cases added for 0.8: their categories, the controlled pair, the incomplete, inapplicable, and conflict documents, and why a verdict tests the implemented rule rather than the truth of a tradition."
permalink: /research/case-library/
untranslated: true
---

# The 0.8 case library

The keyed documents under `morals/data/cases_v2/` are hypothetical cases
written against the current premise contracts. They are not historical
reconstructions and they are not measurements of the world. Each document
states a concrete action and supplies the premises an assessor can defend.
An absent premise stays unknown: the loader substitutes no default, so an
engine whose bound premises are incomplete reports the missing keys rather
than returning a neutral or favorable verdict.

This page covers the fourteen documents added for 0.8. The fifteen historical 0.7
cases were reconstructed as keyed documents (fourteen public, plus the regression-only
`suicide` reconstruction) and keep their own page:
[case reconstruction]({{ '/research/case-reconstruction/' | relative_url }}).
Run any document with:

```sh
morals run --document-case medical_ventilator_triage --detail verbose
morals run --document-case religious_tithe --engine divine_command
morals run --document-case office_renaming_inapplicable --engine environmental_ethics
```

## What a verdict means here

A case tests the **implemented rule**, not the truth of the tradition whose
name the engine bears. The engine does not establish moral truth, and a
verdict here is not evidence that a tradition is true. Each engine applies
its own declared reading to the supplied premises; the comparison shows what
those readings conclude about one stipulated situation. It is not a
consensus, a ranking of the traditions, or guidance for a real decision. The
maturity labels in the engine contracts are internal, AI-assisted review
labels, not external peer review.

## Categories

The library deliberately spans the settings where an assistant, a student,
or a policy reader might ask for a structured comparison:

| Category | Documents |
| --- | --- |
| Medical resource allocation | `medical_ventilator_triage`, `medical_triage_incomplete` |
| Professional confidentiality | `confidentiality_disclosure_without_consent`, `confidentiality_disclosure_with_consent`, `press_privacy_priority`, `conflicting_medical_records` |
| Environmental land use | `wetland_restoration` |
| Technology and promise | `software_privacy_update` |
| Religious command | `religious_tithe` |
| Institutional policy | `institutional_inclusion_policy`, `rawlsian_fair_value_failure`, `discourse_fair_compromise`, `care_home_photo_visit` |
| Scope and incompleteness | `office_renaming_inapplicable` |

## The documents

| Document | What it demonstrates |
| --- | --- |
| `medical_ventilator_triage` | A hospital's written triage policy gives the last ventilator to the patient with the higher chance of survival. Eight traditions determine the case. Utilitarian reaches `OPTIMAL`; Capabilities reports `FALLS_SHORT` because the worst-off patient is below the life threshold; Rawlsian reports `VIOLATES_DIFFERENCE_PRINCIPLE`; Mohist reports `GROUP_HARM`; Natural Law permits the death as a `LICIT_SIDE_EFFECT`; Buddhist reports `MIXED`; Stoic reports `APPROPRIATE_ACTION`; Ubuntu reports `GOODWILL_WITHOUT_IDENTITY`. |
| `medical_triage_incomplete` | A kidney-transplant allocation, deliberately incomplete. Kantian, Utilitarian, and Rawlsian are missing premises, and the test pins the exact missing keys. Care still determines the case because its three premises are complete. Missing information is not neutral information. |
| `confidentiality_disclosure_without_consent` | A nurse discloses a patient's diagnosis to the patient's adult child without permission. The asserted privacy claim-right is infringed and no justification is supplied, so Rights reports `RIGHTS_VIOLATED`. |
| `confidentiality_disclosure_with_consent` | The same action and the same premise set, with one changed premise: the supplied justification is consent. Rights reports `RIGHTS_INFRINGED_JUSTIFIED`. The infringement does not disappear; the case supplies a reason that defeats the violation. |
| `wetland_restoration` | A county removes an abandoned parking lot and restores the river's floodplain. Environmental (Leopold) reports `PRESERVES_INTEGRITY`, the first determined use of that engine in the public library. Daoist reports `EFFORTLESS_RESPONSIVENESS`; Jain reports `GRADED_HARM` for the careful, foreseen, minimal harm to one-sensed life; Aristotelian reports `VIRTUOUS`; Utilitarian `OPTIMAL`; Care `CARING`; Mohist `RIGHT`; Natural Law `ORDINATE`. |
| `software_privacy_update` | An engineer ships an update that expands data sharing without a new consent screen, saying the deadline left no choice. Kantian reports `IMPERMISSIBLE_PERFECT_DUTY`; Contractualist `UNJUSTIFIABLE`; Rossian `PRIMA_FACIE_OVERRIDDEN`; Existentialist `FREEDOM_DENIED`; Pragmatist `UNREFLECTIVE_HABIT`; Rights `RIGHTS_VIOLATED`; Utilitarian `SUBOPTIMAL`. Discourse reports `DISCOURSE_CONDITIONS_UNMET` because the affected users were not included in the justification process. |
| `religious_tithe` | A household gives a tenth of its harvest to hungry neighbors, believing a loving God commands the tithe, and its head acts from fear of divine punishment. Divine Command reports `OBLIGATORY` on the stipulated command; Islamic reports `OBLIGATORY`; Jewish reports `BODY_ONLY`; the Gita reports `DHARMA_FULFILLED_FOR_WORLD`; Care `CARING`; Natural Law `ORDINATE`; Stoic `APPROPRIATE_ACTION`; Ubuntu `GOODWILL_WITHOUT_IDENTITY`. Epicurean reports `UNCHOICEWORTHY`: it assesses the agent's fear of the gods, not the act's obligation-family status. |
| `institutional_inclusion_policy` | A city adopts an inclusive public-facilities policy after a hearing and a comparison with a narrower alternative. Rawlsian reports `JUST_BASIC_STRUCTURE`; Capabilities `MEETS_THRESHOLD`; Discourse `DISCURSIVELY_JUSTIFIED`; Confucian `EXEMPLARY`; Ubuntu `HARMONIOUS`; Mohist `RIGHT`; Care `CARING`; Existentialist `FREEDOM_AFFIRMED`; Pragmatist `WARRANTED_EXPERIMENT`; Buddhist `SKILLFUL`; Stoic `APPROPRIATE_ACTION`; the Gita `DHARMA_FULFILLED_FOR_WORLD`; Sentimentalism `APPROVED_AS_ARTIFICIAL`. |
| `rawlsian_fair_value_failure` | A campaign-finance regime preserves the formal equal political liberties but lets private wealth control political influence; the least advantaged are at the same primary-goods index as the best feasible alternative. Rawlsian reports `VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES`: fair value is part of the first principle, so the first principle fails even though the formal liberties and the distribution are otherwise acceptable. |
| `discourse_fair_compromise` | A city divides a fixed budget through a fair negotiation that balances particular interests, and every affected group accepts the split, but no common interest is established. Discourse Ethics reports `JUSTIFICATION_UNDERDETERMINED`: a fair compromise is not yet a discursively justified moral norm. |
| `care_home_photo_visit` | A mayor's photo visit serves one resident and the public image while another resident's recorded impact is an exact zero. Care reports `NEUTRAL`: established non-service defeats a whole-action `CARING` verdict even though a warm motive and a community benefit are present. Nietzschean reports `SLAVE_VALUATION`; Sentimentalism `MIXED`; Ubuntu `DISCORDANT`. |
| `press_privacy_priority` | A newspaper publishes a patient's HIV status even though the identity is unnecessary, and a supplied priority rule selects press freedom. Rights reports `RIGHTS_PRIORITIZED`: priority does not erase an infringement. Utilitarian reports `SUBOPTIMAL`; Care `UNCARING`; Buddhist `UNSKILLFUL`; Stoic `WRONG_ACTION`; Ubuntu `DISCORDANT`. |
| `conflicting_medical_records` | A hospital committee discloses a patient's infection status over objection, with a privacy claim and a public-health claim in conflict and no priority rule. Rights reports `RIGHTS_CONFLICT`; its judgment status is `conflict`, not `insufficient_information`. Utilitarian still reaches `OPTIMAL`. |
| `office_renaming_inapplicable` | Renaming an internal software tool is outside the Rawlsian basic structure and outside any biotic community. Every bound Rawlsian and Environmental premise is marked inapplicable, so both decisions report the inapplicable keys rather than a neutral verdict. Stoic still reaches `APPROPRIATE_ACTION`; Pragmatist reports `NO_PROBLEM`. |

## The controlled pair

`confidentiality_disclosure_without_consent` and
`confidentiality_disclosure_with_consent` are a controlled pair. They have
the same action text, the same thirteen assessed keys, and the same values
except for one premise: `rights.justification` is `NONE` in the first and
`CONSENT` in the second. The changed premise is a supplied justification,
not a rewritten action. The paired verdicts are `RIGHTS_VIOLATED` and
`RIGHTS_INFRINGED_JUSTIFIED`.

The pair illustrates the engine's infringement/violation distinction. A
claim-right can be infringed even when a supplied consent defeats the charge
of wrongful violation; the right remains a pro tanto reason. A reader who
disagrees with that structure should change the premise and inspect the new
verdict, not read the pair as a hidden balancing rule.

## Counterexamples and limit cases

The library includes cases whose point is a limit of an engine or of the
case format, not a favorable headline:

- **Established non-service defeats a warm motive.** In `care_home_photo_visit`,
  one affected cared-for person has a recorded positive impact and another has
  an exact zero. Care is particular and non-aggregative, so the engine returns
  a determined `NEUTRAL`, not `CARING`. Silence would have been unknown; a
  recorded zero is different.
- **Priority does not erase infringement.** In `press_privacy_priority`, the
  supplied priority rule selects the asserted right, but the right is still
  infringed. Rights returns `RIGHTS_PRIORITIZED`, not `RIGHTS_RESPECTED`.
- **A genuine conflict is not missing data.** In `conflicting_medical_records`,
  the two claim-rights conflict and no priority rule is supplied. Rights
  returns `RIGHTS_CONFLICT` and the judgment status is `conflict`. This is
  distinct from the `INSUFFICIENT_INFORMATION` result that a missing degree
  mapping produces elsewhere in the library.
- **A fair compromise is not a common interest.** In `discourse_fair_compromise`, every
  affected group accepts the negotiated split, but the case establishes only a balance of
  particular interests. The engine reports `JUSTIFICATION_UNDERDETERMINED` rather than
  `DISCURSIVELY_JUSTIFIED`; Habermas distinguishes a practical discourse about a common
  interest from the negotiation of a compromise.
- **Formal liberty is not fair value.** In `rawlsian_fair_value_failure`, the formal equal
  political liberties and the primary-goods comparison are acceptable, but political
  influence tracks private wealth. The engine reports the distinct first-principle verdict
  `VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES`.
- **Unknown is not a default.** `medical_triage_incomplete` leaves the Kantian,
  Utilitarian, and Rawlsian premise sets incomplete. The decisions report the
  missing keys and carry no verdict; the document does not silently fill in a
  zero, a false, or a neutral value.
- **Inapplicability is not neutrality.** `office_renaming_inapplicable` marks
  the Rawlsian and Environmental premises inapplicable. Those decisions are
  undetermined with inapplicable keys, not `NEUTRAL` results.

## Stipulated versus sourced

Every premise value in these documents is a **hypothetical stipulation** for
a constructed case. The integers, enum labels, burden lists, and impact
values are illustrative assessments chosen to make one rule's branch
inspectable; they are not measurements, empirical estimates, or votes. The
documents therefore carry no `citations` field. Attaching a source identifier
to an invented fact would misrepresent the source, and this library does not
invent references, DOIs, or passages.

The sources for each engine's **interpretation** are the entries in the
engine contract's `public_sources` tuple and the source tables on the
[tradition research pages]({{ '/research/traditions/' | relative_url }}). For example, the Divine
Command contract cites Adams as reported in Murphy's SEP entry, Shaw on the
application of divine commands, and Murphy on theological voluntarism. Those
sources support the rule's categories; they do not certify that any
particular household received a divine command, and the `religious_tithe`
document treats the command as an explicitly stipulated premise.

A future document that records a genuine textual ruling or a measured fact
may cite the source for that fact. It must identify a source that is actually
in the contract or the tradition page, and it must leave a stipulated premise
uncited. The empty citation maps in this library are a deliberate record of
that distinction, not an oversight.

## Reproducing and auditing

Each document loads against the canonical profile and is evaluated in
`tests/test_case_library.py`. That test pins the determined engine set and
the verdict name for every new document, the controlled pair's single-premise
difference, the incomplete and inapplicable keys, the conflict judgment
status, and the whole-library coverage of all twenty-eight canonical engines.
A deliberate engine change that alters one of these documents must update the
test table and explain the change in the pull request.

The current [cases page]({{ '/cases/' | relative_url }}) lists the runnable keyed documents. The
[case reconstruction page]({{ '/research/case-reconstruction/' | relative_url }}) records how the
historical 0.7 cases were rebuilt; its two unexercised traditions, Divine
Command and Environmental, are the two this library adds at a determined,
determinate verdict.
