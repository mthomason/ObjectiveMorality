---
layout: landing
title: "Sufficiency analysis report: library shift"
description: "A finite sufficiency analysis over an explicitly declared domain, with reasons, relevance, and uncertainty reported separately from a moral verdict."
permalink: /research/reports/analysis-report/
untranslated: true
---

## Moral sufficiency analysis: library_shift

- Case: library_shift
- Document: sufficiency (schema version 1)
- Selected engines: Rawlsian (rawlsian)
- Engine version: 0.8.0; revision: 80873c4440f4b91260933942d4917ccb49b73cdd648a6fa143c047b05531fae2
- Analysis revision: aa2d5a5df8740363460630937b1e812a6af8c72040a4c18cbe509c0021f11d6c
- Termination: none

### Conclusion

| Engine | Determination and result | Evidence and remaining uncertainty |
| --- | --- | --- |
| Rawlsian | not determined; no unconditional verdict is established. | Finite scan witnessed possible verdicts as a lower bound: JUST_BASIC_STRUCTURE (GOOD) — The assessor reports equal basic liberties and their fair value, fair equality of opportunity, and a least-advantaged index at least as high as the best feasible alternative; on those findings the basic structure satisfies the two principles, VIOLATES_EQUAL_BASIC_LIBERTIES (BAD) — The assessor's first-principle finding is that some citizens do not have the same secure basic liberties; the engine treats that supplied finding as lexically decisive, VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES (BAD) — The assessor finds that the equal political liberties lack their fair value: economic and social inequality controls political influence. The first principle requires both the equal liberties and their fair value, so the engine treats that finding as lexically decisive, VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY (BAD) — The assessor's opportunity finding is that class origin determines educational and economic prospects; the engine treats that supplied finding as a violation of fair equality of opportunity and as prior to the difference principle, VIOLATES_DIFFERENCE_PRINCIPLE (BAD) — The assessor's least-advantaged index is below the assessor's best feasible alternative that satisfies the prior principles; the engine treats that supplied comparison as a difference-principle violation. Remaining uncertainty: rawlsian.equal_basic_liberties (relevant), rawlsian.fair_value_of_political_liberties (relevant), rawlsian.fair_equality_of_opportunity (relevant), rawlsian.least_advantaged_position (relevant), rawlsian.best_alternative_least_advantaged_position (relevant). Additional information: the next model-free minimax question is rawlsian.equal_basic_liberties. |

**Strict determination: not met; undetermined engine(s): rawlsian. This gate result is the same result used by --require-determined.**

### Engine: Rawlsian (`rawlsian`)

#### Finite determination

- Status: supported (finite domain constructed; this is not a claim that a moral verdict is supported)
- Declared reads: rawlsian.equal_basic_liberties, rawlsian.fair_value_of_political_liberties, rawlsian.fair_equality_of_opportunity, rawlsian.least_advantaged_position, rawlsian.best_alternative_least_advantaged_position
- Domain strategy: explicit_finite
- Domain note: A small explicitly declared finite domain for a representative analysis report. Leaves not named by the declaration use the finite contract domain where one exists.
- Order-sensitive leaves: none
- Declared finite values: rawlsian.equal_basic_liberties=[true, false], rawlsian.fair_value_of_political_liberties=[false, true], rawlsian.fair_equality_of_opportunity=[true, false], rawlsian.least_advantaged_position=[0, 1], rawlsian.best_alternative_least_advantaged_position=[0, 1]
- Assessment constraint: {}
- Determination: not_determined
- Scan status: exhaustive
- Completions: 32
- Evaluations: 32
- Successful evaluations: 32
- Failures: none
- Witnessed verdicts (lower bound): JUST_BASIC_STRUCTURE, VIOLATES_EQUAL_BASIC_LIBERTIES, VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES, VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY, VIOLATES_DIFFERENCE_PRINCIPLE
- Upper bound: JUST_BASIC_STRUCTURE, VIOLATES_EQUAL_BASIC_LIBERTIES, VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES, VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY, VIOLATES_DIFFERENCE_PRINCIPLE
- Claim strength: exhaustive_declared_domain
- Finite-scope caveat: Finite determinations are exact only over the declared finite domain actually examined.

#### Verdict

- Determination: not_determined (not a verdict)
- Witnessed possible verdicts (lower bound): JUST_BASIC_STRUCTURE (GOOD) — The assessor reports equal basic liberties and their fair value, fair equality of opportunity, and a least-advantaged index at least as high as the best feasible alternative; on those findings the basic structure satisfies the two principles; VIOLATES_EQUAL_BASIC_LIBERTIES (BAD) — The assessor's first-principle finding is that some citizens do not have the same secure basic liberties; the engine treats that supplied finding as lexically decisive; VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES (BAD) — The assessor finds that the equal political liberties lack their fair value: economic and social inequality controls political influence. The first principle requires both the equal liberties and their fair value, so the engine treats that finding as lexically decisive; VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY (BAD) — The assessor's opportunity finding is that class origin determines educational and economic prospects; the engine treats that supplied finding as a violation of fair equality of opportunity and as prior to the difference principle; VIOLATES_DIFFERENCE_PRINCIPLE (BAD) — The assessor's least-advantaged index is below the assessor's best feasible alternative that satisfies the prior principles; the engine treats that supplied comparison as a difference-principle violation
- Possible verdicts upper bound: JUST_BASIC_STRUCTURE, VIOLATES_EQUAL_BASIC_LIBERTIES, VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES, VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY, VIOLATES_DIFFERENCE_PRINCIPLE
- Implemented-rule gloss: Verdicts apply the implemented computational rules to the supplied premises. They are not independent proof of a tradition's philosophical claims.

#### Relevance

- Complete: true
- Evaluations: 36
- Failures: none
- Fixed leaves: none
- Unresolved leaves: rawlsian.equal_basic_liberties, rawlsian.fair_value_of_political_liberties, rawlsian.fair_equality_of_opportunity, rawlsian.least_advantaged_position, rawlsian.best_alternative_least_advantaged_position
- Leaf rawlsian.equal_basic_liberties: relevant; verdicts: VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES, VIOLATES_EQUAL_BASIC_LIBERTIES; witness: [{"rawlsian.best_alternative_least_advantaged_position": 0, "rawlsian.equal_basic_liberties": true, "rawlsian.fair_equality_of_opportunity": true, "rawlsian.fair_value_of_political_liberties": false, "rawlsian.least_advantaged_position": 0}, {"rawlsian.best_alternative_least_advantaged_position": 0, "rawlsian.equal_basic_liberties": false, "rawlsian.fair_equality_of_opportunity": true, "rawlsian.fair_value_of_political_liberties": false, "rawlsian.least_advantaged_position": 0}]
- Leaf rawlsian.fair_value_of_political_liberties: relevant; verdicts: VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES, JUST_BASIC_STRUCTURE; witness: [{"rawlsian.best_alternative_least_advantaged_position": 0, "rawlsian.equal_basic_liberties": true, "rawlsian.fair_equality_of_opportunity": true, "rawlsian.fair_value_of_political_liberties": false, "rawlsian.least_advantaged_position": 0}, {"rawlsian.best_alternative_least_advantaged_position": 0, "rawlsian.equal_basic_liberties": true, "rawlsian.fair_equality_of_opportunity": true, "rawlsian.fair_value_of_political_liberties": true, "rawlsian.least_advantaged_position": 0}]
- Leaf rawlsian.fair_equality_of_opportunity: relevant; verdicts: JUST_BASIC_STRUCTURE, VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY; witness: [{"rawlsian.best_alternative_least_advantaged_position": 0, "rawlsian.equal_basic_liberties": true, "rawlsian.fair_equality_of_opportunity": true, "rawlsian.fair_value_of_political_liberties": true, "rawlsian.least_advantaged_position": 0}, {"rawlsian.best_alternative_least_advantaged_position": 0, "rawlsian.equal_basic_liberties": true, "rawlsian.fair_equality_of_opportunity": false, "rawlsian.fair_value_of_political_liberties": true, "rawlsian.least_advantaged_position": 0}]
- Leaf rawlsian.least_advantaged_position: relevant; verdicts: VIOLATES_DIFFERENCE_PRINCIPLE, JUST_BASIC_STRUCTURE; witness: [{"rawlsian.best_alternative_least_advantaged_position": 1, "rawlsian.equal_basic_liberties": true, "rawlsian.fair_equality_of_opportunity": true, "rawlsian.fair_value_of_political_liberties": true, "rawlsian.least_advantaged_position": 0}, {"rawlsian.best_alternative_least_advantaged_position": 1, "rawlsian.equal_basic_liberties": true, "rawlsian.fair_equality_of_opportunity": true, "rawlsian.fair_value_of_political_liberties": true, "rawlsian.least_advantaged_position": 1}]
- Leaf rawlsian.best_alternative_least_advantaged_position: relevant; verdicts: JUST_BASIC_STRUCTURE, VIOLATES_DIFFERENCE_PRINCIPLE; witness: [{"rawlsian.best_alternative_least_advantaged_position": 0, "rawlsian.equal_basic_liberties": true, "rawlsian.fair_equality_of_opportunity": true, "rawlsian.fair_value_of_political_liberties": true, "rawlsian.least_advantaged_position": 0}, {"rawlsian.best_alternative_least_advantaged_position": 1, "rawlsian.equal_basic_liberties": true, "rawlsian.fair_equality_of_opportunity": true, "rawlsian.fair_value_of_political_liberties": true, "rawlsian.least_advantaged_position": 0}]
- Note: Leaf-level relevance is axis-parallel: individual irrelevance does not by itself establish a unique successful verdict.

#### Reasons

- Reasons: not requested (use --reason).

#### Foil

- Foil: not requested.

#### Permissive

- Permissive sets: not requested.

#### Acquisition and expected cost

- Acquisition section: analysed
- Model: model-free minimax acquisition; no prior or cost model.
- Search outcome: determined (the acquisition search result, not a moral-verdict determination)
- Outcome completions: 32
- Outcome verdicts: JUST_BASIC_STRUCTURE=3, VIOLATES_DIFFERENCE_PRINCIPLE=1, VIOLATES_EQUAL_BASIC_LIBERTIES=16, VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY=4, VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES=8
- Outcome failures: none
- Depth: 5
- Conditional depth: 5
- First question: rawlsian.equal_basic_liberties
- First questions: rawlsian.equal_basic_liberties, rawlsian.fair_value_of_political_liberties, rawlsian.fair_equality_of_opportunity, rawlsian.least_advantaged_position, rawlsian.best_alternative_least_advantaged_position
- States: 243; attempted: 243; bound: 243
- Complete: true
- Note: model-free minimax over currently admissible finite completions
- Expected cost: not computed; no explicit prior and cost model were supplied.
- Expected-cost note: No explicit prior and cost model were supplied, so expected cost and information gain were not computed.

#### Symbolic proof

- Symbolic proof: none retained.
- Note: No single witnessed verdict was available and the finite analysis was supported, so no symbolic target was examined.
- UNSUPPORTED, INCOMPLETE, UNKNOWN, and evaluation FAILURE are not verdicts.

### Profile

- Profile: not available (one engine selected, or not examined).
- A selected-profile result is not a consensus, average, ranking, or aggregate verdict.

### Budget

- Caps: max_completions=4000000, max_evaluations=4000000, max_validations=20000, max_states=200000, max_scans=40, max_candidates=40, max_reasons=10, max_forks=10, max_profile_evaluations=100000
- Usage: candidates=0, completions=96, evaluations=100, forks=0, profile_evaluations=0, reasons=0, scans=0, states=243, validations=60
- Terminated: false; kind: none; reason: none
- Budget counts are operation counts, not time or memory guarantees.

### Notes

- Finite analysis status 'supported' means a finite domain was constructed; it is not evidence that a moral verdict is supported.
- Finite determinations are exact only over the declared finite domain actually examined.
- Witnessed possible verdicts are a lower bound; an exhausted scan reports no upper bound.
- Conditional-on-success determination is not unconditional determination.
- Symbolic claims apply only to the audited fragment and effective domain shown.
- UNSUPPORTED, INCOMPLETE, UNKNOWN, and evaluation FAILURE are not verdicts.
- A counterexample is a verified refutation; an incomplete or unsupported search is not.
- ESTABLISHED_CONSTRAINT reasons use supplied values; COMPATIBLE_COMPLETION reasons are hypothetical.
- Probability one under a supplied model is distinct from unconditional determination over admissible completions.
- A selected-profile result is not a consensus, average, ranking, or aggregate verdict.
- Budget counts are operation counts, not time or memory guarantees.
- Global profile explanation, all-vector enumeration, shared-premise acquisition, exhaustive value-set reason enumeration, general symbolic execution, and decision-tree extraction are deferred.
