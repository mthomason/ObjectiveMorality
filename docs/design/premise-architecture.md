---
layout: landing
title: "Premise architecture and engine independence"
description: "The approved 0.6 design for engine-specific premise requirements, independent engine execution, and partially assessed cases."
permalink: /design/premise-architecture/
untranslated: true
---

# Objective Morality 0.6 — premise architecture and engine independence

**Status:** approved architecture specification for Objective Morality 0.6, dated 2026-12-07 and
incorporating the maintainer's approval corrections. The design and implementation milestones are
complete, including the documentation and acceptance material. The dedicated performance review,
independent agent screening, correction verification, and maintainer hands-on testing are complete.
0.6.0 was released and published on 2026-12-08; 0.7.0 was released and published on 2026-12-09.
This document remains the durable design record, and its earlier sections
describe the 0.5 starting point rather than the current runtime.

**0.7 implementation note.** The 0.7.0 release implements the analysis layer this design
anticipated: the finite computation core, the engine adapter, relevance, explanations, acquisition,
narrow symbolic proofs, selected-profile determination, the typed sufficiency API and document,
`morals analyze`, measured resource defaults, examples, and localized documentation. The analysis
semantics and the finite/symbolic scope are documented separately in
[Analysis semantics]({{ '/research/analysis-semantics/' | relative_url }}) and
[Analyze a case]({{ '/guides/analyze/' | relative_url }}). This page remains the historical 0.6
design record; its earlier sections describe the 0.5 starting point rather than the current runtime.

**Scope of this document:** a concrete architecture and implementation plan for engine-specific
premise requirements, independent engine execution, and partially assessed cases. It is written
against the `main` tree at 0.5.0 and preserves the eight bundled verdicts.

**The short recommendation:** keep each engine's rule as ordinary Python, but give every engine a
small, versioned **contract** that declares the premises it may read and a typed **premise view**
that the runner builds from an **assessed case**. An assessed case stores only what the caller
assessed: absence means unknown, an exact value means assessed, a constraint means partially
assessed, and an inapplicable entry means the premise does not apply. The runner evaluates an
engine only when every premise that engine requires is exact; otherwise it reports a structured
**undetermined** decision. Engine selection composes contracts, runs only the selected engines in
registry order, and scopes every consistency check to the engines and premises it actually uses.
`MoralContext` and `run_engines` remain the complete-case compatibility path, and the eight bundled
verdicts do not change.

**Reading the code samples.** The snippets below are illustrative. They omit some `-> None`
annotations and many `__post_init__` bodies for space. Production code follows `AGENTS.md`: tabs,
full annotations, validation in `__post_init__`, and the SPDX MIT header on every new Python file.

---

## 1. Findings from the current implementation

### 1.1 What the engine actually is

The current architecture is a set of deterministic classifiers over a comprehensive, default-filled
premise object. `MoralContext` (`morals/philosophy/premises.py:434`) combines six frozen dataclasses
and an action description. Every nested dataclass has defaults, so `MoralContext()` is a complete
case whose values happen to be zero, false, stable, stranger, and empty. The empty context produces
four core `GOOD` verdicts and no `BAD`; the research experiments record the exact table. This is not
a bug in the classifier. It is the reason an unknown premise and an explicitly neutral premise are
currently indistinguishable.

Each engine is a small class implementing
`evaluate(action: str, context: MoralContext) -> PhilosophicalMoralValue`
(`morals/philosophy/engine.py:22`). The engines read only a subset of the context, but that subset is
nowhere declared. The static read sets are:

| Engine | Premise leaves read |
| --- | --- |
| Kantian | `universalized_result.self_collapse`, `.contradiction_in_will` |
| Utilitarian | `consequences.net_utility`, `.time_horizon`, `.net_flourishing` |
| Aristotelian | `consequences.net_flourishing`, `.net_utility`, `.time_horizon`, `cooperative_outcome.stable`, `agent.virtues`, `.vices` |
| Contractualist | `trust_impact.breach`, `cooperative_outcome.societal_trust_change` |
| Rossian | `duty_assessment.duties_upheld`, `.duties_violated`, `consequences.time_horizon`, `agent.agent_type`, `consequences.net_utility`, `cooperative_outcome.societal_trust_change`, `trust_impact.relationships_affected` |
| Nietzschean | `consequences.power_expression`, `.net_flourishing`, `cooperative_outcome.societal_trust_change`, `.stable`, `trust_impact.breach`, `agent.virtues`, `.vices` |
| Ethics of Care | `trust_impact.impact_type`, `.relationships_affected`, `consequences.individual_impact`, `.net_flourishing`, `action_description` |
| Rawlsian | `cooperative_outcome.societal_trust_change` |
| `EthicsOfCareEngineBasic` (legacy, not in the default registry) | `trust_impact.impact_type` |

The research page `docs/research/premise-sufficiency.md` already records this table and the
sufficiency results for the three simplest engines. It also records the key limitation: the runner
accepts a custom engine dictionary, but the consistency checks unconditionally read default engine
names, so a one-engine runner raises `KeyError: 'Contractualist'`
(`morals/philosophy/runner.py:62-109`).

### 1.2 Coupling and duplication

- **The runner owns too much policy.** `MoralEngineRunner.engines` is a mutable class-level dict
  (`runner.py:26-35`). The instance copies it, which is a reasonable isolation pattern, but the
  class attribute is still mutable and the engine names are presentation strings. The consistency
  checks hard-code four engine names, a consensus threshold of five, and direct reads of
  `cooperative_outcome.societal_trust_change`, `consequences.net_utility`, and
  `agent.agent_type`.
- **The schema is a second, hand-written model.** `morals/adapters/schema.py` repeats the dataclass
  shapes, enums, required fields, and descriptions. A test uses `jsonschema` and a dataclass
  round-trip to catch drift, but every new field needs an edit in two places. The v1 schema also
  cannot express an unassessed premise: every top-level field is required.
- **Serialization assumes completeness.** `MoralContext.from_dict` requires every key except
  `Consequences.individual_impact` (`morals/adapters/serialization.py:32-42`). A missing optional
  field becomes a default, not an unknown.
- **The result and audit documents assume the full profile.** `build_result_document`
  (`morals/adapters/results.py:40`) calls `verdict_summary` for every result; `replay_audit`
  (`morals/application/guardrail.py:263`) rebuilds a complete `MoralContext` and runs the default
  runner. There is no place to record an engine selection or an undetermined verdict.
- **The adapters assume eight determined verdicts.** `comparison.py`, `sweep.py`, and `batch.py`
  derive verdict summaries from a full run. They will need a status-aware path if they are to accept
  partial cases or selected profiles; that is a versioned follow-on, not a silent change.
- **The CLI assumes eight.** `morals/cli/main.py` has an `engines` command but no `--engine`
  selection anywhere; `morals/cli/reporting.py` renders the eight-engine table. The `run` command
  validates a complete v1 case and runs the default runner.
- **`action` and `action_description` are conflated.** The runner passes an `action` label to every
  engine, but the Ethics of Care engine reads `context.action_description`. In a partial case, a
  caller could supply the label and omit the description, and Care would still be evaluated against
  a default. The new model must make the description a declared premise and keep the label as
  metadata.

### 1.3 Semantic conflation already present

A shared field name is not a shared concept. The current tree shares these leaves:

| Leaf | Engines | What each engine uses it as |
| --- | --- | --- |
| `consequences.net_flourishing` | Utilitarian, Aristotelian, Nietzschean, Care | Utilitarian: fallback when discounted utility is zero. Aristotelian: flourishing outcome and short-sightedness. Nietzschean: life-affirmation proxy. Care: overall positive outcome for concrete-need response. |
| `consequences.net_utility` | Utilitarian, Aristotelian, Rossian | Utilitarian: total well-being. Aristotelian: discounted utility in the short-horizon check. Rossian: harm severity in the non-maleficence modifier. |
| `cooperative_outcome.societal_trust_change` | Contractualist, Rawlsian, Rossian, Nietzschean | Contractualist: trust and reasonable rejection proxy. Rawlsian: justice proxy. Rossian: injustice amplifier. Nietzschean: social-decay proxy. |
| `trust_impact.breach` | Contractualist, Nietzschean | Contractualist: breach implies impermissibility. Nietzschean: reactive/resentment proxy. |
| `trust_impact.relationships_affected` | Rossian, Care | Rossian: complexity count in the uncertainty threshold. Care: weighted relationship scoring. |
| `agent.virtues`, `agent.vices` | Aristotelian, Nietzschean | Aristotelian: character states. Nietzschean: strength/weakness proxy. |
| `consequences.time_horizon` | Utilitarian, Aristotelian, Rossian | Discount factor, short-sightedness trigger, and duty-weight modifier. The operational meaning is shared; the use is not. |
| `agent.agent_type` | Rossian, runner check 3 | Special obligations and close-relation check. |

This is a real design constraint, not a naming nuisance. Section 5.5 recommends keeping these
shared leaves for 0.6 to preserve every verdict and case, but declaring each engine's interpretation
explicitly and allowing the shared leaves to split in 0.8 without touching the other engines.

### 1.4 The engine-subset limitation, precisely

`MoralEngineRunner.__init__` accepts a mapping, so `MoralEngineRunner({"Kantian": KantianEngine()})`
constructs. `run_engines` then calls `_perform_consistency_checks`, which immediately reads
`results["Kantian"]`, `results["Contractualist"]`, `results["Utilitarian"]`, `results["Rawlsian"]`,
`results["Aristotelian"]`, `results["Ethics of Care"]`, and `results["Rossian"]`. A subset missing
any of those raises `KeyError`. The individual engines are already independent; the runner is what
couples them. A clean selection design is therefore mostly a runner and contract redesign, not an
engine-algorithm redesign.

The public research probe (`docs/assets/examples/research_premises.py`) reproduces the failure and
computes the sufficient point sets for Kantian, Rawlsian, and Contractualist. The SMT-LIB files under
`research/premise_sufficiency/` agree with the finite enumeration for the bounded rules and prove
the Rawlsian and Contractualist threshold rules over unbounded integers. Those results are about the
implemented rules, not the traditions, and 0.6 does not consume them at runtime. They are the
independent reference for 0.7's sufficiency algorithms.

### 1.5 Audit, revision, and replay

`engine_revision()` hashes every philosophy module plus `adapters/serialization.py`
(`morals/adapters/revision.py:21-38`). The test `tests/test_revision.py` enforces that every
philosophy module is listed. New premise-contract and assessment modules belong in that hash,
because they can change what premises reach an engine. The audit record stores the package version,
engine revision, policy version, complete premises, and verdict summary; it has no profile field.
An old record can still be replayed after 0.6, but its engine revision will differ and the replay
report will say so. The verdicts should match for complete premises; that must be a test.

### 1.6 Performance baseline (measured before implementation)

The tracked harness is `scripts/benchmark.py`; the committed machine-readable baselines are
`research/benchmarks/2026-12-07-python313.json` and
`research/benchmarks/2026-12-07-python315.json`. It uses only the public API and standard-library
timing and profiling. Measurements are medians of five repetitions on the maintainer's macOS
machine; they are indicative, not CI thresholds.

| Workload | Python 3.13.9 | Python 3.15.2 |
| --- | ---: | ---: |
| `MoralContext()` construction | 2.84 µs | 2.67 µs |
| `load_bundled_case("trolley_switch")` | 38.38 µs | 36.46 µs |
| `MoralContext.from_dict` | 4.87 µs | 4.92 µs |
| `validate_case` (one case) | 34.07 µs | 33.58 µs |
| `build_case_schema()` | 16.74 µs | 16.77 µs |
| `sweepable_leaf_paths()` | 21.59 µs | 21.39 µs |
| One full default-profile run (`trolley_switch`) | 9.47 µs | 8.52 µs |
| Kantian / Rawlsian evaluation | 0.07 / 0.06 µs | 0.05 / 0.04 µs |
| Rossian / Care evaluation | 2.32 / 2.24 µs | 2.31 / 2.11 µs |
| `build_comparison_document` | 285.83 µs | 237.46 µs |
| `build_sweep_document`, 41 points | 2.95 ms | 2.75 ms |
| `build_batch_document`, 14 public cases | 3.66 ms | 3.11 ms |
| One full run: net retained / peak traced | 2,561 / 3,361 bytes | 2,633 / 3,544 bytes |
| One synthetic conversion of 18 assessments | 2.43 µs | 2.31 µs |
| Eight synthetic conversions | 19.31 µs | 18.26 µs |

The memory figures are distinct: net retained traced bytes and peak traced bytes. The harness also
reports net allocated blocks and states that total allocation volume is not directly exposed by the
standard library. The full profile is already small. The architecture must not add a large constant
factor. Section 13 sets a budget and a measurement plan. The current tree is green before the change:
the full local `python3 -m scripts.check` passes (291 tests, generated docs current).

---

## 2. Requirements and constraints

The design must satisfy all of the following.

1. An individual engine, or any valid subset, can be selected and evaluated without assessing the
   other engines' premises.
2. Engine identity is stable and discoverable without reading source.
3. An engine declares its premise requirements as a versioned public contract: identity, name,
   description, type, domain, semantics, validation, ownership, and applicability (where known).
4. Requirements compose without duplication or semantic conflation, and a conflict is an error, not
   a silent merge.
5. A case can carry exact, unknown, explicitly neutral, inapplicable, and partially constrained
   premises. Neutral is a value, not an assessment status.
6. Missing information never produces a fabricated verdict. Missing, invalid, undetermined, and a
   genuine neutral/conflicting verdict remain distinguishable.
7. Consistency checks do not fail, invent results, or imply full participation when engines are
   absent. Their scope is recorded.
8. Existing verdicts for identical complete, valid premises are preserved, including every bundled
   case and the regression fixture.
9. The default complete-case API and output remain available. Changes to existing contracts are
   explicit and versioned.
10. No mandatory runtime dependency. No theorem prover, solver, or external runtime in the install.
11. The architecture leaves room for 0.7 sufficiency, explanation, partial evaluation, and adaptive
    assessment without a second, manually maintained set of decision rules.
12. The philosophical rules and premise views remain readable for a student who is comfortable with
    logic but new to Python. Internal computational infrastructure may be more sophisticated under
    the layered policy below.

### 2.1 Readability by layer

Readability requirements are not uniform across the project.

- **The philosophical layer** — each engine's decision rule, its premise view, and its
  interpretations — must stay simple, explicit, and independently understandable by philosophy
  students, researchers, and readers with limited programming experience. Computational complexity
  does not belong in an engine rule.
- **Internal computational infrastructure** — contract machinery, registry, selection, the
  evaluation core, consistency bookkeeping, serialization, and the future `computation/` library —
  may use sophisticated techniques: specialized representations, precomputed execution plans,
  caching, mathematical algorithms, and other performance- or correctness-oriented mechanisms.
  These implementations must have developer-level documentation, strict typing, mathematical
  correctness arguments where applicable, and comprehensive verification. They must remain
  inspectable and reproducible and must add no mandatory third-party runtime dependency.
- **Do not reject a sound infrastructure optimization merely because a philosophy student would not
  want to read it.** Do not introduce unnecessary complexity merely because it is permitted, and do
  not require philosophical engines to become complicated to keep infrastructure simple. The
  infrastructure exists to let the engines stay simple.

This layered distinction is a durable engineering principle, not a one-milestone exception.

---

## 3. Architectural alternatives considered

### Alternative A — minimal premise base class with engine-specific subclasses

A `Premise` base class with `KantianPremises`, `RawlsianPremises`, and so on, each subclassing and
extending it.

**Strengths:** familiar OOP shape; common type for the runner; easy to add fields by inheritance.

**Weaknesses:** inheritance models *is-a*, but an engine's premise set is a *composition* of
independent leaves. Shared leaves across engines would need multiple inheritance or mixins, and the
same leaf can mean different things in different traditions. Schema generation from a class
hierarchy is awkward, `isinstance` dispatch tends to appear, and a change to the base class reaches
engines that never read the field. This is the design the maintainer suggested as a candidate; it is
not recommended.

### Alternative B — typed premise components composed per engine requirement

Small frozen dataclasses (views) per engine, each containing only that engine's fields, plus a
declarative binding from field to stable premise ID. The runner builds the view from a case.

**Strengths:** precise types; no irrelevant fields; readable engine code; composition instead of
inheritance; schema and validation generated from the bindings.

**Weaknesses:** one small dataclass per engine; the binding table must be kept in step with the
dataclass; a shared leaf is repeated as a field in several views (though it is declared once).

### Alternative C — explicit typed premise registry or declarative contract model

A central registry of premise definitions keyed by stable IDs, with engines referring to IDs.

**Strengths:** one source of truth for identity, type, domain, schema, and composition.

**Weaknesses:** if engines read through string keys and dictionaries, the code loses static typing
and becomes harder for a student to read. A registry alone does not give the engine a typed input
shape.

### Alternative C′ — keep `MoralContext`, add a requirements manifest, fill the rest with defaults

This is the smallest possible change: keep every engine on `MoralContext`; add a per-engine tuple of
required leaf names; the runner checks those leaves are assessed and then builds a complete
`MoralContext` with the documented defaults for everything else. Selection and the subset
`KeyError` are easy to fix this way.

**Strengths:** very little new code; engine bodies barely change; the existing schema stays.

**Weaknesses:** it preserves the default-filled universal context, which is the source of the
unknown-versus-neutral problem. An unassessed leaf still becomes a value inside the engine's input,
even if the engine is declared not to read it. A new structured premise cannot be added without
changing `MoralContext` and every case. It relies entirely on the manifest being complete; the
typed view is what makes an accidental read a type error rather than a silent default. It is a
reasonable fallback if the contract work is descoped, but it does not meet the 0.6 goals of partial
assessment and extensible structured premises.

### Alternative D — hybrid (recommended)

Typed per-engine premise views (B) plus a declarative, versioned contract of premise definitions
(C), connected by explicit bindings. The view is what the engine code reads; the contract is what a
caller, schema generator, and future reasoning layer reads. A runtime `AssessedCase` stores the
caller's entries; the runner builds views only for selected engines whose requirements are exact.

This is the simplest design that satisfies all twelve requirements. It keeps inheritance only where
it is a behavioral interface (`MoralEngine` is a small generic base class, and verdict enums share an
ABC), not for premise data.

### Comparison

| Criterion | A: inheritance | B: typed views | C: registry only | D: hybrid |
| --- | --- | --- | --- | --- |
| Readability for a student | Mixed; base-class fields leak | Strong | Weak if string-keyed | Strong |
| Static type safety | Moderate | Strong | Weak | Strong |
| Runtime overhead | Low | Low; one small view per engine | Dict lookups per read | Low; views built only for selected engines |
| Memory | One hierarchy; shared fields copied | Small per-engine views | One map | Small per-engine views |
| Shared premise representation | Ambiguous through inheritance | Explicit per binding | Explicit | Explicit, with conflict detection |
| Serialization / schema | Difficult from hierarchy | Generated from bindings | Generated from registry | Generated from definitions and bindings |
| Discoverability | Requires source or class introspection | Contract table | Registry table | Versioned manifest |
| Extensibility | Base-class changes ripple | Add a view and bindings | Add a registry entry | Add a definition, view, and contract |
| Testability | `isinstance` branches | Each view is independently testable | Registry tests only | Contract, view, and composition tests |
| Future reasoning | Rules still separate | Views are the read layer | IDs help | Views plus verified manifest |
| Ease of adding an engine | Moderate | High | Moderate | High |

### Rejected alternatives

- **One universal premise object with per-field status flags.** This is the current default-filled
  context with more ceremony. It keeps every engine coupled to every field and makes invalid states
  representable.
- **A sentinel `UNKNOWN` inside existing fields.** It contaminates arithmetic and comparisons, and
  it cannot distinguish unknown from inapplicable or constrained.
- **`None` for unknown in `MoralContext`.** It weakens every annotation, conflates states, and still
  leaves defaults in place.
- **A new rule language or expression interpreter in 0.6.** It would duplicate the philosophical
  rules and hurt readability. No concrete 0.6 need justifies it. Section 8 describes the 0.7 path
  that keeps ordinary Python authoritative.
- **A global mutable engine registry.** It creates import-order and test-isolation problems. The
  default registry is immutable; custom engines are per runner.
- **A general constraint solver at runtime.** 0.6 stores constraints but does not solve them. Z3 and
  the other tools remain research instruments.

---

## 4. Recommended architecture in one page

```text
caller assessment document (version 1)
  └─ AssessedCase: absence = unknown; exact | constrained | inapplicable entries
       ├─ ProfileContract: composed from selected EngineContracts
       │    └─ premise definitions: stable key, type, domain, semantics, owner, version
       ├─ readiness(engine contract) -> ready | missing | constrained | inapplicable
       ├─ build premise view (a frozen dataclass with only that engine's fields)
       └─ engine.evaluate_case(action, premise view) -> PhilosophicalMoralValue

selected engines (registry order)
  ├─ determined decision: value_obj, value_str, quality, core
  ├─ undetermined decision: status + missing/constrained/inapplicable premise keys
  └─ consistency checks: each declares engines and premises; skipped checks are recorded

default compatibility path
  MoralContext (complete case)
    -> AssessedCase (converted once per run)
    -> the same run_case core
    -> legacy EngineResult dictionary (a lossless adapter)
```

The four core concepts are deliberately small:

1. **`PremiseDefinition`** — the stable public identity and semantics of one premise leaf.
2. **`EngineContract`** — an engine's ID, display name, version, typed premise view, and bindings.
3. **`AssessedCase` + `Assessment`** — what the caller actually assessed, with no defaults.
4. **`EngineDecision` / `ProfileResult`** — determined or undetermined, with scope.

Everything else is a small enum, a value type descriptor, or an adapter.

---

## 5. The premise contract

### 5.1 `PremiseDefinition`

```python
@dataclass(frozen=True)
class PremiseDefinition:
	"""The stable, public contract for one premise leaf."""

	key: str                      # e.g. "cooperative_outcome.societal_trust_change"
	title: str                    # "Societal trust change"
	description: str              # one plain sentence for a student
	semantics: str                # what the value means, and what it does not mean
	semantics_id: str             # stable machine-readable identity of that meaning
	owner: str                    # "shared" or a tradition/engine ID
	value_type: PremiseValueType  # integer, boolean, text, enum, list, mapping
	domain_note: str              # admissible domain in prose, e.g. "any integer"
	domain_constraint: Optional[PremiseConstraint] = None  # narrows value_type; None = full domain
	version: str = "1"            # bumped when the contract changes incompatibly
```

`PremiseValueType` is a small descriptor with `validate(value, path) -> list[str]` and
`to_json_schema() -> dict[str, Any]`. The 0.6 implementations are `IntegerType`, `BooleanType`,
`TextType`, `EnumType`, `ListType`, and `MappingType`. A `RecordType` can be added when the first
structured premise arrives; the current `individual_impact` mapping needs only `MappingType`.

The definitions live in `morals/philosophy/contracts.py` as module-level constants and one immutable
`PREMISE_DEFINITIONS` mapping. Engines import the definition objects, not a string lookup. That is
what prevents accidental reuse: an engine cannot share a premise merely by naming a dataclass field
the same way. It has to bind to the definition. Binding to the object is an authoring convenience;
composition compares compatibility signatures, not object identity (section 5.7).

The initial definitions are the 18 current leaves. For example:

```python
PREMISE_SOCIETAL_TRUST_CHANGE = PremiseDefinition(
	key="cooperative_outcome.societal_trust_change",
	title="Societal trust change",
	description="How much the action changes trust in society; positive strengthens it.",
	semantics=(
		"A signed integer supplied by the case author. It is a proxy, not a measurement "
		"of justice or of a contract. Engines that read it must state their interpretation."
	),
	semantics_id="shared.societal_trust_change.v1",
	owner="shared",
	value_type=IntegerType(),
	domain_note="Any integer; the engines currently use only thresholds and signs.",
)
```

The contract is public and versioned. `PREMISE_CONTRACT_VERSION = "1"` names the shape of the
contract itself; each definition has a `version` for its own evolution.

### 5.2 The three requirement categories, kept apart

The research page uses three categories. The contract encodes two and leaves the third to 0.7.

- **Premises an engine could potentially use** — every binding in the engine's contract. The manifest
  publishes this as `may_read`.
- **Premises required for a conventional complete evaluation** — the subset that must be exact
  before the engine is called. In 0.6 every current binding is required, so `required_for_complete`
  equals `may_read`. The two lists are still published separately. The Utilitarian example shows why
  they can diverge later: `net_flourishing` is only consulted when discounted utility is exactly
  zero, but a conventional complete evaluation still needs it because the engine's rule may reach
  that branch.
- **Premises sufficient to determine a particular verdict** — *not* part of the static contract.
  This is an algorithmic result about the rule and a particular case. The Kantian rule `a or b`
  makes `{contradiction_in_will: true}` sufficient for `IMPERMISSIBLE`, but the static contract
  still lists both leaves as required for a complete evaluation. 0.7's sufficiency layer computes
  the sufficient sets; 0.6 must not conflate the two.

The Python API stores **one** binding list per engine. `required_for_complete` is a derived property,
not a second list, so the two cannot drift. The manifest publishes both arrays because a caller needs
the distinction; in 0.6 they are equal for every built-in engine.

The manifest JSON for an engine therefore contains `may_read`, `required_for_complete`, and a note:

```json
{
  "engine_id": "utilitarian",
  "display_name": "Utilitarian",
  "version": "1",
  "may_read": [
    "consequences.net_utility",
    "consequences.time_horizon",
    "consequences.net_flourishing"
  ],
  "required_for_complete": [
    "consequences.net_utility",
    "consequences.time_horizon",
    "consequences.net_flourishing"
  ],
  "sufficiency": "not computed by this contract; see the 0.7 reasoning layer"
}
```

### 5.3 `PremiseBinding` and `EngineContract`

```python
@dataclass(frozen=True)
class PremiseBinding:
	definition: PremiseDefinition
	field_name: str          # the field in the engine's premise view
	interpretation: str      # how this engine reads the shared premise


@dataclass(frozen=True)
class EngineContract:
	engine_id: str           # stable machine identity, e.g. "ethics_of_care"
	display_name: str        # current public result key, e.g. "Ethics of Care"
	version: str             # this engine's contract version
	verdict_type: type[PhilosophicalMoralValue]
	bindings: tuple[PremiseBinding, ...]

	@property
	def may_read(self) -> tuple[PremiseDefinition, ...]:
		return tuple(binding.definition for binding in self.bindings)

	@property
	def required_for_complete(self) -> tuple[PremiseDefinition, ...]:
		# 0.6: every binding is required. 0.7 may make a binding conditional.
		return self.may_read
```

A test asserts that the `field_name` set matches the dataclass fields exactly, that the dataclass
field types agree with the definitions' value types, and that every definition key is unique. The
builder is generic:

```python
def build_premise_view(contract: EngineContract, case: AssessedCase) -> P:
	readiness = case.readiness(contract)
	if not readiness.ready:
		raise PremisesNotReady(readiness)
	values = {
		binding.field_name: case.exact(binding.definition.key)
		for binding in contract.bindings
	}
	return contract.premise_type(**values)
```

`PremisesNotReady` is an internal control-flow signal; the runner checks readiness first and builds
an undetermined decision without calling the engine. The exception exists so a programming mistake
cannot silently call an engine with a partial view.

### 5.4 Shared versus tradition-specific ownership

`owner` is `"shared"` for the current cross-tradition leaves and an engine ID for a leaf that only
one engine reads (for example `"kantian"`, `"rossian"`, `"nietzschean"`, `"ethics_of_care"`). It is
descriptive, not enforced by the type system. The manifest shows `required_by` per premise so a
caller can see the sharing.

The recommendation for 0.6 is to keep the current 18 keys and make every interpretation explicit.
This preserves every case and verdict. The contract is the migration mechanism for a later split:
an engine can bind to a new definition without changing another engine. Section 15 assigns that
split to 0.8, where it belongs with philosophical review.

### 5.5 Sharing table for the current leaves

The full table is in section 1.3. The design rule is:

- Share a leaf only when the *supplied value* is the same operational quantity and the difference is
  in how an engine interprets it. Record that interpretation in the binding.
- If two engines need genuinely different quantities (a distribution versus a scalar, a directed
  care relation versus an undirected relationship list, a maxim versus a maxim-like description),
  declare different definitions even if the current code happens to use one field.
- A profile composition that finds the same key with a different compatibility signature (version,
  value type, admissible domain, or owner) raises `PremiseContractConflict`. It never merges
  silently. Different Python objects with equal signatures are compatible.

### 5.6 Applying conditions

The contract has room for applicability conditions, but 0.6 does not implement a condition language.
The `AssessmentKind.INAPPLICABLE` entry lets a caller say a premise does not apply to the scenario.
An engine that requires an inapplicable premise is undetermined in 0.6, with the reason recorded.
0.7 can add an optional `applies_when` declaration on a binding, expressed as a small predicate over
the case; the runner would then treat the premise as not required when the predicate is false. That
is a reasoning feature, not a 0.6 feature.

### 5.7 Premise identity, compatibility, and immutability

A premise definition's identity is not its Python object identity. Two independently constructed
definitions are compatible when their machine-checkable compatibility fields agree:

- stable `key`;
- definition `version`;
- `value_type` (structural equality, not object identity);
- `domain_constraint` (structural equality; `None` means the full value type);
- `owner`.

`PremiseDefinition.compatibility_signature()` returns these fields in a comparable form.
`compose_engine_contracts` merges definitions with equal signatures and equal declared semantics,
and raises `PremiseContractConflict` with the engine IDs and the differing fields otherwise. A
different object that carries the same signature and semantics is compatible. A familiar key alone
is not enough; a conflicting definition never merges silently.

The declared semantic agreement is checked through the stable `semantics_id`, not through the prose
`semantics` string. `semantics_id` is a machine-readable identity for the declared meaning (for
example `"shared.net_flourishing.v1"`); `semantics` is the human-readable explanation. Composition
requires both the compatibility signature and the `semantics_id` to agree. Two definitions with the
same prose but different `semantics_id` conflict; two definitions with the same `semantics_id` and
different prose are a documentation inconsistency for review, not a merge failure. Matching
descriptive strings are not a machine proof of philosophical equivalence, and the design does not
treat them as one. The machine-checkable fields prevent accidental type/domain/version/semantic
merges; the prose is for the human review that decides whether the sharing is philosophically
justified.

**Deep immutability is required.** A frozen dataclass with a mutable list or dict field is not
immutable. The implementation must make these guarantees:

- Assessment values and nested collections use tuples or read-only mappings. `AssessedCase` copies
  supplied collections into immutable forms at construction.
- Legacy list and mapping conversion preserves order and multiplicity. In particular, the Ethics of
  Care engine's floating-point accumulation over `relationships_affected` is order-sensitive at a
  boundary; the conversion must not sort, deduplicate, or otherwise "fix" the order. That is an
  existing numerical limitation, not a philosophical claim.
- Cached profile contracts, premise definitions, and assessment documents are immutable objects.
  Registering a custom definition copies it and its nested collections; a later mutation of the
  caller's list cannot change a cached contract.
- A returned `ProfileResult`, `EngineDecision`, and consistency scope expose tuples or read-only
  mappings, not mutable internal lists. A caller cannot invalidate a cached result by editing it.
- `ValueSet` stores a tuple; `IntegerRange` stores ints; `Assessment.reason` is a string.

**Validation at construction.** The value-type descriptor and `__post_init__` enforce:

- integer fields reject `bool` (a `bool` is an `int` subclass in Python) and non-integers;
- enum fields reject names that are not members and convert names at the JSON boundary;
- constraint kinds match the value type (`IntegerRange` for integers; `ValueSet` for scalar/enum
  types), and the constraint has a non-empty admissible set;
- an empty `ValueSet` or an inverted `IntegerRange` is an **inconsistent** input and a validation
  error, not a valid non-exact assessment;
- a valid non-exact constraint (for example `IntegerRange(maximum=-1)`) is `CONSTRAINED` and yields
  `UNDETERMINED` in 0.6.

The contract does not impose an artificial integer bound: an `IntegerRange` may use any Python
`int`. It also does not promise that every mathematical integer can be evaluated by the existing
numerical rules, which use floating-point arithmetic. Enormous values may raise or overflow; the CLI
already reports `ArithmeticError` cleanly. Preserve those limitations and document them; do not
change the philosophical arithmetic to satisfy a constraint experiment.

---

## 6. Assessment semantics: unknown, neutral, defaulted, inapplicable

### 6.1 The representation

An `AssessedCase` stores only entries the caller supplied. There is no default-filled premise object
inside it.

```python
class AssessmentKind(Enum):
	EXACT = auto()
	CONSTRAINED = auto()
	INAPPLICABLE = auto()


class AssessmentSource(Enum):
	SUPPLIED = auto()
	CONVERTED = auto()


@dataclass(frozen=True)
class Assessment(Generic[T]):
	kind: AssessmentKind
	value: Optional[T] = None
	constraint: Optional[PremiseConstraint[T]] = None
	reason: Optional[str] = None
	source: AssessmentSource = AssessmentSource.SUPPLIED
```

The factory methods enforce the shape:

```python
Assessment.exact(0)                          # assessed neutral, for an integer premise
Assessment.exact(False)                      # assessed false, for a boolean premise
Assessment.constrained(IntegerRange(maximum=-1))
Assessment.inapplicable("No institutional distribution in this scenario.")
```

**Absence is unknown.** If a key is not in the case, the premise is unconstrained; every value in
its domain is an admissible completion. This is the set-of-completions view the research recommends,
not a special "unknown value" that could leak into arithmetic.

**An explicitly neutral premise is an assessed value, not a neutral verdict.** For example,
`cooperative_outcome.societal_trust_change = 0` is an assessed neutral integer; the Rawlsian rule
still returns `JUST`, whose core is `GOOD`. A neutral verdict is a result of an engine's rule, an
undetermined result is not a verdict at all, and an exact neutral premise is neither. Section 6.3
keeps the three separate.

This representation deliberately chooses a tagged union over fully orthogonal fields. An
inapplicable premise cannot also carry a value; an exact premise cannot also carry a constraint.
The factories are the readable constructors, and `Assessment.__post_init__` enforces the same
invariants for any caller who builds the dataclass directly:

- `EXACT`: `value` is present; `constraint` and `reason` are absent.
- `CONSTRAINED`: `constraint` is present; `value` and `reason` are absent.
- `INAPPLICABLE`: a non-empty `reason` is present; `value` and `constraint` are absent.

Invalid combinations raise `ValueError` at construction, as the project's frozen dataclasses already
do. The claim is "invalid states are rejected," not "invalid states are unrepresentable"; a single
frozen dataclass with `__post_init__` is the simpler, more readable choice than three subclasses.
Provenance is orthogonal (`source`) and is used for display and audit; evaluation does not consult
it. Neutral is a value (`Assessment.exact(0)` for an integer, `Assessment.exact(SomeEnum.NEUTRAL)`
where the enum has a neutral member). A boolean premise has no neutral value; there is no honest way
to say "explicitly neutral" about a boolean, so the model does not pretend otherwise.

### 6.2 The full state table

| Concept | Representation | Effect on a selected engine |
| --- | --- | --- |
| Unknown / unassessed | key absent from `AssessedCase` | required premise → `UNDETERMINED`, reason `missing`; never a default |
| Explicitly assessed | `Assessment.exact(value)` | used as the premise value |
| Explicitly neutral | `Assessment.exact(neutral_value)` where the type permits | used as a neutral value; distinct from unknown |
| Defaulted | not represented in `AssessedCase`; `MoralContext` defaults are complete-case values | compatibility path only; documented as such |
| Inapplicable | `Assessment.inapplicable(reason)` | required premise → `UNDETERMINED`, reason `inapplicable` |
| Invalid | validation error before evaluation | no verdict; errors name the premise and expected type |
| Inconsistent | a future cross-premise consistency check | no verdict; a reported consistency finding, not a type error |
| Partially constrained | `Assessment.constrained(IntegerRange(...))` or `ValueSet(...)` | 0.6: `UNDETERMINED`, reason `constrained`; 0.7: sufficiency may determine a verdict |

The distinction the current code loses is now structural: an empty `MoralContext()` and a
`MoralContext` with explicitly zero values are the same object; an empty `AssessedCase` and a case
with `Assessment.exact(0)` entries are different objects with different evaluation outcomes.

### 6.3 Invalid versus undetermined versus a neutral verdict

These must never collapse into one another:

- **Invalid input** is a validation failure before any engine runs. The caller gets every error at
  once, as `validate_case` already does.
- **Undetermined** is a selected engine whose required premises are missing, constrained, or
  inapplicable. It has a status and a list of premise keys. It is not a verdict.
- **Neutral** is a determined verdict whose core is `MoralValue.NEUTRAL` (for example Rossian
  `CONFLICTING`, Utilitarian `NEUTRAL`, Care `NEUTRAL`). It is a result of the engine's rule, not a
  statement that information was missing.
- **Invalid or inconsistent** cross-premise relationships (for example a `self_collapse` that
  contradicts the action description) are not type validation. They are a future consistency
  feature and must not be invented in 0.6.

### 6.4 Constraints in 0.6

The design stores and validates two constraint forms:

```python
@dataclass(frozen=True)
class IntegerRange:
	minimum: Optional[int] = None
	maximum: Optional[int] = None

	def __post_init__(self) -> None:
		if self.minimum is not None and self.maximum is not None and self.minimum > self.maximum:
			raise ValueError("IntegerRange minimum must not exceed maximum")


@dataclass(frozen=True)
class ValueSet(Generic[T]):
	values: tuple[T, ...]

	def __post_init__(self) -> None:
		if not self.values:
			raise ValueError("ValueSet must contain at least one value")
```

`IntegerRange` covers intervals, thresholds, and sign constraints (`maximum=-1` means negative,
`minimum=0` means non-negative). `ValueSet` covers a finite set of admissible values. A constraint
is valid only when the premise's value type supports it: `IntegerRange` for integers, `ValueSet` for
scalar and enum types. `ListType` and `MappingType` constraints are out of scope.

An empty or inverted constraint has no admissible completion. The research page calls that
**inconsistent**, which is a validation error, not an undetermined verdict. `validate_assessment_document`
rejects it with the premise key and the constraint. A constraint that is merely non-exact — for
example `IntegerRange(maximum=-1)` — is valid and produces `UNDETERMINED` in 0.6.

0.6 does **not** decide a verdict from a constraint. If a required premise is constrained, the
engine is undetermined. This is the honest 0.6 boundary and the direct input to 0.7's sufficiency
layer. No solver is needed to store or validate these values.

Storing an admissible value set rather than only a point value follows the non-binary-feature
explanation literature (Ji and Darwiche, JELIA 2023): a premise's constraint is the set of values
that still permits the decision, and a point assignment is the singleton case. The design stores the
set; it does not yet compute explanations. The library note is in
`docs/research/bibliography.md`.

### 6.5 Defaults and the compatibility path

`MoralContext` keeps its current defaults. It is a complete-case type: constructing it with defaults
is an assertion that those are the values, not a statement that they were unassessed. The new
`AssessedCase.from_context(context)` converts every leaf to an exact entry and marks the source as
`CONVERTED` for display purposes. The evaluation outcome is identical to today's default-profile
outcome, which is the regression requirement.

The conversion happens **once per run**, not once per engine. `run_engines` converts the context to
an `AssessedCase` — or to a lightweight complete-case source implementing the same exact-lookup
protocol — and delegates to the same core as `run_case`. A direct `engine.evaluate(action, context)`
call builds only that engine's small premise view from the context; it does not build a full
assessment. Building 18 bare `Assessment` objects eight times measures about 19 µs; one bare
construction measures about 2.4 µs. A full `AssessedCase.from_context` conversion — extraction,
enum conversion, freezing, and validation — measured about 23 µs in milestone 1. The one-conversion
rule is a correctness and performance requirement, not an optimization detail. The runner should use
one conversion or a lightweight complete-case source, never a full conversion per engine.

`build_case_template()` stays as it is for version 1. An assessment template contains no fabricated
values: it is an empty `premises` object plus the profile's required keys printed by the CLI. The
user must assess them.

---

## 7. Engine contracts, selection, and independent execution

### 7.1 Immutable default registry and stable identities

```python
@dataclass(frozen=True)
class EngineRegistration:
	contract: EngineContract
	implementation_id: str
	engine_factory: Callable[[], MoralEngine]
	canonical: bool = True


DEFAULT_ENGINE_REGISTRY: tuple[EngineRegistration, ...] = (
	EngineRegistration(
		KANTIAN_CONTRACT,
		"morals.philosophy.traditions.kantian:KantianEngine",
		KantianEngine,
	),
	EngineRegistration(
		UTILITARIAN_CONTRACT,
		"morals.philosophy.traditions.utilitarian:UtilitarianEngine",
		UtilitarianEngine,
	),
	# ... the other six canonical registrations ...
)
```

The registry stores registration descriptors, not live shared engine instances. A runner creates
its own engine instance from the factory (or receives a custom instance at registration), so a
stateful custom engine cannot leak into another runner or the default registry. The canonical
entries are stateless by contract, but the lifecycle rule still keeps instance ownership explicit.

The tuples are ordered and immutable. `MoralEngineRunner.engines` remains a read-only mapping for
compatibility; the instance copies it into a per-runner dictionary, and `register_engine` mutates
only that dictionary. This removes the mutable class-level state without breaking the documented
attribute.

Each engine has two identities:

- `engine_id`: stable, lowercase, snake case (`"ethics_of_care"`). Used for selection, manifests,
  profile documents, and custom engines.
- `display_name`: the current result key (`"Ethics of Care"`). It is already a compatibility
  promise, so it does not change. The v1 result document keeps using it. New documents include both.

Selection accepts either an ID or an exact display name. Repeated tokens are deduplicated
deterministically, including a token supplied once by stable ID and once by display name. Unknown
tokens produce an error listing the available IDs. The output order is always the registry order,
never the caller's order, so a set of selected engines has one deterministic result order. Custom
engines are appended in registration order.

The runner rejects an empty selection, an unknown identity, an ambiguous identity (a token that
maps to more than one registered engine), a duplicate registration by ID or display name, and a
conflicting contract. Repeated selection tokens are not an error; they are the same engine named
twice.

**Engine instances, contracts, and implementations are different identities.** An immutable registry
tuple does not make an engine instance immutable. The built-in engines are stateless and share one
instance per runner; the default registry only holds references. A custom engine is owned by the
runner that registered it; it is not copied into the default registry or into another runner. A
custom engine that maintains state is the caller's responsibility, and the runner does not promise
thread safety for it. Registration copies the reference into the instance registry; `runner.select`
changes only the profile, not the registry.

`engine_id` names the engine identity, the contract's `version` and compatibility signature name the
contract identity, and `EngineRegistration.implementation_id` plus the engine source revision name
the implementation identity. A custom engine that reuses a canonical ID or display name is rejected
at registration; it cannot silently stand in for a canonical engine. Custom registrations carry
`canonical=False`. The canonical consistency checks refer to the canonical registrations, not merely
to a familiar string. A selected profile records the engine ID, contract version, implementation ID,
and canonical flag so a reader can tell which implementation ran.

### 7.2 Engine contract and typed premise view

An engine author writes a frozen dataclass with only the fields the engine reads, a contract, and
one method:

```python
@dataclass(frozen=True)
class RawlsianPremises:
	societal_trust_change: int


RAWLSIAN_CONTRACT = EngineContract(
	engine_id="rawlsian",
	display_name="Rawlsian",
	version="1",
	premise_type=RawlsianPremises,
	verdict_type=RawlsianMoralValue,
	bindings=(
		PremiseBinding(
			definition=PREMISE_SOCIETAL_TRUST_CHANGE,
			field_name="societal_trust_change",
			interpretation=(
				"A negative change is treated as unjust; the integer is a proxy for "
				"justice, not a measurement of it."
			),
		),
	),
)


class RawlsianEngine(MoralEngine[RawlsianPremises, RawlsianMoralValue]):
	contract = RAWLSIAN_CONTRACT

	def evaluate_case(self, action: str, premises: RawlsianPremises) -> RawlsianMoralValue:
		if premises.societal_trust_change < 0:
			return RawlsianMoralValue.UNJUST
		return RawlsianMoralValue.JUST
```

The existing `evaluate(action, context)` stays as a default method on `MoralEngine`:

```python
class MoralEngine(Generic[P, V]):
	contract: ClassVar[EngineContract]

	def evaluate_case(self, action: str, premises: P) -> V:
		raise NotImplementedError("Each engine implements evaluate_case()")

	def evaluate(self, action: str, context: MoralContext) -> V:
		"""Complete-context compatibility path. Build only this engine's view."""
		return self.evaluate_case(action, self.contract.premise_from_context(context))
```

`EngineContract` is non-generic data. The engine's typed premise view is carried by the
`evaluate_case` annotation in milestone 2; the contract does not put class type variables inside a
`ClassVar`, which strict mypy rejects. Milestone 1 keeps the contract data-only and adds the typed
view when the engines migrate.
`EngineContract.premise_from_context(context)` extracts only the bound premise values from the
complete context, validates them, and constructs the small premise view. It does not build an
`AssessedCase` or touch leaves the engine does not read. This preserves direct calls such as
`RawlsianEngine().evaluate("probe", context)` and the research probe without the per-engine
conversion cost. An engine whose contract includes premises outside the v1 `MoralContext` must be
called through `evaluate_case`; the complete-context convenience method raises a specific error
rather than inventing a value.

A legacy custom engine that overrides only `evaluate(action, context)` is detected by the runner
(no contract, or `evaluate_case` not overridden). The runner builds a complete `MoralContext` from
the case only when every v1 leaf is exact; otherwise the legacy engine is undetermined with a clear
reason. This is a small migration adapter, not a parallel architecture. The add-a-framework guide is
updated to the new interface; the adapter is documented for old engines.

`EthicsOfCareEngineBasic` remains exported and deprecated. It is not in the default registry and
uses the legacy path. Removing it is a 1.0 decision.

### 7.3 Runner API

```python
runner = MoralEngineRunner()                          # default eight
runner = MoralEngineRunner(select=["kantian", "rawlsian"])
runner = MoralEngineRunner(engines=custom_registry)   # custom registry, default selection
runner = MoralEngineRunner(engines=custom_registry, select=["my_engine"])

legacy = runner.run_engines("case", context)          # v1 complete-case adapter, unchanged shape
profile = runner.run_case("case", assessed_case)      # new path, status-aware
runner.select(["rawlsian"])                           # change the profile on this runner
```

`engines` is the runner's registry; `select` is its profile. Supplying both is allowed, which is how
a custom engine is registered and then selected without a second constructor. `runner.select`
validates IDs against the instance registry and replaces the profile; it does not mutate the default
registry. `run_case` is the single evaluation core. `run_engines` converts the complete context to an
`AssessedCase` **once**, calls `run_case`, and converts the determined decisions to the legacy
`dict[str, EngineResult]`. There is no second evaluation loop and no per-engine context conversion.
The default profile produces exactly today's results. For a subset, `run_engines` returns only the
selected engines and no longer raises. If a selected engine is undetermined (which cannot happen for
a complete context), `run_engines` raises a specific error rather than fabricating a verdict; callers
that need statuses use `run_case`.

`build_result_document` keeps its existing complete-result shape for the default profile and rejects
a non-default profile with a specific error; a selected or partial run uses
`build_profile_result_document`. This prevents a complete result document from silently omitting
engines. The compatibility facade contains no second philosophical rule: it is an adapter over the
same `run_case` core, and any verdict change goes through the one engine implementation.

`run_case` returns a `ProfileResult`:

```python
@dataclass(frozen=True)
class ProfileResult:
	label: str          # case.label
	action: str         # the text supplied to the engines
	profile: ProfileContract
	registrations: tuple[EngineRegistration, ...]
	decisions: tuple[EngineDecision, ...]
	consistency_notes: tuple[ConsistencyNote, ...]
	consistency_scope: ConsistencyScope
	case: AssessedCase
```

`ProfileContract` is the composed, discovered view of a selected profile:

```python
@dataclass(frozen=True)
class ProfilePremise:
	definition: PremiseDefinition
	required_by: tuple[str, ...]             # engine IDs, registry order
	interpretations: Mapping[str, str]       # engine ID -> its reading of the premise


@dataclass(frozen=True)
class ProfileContract:
	engine_ids: tuple[str, ...]              # registry order
	engines: tuple[EngineContract, ...]
	premises: tuple[ProfilePremise, ...]     # deduplicated, stable order
```

`EngineDecision` is either determined or undetermined:

```python
class DecisionStatus(Enum):
	DETERMINED = auto()
	UNDETERMINED = auto()


@dataclass(frozen=True)
class EngineDecision:
	engine_id: str
	display_name: str
	status: DecisionStatus
	value: Optional[PhilosophicalMoralValue] = None
	missing: tuple[str, ...] = ()
	constrained: tuple[str, ...] = ()
	inapplicable: tuple[str, ...] = ()
```

There is no `value_str` of `"Undetermined"` that could be mistaken for a verdict. The status is a
separate field; the document and text renderer keep it separate.

### 7.4 Readiness and evaluation order

For each selected engine, in registry order:

1. `readiness(engine.contract, case)` collects missing, constrained, and inapplicable required keys
   in the contract's binding order.
2. If not ready, produce an `EngineDecision` with `UNDETERMINED` and the lists. Do not call the
   engine.
3. If ready, build the typed premise view and call `evaluate_case`.
4. Record the determined verdict.

This is O(selected engines × required premises) and does not evaluate unrelated engines. It also
means a partial case can evaluate the Rawlsian engine with one integer while every other engine is
not selected and therefore not assessed.

### 7.5 Custom engines and validation

A custom engine subclasses `MoralEngine[P, V]`, sets `contract`, and implements `evaluate_case`. Its
premise definitions can be new. The Python API accepts the runner's registrations when composing a
profile and when generating a schema; no global registry mutation is required. `build_assessment_schema`
and `validate_assessment_document` take an optional explicit definition set or profile contract, defaulting to
the built-in `PREMISE_DEFINITIONS`; a custom key is therefore valid when its contract is passed, not
silently rejected by `additionalProperties: false`. Register the engine on the runner, then select it
(`MoralEngineRunner(engines=..., select=[...])` or `runner.select(...)`). The CLI discovers the eight
built-ins only in 0.6. Plugin discovery is out of scope.

Validation happens at four levels:

1. The assessment document schema validates every entry's shape and value type.
2. `AssessedCase.from_entries` validates against the `PremiseDefinition`s, naming the key and the
   expected type.
3. `readiness` checks whether the selected engine's required premises are exact.
4. The premise view's `__post_init__` repeats the type checks at the boundary, so a custom builder
   cannot bypass them.

---

## 8. Decision rules and the 0.7 reasoning layer

### 8.1 The rule stays ordinary Python

The engine method is the single authoritative implementation of the philosophical rule. The
requirement contract declares which premises it may read; it does not restate the rule. This is the
central answer to the duplicated-rule concern.

The manifest is authored, but it is not trusted blindly. Tests verify it:

- A static AST check finds every `premises.<field>` chain in each engine module and asserts it maps
  to a declared binding. In 0.6 the check asserts **equality** with the declared set, not a subset:
  an over-declared premise that forces an unnecessary undetermined result fails the test. An
  allow-list may document a deliberate future binding. This is the same technique the current
  research probe uses on `context.<chain>`.
- Branch-covering tests exercise every return value, and a behavioral test toggles each declared
  premise and asserts that some test context reaches a different branch. This catches a binding that
  is declared but never read.
- A test-only premise view with a recording `__getattribute__` catches an aliased read
  (`p = premises; p.field`) that the AST check cannot see. Engines are also written without aliasing
  the view; the test is the guard.
- A pinned manifest fixture (`tests/fixtures/premise_contract.json`) makes any contract change a
  reviewable diff. It pins machine fields only — engine IDs, names, versions, premise keys, value
  types, and bindings — not `description` or `semantics` prose, so a wording improvement does not
  churn the fixture.
- The engine revision hash includes the contract and assessment modules, so an audit record names
  the exact contract that produced its verdicts.

This is a declarative *contract*, not a declarative *rule language*. The rule remains readable
Python, which is the project's teaching material.

### 8.2 How 0.7 can use the same implementation

0.7 should treat the engine function as the authoritative predicate and derive sufficiency and
explanations from it, rather than reimplementing the rule in a second table:

1. **Finite-domain enumeration as the exact reference.** For each engine, enumerate the admissible
   completions of the unknown premises on a **declared finite domain** and collect the verdicts.
   This is exact for that declared domain, simple, and cannot diverge from the engine. It is the
   first 0.7 algorithm, and its limits must be stated: booleans, bounded integers, finite enums,
   and bounded lists are enumerable; the Ethics of Care engine's free-text `action_description` and
   unbounded lists or mappings are not. The first 0.7 version marks those engines unsupported for
   exact sufficiency, or requires the caller to declare a finite abstraction. It must not call a
   sample "exact" just because the sample is convenient.
2. **A generic abstraction over the premise domains, where it is justified.** The Kantian `a or b`,
   the Contractualist `breach or t < 0`, and the Rawlsian `t < 0` admit short-circuit and interval
   reasoning. The preferred route is a small generic abstract-value layer (for example a three-valued
   or interval value that implements the comparisons the engine uses) applied to the **same** engine
   function, so there is still one rule. If that layer cannot execute the function faithfully, a
   per-engine encoded predicate is a second rule; it must be labeled as a derived artifact and
   verified against exhaustive enumeration on the finite domain, not presented as the same
   implementation. The design does not assume the generic layer will work for every engine.
3. **Decision-tree extraction and execution traces.** If explanation needs a minimal reason rather
   than a black-box enumeration, extract a decision tree over the premise thresholds from the same
   engine, then verify it against the **full declared finite domain or an independent held-out
   sample**, not the sample that produced it. The extracted tree is a derived artifact with a
   differential test, not a second hand-maintained rule.
4. **SMT and Isabelle remain independent verification.** The existing SMT-LIB encodings already
   prove the simple threshold rules over unbounded integers. They are a cross-check for 0.7
   algorithms, not a runtime dependency. A proof about an encoded rule is not a proof that the rule
   is philosophically faithful; the research page already says so.

**Abstract evaluation is a 0.7 research question, not an established capability.** Python control
flow requires a concrete truth value. An abstract value that answers "maybe" to a comparison does not
by itself make an ordinary `if` explore both branches; a generic abstract interpreter would need to
handle every operation the engine uses and to choose a sound merge at each branch. The design does
not assume that overloading comparisons solves this.

0.7 must keep three claims apart:

- **Exhaustive verification on a declared finite domain:** a proof for that domain, with the domain
  stated in the result.
- **Mathematical equivalence over a broader domain:** a proof, typically via an encoding or an
  interval/sign abstraction with a stated semantics, that covers values outside the finite sample.
- **Empirical agreement on a sample:** a test that found no counterexample. A held-out sample reduces
  the chance of overfitting but does not prove general equivalence.

The future algorithms library stays independent of the traditions where appropriate. Each algorithm
gets a mathematical problem statement, input/output contract, assumptions and admissible domains,
correctness properties, time and space complexity, limitations, worked examples, relevant
literature, and independent tests, including meaningful non-philosophical problems (a Boolean
circuit, a small threshold classifier, a finite constraint problem). There is no empty computation
hierarchy, no premature symbolic language, no general-purpose solver, and no decision-diagram
framework in 0.6. Z3, Isabelle, and SWI-Prolog remain optional research and verification instruments,
never runtime dependencies.

If, and only if, a concrete 0.7 need cannot be met by enumeration plus a small abstraction, the
maintainer can consider a minimal declarative predicate for threshold rules. That decision is not
part of 0.6. The 0.6 contract and typed views are the common read layer that makes such a step
possible without touching the engines' philosophical code. The 0.7 design must choose explicitly
between "one rule plus a generic abstraction" and "a derived encoding with a differential oracle";
it must not quietly maintain two hand-written rules.

### 8.3 What 0.6 deliberately does not do

- No sufficiency computation.
- No minimal sufficient sets.
- No contrastive explanations.
- No adaptive question selection.
- No partial evaluation of a rule with unknown values.
- No second rule representation.

0.6 reports *what is missing* and *why an engine is undetermined*. 0.7 reports *what the current
premises already settle and what could still change the verdict*.

---

## 9. Module and package organization

```text
morals/philosophy/
├── premises.py          existing value objects, enums, and MoralContext compatibility
├── assessment.py        Assessment, PremiseConstraint, AssessedCase, readiness
├── contracts.py         PremiseDefinition, value type descriptors, bindings,
│                        EngineContract, ProfileContract, composition, definitions
├── consistency.py       ConsistencyCheck, ConsistencyNote, ConsistencyScope, default checks
├── engine.py            EngineResult, EngineDecision, MoralEngine base
├── registry.py          immutable default registry, identity resolution
├── runner.py            MoralEngineRunner, run_engines, run_case, ProfileResult
└── traditions/
    ├── kantian.py       KantianPremises + contract + engine
    ├── utilitarian.py   UtilitarianPremises + contract + engine
    ├── aristotelian.py  ...
    ├── contractualist.py
    ├── rossian.py
    ├── nietzschean.py
    ├── ethics_of_care.py
    └── rawlsian.py

morals/adapters/
├── assessment.py        assessment document parse/serialize/validate
├── schema.py            existing v1 schema unchanged; assessment schema generated from contracts
├── results.py           existing v1 result document unchanged; ProfileResult document
├── comparison.py        v1 unchanged; selection-aware follow-on
├── sweep.py             v1 unchanged; selection-aware follow-on
├── batch.py             v1 unchanged; selection-aware follow-on
├── serialization.py     existing v1 context I/O unchanged
└── revision.py          add every module that can change the premises an engine sees

morals/computation/      introduced in 0.7 with the first concrete algorithm
```

The philosophy layer still imports nothing from the application, adapters, or CLI. `contracts.py`
imports only `premises.py` and `values.py`. Engine modules import `contracts.py` and `base.py`;
`registry.py` imports the engines; `runner.py` imports the registry, contracts, assessment, and
consistency. No cycles.

**Milestone 2 implementation note.** The eight canonical contracts remain in `contracts.py`, and the
eight view dataclasses live together in `philosophy/premise_views.py`, rather than one file per
tradition. This keeps the contract data layer importable by `engine.py` without a cycle and gives
each engine one obvious place to find its view type. `contracts.py` now imports `premise_views.py`
in addition to `premises.py` and `values.py`; `premise_views.py` imports only `premises.py`.

The `morals/computation/` package is intentionally absent in 0.6. A generic sufficiency algorithm
should not need to know who Kant or Rawls was, but there is no concrete algorithm yet. Creating an
empty hierarchy would be speculative. The first 0.7 algorithm creates the package with a README, a
mathematical problem statement, input/output contracts, assumptions, correctness properties,
complexity, limitations, worked examples, literature, and independent tests.

---

## 10. Public interfaces, serialization, schema, and audit

### 10.1 New public names

The package root adds:

- `EngineContract`, `PremiseDefinition`, `PremiseBinding`, `ProfileContract`
- `AssessedCase`, `Assessment`, `AssessmentKind`, `AssessmentSource`
- `IntegerRange`, `ValueSet`
- `EngineDecision`, `DecisionStatus`, `ProfileResult`
- `ConsistencyNote`, `ConsistencyScope`, `SkippedCheck`
- `builtin_engine_contract`, `builtin_engine_contracts`, `compose_engine_contracts`
- `build_assessment_schema`, `validate_assessment_document`
- `validate_assessment_for` is the later selected-profile readiness check, not part of milestone 1.
- `build_profile_result_document`
- `ASSESSMENT_SCHEMA_VERSION`, `PROFILE_RESULT_SCHEMA_VERSION`,
  `PREMISE_CONTRACT_VERSION`

Existing names remain. `MoralContext`, the eight engine classes, `MoralEngineRunner`,
`EngineResult`, `MoralEngine`, the verdict enums, the complete-case schema functions, the complete
result document, the comparison/sweep/batch documents, the guardrail functions, and the bundled
case loaders keep their current behavior.

**Document families.** Each family has an explicit name, version, and discriminator:

| Family | Version constant | Discriminator |
| --- | --- | --- |
| Complete case input | `INPUT_SCHEMA_VERSION = "1"` | none; the existing nested document |
| Complete result | `RESULT_SCHEMA_VERSION = "1"` | none; the existing shape is unchanged |
| Assessment input | `ASSESSMENT_SCHEMA_VERSION = "1"` | `format: "objective-morality-assessment"`, `version: "1"` |
| Profile result | `PROFILE_RESULT_SCHEMA_VERSION = "1"` | `document: "profile-result"` |
| Comparison / sweep / batch | their existing `*_SCHEMA_VERSION = "1"` | none changed in 0.6 |

A consumer distinguishes the complete result from the profile result by the presence and value of
`document`. The complete result does not gain a discriminator. New families always carry one.

### 10.2 Assessment document (version 1 input)

The complete case format stays as it is: a nested document with all fields. The assessment document
is the partial form. It uses a flat `premises` map keyed by stable premise IDs, because the ID set is
what the contract discovers and because absence has a single meaning (unknown).

```json
{
  "format": "objective-morality-assessment",
  "version": "1",
  "label": "promise_to_friend",
  "premises": {
    "action_description": {
      "value": "I promised to cover a shift and left without arranging cover."
    },
    "universalized_result.self_collapse": {"value": false},
    "universalized_result.contradiction_in_will": {"value": true},
    "cooperative_outcome.societal_trust_change": {"value": -2}
  }
}
```

An entry is one of:

```json
{"value": true}
{"value": 0, "source": "supplied"}
{"constraint": {"kind": "integer_range", "maximum": -1}}
{"constraint": {"kind": "value_set", "values": ["SHORT", "MEDIUM"]}}
{"constraint": {"kind": "integer_range", "maximum": -1}, "source": "converted"}
{"inapplicable": "The scenario is not framed in Rossian duty terms."}
{"inapplicable": "No Rossian duty framing.", "source": "converted"}
```

`source` is optional on every form and defaults to `"supplied"`; when present it round-trips so
provenance is never lost. Absence is unknown. There is no `"status": "unknown"` entry; a redundant form would create two
representations of one state. The result document's assessment report lists the union of the
selected engines' required premises that are missing, constrained, or inapplicable; it does not
dump every known leaf. A caller can ask for a per-engine readiness report when it needs the
breakdown.

The assessment schema is generated from `PREMISE_DEFINITIONS` by default. `build_assessment_schema` accepts
an explicit definition set or a profile contract, so a custom engine's new keys are included rather
than rejected by `additionalProperties: false`. The top-level `premises` object has one property per
known key, so a typo is caught. Each entry is a `oneOf` exact/constrained/inapplicable, with the
exact value schema taken from the definition's value type. The schema does not mark every premise as
required: unknown is admissible in the document, and readiness is a per-engine evaluation question,
not a document-shape question.

`validate_assessment_document(data, definitions=...)` validates the document and every entry against its
definition. `validate_assessment_for(data, engine_ids, contracts=...)` is the later selected-profile
readiness check and additionally reports, per
selected engine, which required premises are missing, constrained, or inapplicable. The validator
validates directly against the definitions rather than rebuilding a JSON Schema on every call; the
schema builder is cached for external consumers.

The v1 `validate_case` and `build_case_schema` are unchanged. A cross-check test asserts that every
v1 leaf has a definition and that every definition with a v1 path maps to the same type, so the two
contracts cannot drift without a test failure.

### 10.3 Result documents

For the default complete profile, `build_result_document` keeps its existing version-1 shape and
`RESULT_SCHEMA_VERSION = "1"`. That document has no `document` discriminator and does not add one.
The new profile result document has `"document": "profile-result"` and its own
`PROFILE_RESULT_SCHEMA_VERSION = "1"`. A consumer distinguishes the two by the presence and value
of `document`: the complete result has the field absent; the profile result has
`"profile-result"`. Adding `--engine` therefore changes the document family explicitly, even though
both families use a `schema_version` of `"1"`. A selected or partial run uses
`build_profile_result_document`:

```json
{
  "schema_version": "1",
  "document": "profile-result",
  "action": "The action text supplied to the engines.",
  "case": {
    "name": "mixed",
    "assessment": {
      "format": "objective-morality-assessment",
      "version": "1",
      "premises": {
        "universalized_result.self_collapse": {"value": false, "source": "supplied"},
        "universalized_result.contradiction_in_will": {"value": true, "source": "supplied"},
        "cooperative_outcome.societal_trust_change": {"value": -2, "source": "supplied"}
      }
    },
    "readiness": {
      "kantian": {"ready": true},
      "ethics_of_care": {
        "ready": false,
        "missing": ["action_description", "trust_impact.impact_type", "..."]
      },
      "rawlsian": {"ready": true}
    }
  },
  "profile": {
    "engines": [
      {
        "id": "kantian",
        "name": "Kantian",
        "contract_version": "1",
        "implementation_id": "morals.philosophy.traditions.kantian:KantianEngine",
        "canonical": true
      },
      {
        "id": "ethics_of_care",
        "name": "Ethics of Care",
        "contract_version": "1",
        "implementation_id": "morals.philosophy.traditions.ethics_of_care:EthicsOfCareEngine",
        "canonical": true
      },
      {
        "id": "rawlsian",
        "name": "Rawlsian",
        "contract_version": "1",
        "implementation_id": "morals.philosophy.traditions.rawlsian:RawlsianEngine",
        "canonical": true
      }
    ]
  },
  "verdicts": {
    "Kantian": {
      "engine_id": "kantian",
      "status": "determined",
      "value": "Impermissible",
      "core": "BAD",
      "quality": "Fails the categorical imperative test ..."
    },
    "Ethics of Care": {
      "engine_id": "ethics_of_care",
      "status": "undetermined",
      "missing": ["action_description", "trust_impact.impact_type", "..."],
      "constrained": [],
      "inapplicable": []
    },
    "Rawlsian": {
      "engine_id": "rawlsian",
      "status": "determined",
      "value": "Unjust",
      "core": "BAD",
      "quality": "Creates or maintains unfair inequality (unjust)"
    }
  },
  "consistency": [],
  "consistency_scope": {
    "selected_engines": ["kantian", "ethics_of_care", "rawlsian"],
    "checks_run": [],
    "checks_skipped": [
      {
        "check_id": "kantian_contractualist_divergence",
        "reason": "engine_not_selected",
        "detail": "Contractualist"
      }
    ]
  },
  "engine": {
    "version": "0.6.0",
    "revision": "...",
    "premise_contract_version": "1"
  }
}
```

The top-level `action` is the exact text passed to the engines. The `case` block's `name` is the
case label; the two are distinct and both are preserved for audit, especially for custom or legacy
engines that read the action. The `case` block embeds the effective assessment document, including
the supplied values, constraints, and provenance. It is the reproduction input, not merely a list of
keys classified as assessed or missing. The `readiness` block is derived and names what each selected engine still
needs. The `profile` block records the engine ID, display name, contract version, implementation ID,
and canonical flag, so a reader can tell which contract and implementation produced the run.
The global `engine.revision` covers the source; the profile covers the selection.

The determined entry keeps the complete result document's keys `value`, `core`, and `quality`, so a
consumer that already understands a verdict does not need a new vocabulary. The undetermined entry
has no `value` and no `core`; it cannot be mistaken for `NEUTRAL`. Engines are never silently
omitted: every selected engine has an entry, determined or undetermined.

### 10.4 Audit and replay

`AuditRecord` gains an optional `profile` field containing the selected engine IDs. The default
profile omits it, so a v1 record keeps its shape. Replay uses the recorded profile when present and
the default eight otherwise. A record written by a selected profile replays that profile, not all
eight. If a recorded profile names an engine that is not available in the current registry, replay
reports a specific error; it never silently substitutes the default eight.

0.6 guardrail records continue to use complete `MoralContext` premises. Partial audit records are a
0.7 decision: a partial record needs a new audit schema version and a clear statement that an
undetermined verdict was part of the decision. The guardrail API already requires a `MoralContext`,
so this is not a silent gap.

Old records still replay, but their metadata will not match. The engine revision changes in 0.6, so
`engine_revision_matches` will be false for a 0.5 record. The default replay behavior must not be
weakened: `morals replay` remains strict by default and exits `1` unless the record reproduces its
verdicts, decision, profile, policy version, package version, engine revision, and contract
identities. An explicitly named opt-in mode, `--allow-semantic-match`, accepts a semantic match with
metadata drift and prints a warning.

The report distinguishes four outcomes:

- **Strict match:** verdicts, decision, recorded profile, policy version, package version, engine
  revision, and contract identities all match. `all_match` remains this conjunction.
- **Semantic match with metadata drift:** verdicts, decision, recorded profile, and policy version
  match; package version, engine revision, or contract identity differs. This is the only case the
  opt-in accepts. A semantic match is not reproduction of the original implementation.
- **Semantic mismatch:** a verdict, the decision, the recorded profile, or the policy version
  differs. This fails in both modes.
- **Invalid or unsupported record:** the file cannot be parsed, the schema is invalid, or the
  recorded profile names an engine or implementation unavailable in the current registry. This fails with
  a specific error; it is never reported as a match.

A strict match is not cryptographic authentication of the historical record. Replay never rewrites
a stored record. A selected-profile record must contain every required version-2 metadata field with
its exact type: `engine.revision_scope`, `engine.revision_authentication`,
`engine.premise_contract_version`, `profile.engine_ids`, and each engine's `revision_covered`.
Missing or mistyped identity fields are rejected instead of defaulting to current values.

Contract-version drift and implementation availability are distinct. A changed contract version with
the same recorded canonical implementation ID is metadata drift and may be a semantic match. An
unregistered engine ID, a recorded custom implementation, or a different implementation ID is an
unavailable implementation: replay fails as unsupported and never substitutes the canonical
implementation. Recorded premises are validated with the strict case validator and must round-trip exactly through
`MoralContext` before conversion; permissive context defaults cannot turn a malformed record into a
valid assessment. The JSON report exposes `strict_match`, `semantic_match`, `metadata_match`, and the
field-level differences. A migration test asserts that a 0.5 record's verdicts match while its
metadata does not.

Selected-profile audit records use their own versioned audit contract: schema version `"2"` with a
`profile` block. A partial or custom profile must not alter an existing guardrail policy's semantics
without explicit authorization; the 0.6 guardrail records remain complete-case, and selection changes
which verdicts are recorded, not `decide_release`.

`engine_revision()` must include `assessment.py`, any assessment adapter that can change the
values an engine sees, and the contract/registry modules. `tests/test_revision.py` is updated to
require the full set. A separate `premise_contract_version` is recorded in the profile result and
audit documents; it tracks the input/manifest contract, while the revision tracks the code.

### 10.5 CLI

The default commands keep their current output. The new surfaces are:

```sh
morals engines                         # list IDs, names, versions, premise counts
morals engines -f json
morals requirements                    # full premise manifest
morals requirements --engine rawlsian  # one engine's may-read/required/semantics table
morals requirements --engine kantian --engine rawlsian -f json
morals run --case trolley_switch --engine kantian
morals run --engine rawlsian --engine ethics_of_care partial_case.json
morals validate partial_case.json --engine rawlsian
```

- `run` and `validate` accept `--engine` (repeatable or comma-separated). The default remains the
  full eight.
- `run` auto-detects an assessment document by its `format` and `version` fields. A document
  without those fields is a complete case (version 1). An assessment document is evaluated with
  the selected profile; undetermined engines are printed as `Undetermined — missing: ...`, never as
  a verdict.
- A `run` without `--engine` on a complete case emits the existing complete result document, which
  has no `document` discriminator. A `run` with `--engine`, or on an assessment document, emits the
  profile result with `"document": "profile-result"`. A consumer distinguishes the families by the
  presence and value of `document`; the complete result's shape is unchanged.
- The exit code is `0` for a valid evaluation even if some selected engines are undetermined; the
  document reports the status. A separate `--require-determined` flag can make undetermined results
  exit `1`, for callers that want a strict gate. Invalid input is still `1`; usage errors are `2`.
- `engines` gains IDs, contract versions, and premise counts. Its verdict values come from each
  contract's `verdict_type`, so the hard-coded `ENGINE_INFO` table in `reporting.py` is removed and
  a custom engine's values are discoverable. Its existing text shape is preserved where possible.
- `requirements` is the discovery command. Its JSON output is the versioned manifest from
  `ProfileContract.to_dict()`.
- `replay` remains strict by default: it exits `0` only on a strict match and `1` on semantic
  mismatch or an invalid/unsupported record. `--allow-semantic-match` opts in to accepting a
  semantic match with metadata drift, with a printed warning. This preserves the current default
  behavior and is documented in the CLI guide and `CHANGELOG.md`.
- In the first 0.6 CLI milestone, `compare`, `sweep`, and `batch` remain full-profile, complete-case
  commands. Milestone 6 adds selection-aware versions with new document schema versions, which avoids
  silently changing a v1 document shape.
- The text renderer is generalized to `1..n` selected engines. It shows a profile header, a
  determined/undetermined count, the scope of consistency checks when the profile is not the full
  eight, and a plain statement that undetermined is not neutral.

---

## 11. Worked examples

The examples use the proposed public API. They are concrete enough to assess what writing, reading,
extending, and using an engine would look like.

### 11.1 Kantian: two booleans, a complete evaluation, and the 0.7 gap

```python
@dataclass(frozen=True)
class KantianPremises:
	self_collapse: bool
	contradiction_in_will: bool


KANTIAN_CONTRACT = EngineContract(
	engine_id="kantian",
	display_name="Kantian",
	version="1",
	premise_type=KantianPremises,
	verdict_type=KantianMoralValue,
	bindings=(
		PremiseBinding(PREMISE_SELF_COLLAPSE, "self_collapse",
			"True when universal adoption would defeat the practice itself."),
		PremiseBinding(PREMISE_CONTRADICTION_IN_WILL, "contradiction_in_will",
			"True when a rational agent could not will universal adoption."),
	),
)


class KantianEngine(MoralEngine[KantianPremises, KantianMoralValue]):
	contract = KANTIAN_CONTRACT

	def evaluate_case(self, action: str, premises: KantianPremises) -> KantianMoralValue:
		if premises.self_collapse or premises.contradiction_in_will:
			return KantianMoralValue.IMPERMISSIBLE
		return KantianMoralValue.PERMISSIBLE
```

Complete assessment:

```python
case = AssessedCase.from_entries({
	"universalized_result.self_collapse": Assessment.exact(False),
	"universalized_result.contradiction_in_will": Assessment.exact(False),
})
result = MoralEngineRunner(select=["kantian"]).run_case("promise", case)
# Kantian: Permissible, core GOOD
```

Partial assessment:

```python
case = AssessedCase.from_entries({
	"universalized_result.contradiction_in_will": Assessment.exact(True),
})
result = MoralEngineRunner(select=["kantian"]).run_case("promise", case)
# 0.6: Kantian is UNDETERMINED; missing universalized_result.self_collapse.
# Why not IMPERMISSIBLE? The engine contract requires both premises for a complete
# evaluation, and 0.6 does not compute sufficiency. The result is honest, not wrong.
```

0.7 sufficiency report (not implemented in 0.6):

```text
Sufficient reasons for IMPERMISSIBLE:
  {universalized_result.self_collapse = true}
  {universalized_result.contradiction_in_will = true}
Sufficient for PERMISSIBLE:
  {universalized_result.self_collapse = false,
   universalized_result.contradiction_in_will = false}
```

This is the clearest illustration of the contract/sufficiency distinction: both bindings are
`required_for_complete`, but one true disjunct is sufficient for one verdict.

### 11.2 Rawlsian: discovering and supplying one integer

```python
contract = builtin_engine_contract("rawlsian")
for binding in contract.bindings:
	print(binding.definition.key, "|", binding.definition.description)
```

Output:

```text
cooperative_outcome.societal_trust_change | How much the action changes trust in society; positive strengthens it.
```

The caller supplies only that premise:

```python
case = AssessedCase.from_entries({
	"cooperative_outcome.societal_trust_change": Assessment.exact(-2),
})
result = MoralEngineRunner(select=["rawlsian"]).run_case("trust_loss", case)
# Rawlsian: Unjust, core BAD
```

A future reasoning layer can establish the same verdict from a negative-value constraint without an
exact integer:

```python
case = AssessedCase.from_entries({
	"cooperative_outcome.societal_trust_change": Assessment.constrained(
		IntegerRange(maximum=-1)
	),
})
# 0.6: Rawlsian UNDETERMINED; constrained premise.
# 0.7: every completion is negative, so UNJUST is determined.
```

The raw integer is not required in principle. The 0.6 contract says it is required for a complete
evaluation; 0.7 says the sign constraint is already sufficient for this verdict. Those are different
claims, and the design keeps them apart.

### 11.3 Utilitarian: arithmetic with a conditional branch

```python
@dataclass(frozen=True)
class UtilitarianPremises:
	net_utility: int
	time_horizon: TimeHorizon
	net_flourishing: int


UTILITARIAN_CONTRACT = EngineContract(
	engine_id="utilitarian",
	display_name="Utilitarian",
	version="1",
	premise_type=UtilitarianPremises,
	verdict_type=UtilitarianMoralValue,
	bindings=(
		PremiseBinding(PREMISE_NET_UTILITY, "net_utility",
			"Total well-being before time discounting."),
		PremiseBinding(PREMISE_TIME_HORIZON, "time_horizon",
			"Short, medium, or long horizon used by effective_utility()."),
		PremiseBinding(PREMISE_NET_FLOURISHING, "net_flourishing",
			"Fallback used when discounted utility is exactly zero."),
	),
)


class UtilitarianEngine(MoralEngine[UtilitarianPremises, UtilitarianMoralValue]):
	contract = UTILITARIAN_CONTRACT

	def evaluate_case(self, action: str, premises: UtilitarianPremises) -> UtilitarianMoralValue:
		net_value = effective_utility(premises.net_utility, premises.time_horizon)
		if net_value == 0:
			net_value = premises.net_flourishing
		if net_value > 0:
			return UtilitarianMoralValue.PERMISSIBLE
		if net_value < 0:
			return UtilitarianMoralValue.IMPERMISSIBLE
		return UtilitarianMoralValue.NEUTRAL
```

`effective_utility(net_utility, time_horizon)` is a module-level function with exactly the current
arithmetic (`1.0`, `0.8`, `0.6`, `int()` truncation). `Consequences.effective_utility()` delegates
to it, so direct callers and the method cannot diverge. The Utilitarian example shows a conditional
dependency: `net_flourishing` is read only when the discounted utility is zero. It is still listed
as required for a complete evaluation, because the engine's rule can reach that branch. A 0.7
sufficiency analysis can show it is irrelevant when `net_utility` is nonzero at the chosen horizon.

The current fallback and truncation are preserved exactly. Fixing them is a separate philosophical
workstream that must update the verdict fixture, add tests, and carry a MINOR increment.

### 11.4 Ethics of Care and Rossian: collections and more complex procedures

```python
@dataclass(frozen=True)
class CarePremises:
	action_description: str
	impact_type: tuple[RelationshipImpact, ...]
	relationships_affected: tuple[RelationshipType, ...]
	individual_impact: Mapping[ImpactSubject, int]
	net_flourishing: int


CARE_CONTRACT = EngineContract(
	engine_id="ethics_of_care",
	display_name="Ethics of Care",
	version="1",
	premise_type=CarePremises,
	verdict_type=CareMoralValue,
	bindings=(
		PremiseBinding(PREMISE_ACTION_DESCRIPTION, "action_description",
			"Free text; the engine reads care-related keywords from it."),
		PremiseBinding(PREMISE_IMPACT_TYPE, "impact_type",
			"How the action changes relationships."),
		PremiseBinding(PREMISE_RELATIONSHIPS_AFFECTED, "relationships_affected",
			"Which relationships the action touches; the engine weights them."),
		PremiseBinding(PREMISE_INDIVIDUAL_IMPACT, "individual_impact",
			"Per-subject effects; the engine looks for positive impact on vulnerable parties."),
		PremiseBinding(PREMISE_NET_FLOURISHING, "net_flourishing",
			"Overall outcome; used as a positive-outcome signal."),
	),
)
```

The engine helpers take `CarePremises` instead of `MoralContext`; the logic, weights, truncation,
and strict `> 1` / `< -1` thresholds are unchanged. The builder converts lists to tuples and the
impact dictionary to a read-only mapping, so the view is genuinely immutable. The action label
passed to `evaluate_case` is not the description; `action_description` is a declared premise. A
caller that supplies only the label leaves Care undetermined.

Rossian has the largest read set: seven bindings, including two duty lists, the time horizon, the
agent type, net utility, the trust change, and the relationship list. Its weights and uncertainty
threshold are unchanged. The example shows that the architecture accommodates collection-valued
premises and a multi-branch procedure without any new premise machinery: a tuple field and a list
descriptor are enough.

### 11.5 Combined selection and scoped consistency

```python
runner = MoralEngineRunner(select=["kantian", "rawlsian", "ethics_of_care"])
case = AssessedCase.from_entries({
	"universalized_result.self_collapse": Assessment.exact(False),
	"universalized_result.contradiction_in_will": Assessment.exact(True),
	"cooperative_outcome.societal_trust_change": Assessment.exact(-2),
})
result = runner.run_case("mixed", case)
```

Verdicts:

```text
Kantian          Determined    Impermissible (BAD)
Rawlsian         Determined    Unjust (BAD)
Ethics of Care   Undetermined  missing action_description, trust_impact.impact_type,
                               trust_impact.relationships_affected,
                               consequences.individual_impact, consequences.net_flourishing
```

Composition:

```python
profile = compose_engine_contracts(["utilitarian", "aristotelian"])
for premise in profile.premises:
	print(premise.definition.key, "required by", ", ".join(premise.required_by))
```

Output includes the shared premises once:

```text
consequences.net_utility        required by utilitarian, aristotelian
consequences.time_horizon       required by utilitarian, aristotelian
consequences.net_flourishing    required by utilitarian, aristotelian
cooperative_outcome.stable      required by aristotelian
agent.virtues                   required by aristotelian
agent.vices                     required by aristotelian
```

Consistency scope:

```python
for skipped in result.consistency_scope.checks_skipped:
	print(skipped.check_id, skipped.reason, skipped.detail)
```

```text
kantian_contractualist_divergence  engine_not_selected  Contractualist
utilitarian_rawlsian_tension       engine_not_selected  Utilitarian
virtue_care_divergence             engine_not_selected  Aristotelian
rossian_uncertainty                default_engines_not_selected  The check is defined over the eight default engines.
```

No check fails, no result is invented, and the document says why each check did not run. If the
profile were Kantian + Contractualist and both verdicts were determined but the trust premise were
missing, check 1 would be skipped with `premise_not_exact` rather than reading a default.

The Kantian entry supplies both booleans deliberately. In 0.6, readiness is not logical
sufficiency: `contradiction_in_will=True` alone is logically enough for `IMPERMISSIBLE` under the
`a or b` rule, but the engine contract still requires `self_collapse` for a complete evaluation, so
the selected engine would be `UNDETERMINED` without it. That is the approved 0.6 behavior. Section
11.1 shows the same gap, and 0.7's sufficiency layer is where the single true disjunct becomes a
determined reason.

### 11.6 A hypothetical future relational or institutional engine

Suppose a future engine needs a structured distribution rather than a scalar trust proxy. It declares
a new premise definition and a new premise view; no existing engine or `MoralContext` changes.

```python
@dataclass(frozen=True)
class InstitutionalPosition:
	role: str
	primary_goods: int
	can_object: bool


@dataclass(frozen=True)
class InstitutionalPremises:
	positions: tuple[InstitutionalPosition, ...]
	worst_off_index: int


PREMISE_INSTITUTIONAL_POSITIONS = PremiseDefinition(
	key="institutional.positions",
	title="Institutional positions",
	description="An ordered list of social positions and their primary goods.",
	semantics=(
		"A structured distribution premise for an institutional theory. It is not the "
		"scalar societal-trust proxy used by the current Rawlsian engine."
	),
	owner="institutional_justice",
	value_type=ListType(RecordType((
		("role", TextType()),
		("primary_goods", IntegerType()),
		("can_object", BooleanType()),
	))),
	domain_note="Non-empty; worst_off_index must be a valid index.",
)


INSTITUTIONAL_CONTRACT = EngineContract(
	engine_id="institutional_justice",
	display_name="Institutional Justice",
	version="0",
	premise_type=InstitutionalPremises,
	verdict_type=RawlsianMoralValue,
	bindings=(
		PremiseBinding(PREMISE_INSTITUTIONAL_POSITIONS, "positions",
			"The distribution the theory evaluates."),
		PremiseBinding(PREMISE_WORST_OFF_INDEX, "worst_off_index",
			"Which position the theory treats as worst off."),
	),
)
```

The engine itself is a structural demonstration, not a new philosophical theory:

```python
class InstitutionalJusticeEngine(MoralEngine[InstitutionalPremises, RawlsianMoralValue]):
	contract = INSTITUTIONAL_CONTRACT

	def evaluate_case(self, action: str, premises: InstitutionalPremises) -> RawlsianMoralValue:
		# Toy rule for the architecture example only. Do not ship as a tradition.
		worst_off = premises.positions[premises.worst_off_index]
		if worst_off.primary_goods < 0 and not worst_off.can_object:
			return RawlsianMoralValue.UNJUST
		return RawlsianMoralValue.JUST
```

This is the extensibility test the architecture must pass: a new structured premise, a new engine,
and a new contract can be added without changing `MoralContext`, the eight engines, the v1 schema,
or the existing cases. The `RecordType` descriptor is a future addition; the 0.6 scalar/enum/list/
mapping descriptors cover the current leaves. The example is not implemented as a production engine
in 0.6.

The separation of structured roles, positions, and obligations is informed by the ApplE
applied-ethics ontology's modular treatment of agents, actions, consequences, and institutions. The
example borrows the representational distinction, not the ontology or its rules.

---

## 12. Consistency checks: scope and behavior

### 12.1 A check declares its own requirements

```python
@dataclass(frozen=True)
class ConsistencyCheck:
	check_id: str
	engine_ids: tuple[str, ...]
	premises: tuple[PremiseDefinition, ...] = ()
	requires_default_engines: bool = False
	describe: Callable[[Mapping[str, EngineDecision], AssessedCase], Optional[str]]
```

`describe` receives the determined decisions for the engines it names (the runner calls it only
after the readiness checks below), not the legacy `EngineResult` dictionaries. A check that needs
the legacy shape builds it from the decision; the core type is the new one.

A check runs only when:

1. every engine it names is selected;
2. every named engine has a determined decision;
3. every premise it names is exact;
4. if `requires_default_engines`, the eight default engine IDs are selected. Custom engines may be
   selected in addition; they do not participate in check 4's consensus count, which is defined over
   the eight default engines. The scope note says so.

Otherwise it is skipped and recorded with a reason: `engine_not_selected`, `engine_undetermined`,
`premise_not_exact`, `premise_incompatible`, or `default_engines_not_selected`. The runner never
reads a default for a check.

For each extra premise, the check compares the case's definition with the definition the check
expects, using the compatibility signature and declared semantics. A matching key with a different
version, value type, domain, owner, or semantics is skipped as `premise_incompatible`; the value is
never interpreted under the wrong definition. This matters because a check's extra premise may not
be required by either participating engine and therefore is not covered by the profile's
contract-compatibility check.

This is a deliberate change from the current check 4, which counts every entry in the results dict,
including a custom ninth engine. Counting only the eight default engines keeps the original
"clear consensus among the eight traditions" claim; the scope records that custom engines were
present but not counted.

### 12.2 The four current checks

| Check | Engines | Extra premises | When it runs |
| --- | --- | --- | --- |
| Kantian–Contractualist divergence | Kantian, Contractualist | `cooperative_outcome.societal_trust_change` | both selected and determined, trust premise exact |
| Utilitarian–Rawlsian tension | Utilitarian, Rawlsian | `consequences.net_utility` | both selected and determined, utility premise exact |
| Virtue–Care divergence | Aristotelian, Ethics of Care | `agent.agent_type` | both selected and determined, agent type exact |
| Rossian uncertainty | Rossian + the other seven defaults | none | the eight default engines selected and determined; custom extras not counted |

The fourth check's `>= 5` condition counts non-neutral verdicts among the eight default engines. It
is an observation, not proof of consensus, and its message must say so. Running it on a subset would
silently change the count; it is therefore default-engines only. The other three checks are
meaningful on a subset because their messages name the two or three engines involved.

The four predicates are otherwise preserved exactly. The only corrections are the scope guard, the
exclusion of custom engines from the default-engine count, and the wording that presented the
non-neutral count as proof of consensus. Any further change to a predicate needs the same review as
a verdict change.

### 12.3 Structured notes and the legacy log

`ConsistencyNote` carries `check_id`, `engine_ids`, `scope` (`"selected_profile"` or
`"default_engines"`), and `message`. `MoralEngineRunner.consistency_log` remains `list[str]` for
compatibility; it is the list of messages. `ProfileResult.consistency_notes` and
`consistency_scope` are the structured form. The result document adds both. The text renderer
prints a scope line whenever the selected profile is not the eight default engines:

```text
Consistency scope: 3 of 8 engines selected; 1 check ran, 3 were skipped.
Skipped: utilitarian_rawlsian_tension (Utilitarian not selected); ...
```

This satisfies the requirement that a partial profile must not imply full participation.

---

## 13. Performance, complexity, and benchmarks

### 13.1 Complexity

- Building a premise view: O(b) for b bindings of that engine.
- Readiness: O(b); collecting missing/constrained/inapplicable lists.
- Evaluating a selected profile: O(sum of selected engines' bindings + engine rule cost).
- Composing a profile contract: O(total bindings), with a dict from key to definition; done once per
  profile and cached.
- Validation: O(number of entries) plus definition lookup; no schema construction in the hot path.
- Memory: one `Assessment` per supplied entry, one small premise view per evaluated engine. The
  `AssessedCase` does not copy the whole v1 context unless the compatibility path is used, and the
  compatibility path converts once per run.
- No combinatorial behavior in 0.6. The first combinatorial algorithms (enumeration, sufficiency)
  belong to 0.7 and will document their exponential worst cases and limits.

### 13.2 Budget

Measured on the same interpreter and machine as the baseline. These are engineering objectives, not
CI timing assertions:

- Full default profile: at most 2× the current median (≈ 19 µs on 3.13), with a target of ≤ 1.5×
  (≈ 14 µs).
- Individual engine evaluation: compare **equivalent workloads**. The current rule executes in tens
  of nanoseconds; a 1.5× target that adds object construction to the new side but not the old side
  is not meaningful. Report rule execution, view construction, and compatibility evaluation
  separately, and compare construction-inclusive workloads with construction-inclusive workloads.
- Validation of an assessment document with the same number of entries: at most 2× `validate_case`.
- Requirement composition and manifest generation: not in the per-evaluation hot path; cached;
  target ≤ 100 µs for the first call and near-zero thereafter.
- Net retained traced bytes for one full default run: at most 4 KB (baseline 1.3 KB). Peak traced
  bytes and net allocated blocks are reported separately; they are not the same measurement.
- Batch/sweep/comparison: within 1.5× of current for the same workload.

The single non-negotiable performance rule is the one-conversion rule: `run_engines` must not build
a full assessment inside a per-engine `evaluate`. It may convert the complete context to an
`AssessedCase` once, or use a lightweight complete-case source implementing the same exact-lookup
protocol; either way there is one evaluation core and no redundant per-engine conversion. Converting
18 `Assessment` objects eight times measures about 19 µs, turning a 9.5 µs run into roughly 29 µs
(about 3×); one bare construction measures about 2.4 µs, while a full `from_context` conversion
measures about 23 µs. The lightweight source can avoid the full conversion.

If the budget is still exceeded, the first remedies are: build views only for selected engines
(already required), avoid copying collections when an immutable tuple can be shared, and cache
profile contracts. `dataclass(slots=True)` is available under the approved 3.11 minimum; use it
where measurement justifies it, not as a blanket rewrite. Do not compromise readability, validation,
or correctness to hit a microbenchmark target. A larger architectural change is not justified by a
micro-optimization.

### 13.3 Benchmark plan

`scripts/benchmark.py` is a tracked development tool, not a CI gate. It reports the **median** of a
stated repetition count (not "best of seven"), and it records:

- interpreter version and build, operating system, CPU, package version, repository revision,
  workload name, repetition count, and measurement method;
- per-workload wall-clock median and a dispersion measure;
- net retained traced bytes, peak traced bytes, and net allocated blocks, labeled distinctly. The
  standard library does not expose total allocation volume directly; the harness says so rather than
  calling a net snapshot difference "total allocations";
- consistency-log behavior: a fresh runner, a reused runner with the log cleared, and a reused
  runner with the log accumulating are separate workloads, so log growth is visible;
- the one-conversion and eight-conversion synthetic experiments, explicitly labeled synthetic;
- JSON serialization and deserialization separately, plus the dataclass round trip.

The workloads include representative cases beyond `trolley_switch`: collection-heavy and
branch-sensitive cases such as `tell_a_lie`, `library_shift`, `mass_surveillance`, `pork_modern`,
`cook_warned`, and `trolley_fat_man`. It measures separately:

- philosophical rule execution on a prepared context;
- premise-view construction (once the typed views exist);
- complete-case validation and assessment-document validation;
- native assessed-case evaluation (once it exists);
- compatibility evaluation through `run_engines`;
- requirement discovery and profile composition for 1 engine, a two-engine shared-premise profile,
  and the full eight;
- profile execution for 1, 2, 4, and 8 selected engines;
- serialization and deserialization for the complete case and assessment documents;
- batch and sweep with and without selection, once those adapters support it.

Milestone 1 adds real workloads for contract composition, complete-case conversion, partial
assessment construction (including collection values), document serialization/loading/validation,
and schema generation. The final CPython 3.13 run measured roughly: 54 µs to compose all eight
contracts, 14 µs for a shared-premise pair, 23 µs to convert a complete context, 26 µs to convert a
collection-heavy context, 25 µs to build a partial case, 1.8 µs to serialize a document, 36 µs to
load and validate it, 36 µs to validate a partial document, 68 µs to validate a complete document,
and 34 µs to build the assessment schema. Net retained memory was about 5.4 KB for complete-case
conversion and 1.8 KB for complete-document validation, with peak traced memory of about 6 KB and
5 KB respectively. Validation was reduced by caching the internal schema and by validating each
entry once in the loader. It is not in the engine's evaluation hot path in this milestone. The
committed milestone 1 baseline under `research/benchmarks/` records the exact values and environment.

The harness prints a stable, machine-readable JSON summary and supports `--json PATH` and
`--compare baseline.json`. The committed baseline under `research/benchmarks/` is a machine-specific
reference with its environment recorded; it is not a promise that another machine will produce the
same numbers. Use `time.perf_counter_ns`, `tracemalloc`, and `cProfile`; no third-party benchmark
dependency. CI runs correctness tests only. A timing assertion in ordinary pytest would be brittle
on shared runners, so the benchmark is a documented local tool. The recorded baseline is the
before-implementation reference.

---

## 14. Verification strategy and implementation milestones

### 14.1 Tests

The 0.6 suite adds or extends:

1. **Verdict preservation.** `tests/fixtures/bundled_verdicts_before.json` is unchanged; the default
   complete profile through the new engine interface matches it exactly. The public gallery check
   remains.
2. **All engine subsets.** For every non-empty subset of the eight canonical IDs (255), `run_case`
   does not crash, returns exactly the selected engines in registry order, and records only checks
   whose engines and premises are in scope. For every complete canonical case, each selected
   verdict equals the corresponding verdict from the canonical full-profile evaluation. A one-engine
   Rawlsian profile returns `UNJUST` for a negative trust premise, reproducing the research probe.
3. **Selection and registration.** Repeated tokens are deduplicated deterministically, including an
   ID and its display name in the same selection. Empty selection, unknown identity, ambiguous
   identity, duplicate registration by ID or display name, and conflicting premise definitions all
   fail with specific errors. Custom registration, profile changes, cache invalidation, and
   deterministic ordering are covered.
4. **Requirement composition.** Deduplication, stable order, `required_by`, interpretations, and
   conflict detection for same-key/different-definition, type, domain, or version.
5. **Premise identity and contract integrity.** Every key is unique; every binding references a
   definition; every premise view has exactly the bound fields; field types agree with value types;
   the static AST read set equals the declared bindings (with a documented allow-list); a behavioral
   toggle test per binding reaches a different branch; a recording view catches aliased reads; every
   engine has a branch test for each verdict; the pinned manifest fixture matches its machine fields.
6. **Assessment semantics.** Missing ≠ neutral; an exact neutral premise is an assessed value and
   does not imply a neutral verdict (test a rule that returns a non-neutral verdict from a neutral
   premise, and separately a rule that returns a neutral verdict); constrained and inapplicable are
   undetermined with the right reason; invalid values fail validation with a precise path; an empty
   `ValueSet` or inverted `IntegerRange` is an invalid/inconsistent input, not `UNDETERMINED`; a
   partial case with all required premises exact is determined.
7. **Serialization and schema.** Assessment round trip; complete case → assessment conversion marks
   every leaf exact; assessment → complete case conversion refuses when a complete-case leaf is
   absent or non-exact; `jsonschema` cross-checks the assessment schema; a custom definition set is
   accepted by the schema/validator; every bundled case converts to a valid assessment; every
   complete-case leaf has a definition; the complete result keeps its version-1 shape with no
   discriminator, and the profile result carries `"document": "profile-result"`.
8. **Determinism.** Repeated runs produce equal results; selected profiles are registry-ordered;
   consistency checks and notes are ordered; JSON key order is stable.
9. **Public API and CLI.** Every old documented name still exists; the default CLI output is
   unchanged; `--engine`, `engines`, and `requirements` work in text and JSON; undetermined is never
   rendered as a verdict; `--engine` changes the document discriminator; exit codes are as
   documented.
10. **Audit and replay.** A 0.5 record replays with the default profile; its verdicts match and its
    revision/version differences are reported as metadata drift. `semantic_match` is true,
    `metadata_match` is false, and `strict_match` is false; the default CLI exits 1 and
    `--allow-semantic-match` exits 0 with a warning. A semantic mismatch and an invalid/unsupported
    record fail in both modes. A 0.6 record with a selected profile replays that profile. A record
    without a profile defaults to eight.
11. **No runtime dependency.** `pyproject.toml` runtime dependencies remain empty; no `morals/`
    module imports z3, Isabelle, Prolog, or any research tool. The dev-only `jsonschema` remains in
    the `dev` extra.
12. **Docs and examples.** `python3 -m scripts.check`, `generate_docs --check`, every example in a
    temporary directory whose path contains a space, and the localized-site check all pass.

Property tests over the 255 profiles and a small generated case space can be plain deterministic
loops; no third-party property library is needed. This is the runner invariant the research
suggests: totality and determinism for valid selections, no invented verdicts, and scoped
consistency.

### 14.2 Formal verification

0.6 does not need a theorem prover. Its invariants are finite and testable by enumeration:
selected engines, registry order, readiness, and scoped checks. If a proof adds confidence, the
existing SMT encodings of the Rawlsian and Contractualist rules remain the independent experiment.
0.7's sufficiency algorithms should be cross-checked against exhaustive enumeration on small
domains and against the unbounded SMT encodings for the threshold rules. A proof of an encoded rule
is still not a proof that the rule is philosophically faithful; the documentation must repeat that.

### 14.3 Milestones (reviewable, no merge)

Each milestone is a branch and a pull request; the maintainer reviews and merges. Verdicts are
preserved at every step. A milestone leaves a coherent, verified tree; it does not introduce a
temporary second evaluation architecture.

0. **Prerequisite PR (this engagement).** Raise the minimum to Python 3.11; update packaging,
   typing, syntax checks, documentation, localization, compatibility tests, CI, and release artifact
   verification. Promote this approved specification to a tracked documentation page. Replace the
   ad-hoc benchmark with the corrected tracked harness and a recorded machine-readable baseline.
   No production architecture code changes; the eight verdicts and the public API are unchanged.
1. **Contract and assessment core, no behavior change.** Add `contracts.py`, `assessment.py`,
   definitions for the 18 leaves, `AssessedCase`, minimal constraints and provenance, the assessment
   document validator, and the pinned contract fixture (machine fields only). Every new file has the
   SPDX MIT header and full annotations, including `-> None`. Keep the eight engines on
   `MoralContext`. Add tests. No public `run_case` yet.
2. **Typed premise views and engine contracts.** Refactor each engine to a premise dataclass plus
   `evaluate_case`; add `premise_from_context` and the default `evaluate` compatibility method;
   add contracts, the AST equality test, the behavioral toggle test, and the recording-view test.
   Default verdicts and output unchanged.
3. **Registry, selection, and scoped consistency.** Add the immutable registry, identity resolution,
   `select`, the single `run_case` core, `EngineDecision`, `ProfileResult`, readiness and
   undetermined decisions, scoped consistency checks, and the 255-profile test. Fix the one-engine
   `KeyError`. Implement `run_engines` as a complete-case adapter over `run_case`, using a
   lightweight validated source rather than a full assessment conversion. Keep the default
   `run_engines` output identical. There is no second evaluation loop. The assessment *document*
   is not parsed in this milestone.
4. **Assessment document and profile result.** Extend the same `run_case` core with assessment
   document parsing/validation and the versioned profile result document. Readiness and
   undetermined decisions already exist from milestone 3. The complete result document's shape is unchanged; only the new profile result carries
   `"document": "profile-result"`. Add the unknown-versus-neutral, constraint, inapplicable, and
   inconsistent-input tests.
5. **CLI and discovery.** Add `--engine` to `run` and `validate`, `engines` IDs/versions, and the
   `requirements` command; generalize the renderer. Add CLI tests and examples. Default output
   remains stable.
6. **Adapters and audit selection (follow-on).** Add selection-aware `compare`, `sweep`, and `batch`
   with new document versions, or defer to 0.6.x/0.7 if the milestone budget is tight. Add the audit
   profile field, `strict_match`/`semantic_match`/`metadata_match`, and the
   `--allow-semantic-match` replay flag. Keep the complete result document unchanged.
7. **Documentation and generated data.** Update the reference, add-a-framework guide, CLI guide,
   partial-case guide, roadmap/TODO, research premise-sufficiency page, generated engine/premise
   tables, and translations or `untranslated` markers. Run `generate_docs --check`.

Milestones 1–2 introduce the contract and typed views without exposing partial input. Milestone 3
introduces the single selected-profile core for complete cases. Milestone 4 extends that core with
partial assessment; it does not add a second one. Milestones 5–7 expose and document the result.

### 14.3.1 Milestone 2 differential check

On 2026-12-07 the migrated rules were compared with the pre-migration implementation at commit
`9967b17516e2f3d81df92099ce4a15687b1c0b06`, the milestone 1 base. The inputs were the generated
grids in `tests/test_engine_premise_views.py`, rebuilt as legacy `MoralContext` documents and
evaluated by the pinned legacy engines:

| Engine | Comparisons |
| --- | ---: |
| Kantian | 4 |
| Utilitarian | 45 |
| Aristotelian | 216 |
| Contractualist | 8 |
| Rossian | 432 |
| Nietzschean | 480 |
| Ethics of Care | 324 |
| Rawlsian | 4 |
| **Total** | **1,513** |

There were zero verdict-name discrepancies. The comparison imported the pinned package from a
temporary directory; no legacy implementation is retained in the tree.

### 14.3.2 Milestone 3 performance note

`AssessedCase.from_context` measures about 24 µs, which already exceeds the milestone 1 complete
profile time of about 9.6 µs. Converting once per run rather than eight times is necessary if the
runner uses conversion, but it is not sufficient to establish a performance improvement. Milestone
3 should investigate a lightweight complete-case source, per-evaluation reuse of validated and
frozen shared premises, and cached profile composition before claiming a budget improvement.

### 14.3.3 Milestone 3 implementation notes

Milestone 3 implemented readiness and undetermined decisions in the single core, ahead of the
document work assigned to milestone 4. `run_case` accepts an `AssessedCase` and returns a
`ProfileResult`; the assessment *document* parser, the versioned profile result document, and the
CLI surface remain milestone 4 and later. This keeps the status-aware foundation honest without
pulling in document or CLI work.

`run_engines` does not convert the whole context to an `AssessedCase`. It builds a
`CompleteContextCase`, which reads, validates, and freezes only the leaves the selected engines and
checks need, caches those values for that one evaluation, and is discarded afterward. `run_case`
and `run_engines` share the same decision loop. A new source per run means changed nested context
collections are observed on the next run.

The complete-case source is a **lazy per-premise snapshot**, not an atomic snapshot of the whole
context. A premise is read and frozen on first access and reused for the rest of that evaluation;
a premise not yet read can observe a mutation that happens during the evaluation. The runner does
not mutate the context and does not promise isolation from concurrent or engine-initiated mutation.
`CompleteContextCase.to_context` and `readiness` reuse cached values rather than re-reading them.

`ProfileResult.label` is the case label; `ProfileResult.action` is the action text actually passed
to the engines. Consistency messages use the action. A future profile result document must preserve
both the action and the case label so a custom or legacy engine that reads the action remains
auditable.

`MoralEngineRunner.consistency_log` now holds only the current run's messages; it is cleared at the
start of each evaluation. The benchmark harness and this document describe the change. The
compatibility attribute keeps its `list[str]` shape.

Measured result (CPython 3.13.9 / 3.15.2): a warm complete-case profile is 41.7 / 39.1 µs for
`trolley_switch`, about 1.9× the milestone 2 profile and about 4.3× the pre-milestone baseline. The
2× budget is **not met**. The validated per-run snapshot (about 11–13 µs for the 18 unique leaves),
status-aware decisions, verdict-contract enforcement, scope records, and the scoped consistency
pass account for the gap. Cold runner construction is 53.3 / 53.2 µs, inside the 100 µs first-call
composition target; a selected single-engine profile is 5.7 / 5.1 µs and a three-engine profile is
11.2 / 10.5 µs. The final review corrected redundant re-reads in `to_context` and `readiness`; that
is a caching/correctness fix, not the deferred performance review.
`AssessedCase.from_context` remains about 24 µs, so conversion alone is not a remedy. Milestone 3
does not claim the full-profile budget.

All canonical IDs and display names are reserved for every runner, regardless of which canonical
engines that runner registers. A legacy engine whose display name would derive a canonical ID is
rejected, as is a typed contract that reuses a canonical identity. Consistency checks therefore
depend on the intended canonical implementations, not merely a matching string.

An engine's returned value must be an instance of its contract's `verdict_type`. `None` or another
tradition's enum raises `EngineVerdictError`; it is an implementation error, never `UNDETERMINED`.
The legacy adapter's synthetic contract declares the base `PhilosophicalMoralValue`, so it accepts
any philosophical verdict but still rejects `None`.

A custom registry passed as `engines=` may include the canonical engine classes under their
canonical display names; those entries keep their canonical descriptors. Any other engine is a
custom registration and cannot reuse a canonical ID or display name. A custom engine that declares
a contract must implement `evaluate_case`; an engine that implements only `evaluate` is a legacy
adapter that requires all 18 complete-case leaves.

### 14.3.4 Milestone 4 implementation notes

`build_profile_result_document(result)` builds the versioned profile-result family. It embeds the
effective assessment document, per-engine readiness, the selected registrations in registry order,
the profile's premise definitions and interpretations, every determined or undetermined decision,
and the structured consistency scope. `ProfileResult` carries the selected registration descriptors
so the document can name implementation IDs and canonical flags without consulting global state. It
requires each registration contract to equal its profile contract, and each determined decision to
be an instance of that contract's `verdict_type`.
The global `engine.revision` is labeled `builtin_engine_sources_only` and
`revision_authentication: false`; custom profile entries carry `canonical: false` and
`revision_covered: false`. The digest covers the files in `ENGINE_FILES`; it identifies source and
is not a signature or authentication of the running code. The case block records the actual
definition identity for every assessed premise, including consistency-only premises;
`consistency_definitions` records the definitions the checks expect; and `reproduction` names the
custom definitions and implementations a caller must supply.

`build_result_document` now rejects a result set that is not the canonical eight-engine order. A
selected or custom profile must use the profile-result family; the complete result shape is
unchanged for the default profile.

`build_assessment_schema`, `load_assessment_document`, and `validate_assessment_document` accept a
`ProfileContract` as the definition source. They and `validate_assessment_for` use one policy: the
built-in definitions are the base, a profile definition may replace a built-in only when it is
compatible, and an incompatible redefinition is rejected with `PremiseContractConflict`.
`validate_assessment_for(data, engine_ids, contracts=...)` reuses the same identity resolution,
deduplication, registry-order selection, and composition as `MoralEngineRunner.select`, then
reports document errors and per-engine readiness. Readiness is not logical sufficiency.

The profile-result document records the actual definition identity of every assessed premise,
including premises used only by consistency checks, the definitions each consistency check expects,
and a `reproduction` block naming the custom definitions and implementation IDs a caller must
supply. The engine block separates source identification from authentication:
`revision_scope` names the built-in engine source files in `ENGINE_FILES`, and
`revision_authentication: false` states that the digest is not a signature or proof of the running
code.

`engine_revision()` is cached for the process because package source does not change while a process
runs; the function exposes `cache_clear()` for a tool that edits source in place.

Measured (CPython 3.13.9 / 3.15.2): a complete profile-result document costs 54.6 / 56.1 µs; a
partial document 24.9 / 25.6 µs; `validate_assessment_for` costs 44.8 / 41.4 µs for one engine and
66.7 / 63.9 µs for three. The complete document includes the actual assessed-premise definitions,
consistency-check definitions, and reproduction block. Definition machine and compatibility
signatures are cached per immutable definition. The warm default profile is 39.0 / 37.7 µs, so this
milestone adds no evaluation-path regression. The dedicated performance review later verified the
2x objective; its report is `research/benchmarks/2026-12-07-performance-review.md`.

### 14.3.5 Milestone 5 implementation notes

`morals engines` is generated from `DEFAULT_ENGINE_REGISTRY` and the engine contracts, not a
handwritten catalog. It exposes stable IDs, display names, contract versions, premise counts,
implementation IDs, canonical flags, verdict values, and the engine class's own docstring summary.
The existing text shape is extended with ID, contract, and premise columns; the JSON fields are
additive.

`morals requirements` composes the selected profile through `MoralEngineRunner` and renders
`ProfileContract.to_dict()` plus consistency-check metadata. It distinguishes premises required by
selected engines from premises used only by consistency checks that are available for that profile.
It does not claim logical sufficiency.

`morals run` and `morals validate` accept repeatable or comma-separated `--engine` tokens. The CLI
detects the document family from `format` and `version`; a wrong family or version, or a
`premises` field without a family identity, is an error and is never parsed as a complete case. A
complete case without `--engine` keeps its existing complete-result path and output. A selected
profile or assessment document uses `run_case` and the profile-result document. Validation uses
`validate_assessment_for`, so structural validity, definition compatibility, and readiness come
from the same library path as execution. Undetermined decisions exit 0 by default; the optional
`run --require-determined` still writes the result but exits 1 when a selected engine is
undetermined. Invalid input and unknown engines exit 1; usage errors exit 2.

Engine discovery descriptions come from the engine class docstrings and state the implemented
computational rule, not the full tradition. Rawlsian is described as a trust-sign test,
Contractualist as a breach/trust proxy, and the other summaries are narrowed to their actual
premises. Profile-result Markdown includes the package version, source revision, revision scope,
non-authentication status, premise-contract version, contract versions, and revision coverage. Text
rendering does not build the structured document; only JSON and Markdown do. `run` accepts
`--require-determined`, which keeps the result document but exits 1 when a selected engine is
undetermined.

Selection-aware `compare`, `sweep`, `batch`, and audit replay remain milestone 6.

### 14.3.6 Milestone 6 implementation notes

`build_comparison_document`, `build_sweep_document`, and `build_batch_document` accept an optional
`engine_ids` sequence. When it is `None`, each adapter keeps its version-1 code path and document
shape exactly. An explicit selection emits schema version `"2"` and records the selected engine
IDs, display names, contract versions, implementation IDs, canonical flags, revision coverage,
revision scope, authentication status, and premise-contract version. The selection metadata is
shared in `morals/adapters/selection.py`; it is adapter infrastructure, not an engine rule.

The comparison composes one runner and evaluates both sides under it. The sweep composes one
runner, builds a fresh `AssessedCase` for every point, and records one consistency scope because
every point is complete. The batch composes one runner and embeds a profile-result document per
evaluated case. Selected distributions use only selected engines. Cross-tradition agreement is
computed only for a multi-engine profile; a one-engine profile sets
`cross_tradition_agreement_applicable` to false, uses `not_applicable_single_engine`, and reports no
unanimity or core-grouping statistics while keeping its individual distributions. Expected
conversion, premise-validation, and arithmetic failures are isolated per case; an engine
verdict-contract failure propagates. An undetermined decision is recorded separately and excluded from
distributions. The explicitly swept premise is always evaluated, even when no selected engine
reads it.

`AuditRecord` gains an optional `AuditProfile`. A default record omits both `schema_version` and
`profile`, preserving the version-1 shape. A selected record is schema version `"2"` and records the
same engine identities plus the revision metadata. `build_audit_record(..., engine_ids=...)`
verifies that the supplied verdicts are exactly the selected engines' verdicts. It does not change
`decide_release`: the record is still built from complete premises and the caller's existing
decision.

Replay resolves exactly the recorded profile; a missing engine, a recorded custom implementation, or
a different implementation ID raises an unsupported-record error instead of falling back to the
default eight or a canonical substitute. Contract-version drift with the same implementation ID is
metadata drift. Version-2 parsing requires every selected-profile metadata field with its exact type,
and replay validates the recorded premises with the strict case validator before conversion.
`ReplayReport` exposes verdict, decision, profile, contract-identity, revision-metadata,
premise-contract, package, revision, policy, metadata, semantic, and strict comparisons plus
`metadata_drift`. `all_match` remains the strict conjunction. `morals replay` stays strict by default; `--allow-semantic-match`
accepts only a semantic match with metadata drift and prints a warning to standard error. Version-1
records do not carry contract identities, so that check is not applicable for them; their verdicts,
package version, revision, and policy are still compared. Invalid and unsupported records fail with
a specific error. Migration tests preserve the actual v0.5.0 audit record from tag `v0.5.0`
(`tests/fixtures/report_audit_v0.5.0.json`, SHA-256
`5e41712d290bf46edadb21870d465aab0d81ee2d6adbecac05651645c48b4ba5`) unchanged, verify that strict
replay fails on historical metadata, that its verdicts and decision reproduce, and that the
semantic opt-in succeeds with a warning while semantic mismatches still fail.

### 14.4 Release acceptance

Completing every milestone and passing CI are necessary but not sufficient to publish 0.6.0. Before
publication, the maintainer performs hands-on acceptance testing of the completed 0.6 architecture:
run the new CLI commands and documented examples, compose a profile, load a partial assessment
document, replay an audit record, and read the updated documentation as a student would. Automated
verification alone is not authorization to release 0.6.0. The maintainer reported that personal
hands-on testing complete on 2026-12-08; a separate independent agent screening returned a
conditional pass, and its correction verification is recorded in the release preparation. The
maintainer retains final acceptance, tagging, and publication authorization.

A **dedicated performance review** is also required before 0.6.0 acceptance and publication. The hands-on checklist is tracked at [0.6 maintainer acceptance checklist]({{ '/design/0.6-acceptance/' | relative_url }}); it is not a substitute for the performance review. It
profiles cold runner construction, warm execution, consistency bookkeeping, validation, typed-view
construction, result construction, and representative batch workloads on the recorded baselines. It
also covers the lifetime and memory behavior of the unbounded premise-definition signature caches,
including custom definitions created per run.
The 2× full-profile budget remains an engineering objective, not a CI timing assertion. Any
remaining material regression must be explained and explicitly reviewed before release. This
review was deferred from milestone 3, which documented the regression rather than starting an
open-ended optimization campaign.

---

## 15. Scope boundaries: 0.6, 0.7, and 0.8

### 0.6 — architecture only

- Python 3.11 minimum (the prerequisite PR).
- Premise definitions, engine contracts, typed premise views.
- Assessed cases with unknown/exact/constrained/inapplicable; no defaults.
- Engine selection, composition, scoped consistency, undetermined decisions.
- Versioned assessment document and profile result document, each family version 1; the complete
  case and complete result documents keep their existing version-1 shapes.
- Compatibility for `MoralContext`, `run_engines`, complete case documents (version 1), and the
  bundled verdicts.
- Benchmarks and verification.
- No philosophical rule changes; no new traditions; no sufficiency; no explanation; no rule
  language; no runtime solver.

### 0.7 — necessary and sufficient

- A generic `morals/computation/` library: finite-domain completion enumeration, sufficiency,
  inclusion-minimal sufficient sets, necessary/contrastive reasons, minimax adaptive depth,
  decision-tree extraction, and execution traces.
- Partial evaluation as a research question, starting with exhaustive verification on declared
  finite domains. Abstract execution of ordinary Python is not assumed; a verdict determined from a
  constraint must state whether the claim is exhaustive for a domain, a mathematical equivalence, or
  empirical agreement on a sample.
- Result documents gain `sufficiency`, `relevant_premises`, `sufficient_reasons`, and
  `unresolved_questions` sections with new schema versions.
- Algorithms documented with problem statement, contracts, assumptions, correctness, complexity,
  limitations, worked examples, literature, and independent tests. Non-philosophical test problems
  (a toy classifier, a Boolean circuit, a small integer threshold) are included.
- Cross-checks against exhaustive enumeration and the existing SMT encodings.
- No new traditions; no verdict changes; no probabilistic model.

### 0.8 — richer philosophical representation

- Structured relationships (a directed care relation), institutions and distributions, maxims and
  intentions, agent states, alternatives for comparative consequentialism, and other premises the
  0.7 research identifies.
- Splitting shared proxy leaves into tradition-specific definitions where the semantics genuinely
  differ (for example `net_flourishing` for Utilitarian, Aristotelian, Nietzschean, and Care).
- New engines that use the richer premises, each with an audit-shaped docstring, a stated
  representation, tests, and documentation.
- Possible verdict, case, and contract changes, reviewed as philosophical work with fixture updates
  and a MINOR increment. This is not a commitment; it is a boundary, and the research may reorder it.

Nothing in 0.6 commits the project to a new rule language or to a particular 0.7 algorithm. The
contract and typed views are the stable foundation; the reasoning layer can be added, measured, and
rejected without rewriting the engines.

---

## 16. Compatibility and migration

### 16.1 What stays

- `MoralContext` and every nested dataclass, with the same defaults and validation.
- `MoralContext.to_dict()` / `from_dict()`, `context_to_json` / `context_from_json`,
  `MoralContextManager`.
- The v1 input schema, `validate_case`, `build_case_schema`, `build_case_template`.
- The eight engine classes and their direct `evaluate(action, context)` calls.
- `MoralEngineRunner()`, `run_engines`, `register_engine`, `consistency_log`,
  `MoralEngineRunner.engines` (read-only), and the default registry order.
- `EngineResult` and the v1 result document for the default profile.
- The v1 comparison, sweep, batch, and audit documents.
- Every bundled case and the pre-change verdict fixture.
- The neutral/conflicting verdict semantics. An undetermined result is new and separate.

### 16.2 What changes

- Engine authors implementing a new engine should implement `evaluate_case` and declare a
  `contract`. The old `evaluate(action, context)` remains as a complete-context convenience, and a
  legacy engine without a contract runs only on complete v1 cases. The add-a-framework guide and its
  example are updated.
- A one-engine runner no longer raises `KeyError`; consistency checks are scoped. This is a bug fix,
  not a verdict change.
- `engine_revision()` changes because the philosophy source changes. Old audit records report a
  revision mismatch as **metadata drift**; their complete-premise verdicts still match semantically.
  `morals replay` remains strict by default; `--allow-semantic-match` opts in to the semantic match
  with a warning. This is documented in `CHANGELOG.md`.
- An assessment document is new. It does not replace the complete case for complete cases.
- Selected-profile `run` output uses the new profile result document; the default complete profile
  keeps the existing complete result document, whose shape does not change.

### 16.3 Migration cost

- Existing stored cases: no change; `load_bundled_case` and `context_from_json` still work.
- Existing custom engines: no change for complete contexts; a contract is needed for selection and
  partial input. A legacy adapter covers the transition.
- Existing result/audit consumers: default documents keep their shape. Selected/partial documents
  are new and versioned.
- Existing tests: the default verdict tests pass unchanged; new tests cover subsets, partial cases,
  and scoped checks.
- Documentation: the data-model wording that implies "supply only the fields a particular argument
  uses" is corrected. Defaults are complete-case values, not partial assessments. The beginner guide
  gains a short, honest explanation of undetermined versus neutral.

### 16.4 Why not a clean break

A clean break would remove `MoralContext` and the v1 documents, simplify the code, and force every
caller to migrate. The project is young, but the complete-case path is the teaching path, and the
eight verdicts are the regression contract. The compatibility facade is small: a one-conversion
adapter, a default `evaluate` that builds only one engine's view, and unchanged v1 adapters. It does
not compromise the new architecture because the new core does not depend on `MoralContext`; the
dependency points from the facade to the core, never the reverse. A clean break can be reconsidered
at 1.0.

---

## 17. Python version and CI decision

### 17.1 Verified lifecycle and availability

As of 2026-12-07:

| Release | Released | End of life | Status |
| --- | --- | --- | --- |
| 3.9 | 2020-10-05 | 2025-10-31 | EOL |
| 3.10 | 2021-10-04 | 2026-10-01 | EOL |
| 3.11 | 2022-10-24 | 2027-10-31 | Oldest supported |
| 3.12 | 2023-10-02 | 2028-10-31 | Supported |
| 3.13 | 2024-10-07 | 2029-10-31 | Supported |
| 3.14 | 2025-10-07 | 2030-10-31 | Supported |
| 3.15 | 2026-10-09 | 2031-10-31 | Current stable |
| 3.16 | expected 2027 | — | Pre-release; alpha builds already published in the Actions manifest |

`actions/python-versions` currently publishes stable 3.11–3.15 builds and 3.16 pre-release builds
for the platforms the test workflow uses. The current workflow pins `ubuntu-24.04` because the
`ubuntu-latest` image no longer has a 3.9 build. A 3.11–3.15 matrix on `ubuntu-24.04` is available;
3.16 can be `continue-on-error: true` with `allow-prereleases: true`.

### 17.2 Approved: raise the minimum to 3.11

The concrete benefits are:

- 3.9 and 3.10 are EOL; supporting them has no security-update value and keeps compatibility code
  and CI time that the project no longer needs.
- `dataclass(slots=True)` (3.10) and `weakref_slot` (3.11) make the per-evaluation premise views
  smaller and faster, which matters for the performance budget.
- `typing.Self` (3.11) simplifies factory classmethods such as `Assessment.exact` and
  `AssessedCase.from_entries`.
- `typing.Required` / `NotRequired` (3.11) improve the result and manifest `TypedDict`s.
- `enum.StrEnum` (3.11) is available for future JSON-facing string enums; the current enums use
  names and do not need it.
- `tomllib` (3.11) is available for development scripts.
- CPython 3.11 introduced significant interpreter speedups; the official release notes report
  10–60% on the pyperformance suite against 3.10. The local 3.13 vs 3.15 numbers show only a small
  difference, so performance is a secondary reason; the maintenance and typing reasons are primary.

The cost is real: a student on a system Python 3.9 or 3.10 must install 3.11 or later. The beginner
guide tells students how to install Python if it is missing, and the published 0.5.0 artifacts remain
available with their historical compatibility metadata. The minimum is approved for 0.6.

**The prerequisite PR makes these changes before any 3.11-only production code is introduced:**

- `pyproject.toml`: `requires-python = ">=3.11"`; classifiers for 3.11–3.15; `ruff`
  `target-version = "py311"`; `mypy` `python_version = "3.11"`.
- `scripts/check_release.py`: `EXPECTED_REQUIRES_PYTHON` and `SUPPORTED_PYTHON_VERSIONS`.
- `.github/workflows/tests.yml`: matrix `["3.11", "3.12", "3.13", "3.14", "3.15"]`, plus a
  non-blocking `3.16` entry with `allow-prereleases: true` and `continue-on-error: true`.
- `.github/workflows/release.yml`: artifact installation matrix `["3.11", "3.15"]`; keep the build
  interpreter on a supported stable version. Preserve the published 0.5.0 artifacts and their
  historical compatibility metadata.
- `tests/test_python39.py` → `tests/test_minimum_python.py`, parsing every Python file with
  `feature_version=(3, 11)` and rejecting 3.12+ syntax.
- `tests/test_packaging.py`, `tests/test_release_workflow.py`, `tests/test_readme.py`,
  `tests/test_check_release.py`, `tests/test_cli.py` comments, and any literal version assertions.
- `README.md`, `docs/index.md`, `docs/contributing.md`, `docs/reference.md`,
  `docs/write-a-case.md`, `docs/research/reproduce.md`, `docs/roadmap.md`, the zh/es mirrors, and
  the Python badge.
- `CHANGELOG.md` with an unreleased breaking-change note: 0.6 requires Python 3.11; 0.5 remains
  available for 3.9/3.10. Do not bump the package version or publish a distribution in this PR.
- `RELEASING.md` if it names a minimum version.
- The prerequisite PR lands before milestone 1. No 3.11-only production code is introduced while
  the package still advertises 3.9 compatibility.

### 17.3 CI compatibility matrix

```yaml
strategy:
  fail-fast: false
  matrix:
    python-version: ["3.11", "3.12", "3.13", "3.14", "3.15"]
    include:
      - python-version: "3.16"
        experimental: true
```

The 3.16 job uses `allow-prereleases: true` and `continue-on-error: true`; it is a compatibility
signal, not a release gate. Python 3.11–3.15 must pass. If `ubuntu-24.04` cannot resolve a specific
3.16 pre-release, the job may use the latest published alpha and is allowed to fail. The release
workflow continues to build on a stable interpreter and install the built wheel on the minimum and
current stable versions.

---

## 18. Risks, unresolved decisions, and rejected alternatives

### 18.1 Risks and mitigations

| Risk | Why it matters | Mitigation |
| --- | --- | --- |
| Contract drift from engine source | A manifest that lies is worse than none | AST read-set test, branch tests, pinned contract fixture, revision hash |
| Semantic conflation of shared leaves | A shared name can hide a philosophical difference | Explicit `semantics` and `interpretation`, conflict detection, 0.8 split plan |
| Partial cases produce undetermined where a smarter evaluator would decide | A caller may expect sufficiency in 0.6 | Clear docs; status is not a verdict; 0.7 sufficiency; no fabricated defaults |
| Engine-author API churn | The guide invites custom engines | `evaluate_case` plus default `evaluate`; legacy adapter; updated guide; CHANGELOG |
| Performance regression from views | The engine is used in batch and provider loops | Build only selected engines; slots; caching; benchmark budget |
| Too many new types | The project values readability and simplicity | Four core concepts; no rule language; no solver; no speculative algorithms |
| Python 3.11 raises the beginner bar | Students may have 3.9/3.10 | Approved prerequisite; documented install step; 0.5 artifacts remain |
| CLI scope creep | Selection across every adapter is a lot of versioned output | Core + `run`/`validate`/discovery first; compare/sweep/batch follow-on |
| Audit revision mismatch | An old record will not match the new revision | Verdict migration test; report the mismatch honestly; record the profile |
| Custom premise schemas outside the CLI | External engines may define new leaves | Python API accepts contracts explicitly; built-in CLI only in 0.6 |

### 18.2 Resolved decisions and remaining implementation questions

The maintainer approved these architectural decisions on 2026-12-07:

- Python 3.11 minimum, delivered as a focused prerequisite PR.
- Typed per-engine premise views composed from versioned definitions and engine contracts.
- The flat assessment document keyed by stable premise identifiers.
- `MoralContext` and `run_engines` retained as complete-case compatibility interfaces.
- `evaluate_case` plus the `evaluate` compatibility method.
- One authoritative philosophical decision rule per engine; ordinary Python remains the rule.
- `IntegerRange`, `ValueSet`, and minimal assessment provenance retained in the core.
- The 18 current premise leaves preserved, with differing interpretations documented; splitting
  shared proxies deferred to 0.8.
- Sufficiency, constraint reasoning, partial evaluation, explanation, and adaptive acquisition
  deferred to 0.7.
- Selection-aware `compare`, `sweep`, and `batch` staged behind versioned contracts; they may be
  deferred to keep 0.6 focused.
- Guardrail audit records complete-case in 0.6; partial audit records need a later versioned contract.

The remaining questions are implementation-level and can be settled inside the relevant
milestone without changing the architecture:

- the exact machine-readable encoding of a definition compatibility signature;
- whether a complete-case run uses an `AssessedCase` conversion or a lightweight exact-lookup
  source, based on the benchmark;
- the deep-immutability representation (tuple vs read-only mapping) for each nested collection;
- the profile-result embedding shape and the contract/implementation identity fields;
- the exact field set for strict versus semantic replay matching;
- the concrete 3.16 pre-release pin, if `ubuntu-24.04` cannot resolve it;
- the documentation navigation placement of the promoted design page.

### 18.3 Rejected alternatives (recap)

- Premise inheritance hierarchy.
- One universal premise object with status flags.
- Sentinel `UNKNOWN` values or `None` inside existing fields.
- A new rule language, expression interpreter, or general constraint solver in 0.6.
- A global mutable engine registry.
- Computing sufficiency, minimal sets, or explanations in 0.6.
- Changing any philosophical rule, numerical artifact, case, or verdict in this workstream.
- Making Z3, Isabelle, SWI-Prolog, or any research tool a runtime dependency.

---

## Appendix A — current premise inventory and ownership

| Stable key | Type | Owner | Read by |
| --- | --- | --- | --- |
| `action_description` | text | shared | Ethics of Care |
| `universalized_result.self_collapse` | boolean | Kantian | Kantian |
| `universalized_result.contradiction_in_will` | boolean | Kantian | Kantian |
| `consequences.net_flourishing` | integer | shared | Utilitarian, Aristotelian, Nietzschean, Care |
| `consequences.net_utility` | integer | shared | Utilitarian, Aristotelian, Rossian |
| `consequences.power_expression` | integer | Nietzschean | Nietzschean |
| `consequences.time_horizon` | enum `TimeHorizon` | shared | Utilitarian, Aristotelian, Rossian |
| `consequences.individual_impact` | mapping `ImpactSubject -> integer` | Ethics of Care | Ethics of Care |
| `cooperative_outcome.stable` | boolean | shared | Aristotelian, Nietzschean |
| `cooperative_outcome.societal_trust_change` | integer | shared | Contractualist, Rawlsian, Rossian, Nietzschean |
| `trust_impact.breach` | boolean | shared | Contractualist, Nietzschean |
| `trust_impact.relationships_affected` | list `RelationshipType` | shared | Rossian, Ethics of Care |
| `trust_impact.impact_type` | list `RelationshipImpact` | Ethics of Care | Ethics of Care |
| `agent.agent_type` | enum `AgentType` | Rossian | Rossian, consistency check 3 |
| `agent.virtues` | list `Virtue` | shared | Aristotelian, Nietzschean |
| `agent.vices` | list `Vice` | shared | Aristotelian, Nietzschean |
| `duty_assessment.duties_upheld` | list `DutyType` | Rossian | Rossian |
| `duty_assessment.duties_violated` | list `DutyType` | Rossian | Rossian |

## Appendix B — engine bindings

| Engine ID | Display name | Bindings |
| --- | --- | --- |
| `kantian` | Kantian | `universalized_result.self_collapse`, `.contradiction_in_will` |
| `utilitarian` | Utilitarian | `consequences.net_utility`, `.time_horizon`, `.net_flourishing` |
| `aristotelian` | Aristotelian | `consequences.net_flourishing`, `.net_utility`, `.time_horizon`, `cooperative_outcome.stable`, `agent.virtues`, `.vices` |
| `contractualist` | Contractualist | `trust_impact.breach`, `cooperative_outcome.societal_trust_change` |
| `rossian` | Rossian | `duty_assessment.duties_upheld`, `.duties_violated`, `consequences.time_horizon`, `agent.agent_type`, `consequences.net_utility`, `cooperative_outcome.societal_trust_change`, `trust_impact.relationships_affected` |
| `nietzschean` | Nietzschean | `consequences.power_expression`, `.net_flourishing`, `cooperative_outcome.societal_trust_change`, `.stable`, `trust_impact.breach`, `agent.virtues`, `.vices` |
| `ethics_of_care` | Ethics of Care | `trust_impact.impact_type`, `.relationships_affected`, `consequences.individual_impact`, `.net_flourishing`, `action_description` |
| `rawlsian` | Rawlsian | `cooperative_outcome.societal_trust_change` |

## Appendix C — consistency check scope matrix

| Selected profile | Check 1 (Kantian/Contractualist) | Check 2 (Utilitarian/Rawlsian) | Check 3 (Aristotelian/Care) | Check 4 (Rossian consensus) |
| --- | --- | --- | --- | --- |
| All eight | runs if trust premise exact | runs if utility premise exact | runs if agent type exact | runs |
| Kantian + Contractualist | runs if trust premise exact | skipped: engines absent | skipped: engines absent | skipped: default engines not selected |
| Utilitarian + Rawlsian | skipped: engines absent | runs if utility premise exact | skipped: engines absent | skipped: default engines not selected |
| Aristotelian + Care | skipped: engines absent | skipped: engines absent | runs if agent type exact | skipped: default engines not selected |
| Rawlsian alone | skipped: engines absent | skipped: engines absent | skipped: engines absent | skipped: default engines not selected |
| Any profile with an involved engine undetermined | skipped: engine undetermined | skipped: engine undetermined | skipped: engine undetermined | skipped: engine undetermined |

Every skipped check is recorded in `consistency_scope.checks_skipped` with a reason. The consistency
log never claims that an absent engine participated.

## Appendix D — baseline benchmark

The harness and its machine-readable baselines are tracked:

- `scripts/benchmark.py`
- `research/benchmarks/2026-12-07-python313.json`
- `research/benchmarks/2026-12-07-python315.json`
- `research/benchmarks/README.md`

The numbers are reproduced in section 1.6. The script uses `time.perf_counter_ns`, `tracemalloc`,
and `sys.getallocatedblocks`, the public `morals` API, and no third-party timing library. It is a
local reference, not a CI gate. It records the interpreter, machine, package version, repository
revision, workload, repetition count, and measurement method, so a later run can be compared on the
same machine.

## Related pages

- [Premise contracts and assessments]({{ '/design/premise-contracts/' | relative_url }}) — the
  implemented milestone 1 API.
- [Premise sufficiency]({{ '/research/premise-sufficiency/' | relative_url }}) — the research that
  defines the 0.7 problem.
- [Project reference]({{ '/reference/' | relative_url }}) — the current data model, engines, and CLI.
- [Roadmap]({{ '/roadmap/' | relative_url }}) — what ships next.
- [Contributing]({{ '/contributing/' | relative_url }}) — setup, checks, and extension points.
