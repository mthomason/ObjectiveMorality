# `morals.computation` — generic sufficiency computation

The standard-library-only core for the 0.7 sufficiency layer. It knows nothing
about moral traditions, premise keys, engines, adapters, or the CLI. It operates on
a **classifier** (a deterministic function over a finite set of leaves) and a
**declared domain**, and it reports what an enumeration establishes.

This package is introduced by milestone M1. Engine integration, relevance,
explanations, acquisition, symbolic proofs, profile determination, the document,
and the CLI belong to later milestones and are not here yet.

## Reading order

1. `types.py` — the enumerated statuses (`Determination`, `SufficiencyKind`, …).
2. `budget.py` — immutable caps and the cumulative `BudgetLedger`.
3. `values.py` — deep freezing and type-identity-preserving value keys.
4. `validation.py` — the single domain/constraint validation authority.
5. `domain.py` — `DeclaredDomain` and `Constraint`.
6. `classifier.py` — `Verdict`, the `Classifier` protocol, and partial functions.
7. `space.py` — `Scan` and exact finite enumeration.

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

## Value contract

The computation value layer supports `bool`, `int`, `str`, `Enum` members
(including `IntEnum`/`StrEnum` with class identity preserved), tuples/lists,
frozensets/sets, and mappings, all deeply frozen. It rejects `float` (there is no
float premise type, and `nan`, `inf`, and `-0.0` have no faithful semantics here),
`bytes`, and any custom object, including frozen dataclasses. Hashability is not
immutability, so there is no arbitrary-hashable fallback.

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

## Complexity

Let `n` be the number of leaves, `D = ∏|D_i|` the product size, `V` the number of
distinct witnessed verdicts, `K` the number of failure kinds, `S` the total nested
size of the declared values, and `C` the per-call cost of the classifier.

- Domain validation is `O(S)` time and `O(S)` transient memory: every value is
  deep-frozen, then keyed (`value_key`, `O(nested size)` per value, so `O(S)`
  total), and stored in a duplicate-detection index.
- Constraint validation is `O(Σ_{constrained leaves} |D_i| + Σ allowed values)`
  time for the per-leaf membership indexes and the allowed-value lookups, with
  `O(max |D_i|)` transient memory for one index at a time.
- Enumeration is `O(D · (n + C))` time: each completion builds an `n`-wide
  read-only assignment by **structural sharing** (the already-frozen domain values
  are referenced, not deep-copied) and calls the classifier once.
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
| `reasons` | soft | 10,000 |
| `forks` | hard | 10,000 |
| `profile_evaluations` | soft | 10,000,000 |

These defaults are **provisional**. Final defaults are a benchmark-derived decision
in M8. A hard cap raises `BudgetExhausted`; a soft cap raises the same exception
with `hard=False`, and the caller returns an honest partial result. A cap of N
permits exactly N units; the next charge raises. No work occurs after exhaustion.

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
