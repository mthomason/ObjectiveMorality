---
layout: landing
title: "Add a framework"
description: "Build a typed engine with a premise definition, premise view, contract, verdict type, registration, and assessed-case evaluation."
permalink: /guides/add-a-framework/
---

# Add a framework

An engine reads a small, typed premise view and returns a verdict. The premise contract is public:
it names every leaf the engine reads, the definition that validates each value, and the
interpretation the engine places on it.

This guide extends the philosophical model without requiring the runner internals. The complete
example uses the 0.6 APIs in the development tree.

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

The Stoic example reuses the shared `consequences.net_flourishing` definition and adds one custom
boolean premise, `custom.stoic_control`. The custom premise is necessary because no built-in
definition expresses whether an outcome is within the agent's control.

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
runner.register_engine("Stoic", StoicEngine())
runner.select(["stoic"])
```

`run_case` evaluates the `AssessedCase` through the typed view. The example supplies both an exact
shared premise and an exact custom premise. A missing custom premise would leave this engine
undetermined rather than inventing a value.

## Shared premises and distinct definitions

A definition is compatible when its key, version, value type, domain constraint, owner, and
`semantics_id` agree. Reuse `PREMISE_NET_FLOURISHING` only while your engine means the same proxy.
If you need a different meaning, type, domain, or owner, define a distinct key and `semantics_id`;
composition will reject an incompatible redefinition of a built-in premise.

A custom definition must be supplied wherever the assessment is constructed or validated:

```python
case = AssessedCase.from_entries(
	"returned_wallet",
	{...},
	[PREMISE_NET_FLOURISHING, CONTROL],
)
```

## Implementation identity

A custom engine is registered on one runner and has `canonical: false` in the profile-result
document. Its implementation ID identifies the class (for a script, commonly
`__main__:StoicEngine`). The package source revision covers built-in engine files only, so the
profile entry has `revision_covered: false`. Reproduction requires the named implementation and any
custom definitions; the revision is not an authentication signature.

## Make it part of the package

To add a canonical engine to the package rather than one runner:

1. Add any new premise definitions to `morals/philosophy/contracts.py`.
2. Add the typed premise view to `morals/philosophy/premise_views.py`.
3. Add the verdict type to `morals/philosophy/values.py`.
4. Define the `EngineContract` in `morals/philosophy/contracts.py`.
5. Implement the engine in `morals/philosophy/traditions/`, declaring its contract.
6. Export it through the traditions package, the relevant `__all__` lists, and the package root.
7. Add an `EngineRegistration` to `DEFAULT_ENGINE_REGISTRY` with a stable implementation ID.
8. Add the engine module to `ENGINE_FILES` in `morals/adapters/revision.py`.
9. Add tests for every verdict, the contract/view agreement, registry order, selection, and the
   generated docs.
10. Run `python3 -m scripts.generate_docs` and `python3 -m scripts.check`.

The engine ID and display name become public identities. Do not rename them after release.

## Do not add duties casually

`DutyType` is intentionally closed. Its seven members are W. D. Ross's prima facie duties, and the
Rossian weights assume exactly those duties. If an engine needs another obligation, give it its own
premise and field rather than extending `DutyType`.

`RelationshipType` and `ImpactSubject` feed the Ethics of Care rule. A new relationship without a
weight falls back to 0.5; add the weight, tests, and reference entry deliberately.

## Consistency checks

Canonical consistency checks are defined in `morals/philosophy/consistency.py` and declare the
engines and premises they require. A custom engine does not need a check. If it makes a claim that
should be compared with another model, add a check there; keep it informational, not an error.

## Checklist

- [ ] The engine returns its declared verdict type, never a string or `None`.
- [ ] `to_core()` maps every member to `GOOD`, `BAD`, or `NEUTRAL`.
- [ ] The view contains only documented leaves and matches the contract bindings.
- [ ] Shared definitions are reused only when their meaning is genuinely shared.
- [ ] Custom definitions are supplied to assessment construction and validation.
- [ ] Registration and selection are tested.
- [ ] Implementation identity and revision coverage are described honestly.
- [ ] `python3 -m scripts.check` passes.

## Related pages

- [Premise contracts and assessments]({{ '/design/premise-contracts/' | relative_url }}) — the
  definition, assessment, and profile-result API.
- [Start with the 0.6 development build]({{ '/guides/getting-started/' | relative_url }}) — the
  introductory workflow.
- [Project reference]({{ '/reference/' | relative_url }}) — every existing contract and rule.
