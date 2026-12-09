# `morals.computation` — generic sufficiency computation

The standard-library-only core for the 0.7 sufficiency layer. It knows nothing
about moral traditions, premise keys, engines, adapters, or the CLI. It operates on
a **classifier** (a deterministic function over a finite set of leaves) and a
**declared domain**, and it reports what an enumeration establishes.

This package is introduced by milestone M1; M3 adds relevance. Engine integration
lives in the adapter layer. Explanations, acquisition, symbolic proofs, profile
determination, the document, and the CLI belong to later milestones and are not
here yet.

## Reading order

1. `types.py` — the enumerated statuses (`Determination`, `SufficiencyKind`, `RelevanceStatus`, …).
2. `budget.py` — immutable caps and the cumulative `BudgetLedger`.
3. `values.py` — deep freezing and type-identity-preserving value keys.
4. `validation.py` — the single domain/constraint validation authority.
5. `domain.py` — `DeclaredDomain` and `Constraint`.
6. `classifier.py` — `Verdict`, the `Classifier` protocol, and partial functions.
7. `space.py` — `Scan` and exact finite enumeration.
8. `relevance.py` — three-valued streaming relevance and its witness records.
9. `reasons.py` — sufficient reasons, established removal, compatible cubes, foil, and
   permissive single-leaf sets.

## Independence

The modules import only the Python standard library and each other. The package
must not import `morals.philosophy`, `morals.adapters`, `morals.application`, or
`morals.cli`; a test enforces this. Engine-specific integration is placed in the
adapter layer in a later milestone. The package root (`morals/__init__.py`) does
not export this package in M1, so the evaluation hot path is unchanged.

## What a scan reports

`Scan.determination` is one of:

- `UNCONDITIONAL` — exhaustive, at least one successful completion, no evaluation
  failures, exactly one verdict. This is the only unqualified "determined".
- `CONDITIONAL_ON_SUCCESS` — one verdict among successful completions, but some
  admissible completions failed. Failures are reported separately.
- `NOT_DETERMINED` — more than one verdict, or no successful completion.
- `INCONSISTENT` — the declared domain has no completion.
- `UNKNOWN` — the scan stopped at the evaluation cap.

`sufficient_for(target)` defaults to the unconditional reading. It returns `None`
only when the conclusion is genuinely unknown — the scan did not finish and has
witnessed no verdict different from `target`. A singleton witnessed verdict under
an incomplete scan is never sufficiency; and an incomplete scan that has already
witnessed a verdict different from `target` returns `False`, because that is a
known counterexample even though the complete verdict set remains unknown.

An **invalid domain declaration** (an empty leaf domain, duplicate values, a
malformed constraint) is rejected by validation. A constraint that is well formed
but whose intersection with its domain admits no completion is represented as an
`INCONSISTENT` scan (`Scan.inconsistent()`), whose `sufficiency` is `INCONSISTENT`
for every target — never vacuous sufficiency. These are different from each other
and from `NOT_DETERMINED`.

## What relevance reports

A leaf is **unresolved** when more than one value is currently admissible for it,
whether free or constrained. Exact and singleton-constrained leaves are fixed and
are not tested. **Declared in the contract is not relevance**: a declared leaf can
be proved irrelevant in the current context.

`RelevanceReport.per_leaf` has one record per unresolved leaf:

- `RELEVANT` — an admissible witness pair agrees on every other leaf, differs at
  this leaf, and yields two distinct successful verdicts. The record stores the two
  assignments and verdicts.
- `IRRELEVANT_PROVEN` — the applicable declared finite domain was examined
  exhaustively with no such pair.
- `UNKNOWN` — the evaluation budget stopped the examination.

Fixed leaves are reported separately in `fixed_leaves`, and all declared leaves in
`leaves`. The partition distinguishes declared from contextually relevant.

Failures are not verdicts and never witness relevance. The report counts failure
kinds and provides `failure_scope`; `IRRELEVANT_PROVEN` concerns successful
verdicts only and does not establish irrelevance for evaluation success or
unconditional determination.

### Individual irrelevance is not joint determination

An `IRRELEVANT_PROVEN` status is **axis-parallel**: it says that no line parallel
to that leaf's axis contains two distinct successful verdicts. If no evaluation
fails, proving every unresolved leaf irrelevant does imply one constant verdict
over the whole product, because any two completions can be connected by changing
one leaf at a time. Evaluation failures break that argument because the
successful completions can be disconnected:

| `a` | `b` | outcome |
| --- | --- | --- |
| false | false | `GOOD` |
| true | true | `BAD` |
| false | true | failure |
| true | false | failure |

Every axis line mixes a success with a failure, so both leaves are
`IRRELEVANT_PROVEN`; nevertheless the successful domain contains two verdicts and
nothing is determined. This is why failures are not verdicts and why
`failure_scope` qualifies the result. M5 acquisition and M7 profile reasoning
must not eliminate premises, or infer joint determination, from leaf-level
verdict-irrelevance when evaluation failures are possible.

The algorithm streams contexts and does not materialise the Cartesian product. For
`v` unresolved leaves with allowed product `D`, worst-case time is
`O(v · D · (L + C))` for `L` declaration leaves and classifier cost `C`; a witness
stops its target immediately. Each assignment is an `O(L)` read-only mapping over
the already-frozen domain/constraint values; structural sharing means nested
values are not copied per evaluation. Validation's nested-value cost is charged by
the shared authority. Record construction freezes the stored witness assignments,
an `O(nested witness size)` pass that is not separately charged. Memory retains the
input records, the partition tuples, one in-flight and one first-success
assignment per context, one witness pair per relevant leaf, and failure counters:
`O(v · L + K)` mapping entries plus the nested witness values, not the product.
The earlier research's "O(1) extra memory" treats the input, the output witness
records, and the classifier's verdict storage as excluded; the precise bound above
includes them.

The admissible product `D` is charged **once**, as a hard `completions` guard,
before any target is examined. Each target's examination spans that whole product
(every context times every target value), so the operation's completion space is
`D`, not `v · D`; `evaluations` separately charges the actual classifier calls, at
most `v · D` and fewer when a witness stops a target. This matches `scan()`, which
streams its product but charges it before enumeration, so relevance cannot examine
a space that a scan would refuse under the same completions budget. A point space
with no unresolved leaves charges the one completion it contains, as a point scan
does. A soft evaluation exhaustion preserves completed leaf results, marks the
interrupted and remaining leaves `UNKNOWN`, sets `complete=False`, and performs no
further evaluation. A product over the completions cap, another hard failure, or
an already-terminated ledger propagates.

## What reasons report

`reasons.py` explains a target verdict. A **point reason** fixes leaves to singleton values; an
**established constraint reason** is a sub-constraint of the supplied assessment obtained by
removing whole leaf constraints, retaining the assessment's value-sets exactly. A **compatible
completion** is a hypothetical point cube whose literals are values the assessment allows; it is
never labelled established, and omitted supplied leaves range over the background. An empty
reason removes every supplied restriction and is analyzed over the true background; on a
background with restricted infinite leaves it is unanalysable.

Three-valued minimality distinguishes `PROVEN_MINIMAL`, `MINIMALITY_UNKNOWN`, and `NOT_MINIMAL`.
Inclusion-minimality is not minimum cardinality. Necessary leaves are reported only when the
relevant minimal-reason enumeration is complete and nonempty. Exact-singleton/assessment
restrictions must never be used as the background for removal; the adapter resolves that
background separately (see `morals/adapters/README.md`).

The family/standard is explicit: case point reasons, established assessment constraints, or
compatible point cubes, under unconditional or conditional-on-success sufficiency. Failures are
not verdicts; an all-failure or empty domain never establishes a reason; a partial scan that has
seen only the target is not sufficiency. The anchored monotonicity lemma lets a clean greedy
drop-one pass claim minimality and lets minimality check immediate weakenings, with the
assumptions stated in the reason records and the implementation docs.

Foil-excluding cubes are separate from sufficient reasons. `FOIL_EXCLUDED_UNCONDITIONALLY`
requires no failures; `FOIL_EXCLUDED_CONDITIONALLY` allows failures but no successful foil;
`FOIL_EXCLUDED_VACUOUSLY` is all-failure. Multi-valued foil exclusion proves only "not foil".
Foil reachability over a restricted background is `UNKNOWN`, never global unreachability. An
interrupted reachability examination is `UNKNOWN` unless that same partial scan already
witnessed the foil: a witnessed foil is `REACHABLE` even though the remainder of the scan is
unknown, and no further analysis is attempted on the terminated ledger. M4 enumerates CASE
cubes that all contain the successful case point, so a vacuous CASE cube is mathematically
unreachable; the status remains for a future assessment-scope foil object that is not anchored
at a success. A zero-budget examination of the case point is reported as an
unknown/interrupted examination, never as "the case has no verdict".

Permissive single-leaf sets are exact only when every value slice is exhaustive. The unconditional
maximum is the union of individually unconditional values. The conditional-on-success maximum is
not just the union of individually conditional values: failure-only values (which introduce no
successful verdict) are included whenever the target-success part is nonempty. Individual
maps and maximal maps are distinct; no maximality is claimed from incomplete evidence. The
single-leaf union theorem does not authorize products of per-leaf maxima or composition of
context-relative sets.

Accounting: one analysis-background `completions` guard per prepared operation; `scans` per
actual evidence scan; `candidates` per candidate visit (including pruned/cache/unanalysable
visits); `reasons` per reportable reason slot; `evaluations` per classifier call. Structural DFS
fixes restricted leaves and prunes supersets of sufficient reasons, so exponential traversal is
bounded even when scans/cache would otherwise hide it. A reason slot is reserved before
drop/minimality work that can exhaust the ledger; a terminal budget emits the strongest
already-accounted sufficient evidence with `MINIMALITY_UNKNOWN` and no new charge. If a
minimality check has already proved a proper subset sufficient, that smaller witness is emitted
instead of the non-minimal anchor. A background with any restricted leaf reports
`complete=False` even when the mandatory restricted fragment was fully traversed, because
removal and necessity for that leaf remain unanalysable.
Cached evidence includes retained witness assignments for compatible completion; each cache miss
corresponds to exactly one actual scan (`cache_misses == scans`), while a cache hit costs no scan
but still consumes the candidate visit that reached it. Before a candidate is scanned, the
private trusted `_scan_core` checks leaf coverage and canonical membership in the analysis
domain, so a private caller cannot widen a cube; public `scan()` still performs full validation
first. The check is candidate-assembly work covered by the candidate visit.

## Value contract

The computation value layer supports `bool`, `int`, `str`, `Enum` members
(including `IntEnum`/`StrEnum` with class identity preserved), tuples/lists,
frozensets/sets, and mappings, all deeply frozen. It accepts primitive scalars only
at their exact types: a subclass of `int` or `str` is rejected, because subclasses
may carry mutable state or override equality/hash. It rejects `float` (there is no
float premise type, and `nan`, `inf`, and `-0.0` have no faithful semantics here),
`bytes`, and any custom object, including frozen dataclasses. Hashability is not
immutability, so there is no arbitrary-hashable fallback.

`DeclaredDomain` and `Constraint` equality and hashing are type-identity-preserving:
a domain whose values differ only by `True` versus `1`, or by enum class, compares
unequal and hashes differently, so these records can be used for semantic
comparison and caching without conflating distinct values.

### Ownership and structural sharing

A `MappingProxyType` is a read-only *view*, not an immutable snapshot. Every
mapping — a `dict`, an `OrderedDict`, or a mapping proxy over a caller-owned
dictionary — is copied into a private dictionary behind a fresh proxy. Mutating a
source or a proxy's backing dictionary after construction cannot change a stored
domain, a constraint, a scan witness, or a cached equality/hash signature.

Structural sharing is kept where it is genuinely safe: scalars and enum members
are shared, and enumeration builds each `n`-wide assignment from references to the
already-frozen domain values rather than copying them.

Supported values are finite, acyclic nestings at most `MAX_NESTING_DEPTH` (256)
deep. A cycle or an over-deep nesting raises `UnsupportedValue` rather than
recursing without bound or raising `RecursionError`.

### Canonical identity and classifier assumptions

`value_key` is computed over the frozen canonical value, so freezing is idempotent
and `value_key(freeze_value(x)) == value_key(x)`. Equal keys imply equal canonical
frozen values: exact primitive types and enum classes are preserved, tuple order
and multiplicity are preserved, lists normalize to tuples, and mappings and sets
are unordered.

Equal keys make classifier inputs interchangeable only for a classifier that
depends on the canonical frozen structure alone. A conforming classifier must:

- read mappings and sets by key or membership, never by iteration order;
- not distinguish a list from a tuple after freezing (both arrive as tuples);
- not depend on object identity or on mutable state outside the assignment;
- treat a failure as a failure, not as a verdict.

An arbitrary Python function can still observe mapping insertion order or a
pre-freeze container type; the package does not and cannot claim universal
equivalence for such functions. The tests include both a conforming classifier
whose result is invariant across equal-key mappings and a deliberately
order-sensitive function that is not, documenting the boundary. Value keys are
stable snapshots, so they are safe cache keys for conforming classifiers.

## Complexity

Let `n` be the number of leaves, `D = ∏|D_i|` the product size, `V` the number of
distinct witnessed verdicts, `K` the number of failure kinds, `S` the total nested
size of the declared values, and `C` the per-call cost of the classifier.

- Construction (`DeclaredDomain.build`, `Constraint.build`) freezes each value in
  one depth-first pass, charging one `validations` unit per node *immediately
  before* that node is processed, so it stops at the cap instead of counting the
  whole value first. The cached signature is then computed over the frozen value
  in a second linear pass, `O(S)` total and not separately charged; it runs only
  after construction succeeded, so it is bounded by the charged size.
- Domain validation keys each frozen value once (`_key_of_frozen`, `O(nested size)`
  per value, `O(S)` total), charging one unit per node as it goes, and builds a
  duplicate-detection index. It never re-freezes or copies a mapping.
- Constraint validation is `O(Σ_{constrained leaves} |D_i| + Σ allowed values)`
  time for the per-leaf membership indexes and the allowed-value lookups, with
  `O(max |D_i|)` transient memory for one index at a time. The index and the
  allowed values use the same charged, non-copying key path.
- Enumeration is `O(D · (n + C))` time: each completion builds an `n`-wide
  read-only assignment by **structural sharing** (the already-frozen domain values
  are referenced, not deep-copied) and calls the classifier once.
- Record construction (`Scan`) freezes each distinct first-witness assignment
  once, `O(V · nested witness size)`; this is result bookkeeping, not part of the
  enumeration charge.
- Retained auxiliary memory is `O(V · n + K + S)`: one `n`-wide first-witness
  assignment per distinct verdict, the failure-category counts, and the
  already-frozen domain values that the witnesses reference.

There is no constant or verdict-only memory bound: stored witnesses, failure
categories, the declared values themselves, and the classifier's own cost are all
retained or paid. The `ResourceBudget` caps **operation counts**, not absolute
memory bytes or wall-clock, which are measured separately by the benchmark harness.

## Budgets

`ResourceBudget` is immutable; `BudgetLedger` is the mutable per-operation account.
Every sub-operation shares the ledger, so caps are cumulative. Charges are made
before the work they pay for.

| Pool | Kind | Cap in M1 |
| --- | --- | --- |
| `completions` | hard | 1,000,000 |
| `evaluations` | soft | 10,000,000 |
| `validations` | soft | 1,000,000 |
| `states` | hard | 200,000 |
| `scans` | soft | 20,000 |
| `candidates` | soft | 200,000 |
| `reasons` | soft | 10,000 |
| `forks` | hard | 10,000 |
| `profile_evaluations` | soft | 10,000,000 |

These defaults are **provisional**. Final defaults are a benchmark-derived decision
in M8. A hard cap raises `BudgetExhausted`; a soft cap raises the same exception
with `hard=False`, and the caller returns an honest partial result. A cap of N
permits exactly N units; the next charge raises. No work occurs after exhaustion.

`validations` counts nested value **nodes**, not top-level values: freezing and
keying charge one unit for each scalar, enum, container, mapping key, and mapping
value they visit. A mapping with N entries therefore costs `1 + 2N` nodes. The
counter stops a traversal at the boundary; it is not a memory-byte or wall-clock
limit. It also cannot bound work that a caller-supplied custom `Mapping`, value
validator, or classifier performs inside its own methods; the ledger bounds the
computation layer's own traversal and evaluation steps.

`BudgetLedger.ensure_active()` raises the operation-wide termination error without
charging, so a caller can avoid invoking more work after an earlier pool has
exhausted. `refuse(pool, amount)` terminates when a known planned amount is larger
than the remaining budget, also without recording usage. It is the affordability
check, distinct from `charge`, which records the units an affordable operation
actually spends.

## Example fragment

The following is a **fragment**, not a runnable documentation example. The complete,
tested versions of the circuit, majority, and threshold examples live in
`tests/computation/test_examples.py`.

```python
from morals.computation import (
	Constraint,
	DeclaredDomain,
	Determination,
	function_classifier,
	scan,
)

circuit = function_classifier(
	"a_or_b_and_c",
	("a", "b", "c"),
	lambda values: "1" if (values["a"] or (values["b"] and values["c"])) else "0",
)
domain = DeclaredDomain({"a": (False, True), "b": (False, True), "c": (False, True)})
result = scan(circuit, Constraint({}), domain)
assert result.determination is Determination.NOT_DETERMINED
```

## Later-milestone obligations

These are binding on later milestones and are deliberately not implemented in M1:

- `NO_JOINT_SUCCESS` requires a proof, not merely an unsuccessful bounded witness
  search.
- Symbolic sufficiency requires at least one satisfiable path.
- An exact assessment of an otherwise infinite-domain premise is a singleton and
  does not require a separate finite-domain declaration.
- Streaming domain construction — a budgeted iterator that never materializes the
  full declared domain — is M2 work. M1 `build` materializes the declared values
  but stops its traversal at the validation boundary.
