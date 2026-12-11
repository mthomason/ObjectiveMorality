---
layout: landing
title: "Add a case"
description: "Add a minimal keyed case, a fully specified keyed case, and a JSON-only keyed case to Objective Morality."
permalink: /guides/add-a-case/
---

# Add a case

A case is a keyed case document: an action, a label, and the premises you assessed. You
can build it in Python, write it as JSON, or load an existing JSON file. The three examples below
are complete programs; run them from the project root, or copy them beside `README.md`.

If you are new to the project, read [Write your first ethics case]({{ '/write-a-case/' | relative_url }})
first. It walks through the library-shift example and the Rossian rule.

## Simple example

The smallest useful case supplies an action and the Rossian duty premises. Each premise is an entry
in the `premises` map.

```python
{% include_relative assets/examples/add_case_simple.py %}
```

Run it from the project root:

```sh
python3 docs/assets/examples/add_case_simple.py
```

Expect:

{% include generated/add-case-simple-output.md %}

The script selects only the Rossian engine. The document supplies exactly the four premises that
engine reads, so the report is determined. A keyed document supplies only assessed premises: an
absent key is unknown. If you select an engine whose required premises are absent, that engine is
undetermined; it is never given a default and never counted as `NEUTRAL`.

## Full example

The full example supplies every premise the selected engine reads. Use it as a template when a case
needs more than duties.

```python
{% include_relative assets/examples/add_case_full.py %}
```

Run it:

```sh
python3 docs/assets/examples/add_case_full.py
```

Expect:

{% include generated/add-case-full-output.md %}

The program writes `my_full_case.json`, reloads it through `load_case_document`, evaluates both
copies with the same runner, and compares the two `report_document` dictionaries. Reloaded report
matches: `True` is the reproducibility check for a keyed JSON case.

## What the keyed document contains

| Field | What to put there |
| --- | --- |
| `format` | The literal `objective-morality-case`. |
| `version` | The document version, currently `"1"`. |
| `label` | A short name for the case. It appears in the report but is not parsed as a premise. |
| `action` | A human-readable description of the action. The report records it; engines judge the premises. |
| `premises` | A map from a premise key declared by the selected profile to exactly one entry. |

Each entry is exactly one of:

| Entry | Meaning |
| --- | --- |
| `{"value": ...}` | An exact assessed value. An exact `0` or `false` is a value, not an absence. |
| `{"constraint": ...}` | A constrained value set, such as an `IntegerRange` or `ValueSet`. |
| `{"inapplicable": "reason"}` | The premise does not apply. An engine that requires it is undetermined. |

The examples use these keys:

| Key | Read by | Meaning in the examples |
| --- | --- | --- |
| `duty_assessment.duties_upheld` | Rossian | Prima facie duties the action honors. |
| `duty_assessment.duties_violated` | Rossian | Prima facie duties the action breaks. |
| `rossian.upheld_degrees` | Rossian | Ordinal degree (`SLIGHT`, `MODERATE`, `SERIOUS`) for each upheld duty. |
| `rossian.violated_degrees` | Rossian | Ordinal degree for each violated duty. |
| `kantian.maxim_fails_conception` | Kantian | Whether the maxim cannot be conceived as universal law. |
| `kantian.maxim_fails_will` | Kantian | Whether the maxim cannot be willed as universal law. |
| `kantian.omission_fails_conception` | Kantian | The same test for an omission. |
| `kantian.humanity_used_merely_as_means` | Kantian | Whether a person is used merely as a means. |
| `kantian.humanity_end_adopted` | Kantian | Whether humanity's obligatory ends are adopted. |
| `kantian.motive` | Kantian | `DUTY`, `INCLINATION`, or `SELF_INTEREST`. |
| `rawlsian.equal_basic_liberties` | Rawlsian | Whether the basic structure secures equal basic liberties. |
| `rawlsian.fair_value_of_political_liberties` | Rawlsian | Whether the equal political liberties have their fair value. |
| `rawlsian.fair_equality_of_opportunity` | Rawlsian | Whether offices are open under fair equality of opportunity. |
| `rawlsian.least_advantaged_position` | Rawlsian | The primary-goods index of the least advantaged group. |
| `rawlsian.best_alternative_least_advantaged_position` | Rawlsian | The best feasible alternative's index for that group. |

Run `morals requirements --engine NAME` for an engine's declared keys and interpretations, and
`morals schema` for the complete draft-07 document schema. The [project reference]({{ '/reference/' | relative_url }}#the-canonical-engine-profile)
lists every canonical engine and premise.

## JSON-only path

If your case comes from another program, write JSON instead of constructing it in Python. The
complete program below writes a keyed document with the standard library, loads it through the
public case-document loader, and evaluates it with the Rawlsian engine:

```python
{% include_relative assets/examples/add_case_json.py %}
```

Run it:

```sh
python3 docs/assets/examples/add_case_json.py
```

Expect:

{% include generated/add-case-json-output.md %}

The program writes `my_case.json` in the working directory, then loads it with
`load_case_document`. The document supplies the five Rawlsian institutional premises; the report is
determined. JSON rules:

- A keyed document needs `format`, `version`, `label`, `action`, and `premises`.
- A premise is optional. An absent premise is unknown; the loader never fills it with a default.
- Each present premise is exactly one of `value`, `constraint`, or `inapplicable`.
- The loader rejects a premise key the selected profile does not declare. A case cannot embed a
  definition or silently redefine a premise.
- Enum names are case-sensitive: `"FIDELITY"`, `"DUTY"`, `"MODERATE"`.
- Use `morals new -o my_case.json` for a template, `morals schema` for the schema, and
  `morals requirements --engine NAME` for the keys an engine reads.

### Legacy complete-case JSON

The older complete-case shape is still accepted as an archived input. The checked-in
`full_case.json` is an example:

```json
{% include_relative assets/examples/full_case.json %}
```

A complete case supplies a value or a default for every classic premise, so it cannot express an
unknown premise. Corrected engines that read a premise outside the classic set are undetermined on
it. For the canonical path, use the keyed document above; `python3 -m morals new
--document-format complete -o old_style.json` writes the legacy shape when you need it.

## Add it to the package

The demo in `morals/cli/demo.py` loads two bundled keyed documents explicitly. To add your case to
the package:

1. Put the keyed JSON document in `morals/data/cases_v2/`.
2. Add its name to `BUNDLED_DOCUMENT_CASES` in `morals/data/document_cases.py`. The loader checks
   that catalog and never globs the directory.
3. Load it with `load_bundled_document_case("your_case")`, evaluate it with a
   `MoralEngineRunner`, and build one evaluation report.
4. Add a test that runs the case and pins each selected engine's status and verdict.
5. Run `python3 -m scripts.generate_docs` and `python3 -m scripts.check`.

The catalog is deliberate. The `suicide` case stays in the nonpublic regression catalog and in
`tests/fixtures/legacy_cases/`, but it is not public and `--case suicide` is refused.

## Checklist

- [ ] The document parses, and if you save it, it reloads with `load_case_document`.
- [ ] Every changed fact appears as a keyed premise, not only in `action`.
- [ ] Absent premises are left absent; your argument does not rely on a hidden default.
- [ ] Each selected engine's status and verdict is pinned by a test.
- [ ] If the case is bundled, `BUNDLED_DOCUMENT_CASES` and the generated inventories are updated.
- [ ] The discussion names the engine revision or commit you ran.

## Related pages

- [Write your first ethics case]({{ '/write-a-case/' | relative_url }}) — the beginner path.
- [Add a framework]({{ '/guides/add-a-framework/' | relative_url }}) — add a new engine.
- [Project reference]({{ '/reference/' | relative_url }}) — every premise, contract, and rule.
- [Integrate the engine]({{ '/guides/ai-guardrail/' | relative_url }}) — use a case in an audit trail.
