---
layout: landing
title: "Sufficiency analysis report: library shift"
description: "A finite sufficiency analysis over an explicitly declared domain, with reasons, relevance, and uncertainty reported separately from a moral verdict."
permalink: /research/reports/analysis-report/
untranslated: true
---

## Moral sufficiency analysis: Historical reconstruction (hypothetical) of the 0.7 bundled case 'library_shift': a person promised to cover a friend's library shift, then left to help a classmate study without arranging cover.

- Case: library_shift
- Document: sufficiency (schema version 1)
- Selected engines: Rawlsian (rawlsian)
- Engine version: 0.9.0
- Termination: none

### Conclusion

| Engine | Determination, judgment, and result | Evidence and remaining uncertainty |
| --- | --- | --- |
| Rawlsian | not determined; no unconditional verdict is established. | Finite scan witnessed possible verdicts as a lower bound: JUST_BASIC_STRUCTURE (GOOD) — The assessor reports equal basic liberties and their fair value, fair equality of opportunity, and a least-advantaged index at least as high as the best feasible alternative; on those findings the basic structure satisfies the two principles, VIOLATES_EQUAL_BASIC_LIBERTIES (BAD) — The assessor's first-principle finding is that some citizens do not have the same secure basic liberties; the engine treats that supplied finding as lexically decisive, VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES (BAD) — The assessor finds that the equal political liberties lack their fair value: economic and social inequality controls political influence. The first principle requires both the equal liberties and their fair value, so the engine treats that finding as lexically decisive, VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY (BAD) — The assessor's opportunity finding is that class origin determines educational and economic prospects; the engine treats that supplied finding as a violation of fair equality of opportunity and as prior to the difference principle, VIOLATES_DIFFERENCE_PRINCIPLE (BAD) — The assessor's least-advantaged index is below the assessor's best feasible alternative that satisfies the prior principles; the engine treats that supplied comparison as a difference-principle violation. Remaining uncertainty: rawlsian.equal_basic_liberties (relevant), rawlsian.fair_value_of_political_liberties (relevant), rawlsian.fair_equality_of_opportunity (relevant), rawlsian.least_advantaged_position (relevant), rawlsian.best_alternative_least_advantaged_position (relevant). Additional information: the next model-free minimax question is rawlsian.equal_basic_liberties. |

**Strict determination (--require-determined): not met; no unconditional finite determination for: rawlsian. This is the same result used by --require-determined.**

- Completion: complete.
- Budget usage: candidates=0, completions=96, evaluations=100, forks=0, profile_evaluations=0, reasons=0, scans=0, states=243, validations=60.

Finite determinations are exact only over the declared finite domain actually examined.
