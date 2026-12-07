# Adapters

Plumbing that the philosophy does not need to know about.

## `schema.py`

`build_case_schema()` builds the draft-07 input schema from the same enums and
dataclasses the engine uses, and `validate_case()` reports every problem at once.
`build_case_template()` returns a complete, valid starting document built from the
`MoralContext` defaults, which `morals new` writes as JSON.

## `results.py`

`build_result_document()` and `verdict_summary()` build the versioned result document
for one evaluated case. The `value`/`core`/`quality` keys match the audit record.

## `comparison.py`

`build_comparison_document()` evaluates two cases with separate runners and returns a
versioned document: both effective premise sets, the leaf-level `premise_diff`, the
registry-ordered verdicts, per-engine `value_changed`/`core_changed` flags, a summary,
and each run's consistency notes. `compare_premises()` is the pure diff used on its own.

Premise differences use effective premises and compare lists as ordered sequences with
multiplicity. The Rossian and Nietzschean rules count entries. The current Ethics of Care
implementation also adds floating-point relationship weights in list order before
truncating the total, so reordering identical entries can change its verdict. That is a
known numerical limitation of the algorithm, not an intended philosophical property; the
comparison keeps the order so it reports the difference faithfully. The document reports
observed differences and does not claim that one premise caused a verdict change.

## `sweep.py`

`build_sweep_document()` holds every effective premise constant except one scalar
premise and evaluates the resulting cases with separate runners. It returns a versioned
document with each tested point and its effective premises, the observed transitions, the
stable runs, and the engine version and revision. `sweepable_leaf_paths()` and
`sweep_leaf_kind()` expose the supported experiment parameters to Python consumers, MCP
servers, and web pages. The document states that stability is observed only across the
tested values; it makes no probability or confidence claim.

## `batch.py`

`build_batch_document()` evaluates a sequence of resolved cases, preserving each input's
index and source and every failure that stopped a case. It returns a versioned document
with per-case results and descriptive aggregates: verdict and core distributions,
unanimity counts, and each case's core grouping. Tied pluralities are listed in full; the
document does not designate a winning classification. Agreement is a count, not
correctness.

Input failures and evaluation failures are distinguishable. A case that could not be
read or validated keeps its errors and has no premises, because no context was built. A
case that validated but failed during evaluation keeps both its errors and the effective
premises that were evaluated, so the numerical failure can be reproduced on its own.

## `serialization.py`

`MoralContextManager` saves and loads a context by name in a data directory. The
file-level helpers are also public:

```python
from morals import context_from_json, context_to_json
```

These replace the removed `MoralContext.from_json` and `MoralContext.to_json` methods.
The JSON field names and file format are unchanged. `MoralContext.to_dict` and
`from_dict` remain on the context because the guardrail embeds premises in the audit
record.

## `revision.py`

`engine_revision()` is a SHA-256 digest over every module that can change a verdict:
all of `philosophy/` plus `adapters/serialization.py`. Provider policy, the revision
module itself, and the CLI are excluded. `tests/test_revision.py` fails if a new
philosophy module is not listed, so adding an engine cannot silently leave the
revision unchanged.

The revision changes when files move, because the digest includes each file's path.
Historical audit records keep their recorded revision; replay reports a mismatch
rather than rewriting them.
