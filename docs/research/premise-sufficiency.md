---
layout: landing
title: Premise sufficiency
description: "Which premises each engine actually needs, when a partial premise set determines a verdict, and why computational sufficiency is not philosophical sufficiency."
permalink: /research/premise-sufficiency/
untranslated: true
---

# Premise sufficiency

> **0.8 update (2026-12-10).** The current contract inventory below is maintained against the
> 28-engine canonical profile. The narrative and worked probes in this page are the 0.7-era
> research record over `MoralContext` and the original eight engines; they are preserved as
> history rather than presented as the current premise set. The 0.8 engines read namespaced
> premises, and absence means unknown.

Objective Morality exists to compare traditions, and to explain why they disagree. Using one
engine used to require knowing its implementation: a caller had to know that, for example, the
Rawlsian engine reads only `cooperative_outcome.societal_trust_change`. The complete-case
`MoralContext` also fills every unset field with a value, so an **unknown** premise and an explicitly
**neutral** premise are indistinguishable there. This page investigates what each engine actually
needs, when a partial set of premises already determines a verdict, and why the answer is a fact
about the code, not about the tradition. The computational claims below are reproducible by the
probe; where the page interprets them, it says **preliminary**.

The 0.6 implementation adds the representational and execution layer this research needed:
definitions for the 18 leaves, engine contracts, typed premise views, `AssessedCase`, selected
profiles, and determined/undetermined decisions. It does **not** implement sufficiency analysis,
relevance, adaptive acquisition, or expected-information selection. The results below remain
results about the implemented rules.

## Definitions

Fix one engine and a domain for each premise leaf. The Python probe enumerates a **finite**
domain; the SMT encoding of a simple rule can range over **unbounded** mathematical integers
(below). Throughout, keep two orderings apart: dropping a premise **weakens** a constraint, while
shrinking its allowed value-set **strengthens** it.

- **Leaf** — a premise the engine reads, such as `universalized_result.self_collapse` or
  `cooperative_outcome.societal_trust_change`.
- **Point assignment** — fixes some leaves to single values.
- **Constraint** — assigns some leaves a set of allowed values; a point assignment is the special
  case of singleton value-sets. Unassigned leaves range over their domain.
- **Admissible completion** — a total assignment consistent with the constraint.
- **Sufficient for v** — every admissible completion yields verdict `v`.
- **Inclusion-minimal sufficient point assignment** — a point assignment that is sufficient and
  none of its proper sub-assignments (dropping a leaf) is sufficient. This is about *which leaves*
  are needed; dropping a leaf weakens the constraint.
- **Minimum-cardinality sufficient point assignment** — a sufficient point assignment with the
  fewest assigned leaves (counting leaves, not values). Every minimum-cardinality set is
  inclusion-minimal, but the converse can fail: `a or (b and c)` has inclusion-minimal sets
  `{a}` and `{b, c}` of different sizes.
- **Maximally permissive sufficient constraint** — a sufficient constraint that cannot be weakened
  further (enlarging some leaf's allowed value-set, or dropping a leaf) while remaining sufficient.
  This is about *how precisely* a leaf's value must be known; shrinking a value-set strengthens
  the constraint. This is the opposite ordering from inclusion-minimal, and the two must not be
  confused.
- **Relevant leaf** — an unassigned leaf whose value can change the verdict under some completion.
- **Adaptive depth** — the minimax number of further assessments needed to determine the verdict.
  This is a worst-case count, not an expected-information quantity (see below).
- **Inconsistent** — no admissible completion (for example, a constraint outside the domain). A
  constraint with no completions is *inconsistent* (or unsatisfiable), not *sufficient*.

## What each engine declares

The canonical 0.8 engine contracts declare which premise leaves each engine reads. The table
below lists that declared set in contract order:

| Engine | Declared premise leaves |
| --- | --- |
| Kantian | `kantian.maxim_fails_conception`, `kantian.maxim_fails_will`, `kantian.omission_fails_conception`, `kantian.humanity_used_merely_as_means`, `kantian.humanity_end_adopted`, `kantian.motive` |
| Utilitarian | `consequences.net_utility`, `utilitarian.alternative_utilities`, `utilitarian.comparison_completeness`, `utilitarian.value_theory`, `utilitarian.aggregation_rule` |
| Aristotelian | `aristotelian.action_mean`, `aristotelian.knowledge`, `aristotelian.coercion`, `aristotelian.for_its_own_sake`, `aristotelian.stable_disposition`, `aristotelian.desire_alignment` |
| Contractualist | `contractualist.principle`, `contractualist.alternative_principle`, `contractualist.objection_burdens`, `contractualist.alternative_burdens`, `contractualist.standing`, `contractualist.objection_reasonableness`, `contractualist.informed`, `contractualist.unforced`, `contractualist.general` |
| Rossian | `duty_assessment.duties_upheld`, `duty_assessment.duties_violated`, `rossian.upheld_degrees`, `rossian.violated_degrees` |
| Nietzschean | `nietzschean.self_reverence`, `nietzschean.creative_overflow`, `nietzschean.ressentiment`, `nietzschean.herd_conformity`, `nietzschean.life_denial`, `nietzschean.rank_order`, `nietzschean.appropriation` |
| Ethics of Care | `trust_impact.impact_type`, `trust_impact.relationships_affected`, `consequences.individual_impact` |
| Rawlsian | `rawlsian.equal_basic_liberties`, `rawlsian.fair_value_of_political_liberties`, `rawlsian.fair_equality_of_opportunity`, `rawlsian.least_advantaged_position`, `rawlsian.best_alternative_least_advantaged_position` |
| Buddhist | `buddhist.intention`, `buddhist.act_intention`, `buddhist.mental_root`, `buddhist.likely_harm`, `buddhist.precept_relation` |
| Confucian | `confucian.humane_concern`, `confucian.ritual_fit`, `confucian.rightness_over_advantage`, `confucian.filial_conduct`, `confucian.care_order`, `confucian.public_duty` |
| Mohist | `mohist.net_benefit_to_all`, `mohist.no_group_harmed`, `mohist.scope_of_care`, `mohist.aggressive_war`, `mohist.sage_king_precedent`, `mohist.empirical_evidence` |
| Natural Law | `natural_law.object`, `natural_law.intended_end`, `natural_law.harm_relation`, `natural_law.good_at_stake`, `natural_law.proportionate_reason`, `shared.less_harmful_alternative_available` |
| Stoic | `stoic.action_within_control`, `stoic.value_judgment`, `stoic.selection`, `stoic.reservation`, `stoic.perfect_understanding`, `stoic.concern` |
| Ubuntu | `ubuntu.shared_identity_effect`, `ubuntu.goodwill_effect`, `ubuntu.persons_recognized`, `ubuntu.flourishing_effect` |
| Divine Command (Adams) | `divine_command.command_status`, `divine_command.source`, `divine_command.actual_demand`, `divine_command.content`, `divine_command.prior_status`, `divine_command.change_type`, `divine_command.divine_will` |
| Existentialist (Beauvoir/Sartre) | `existentialist.mode_reported`, `existentialist.facticity_constraint`, `existentialist.claims_no_choice`, `existentialist.affirms_own_freedom`, `existentialist.affects_others_freedom`, `existentialist.ambiguity_acknowledged` |
| Islamic (Ashʿarī) | `islamic.ruling_category`, `islamic.epistemic_strength`, `islamic.reason_judgment` |
| Jewish (Maimonidean) | `maimonides.social_welfare`, `maimonides.intellectual_perfection`, `maimonides.commandment`, `maimonides.detail_only` |
| Bhagavad Gītā (Nishkama Karma) | `gita.svadharma_status`, `gita.universal_dharma_conflict`, `gita.attachment_to_fruits`, `gita.egoistic_desire_aversion`, `gita.harm_disregard`, `gita.lokasangraha_orientation` |
| Jain (Ahimsa) | `jain.harm_level`, `jain.life_form`, `jain.intentionality`, `jain.care_level`, `jain.mode`, `jain.vow_level`, `jain.necessity`, `shared.less_harmful_alternative_available`, `jain.perspective_clarity` |
| Daoist (Wuwei/Ziran) | `daoist.perspective`, `daoist.coercive_imposition`, `daoist.withdrawal`, `daoist.responsive_attention`, `daoist.natural_fit`, `daoist.contrived_effort`, `daoist.non_claiming` |
| Pragmatist (Dewey) | `pragmatist.problematic_situation`, `pragmatist.inquiry_conducted`, `pragmatist.fallibly_held`, `pragmatist.forecloses_future_inquiry`, `pragmatist.demand_conflict`, `pragmatist.inclusive_resolution`, `pragmatist.consequences_tested`, `pragmatist.adequate_evidence` |
| Capabilities (Nussbaum) | `capabilities.persons_affected`, `capabilities.capability_status`, `capabilities.choice_preserved`, `capabilities.choice_restriction_justified`, `capabilities.comparison_status` |
| Rights (Hohfeldian) | `rights.right_asserted`, `rights.incident_type`, `rights.directed`, `rights.duty_fulfilled`, `rights.infringed`, `rights.justification`, `rights.conflict`, `rights.priority_rule`, `rights.asserted_right_prevails`, `rights.liberty_interfered`, `rights.claim_right_against_interference`, `rights.power_removed`, `rights.immunity_breached` |
| Discourse Ethics (Habermas) | `discourse_ethics.affects_others`, `discourse_ethics.affected_included`, `discourse_ethics.equal_standing`, `discourse_ethics.freedom_to_question`, `discourse_ethics.coercion_absent`, `discourse_ethics.consequences_considered`, `discourse_ethics.alternatives_considered`, `discourse_ethics.consequences_preferred`, `discourse_ethics.acceptability`, `discourse_ethics.application_contested` |
| Sentimentalism (Humean) | `moral_sentimentalism.agreeable_to_agent`, `moral_sentimentalism.agreeable_to_others`, `moral_sentimentalism.useful_to_agent`, `moral_sentimentalism.useful_to_others`, `moral_sentimentalism.common_point_of_view`, `moral_sentimentalism.artificial_virtue` |
| Environmental (Leopold) | `environmental.biotic_community_affected`, `environmental.integrity_effect`, `environmental.stability_effect`, `environmental.beauty_effect`, `environmental.individual_harm`, `environmental.future_generations_effect` |
| Epicurean | `epicurean.tranquility_effect`, `epicurean.bodily_ease_effect`, `epicurean.prudence`, `epicurean.friendship_effect`, `epicurean.justice`, `epicurean.detection_risk`, `epicurean.desire_type`, `epicurean.fear_basis` |

The canonical Rawlsian engine declares four institutional facts, not the single trust integer of
the retired version 1 rule. The corrected Care engine declares three relational facts and does not
read the action text or a total flourishing score. These are facts about the implemented contracts,
not claims that the traditions require exactly these premises.

**Declared is not proven.** The contract inventory is an independent record of what each engine
says it reads. It is not independent proof that the declared read set is minimal or complete, and
it is not a claim of logical sufficiency or of a tradition's philosophical requirements. The
sufficiency experiments below test only the implemented rules on a finite domain.

## Reproduce it

`research_premises.py` prints the declared contract inventory, the retained historical AST
observation, and the sufficiency results for the three simplest engines. It is executed by
`scripts.generate_docs` and `tests/test_examples.py`, so the transcript below cannot drift from the
code.

{% include generated/research-premises-output.md %}

## What the results show

- **Kantian** (verdict is `a or b`): `{self_collapse=True}` alone suffices for `IMPERMISSIBLE`,
  and so does `{contradiction_in_will=True}`. `PERMISSIBLE` needs both `False`. So there are
  **two incomparable singleton sufficient sets** and a pair; multiple distinct sufficient sets
  are real, and the minimum cardinality is 1 for one verdict and 2 for the other.
- **Rawlsian** (verdict is `t < 0`): the **sign** of the single integer determines the verdict.
  The maximally permissive sufficient constraints (not the inclusion-minimal point assignments)
  are `t in [-2, -1]` (UNJUST) and `t in [0, 1, 2]` (JUST) on this finite domain; over all
  integers they are `t < 0` and `t >= 0`. The magnitude is irrelevant.
- **Contractualist** (verdict is `breach or t < 0`): `{breach=True}` or `{t < 0}` suffices for
  `IMPERMISSIBLE`; `PERMISSIBLE` needs `breach=False` and `t >= 0`. Again, multiple minimal sets.
- **Default context**: a complete `MoralContext` defaults every premise, and all eight engines
  return a verdict. That remains the version-1 complete-case path. An `AssessedCase` does not
  default absent premises; a selected engine whose leaves are not exact is undetermined.
- **Adaptive depth**: from no premises, determining the verdict takes at most 2 assessments for
  Kantian, 1 for Rawlsian, and 2 for Contractualist. This is a **minimax** count: the worst-case
  number of assessments, assuming each is available and free. It is not expected information gain
  (below).

**Minimax depth is not expected information gain.** The depth is a structural worst case. Expected
information gain is a different quantity: it requires a probability distribution over premise
values — and, if assessments cost different amounts, a cost model — and it chooses the next
question to minimize expected cost or maximize expected reduction in uncertainty. The probe
estimates neither, so the depth says how many questions a decision tree might need, not which
question is best to ask first.

## Establishing sufficiency without enumerating every context

Enumeration is fine for these tiny domains, but it does not scale. Several established
techniques establish sufficiency directly:

- **Boolean structure.** For `a or b`, a true disjunct is sufficient; for `a and b`, one false
  conjunct is. The Kantian and Contractualist results follow without enumeration.
- **Threshold and interval reasoning.** For `t < 0`, any constraint whose whole interval lies on
  one side of the threshold is sufficient. This is the Rawlsian result.
- **Monotonicity.** If the verdict is monotone in a leaf, an interval bound plus the threshold
  determines it.
- **Three-valued logic / partial evaluation.** Evaluate the engine's decision rules with an
  "unknown" value and collect the possible verdicts; a singleton set means sufficient.
- **SAT/SMT.** Encode the rule; assert the constraint and the negation of the verdict. `unsat`
  proves sufficiency, and `sat` yields a counterexample. With a bounded encoding it agrees with
  finite enumeration; with `Int` (Z3's unbounded mathematical integers) an `unsat` result is a
  proof over all integers.
- **Interactive theorem proving.** Z3 proves the simple threshold rules over unbounded integers;
  Isabelle is the right tool when the property needs induction or a richer logic — for example,
  a general theorem about the eight-engine profile or the runner invariants.

### Z3 cross-check

`research/premise_sufficiency/` holds SMT-LIB encodings; they require the `z3` binary and are not
part of the example suite. The bounded files agree with the Python enumeration on a finite
domain:

```text
kantian.smt2         unsat  ({self_collapse = true} sufficient)
                     sat    ({contradiction_in_will = false} not sufficient; a = false)
rawlsian.smt2        unsat  (t in [-2, -1] sufficient)
                     sat    (t = 0 is a counterexample to t in [-2, 0])
contractualist.smt2  unsat  ({breach = true} sufficient)
                     unsat  ({breach = false, t in [0, 2]} sufficient for PERMISSIBLE)
```

The unbounded files use `Int`, Z3's unbounded mathematical integer type, and assert no domain
bound. Their `unsat` answers are proofs over all integers:

```text
rawlsian_unbounded.smt2        unsat  (t < 0 sufficient for UNJUST, for every integer)
                               sat    (t = 0 is a counterexample to t <= 0)
                               unsat  (t >= 0 sufficient for JUST, for every integer)
contractualist_unbounded.smt2  unsat  ({breach = true} sufficient, for every integer)
                               unsat  ({breach = false, t >= 0} sufficient for PERMISSIBLE)
                               sat    ({breach = false} alone is not sufficient; t = 0)
```

The finite Python enumeration and the unbounded SMT proofs answer the same question at different
levels: the enumeration is a finite sample, while the SMT result is a proof about the encoded
rule. Neither establishes that the rule is philosophically sufficient.

The encoding for the Rawlsian engine is the whole rule:

```smt
(set-logic QF_LIA)
(declare-const t Int)
(assert (and (>= t -2) (<= t 2)))
(define-fun verdict () Int (ite (< t 0) 1 0))
(assert (and (>= t -2) (<= t -1)))      ; the constraint under test
(assert (not (= verdict 1)))            ; is a different verdict reachable?
(check-sat)                             ; unsat => the constraint is sufficient
```

## Relation to the explanation literature

The question "which premises are enough to determine this verdict?" is an instance of a
well-studied problem, and the papers now supply precise definitions.

- **Darwiche and Hirth** (*On the Reasons Behind Decisions*, ECAI 2020, arXiv:2002.09284v1)
  define a sufficient reason for a decision and compile a classifier into a circuit that yields
  all of them; a sufficient reason is a prime implicant of the classifier formula for the instance
  (and a property of the instance).
- **Darwiche and Ji** (*On the Computation of Necessary and Sufficient Explanations*, AAAI 2022,
  arXiv:2203.10451v1) study necessary reasons, contrastive explanations, and shortest
  explanations. The duality between sufficient reasons (prime implicants) and necessary or
  contrastive reasons (prime implicates) is stated in the text and Propositions 10–11 (pp. 5–6).
  Shortest necessary reasons are output-polynomial; shortest sufficient reasons are NP-complete
  for decision trees. They note that for **multi-valued** features, "changing all of a necessary
  set" does not specify the new values, so the guarantee is weaker than for binary features.
- **Ignatiev, Narodytska, and Marques-Silva** (*Abduction-Based Explanations for Machine Learning
  Models*, AAAI 2019, arXiv:1811.10656v1) compute abductive explanations with a constraint-agnostic
  oracle (SAT, SMT, or MILP) and an implicit hitting-set loop. Subset-minimal explanations take a
  linear number of oracle calls; cardinality-minimal explanations are Σ₂ᴾ-hard (the shortest prime
  implicant is hard for Σ₂ᴾ, citing Liberatore 2005), so subset-minimal is the practical target.

In this vocabulary, a sufficient premise set is an abductive (sufficient) explanation of the
verdict; the inclusion-minimal sets are the minimal sufficient reasons; the **complete reason** for
a case is the disjunction of all inclusion-minimal sufficient sets contained in it; a set of
leaves whose values are necessary to fix is a necessary reason (a prime implicate, not
necessarily a single leaf); and the hitting-set duality relates sufficient to
necessary/contrastive reasons. For this engine the rules are known, so the reason is **exact
relative to the implemented rule** rather than estimated; the hard part is the Boolean abstraction
of integers, enums, lists, and the
free-text action, not the search. Exhaustive enumeration is the best fit for the small engine;
circuit compilation pays off only for many queries, and SAT abduction only for a constraint
encoding. HERA's necessary/sufficient reason sets and INUS conditions are the same family in a
causal setting. The [HERA execution](/research/prior-art/her-execution/) page records the concrete
algorithm — minimal hitting sets of the models give necessary reasons, and dualizing gives
sufficient reasons — and a trap a reimplementation must avoid: restricting minimal hitting sets to
the actual model without re-minimizing produces non-minimal reasons.

## Computational sufficiency is not philosophical sufficiency

This is the central caution. Proving that `societal_trust_change` determines the Rawlsian verdict
establishes only that the **implemented rule** ignores every other field. It does not establish
that the integer is sufficient for a defensible Rawlsian judgment, because the integer is a proxy
for justice, not justice. Two consequences:

- A computational dependency can change in a release; the philosophical requirement does not.
- "The engine needs only these premises" means "these are the inputs the code reads," not "these
  are the premises the tradition requires."

The [Rawlsian](/research/traditions/rawlsian/) and [Contractualist](/research/traditions/contractualist/)
audits show the gap concretely.

## Implications for engine selection and agents

- **Engine selection** determines the acquisition problem: the union of the selected engines'
  leaves is the computational premise set. Selecting one engine does not require assessing the
  others' premises. The 0.6 runner implements this with `select`, `run_case`, and scoped
  consistency checks; the earlier one-engine `KeyError` is historical.
- **Conditional acquisition** can stop early: ask a leaf that can still change the verdict and
  re-check sufficiency after each answer. Choosing the *best* next question is a separate,
  expected-information problem (above), not the minimax depth.
- **Unknown versus neutral** is implemented: `AssessedCase` stores only supplied assessments and
  treats absence as unknown; the selected-profile runner consumes it. The complete-case compatibility
  path still uses `MoralContext` defaults and is documented as a legacy interface.
- **The engine does not silently invent missing assessments.** A selected engine is determined only
  when its required premises are exact. Constrained, inapplicable, or absent premises produce an
  undetermined decision with the unresolved keys. Undetermined is not `NEUTRAL`.
- **Readiness is not sufficiency.** The 0.6 readiness report says the required premises are present
  and exact. It does **not** say the available information is logically sufficient for a defensible
  verdict. A 0.6 undetermined decision therefore does not establish that the premises are
  insufficient in any philosophical sense.

**Milestone 1 update (2026-12-07).** `PREMISE_DEFINITIONS`, the engine contracts,
`compose_engine_contracts`, `AssessedCase`, and the assessment document now exist as public APIs.
The runner still evaluated all eight engines from `MoralContext` in that milestone.

**Milestone 3 update (2026-12-07).** The runner selects profiles, evaluates an `AssessedCase`
through `run_case`, and records scoped consistency checks. Partial premises produce determined or
undetermined decisions instead of fabricated verdicts. The research results on this page are about
the implemented rules and are unchanged.

**0.6 implementation status (2026-12-07).** The complete 0.6 architecture is implemented:
typed engine premise views, contracts, assessment documents, selected profiles, profile-result
documents, selected comparison/sweep/batch adapters, and strict/semantic audit replay. The
sufficiency, relevance, adaptive-acquisition, and expected-information questions on this page
remained research at that checkpoint. Suggested 0.8 work is philosophical improvement of the
proxies and rules; agent/MCP integration is later still.

**0.7.0 release status.** The analysis layer is implemented as a separate product surface:

- `analyze_sufficiency` and `morals analyze` run finite scans over an explicit declared domain or
  the audited symbolic fragments, with one cumulative resource ledger.
- Relevance, established constraint reasons, hypothetical compatible completions, foil-excluding
  cubes, and permissive sets are separate sections.
- Minimax acquisition is prior-free; expected cost requires an explicit caller-supplied prior and
  cost model.
- The audited symbolic path covers the integer-comparison sign rules of Rawlsian and
  Contractualist. Other engines return an explicit unsupported result rather than a verdict.
- Selected-profile determination reports a jointly successful vector or an honest
  non-determination/unknown result. It is not a consensus or aggregate verdict.
- The production symbolic mechanism is the audited fragment executor, not the SMT encodings below.

The 0.7.0 release was published on 2026-12-09, and it remains the reproduction path for
the 0.7 rules. In the 0.8 development tree the corrected canonical rules replace those
rules, and five labelled research presets are restored for the contracts whose bindings
are finite: Kantian, Aristotelian, Buddhist, Nietzschean, and Rawlsian (the Rawlsian
integer indices are explicitly `{0, 1, 2}`). The audited symbolic manifest set is empty:
the four canonical contracts with an unbounded integer leaf each use an operation
outside the fragment (Rawlsian and Utilitarian compare symbolic-derived values,
Mohist and Capabilities test equality, and list or mapping leaves cannot enter the
finite partition). See [Analysis semantics]({{ '/research/analysis-semantics/' | relative_url }})
for the vocabulary and [Analyze a case]({{ '/guides/analyze/' | relative_url }}) for
runnable examples.

See [Agents and MCP](/research/agents-mcp/) for the workflow and the separation of
responsibilities.

## Limitations

- The production finite analysis is exact only over the declared finite domain actually examined.
  The SMT encodings below are a separate research artifact and are not a runtime solver dependency.
- The audited symbolic fragment is narrow: ordering comparisons between one symbolic integer and
  an exact constant. After the 0.8 corrections no canonical engine is eligible, because the rules
  with an unbounded integer use equality, symbolic-versus-symbolic comparison, calls over lists,
  or mappings. Every symbolic request returns an explicit unsupported result.
- The analysis is about the implemented rules, not the traditions.
- Static analysis finds the chains a module mentions; a dynamic path may read fewer.
- Lists (duties, relationships) and mappings need a declared finite domain; an absent list or
  mapping leaf has no implicit bound. The five registered research presets cover only contracts
  whose bindings are Boolean, enum, or an explicitly declared integer slice. They are labelled
  slices, not claims over every possible value.
- The finite scan assumes leaves vary independently over the declared product; cross-field
  consistency is not modeled. The symbolic executor reasons about the audited integer fragment,
  not arbitrary Python data structures.
- Selected-profile determination intersects the selected engines' finite domains and reports joint
  success; it is not a global explanation, all-vector enumeration, or shared-premise acquisition.
- The numerical engines need declared finite domains or an audited symbolic fragment. General
  symbolic reasoning about float and collection arithmetic remains future work.
- Expected cost requires an explicit prior and cost model; there is no default probability model.

## Open questions

Several representational questions now have implemented answers: `AssessedCase` distinguishes
unknown, exact, constrained, and inapplicable premises; finite analysis works for the numerical
engines over declared domains; relevance and reason families provide a computational account of
why a premise matters; and minimax/expected-cost acquisition report a next-question analysis under
explicit limits. The remaining questions are interpretive and broader:

- When should a research preset be treated as evidence about a rule rather than a convenient slice?
- Which additional assessment has the highest expected information gain in a real deployment, and
  at what cost?
- How should the engine explain philosophical necessity, as opposed to implemented-rule
  sufficiency?
- Does philosophical sufficiency admit a computable notion at all, or only expert judgment?
