---
layout: landing
title: "Sufficiency analysis report: library shift"
description: "A finite sufficiency analysis over an explicitly declared domain, with reasons, relevance, and uncertainty reported separately from a moral verdict."
permalink: /research/reports/analysis-report/
untranslated: true
---

## Moral sufficiency analysis: Historical reconstruction (hypothetical) of the 0.7 bundled case 'library_shift': a person promised to cover a friend's library shift, then left to help a classmate study without arranging cover.

- Case: library_shift
- Document: sufficiency (schema version 2)
- Selected engines: Rawlsian (rawlsian)
- Engine version: 0.10.0
- Termination: none

### Conclusion

| Engine | Determination, judgment, and result | Evidence and remaining uncertainty |
| --- | --- | --- |
| Rawlsian | not determined; no unconditional verdict is established. | Finite scan witnessed possible verdicts as a lower bound: JUST_BASIC_STRUCTURE (GOOD), VIOLATES_EQUAL_BASIC_LIBERTIES (BAD), VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES (BAD), VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY (BAD), VIOLATES_DIFFERENCE_PRINCIPLE (BAD). Remaining uncertainty: rawlsian.equal_basic_liberties (relevant), rawlsian.fair_value_of_political_liberties (relevant), rawlsian.fair_equality_of_opportunity (relevant), rawlsian.least_advantaged_position (relevant), rawlsian.best_alternative_least_advantaged_position (relevant). Additional information: the next model-free minimax question is rawlsian.equal_basic_liberties. |

**Strict determination (--require-determined): not met; no unconditional finite determination for: rawlsian. This is the same result used by --require-determined.**

- Completion: complete.
- Budget usage: candidates=0, completions=96, evaluations=100, forks=0, profile_evaluations=0, reasons=0, scans=0, states=243, validations=60.

Finite determinations are exact only over the declared finite domain actually examined.
