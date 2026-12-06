---
layout: landing
title: "Add a framework"
description: "Implement a new moral engine, give it a verdict type, and register it on a runner."
permalink: /guides/add-a-framework/
---

# Add a framework

An engine is a small class with one job: read a `MoralContext` and return a verdict. The verdict is a `PhilosophicalMoralValue` subclass that knows how to map itself to the shared `GOOD`/`BAD`/`NEUTRAL` core and explain its label.

## The contract

An engine subclasses `MoralEngine` and implements:

```python
def evaluate(self, action: str, context: MoralContext) -> PhilosophicalMoralValue: ...
```

A verdict type subclasses `PhilosophicalMoralValue` and implements:

```python
def to_core(self) -> MoralValue: ...


def moral_quality(self) -> str: ...
```

The runner stores `value_obj` (your enum member), `value_str` (its display label), `quality` (your explanation), and `core` (the shared value). Nothing else is required.

## Complete example

The example below defines a Stoic verdict type and a Stoic engine, registers the engine on one runner, and prints its verdict. It does not modify the package registry.

```python
{% include_relative assets/examples/add_framework.py %}
```

Run it from the project folder:

```sh
python3 add_framework.py
```

Expect:

{% include generated/add-framework-output.md %}

The case returns `INDIFFERENT` because the action has zero net flourishing and stable cooperation. The Stoic engine treats that as outside the agent's control. A different rule would return a different label; the point is that the engine is explicit about which premises it reads.

## Add the engine to the package

To make the engine part of the default eight-plus registry:

1. **Implement it** in a new file under `morals/philosophy/traditions/`, named for the tradition.
2. **Add the verdict type** to `morals/philosophy/values.py` and to its `__all__`.
3. **Re-export the engine class** from `morals/philosophy/traditions/__init__.py`, `morals/philosophy/__init__.py`, and the package root `morals/__init__.py`.
4. **Register it** in `MoralEngineRunner.engines` with a stable name. The name is a public key used by JSON, docs, and downstream code; do not rename it later.
5. **Add it to the revision inventory** in `morals/adapters/revision.py`. `tests/test_revision.py` fails if a philosophy module is missing.
6. **Add tests** for each verdict the engine can return, a case that exercises each branch, and a test that the default registry order is still what you expect.
7. **Update the docs**: the engine table, the reference rule, the enum inventory, and any generated data.
8. **Regenerate** with `python3 -m scripts.generate_docs` and run `python3 -m scripts.check`.

For a one-off experiment, `runner.register_engine("Stoic", StoicEngine())` is enough. Registration is per runner; it does not mutate the class default, so tests and other callers are unaffected.

## Do not add duties casually

`DutyType` is intentionally closed. Its seven members are W. D. Ross's prima facie duties, and the Rossian weights assume exactly those duties. Adding a member without a matching weight, tests, and documentation would silently change the Rossian model. If your engine needs a new kind of obligation, give your engine its own field or verdict vocabulary rather than extending `DutyType`.

`RelationshipType` and `ImpactSubject` are more open, but they feed the Ethics of Care rule. A new relationship without a weight falls back to 0.5. Add a weight, a test, and a reference entry when you add one.

## Consistency checks

The runner logs four tensions by default. A new engine does not need a check, but if it makes a claim that should be compared with another model, add a check in `_perform_consistency_checks`. Keep the check informational: the log is a prompt for a human, not an error.

## Checklist

- [ ] The engine returns a `PhilosophicalMoralValue`, not a string.
- [ ] `to_core()` maps every member to `GOOD`, `BAD`, or `NEUTRAL`.
- [ ] `moral_quality()` explains the label in the engine's own vocabulary.
- [ ] The engine reads only fields it documents.
- [ ] The registry name is stable and unique.
- [ ] Tests cover every return value and the registry order.
- [ ] The reference, generated inventory, and docs are updated.
- [ ] `python3 -m scripts.check` passes.

## Related pages

- [Project reference]({{ '/reference/' | relative_url }}) — the runner, result shape, and every existing rule.
- [Add a case]({{ '/guides/add-a-case/' | relative_url }}) — the input side.
- [Contributing]({{ '/contributing/' | relative_url }}) — setup and standards.
