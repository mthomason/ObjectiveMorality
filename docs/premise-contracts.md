---
layout: landing
title: "Premise contracts and assessments"
description: "Use the canonical contract foundation: premise definitions, engine requirements, partial assessments, keyed views, and the profile-result document."
permalink: /design/premise-contracts/
untranslated: true
---

# Premise contracts and assessments

This page documents the premise-contract foundation used by the canonical 0.8 profile. The
canonical engines implement typed `evaluate_case` rules. `evaluate(action, context)` and
`premise_from_context` remain complete-context compatibility paths over the same rules. Engine
selection, partial assessments, selected adapters, and the profile-result document are implemented.
The separate sufficiency report, relevance, and adaptive premise acquisition are available over
explicit finite domains, explicit models, and audited symbolic fragments. The APIs here are additive
and do not change any verdict.

For the introductory workflow, start with [Start with the current release]({{ '/guides/getting-started/' | relative_url }}).

The design rationale is in [Premise architecture and engine independence]({{ '/design/premise-architecture/' | relative_url }}).

## Premise definitions

`PREMISE_DEFINITIONS` maps a stable key to a `PremiseDefinition`. It is the classic compatibility
registry: its 18 definitions cover the complete-case leaves. Each canonical engine contract also
declares the keyed definitions that engine reads. Composing the canonical profile yields the
distinct leaves listed in the generated table below. Each definition declares:

- the stable key, matching the classic JSON path where one exists;
- the value type (`IntegerType`, `BooleanType`, `TextType`, `EnumType`, `ListType`, or `MappingType`);
- the admissible domain, including an optional `domain_constraint`;
- a stable `semantics_id` and a prose `semantics` explanation;
- the owner (`shared` or an engine ID) and a version.

The generated table below shows the types, owners, semantic identities, and readers of every
definition in the canonical profile:

{% include generated/premise-inventory.md %}

A custom definition can be passed explicitly to assessment construction, composition, schema
generation, and validation; it does not mutate the built-in collection. In the canonical keyed path,
a custom definition travels with its engine contract, so selecting the engine adds the definition to
the profile.

## Engine contracts

An `EngineContract` names an engine and binds each premise view field to a definition. The 28
canonical contracts are available from `builtin_engine_contracts()`. `compose_engine_contracts`
deduplicates shared premises, records which engines require each premise and how each reads it, and
rejects a type, domain, version, owner, or `semantics_id` conflict with a specific
`PremiseContractConflict`.

```python
from morals import builtin_engine_contract, compose_engine_contracts

profile = compose_engine_contracts(
	[builtin_engine_contract("contractualist"), builtin_engine_contract("rawlsian")]
)
for premise in profile.premises:
	print(premise.definition.key, premise.required_by)
```

## Typed engine premise views

Each engine implements `evaluate_case(action, premises)` over a small frozen dataclass that names
only the leaves that tradition reads. The contract binds every view field to a premise definition
and declares `premise_type`; construction rejects a view whose fields are missing, extra, out of
binding order, keyword-only, or annotated as a different value type.

In the canonical path, a keyed case document supplies the assessed entries, `parse_case_document`
validates it against the selected profile, and the runner builds each engine's view from the exact
premises and calls `evaluate_case`. In the complete-context compatibility path,
`contract.premise_from_context` reads only those leaves from a `MoralContext`, validates them, and
freezes collections before building the same view.

Directly constructing a view is a trusted, low-level path: the frozen dataclass does not validate
or deep-freeze, so a list or mapping passed directly stays mutable and aliased. Use the keyed
document with a selected profile, or `premise_from_context` with a complete context, whenever input
must be validated and isolated.

The inherited `evaluate(action, context)` is the complete-case compatibility path. It projects the
same view and calls the same `evaluate_case`, so each engine has one authoritative decision rule.

The example declares a custom verdict type, a custom premise definition, a contract, and an engine.
It registers the engine on one runner, parses a keyed document against that runner's profile, and
prints the report plus a direct `evaluate_case` call.

```python
{% include_relative assets/examples/engine_premise_view.py %}
```

Run it from the project root:

```sh
python3 docs/assets/examples/engine_premise_view.py
```

Expect:

{% include generated/engine-premise-view-output.md %}

## Assessments

An `AssessedCase` stores only what the caller supplied. A key that is absent is **unknown**; it is
not zero, false, or neutral, and no default is substituted. A supplied key is one of:

- `Assessment.exact(value)` — an assessed value. An exact `0` is a neutral *value*; it does not by
  itself imply a neutral verdict.
- `Assessment.constrained(IntegerRange(...))` or `Assessment.constrained(ValueSet(...))` — a
  non-exact set of admissible values.
- `Assessment.inapplicable("reason")` — the premise does not apply. An engine that requires it is
  undetermined; the evaluator does not guess.

Every form carries an optional `source`: `AssessmentSource.SUPPLIED` is the default for a keyed
document entry, and `AssessmentSource.CONVERTED` marks a value derived from a complete
`MoralContext` on the compatibility path. The assessment document records either value, so
provenance survives a save and load.

A constraint must have at least one admissible value within the definition's domain. An empty
`ValueSet`, an inverted `IntegerRange`, or a constraint that only allows values outside the domain is
invalid input, not an undetermined assessment.

## The assessment document

`assessment_document_from_case` writes the versioned document; `load_assessment_document` reads it.
The family identity is `format: "objective-morality-assessment"` and `version: "1"`. The schema is
generated from the definitions by `build_assessment_schema`; `validate_assessment_document` runs the
schema and then the runtime checks. The runtime validator is stricter in two documented places: it
rejects an integral float such as `4.0` where an integer is required, and it checks domain/constraint
intersections that JSON Schema draft-07 cannot express. The schema and loaders also accept a
selected `ProfileContract`, which supplies the selected engines' custom definitions in addition to
the built-in ones.

`validate_assessment_for(document, engine_ids, contracts=...)` validates the document and reports
each selected engine's readiness. Readiness means every premise that engine requires is exactly
assessed; it does not claim the information is logically sufficient for a verdict. That distinction
is deliberate and is the input to the later sufficiency work.

The keyed case document (`format: "objective-morality-case"`, `version: "1"`) is the canonical
input. `parse_case_document(document, profile)` validates every entry against the selected
`ProfileContract`, and the loader rejects a key the profile does not declare. The assessment
document remains the serialized form used inside profile-result and sufficiency documents.

## The profile-result document

`run_case(action, case)` returns a `ProfileResult`; `build_profile_result_document(result)` turns it
into the versioned profile-result family (`document: "profile-result"`, schema version `"1"`). The
document records:

- the actual action and the case label, as distinct fields;
- the effective assessment document, including values, constraints, and provenance;
- per-engine readiness;
- the selected engine IDs in profile order, contract versions, implementation IDs, canonical
  flags, and revision coverage;
- the premise definitions, semantic IDs, owners, required-by sets, and interpretations;
- every determined verdict and every undetermined status with its missing, constrained, or
  inapplicable premises;
- consistency notes, checks run, and skipped checks with reasons;
- package version, the built-in engine source revision, the revision's scope and
  non-authentication status, and the premise contract version;
- the actual definition identity for every assessed premise, and the definitions each consistency
  check expects;
- the custom definitions and implementations a caller must supply for reproduction.

The revision covers the built-in engine source files only. A custom engine's implementation ID
names its class, and its profile entry records `revision_covered: false`; the package revision is
not presented as covering arbitrary custom code. It identifies source and is not an authentication
signature.

```python
{% include_relative assets/examples/profile_result.py %}
```

Run it from the project root:

```sh
python3 docs/assets/examples/profile_result.py
```

Expect:

{% include generated/profile-result-output.md %}

The example loads `trolley_incomplete` under a three-engine profile. Ethics of Care is ready and
determined; Kantian and Rawlsian are not ready and undetermined, and the document lists the four
skipped consistency checks.

## Complete example

```python
{% include_relative assets/examples/premise_contract.py %}
```

Run it from the project root:

```sh
python3 docs/assets/examples/premise_contract.py
```

Expect:

{% include generated/premise-contract-output.md %}

The example loads `trolley_incomplete`, prints each assessed key and its entry kind (exact,
constrained, or inapplicable), composes the Kantian and Rawlsian contracts, lists every declared
definition and its readers, and states that absent premises remain unknown.

## Current limits

- The CLI and selected adapters expose these APIs. The separate `morals analyze` path provides
  finite and symbolic sufficiency, relevance, reasons, and acquisition over explicit domains and
  models; it is not part of the readiness result.
- Readiness means the selected engine's required premises are exact; it is not a claim of logical
  sufficiency.
- The assessment and profile-result documents are additive families. The classic complete-case
  input and result formats remain available for compatibility.
- The [reference]({{ '/reference/' | relative_url }}) includes generated engine and premise
  inventories and the selected adapter contracts.
