---
layout: landing
title: "Start with the current release"
description: "Install the latest published release, inspect engine requirements, write a minimal assessment, and run selected-profile comparisons, sweeps, batches, and audit replay."
permalink: /guides/getting-started/
---

# Start with the current release

This walkthrough uses the 0.7 architecture: typed premise contracts, assessment documents, selected
profiles, determined and undetermined decisions, selected research adapters, and the separate
sufficiency report.

**Version notice.** This documentation covers Objective Morality 0.7.0, the current published
release (2026-12-09). The 0.6.0 release is the previous published release. Objective Morality
requires Python 3.11 or later. The earlier 0.5.0 package remains available with its historical
complete-case workflow. The examples below use a clone so you can run them against the source tree;
`python3 -m pip install objective-morality` installs the same 0.7.0 package from PyPI.

```sh
git clone https://github.com/mthomason/ObjectiveMorality.git
cd ObjectiveMorality
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -e ".[dev]"
```

On Windows, activate the environment with `.venv\Scripts\activate` instead. The engine has no
runtime dependencies. The `dev` extra adds the test and documentation tools.

Unless a step says otherwise, run every command from the repository root and save the assessment
JSON files there. The Python examples live under `docs/assets/examples/`.

## 1. Discover what is available

```sh
morals --help
morals engines
morals requirements --engine rawlsian
```

`morals engines` lists stable IDs, display names, contract versions, premise counts, implementation
IDs, and verdict values. `morals requirements` reads the selected engine contracts rather than a
handwritten catalog.

The generated inventories in the [reference]({{ '/reference/' | relative_url }}#premise-definitions-and-typed-views)
show every canonical engine and every premise definition.

## 2. Start with one Rawlsian premise

Save this as `rawlsian.json`:

```json
{
  "format": "objective-morality-assessment",
  "version": "1",
  "label": "rawlsian_trust",
  "premises": {
    "cooperative_outcome.societal_trust_change": {"value": 1}
  }
}
```

Validate and evaluate it with the selected engine:

```sh
morals validate rawlsian.json --engine rawlsian
morals run rawlsian.json --engine rawlsian
```

The Rawlsian implementation reads exactly one integer. A positive change returns `Just`; a negative
change returns `Unjust`. That is a fact about the implemented rule, not a claim that the Rawlsian
tradition requires only one number. The integer is a trust proxy for the implemented rule.

## 3. Add a two-premise Kantian assessment

Save this as `kantian.json`:

```json
{
  "format": "objective-morality-assessment",
  "version": "1",
  "label": "kantian_promise",
  "premises": {
    "universalized_result.self_collapse": {"value": false},
    "universalized_result.contradiction_in_will": {"value": false}
  }
}
```

```sh
morals run kantian.json --engine kantian
```

Both premises must be exactly assessed for this engine to be determined. The implementation returns
`Permissible` when both booleans are false and `Impermissible` when either is true.

## 4. Observe an undetermined decision

Remove the second premise:

```json
{
  "format": "objective-morality-assessment",
  "version": "1",
  "label": "partial_kantian",
  "premises": {
    "universalized_result.self_collapse": {"value": false}
  }
}
```

```sh
morals run partial_kantian.json --engine kantian
morals validate partial_kantian.json --engine kantian
```

The result is **undetermined**, with
`universalized_result.contradiction_in_will` listed as missing. Undetermined is not `NEUTRAL`, not
an error, and not an automatic approval. The command exits 0 because a valid partial assessment is a
valid outcome.

## 5. Select multiple traditions

```sh
morals run kantian.json --engine kantian --engine rawlsian
```

The selected profile runs both engines on the same two-premise Kantian assessment. Kantian is
determined while Rawlsian is undetermined, because Rawlsian needs
`cooperative_outcome.societal_trust_change`. Using `partial_kantian.json` here would leave both
engines undetermined.
The profile-result document records every selected engine, determined or undetermined, its status,
its unresolved premises, and the consistency checks that were run or skipped.

`--engine` is repeatable or comma-separated. A complete case without `--engine` keeps the
version-1 eight-engine result document. A selected run, or any assessment document, uses the
versioned profile-result family.

## 6. Readiness and sufficiency are different

Readiness means: every premise the selected engine reads is exactly assessed. It does **not** mean
the available information is logically sufficient for a defensible verdict. Missing information is
not neutral information; an undetermined 0.6 decision does not establish that the supplied premises
are insufficient in any philosophical sense.

The 0.7.0 release provides the separate sufficiency report: the typed
`analyze_sufficiency` API, `morals analyze`, and the versioned sufficiency document. It keeps
finite scans, relevance, established and hypothetical reasons, acquisition, symbolic proofs, and
selected-profile determination separate. See [Analyze a case]({{ '/guides/analyze/' | relative_url }})
for the walkthrough and [Analysis semantics]({{ '/research/analysis-semantics/' | relative_url }})
for the vocabulary.

### Analyze a partial case

With the partial Kantian assessment from the previous step:

```sh
morals analyze partial_kantian.json --engine kantian --reason
```

The text report shows the finite domain actually examined, the scan result, the relevance of the
remaining leaf, and any reason families. A finite claim is exact only for that declared domain. Use
`-f json` for the full versioned sufficiency document.

## 7. Run the Python workflow

The complete executable example below uses the same library calls as the CLI:

```python
{% include_relative assets/examples/getting_started.py %}
```

Run it from the project root:

```sh
python3 docs/assets/examples/getting_started.py
```

Expect:

{% include generated/getting-started-output.md %}

## 8. Compare, sweep, and batch

The selected-profile adapters accept an `engine_ids` sequence in Python and `--engine` on the command
line:

```sh
morals compare --case trolley_switch --case trolley_fat_man --engine kantian,rawlsian
morals sweep --case trolley_switch --premise consequences.net_utility --values=-5,0,5 --engine utilitarian
morals batch --case trolley_switch --case tell_a_lie --engine kantian
```

- A selected comparison evaluates both sides under the same profile and records the selected
  contracts plus per-side consistency scope.
- A selected sweep composes the profile once, evaluates each tested point, and always evaluates the
  explicitly swept premise.
- A selected batch uses the selected engines' verdicts and core totals. A one-engine profile marks
  cross-tradition agreement as not applicable instead of reporting trivial unanimity.

The complete Python example:

```python
{% include_relative assets/examples/research_adapters.py %}
```

Run it from the project root:

```sh
python3 docs/assets/examples/research_adapters.py
```

Expect:

{% include generated/research-adapters-output.md %}

## 9. Replay a historical audit record

The audit record shipped in v0.5.0 is preserved unchanged in the examples. It is a genuine historical
record, not a record synthesized from the current code.

```python
{% include_relative assets/examples/audit_replay.py %}
```

Run it from the project root:

```sh
python3 docs/assets/examples/audit_replay.py
```

Expect:

{% include generated/audit-replay-output.md %}

The verdicts and decision reproduce, but the recorded source revision differs from the current tree.
Strict replay therefore exits 1. The explicit opt-in accepts the semantic match and prints a warning:

```sh
morals replay docs/assets/examples/report_audit_v0.5.0.json
morals replay docs/assets/examples/report_audit_v0.5.0.json --allow-semantic-match
```

A semantic match is a reproducibility statement about verdicts, decision, profile, and policy. It is
not authentication of the record, and it is not reproduction of the original build.

## 10. Where to go next

- [Premise contracts and assessments]({{ '/design/premise-contracts/' | relative_url }}) for the
  definition, assessment, and profile-result API.
- [Use the command line]({{ '/guides/cli/' | relative_url }}) for all commands, formats, and exit
  codes.
- [Add a framework]({{ '/guides/add-a-framework/' | relative_url }}) for a typed custom engine.
- [Analyze a case]({{ '/guides/analyze/' | relative_url }}) for sufficiency reports, explicit
  domains, acquisition models, symbolic proofs, and resource exhaustion.
- [Premise sufficiency]({{ '/research/premise-sufficiency/' | relative_url }}) for what the
  research results establish and what remains open.
