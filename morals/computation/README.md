# `morals.computation` — generic sufficiency computation

The standard-library-only core for the 0.7 sufficiency layer. It knows nothing
about moral traditions, premise keys, engines, adapters, or the CLI. It operates on
a **classifier** (a deterministic function over a finite set of leaves) and a
**declared domain**, and it reports what an enumeration establishes.

This package is introduced by milestone M1; M3 adds relevance, M4 explanations,
M5 acquisition, M6 narrow symbolic threshold proofs, and M7 basic selected-profile
determination. Engine integration lives in the adapter layer. The versioned
document, the CLI, and benchmark defaults belong to later milestones and are not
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
10. `acquisition.py` — model-free minimax acquisition, explicit priors and costs,
    expected cost, and greedy information gain.
11. `proofs.py` — fail-closed symbolic integers, exact integer regions, path-partition
    proofs, finite contexts, and replay-verified witnesses.
12. `profile.py` — common-domain component composition, seeded joint witnesses, and
    bounded profile determination.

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

## What acquisition reports

`acquisition.py` chooses which unresolved leaf to reveal next. A leaf is unresolved when its
current constraint admits more than one value; singleton-constrained leaves are fixed and are
never queried. A question branches only over the leaf's currently admissible values. The
model-free function is `minimax_acquisition(classifier, domain, constraint=None, ...)`.
`acquisition_state_bound(classifier, domain, constraint=None)` returns the same conservative
`product(width + 1)` state-space upper bound without validating, charging, or terminating a
ledger, so a caller can decide whether acquisition is affordable without doing acquisition work.
`validate_prior_and_cost(prior, cost_model, classifier, domain, ...)` performs the same explicit
model validation as expected-cost acquisition, charging validation work to the cumulative ledger
but building no acquisition states and evaluating no completion.

`AcquisitionResult` distinguishes:

- `DETERMINED` — a finite unconditional depth exists; no admissible completion fails, and the
  policy determines a verdict for every branch.
- `DETERMINED_CONDITIONAL` — a finite depth exists among successful outcomes only.
- `UNDETERMINED` — no query policy establishes the requested conclusion.
- `ALL_FAILURE` — no completion produces a verdict.
- `INCONSISTENT` — no completion exists. A malformed empty constraint is rejected before this
  status can be reported.
- `UNKNOWN` — an evaluation-budget stop left no conclusion.

The root `AcquisitionOutcome` reports successful verdict counts and failure counts separately.
The minimax recurrence is `D(C) = 0` when a unique successful verdict is known with no
failures, and otherwise `1 + min_i max_v D(C ∧ i = v)` over unresolved leaves and admissible
values. Unconditional depth requires every reachable branch to succeed and be determined. A
zero-success branch invalidates unconditional viability, even if another branch would otherwise
be determined; it does not invalidate the conditional-on-success question unless the successful
branches themselves cannot be determined. This is deliberately stricter than the research
prototype's skipped zero-success branch.

`expected_cost_acquisition(...)` requires explicit `Prior` and `CostModel` objects; there is no
implicit uniform prior, unit cost, or hidden moral probability. `UniformPrior` and
`UnitCostModel` are explicit convenience objects. Priors validate known leaves, admissible
values, finite nonnegative weights, positive total mass, and conditional denominators.
`FactorizedPrior` is a product of per-leaf weights and must record every classifier
leaf and every admissible value explicitly; a missing factor is rejected rather than
silently defaulted. `CorrelatedPrior` records a full explicit support table and is capped at
`MAX_CORRELATED_SUPPORT = 4096` completions; an over-cap or sparse correlated model is rejected,
never silently factorized. `CorrelatedPrior.from_assignments` enforces the cap incrementally,
and a custom prior whose full-domain validation would exceed `MAX_CUSTOM_PRIOR_SUPPORT`
is refused before enumeration.

**0.7 correlated-prior gate.** The M8 benchmark measured correlated-prior
construction plus its operation-local exact snapshot at the 4096-entry cap and
compared it with the factorized prior over the same 4096 completions. Both
committed interpreters exceeded the approved 4 MiB peak and 2 MiB incremental
over factorized ceilings by a wide margin, so correlated priors are deferred to
0.8. The class remains as internal computation code for its tests and the
retained benchmark evidence, but it is not a public root export and the CLI
rejects a correlated prior document. The factorized prior is the supported
compact model. The exact measurements are in `research/benchmarks/README.md`;
the support cap is unchanged.

Per-leaf costs must be finite, nonnegative, and present for every
classifier leaf; zero costs are allowed. The recurrence always fixes a leaf, so termination
does not depend on positive costs.

Expected cost is conditional on successful outcomes and normalized by successful prior mass.
The result reports failure probability separately. It also distinguishes:

- `unconditional_over_admissible` — every admissible completion succeeds and yields the same
  verdict. A zero-probability failure or contrary verdict still makes this false.
- `probability_one_under_model` — one successful verdict has all positive model mass. This can
  be true while `unconditional_over_admissible` is false.
- `unconditional_expected_cost` — defined only when no admissible completion fails; zero-mass
  branches still must admit a policy, but contribute zero expectation.
- `conditional_expected_cost` — defined when positive successful mass and a policy exist.

`greedy=True` selects the largest information-gain-per-cost question and is labelled a
heuristic, not an optimum. The accepted truth-table-25 fixture has optimal expected cost 2.25
and greedy 2.75 under the uniform prior and unit costs. Exact mode reports every tied optimal first question in classifier order.
Shared `first_question`/`first_questions` describe the unconditional policy when one exists,
otherwise the conditional policy; `conditional_first_question(s)` and
`unconditional_first_question(s)` identify each policy separately. A terminal conditional policy
has no conditional first question even if an unconditional policy still needs one.

### Numerical contract

Exact expected-cost optimization uses `fractions.Fraction`. Every finite `int`, `float`, or
`Fraction` model value is converted to its exact binary rational value; products, sums, and
comparisons are exact. Exact proportional rescaling of the supplied rational costs (and of all prior
weights) therefore cannot change the exact optimal policy, and genuinely unequal near-ties
remain unequal. Independently rounded float inputs do not necessarily preserve exact
proportionality; the contract applies to the rational values actually supplied. `ExpectedCostResult` exposes the exact expected costs, masses, and
probabilities in `*_exact` fields. The ordinary float fields are rounded views; they are `None`
when the exact value is non-representable or when positive support would round to zero. The
greedy heuristic’s entropy calculation uses floating-point logarithms and is explicitly not an
optimality claim; `information_gain` likewise reports a floating-point entropy estimate over
exact support and masses, not an exact-real entropy proof. `information_gain` returns `None` when there is no positive successful mass
and `0.0` for a defined zero gain, including an already-fixed leaf. It deliberately requires
only a prior: it reports raw entropy reduction, not cost-sensitive acquisition. Expected-cost
records distinguish exact rational quantities from rounded float views and expose undefined
model quantities as `None` rather than as measured zeros.

Prior and cost values are retrieved once into operation-local exact snapshots before state
evaluation. Custom priors are bounded by `MAX_CUSTOM_PRIOR_SUPPORT`; concrete factorized and
correlated priors are validated structurally. This prevents custom-model changes during state
evaluation from diverging from the validated values. `model_queries` counts full-assignment
snapshot lookups; `cost_queries` counts the one-time per-leaf cost retrievals.

### Acquisition state and resource bound

A state is a `Constraint` fixing a subset of leaves. For a leaf whose initial admissible set has
width `m_i`, the reachable state choices are "still unqueried" or "fixed to one of its `m_i`
values". Therefore the actual state-space upper bound is
`∏_{i: m_i > 1} (m_i + 1)`, not the design document's abbreviated `∏ |D_i|`. For three free
Boolean leaves this is `3^3 = 27`; the circuit fixture reaches all 27.

A fully fixed state evaluates one assignment. A wider state's outcome is assembled from its
children, so each full assignment is evaluated once rather than once per containing state. One
hard `completions` guard covers the analysis product; `evaluations` charges actual classifier
calls; `states` charges each unique constraint before its outcome is built. `states` in the
result counts completed cached states, while `states_attempted` (and `budget_usage.states`)
includes a charged state whose outcome was interrupted. Evaluation exhaustion returns
`UNKNOWN` with no claimed depth/cost and with undefined probabilities/booleans set to `None`;
completion/state hard failures propagate. `prior_total_mass`/`prior_support_size` describe the examined constraint;
`prior_domain_mass`/`prior_domain_support_size` describe the validated full model.
`prior_callback_queries` counts actual custom-prior callbacks during snapshot construction;
`model_queries` counts subsequent exact snapshot lookups at fixed assignments, so the two need
not match under a constrained acquisition. The caches are operation-local and keyed by the canonical `Constraint`; no prior or
evidence cache is shared between operations. The limits count operations, not wall-clock or
memory bytes. Transition processing is proportional to the number of unresolved leaves per
state; outcome storage is `O(states · (verdicts + failures + assignment width))`, and exact
probability arithmetic uses arbitrary-precision rationals rather than fixed-width floats.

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

## Narrow symbolic proofs (M6)

`proofs.py` proves a threshold statement about an implemented rule over all integers,
while enumerating the rule's finite leaves over their declared finite domains. It is
not a general Python abstract interpreter, not a solver, and not a claim about
philosophical truth. The generic `SymbolicRunner` is a trusted conformance interface:
synthetic runners may exercise it, but a caller-created `Eligibility` is not
independent evidence that an arbitrary Python callable was audited. The built-in
adapter is responsible for binding eligibility to the canonical implemented engine.

### Effective domain and fragment

A proof has an **effective domain**: the full domain (all integers for symbolic
leaves, the declared finite domains for finite leaves) intersected with an optional
assessment and an optional claim constraint. An empty effective domain is
`INCONSISTENT`; it never produces a vacuous proof.

The admitted comparisons are `<`, `<=`, `>`, and `>=` with an exact integer constant
on either side. Strict boundaries normalise exactly: `< c` uses upper bound `c - 1`,
`<= c` uses `c`, `> c` uses lower bound `c + 1`, and `>= c` uses `c`. Arbitrary
precision integers are used throughout; no float is involved. Equality and
disequality are deliberately excluded in M6, as are symbolic-vs-symbolic
comparisons, arithmetic, conversions, truthiness of the symbolic integer,
formatting, hashing, indexing, iteration, collections, and attributes. `SymInt` is
not an `int` subclass. Every excluded operation raises
`UnsupportedSymbolicOperation`; the executor turns an unexpected operation or engine
exception into an honest `UNSUPPORTED` result, never a failure verdict.

Identity and type checks (`is`, `is not`, `type`, `isinstance`, …) cannot be
intercepted by a value type. The engine adapter's manifest and positive source audit
must exclude them; runtime conformance alone is not enough. The manifest is the
positive gate, not an inference from "the executor did not raise".

### Exact regions and finite contexts

`IntegerRegion` has three canonical forms: an inclusive interval, an explicit finite
set, and empty. Intersection stays in this normal form: interval/interval is an
interval, interval/finite filters the finite set, and finite/finite is set
intersection. Sparse assessments such as `{-10**400, 10**400}` therefore do not
enumerate the gap. The path predicate for one leaf is a conjunction of ordering
literals, so per-leaf exact satisfiability is sufficient; the symbolic leaves are
independent in this fragment.

Finite leaves are enumerated by streaming the admissible finite context product.
The product is charged once to the hard `completions` pool before any evaluation;
the executor retains no product table.

### Path partition and replay

The executor runs the real rule. Every unforced comparison truth produces a fork;
the executor explores both branches and prunes a branch whose effective region is
empty. Repeated identical comparisons reuse the forced truth; contradictory
comparisons prune the branch. When exploration completes, the satisfiable terminal
paths partition the effective domain for every finite context. This is the coverage
lemma behind `MATHEMATICAL`.

A non-target path is only reported after its full concrete assignment—each symbolic
leaf's deterministic region witness plus the finite context—is replayed through the
same runner and reproduces the recorded outcome. A target proof also replays one
target witness, so a proof is never vacuous. A replay mismatch produces
`UNSUPPORTED`, not a false proof or false counterexample. A verified counterexample
is preserved if later exploration is interrupted; it is then `CONSERVATIVE` because
coverage is no longer complete.

### Results

`ProofStatus` distinguishes `PROVEN`, `COUNTEREXAMPLE`, `FAILURE`, `INCONSISTENT`,
`UNSUPPORTED`, and `INCOMPLETE`. `observed_verdicts` lists the successful verdicts
seen on satisfiable paths; `possible_verdicts` is available only when `complete` is
true, so an incomplete report never describes its observations as an exhaustive
possible-verdict set. `failure_kinds` keeps failures separate.

`claim_strength` is `MATHEMATICAL` for a complete, replay-verified proof or complete
verified refutation, `CONSERVATIVE` for a replay-verified refutation preserved after
an interruption, and `None` otherwise. A result records the engine revision, the
separate analysis revision, the manifest identity and fragment, the effective
symbolic/finite domain, the constraints, the path/context counts, and the evidence.

`ThresholdProof` rejects contradictory records: a proven result needs a nonempty
effective domain, exactly the target verdict, no failure counts or refutation, a
complete context set, and a target-verdict witness; every witness must cover exactly
the eligible leaves and satisfy the effective domain; a failure result needs an
actual failure witness; complete refutations are `MATHEMATICAL` and preserved
incomplete refutations are `CONSERVATIVE`; complete records cannot carry exhaustion
or unsupported metadata; unsupported/incomplete records cannot be complete and their
`possible_verdicts` is `None`.

The recorded effective domain is checked semantically against
`eligible background ∩ assessment ∩ claim constraint`: symbolic regions are compared
by the integer set they denote (not their spelling), supplied finite values must lie
inside the eligible finite background, and effective finite values are compared as
canonical sets. `finite_contexts` must equal the product of the nonempty effective
finite-domain sizes; an empty effective domain can report no finite-context product,
and a record without an effective domain can carry no exploration evidence. The
check is linear in the retained finite-domain/constraint values plus the leaf count.
It does not rerun the executor, enumerate contexts, materialise a product, freeze new
domains, charge the ledger, or create an interrupted report to make a record pass.
These checks establish structural consistency among program-produced fields. They do
not authenticate caller-created evidence or independently re-prove it; the generic
`SymbolicRunner` remains a trusted conformance interface.

### Budgets and complexity

`forks` counts authorized, charged forks whose two branches were scheduled;
`attempted_forks` counts fork events, including one refused by the cap. A complete
result has `attempted_forks == forks`; an interrupted result can report one more
attempt than charge. `completions` is charged once with the admissible
finite-context product. `evaluations` is charged before every runner call,
including a fork-producing run and every witness replay. `validations` is charged
before examining finite values, before each finite-region narrowing/intersection
scan, and before selecting a deterministic witness from a finite region. The
initial effective-domain intersection is covered by the per-value validation
charges on the eligibility finite domains and supplied finite regions; the proof
does not silently process them uncharged. Exhaustion originating in the proof is
converted to `INCOMPLETE` (or preserves a verified refutation); a ledger already
terminated at entry raises.

`contexts_started` counts finite contexts whose DFS began; `contexts_completed`
counts those whose DFS emptied normally. An interruption inside the first context
therefore reports one started and zero completed contexts. A complete result starts
and completes exactly the admissible finite-context product.

The executor keeps forced state and regions per instance, not in a module global, so
two executors nest and interleave safely. The iterative DFS keeps O(1) per-frame
bookkeeping with undo frames; it does not retain all paths. Sparse finite-region
undo frames do retain prior finite sets, however: live retained finite-region
storage is the sum over leaves of the number of narrowings times the set size, not
one shared set. `finite_region_peak` reports the peak of active and undo-frame
regions. A target candidate is stored as a concrete O(leaves) assignment and path
condition immediately, not as a retained set of narrowed regions; the final target
replay uses that assignment. Constructing a target or refutation assignment is
bounded secondary bookkeeping and is not separately charged; a finite-region
witness selection is charged before the scan, and the replay is an evaluation
charge. The actual time includes rule re-execution from the start of each path
prefix, exact large-integer comparison cost, finite-region scans, witness
materialisation, and the number of distinct verdict/failure records. The
prototype's `O(paths · forks)` expression is a loose upper bound for a path-copying
implementation; this executor uses incremental region state and aggregate-only
retention. The budgets remain operation-count guards, not byte or wall-clock
guarantees.

The fragment, statuses, and replay requirements are also documented in the module
docstring. The initial adapter manifest admits only the Rawlsian and Contractualist
integer-comparison fragments; other engines require a new audit.

## Selected-profile determination (M7)

`profile.py` determines the ordered verdict vector of several selected classifiers
over one **common admissible domain**. The common domain is the product of the
per-leaf values allowed by every selected component; a shared leaf is the same fact
in every component. Each component is examined over its projection of that common
domain, and its projection is derived from the same frozen values rather than a
separate declaration. A leaf missing from the common domain, a domain that does not
cover exactly the union in first-occurrence order, and duplicate engine identities
or classifier objects are rejected. An empty effective common domain is
`INCONSISTENT`.

The result is not a global profile explanation, not an enumeration of every
reachable vector, not optimal shared-premise acquisition, not a consensus score, and
not an aggregation into one moral verdict.

### Statuses and evidence

`ProfileStatus` distinguishes:

- `DETERMINED` — every component scan is exhaustive, has exactly one successful
  verdict, and has no evaluation failure over its projection. The vector is the
  product of the component verdicts, and no union-product enumeration is needed.
- `DETERMINED_CONDITIONAL` — at least one joint-success witness exists and every
  jointly successful completion has the same vector. Component verdict uniqueness
  alone is not enough when failures can make component successes disjoint; the
  witness must be verified.
- `NOT_DETERMINED` — two verified joint-success assignments have different vectors.
  A component with multiple possible verdicts does not establish this by itself.
- `NO_JOINT_SUCCESS` — proved by an exhaustively examined component with no
  successful outcome or by a completed common-domain enumeration. An unsuccessful
  bounded witness search is `UNKNOWN`, never this status.
- `INCONSISTENT` — the effective common domain is empty, or an adapter-supplied
  component analysis is itself inconsistent.
- `UNKNOWN` — an unsupported component, an incomplete component examination, an
  incomplete joint search, or an inconclusive search stopped by a resource cap.

Failures are never verdicts. The canonical evidence is
`successful_witnesses`: one deeply immutable `ProfileVectorWitness` per retained
vector, pairing the ordered verdict vector with the complete common assignment that
realised it. The `successful_vector`, `joint_success_witness`, and
`distinct_successful_vectors` convenience fields are derived from that evidence.
`evidence_source` is typed as component composition, completed common-domain
enumeration, or bounded joint search, so a completed fallback is distinguishable
from an interrupted search. Failure counts remain in the component scans.
`unsupported_components` and `inconsistent_components` are separate maps.

`ProfileReport` validates retained-record consistency: engine order and component
coverage, common-domain and constraint/projection agreement, canonical value
membership, scan totals and witness support, failure/unavailable metadata,
evidence/vector association, and status, exhaustion, completeness, and
claim-strength invariants. This is not authentication or independent re-proving:
it does not re-run classifiers or enumerate the common product, and it is not
charged to a terminated operation ledger. Its cost is proportional to the retained
leaves, values, projections, and witnesses.

### Algorithm

The primary cost is the sum of the component projection products, not the product
of the whole common domain. An exhaustively examined zero-success component stops
the remaining component examinations immediately, because that negative result
cannot be changed by them. After the component scans:

1. A seed search evaluates one complete common assignment for each component
   verdict witness. Each seed is evaluated against **every** component, so a seed
   is evidence of joint success only when all of them return verdicts. Trying each
   component's witness as a seed avoids the one-witness-per-verdict compatibility
   trap: a witness chosen for one component need not share values with another
   component's first witness.
2. A bounded compatible-witness search composes one witness per component and
   rejects shared-leaf conflicts. A compatible composition is a real joint witness;
   an incompatible composition is not proof of absence.
3. If the evidence is still inconclusive, an explicitly bounded enumeration of the
   common effective domain may run, but only when the hard `completions` budget can
   afford its product. The fallback is never the automatic primary path. It stops
   once two distinct vectors establish non-determination, or once one vector is
   decisive because every component has a unique successful verdict. A complete
   enumeration is otherwise needed for a no-joint or one-vector conclusion.

`vectors_complete` is false unless the result establishes that
`distinct_successful_vectors` is the whole distinct-vector set. A determination or
no-joint proof establishes it; a seed or bounded fallback that stopped after two
vectors does not. No step claims that all reachable joint vectors were enumerated.
`CONSERVATIVE` marks exact but intentionally incomplete evidence;
`EXHAUSTIVE_DECLARED_DOMAIN` marks an exact determination over the declared common
domain. The report's note always disclaims global explanation and shared
acquisition.

### Resources and complexity

`completions` is charged once for each component scan product and, if used, once for
the fallback product. Every classifier call in a component scan, seed search, or
fallback charges both `evaluations` and `profile_evaluations` before the call. A
candidate is charged before a seed assignment is constructed or keyed; the
seed/composition search is capped. Component scans have a hard completions guard;
the optional fallback is skipped when its product does not fit the remaining
budget. A soft evaluation stop preserves already verified vectors and returns
`UNKNOWN` unless the component scans already establish a unique-vector conclusion.
A pre-terminated ledger and a hard completion refusal propagate before work.

The common effective values and their canonical keys are computed once and reused.
Seed and composition helpers share a cached key per retained frozen value and use
read-only assignments over trusted domain values; they do not repeatedly deep-freeze
candidates. Candidate bookkeeping is bounded by the number of component verdict
witnesses and retained joint evidence. A witness is deep-frozen once when it enters
the canonical report evidence.

If the initial ledger-aware common-record validation stops at a validation cap, the
UNKNOWN report omits the unvalidated common domain and constraint. Report construction
therefore cannot re-traverse values beyond the exhausted boundary. The report retains
the selected component metadata, exhaustion pool/reason, and a note explaining the
omission. Common-record consistency validation is retained for records that completed
their budgeted validation.

Let `P_k` be the component projection products and `m` the number of selected
classifiers. Component examination is `Σ_k P_k` evaluations, not `Π` of the union
leaves. The seed search is bounded by the number of witnessed component verdicts
times `m`; the compatible-witness search is bounded by their product and the
`candidates` cap; the fallback, when affordable, is `O(Π |D_i| · m)` evaluations.
The result retains one witness per distinct successful verdict per component, one
witness per recorded joint vector, and the component scan records; it does not
materialise the union product except during an affordable fallback. A profile of
eight constant two-leaf components over 16 Boolean leaves has a union product of
65,536 but pays 32 component completions/evaluations and performs no fallback.

### Symbolic boundary

M7's profile composition is a finite-common-domain operation. An engine whose
analysis needs an infinite leaf and has no finite declaration is unsupported, and
the adapter does not substitute a bounded integer sample for its symbolic scope. An
M6 symbolic proof is a separate sufficient-reason path; it is not silently treated
as a finite joint-domain witness. General mixed symbolic/finite joint solving is
not implemented. The adapter documents this boundary, and the profile report says
that its exact claim is only for the declared common domain.

## Budgets

`ResourceBudget` is immutable; `BudgetLedger` is the mutable per-operation account.
Every sub-operation shares the ledger, so caps are cumulative. Charges are made
before the work they pay for.

| Pool | Kind | 0.7 measured default |
| --- | --- | --- |
| `completions` | hard | 4,000,000 |
| `evaluations` | soft | 4,000,000 |
| `validations` | soft | 20,000 |
| `states` | hard | 200,000 |
| `scans` | soft | 40 |
| `candidates` | soft | 40 |
| `reasons` | soft | 10 |
| `forks` | hard | 10 |
| `profile_evaluations` | soft | 100,000 |

These defaults were measured in M8 from the required shared-ledger analysis
workloads, including profile composition. Each cap is twice the maximum cumulative
`BudgetUsage` observed for its pool across those workloads, rounded up to one
significant figure, with a floor of ten for the small pools. The measured maxima, the
formula, and the machine-labelled CPython 3.13.9 and 3.15.2 baselines are recorded in
`research/benchmarks/README.md`. The required workloads complete under the defaults.
The full public analysis over the 0.7 eight-engine profile with minimax acquisition
is diagnostic: it may honestly preflight-skip or hard-stop, and is not a completion
promise. The benchmark record predates the twenty-eight-engine profile, and these
defaults are unchanged in 0.8.

A hard cap raises `BudgetExhausted`; a soft cap raises the same exception with
`hard=False`, and the caller returns an honest partial result. A cap of N permits
exactly N units; the next charge raises. No work occurs after exhaustion. These are
operation counts, not wall-clock or memory-byte guarantees.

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
  search; M7 implements this requirement.
- Symbolic sufficiency requires at least one satisfiable path; M6 implements this
  requirement, and an empty effective domain is `INCONSISTENT`.
- An exact assessment of an otherwise infinite-domain premise is a singleton and
  does not require a separate finite-domain declaration.
- Streaming domain construction — a budgeted iterator that never materializes the
  full declared domain — is M2 work. M1 `build` materializes the declared values
  but stops its traversal at the validation boundary.
