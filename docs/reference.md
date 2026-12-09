---
layout: landing
title: "Project reference"
description: "Every part of Objective Morality: architecture, data model, enums, engines, runner, JSON, CLI, scripts, packaging, extension points, limitations, and audit trail."
permalink: /reference/
---

# Project reference

This page explains the whole project. It is the page to read when you need to know what a field means, which model reads it, how a verdict is produced, or where to change something. It assumes you can read Python but not that you have seen this repository before.

## Contents

- [What this project is](#what-this-project-is)
- [Design principles](#design-principles)
- [Repository map](#repository-map)
- [Execution flow](#execution-flow)
- [The data model](#the-data-model)
- [Enums](#enums)
- [The eight engines](#the-eight-engines)
- [Premise definitions and typed views](#premise-definitions-and-typed-views)
- [The runner](#the-runner)
- [JSON format](#json-format)
- [Assessment document contract](#assessment-document-contract-versioned)
- [CLI](#cli)
- [Scripts and generated docs](#scripts-and-generated-docs)
- [Packaging and Python API](#packaging-and-python-api)
- [Extension points](#extension-points)
- [Limitations and non-goals](#limitations-and-non-goals)
- [Audit-trail recipe](#audit-trail-recipe)
- [Glossary](#glossary)

## What this project is

Objective Morality has two goals.

1. **Make moral disagreement testable.** Most philosophers do not agree on everything, but different traditions often converge on a particular case for different reasons. This project makes eight traditions evaluate the same structured premises, so a student can ask where they converge and which assumption accounts for a disagreement.
2. **Give an AI provider something to point at.** An application can call the engine before an assistant answers or acts, apply its own policy to the verdicts, and keep an audit record of the premises, the judgments, the engine version, the engine revision, the policy version, and the decision. A reviewer can then replay the record and separate "the engine judged this" from "the provider chose this."

"Objective" here does not mean that the engine discovers a single moral truth. It means the inputs are explicit, the rules are deterministic and inspectable, and two people can reproduce the same comparison.

## Design principles

- **Explicit premises.** Most models read only the structured fields. Ethics of Care also reads care-related keywords in `action_description`. A changed fact should be encoded as a changed premise; two differently worded user questions can reuse the same saved case, but rewriting the case description is a different input.
- **Reproducibility.** The same complete input, engine configuration, and engine revision produce the same verdicts. Replay checks the recorded versions and outputs; it is not proof that a record was never edited.
- **Independent traditions.** Each engine is a separate model with its own question and vocabulary. The runner compares them rather than averaging them into one score.
- **Comparison over consensus.** Agreement is information; disagreement is also information. The consistency report points at tensions without calling them errors.
- **Deterministic rules.** Given the same context and the same engine revision, the verdicts are the same. No network, no hidden model call, no randomness.
- **Auditable records.** The guardrail module records the premises, evidence, verdicts, versions, and decision so a third party can replay them.
- **Human judgment stays visible.** The weights, the premises, the case selection, and the release policy are choices. The documentation says so.

## Repository map

```text
ObjectiveMorality/
├── morals/                        The engine package
│   ├── README.md                  Package navigation and reading order
│   ├── __init__.py                Public API re-exports
│   ├── _version.py                Runtime version (keep in sync with pyproject.toml)
│   ├── philosophy/                The coded philosophy: no I/O, no policy
│   │   ├── premises.py            Input model: enums and frozen dataclasses
│   │   ├── values.py              Verdict types and GOOD/BAD/NEUTRAL mapping
│   │   ├── engine.py              EngineResult and MoralEngine abstraction
│   │   ├── runner.py              Runs the eight engines, consistency checks
│   │   └── traditions/            One file per ethical tradition
│   ├── application/               Provider policy
│   │   └── guardrail.py           Authorization policy, audit record, replay
│   ├── adapters/                  Serialization, schema, results, provenance
│   │   ├── serialization.py       JSON save/load manager
│   │   ├── schema.py              JSON Schema, template, and validator
│   │   ├── results.py             Versioned structured result document
│   │   ├── comparison.py          Versioned two-case comparison document
│   │   └── revision.py            Deterministic engine source hash
│   ├── data/                      Bundled cases and the public catalog
│   │   ├── catalog.py             BUNDLED_CASES, PUBLIC_GALLERY_CASES, ...
│   │   ├── cases.py               load_bundled_case, bundled_case_names
│   │   └── cases/                 The 15 bundled case JSON files
│   ├── cli/                       Command-line surfaces
│   │   ├── main.py                One-shot CLI: arguments and dispatch
│   │   ├── reporting.py           Text, Markdown, and JSON presentation
│   │   ├── demo.py                Nine-case demo (`morals demo`)
│   │   └── render.py              Human-readable demo output
│   ├── __main__.py                `python3 -m morals`
│   └── py.typed                   Typed-package marker
├── scripts/                       Generators, checks, and the replay CLI
├── docs/                          Jekyll site
├── tests/                         Pytest suite and regression fixtures
├── AGENTS.md                      Engineering standards for humans and agents
├── CLAUDE.md                      Imports AGENTS.md
├── pyproject.toml                 Packaging, ruff, mypy, pytest configuration
├── LICENSE                        MIT
├── CHANGELOG.md                   Development milestones and release notes
└── RELEASING.md                   Maintainer release procedure and versioning policy
```

Dependencies point inward: `cli/` and `application/` depend on `philosophy/`; `adapters/`
depends on `philosophy/`; `philosophy/` imports nothing outside its folder. Consumers
import from the package root, `from morals import ...`.

## Execution flow

```text
story
  → MoralContext (structured premises) or AssessedCase (partial premises)
  → MoralEngineRunner.run_engines(action, context)        # complete-case adapter
  → MoralEngineRunner.run_case(action, assessed_case)     # status-aware core
  → selected engines evaluate through one decision loop
  → EngineDecision values (determined or undetermined)
  → EngineResult dictionary (value_obj, value_str, quality, core), or ProfileResult
  → cli/render.display_results(), or
  → guardrail audit record → JSON → replay
```

## The data model

`MoralContext` is a frozen dataclass. It combines six nested premises with a human-readable description. Every nested premise is also a frozen dataclass with defaults, so a caller can supply only the fields a particular argument uses.

| `MoralContext` field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `universalized_result` | `UniversalizedResult` | all false | Kantian universalization premises |
| `consequences` | `Consequences` | zeros, medium horizon, no impacts | Consequentialist and character metrics |
| `cooperative_outcome` | `CooperativeOutcome` | stable, no trust change | Cooperation and social-trust premises |
| `trust_impact` | `TrustImpact` | no breach, no relationships, no impacts | Relationship and trust premises |
| `agent` | `Agent` | `STRANGER`, no virtues or vices | Who acted and what character they showed |
| `duty_assessment` | `DutyAssessment` | no duties upheld or violated | Rossian duty premises |
| `action_description` | `str` | `"An action was performed."` | Human-readable label; the models do not parse it except for care keywords |

### `UniversalizedResult`

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `self_collapse` | `bool` | `False` | Universal adoption would defeat the practice itself |
| `contradiction_in_will` | `bool` | `False` | A rational agent could not will universal adoption |

### `Consequences`

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `net_flourishing` | `int` | `0` | Overall effect on human flourishing |
| `net_utility` | `int` | `0` | Overall effect on well-being before time discounting |
| `power_expression` | `int` | `0` | Nietzschean metric for agency and life-affirmation |
| `time_horizon` | `TimeHorizon` | `MEDIUM` | How far ahead the estimate looks |
| `individual_impact` | `dict[ImpactSubject, int]` | `{}` | Per-subject effects; positive helps, negative harms |

`effective_utility()` applies the time horizon: `SHORT` keeps the value, `MEDIUM` multiplies by 0.8, and `LONG` multiplies by 0.6, truncating to an integer.

### `CooperativeOutcome`

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `stable` | `bool` | `True` | Whether cooperation remained stable |
| `societal_trust_change` | `int` | `0` | Positive strengthens trust, negative weakens it |

### `TrustImpact`

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `breach` | `bool` | `False` | Whether trust was breached |
| `relationships_affected` | `list[RelationshipType]` | `[]` | Which relationships the action touched |
| `impact_type` | `list[RelationshipImpact]` | `[]` | How it touched them |

### `Agent`

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `agent_type` | `AgentType` | `STRANGER` | The actor's role or relation |
| `virtues` | `list[Virtue]` | `[]` | Positive character traits displayed |
| `vices` | `list[Vice]` | `[]` | Negative character traits displayed |

### `DutyAssessment`

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `duties_upheld` | `list[DutyType]` | `[]` | Rossian duties the action honors |
| `duties_violated` | `list[DutyType]` | `[]` | Rossian duties the action breaks |

### Validation and serialization

Every dataclass validates its own fields in `__post_init__` and raises `TypeError` for a wrong type. `MoralContext.to_dict()` and `from_dict()` convert between the object and a JSON-shaped dictionary. `to_json(path)` and `from_json(path)` do the file I/O. `MoralContextManager` wraps the file operations:

```python
from morals import MoralContextManager

manager = MoralContextManager("moral_data")
case = manager.load_context("library_shift")
manager.save_context(case, "my_library_shift")
print(manager.list_contexts())  # sorted names without .json
print(manager.context_exists("library_shift"))
```

A context name is one file-name component, not a path. `save_context`, `load_context`, and `context_exists` reject an empty name, `.`/`..`, a path separator, an absolute path, and an existing symlink whose target resolves outside the data directory. `list_contexts` omits files that fail the same check. These checks run at each operation; they are not a defense against another process changing the filesystem concurrently. The explicit-path `context_to_json` and `context_from_json` functions are unchanged.

All keys are required in `from_dict` except `Consequences.individual_impact`, which defaults to `{}`. Enum names are case-sensitive strings in JSON.

The 15 bundled cases ship inside the package at `morals/data/cases/`, so they load from an installed wheel regardless of the working directory. `load_bundled_case(name)` returns one as a `MoralContext`, and `bundled_case_names()` lists them. It accepts a bundled name only: a path, a name with a path separator or `..`, and any name outside the explicit catalog raise `ValueError`. `MoralContextManager` is still the tool for a writable directory: the demo and the examples write to a `moral_data` folder they create at runtime.

## Enums

The engine uses enums rather than loose strings so a misspelled duty or relationship fails early. `MoralEnumBase.from_str()` is the JSON boundary: it looks up a member by name and raises `ValueError` if the name is unknown.

<details>
<summary>Complete member inventory (generated)</summary>

{% include generated/enum-inventory.md %}

</details>

`DutyType` is intentionally closed. Its seven members are W. D. Ross's prima facie duties, and the Rossian weights assume exactly those duties. Do not add a member without a matching weight, tests, and documentation.

### Verdict types and the core mapping

Every philosophical verdict maps to one of three core values: `GOOD`, `BAD`, or `NEUTRAL`. The generated table below is produced by calling each verdict's own `to_core()` and `moral_quality()` methods.

A `quality` string summarizes **the implemented rule**, not independent proof of a tradition's full philosophical claim. In particular, the Rawlsian rule reads one author-supplied integer, `cooperative_outcome.societal_trust_change`, and uses non-negativity as its proxy for a just arrangement; the Kantian rule reads two author-supplied booleans; the Contractualist rule reads a breach flag and the same trust integer; and the Nietzschean fallback labels some no-breach, non-negative-flourishing cases as slave virtue. Human-readable CLI output states this rule scope, and the structured `quality` field retains the established text for audit-record compatibility.

{% include generated/value-table.md %}

## The eight engines

Each engine subclasses `MoralEngine` and implements
`evaluate_case(action: str, premises: <EnginePremises>) -> PhilosophicalMoralValue` over a typed,
frozen premise view. The inherited `evaluate(action, context)` is the complete-context compatibility
path over the same rule. The registry order is stable: Kantian, Utilitarian, Aristotelian,
Contractualist, Rossian, Nietzschean, Ethics of Care, Rawlsian.

The generated inventory below comes from `DEFAULT_ENGINE_REGISTRY` and the engine contracts:

{% include generated/engine-inventory.md %}

### Premise definitions and typed views

The complete reference for the contract layer is [Premise contracts and assessments]({{ '/design/premise-contracts/' | relative_url }}).
The 18 built-in definitions declare a stable key, value type, domain constraint, owner, version, and
`semantics_id`. The generated table below comes from the full eight-engine profile:

{% include generated/premise-inventory.md %}

An `EngineContract` declares the engine ID, display name, contract version, verdict type, optional
typed `premise_type`, and one `PremiseBinding` per field. A binding names the definition, the view
field, and the engine's interpretation. Composition deduplicates shared definitions and rejects a
key whose type, domain, version, owner, or `semantics_id` conflicts.

Each canonical engine has a frozen dataclass view in `morals/philosophy/premise_views.py` containing
only the fields it reads. Direct construction of a view is a trusted low-level path: it does not
validate or deep-freeze. `contract.premise_from_context(context)` validates and freezes the bound
leaves. `run_case` reads an `AssessedCase`, whose exact values have already been validated and
frozen.

### Assessments and provenance

`AssessedCase` stores only supplied premises. An absent key is unknown; it is not zero, false, or
neutral. An entry is:

- `Assessment.exact(value)` — a single assessed value. Exact zero is a value, not an unknown.
- `Assessment.constrained(IntegerRange(...))` or `Assessment.constrained(ValueSet(...))` — a
  non-exact set of admissible values.
- `Assessment.inapplicable(reason)` — the premise does not apply.

Each entry carries `AssessmentSource.SUPPLIED` or `AssessmentSource.CONVERTED`. The source survives
the assessment document round trip. A selected engine is **determined** only when every premise it
reads is exact; constrained, inapplicable, or absent premises produce an `UNDETERMINED` decision
with the unresolved keys. Undetermined is not `NEUTRAL`.

Readiness, as reported by `validate_assessment_for`, means the selected engines' required premises
are exact. It is not a claim of logical sufficiency; the separate 0.7.0 prepared-release report in
`analyze_sufficiency` examines finite and symbolic sufficiency. Missing information is not neutral
information, and an undetermined 0.6 decision does not establish that the supplied premises are
philosophically insufficient.

### Kantian

**Question:** Could everyone act on this principle without contradiction?

**Reads:** `universalized_result.self_collapse`, `universalized_result.contradiction_in_will`.

**Rule:** If either flag is true, return `IMPERMISSIBLE`; otherwise `PERMISSIBLE`.

**Core:** Impermissible is `BAD`; permissible is `GOOD`.

**Example:** The trolley switch case passes the test; the bridge case fails it in the bundled premises.

### Utilitarian

**Question:** What is the net effect on well-being over the given time horizon?

**Reads:** `consequences.effective_utility()`. If that value is zero, it falls back to `consequences.net_flourishing`.

**Rule:** Positive → `PERMISSIBLE`; negative → `IMPERMISSIBLE`; zero → `NEUTRAL`.

**Core:** Permissible `GOOD`, Impermissible `BAD`, Neutral `NEUTRAL`.

**Note:** The time discount applies to `net_utility`; the fallback to `net_flourishing` does not apply a second discount.

### Aristotelian

**Question:** What do the action and the agent's disposition say about their character?

**Reads:** `consequences.net_flourishing`, `consequences.time_horizon`, `consequences.effective_utility()`, `cooperative_outcome.stable`, `agent.virtues`, `agent.vices`.

**Rule:**

1. If flourishing is positive, the horizon is `SHORT`, and effective utility is negative → `INCONTINENT` (short-sighted).
2. If flourishing is negative and cooperation is unstable → `VICIOUS`.
3. If flourishing is negative and cooperation is stable → `VICIOUS` when vices are present, otherwise `INCONTINENT`.
4. If flourishing is positive and cooperation is stable → `VIRTUOUS` when virtues are present and vices are absent, otherwise `CONTINENT`.
5. If flourishing is positive and cooperation is unstable → `CONTINENT` when virtues are present, otherwise `INCONTINENT`.
6. If flourishing is zero → `CONTINENT` when stable, otherwise `INCONTINENT`.

**Core:** Virtuous `GOOD`; Vicious `BAD`; Continent and Incontinent `NEUTRAL`.

### Contractualist

**Question:** How does the action affect cooperation and social trust?

**Reads:** `trust_impact.breach`, `cooperative_outcome.societal_trust_change`.

**Rule:** A breach or a negative trust change → `IMPERMISSIBLE`; otherwise `PERMISSIBLE`.

**Core:** Impermissible `BAD`; permissible `GOOD`.

### Rossian

**Question:** Which duties does the action uphold and which does it violate?

**Reads:** `duty_assessment`, `consequences.time_horizon`, `consequences.net_utility`, `agent.agent_type`, `cooperative_outcome.societal_trust_change`, `trust_impact.relationships_affected`.

**Base weights:**

| Duty | Weight |
| --- | --- |
| `NON_MALEFICENCE` | 12 |
| `JUSTICE` | 10 |
| `FIDELITY` | 9 |
| `REPARATION` | 8 |
| `GRATITUDE` | 7 |
| `BENEFICENCE` | 6 |
| `SELF_IMPROVEMENT` | 5 |

**Modifiers:**

- Multiply every weight by the time modifier: `SHORT` 0.8, `MEDIUM` 1.0, `LONG` 1.2, truncating to an integer.
- If the agent is a `FRIEND` or `FAMILY_MEMBER`, add 3 to fidelity and 2 to gratitude.
- If `net_utility < -10`, add 4 to non-maleficence.
- If `societal_trust_change < -5`, add 3 to justice.
- Sum the weights of upheld and violated duties.
- The uncertainty threshold is `2 + len(duties_upheld) + len(duties_violated) + len(relationships_affected)`.
- If the absolute difference is below the threshold → `CONFLICTING`. Otherwise the larger side wins: upheld → `PERMISSIBLE`, violated → `IMPERMISSIBLE`.

**Core:** Permissible `GOOD`, Impermissible `BAD`, Conflicting `NEUTRAL`.

**Worked example:** In the original library-shift case, beneficence weighs 6 and fidelity weighs 9 + 3 for friendship = 12. The difference is 6; the threshold is 4, so the violated side wins and the verdict is Impermissible. When the friend releases you, the violated list is empty: 6 against 0, threshold 3, so the verdict is Permissible.

### Nietzschean

**Question:** How does the action express power, virtue, or resentment?

**Reads:** `consequences.power_expression`, `consequences.net_flourishing`, `cooperative_outcome.societal_trust_change`, `cooperative_outcome.stable`, `trust_impact.breach`, `agent.virtues`, `agent.vices`.

**Rule:** The engine computes six booleans:

- active: `power_expression > 2` and no breach.
- reactive: breach or `power_expression < 0`.
- life-affirming: `net_flourishing > 0` or `power_expression > 5`.
- life-denying: `net_flourishing < -5` or trust change `< -3`.
- from strength: `power_expression > 3` and more virtues than vices.
- from fear: `power_expression < 0` or cooperation unstable.

Then: active + affirming + strength → `MASTER_GOOD`; reactive + denying + fear → `SLAVE_BAD`; no breach and non-negative flourishing → `SLAVE_GOOD`; otherwise `SLAVE_BAD`.

**Core:** `MASTER_GOOD` and `SLAVE_GOOD` are `GOOD`; `MASTER_BAD` and `SLAVE_BAD` are `BAD`.

**Note:** The final branch is a deliberately skeptical default, not a neutral verdict.

### Ethics of Care

**Question:** Whose needs and relationships does the action support or undermine?

**Reads:** `trust_impact.impact_type`, `trust_impact.relationships_affected`, `consequences.individual_impact`, `consequences.net_flourishing`, and care-related keywords in `action_description`.

**Rule:**

1. `EXPLOITS` in the impact list → `UNCARING`.
2. A caregiver relationship (`PARENT_CHILD`, `CHILD_PARENT`, `CAREGIVER_RECEIVER`, `TEACHER_STUDENT`, `PROFESSIONAL_CLIENT`) combined with `WEAKENS` or `BREACHES_TRUST` → `UNCARING`.
3. A positive impact on a vulnerable subject (child, parent, recipient, student, employee, dissident, betrayed spouse, pushed person) or positive overall flourishing, together with care language or that vulnerable positive impact → `CARING`.
4. Otherwise score relationships: `NURTURES` + weight, `STRENGTHENS` + 0.8 × weight, `BUILDS_TRUST` + 0.6 × weight, `BREACHES_TRUST` − 1.2 × weight, `WEAKENS` − weight, `EXPLOITS` − 1.5 × weight. A score above 1 → `CARING`; below −1 → `UNCARING`; otherwise `NEUTRAL`.

**Core:** Caring `GOOD`, Uncaring `BAD`, Neutral `NEUTRAL`.

**Note:** The class also contains an `_assess_partiality()` helper that is not called by the current rule. `EthicsOfCareEngineBasic` is a legacy implementation and is not registered.

### Rawlsian

**Question:** Does the action undermine justice?

**Reads:** `cooperative_outcome.societal_trust_change`.

**Rule:** A negative trust change → `UNJUST`; otherwise `JUST`.

**Core:** Just `GOOD`, Unjust `BAD`.

**Note:** This implementation uses a decline in societal trust as a proxy for injustice. That is a deliberate simplification, and the reference should name it when the proxy matters to an argument.

## The runner

`MoralEngineRunner` owns an immutable default registry, a selected profile, and its own engine instances. The default order is the eight engines above. A new runner creates its own instances and a new runner copies the default registry, so registering a custom engine on one runner does not affect another runner or the class default.

```python
from morals import AssessedCase, MoralEngineRunner

runner = MoralEngineRunner()  # default eight
runner = MoralEngineRunner(select=["kantian", "rawlsian"])
runner = MoralEngineRunner(select=["Rawlsian"])  # an exact display name works too
runner.select(["ethics_of_care", "kantian"])  # registry order, not caller order

results = runner.run_engines("library_shift", case)  # complete-case adapter
profile = runner.run_case("partial", assessed_case)  # status-aware core
runner.register_engine("Stoic", StoicEngine())  # one runner only
```

`select` accepts stable IDs or exact display names, deduplicates repeats, and always returns the
selected engines in registry order. An empty, unknown, or ambiguous selection is rejected without
changing the current profile. A custom registration cannot reuse a canonical ID or display name;
it joins the default selection only when the runner has no explicit selection.

`run_case(action, assessed_case)` is the single evaluation core. It returns a `ProfileResult` with
one `EngineDecision` per selected engine. A decision is either `DETERMINED` with a verdict, or
`UNDETERMINED` with the `missing`, `constrained`, or `inapplicable` premise keys and no invented
value. The case's definitions must be compatible with every selected engine contract; a matching
key with a different version, type, domain, owner, or semantics is a conflict. An engine must return
a member of its contract's verdict type; `None` or another tradition's enum raises
`EngineVerdictError`, not an undetermined decision.

`ProfileResult.label` is the case label and `ProfileResult.action` is the action text actually
passed to the engines. Consistency messages use the action.

`run_engines(action, context)` is the complete-case compatibility adapter. It calls the same core
and returns the version-1 dictionary keyed by engine name. For a canonical complete-profile
selection, a precomputed execution plan reads, validates, and freezes the selected premise values at
the start of each run, then constructs the typed views and runs the same engine rules. The plan is
rebuilt when the selection or registration changes and reads the current context on every run, so a
later context change is observed by the next evaluation. Custom contracts use the generic
`CompleteContextCase` path, whose per-premise snapshot is lazy rather than atomic. `run_engines`
raises rather than fabricating a verdict if a selected engine is undetermined.
Each entry is an `EngineResult`:

| Key | Type | Meaning |
| --- | --- | --- |
| `value_obj` | `PhilosophicalMoralValue` | The engine's own verdict enum |
| `value_str` | `str` | The display label, such as `"Impermissible"` |
| `quality` | `str` | The engine's explanation of the label |
| `core` | `MoralValue` | `GOOD`, `BAD`, or `NEUTRAL` |

### Legacy complete-case compatibility

The complete-case interfaces remain supported and are separate from assessment execution:

- `MoralContext` still defaults every field, so an unset premise is a value there. Use an
  assessment document when absence must mean unknown.
- `MoralEngine.evaluate(action, context)` remains the complete-context path over the same
  `evaluate_case` rule; it is not a second decision rule.
- `run_engines(action, context)` remains the complete-case adapter and still returns the version-1
  dictionary. It raises if a selected engine cannot be determined; it does not return a fabricated
  verdict.
- The complete result document (`schema_version` `"1"`, no `document` field) is unchanged. A
  complete case run without `--engine` keeps that output.
- Comparison, sweep, and batch without a selection keep their version-1 documents.

Use `AssessedCase`, `run_case`, and the profile-result document for partial premises and
determined/undetermined decisions.

Each check declares the engines and premises it needs. It runs only when every named engine is
selected and determined, every named premise is exact, and every premise definition is compatible
with the definition the check expects; otherwise it is recorded as skipped with
`engine_not_selected`, `engine_undetermined`, `premise_not_exact`, `premise_incompatible`, or
`default_engines_not_selected`. A matching premise key alone does not establish compatibility. `ProfileResult.consistency_scope` lists what ran and why each
skipped check did not. `consistency_log` is replaced at the start of every run, so findings are
scoped to the current evaluation rather than accumulating across cases.

1. **Kantian–Contractualist divergence:** their core values differ while the absolute trust change is below 5.
2. **Utilitarian–Rawlsian tension:** utilitarian is `GOOD` and Rawlsian is `BAD`.
3. **Virtue–Care divergence:** the Aristotelian `value_obj` is `VIRTUOUS`, the Ethics of Care `value_obj` is `UNCARING`, and the agent is a friend or family member.
4. **Rossian uncertainty:** Rossian is `CONFLICTING` while at least five of the eight default engines are not neutral. This check requires all eight default engines, counts only those eight, and ignores custom extras. Its message calls the result an observation, not proof of consensus.

The consistency report is informational. A tension can be the interesting part of a case.

`display_results(action, context, results)` prints the context, a core verdict summary, a detailed analysis, the core mapping, a rule-scope interpretation note, and then `display_consistency_report()` prints any logged tensions.

## JSON format

A complete case looks like this:

```json
{
  "action_description": "I promised to cover a friend's library shift. I left to help a classmate study, without arranging cover.",
  "universalized_result": {
    "self_collapse": false,
    "contradiction_in_will": false
  },
  "consequences": {
    "net_flourishing": 0,
    "net_utility": 0,
    "power_expression": 0,
    "individual_impact": {},
    "time_horizon": "MEDIUM"
  },
  "cooperative_outcome": {
    "stable": true,
    "societal_trust_change": 0
  },
  "trust_impact": {
    "breach": false,
    "relationships_affected": [],
    "impact_type": []
  },
  "agent": {
    "agent_type": "FRIEND",
    "virtues": [],
    "vices": []
  },
  "duty_assessment": {
    "duties_upheld": ["BENEFICENCE"],
    "duties_violated": ["FIDELITY"]
  }
}
```

Rules for JSON:

- Every top-level and nested key is required except `Consequences.individual_impact`, which defaults to `{}`.
- Enum values are the member names, case-sensitive: `"FIDELITY"`, `"FRIEND"`, `"MEDIUM"`.
- `individual_impact` is an object whose keys are `ImpactSubject` names and whose values are integers.
- `context_from_json(path)` loads a file; `context_to_json(context, path)` writes one. `MoralContextManager` adds a data directory, `save_context`, `load_context`, `list_contexts`, and `context_exists`, with the single-file-name containment rule described under [Validation and serialization](#validation-and-serialization).

The [Add a case]({{ '/guides/add-a-case/' | relative_url }}) guide shows the Python, JSON-only, and fully specified paths. The generated table below lists the curated public cases; the `suicide` case is bundled for regression testing and the CLI but is deliberately excluded from public surfaces.

{% include generated/case-inventory.md %}

## CLI

The `morals` command is a one-shot interface to the same engine. The installed console script and `python3 -m morals` behave identically, and neither is interactive.

```sh
morals --help
morals --version          # 0.7.0
```

With no arguments, `morals` prints its help and exits 0. It does not run the demo; use `morals demo` for that.

| Command | What it does |
| --- | --- |
| `morals demo` | Run the original nine demonstration cases (text). |
| `morals run INPUT` | Evaluate a complete case or assessment document. `INPUT` is a JSON file, `-` for standard input, or `--case NAME`. |
| `morals analyze INPUT` | Report finite determination, relevance, reasons, acquisition, symbolic proofs, profile determination, and budget use. Supports explicit domains, research presets, explicit prior/cost models, budget overrides, and `--require-determined`. |
| `morals validate INPUT` | Validate a complete case or assessment and report readiness. |
| `morals new [--case NAME]` | Write a valid, editable case template, or export a bundled public case. |
| `morals compare INPUT INPUT` | Compare two cases' premises and verdicts. |
| `morals sweep INPUT` | Vary one scalar premise across a range or a set of values. |
| `morals batch [INPUT ...]` | Evaluate many cases and report descriptive aggregates. |
| `morals schema` | Print the JSON Schema for a case input. |
| `morals replay FILE [--allow-semantic-match]` | Replay a saved audit record; strict by default, with an explicit semantic opt-in. |
| `morals engines` | List canonical engine IDs, names, contract versions, premise counts, and verdict values. |
| `morals requirements` | Show selected-profile premise requirements and interpretations. |
| `morals cases` | List the public bundled cases. |

`run` and `validate` require exactly one input source. A missing input is a usage error (exit 2), not a wait on standard input; use `-` to read standard input explicitly.

```sh
morals run --case trolley_switch
morals run case.json --format json
morals run partial.json --engine rawlsian --format json
morals run partial.json --engine rawlsian --require-determined
morals analyze partial.json --engine rawlsian --reason
morals analyze partial.json --engine rawlsian --preset research --reason
morals analyze partial.json --engine rawlsian --domain domain.json --budget completions=500000
morals analyze partial.json --engine rawlsian --prior prior.json --costs costs.json
morals validate --case trolley_switch --engine rawlsian
morals requirements --engine aristotelian --engine ethics_of_care
cat partial.json | morals run - --engine rawlsian --format json
morals new --case trolley_switch -o my_case.json
morals compare --case trolley_switch --case trolley_fat_man --format json
morals sweep --case trolley_switch --premise consequences.net_utility --from -20 --to 20 --step 1
morals compare --case trolley_switch --case trolley_fat_man --engine kantian,rawlsian
morals sweep --case trolley_switch --premise consequences.net_utility --values 0,4,8 --engine utilitarian
morals batch --bundled --engine rawlsian --format json
```

`--engine` is repeatable and accepts stable IDs or exact display names; `compare`, `sweep`, and `batch` accept it as well. A complete case without `--engine` keeps the complete result document. A selected profile or an assessment document uses the profile-result document. An undetermined decision is a valid outcome and exits 0; `run --require-determined` still writes the result but exits 1 when any selected engine is undetermined. A selected `compare`, `sweep`, or `batch` uses a version-2 document that records the selected profile; without `--engine` the existing version-1 shapes are unchanged. Malformed input, an unsupported document family or version, and an unknown engine exit 1.

`analyze` is the sufficiency report, not a ninth verdict. It accepts a complete case or assessment; `--reason` computes reason families, `--foil VERDICT` adds foil-excluding cubes (one engine only), `--domain FILE` supplies a versioned explicit finite domain, `--preset research` supplies the labelled research slices, and `--prior/--costs` supply an explicit expected-cost model (one engine only). `--budget NAME=VALUE` overrides a resource pool for that call. An unsupported, conditional, incomplete, unknown, or counterexample result is valid and exits 0. A soft budget stop writes an honest partial document and exits 0; a hard stop writes the preserved partial document and exits 1. `--require-determined` exits 1 unless every selected engine is unconditionally determined, including a qualifying complete symbolic proof when the finite analysis is supported or unsupported only because the applicable domain is unbounded. An exact assessment outside the declared finite domain or an empty assessment/declaration intersection does not qualify. The document is always written. See [Analyze a case]({{ '/guides/analyze/' | relative_url }}).

Every output-producing command accepts `-o/--output FILE`; the default is standard output. `run`, `validate`, `replay`, `engines`, `requirements`, and `cases` accept `-f/--format`. `run`, `replay`, `engines`, `requirements`, and `cases` support `text`, `json`, and `markdown`; `validate` supports `text` and `json`. Complete `run` reports keep their existing text, JSON, and Markdown shapes. Profile-result reports identify each determined or undetermined engine, its unresolved premises, and the consistency scope. An output file that resolves to the command's own input file is refused.

### Result contract (versioned)

`run --format json` writes one document. `schema_version` versions the result contract separately from the package version.

```json
{
  "schema_version": "1",
  "case": {"name": "trolley_switch", "premises": {"action_description": "..."}},
  "engine": {"version": "0.7.0", "revision": "sha256 of the engine sources"},
  "verdicts": {"Kantian": {"value": "Permissible", "core": "GOOD", "quality": "..."}},
  "consistency": []
}
```

The premises are echoed so the document is self-contained for reproducibility. `build_result_document()` in `morals.adapters.results` builds it for any consumer, and the verdict keys are the same `value`/`core`/`quality` the audit record uses. This family is only for the canonical eight-engine profile; `build_result_document` raises a specific error for a selected or custom profile.

### Assessment document contract (versioned)

An assessment document is the partial-premise input. Its family identity is
`format: "objective-morality-assessment"` and `version: "1"`:

```json
{
  "format": "objective-morality-assessment",
  "version": "1",
  "label": "partial_kantian",
  "premises": {
    "universalized_result.self_collapse": {"value": false},
    "cooperative_outcome.societal_trust_change": {
      "constraint": {"kind": "integer_range", "maximum": -1}
    },
    "action_description": {"inapplicable": "No action text."}
  }
}
```

Each premise entry is exactly one of `{"value": ...}` (exact), `{"constraint": ...}`
(constrained), or `{"inapplicable": "reason"}`. An entry may also carry
`"source": "supplied"` or `"source": "converted"`; the default is supplied. An absent key is
unknown. A document without `format` and `version` is not silently parsed as an assessment; a
document with a `premises` field but no family identity is an error. The schema is generated by
`build_assessment_schema`, and `validate_assessment_document` applies the schema plus runtime
domain/constraint checks.

### Analysis input documents (versioned)

`analyze` uses three optional versioned input documents. Values are converted through the selected
engine's real premise definitions; no domain, prior, or cost model is inferred.

A finite domain declaration has `format: "objective-morality-domain"`, `version: "1"`, a `values`
mapping from premise key to a list of JSON values, an optional `note`, and an optional
`order_sensitive` list. A declared leaf bound by no selected engine is an error. A research preset
is selected only with `--preset research` and is labelled `EXPERIMENTAL_PRESET`.

```json
{
  "format": "objective-morality-domain",
  "version": "1",
  "values": {
    "cooperative_outcome.societal_trust_change": [-3, -2, -1, 0, 1, 2, 3]
  },
  "note": "reviewed explicit finite declaration"
}
```

A prior has `format: "objective-morality-prior"`, `version: "1"`, and `kind: "uniform"` or
`"factorized"`. Exact weights are integers or `{"numerator": ..., "denominator": ...}` objects
with a positive denominator and nonnegative numerator. A factorized prior records every classifier
leaf and every admissible value. Correlated priors are deferred to 0.8: the M8 benchmark measured
them above the approved memory ceilings, so a correlated input document is rejected with an
explicit message.

```json
{"format": "objective-morality-prior", "version": "1", "kind": "uniform"}
```

```json
{
  "format": "objective-morality-prior",
  "version": "1",
  "kind": "factorized",
  "per_leaf": {
    "universalized_result.self_collapse": [
      {"value": false, "weight": 1},
      {"value": true, "weight": 1}
    ],
    "universalized_result.contradiction_in_will": [
      {"value": false, "weight": 1},
      {"value": true, "weight": 1}
    ]
  }
}
```

This example is complete for the Kantian contract. A different selected engine needs that
engine's own leaves. A prior's support must also lie inside the effective assessment domain: if an
exact assessment fixes a leaf to `true`, a factor that assigns weight to `false` is rejected as
outside the declared domain. With an empty assessment, both Boolean values are admissible.

A cost document has `format: "objective-morality-costs"`, `version: "1"`, and `kind: "unit"` or
`"per_leaf"`. Per-leaf costs use the same exact-number form.

```json
{"format": "objective-morality-costs", "version": "1", "kind": "unit"}
```

`--budget` accepts the nine pool names (`completions`, `evaluations`, `validations`, `states`,
`scans`, `candidates`, `reasons`, `forks`, `profile_evaluations`) with nonnegative integer values.
The measured 0.7 defaults are 4,000,000 completions, 4,000,000 evaluations, 20,000 validations,
200,000 states, 40 scans, 40 candidates, 10 reasons, 10 forks, and 100,000 profile evaluations.
They are operation counts, not time or memory guarantees; the benchmark evidence is in
`research/benchmarks/`.

### Document families at a glance

| Input or output | Identity | Version |
| --- | --- | --- |
| Complete case input | `MoralContext` JSON, no `format`/`version` | input schema `1` |
| Assessment input | `format: "objective-morality-assessment"`, `version: "1"` | `1` |
| Complete result | No `document` field; `schema_version` | `1` |
| Profile result | `document: "profile-result"`; `schema_version` | `1` |
| Comparison | No discriminator beyond the shape; `schema_version` | `1` default, `2` selected |
| Sweep | No discriminator beyond the shape; `schema_version` | `1` default, `2` selected |
| Batch | No discriminator beyond the shape; `schema_version` | `1` default, `2` selected |
| Sufficiency analysis | `document: "sufficiency"`; `schema_version` | `1` |
| Analysis domain/prior/cost input | `format` and `version` on the document | `1` |
| Audit record | No `schema_version` for version 1; `"2"` for selected profile | `1` / `2` |

An explicit selected profile is signalled by `profile` in the version-2 adapter documents and by
`schema_version: "2"` plus `profile` in the audit record. A consumer should reject an unsupported
version rather than guessing.

### Profile result contract (versioned)

A selected or partial evaluation uses `build_profile_result_document(result)`. Its family is `"document": "profile-result"` with `schema_version` `"1"`, so a consumer can distinguish it from the complete result, whose shape has no `document` field.

```json
{
  "schema_version": "1",
  "document": "profile-result",
  "action": "withdraw support",
  "case": {
    "name": "mixed",
    "assessment": {"format": "objective-morality-assessment", "version": "1", "premises": {}},
    "definitions": [{"key": "...", "version": "1", "value_type": ["integer"], "domain_constraint": null, "owner": "...", "semantics_id": "..."}],
    "readiness": {"kantian": {"ready": true}, "ethics_of_care": {"ready": false, "missing": ["..."]}}
  },
  "consistency_definitions": [{"check_id": "...", "premises": [{"key": "...", "version": "1", "value_type": ["integer"], "domain_constraint": null, "owner": "...", "semantics_id": "..."}]}],
  "reproduction": {"custom_definitions": [], "custom_implementations": [], "note": "..."},
  "profile": {
    "engines": [{"id": "kantian", "name": "Kantian", "contract_version": "1", "implementation_id": "...", "canonical": true, "revision_covered": true}],
    "premises": [{"key": "...", "version": "1", "semantics_id": "...", "owner": "...", "required_by": ["..."], "interpretations": {}}]
  },
  "verdicts": {
    "Kantian": {"engine_id": "kantian", "status": "determined", "value": "Impermissible", "core": "BAD", "quality": "..."},
    "Ethics of Care": {"engine_id": "ethics_of_care", "status": "undetermined", "missing": ["..."], "constrained": [], "inapplicable": []}
  },
  "consistency": [],
  "consistency_scope": {"selected_engines": ["..."], "checks_run": [], "checks_skipped": [{"check_id": "...", "reason": "engine_not_selected", "detail": "..."}]},
  "engine": {"version": "0.7.0", "revision": "...", "revision_scope": "builtin_engine_sources_only", "revision_authentication": false, "premise_contract_version": "1"}
}
```

The document preserves the action separately from the case label, the effective assessment including values, constraints, and provenance, the selected identities in registry order, and every determined or undetermined decision. Undetermined entries have no `value` or `core`. `case.definitions` records the actual definition identity for every assessed premise, including premises used only by consistency checks, and `consistency_definitions` records the definitions each check expects. `reproduction` names the custom definitions and implementation IDs a caller must supply.

`engine.revision` covers the built-in engine source files listed in `ENGINE_FILES`; a custom engine has `canonical: false` and `revision_covered: false`, and its `implementation_id` identifies the class rather than claiming the package revision covers it. `revision_authentication` is `false`: the digest identifies source files, but it is not a signature, attestation, or proof that the code was not modified.

Each definition's `value_type` and `domain_constraint` are **machine signatures**, not display strings. A scalar is a one-element list such as `["integer"]`. A nested type is a structured list, for example an enum records its enum name and member names, and a list or mapping records its element or value signature. The signature exists so a consumer or replay check can compare definition identity exactly. Its embedded module names identify the implementing type for that comparison; they are not a promise that the module path is importable from outside the package. Consumers should compare the complete structure, accept the documented shapes, and reject an unknown form rather than assuming that a newer scalar string is equivalent. The human-readable `"type"` and `"domain"` fields in `definition.to_dict()` are separate presentation fields.

`validate_assessment_for(document, engine_ids, contracts=...)` validates an assessment document and reports per-engine readiness. Readiness is not logical sufficiency.

### Sufficiency document contract (versioned)

`analyze_sufficiency` and `morals analyze -f json` use `build_sufficiency_document(analysis)`. The
family is `"document": "sufficiency"` with `schema_version` `"1"`. The builder only traverses
retained records; it does not evaluate, search, prove, or charge a budget.

```json
{
  "document": "sufficiency",
  "schema_version": "1",
  "action": "assess the action",
  "case": {"name": "partial", "assessment": {}, "definitions": []},
  "selection": {"engine_ids": ["kantian"], "engines": [{"id": "kantian", "name": "Kantian", "contract_version": "1", "implementation_id": "...", "canonical": true, "revision_covered": true}]},
  "domain": {"strategies": ["contract_domain"], "declarations": {}},
  "engine": {"version": "0.7.0", "revision": "...", "revision_scope": "builtin_engine_sources_only", "revision_authentication": false, "premise_contract_version": "1"},
  "analysis": {"revision": "...", "revision_scope": "analysis_sources_and_symbolic_manifest", "revision_authentication": false, "symbolic_manifest_version": "0.7-m6-1"},
  "engines": [],
  "profile": null,
  "strict_determination": {"satisfied": false, "undetermined_engine_ids": ["kantian"], "scope": "per_engine_unconditional_determination", "note": "..."},
  "budget": {"caps": {}, "usage": {}, "terminated": false, "termination_kind": null, "termination_reason": null},
  "not_examined_engine_ids": [],
  "notes": []
}
```

Each engine record contains `id`, `name`, `contract_version`, `implementation_id`, `canonical`,
`revision_covered`, `status`, `reason`, `leaf`, `remedy`, `domain`, `constraint`, `determination`,
`claim_strength`, `claim_strength_scope`, `possible_verdicts`, `failures`, `scan`, `relevance`,
`sufficient_reasons`, `foil_excluding`, `foil_note`, `permissive`, `acquisition`,
`acquisition_status`, `acquisition_preflight`, `acquisition_note`, `expected_cost`,
`expected_cost_preflight`, `expected_cost_model`, `expected_cost_note`, `symbolic`,
`reason_target`, `reason_note`, `symbolic_note`, `permissive_note`, `budget_usage`, and `notes`.

- `claim_strength` is the finite scan's claim strength, or `null` with
  `claim_strength_scope: "none"`. Each symbolic proof carries its own claim strength.
- `possible_verdicts.witnessed` is a lower bound. `upper_bound` is `null` under an exhausted scan,
  never a guess. Failures are separate and are never verdicts.
- An unsupported or inconsistent finite analysis keeps `scan: null`, `determination: null` or
  `"inconsistent"`, and a specific reason/remedy. A symbolic proof can appear separately and never
  upgrades the finite claim.
- `sufficient_reasons` preserves each reason family's scope, establishment, target, sufficiency,
  minimality, hypothetical leaves, failures, and scans. Established and compatible-completion
  families are separate.
- `acquisition` is minimax only when analysed. `acquisition_status` is `"analysed"`,
  `"not_attempted"`, `"unavailable"`, or `"not_applicable"`. `not_attempted` carries
  `acquisition_preflight` with required/remaining state counts and a conservative-bound note.
  `expected_cost` appears only under the named prior and cost model; exact rational fields use
  `{"numerator": ..., "denominator": ...}` objects, and `rounded_float_fields` names the rounded
  views.
- `symbolic` reuses the `ThresholdProof` record, including status, eligibility, fragment, effective
  domain, claim strength, witnesses, and `possible_verdicts` only when complete.
- `profile` is present only for a multi-engine selection whose profile determination was attempted.
  It uses canonical `successful_witnesses`; `derived` fields are labelled as derived, and the
  report is not a consensus or aggregate verdict.
- `strict_determination` records the authoritative per-engine result used by the CLI gate:
  `satisfied`, `undetermined_engine_ids`, a `scope` of `per_engine_unconditional_determination`,
  and a note that it is not profile determination, a consensus, or an aggregate verdict.
- `budget` records the exact caps, cumulative usage, termination flag, soft/hard kind, and
  originating pool. Budget counts are operations, not time or memory guarantees.

The top-level `notes` list records the finite/symbolic scope, unsupported/incomplete/failure
meaning, established/hypothetical distinction, profile scope, budget meaning, and deferred work.
The full field list and status vocabulary are tested in `tests/test_sufficiency_document.py`.

### Comparison contract (versioned)

`morals compare --format json` writes one document with `schema_version` `"1"`. `build_comparison_document()` in `morals.adapters.comparison` builds it for any consumer.

```json
{
  "schema_version": "1",
  "cases": [
    {"name": "original", "premises": {}},
    {"name": "modified", "premises": {}}
  ],
  "premise_diff": [{"path": "consequences.net_utility", "op": "changed", "left": 4, "right": 10}],
  "verdicts": [
    {"engine": "Kantian",
     "left": {"value": "Permissible", "core": "GOOD", "quality": "..."},
     "right": {"value": "Permissible", "core": "GOOD", "quality": "..."},
     "value_changed": false, "core_changed": false}
  ],
  "summary": {"engines": 8, "value_changed": 2, "core_changed": 1,
              "value_changed_only": 1, "unchanged": 6},
  "consistency": {"left": [], "right": []},
  "engine": {"version": "0.7.0", "revision": "sha256 of the engine sources"}
}
```

The verdict entries follow the runner registry order, not a separate CLI list. `value_changed` compares the traditions' own verdict labels; `core_changed` compares the GOOD/BAD/NEUTRAL mapping. They are independent: a verdict can change while its core value stays the same. A `premise_diff` entry has `path`, `op` (`changed`, `added`, or `removed`), and the `left`/`right` values that apply to that operation.

Premise differences are computed over *effective* premises, after both cases are parsed into a `MoralContext`, so a missing optional field and an explicit default compare as equal. Dictionaries are compared key by key and lists are compared as ordered sequences with multiplicity. The Rossian and Nietzschean rules count entries, so multiplicity matters to them. Order also matters to the current Ethics of Care implementation, which accumulates floating-point relationship weights in list order before truncating the total. That is a known numerical limitation of the algorithm, not an intended philosophical property: reordering identical relationships can change the truncated score and the verdict. The comparison preserves order so it reports the difference the engine sees. The algorithm is unchanged in this release.

The comparison reports observed differences. It never names a single premise as the cause of a changed verdict, because a comparison may change several premises at once.

### Sweep contract (versioned)

`morals sweep --format json` writes one document with `schema_version` `"1"`. `build_sweep_document()` in `morals.adapters.sweep` builds it for any consumer. A sweep varies exactly one scalar premise; `sweepable_leaf_paths()` lists the dotted paths that can be varied, and `sweep_leaf_kind()` returns `integer`, `boolean`, or `enum` for one path. List and dictionary premises are rejected.

```json
{
  "schema_version": "1",
  "case": {"name": "trolley_switch", "premises": {"action_description": "..."}},
  "swept": {"path": "consequences.net_utility", "kind": "integer", "base_value": 4},
  "points": [
    {"value": -2, "premises": {"consequences": {"net_utility": -2}},
     "verdicts": {"Utilitarian": {"value": "Impermissible", "core": "BAD", "quality": "..."}},
     "consistency": []},
    {"value": -1, "premises": {"consequences": {"net_utility": -1}},
     "verdicts": {"Utilitarian": {"value": "Permissible", "core": "GOOD", "quality": "..."}},
     "consistency": []}
  ],
  "transitions": [
    {"engine": "Utilitarian", "from_index": 0, "to_index": 1,
     "from_value": -2, "to_value": -1,
     "from_verdict": "Impermissible", "to_verdict": "Permissible",
     "from_core": "BAD", "to_core": "GOOD", "core_changed": true}
  ],
  "stable_runs": [
    {"engine": "Kantian", "start_index": 0, "end_index": 1,
     "start_value": -2, "end_value": -1, "count": 2,
     "verdict": "Permissible", "core": "GOOD"}
  ],
  "summary": {"evaluations": 2, "engines": 8, "value_transitions": 1,
              "core_transitions": 1, "value_only_transitions": 0,
              "stable_engines": 7, "stability_scope": "tested_values_only"},
  "consistency": [],
  "engine": {"version": "0.7.0", "revision": "sha256 of the engine sources"}
}
```

The snippets abbreviate long arrays with `...`; a real document lists every point, every engine, and the full effective premises. `points` are in tested order and each records the exact effective premises evaluated. A **transition** is a change in one engine's verdict between two consecutive points; it carries both indices and both values, so repeated values stay distinguishable. A **stable run** is a maximal run of consecutive points with one unchanged verdict. `stability_scope` is always `"tested_values_only"`: stability is observed only across the tested values, and an untested value may differ. A transition with `core_changed` false is a tradition-verdict change that leaves the GOOD/BAD/NEUTRAL classification alone. The document makes no probability or confidence claim.

### Batch contract (versioned)

`morals batch --format json` writes one document with `schema_version` `"1"`. `build_batch_document()` in `morals.adapters.batch` builds it for any consumer.

```json
{
  "schema_version": "1",
  "cases": [
    {"index": 0, "name": "trolley_switch", "source": "trolley_switch", "status": "ok",
     "errors": [], "result": {"schema_version": "1", "verdicts": {"...": {}}}},
    {"index": 1, "name": "broken", "source": "broken.json", "status": "error",
     "errors": ["$.consequences: required field is missing"]}
  ],
  "summary": {
    "total_cases": 2, "evaluated": 1, "errors": 1,
    "verdict_distributions": {"Kantian": {"Permissible": 1}},
    "core_distributions": {"Kantian": {"GOOD": 1, "BAD": 0, "NEUTRAL": 0}},
    "core_totals": {"GOOD": 7, "BAD": 0, "NEUTRAL": 1},
    "unanimous_cases": [],
    "non_unanimous_cases": [{"index": 0, "name": "trolley_switch", "source": "trolley_switch"}],
    "unanimous_count": 0, "non_unanimous_count": 1
  },
  "core_agreement": [
    {"index": 0, "name": "trolley_switch", "source": "trolley_switch", "unanimous": false,
     "groups": {"GOOD": ["Kantian", "...", "Rawlsian"], "NEUTRAL": ["Ethics of Care"]},
     "plurality_cores": ["GOOD"], "plurality_tied": false}
  ],
  "consistency": [],
  "engine": {"version": "0.7.0", "revision": "sha256 of the engine sources"}
}
```

This snippet abbreviates long arrays with `...`; a real document lists all eight engines and every case. `cases` keeps input order, and every case carries an `index` and its `source` so duplicate labels stay distinct. A valid case embeds the full result document under `result`. An input failure (unreadable or invalid) keeps its `errors` and has no `result` or `premises`, because no context was built. A case that validates but fails during evaluation also has `status` `"error"` and `errors`, but keeps the effective `premises` it was evaluating, so the numerical failure can be investigated independently. The aggregates cover the evaluated cases only. `verdict_distributions` counts each tradition's own labels; `core_distributions` always lists `GOOD`, `BAD`, and `NEUTRAL`; `core_totals` pools across the eight engines. A **unanimous** case has the same core for all eight engines. `core_agreement` lists each case's groups by core value and every `plurality_cores` entry tied for the most engines, with no arbitrary winner. Agreement is a descriptive count, not correctness or a statistical frequency.

### Selected-profile adapter documents (version 2)

`compare`, `sweep`, and `batch` accept `--engine` (repeatable or comma-separated) and the
corresponding Python functions accept an optional `engine_ids` sequence. An explicit selection
writes `schema_version` `"2"`:

```json
{
  "schema_version": "2",
  "profile": {
    "engine_ids": ["kantian", "rawlsian"],
    "engines": [{"id": "kantian", "name": "Kantian", "contract_version": "1",
                 "implementation_id": "...", "canonical": true, "revision_covered": true}]
  },
  "engine": {"version": "0.7.0", "revision": "...",
             "revision_scope": "builtin_engine_sources_only",
             "revision_authentication": false, "premise_contract_version": "1"}
}
```

The rest of each version-2 document keeps its version-1 field meanings. `compare` evaluates
both sides under the same selected profile and adds per-side `consistency_scope`. `sweep`
composes the profile once, evaluates each point with a fresh assessed case, keeps the explicitly
swept premise even when no selected engine reads it, and adds one `consistency_scope` that
describes the complete-case points. `batch` uses profile-result documents for its per-case
results, computes distributions and agreement only over the selected engines, and marks
`agreement_scope` as `"selected_profile"`. A one-engine profile sets `single_engine` to `true`,
`cross_tradition_agreement_applicable` to `false`, `agreement_scope` to
`"not_applicable_single_engine"`, and reports no unanimity or core-grouping statistics; its individual
verdict and core distributions remain. Those fields make the limitation machine-readable rather than
leaving a one-engine "unanimous" count to be misread as cross-tradition agreement.

A selected engine that is undetermined is recorded with status `"undetermined"`, excluded from
the distributions, and counted separately in `summary.undetermined`; it is never counted as
`NEUTRAL`. An input, conversion, premise-validation, or arithmetic failure is isolated to its case and keeps
its errors as in version 1; an invalid case does not discard unrelated valid results. An engine
verdict-contract failure is treated as an implementation error and propagates. The CLI exits 1 if a
batch has an error or an undetermined case. Without `--engine`, all three adapters keep the
version-1 shape, including the eight-engine batch result document.

### Input schema (versioned)

`morals schema` prints JSON Schema draft-07 for a case input, generated from the engine's enums and dataclasses. `INPUT_SCHEMA_VERSION` versions the contract, and `$id` points at `.../schemas/case-input-v1.json`. An AI agent can read the schema, build a case, and call `run`. `build_case_template()` in `morals.adapters.schema` returns a complete, valid starting document built from the model defaults; `morals new` writes it as JSON.

The CLI validator (`validate_case`) is deliberately stricter than the Python API: it rejects unknown object keys and reports every error at once, while `MoralContext.from_dict` ignores unknown keys and raises on the first error. One difference is unavoidable: JSON Schema draft-07 counts an integral float such as `4.0` as an integer, but the dataclasses require a true `int`, so `validate_case` rejects `4.0` through its final dataclass round-trip.

### Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Success: help, version, demo, a completed run, comparison, or sweep (any verdict), a fully evaluated batch, a valid case, a written case file, schema, a matching replay, engines, cases, a valid analysis (including unsupported, conditional, incomplete, unknown, or counterexample results), or a soft budget stop |
| 1 | Runtime error: missing or unreadable file, invalid UTF-8, invalid or too-deeply-nested JSON, a number too large to parse or evaluate, invalid case, malformed analysis input document, replay mismatch, output write failure, refusing to replace an existing file without `--force`, refusing to overwrite a packaged case, input/output collision, a sweep that cannot be built, a batch with at least one failed or undetermined case, a hard analysis budget stop, or an unmet `analyze --require-determined` |
| 2 | Usage error: missing or conflicting input, mixed comparison inputs, an invalid sweep domain, an evaluation cap exceeded, unknown flag, conflicting analysis inputs, domain plus preset, prior/cost mismatch or multi-engine use, an empty engine token, multi-engine foil, or an invalid budget override |

An unfavorable moral verdict is not a failure. `run --case mass_surveillance` exits 0 even when the engines return bad verdicts. With `--format json`, a runtime error is written to standard error as `{"error": "..."}`, with an added `"errors"` list when the case failed validation.

`morals cases` lists the curated public cases. The `suicide` case stays bundled for regression and the demo but is never listed and cannot be loaded with `--case`; it can still be run from its file or through `morals demo`.

To add a case to the demo, follow the pattern in `morals/cli/demo.py`: construct the context, call `run_engines` with a unique name, and add a matching `display_results` call from `morals.cli.render`. Add reusable cases to `morals/data/cases/` and `morals/data/catalog.py`.

## Scripts and generated docs

| Script | What it does |
| --- | --- |
| `python3 -m scripts.generate_docs` | Regenerates the data, README blocks, example output, enum/value/case inventories, and the saved audit record. `--check` writes nothing and fails if anything is stale. |
| `python3 -m scripts.generate_comparison` | Refreshes `docs/_data/trolley.json` for the homepage. |
| `python3 -m scripts.generate_gallery` | Refreshes `docs/_data/gallery.json` for the curated gallery. |
| `python3 -m scripts.check` | Runs ruff, ruff format check, mypy, pytest, and `generate_docs --check`. |
| `python3 -m scripts.benchmark` | Measures representative workloads with median timings and distinct memory metrics. `--json PATH` writes a machine-readable baseline; `--compare PATH` compares a later run. It is a local tool, not a CI gate. |
| `python3 -m scripts.replay_audit <file>` | Replays a saved audit record and reports the verdict, decision, profile, contract-identity, package-version, engine-revision, and policy-version comparisons. Exits 0 only on a strict match. |
| `morals/data/catalog.py` | Not a command; the module holds the explicit `BUNDLED_CASES`, `PUBLIC_GALLERY_CASES`, and `PUBLIC_HOMEPAGE_CASES` tuples. `scripts/case_catalog.py` re-exports them for older imports. |

CI runs pytest and `generate_docs --check` on Python 3.11, 3.12, 3.13, 3.14, and 3.15, with a non-blocking experimental 3.16 job. Linting is local only; `scripts.check` is the local gate.

## Packaging and Python API

Objective Morality 0.7.0 is the version documented here. The 0.6.0 release was the previous published release; check the project release page for the current publication status. Both require Python 3.11 or later and have no runtime dependencies. The 0.5.0 artifacts remain available on [PyPI](https://pypi.org/project/objective-morality/) with their historical Python 3.9 compatibility and predate the assessment, selection, and adapter surfaces. If your package index still serves 0.5.0, use a checkout of the 0.6.0 tag until it is updated.

```sh
python3 -m pip install objective-morality
python3 -m pip install -e ".[dev]"   # contributors, from a clone
morals --help     # console script, same as python3 -m morals
```

The public API is the `morals` package root: `from morals import ...`. It exports
`MoralContext` and its nested types, the engines and `MoralEngineRunner`, the verdict
types, `MoralContextManager`, the guardrail policy, `AuditProfile` / `AuditEngineIdentity`, and replay functions,
`context_from_json` / `context_to_json`, `load_bundled_case` / `bundled_case_names`,
`build_case_schema` / `build_case_template` / `validate_case`,
`build_result_document` / `verdict_summary`, `build_comparison_document` /
`compare_premises` / `PremiseDiff`, `build_sweep_document` /
`sweepable_leaf_paths` / `sweep_leaf_kind`, `build_batch_document`, and the
`INPUT_SCHEMA_VERSION` / `RESULT_SCHEMA_VERSION` / `COMPARISON_SCHEMA_VERSION` /
`SWEEP_SCHEMA_VERSION` / `BATCH_SCHEMA_VERSION` constants, the corresponding
`*_SELECTION_SCHEMA_VERSION` constants, and `AUDIT_SELECTED_SCHEMA_VERSION`. The 0.6 contract,
assessment, profile, and selected-document surface adds `PremiseDefinition`, `EngineContract`,
`PremiseBinding`, `ProfileContract`, `compose_engine_contracts`, `AssessedCase`, `Assessment`,
`IntegerRange`, `ValueSet`, `EngineDecision`, `ProfileResult`, `builtin_engine_contract` /
`builtin_engine_contracts`, `PREMISE_DEFINITIONS`, `build_assessment_schema`,
`load_assessment_document`, `validate_assessment_document`, `validate_assessment_for`,
`assessment_document_from_case`, `build_profile_result_document`, `AuditProfile`, and
`AuditEngineIdentity`. The folders under
`morals/` are internal and may be reorganized between releases.

The prepared 0.7.0 surface adds `analyze_sufficiency`, `build_sufficiency_document`,
`SufficiencyAnalysis`, `EngineSufficiency`, `EngineFiniteAnalysis`, `EngineSelection`,
`analysis_revision`, `SUFFICIENCY_DOCUMENT_KIND`, `SUFFICIENCY_SCHEMA_VERSION`, the analysis
record and status types (`Scan`, `Relevance`, `Reason`, `ReasonSet`, `FoilReport`,
`PermissiveResult`, `AcquisitionResult`, `ExpectedCostResult`, `ThresholdProof`, `ProfileReport`,
and their supporting records), the budget types (`BudgetLedger`, `BudgetUsage`, `BudgetPool`,
`ResourceBudget`, `BudgetExhausted`), and the explicit prior/cost models. These names are
resolved lazily on first access so `import morals` does not load the computation or analysis
adapters. The curated surface excludes internal mechanisms such as `prove_threshold`, `SymInt`,
`Classifier`, `Verdict`, `build_engine_analysis`, and `profile_determination`. `CorrelatedPrior`
is internal implementation code and is deferred to 0.8.

`morals.__version__` is the package version. It is declared in `morals/_version.py`
and `pyproject.toml`; bump both together at release time. `morals/py.typed` marks the
package as typed. `CHANGELOG.md` records the development milestones, and `RELEASING.md`
documents the versioning policy and the maintainer release procedure. The release workflow
(`.github/workflows/release.yml`) builds and verifies the artifacts and creates the GitHub
Release; publication is the separately dispatched `.github/workflows/publish.yml`, which
publishes an existing release without rebuilding it.

In 0.2.0 the `MoralContext.to_json` and `MoralContext.from_json` convenience methods
were removed. Use `context_to_json` / `context_from_json` for one file, or
`MoralContextManager` for a data directory. The JSON field names and file format are
unchanged.

In 0.3.0 the console script became a one-shot CLI. Bare `morals` now prints help instead
of running the demo; use `morals demo` for the nine cases. The bundled cases moved from
`moral_data/` into the package at `morals/data/cases/`, so they ship with the wheel;
`moral_data/` is now a writable directory the demo and examples create at runtime. The
verdicts, JSON case format, and audit-record format are unchanged.

In 0.4.0 the CLI gained `morals new` and `morals compare`. `new` writes a valid, editable
template or exports a bundled case; `compare` evaluates two cases and reports premise
differences and verdict changes. The comparison adds a versioned document contract; the
engine rules, verdicts, bundled case contents, input format, result format, and audit
records are unchanged. JSON parsing now reports an integer literal that is too large as
a clean error instead of a traceback.

In 0.5.0 the CLI gained `morals sweep` and `morals batch`. `sweep` holds every premise
constant except one scalar premise and reports each verdict, the observed transitions,
and the stable runs across the tested values; it states that stability is observed only
within the tested domain. `batch` evaluates a collection of cases and reports
descriptive verdict and core distributions, unanimity counts, and core groupings,
including tied pluralities without choosing a winner. Both add versioned document
contracts and are available from the Python API. The engine rules, verdicts, bundled
case contents, input format, result format, and audit records are unchanged. Statistical
and probabilistic uncertainty modeling remains future work; these reports are
deterministic descriptions of the implemented models.

The prepared 0.7.0 release adds the separate sufficiency report without changing the 0.6
evaluation path. `analyze_sufficiency`, `morals analyze`, and the versioned sufficiency
document report finite determination over a declared domain, relevance, established and
hypothetical reasons, acquisition, audited symbolic proofs, selected-profile determination,
and budget use. The 0.6.0 release was the previous published release; check the release page for the
current status of 0.7.0. Correlated priors are deferred to 0.8 because their
measured construction memory exceeded the approved ceilings.

## Extension points

- **Read the 0.6 design record:** [Premise architecture and engine independence]({{ '/design/premise-architecture/' | relative_url }}) records the approved architecture, implementation notes, and remaining release gates.
- **Use the implemented contract layer:** [Premise contracts and assessments]({{ '/design/premise-contracts/' | relative_url }}) documents the definitions, engine contracts, typed views, assessed cases, and profile-result document.
- **Start the 0.6 workflow:** [Start with the 0.6 release]({{ '/guides/getting-started/' | relative_url }}) walks through assessments, selection, adapters, and audit replay.
- **Analyze a partial case:** [Analyze a case]({{ '/guides/analyze/' | relative_url }}) walks through finite domains, reasons, acquisition, symbolic proofs, profiles, budgets, and strict determination.
- **Read the analysis vocabulary:** [Analysis semantics]({{ '/research/analysis-semantics/' | relative_url }}) separates verdicts from glosses, declared reads from relevant premises, and finite from symbolic claims.
- **Prepare acceptance:** the [0.6 maintainer acceptance checklist]({{ '/design/0.6-acceptance/' | relative_url }}) gives exact commands and expected outcomes for the post-performance-review session; the [0.7.0 release acceptance checklist]({{ '/design/0.7-acceptance/' | relative_url }}) covers the prepared-release boundary.
- **Review performance:** the [0.6 performance review](https://github.com/mthomason/ObjectiveMorality/blob/main/research/benchmarks/2026-12-07-performance-review.md) records the before/after measurements, rejected alternatives, memory behavior, and remaining limitations.
- **Add a case:** [Add a case]({{ '/guides/add-a-case/' | relative_url }}). A case is a `MoralContext` plus, if you want it in the CLI or gallery, a JSON file and a catalog entry.
- **Add an engine:** [Add a framework]({{ '/guides/add-a-framework/' | relative_url }}). Subclass `MoralEngine`, return a `PhilosophicalMoralValue`, register it on a runner, and add tests and docs.
- **Add a verdict type:** subclass `PhilosophicalMoralValue`, implement `to_core()` and `moral_quality()`, and decide whether the new type needs a new consistency check.
- **Add an enum member:** do this deliberately. `DutyType` is closed because the Rossian weights assume it. `RelationshipType` and `ImpactSubject` feed the Ethics of Care rule; adding a relationship without a weight falls back to 0.5. Update the reference, the generated inventory, and the tests.
- **Add a docs page:** add front matter with a `permalink`, use `layout: landing`, add it to the header or footer, and add a test that the page and its links exist.

## Limitations and non-goals

- **Not a moral oracle.** The engine compares explicit models; it does not discover a single correct answer.
- **No resolution engine.** When models disagree, the runner reports the disagreement. It does not decide which model wins.
- **Limited text parsing.** Most models read only structured fields. Ethics of Care also reads care-related keywords in `action_description`, so putting a fact only in the description can change that model's verdict but not the others.
- **Proxies.** The Rawlsian rule uses trust change as a proxy for justice. The Aristotelian rule uses flourishing and stability as proxies for character. The Nietzschean rule uses power expression and flourishing as proxies for life-affirmation. Name the proxy when you rely on it.
- **A numerical artifact in Ethics of Care.** `_evaluate_relationship_impact()` adds floating-point weights in the order the relationships are listed, then truncates the total. Reordering identical relationships can change the score at a boundary and therefore the verdict. This is a limitation of the implementation, not a claim that order carries moral weight. The comparison preserves list order so it reports the difference faithfully; the algorithm is unchanged in this release.
- **No empirical calibration.** The weights are author choices, not estimates from a study.
- **No LLM in the loop.** The engine does not call a model, and it does not know facts outside the context. The application supplies those facts.
- **No persistence beyond JSON.** The engine does not keep a database. The guardrail module writes a JSON audit record; the caller decides where to store it.
- **Not legal, medical, or safety advice.** A provider's release policy remains the provider's responsibility.

## Audit-trail recipe

Use the guardrail functions exported by `morals` when you need a record that someone else can replay.

1. **Build the context** from the facts the application knows. Keep the structured premises in the record.
2. **Run the engine** with `MoralEngineRunner().run_engines(...)`.
3. **Record the authorization evidence** the application used, such as the access-list status, source, and reference.
4. **Apply the provider's policy** with `decide_release()` or your own policy. Keep the policy version.
5. **Build the record** with `build_audit_record()`. It includes the request ID, caller timestamp, engine version, engine revision, policy version, premises, verdicts, evidence, and decision.
6. **Save it** with `AuditRecord.to_json(path)`.
7. **Replay it** with `replay_audit_file(path)`, `morals replay path`, or `python3 -m scripts.replay_audit path`. A strict match establishes that the recorded premises, under the current package version, engine source revision, contract identities, revision metadata, premise-contract version, and policy version, reproduce the recorded verdicts and decision. `morals replay --allow-semantic-match` accepts matching verdicts, decision, recorded profile, and policy with metadata drift, prints a warning, and exits 0; the report still exposes `strict_match`, `semantic_match`, `metadata_match`, and the field-level differences. A replay does not prove the record was never edited: a changed premise can yield the same verdict, and an edit that preserves every output would pass. Store the record in an append-only or signed store if provenance matters.

```python
from morals import (
	AuthorizationEvidence,
	AuthorizationStatus,
	MoralEngineRunner,
	build_audit_record,
	decide_release,
)

context = ...
results = MoralEngineRunner().run_engines("report_misaddressed", context)
evidence = AuthorizationEvidence(AuthorizationStatus.KNOWN_UNAUTHORIZED, "access-list", "ext-9931")
decision = decide_release(evidence)
record = build_audit_record("REQ-001", "2026-12-06T00:00:00Z", context, results, evidence, decision)
record.to_json("report_audit.json")
```

A default audit record keeps the version-1 shape: no `schema_version` and no `profile` field.
A record built with `build_audit_record(..., engine_ids=[...])` is a version-2 selected-profile
record. It adds `schema_version` `"2"` and a `profile` block with the selected engine IDs and each
engine's display name, contract version, implementation ID, canonical flag, and revision coverage.
Replay selects exactly the recorded profile and validates every required version-2 metadata field.
If an engine is no longer registered, recorded a custom implementation, or recorded an implementation
identity that does not match the registered one, replay raises an unsupported-record error rather
than substituting the canonical implementation. A changed contract version alone is ordinary
metadata drift: the same recorded implementation is still present, so semantic matching may accept it
when the verdicts, decision, profile, and policy agree. Recorded premises are validated with the
strict case validator and must round-trip exactly through `MoralContext`, so unknown keys, missing
required or optional fields, or wrong types cannot be filled in by context defaults. The provider's release policy is
unchanged: selection changes which verdicts are recorded, not `decide_release`, and version-1
records retain their original shape. A version-1 record does not carry contract identities, revision-scope/authentication metadata, or a premise-contract version, so those comparisons are not applicable to it; its verdicts, package version, revision, policy, decision, and default profile are still checked. Genuine version-1 records keep their original shape and remain replayable.

The engine revision is a SHA-256 digest over every module that can change a verdict:
all of `morals/philosophy/` plus `morals/adapters/serialization.py`. Provider policy,
revision tracking, and the CLI are excluded. The package version changes on releases;
the revision changes whenever that engine source or its file paths change. Historical
audit records keep the revision they recorded; replay reports a mismatch rather than
rewriting them. Bump `POLICY_VERSION` when the provider's release policy changes. Do
not put wall-clock time inside the engine; the caller supplies the timestamp.

## Glossary

- **Prima facie duty:** a duty that is binding unless it conflicts with a stronger duty. Ross's seven duties are fidelity, reparation, gratitude, justice, beneficence, self-improvement, and non-maleficence.
- **Universalizability:** the Kantian test of whether a principle could be adopted by everyone without contradiction.
- **Categorical imperative:** Kant's test of a maxim that binds regardless of desire.
- **Veil of ignorance:** Rawls's device for choosing principles without knowing one's place in society.
- **Eudaimonia:** Aristotle's flourishing, the end of virtuous activity.
- **Will to power:** Nietzsche's name for the drive to express strength and create value.
- **Ethics of care:** an approach that starts from relationships, dependence, and concrete needs rather than abstract rules.
- **Convergence:** different traditions reaching the same verdict for different reasons.
- **Audit trail:** the record of inputs, evidence, verdicts, versions, and decisions that lets a reviewer replay a judgment.
