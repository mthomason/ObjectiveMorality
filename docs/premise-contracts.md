---
layout: landing
title: "Premise contracts and assessments"
description: "Use the 0.6 contract foundation: premise definitions, engine requirements, partial assessments, and the assessment document."
permalink: /design/premise-contracts/
untranslated: true
---

# Premise contracts and assessments

This page documents the 0.6 premise-contract foundation. The eight engines implement typed
`evaluate_case` rules; `evaluate` remains a complete-context compatibility path over the same rules.
Engine selection, partial assessments, selected research adapters, and the profile-result document
are implemented. The separate sufficiency report, relevance, and adaptive premise acquisition are
implemented in the 0.7.0 release preparation over explicit finite domains, explicit models, and audited
symbolic fragments. The APIs here are additive and do not change any verdict.

For the introductory workflow, start with [Start with the 0.6 release]({{ '/guides/getting-started/' | relative_url }}).

The design rationale is in [Premise architecture and engine independence]({{ '/design/premise-architecture/' | relative_url }}).

## Premise definitions

`PREMISE_DEFINITIONS` maps a stable key to a `PremiseDefinition`. Each definition declares:

- the stable key, matching the complete-case JSON path where one exists;
- the value type (`IntegerType`, `BooleanType`, `TextType`, `EnumType`, `ListType`, or `MappingType`);
- the admissible domain, including an optional `domain_constraint`;
- a stable `semantics_id` and a prose `semantics` explanation;
- the owner (`shared` or an engine ID) and a version.

The 18 current definitions cover the existing complete-case leaves. The generated table below shows
their types, owners, semantic identities, and readers:

{% include generated/premise-inventory.md %}

A custom definition can be passed explicitly to assessment construction, composition, schema
generation, and validation; it does not mutate the built-in collection.

## Engine contracts

An `EngineContract` names an engine and binds each premise view field to a definition. The eight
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
binding order, keyword-only, or annotated as a different value type. `contract.premise_from_context`
reads only those leaves from a complete `MoralContext`, validates them, and freezes collections
before building the view.

Directly constructing a view is a trusted, low-level path: the frozen dataclass does not validate
or deep-freeze, so a list or mapping passed directly stays mutable and aliased. Use
`premise_from_context` whenever input must be validated and isolated.

The inherited `evaluate(action, context)` is the complete-case compatibility path. It projects the
same view and calls the same `evaluate_case`, so each engine has one authoritative decision rule.

```python
{% include_relative assets/examples/engine_premise_view.py %}
```

Run it from the project folder:

```sh
python3 engine_premise_view.py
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

Every form carries an optional `source`: `AssessmentSource.SUPPLIED` is the default, and
`AssessmentSource.CONVERTED` marks a value derived from a complete `MoralContext`. The assessment
document records either value, so provenance survives a save and load.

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

## The profile-result document

`run_case(action, case)` returns a `ProfileResult`; `build_profile_result_document(result)` turns it
into the versioned profile-result family (`document: "profile-result"`, schema version `"1"`). The
document records:

- the actual action and the case label, as distinct fields;
- the effective assessment document, including values, constraints, and provenance;
- per-engine readiness;
- the selected engine IDs and registry order, contract versions, implementation IDs, and canonical
  flags;
- the premise definitions, semantic IDs, owners, required-by sets, and interpretations;
- every determined verdict and every undetermined status with its missing, constrained, or
  inapplicable premises;
- consistency notes, checks run, and skipped checks with reasons;
- package version, the built-in engine source revision, the revision's scope and
  non-authentication status, and the premise contract version;
- the actual definition identity for every assessed premise, including premises used only by
  consistency checks, and the definitions each consistency check expects;
- the custom definitions and implementations a caller must supply for reproduction.

The revision covers the built-in engine source files only. A custom engine's implementation ID
names its class, and its profile entry records `revision_covered: false`; the package revision is
not presented as covering arbitrary custom code. It identifies source and is not an authentication
signature.

```python
{% include_relative assets/examples/profile_result.py %}
```

Run it from the project folder:

```sh
python3 profile_result.py
```

Expect:

{% include generated/profile-result-output.md %}

## Complete example

```python
{% include_relative assets/examples/premise_contract.py %}
```

Run it from the project folder:

```sh
python3 premise_contract.py
```

Expect:

{% include generated/premise-contract-output.md %}

## Current limits

- The CLI and selected adapters expose these APIs. The separate `morals analyze` path in the prepared
  0.7.0 release provides finite and symbolic sufficiency, relevance, reasons, and acquisition
  over explicit domains and models; it is not part of the 0.6 readiness result.
- Readiness means the selected engine's required premises are exact; it is not a claim of logical
  sufficiency.
- The assessment and profile-result documents are additive families. The complete-case input and
  result formats are unchanged.
- The [reference]({{ '/reference/' | relative_url }}) includes generated engine and premise
  inventories and the selected adapter contracts.
