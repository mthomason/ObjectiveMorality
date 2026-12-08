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

## `declared_domains.py`

`FiniteDomainDeclaration` is a caller-supplied explicit finite domain;
`research_preset(engine_id)` returns the labelled finite slice used by the accepted
0.7 experiments. A preset is lazy (`values_for` returns a fresh iterator) and
reports its cardinality without materialising it. It is always an
`EXPERIMENTAL_PRESET` with a provenance note and is never selected automatically.

There is no implicit finite slice for an integer, text, list, or mapping leaf.
The adapter accepts a full Boolean/enum contract domain, a finite definition
`ValueSet` (a custom premise definition whose domain is explicitly finite), an
exact-assessment singleton, an assessment `ValueSet` for an integer or text leaf,
or an explicit declaration. A bounded integer range without a declaration is left
to M6 symbolic reasoning; it is not turned into an artificial production bound. A
`ValueSet` is an explicitly enumerated contract or assessment domain, not a
research slice; its values are still validated against the real premise
definition.

## `engine_adapter.py`

`build_engine_analysis(registration, action, case, declaration=None,
ledger=None)` resolves one engine's finite domain and assessment constraint and
returns an `EngineAnalysis`:

- `SUPPORTED`: the domain, constraint, classifier, and premise-backed validator
  are present; `run_scan(ledger=...)` scans them through the real
  `evaluate_case` method.
- `UNSUPPORTED`: a valid input cannot be analysed (an `INAPPLICABLE` premise, an
  infinite contract domain without a declaration, or an exact value outside a
  declaration). The record names the leaf, reason, and remedy.
- `INCONSISTENT`: a valid constrained assessment admits no value of its finite
  source.

Malformed declarations, contract conflicts, and values outside the 0.7 value
contract raise `InvalidAnalysisInput` or the specific philosophy exception.
Resource caps raise `BudgetExhausted`; a scan stopped by a soft evaluation cap
reports `EXHAUSTED`, `EMPIRICAL`, and no upper bound. An engine exception is a
recorded `Verdict` failure (`overflow` or `error`); a wrong verdict type is an
`EngineVerdictError`. A preset result is `EXHAUSTIVE_DECLARED_DOMAIN`, never a
broader mathematical claim.

`SUPPORTED` means the assessed case was resolved into finite records. The
computation scan remains the structural validation authority: for example, a
duplicate declared value is rejected by `run_scan`, not silently deduplicated.

**Single source of truth.** The classifier builds the engine's typed premise view
from the frozen assignment and calls `evaluate_case`; the adapter contains no
philosophical rule. Every list-typed leaf is conservatively marked
`order_sensitive`, so the Ethics of Care float-accumulation counterexample is
preserved. Mapping values are read as mappings, not by insertion order.

**Accounting.** Resolution freezes and validates each declaration candidate with
the cumulative ledger before filtering it. `DeclaredDomain.build` and
`Constraint.build` then freeze their own copies with the same ledger. A known
source cardinality is checked against `completions` before the source is consumed;
a filtered source is checked as allowed values accumulate. The adapter therefore
makes several structural passes over a declaration candidate (resolve, domain,
and sometimes constraint); each freeze pass is charged, and a huge product is
stopped before the second leaf or source is consumed. The definition validation
after a declaration freeze is a second traversal bounded by the frozen candidate
size; it is not separately charged. Exact-in-declaration membership uses the
canonical `value_key`, another bounded canonicalisation pass over the exact value
and declaration candidates; it stops at the match and is not separately charged.

The `completions` guard bounds the **enumeration product** (the constraint
intersection). Materialising a larger declared domain is bounded by
`validations`: for a constrained leaf the domain keeps the full finite source and
the constraint keeps the allowed subset, so a large declared domain with a small
allowed subset does not consume the completions cap, but its values are still
frozen and validated with the shared ledger.

**Complexity.** The structural loop is `O(L)` in bound leaves. Materialisation is
proportional to the examined source values and the nested size of the retained
domain and constraint. Let `S` be the examined source candidates, `N` the nested
nodes of the retained domain plus constraint, `R` the temporary collected source
values, and `D` the allowed product. Time is `O(S + N + L)` for
resolution/construction (with each freeze pass charged, plus the bounded
declaration-validation and exact-membership passes described above) and
`O(D · (L + C))` for the scan, where `C` is the engine call cost. Peak
construction memory is `O(N + R)`; the scan adds `O(V · L + K)` for `V` distinct
witnessed verdicts and `K` failure kinds. These are operation-count budgets, not
absolute memory or wall-clock guarantees.

The analysis layer is deliberately not imported by `import morals` or the
`run_engines`/`run_case` hot path. M2 provides no CLI or document; those are M8.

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
