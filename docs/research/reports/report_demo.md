---
layout: landing
title: "Evaluation report demonstration"
description: "One authoritative evaluation report in Markdown, derived from the same structured report as the text and JSON forms."
permalink: /research/reports/report-demo/
untranslated: true
---

## Evaluation report: vaccine_share

- **Action:** During a vaccine shortage, a nurse shares a small part of the clinic's surplus doses with a neighboring elder-care home without authorization.
- **Profile:** 4 engines: Kantian, Confucian, Stoic, Ubuntu
- **Supplied premises:** 16
- **Status:** 3 determined, 1 undetermined

### Verdicts

| Engine | Status | Authoritative verdict | Meaning or unresolved premises |
| --- | --- | --- | --- |
| Kantian | determined | Permissible From Duty | Neither required nor forbidden; the reported motive is duty. The engine records the motive, not a full verdict of moral worth. |
| Confucian | undetermined | Not a verdict | missing: confucian.humane_concern, confucian.ritual_fit, confucian.rightness_over_advantage, confucian.filial_conduct, confucian.care_order |
| Stoic | determined | Appropriate Action | An appropriate action (kathēkon) that fits nature but is not yet a virtuous right action: the report lacks reservation or the sage's perfect understanding |
| Ubuntu | determined | Harmonious | Promotes shared identity grounded on good-will, without denying anyone's standing or harming members' flourishing |

**Comparison projection:** GOOD - Ubuntu; NEUTRAL - Kantian, Stoic

> The GOOD/BAD/NEUTRAL core is a lossy comparison projection of each tradition's own verdict. Equal core values do not show that engines agree, and different core values do not show that one engine is wrong. The authoritative verdict is the engine's own verdict.

### Divergence notes

- Projected core values differ across 2 groups: GOOD - Ubuntu; NEUTRAL - Kantian, Stoic. The projection is lossy, and the traditions may be answering different questions.
- 1 engine(s) are undetermined and excluded from the projection comparison: Confucian.

### Supplied premises

| Premise | Kind | Value | Source |
| --- | --- | --- | --- |
| kantian.maxim_fails_conception | exact | false | supplied |
| kantian.maxim_fails_will | exact | false | supplied |
| kantian.omission_fails_conception | exact | false | supplied |
| kantian.humanity_used_merely_as_means | exact | false | supplied |
| kantian.humanity_end_adopted | exact | true | supplied |
| kantian.motive | exact | DUTY | supplied |
| stoic.action_within_control | exact | true | supplied |
| stoic.value_judgment | exact | CORRECT | supplied |
| stoic.selection | exact | PREFERRED_ACCORDING_TO_NATURE | supplied |
| stoic.reservation | exact | false | supplied |
| stoic.perfect_understanding | exact | false | supplied |
| stoic.concern | exact | INCLUDES_ALL_AFFECTED | supplied |
| ubuntu.shared_identity_effect | exact | STRENGTHENS | supplied |
| ubuntu.goodwill_effect | exact | STRENGTHENS | supplied |
| ubuntu.persons_recognized | exact | true | supplied |
| ubuntu.flourishing_effect | exact | SUPPORTS | supplied |

### Engine detail

#### Kantian

- **Engine ID:** `kantian`
- **Contract version:** `2`
- **Implementation:** `morals.philosophy.traditions.kantian:CorrectedKantianEngine`
- **Canonical:** yes
- **Declared premises:** kantian.maxim_fails_conception, kantian.maxim_fails_will, kantian.omission_fails_conception, kantian.humanity_used_merely_as_means, kantian.humanity_end_adopted, kantian.motive
- **Status:** determined
- **Authoritative verdict:** Permissible From Duty (`PERMISSIBLE_FROM_DUTY`, `KantianMoralVerdict`)
- **Meaning:** Neither required nor forbidden; the reported motive is duty. The engine records the motive, not a full verdict of moral worth.
- **Core projection:** `NEUTRAL` (lossy)

#### Confucian

- **Engine ID:** `confucian`
- **Contract version:** `1`
- **Implementation:** `morals.philosophy.traditions.confucian:ConfucianEngine`
- **Canonical:** yes
- **Declared premises:** confucian.humane_concern, confucian.ritual_fit, confucian.rightness_over_advantage, confucian.filial_conduct, confucian.care_order
- **Status:** undetermined (not a verdict)
- **Unresolved:** missing: confucian.humane_concern, confucian.ritual_fit, confucian.rightness_over_advantage, confucian.filial_conduct, confucian.care_order

#### Stoic

- **Engine ID:** `stoic`
- **Contract version:** `2`
- **Implementation:** `morals.philosophy.traditions.stoic:StoicEngine`
- **Canonical:** yes
- **Declared premises:** stoic.action_within_control, stoic.value_judgment, stoic.selection, stoic.reservation, stoic.perfect_understanding, stoic.concern
- **Status:** determined
- **Authoritative verdict:** Appropriate Action (`APPROPRIATE_ACTION`, `StoicMoralValue`)
- **Meaning:** An appropriate action (kathēkon) that fits nature but is not yet a virtuous right action: the report lacks reservation or the sage's perfect understanding
- **Core projection:** `NEUTRAL` (lossy)

#### Ubuntu

- **Engine ID:** `ubuntu`
- **Contract version:** `1`
- **Implementation:** `morals.philosophy.traditions.ubuntu:UbuntuEngine`
- **Canonical:** yes
- **Declared premises:** ubuntu.shared_identity_effect, ubuntu.goodwill_effect, ubuntu.persons_recognized, ubuntu.flourishing_effect
- **Status:** determined
- **Authoritative verdict:** Harmonious (`HARMONIOUS`, `UbuntuMoralValue`)
- **Meaning:** Promotes shared identity grounded on good-will, without denying anyone's standing or harming members' flourishing
- **Core projection:** `GOOD` (lossy)

### Consistency

- Checks run: 0 of 4
- Checks skipped: 4
- `kantian_contractualist_divergence` skipped: engine_not_selected (contractualist)
- `utilitarian_rawlsian_tension` skipped: engine_not_selected (utilitarian)
- `virtue_care_divergence` skipped: engine_not_selected (aristotelian)
- `rossian_uncertainty` skipped: engine_not_selected (rossian)
- Notes: none

_Engine 0.7.0, revision `461ad26d041af65fdbc58f17d7351263ae61bdf9d40f7ad37cfebf68af03b138`; built-in sources only, not an authentication signature._
