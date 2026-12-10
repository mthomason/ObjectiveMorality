---
layout: landing
title: "Add a framework"
description: "Build a typed engine with a premise definition, premise view, contract, verdict type, registration, and keyed-case evaluation."
permalink: /guides/add-a-framework/
---

# Add a framework

An engine reads a small, typed premise view and returns a verdict. The premise contract is public:
it names every leaf the engine reads, the definition that validates each value, and the
interpretation the engine places on it.

This guide extends the philosophical model without requiring the runner internals. The complete
example uses the canonical 0.8 contracts and keyed case documents.

## The pieces

1. **A verdict type** subclasses `PhilosophicalMoralValue` and maps every member to the shared
   `GOOD`/`BAD`/`NEUTRAL` core.
2. **A premise definition** is a stable `PremiseDefinition` for a leaf the engine reads. Reuse a
   built-in definition when the key, type, domain, owner, and `semantics_id` agree. Define a new one
   when the engine means something different.
3. **A typed premise view** is a frozen dataclass naming only the leaves the engine reads.
4. **An engine contract** binds each view field to a definition and declares the view and verdict
   types.
5. **The engine** implements `evaluate_case(action, premises)` over the view.

## Complete example

The illustrative engine is **not** the canonical Stoic tradition. It reuses the shared
`PREMISE_NET_UTILITY` definition, adds one custom boolean premise, `custom.stoic_control`, and
returns a small verdict of its own. The custom key keeps this illustrative rule distinct from the
canonical Stoic contract, which declares its own `stoic.action_within_control` premise with Stoic
semantics.

```python
{% include_relative assets/examples/add_framework.py %}
```

Run it from the project root:

```sh
python3 docs/assets/examples/add_framework.py
```

Expect:

{% include generated/add-framework-output.md %}

The engine declares its contract on the class. Registration on this runner does not mutate the
package registry:

```python
runner = MoralEngineRunner()
runner.register_engine("Stoic Control", StoicControlEngine())
runner.select(["stoic_control"])
```

`parse_case_document` validates the keyed document against the runner's selected profile, and
`run_case` evaluates it through the typed view. The example supplies both an exact shared premise
(`consequences.net_utility = 3`) and an exact custom premise (`custom.stoic_control = true`). A
missing custom premise would leave this engine undetermined rather than inventing a value.

## Shared premises and distinct definitions

A definition is compatible when its key, version, value type, domain constraint, owner, and
`semantics_id` agree. Reuse `PREMISE_NET_UTILITY` only while your engine means the same proxy. If
you need a different meaning, type, domain, or owner, define a distinct key and `semantics_id`;
composition will reject an incompatible redefinition of a built-in premise.

A custom definition travels with the engine contract. Register and select the engine before parsing
the case, so the profile declares the custom key:

```python
runner = MoralEngineRunner()
runner.register_engine("Stoic Control", StoicControlEngine())
runner.select(["stoic_control"])
loaded = parse_case_document(DOCUMENT, runner.profile)
```

A keyed case document cannot embed a definition: its premise keys must be declared by the selected
profile. The low-level `AssessedCase.from_entries` path also accepts custom definitions explicitly,
but the keyed document with a selected profile is the canonical input.

## Implementation identity

A custom engine is registered on one runner and has `canonical: false` in the profile-result
document. Its implementation ID identifies the class (for this script,
`__main__:StoicControlEngine`). The package source revision covers built-in engine files only, so
the profile entry has `revision_covered: false`. Reproduction requires the named implementation and
any custom definitions; the revision is not an authentication signature.

## Make it part of the package

To add a canonical engine to the package rather than one runner:

1. Add any new premise definitions to the engine's module or to `morals/philosophy/contracts.py`
   when they are shared.
2. Add the typed premise view where the engine declares it, or to
   `morals/philosophy/premise_views.py` when it is shared.
3. Add the verdict type to the engine's module or to `morals/philosophy/values.py`.
4. Define the `EngineContract` and implement the engine in `morals/philosophy/traditions/`,
   declaring its contract.
5. Export it through the traditions package and the relevant `__all__` lists.
6. Add an `EngineRegistration` to `CANONICAL_ENGINE_REGISTRY` in
   `morals/philosophy/canonical.py` with a stable implementation ID.
7. Add tests for every verdict, the contract/view agreement, registry order, selection, and the
   generated docs.
8. Run `python3 -m scripts.generate_docs` and `python3 -m scripts.check`.

The engine ID and display name become public identities. Do not rename them after release. The
engine revision discovers every philosophy module automatically, so a new tradition module needs no
second list.

## Do not add duties casually

`DutyType` is intentionally closed. Its seven members are W. D. Ross's prima facie duties, and the
Rossian weights assume exactly those duties. If an engine needs another obligation, give it its own
premise and field rather than extending `DutyType`.

`RelationshipType` and `ImpactSubject` feed the Ethics of Care rule. The corrected engine uses an
explicit relation table in `morals/philosophy/traditions/ethics_of_care.py`: every relationship
type has a declared cared-for subject. Adding a relationship means adding its table entry, tests,
and reference entry deliberately; there is no silent weight fallback.

## Consistency checks

Canonical consistency checks are defined in `morals/philosophy/consistency.py` and declare the
engines and premises they require. A custom engine does not need a check. If it makes a claim that
should be compared with another model, add a check there; keep it informational, not an error.

## Checklist

- [ ] The engine returns its declared verdict type, never a string or `None`.
- [ ] `to_core()` maps every member to `GOOD`, `BAD`, or `NEUTRAL`.
- [ ] The view contains only documented leaves and matches the contract bindings.
- [ ] Shared definitions are reused only when their meaning is genuinely shared.
- [ ] The custom definition is declared by the selected profile before a case is parsed.
- [ ] Registration and selection are tested.
- [ ] Implementation identity and revision coverage are described honestly.
- [ ] `python3 -m scripts.check` passes.

## Related pages

- [Premise contracts and assessments]({{ '/design/premise-contracts/' | relative_url }}) — the
  definition, assessment, and profile-result API.
- [Start with the canonical profile]({{ '/guides/getting-started/' | relative_url }}) — the
  introductory workflow.
- [Project reference]({{ '/reference/' | relative_url }}) — every existing contract and rule.
