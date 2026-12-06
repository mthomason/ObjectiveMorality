---
layout: landing
title: "Add a case"
description: "Add a minimal case, a fully specified case, and a JSON-only case to Objective Morality."
permalink: /guides/add-a-case/
---

# Add a case

A case is a `MoralContext`: a structured description of an action and the premises you believe are true. You can build it in Python, save it as JSON, or load an existing JSON file. The two examples below are complete programs; run them from the project folder, or copy them beside `README.md`.

If you are new to the project, read [Write your first ethics case]({{ '/write-a-case/' | relative_url }}) first. It explains the library-shift example and the Rossian weights.

## Simple example

The smallest useful case supplies an action and a duty assessment. Everything else keeps its default.

```python
{% include_relative assets/examples/add_case_simple.py %}
```

Run it from the project folder:

```sh
python3 add_case_simple.py
```

Expect:

{% include generated/add-case-simple-output.md %}

Only the Rossian model reads the duty assessment. The other engines use their defaults: no universalization contradiction, zero consequences, stable cooperation, no trust breach, and a stranger agent. That is why the Kantian, Contractualist, and Rawlsian verdicts are favorable while the Utilitarian and Ethics of Care verdicts are neutral. A default is still a premise; state it if your argument depends on it.

## Full example

The full example sets every field. Use it as a template when a case needs more than duties.

```python
{% include_relative assets/examples/add_case_full.py %}
```

Run it:

```sh
python3 add_case_full.py
```

Expect:

{% include generated/add-case-full-output.md %}

The program saves `moral_data/my_full_case.json`, loads it back, and compares the verdicts. A round trip that preserves the verdicts is the reproducibility check for a JSON case.

### What each field means

| Field | What to put there |
| --- | --- |
| `action_description` | A short human-readable label. The models do not parse it except for care-related keywords. |
| `universalized_result.self_collapse` | True if universal adoption would defeat the practice itself. |
| `universalized_result.contradiction_in_will` | True if a rational agent could not will universal adoption. |
| `consequences.net_flourishing` | Your estimate of the effect on flourishing. |
| `consequences.net_utility` | Your estimate of the effect on well-being, before the time discount. |
| `consequences.power_expression` | The Nietzschean metric for agency and life-affirmation. |
| `consequences.time_horizon` | `SHORT`, `MEDIUM`, or `LONG`; discounts utility and modifies Rossian weights. |
| `consequences.individual_impact` | A map from `ImpactSubject` names to integers. Positive helps; negative harms. |
| `cooperative_outcome.stable` | Whether cooperation remained stable. |
| `cooperative_outcome.societal_trust_change` | Positive strengthens trust; negative weakens it. |
| `trust_impact.breach` | Whether trust was breached. |
| `trust_impact.relationships_affected` | Relationship types the action touched. |
| `trust_impact.impact_type` | How the action touched them. |
| `agent.agent_type` | The actor's role or relation. `FRIEND` and `FAMILY_MEMBER` modify Rossian weights. |
| `agent.virtues` / `agent.vices` | Character traits the action displays. |
| `duty_assessment.duties_upheld` | Rossian duties the action honors. |
| `duty_assessment.duties_violated` | Rossian duties the action breaks. |

The [project reference]({{ '/reference/' | relative_url }}#the-data-model) explains every field, type, default, and the engines that read it.

## JSON-only path

If your case comes from another program, load JSON instead of constructing it in Python. The complete file is:

```json
{% include_relative assets/examples/full_case.json %}
```

The complete loader is:

```python
{% include_relative assets/examples/add_case_json.py %}
```

Run it:

```sh
python3 add_case_json.py
```

Expect:

{% include generated/add-case-json-output.md %}

JSON rules:

- Every key is required except `Consequences.individual_impact`, which defaults to `{}`.
- Enum names are case-sensitive: `"FIDELITY"`, `"FRIEND"`, `"MEDIUM"`.
- `individual_impact` keys are `ImpactSubject` names; values are integers.
- Use an existing file as a template rather than writing the shape from memory.

## Add it to the demo

The CLI demo in `morals/cli/demo.py` runs the cases explicitly listed there. To add your case:

1. Construct the context in `main()`.
2. Call `engine_runner.run_engines("your_case", context)` with a unique name.
3. Add `display_results("your_case", context, results)` from `morals.cli.render` beside the other display calls.
4. Put the same premises in `morals/data/cases/your_case.json` so `morals run --case your_case` can load it, and add the name to `BUNDLED_CASES` in `morals/data/catalog.py`.
5. Add a test that runs the case and pins its verdicts.

If the case belongs in the public gallery, add it to `PUBLIC_GALLERY_CASES` in `morals/data/catalog.py` and run `python3 -m scripts.generate_docs`. Public selection is deliberate; the `suicide` case stays bundled but is not public and cannot be loaded by name with `--case`.

## Checklist

- [ ] The case loads in Python and, if it has a JSON file, round-trips through `save_context` and `load_context`.
- [ ] Every changed fact appears in a structured premise, not only in `action_description`.
- [ ] The defaults you rely on are stated in your argument.
- [ ] The verdicts are pinned by a test.
- [ ] If the case is public, the gallery data and case inventory are regenerated.
- [ ] The discussion names the engine revision or commit you ran.

## Related pages

- [Write your first ethics case]({{ '/write-a-case/' | relative_url }}) — the beginner path.
- [Add a framework]({{ '/guides/add-a-framework/' | relative_url }}) — add a new engine.
- [Project reference]({{ '/reference/' | relative_url }}) — every field and rule.
- [Integrate the engine]({{ '/guides/ai-guardrail/' | relative_url }}) — use a case in an audit trail.
