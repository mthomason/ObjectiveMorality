# Adapters

Plumbing that the philosophy does not need to know about.

## `case_document.py`

The keyed-premise case document is the canonical 0.8 input. A document declares
`format: "objective-morality-case"`, a version, a label, an action, and a map of
premise keys to exact values, constraints, or inapplicability reasons. An absent
key is unknown, never a default. `parse_case_document()` validates against the
selected profile and returns a `LoadedCase`; `build_case_document_schema()` and
`build_case_document_template()` produce the draft-07 schema and a blank editable
document.

## `keyed.py`

Shared normalization and status-aware evaluation for the keyed comparison, sweep,
batch, and audit adapters. An undetermined side never receives a fabricated
verdict.

## `schema.py`

`build_case_schema()` builds the draft-07 schema for the legacy complete context
from the same enums and dataclasses the engine uses, and `validate_case()` reports
every problem at once. `build_case_template()` returns a complete, valid starting
document built from the `MoralContext` defaults. The keyed document is the
default for `morals new`; the complete template is retained for historical
compatibility.

## `results.py`

`build_result_document()` and `verdict_summary()` build the versioned result document
for one evaluated case. The `value`/`core`/`quality` keys match the audit record.

## `comparison.py`

`build_comparison_document()` evaluates two cases with separate runners and returns a
versioned document: both effective premise sets, the leaf-level `premise_diff`, the
registry-ordered verdicts, per-engine `value_changed`/`core_changed` flags, a summary,
and each run's consistency notes. `compare_premises()` is the pure diff used on its own.

Premise differences use effective premises and compare lists as ordered sequences with
multiplicity. The corrected Ethics of Care rule is relational and set-based; reordering
identical relationship entries does not change its verdict. The legacy Rossian contract
counted entries, but the corrected rule reads duties and degrees, not list length. The
document reports observed differences and does not claim that one premise caused a
verdict change.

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
`research_preset(engine_id)` returns a labelled finite slice for one of the five
corrected contracts whose bindings are honestly finite: Kantian (96 declared
completions), Aristotelian (240), Buddhist (576), Nietzschean (2916), and Rawlsian
(36; both primary-goods indices explicitly `{0, 1, 2}`). A preset is lazy
(`values_for` returns a fresh iterator), reports per-leaf and total cardinality
without materialising it, follows the current contract binding order, and carries
the `0.8-research-1` preset version. It is always an `EXPERIMENTAL_PRESET` with a
provenance note and is never selected automatically. No preset is registered for
a contract with a text, list, or mapping leaf.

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
ledger=None, require_affordable_completions=True)` resolves one engine's finite
domain and assessment constraint and returns an `EngineAnalysis`:

- `SUPPORTED`: the domain, constraint, classifier, and premise-backed validator
  are present; `run_scan()` scans them through the real `evaluate_case` method
  on the retained construction ledger.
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

`require_affordable_completions=False` is reserved for profile resolution: it
defers only the preliminary completion-product refusal so the caller can intersect
the selected domains and charge the actual common projections. Resolution still
consumes sources, validates, freezes, and charges the same cumulative ledger; it
does not use a temporary or unlimited ledger. Ordinary single-engine analysis keeps
the default early refusal.

`SUPPORTED` means the assessed case was resolved into finite records. Duplicate
declared and assessment values are rejected during resolution, and an
exact-assessment declaration is fully validated rather than truncated at its
first match. The computation scan remains the structural validation authority for
the records it receives.

**Cumulative operation.** The result retains the construction ledger.
`run_scan()` with no arguments uses it, so construction, validation, and
evaluation are cumulative by default; `current_budget_usage` exposes the current
total. Passing a new `ledger` or a `budget` is an explicit separate operation and
deliberately excludes construction charges. Repeated scans on the same record also
accumulate.

**Single source of truth.** The classifier builds the engine's typed premise view
from the frozen assignment and calls `evaluate_case`; the adapter contains no
philosophical rule. Every list-typed leaf is conservatively marked
`order_sensitive`, so the Ethics of Care float-accumulation counterexample is
preserved. Mapping values are read as mappings, not by insertion order.

**Accounting.** A finite source is never advanced before the ledger permits it.
`_consume_source` charges `validations` before calling `values_for` and before
every `next`. A known source cardinality costs exactly that many pull charges and
does not perform a final end-of-iteration pull; an unknown cardinality charges one
for every pull attempt, including the final `StopIteration` observation, so it
costs one more unit than the number of values. An already-terminated ledger fails
before the source factory or iterator is invoked. `size_for` is O(1) metadata and
may be read before a charge; `values_for` and iterator pulls may not.

Resolution freezes and validates each candidate with the cumulative ledger before
filtering it. Duplicate values are rejected using the canonical `value_key`.
`DeclaredDomain.build` and `Constraint.build` then freeze their own copies with
the same ledger. The definition validation after a declaration freeze is a second
traversal bounded by the frozen candidate size; it is not separately charged.
Exact-in-declaration membership validates the entire declaration, so a malformed
suffix after a matching value cannot be hidden by the exact singleton. Its
canonical-key and duplicate checks are bounded canonicalisation passes; they are
not separately charged.

Affordability guards use the ledger's **remaining** budget, not only the original
configured maximum, and call `refuse` (which records no usage) when a known
planned product cannot fit. The actual enumeration product is charged later by
the scan. The `completions` guard bounds the **enumeration product** (the
constraint intersection). Materialising a larger declared domain is bounded by
`validations`: for a constrained leaf the domain keeps the full finite source and
the constraint keeps the allowed subset, so a large declared domain with a small
allowed subset does not consume the completions cap, but its values are still
frozen and validated with the shared ledger.

**Complexity.** The structural loop is `O(L)` in bound leaves. Materialisation is
proportional to the examined source values and the nested size of the retained
domain and constraint. Let `S` be the number of source pull attempts (including
the end-of-iteration pull for an unknown source), `N` the nested nodes of the
retained domain plus constraint, `R` the temporary collected source values, `Kd`
the canonical keys retained for duplicate detection, and `D` the allowed product.
Time is `O(S + N + L)` for resolution/construction (with each freeze pass and
source pull charged, plus the bounded declaration-validation and
exact-membership passes described above) and `O(D · (L + C))` for the scan, where
`C` is the engine call cost. Peak construction memory is `O(N + R + Kd)`; the scan
adds `O(V · L + K)` for `V` distinct witnessed verdicts and `K` failure kinds.
These are operation-count budgets, not absolute memory or wall-clock guarantees.

The analysis layer is deliberately not imported by `import morals` or the
`run_engines`/`run_case` hot path. M2 provides no CLI or document; those are M8.

**Real-engine relevance.** `EngineAnalysis.run_relevance()` passes the resolved
domain, assessment constraint, classifier, and premise-backed validator to
`morals.computation.relevance`; it does not re-derive the assessment. Like
`run_scan()`, it continues on the construction ledger by default, charges the
admissible product once as a hard `completions` guard, and charges each engine
evaluation separately. Relevance therefore cannot traverse a completion space that
a scan of the same analysis would refuse. The generic layer reports fixed and
unresolved leaves separately, proves verdict-irrelevance only over the declared
finite product, and never turns a failure or a budget stop into relevance. M3
relevance is under the current assessment; it does not remove assessment
constraints or generate reasons.

Leaf-level verdict-irrelevance is axis-parallel and does not imply joint
determination when evaluation failures can disconnect the successful domain. M5
acquisition and M7 profile reasoning must not eliminate premises, or infer joint
determination, from an `IRRELEVANT_PROVEN` status while failures are possible.

### Determination domain versus background domain (M4 input)

`EngineAnalysis.domain` is the **determination domain**: exact assessments become
singletons, and an assessment `ValueSet` on an otherwise infinite type becomes the
analysis domain. It must not be used as the background for reason-constraint
removal. The mathematical objects are distinct:

- `D`, the **background domain** per leaf: the contract domain (Boolean/enum, or a
  finite definition `ValueSet`) or an explicit finite declaration. Integer, text,
  list, and mapping leaves without such a declaration have no finite background.
- `C`, the **assessment constraint**: exact singleton, constrained subset, or the
  full background for an absent assessment.
- M2 determination scans `C` over `D`; for an exact assessment this is a singleton
  intersection and is correct for determination.

A reason `R` is a constraint over `D`. Removing a supplied leaf constraint means
restoring that leaf's full background values `D_i`, not leaving the singleton
domain in place. The empty reason is sufficient only if the rule is constant over
`D`; a singleton determination domain makes that test vacuous. For the complete
Kantian example `(self_collapse=True, contradiction_in_will=False)`, `D` is the
four Boolean pairs and `(False, False)` yields `PERMISSIBLE`, so the empty reason
is not sufficient even though the point-domain scan says `IMPERMISSIBLE`.

M4 implements this in `morals/adapters/explanations.py`:
`resolve_background_domain(analysis, case, declaration=..., ledger=...)` returns a
`BackgroundResolution` with a finite analysis domain, supplied constraint, per-leaf
provenance, `restricted_leaves`, and the analysis product. The analysis must have been built
with `bind_explanations=True`, which records a private input binding (contract/action/case and a
declaration fingerprint computed from frozen values with the shared ledger). The resolver
recomputes those fingerprints and rejects a mismatched case/declaration before resolution.
Built-in/custom finite sources are fingerprinted from their actual streamed values; a mutated or
regenerated source therefore cannot silently change the background. The declaration values used
for the background are the frozen snapshot actually consumed while building the analysis, not a
second traversal, so a stateful source cannot diverge between binding and use. The resolver also
projects its per-leaf background domain and supplied constraint back to the M2 determination
domain/constraint and returns `INCOMPATIBLE` if they disagree. A supported background with
a restricted leaf is visibly `MIXED_RESTRICTED`: reasons retaining/fixing the restriction are
exact over their cube, but removal and minimality/necessity for that leaf are unknown; permissive
sets refuse; a foil reachability scan on a restricted background is `UNKNOWN`, never global
unreachability. An infinite background cannot be finitely weakened: M4 retains the finite
assessment restriction, requires an explicit finite declaration, or leaves it to the separate
M6 symbolic proof path (`prove_engine_threshold`). A finite
assessment `ValueSet` is `C`, not `D`; removing it requires restoring the infinite contract domain
or a declaration. M4 keeps the background and determination records separate; the resolver is
the only place that reconstructs `D` from the contract/declaration, and no ordinary scan uses
it.

### Symbolic proof bridge (M6)

`EngineSymbolicRunner` is the only adapter path that builds a typed premise view with
symbolic integer leaves and calls the real `evaluate_case`. It is not
`EngineClassifier`: symbolic fork and unsupported control flow must propagate to the
computation executor rather than becoming a recorded `Verdict` failure. The runner
does not route symbolic values through `build_engine_analysis`, `freeze_value`,
`PremiseValueValidator`, `DeclaredDomain`, `Constraint`, `premise_from_context`, or
the execution-plan reader; all of those reject a non-`int` symbolic value.

`build_symbolic_runner(registration, action)` accepts only the exact canonical
registration returned by `default_engine_registrations()`, uses the canonical engine
class, creates a fresh instance, verifies the class and `evaluate_case` override, and
requires the canonical contract. A custom factory, subclass, alternative class, or
custom registration claiming the canonical metadata is refused. Source revision
identity assumes a trusted installation and stable source during execution; it does
not authenticate arbitrary runtime callables. The generic computation
`prove_threshold`/`SymbolicRunner` remains a trusted conformance interface, and a
caller-created `Eligibility` is not independent audit evidence.

`resolve_symbolic_eligibility(engine_id)` converts an eligible manifest into the
computation `Eligibility`, validates the manifest leaf partition, symbolic integer
definitions, and finite domains against the real contract, and records the current
`analysis_revision()`. `prove_engine_threshold(engine_id, action, target, ...)` is the
high-level internal M6 entry point: it resolves the canonical registration itself and
returns `ThresholdProof.unsupported_result(...)` for an unaudited engine, revision
mismatch, or manifest mismatch. It never accepts a caller-supplied engine factory for
an audited claim. M8 owns the public document, CLI, and case-to-`SymbolicConstraint`
conversion; M6 accepts the explicit constraint/assessment records.

## `symbolic_manifest.py`

`SYMBOLIC_MANIFESTS` is **empty** after the 0.8 philosophical corrections. The
two former entries audited the 0.7 trust-based Contractualist rule and the legacy
`RawlsianEngine` trust-sign proxy; both were removed because neither is the
canonical implementation. The corrected Contractualist rule reads principle text,
standing enums, and per-person burden lists, and the corrected Rawlsian rule
compares two primary-goods indices, so neither matches the fragment grammar. A
revision-digest update would have asserted an audit that never happened. Every
symbolic request is therefore refused as `UNSUPPORTED_ENGINE`. The dataclasses,
resolver, and positive-audit test grammar remain so a future rule can be audited
and added deliberately. Each future entry must name the exact literal
`engine_revision()` it was audited against, the fragment id/version and manifest
version, the symbolic
and finite leaves, the finite domains, the audited modules/functions, empty
helper dependencies, the allowed/forbidden operation classes, the positive audit
method, and the accepted evidence.

`resolve_manifest(engine_id, current_engine_revision=...)` returns an explicit
`ELIGIBLE`, `UNSUPPORTED_ENGINE`, `REVISION_MISMATCH`, or `MANIFEST_MISMATCH`
resolution. A manifest-version, digest, or contract disagreement is a refusal, never
eligibility. The computed manifest digest identifies the manifest contents; it is not
a signature and does not authenticate or approve modified contents. The test suite
re-derives the fragment from the current source with a conservative positive AST
allowlist. That audit admits only direct premise field reads, a direct `<` comparison
with an exact integer constant (including the reversed form), an audited boolean test
of a finite leaf, the Contractualist short-circuit `or`, and returns of declared
verdict members. It rejects every other statement, helper call, arithmetic,
conversion, truthiness of a symbolic integer, equality, identity/type check,
collection or attribute operation, loop, temporary, and unrecognized AST form. A
future helper requires a recursive taint/data-flow audit of every call path and an
explicit `helper_dependencies` entry; M6 admits none. The real engines resolve
against the manifest; an engine change changes the engine revision and refuses
until the manifest is re-audited.

## `analysis_revision.py`

`analysis_revision()` is a SHA-256 digest over a fixed list of computation modules,
`engine_adapter.py`, `declared_domains.py`, `explanations.py`, `profile.py`,
`sufficiency.py`, `symbolic_manifest.py`, and `analysis_revision.py` itself. It is separate from
`engine_revision()`: the latter pins the philosophy rule source, the manifest pins
the engine revision and fragment, and the analysis revision pins the proof
algorithms/bridge/manifest source. A proof records both. The list excludes every
philosophy module, so a philosophy change does not alter the analysis digest directly;
it changes `engine_revision()` and invalidates the manifest pin. The file list is
covered by a test that derives the expected set from `computation/*.py` plus the
explicit adapter modules. The digest identifies contents under a trusted installation;
it is not a signature or authentication. M6 does not change the versioned result
documents; M8 owns their analysis metadata. The document and input-decoding modules are
deliberately outside the digest: output identity is the document schema version, and
input decoding is a thin validated boundary.

## `sufficiency.py` (M8)

`analyze_sufficiency(action, case, engine_ids=..., ...)` is the public orchestration path. It
builds one cumulative `BudgetLedger` unless the caller supplies a ledger, preserves the caller's
selected order, and returns frozen `SufficiencyAnalysis` and `EngineSufficiency` records. The
records expose a read-only projection (`EngineFiniteAnalysis`), scans, relevance, reasons, foil,
permissive sets, minimax and explicit-model acquisition, symbolic proofs, selected-profile
determination, and cumulative budget snapshots. The public graph retains no mutable analysis
ledger, classifier, or `run_scan` method.

Orchestration checks the originating ledger termination after every section. A soft or hard stop
preserves evidence already returned and performs no later expensive work. A conservative
acquisition preflight compares the acquisition state-space bound with the remaining `states` cap
without charging or terminating the ledger. Explicit prior and cost models are validated once,
before the minimax preflight, and the immutable snapshot is reused for expected-cost acquisition;
a malformed built-in or custom model therefore raises instead of being hidden by a skipped
preflight. `unconditionally_determined()` accepts a finite unconditional scan or a complete
`PROVEN` symbolic proof with no narrowing claim constraint; a conflicting or narrower proof does
not satisfy strict determination.

## `sufficiency_document.py` (M8)

`build_sufficiency_document(analysis)` serializes the retained records into the versioned
`"document": "sufficiency"` / schema `"1"` family. It is deterministic, O(result size), and never
scans, searches, proves, or charges the ledger. Fractions serialize as exact numerator/denominator
objects, and rounded views are named separately. The builder validates its input records rather
than repairing them.

## `sufficiency_inputs.py` (M8)

The CLI's three optional versioned input families are decoded here: finite domain declarations
(`objective-morality-domain`), priors (`objective-morality-prior`, uniform or factorized), and costs
(`objective-morality-costs`, unit or per-leaf). Values are converted through the selected engine's
real premise definitions. Unknown fields, unknown leaves, empty declarations, floats or booleans
where exact weights are required, and malformed budget overrides are input errors. Correlated prior
documents are recognized and rejected with a deferral message; the internal computation class is
not part of the 0.7 public root API.

## `profile.py` (M7)

`build_profile_analysis(registrations, action, case, declarations=..., ledger=...)`
builds one finite `EngineAnalysis` per selected engine, on one shared ledger, in the
caller's selected order. `build_builtin_profile_analysis(engine_ids, ...)` resolves
the same records for built-in IDs while preserving that order. Neither function
selects a research preset automatically; declarations remain explicit.

Shared premise keys are checked with `PremiseDefinition.is_compatible_with` before
analysis; an incompatible shared key raises `PremiseContractConflict`. The common
domain values are the per-leaf intersection of the selected finite domains, preserving
the first analysis's value order. The common constraint is the intersection of the
per-engine effective assessment restrictions, filtered to common values; an empty
intersection is represented and later reported as `INCONSISTENT`. `ProfileLeafSource`
and `ProfileLeafProvenance` record each contributing engine's status, domain strategy,
constraint presence, and note.

`ProfileAnalysisStatus` distinguishes `SUPPORTED`, `UNSUPPORTED` (an analysis has no
finite domain), and `INCONSISTENT` (an analysis has no completion or the common
effective domain is empty). A missing declaration is never replaced by a bounded
sample. Each selected analysis is resolved with deferred completion affordability;
the common-domain intersection is then the affordability authority. A preliminary
per-engine domain may therefore be larger than the completion budget when another
component's declaration narrows the common domain. Resolution remains fully charged
for validations, source consumption, and freezing. `ProfileAnalysis.run()` continues
on the construction ledger by default and delegates to
`morals.computation.profile_determination`.

The resulting report is basic selected-profile determination over the common finite
domain. Its canonical evidence is one `ProfileVectorWitness` per retained vector,
combined with a typed `ProfileEvidenceSource`; the convenience vector/witness fields
are derived. The computation report validates component-result order and coverage,
projection agreement, scan and metadata consistency, retained-witness membership
and vector association, and status/claim invariants against the retained records. It
is not a global profile explanation, not all-reachable-vector enumeration, not
optimal shared-premise acquisition, not a consensus score, and not an aggregate
moral verdict. M7 does not change the ordinary profile runner, selection semantics,
profile-result documents, contractual rules, readiness, or `engine_revision()`.

**Symbolic boundary.** M7 profile composition requires an explicit common finite
domain. An engine whose analysis needs an infinite leaf and has no declaration is
reported as an unsupported component. The adapter does not substitute a bounded
integer sample for that leaf, and a compatible M6 symbolic proof is a separate
sufficiency path, not a finite joint-domain witness. General mixed symbolic/finite
joint solving is deferred; unsupported combinations are reported honestly.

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

### Acquisition input (M5)

The generic acquisition functions in `morals.computation.acquisition` consume the
`classifier`, determination `domain`, and assessment `constraint` from a supported
`EngineAnalysis`. They do not build a philosophy-specific acquisition policy:
`minimax_acquisition(classifier, domain, constraint, ...)` is model-free, and
`expected_cost_acquisition(..., prior, cost_model, ...)` requires an explicit
caller-supplied model. The adapter supplies no implicit prior or cost. A constrained
unresolved leaf remains queryable over its currently admissible values; a singleton
constraint is fixed. The real-engine M5 tests cover Kantian, Rawlsian, Contractualist,
and Utilitarian analysis records.
