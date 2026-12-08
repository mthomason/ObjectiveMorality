# 0.6 dedicated performance review

Date: 2026-12-07  
Measured commit: `72885792b8817b7cf03be611ec3613b02685a230`  
Machine-readable baselines:

- `2026-12-07-python313-performance-review.json`
- `2026-12-07-python315-performance-review.json`

The benchmark document records the interpreter, hardware, repetition count, measurement method,
source revision, and whether the worktree was dirty. These baselines were produced from a clean
worktree at the measured commit; `repository_dirty` is false.

## Method

The existing `scripts/benchmark.py` harness was used without changing its timing or memory
definitions. Each value is the median per-operation wall-clock time over 11 independent repetitions;
memory reports net retained traced bytes, peak traced bytes, and net allocated blocks as distinct
measurements. Timing, `tracemalloc`, and allocation tracing were not run in the same measurement pass.

Before values come from the reviewed milestone 6 baselines
(`2026-12-07-python313-adapter-audit.json` and `-python315-adapter-audit.json`). The original
pre-migration complete-profile baseline is `9.3475 µs` on CPython 3.13.9 and `8.72167 µs` on CPython
3.15.2, from `2026-12-07-python313.json` / `2026-12-07-python315.json`. The approved 2× objective is
therefore `18.7 µs` and `17.44 µs`.

The environment was macOS 26.7.3 on arm64 with 10 CPUs, CPython 3.13.9 and CPython 3.15.2. Package
version remained 0.5.0 because this engagement does not bump the version.

The after values were remeasured from a clean worktree at `7288579` after the final review
corrections. The cold row measures runner construction alone; the fresh-runner row includes the
first evaluation and lazy plan preparation; the warm rows measure repeated evaluation on an
existing runner. The remeasurement changed individual timings slightly but did not move the 2×
conclusion.

## Results

### Complete profile

| Workload | 3.13 before | 3.13 after | 3.15 before | 3.15 after |
| --- | ---: | ---: | ---: | ---: |
| Warm full profile, `trolley_switch` | 38.74 µs | **16.70 µs** | 37.43 µs | **15.89 µs** |
| Warm full profile, `tell_a_lie` | 39.85 µs | **17.51 µs** | 38.66 µs | **16.81 µs** |
| Cold runner construction | 41.39 µs | **2.02 µs** | 43.72 µs | **2.24 µs** |
| Fresh runner plus one full run, including lazy plan preparation | 90.12 µs | **32.10 µs** | 86.92 µs | **29.35 µs** |

The 2× objective is met on both representative complete-profile cases on both interpreters:
`16.70 / 15.89 µs` for `trolley_switch` and `17.51 / 16.81 µs` for `tell_a_lie`.

### Selected profiles and assessed cases

| Workload | 3.13 before | 3.13 after | 3.15 before | 3.15 after |
| --- | ---: | ---: | ---: | ---: |
| Selected single Rawlsian | 5.62 µs | **0.89 µs** | 5.09 µs | **0.76 µs** |
| Selected three-engine profile, `tell_a_lie` | 11.51 µs | **2.50 µs** | 10.95 µs | **2.38 µs** |
| `run_case`, complete assessed case | 36.71 µs | **16.28 µs** | 33.89 µs | **15.50 µs** |
| `run_case`, partial assessed case | 31.07 µs | **13.66 µs** | 29.61 µs | **13.23 µs** |

### Research adapters and replay

| Workload | 3.13 before | 3.13 after | 3.15 before | 3.15 after |
| --- | ---: | ---: | ---: | ---: |
| Complete comparison | 206.67 µs | **78.96 µs** | 214.29 µs | **80.79 µs** |
| Selected two-engine comparison | 150.38 µs | **117.21 µs** | 162.25 µs | **106.42 µs** |
| Complete 41-point sweep | 6112.83 µs | **2421.71 µs** | 6027.50 µs | **2237.33 µs** |
| Selected 41-point sweep | 3746.50 µs | **2756.62 µs** | 3563.58 µs | **2530.00 µs** |
| Complete 14-case batch | 1415.38 µs | **378.58 µs** | 1406.50 µs | **383.17 µs** |
| Selected 14-case batch | 1222.38 µs | **972.29 µs** | 1232.04 µs | **1000.67 µs** |
| Version-1 audit replay | 152.96 µs | **68.88 µs** | 155.42 µs | **67.62 µs** |
| Selected version-2 audit replay | 125.58 µs | **52.12 µs** | 126.92 µs | **55.46 µs** |

Replay keeps the strict historical premise validation and exact `MoralContext` round trip. The
speedup comes from cached schema construction, execution plans, and cached verdict fields, not from
weakening replay.

### Memory and cache lifetime

| Workload | 3.13 before | 3.13 after | 3.15 before | 3.15 after |
| --- | ---: | ---: | ---: | ---: |
| Fresh runner + full run, net retained / peak | 13225 / 19168 B | **4328 / 8125 B** | 13945 / 19880 B | **4784 / 8644 B** |
| Reused runner, one full run, net / peak | 3633 / 5601 B | **3024 / 3813 B** | 4001 / 5921 B | **3416 / 4204 B** |
| `run_case`, complete, net / peak | 3120 / 3632 B | **2896 / 3216 B** | 3456 / 3888 B | **3104 / 3344 B** |
| Cold runner, net / peak | 15280 / 19168 B | **1664 / 2872 B** | 16048 / 19880 B | **1752 / 2832 B** |

The custom-definition lifetime workload creates and discards 500 distinct `PremiseDefinition`
objects, computes both signatures, and retains nothing (net retained 624 B on 3.13 and 860 B on
3.15; peak about 3 KB). The former unbounded process-wide `lru_cache` entries held each definition
strongly. Signatures are now immutable per-instance fields, and `tests/test_execution_plan.py`
verifies that definitions, contracts, engines, verdict types, and profiles are collectible after
use. The caches keyed by selected engine identities and view indexes are bounded, and only the
finite canonical verdict classes are retained by the result-field cache.

## Where the regression came from

The milestone 6 profile measured about 39 µs. Profiling separated the cost:

- `build_premise_view` and `CompleteContextCase.premise_values` dominated at about 15.8 µs per full
  run. Each of eight engines repeated binding loops, readiness construction, and cache-key lookups
  even though the complete context supplied every built-in premise.
- Runner construction composed the full contract profile every time, about 41 µs per cold runner.
- The complete path constructed status-aware decisions, then converted them to the version-1
  `EngineResult` shape. The result shape cannot contain an undetermined decision.
- Consistency checks recomputed engine selection, premise compatibility, and exactness for every
  run even when the complete profile made those facts static.
- Adapters constructed a fresh canonical runner per comparison side, sweep point, or batch case.
- `validate_case` rebuilt the JSON Schema on every call, which dominated sweep setup.
- Definition signatures used unbounded `lru_cache` entries keyed by definition instances.

## Changes adopted

1. **Precomputed complete-context plan.** A canonical selected profile builds readers, unique
   premise keys, itemgetter-based view argument indexes, engine steps, and static consistency scope
   once. Each run still reads and freezes the current context, so changed scalar and collection
   values are observed and validated.
2. **Prepared assessed-case plan.** Exact values are cached on the immutable `AssessedCase`; each
   engine's view is built by index when its binding keys are exact. Partial cases fall back to a
   dynamic readiness path and the generic consistency checker.
3. **Direct complete result construction.** The canonical complete path returns version-1 result
   dictionaries from the same rules without constructing `EngineDecision` objects. The status-aware
   core remains authoritative for assessed cases and custom contracts.
4. **Lazy plan construction and immutable default profile.** Runner construction shares the
   immutable default profile and builds plans on first use.
5. **Adapter runner reuse.** Comparison, sweep, and batch reuse one canonical runner within a
   document. Each evaluation still creates its own context snapshot.
6. **Per-instance definition metadata.** Compatibility and machine signatures are computed once in
   `PremiseDefinition.__post_init__`; no process-wide definition cache remains.
7. **Cached schema and verdict fields.** `validate_case` reuses an internal read-only schema while
   the public builder remains fresh; `to_result` caches immutable label, quality, and core fields per
   enum member.
8. **Focused scalar readers.** Immutable scalar context fields use inline type checks; collection
   fields still freeze and copy. The general constrained-definition path remains available.

## Alternatives rejected

- **Generated Python projection functions (`exec`).** Not adopted. The measured remaining reader
  cost is small, and generated code would make inspection and debugging worse for marginal gain.
- **Sharing execution plans across runners.** Rejected because plans hold engine instances and must
  respect per-runner registration and state.
- **Skipping collection freezing or scalar validation.** Rejected; it would weaken mutation
  isolation and invalid-input behavior.
- **Removing strict replay premise validation.** Rejected; it corrects a reproducibility weakness.
- **Caching verdicts across runs.** Rejected because caller-owned contexts can change between
  evaluations.
- **Specialized second evaluator or duplicated rules.** Rejected. The plan executes the same
  `evaluate_case` methods; the generic core remains the single status-aware mechanism.
- **Rewriting philosophical rules for speed.** Rejected. The rules stay simple and readable.

## Correctness evidence

- Full suite: 593 tests pass.
- The complete plan is differentially checked against the generic core on every bundled case for
  every nonempty canonical engine subset (`2^8 - 1 = 255`), comparing verdicts, consistency
  messages, and consistency scope.
- Existing differential tests against the pinned pre-migration rules continue to pass.
- Mutation, valid scalar subclass, invalid scalar, boolean rejection for an integer premise,
  invalid collection, selection-change, registration-change, cache-bound, consistency-log-on-failure,
  validate-before-execute, and custom engine/verdict/definition/profile collectibility tests are in
  `tests/test_execution_plan.py`.
- All versioned documents, strict/semantic audit replay, historical v0.5.0 replay, generated docs,
  and executable examples pass.
- No philosophical rule, verdict, document version, authorization policy, or public validation rule
  changed.

## Remaining limitations

- Plans are used only for canonical contracts with built-in definitions and typed views. Custom
  contracts use the generic path; correctness is preserved but the optimization does not apply.
- The complete plan stores reusable value-only consistency views per runner. The runner already has
  non-thread-safe mutable consistency logging; concurrent use of one runner was not supported and is
  not introduced as a new guarantee.
- Selected sweeps and batches remain more expensive than their complete counterparts because they
  create an `AssessedCase` and profile-result document per point/case. Complete comparison, sweep,
  batch, and audit replay received the larger adapter gains.
- Profile-result document construction (about 54 µs) was not the full-profile execution bottleneck
  and was not retuned in this engagement.
- The primary 2× objective is met. On CPython 3.13, `tell_a_lie` is `17.51 µs` against `18.7 µs`; on
  CPython 3.15 it is `16.81 µs` against `17.44 µs`. No benchmark workload or baseline definition was
  changed to obtain this result.
