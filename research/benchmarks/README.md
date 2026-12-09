# Benchmark baselines

`scripts/benchmark.py` measures the current engine with the Python standard library only. It is a
development tool, not a CI gate. The committed baselines record the machine, interpreter, package
version, repository revision, workloads, repetition count, and measurement method.

## Run it

From a checkout:

```sh
python3 -m scripts.benchmark
python3 -m scripts.benchmark --repeats 7 --json research/benchmarks/YYYY-MM-DD-pythonNNN.json
python3 -m scripts.benchmark --compare research/benchmarks/2026-12-07-python313-contract-core.json
```

Use `./venv/bin/python` if that is the project virtual environment.

## What it measures

- **Timings:** the median per-operation wall-clock time over the stated number of repetitions, with
  the minimum, maximum, and standard deviation. It is not a "best of" number.
- **Memory:** three distinct values per workload:
  - **net retained traced bytes:** `tracemalloc` current after minus before;
  - **peak traced bytes:** the `tracemalloc` peak;
  - **net allocated blocks:** `sys.getallocatedblocks` after minus before.

The standard library does not expose total allocation volume directly. The harness does not call a
net snapshot difference "total allocations."

- **Runner lifecycle:** cold default and selected runner construction, selection on an existing
  runner, warm repeated evaluation, selected single- and three-engine profiles, and status-aware
  `run_case` over complete and partial assessed cases.
- **Consistency log:** the reused-runner workload reports the log length after measurement. From
  milestone 3 the log is replaced at the start of every run, so the detail is constant rather than
  growing.
- **Synthetic conversion:** the one- and eight-conversion experiments construct 18 local
  `SyntheticAssessment` objects. They are labeled synthetic and are not part of the engine. They
  measure the planned assessment representation, not a production code path.
- **JSON:** serialization (`dumps`), deserialization (`loads`), the dataclass conversion from a
  loaded dictionary, and the full round trip are separate workloads.
- **Contracts and assessments (0.6 milestone 1):** contract composition for the full profile and a
  shared-premise pair; complete-case conversion; partial assessment construction with exact,
  constrained, inapplicable, and collection-valued premises; document serialization, loading, and
  validation; and assessment-schema generation. These are measurements of the real implementation,
  not synthetic placeholders.
- **Typed premise views (0.6 milestone 2):** for every engine, separate workloads for projecting the
  typed view from a complete `MoralContext` and for running the decision rule against an already
  prepared view. The existing `engine:` workloads now measure the complete-context compatibility
  path, which is projection plus decision rule.
- **Profile documents and readiness (0.6 milestone 4):** construction of the complete and partial
  profile-result documents, and `validate_assessment_for` for one and three selected engines.
- **CLI rendering (0.6 milestone 5):** engine-list JSON, requirements JSON, and profile-result text
  and Markdown rendering. The final parameter is built once outside the timing loop.
- **Selected adapters and audit (0.6 milestone 6):** complete and selected comparison, 41-point
  sweep, and 14-case batch; plus version-1 default-profile and version-2 selected-profile audit
  replay. From the performance review onward, complete and selected adapters reuse one canonical
  runner within a document while each evaluation still creates a fresh context snapshot.
- **Performance review (0.6 pre-release):** complete and selected profile execution plans, cold and
  warm runner construction, full and partial assessed cases, context mutation, selected adapters,
  audit replay, and a 500-definition create/discard cache-lifetime workload.
- **Sufficiency and measured budgets (0.7):** preset-domain scans, relevance, greedy reasons,
  permissive sets, minimax and explicit-model expected cost, selected profiles, symbolic
  thresholds, document serialization, cold import, the correlated-prior memory gate, and
  end-to-end shared-ledger analyses. The `budgets` section records each workload's deterministic
  cumulative `BudgetUsage` and completion count. These are measurements, not CI gates.

The 0.6 baseline named the architectural workload it could not measure yet. The 0.7 schema-2
baseline measures those document workloads and removes the former `future_workloads`
placeholder entirely.

## Representative cases

The timing set includes `trolley_switch`, `trolley_fat_man`, `tell_a_lie`, `charitable_donation`,
`library_shift`, `mass_surveillance`, `pork_modern`, and `cook_warned`, plus all 14 public cases
through `build_batch_document`. A single case is not a representative workload.

## Milestone 1 observations

The milestone 1 baselines add the real contract and assessment workloads. On the recorded machine:

| Workload | CPython 3.13.9 | CPython 3.15.2 |
| --- | ---: | ---: |
| Compose all eight built-in contracts | 53.7 µs | 52.3 µs |
| Compose the Utilitarian + Aristotelian shared pair | 14.3 µs | 14.0 µs |
| Convert a complete `MoralContext` to `AssessedCase` | 24.0 µs | 23.0 µs |
| Convert a collection-heavy complete case | 27.3 µs | 26.4 µs |
| Build a partial case from entries | 25.5 µs | 24.6 µs |
| Serialize an assessment document | 1.8 µs | 1.8 µs |
| Load and validate an assessment document | 35.1 µs | 33.9 µs |
| Validate a partial assessment document | 36.0 µs | 33.8 µs |
| Validate a complete assessment document | 74.5 µs | 70.1 µs |
| Build the assessment schema | 35.7 µs | 36.9 µs |

Memory for the milestone 1 workloads (net retained / peak traced bytes):

- complete-case conversion: 5.4 KB / 6.1 KB on 3.13; 5.6 KB / 6.3 KB on 3.15;
- partial-case construction: 5.5 KB / 6.9 KB on 3.13; 5.9 KB / 7.3 KB on 3.15;
- complete-document validation: 1.8 KB / 4.9 KB on 3.13; 2.0 KB / 5.1 KB on 3.15.

The loader validates each entry once, and the internal schema is cached; the public schema builder
returns a fresh document. Complete-document validation is about twice the v1 `validate_case` cost
because it checks the richer domain and constraint rules. It is not in the engine's evaluation hot
path in this milestone: the eight engines still evaluate `MoralContext`. The contract/assessment code
is a foundation for the selected-profile runner, not a replacement for the current path yet. A later
runner can use a lightweight complete-case source instead of a full `from_context` conversion.

## Milestone 2 observations

Milestone 2 moves each decision rule onto a typed, engine-specific premise view. The inherited
`evaluate(action, context)` projects the bound leaves and calls the same rule, so the compatibility
path now includes view construction. On the recorded machine:

| Workload | CPython 3.13.9 | CPython 3.15.2 |
| --- | ---: | ---: |
| Full default profile, `trolley_switch` | 22.2 µs | 19.3 µs |
| Full default profile, `charitable_donation` | 20.7 µs | 18.2 µs |
| Project a Rawlsian view (1 integer) | 0.32 µs | 0.29 µs |
| Run the Rawlsian rule on a prepared view | 0.05 µs | 0.04 µs |
| Project a Rossian view (7 leaves, collection copy) | 1.95 µs | 1.83 µs |
| Run the Rossian rule on a prepared view | 2.23 µs | 2.37 µs |
| Project an Ethics-of-Care view (5 leaves) | 1.42 µs | 1.31 µs |
| Run the Ethics-of-Care rule on a prepared view | 2.22 µs | 2.13 µs |

The complete-context compatibility path is about 2.2–2.8× the milestone 1 profile time (9.6 µs on
3.13 and 8.7 µs on 3.15 for `trolley_switch`). The cost is the per-engine typed projection: the
rules themselves still execute in nanoseconds to a few microseconds. `run_engines` calls
`evaluate` for each of the eight engines in this milestone, so shared leaves are validated and
collection-valued leaves are copied once per engine that reads them.

The milestone 3 runner should not assume that a single `AssessedCase.from_context` conversion fixes
this. That conversion alone measures about 24 µs, already above the complete profile it would
replace. One conversion rather than eight is necessary if conversion is used, but it is not
sufficient to establish a performance improvement. Milestone 3 should investigate a lightweight
complete-case source, per-evaluation reuse of validated and frozen shared premises, and cached
profile composition.

Memory for one full default run improved with the positional view construction and slots-based
views: 3.1 KB net retained / 4.2 KB peak traced on 3.13 and 3.4 KB / 4.6 KB on 3.15.

## Milestone 3 observations

Milestone 3 adds the registry, `select`, the status-aware `run_case` core, and the complete-case
adapter over a lightweight validated source. On the recorded machine:

| Workload | CPython 3.13.9 | CPython 3.15.2 |
| --- | ---: | ---: |
| Cold default runner construction | 53.3 µs | 53.2 µs |
| Cold selected runner construction | 56.9 µs | 57.6 µs |
| `select` on an existing runner | 3.1 µs | 3.4 µs |
| Warm default profile, `trolley_switch` | 41.7 µs | 39.1 µs |
| Warm default profile, `charitable_donation` | 40.1 µs | 37.4 µs |
| Warm default profile, `tell_a_lie` | 43.9 µs | 40.2 µs |
| Selected Rawlsian profile | 5.7 µs | 5.1 µs |
| Selected three-engine profile, `tell_a_lie` | 11.2 µs | 10.5 µs |
| `run_case` with a complete assessed case | 35.9 µs | 33.4 µs |
| `run_case` with a partial assessed case | 29.8 µs | 28.0 µs |

Memory for a warm default run: 3.9 KB net retained / 5.8 KB peak traced on 3.13 and 4.3 KB / 6.2 KB
on 3.15.

The warm complete-case profile is about 1.9× the milestone 2 profile time and about 4.3× the
pre-milestone baseline. The design's 2× full-profile budget (about 19 µs) is **not met**. The
measured causes are:

- the validated, frozen per-run snapshot replaces milestone 2's per-engine projections and costs
  about 11–13 µs for the 18 unique leaves, including collection copies;
- status-aware `EngineDecision`, verdict-contract enforcement, and scope records add bookkeeping to
  every selected engine;
- the scoped consistency pass and the legacy `EngineResult` conversion remain in the complete-case
  path.

Composition of the eight contracts (about 53 µs) is inside the design's 100 µs first-call target,
and selecting a single engine or a three-engine profile is substantially cheaper than evaluating
all eight. One full `AssessedCase` conversion would cost about 24 µs before any rule runs, so it is
not a remedy by itself. Milestone 3 does not claim the budget is met. The remaining headroom is in
the per-run snapshot and the per-engine view construction; further work should measure whether a
direct complete-context projection can replace the snapshot without losing the validation and
mutation-isolation guarantees.

## Milestone 4 observations

Milestone 4 adds the profile-result document and selected-profile readiness validation. The engine
evaluation paths are unchanged. On the recorded machine:

| Workload | CPython 3.13.9 | CPython 3.15.2 |
| --- | ---: | ---: |
| Build a complete profile-result document | 54.6 µs | 56.1 µs |
| Build a partial profile-result document | 24.9 µs | 25.6 µs |
| `validate_assessment_for`, one engine | 44.8 µs | 41.4 µs |
| `validate_assessment_for`, three engines | 66.7 µs | 63.9 µs |
| Warm default profile, `trolley_switch` | 39.0 µs | 37.7 µs |
| `run_case`, complete assessed case | 36.9 µs | 33.5 µs |
| `run_case`, partial assessed case | 31.8 µs | 29.4 µs |

Profile-document memory: the complete document retains 36.1 KB net / 36.6 KB peak on 3.13 (35.7 /
36.4 on 3.15); the partial document retains 20.6 KB net / 20.9 KB peak on 3.13 (20.7 / 21.2 on
3.15). The complete document embeds the full assessment, actual premise definitions, readiness,
profile, premise interpretations, consistency-check definitions, reproduction requirements, and
verdict entries.

The document builder reuses `engine_revision()`, which is cached for the process, and the definition
machine and compatibility signatures are cached per immutable definition. Building a document does
not re-run an evaluation. `validate_assessment_for` performs the same document validation as
`validate_assessment_document` and then derives readiness, so its cost tracks the number of selected
engines and entries rather than the number of unselected engines.

The milestone 3 full-profile regression remains: the warm default profile is about 39.0 / 37.7 µs,
and the 2× budget is still not met. The dedicated performance review remains the release gate.

## Milestone 5 observations

Milestone 5 adds CLI discovery and selected/partial execution. It does not change the evaluation
core. On the recorded machine:

| Workload | CPython 3.13.9 | CPython 3.15.2 |
| --- | ---: | ---: |
| Render the engine-list JSON | 25.5 µs | 22.7 µs |
| Render a selected-profile requirements JSON | 42.5 µs | 36.4 µs |
| Render a partial profile result as text | 2.1 µs | 2.0 µs |
| Render a partial profile result as Markdown | 37.7 µs | 38.7 µs |
| Build a complete profile-result document | 54.7 µs | 56.2 µs |
| Warm default profile, `trolley_switch` | 39.9 µs | 36.7 µs |

The requirements rendering includes `ProfileContract.to_dict()` and consistency metadata; it does
not re-compose a profile for each render when the caller passes the cached profile. Text rendering
does not build the structured profile document, so it measures only the text presentation
(2.1 / 2.0 µs); the Markdown renderer builds the document because it embeds the effective assessment
and identities. The CLI itself is a thin consumer of these functions. The milestone 3 full-profile
regression and the milestone 5 2× budget status are unchanged; the dedicated performance review
remains the gate.

## Milestone 6 observations

Milestone 6 adds selected-profile adapter paths and the version-2 audit contract. On the recorded
machine:

| Workload | CPython 3.13.9 | CPython 3.15.2 |
| --- | ---: | ---: |
| Compare, complete eight-engine path | 206.7 µs | 214.3 µs |
| Compare, selected two engines | 150.4 µs | 162.3 µs |
| Sweep, 41 points, complete eight-engine path | 6112.8 µs | 6027.5 µs |
| Sweep, 41 points, selected Utilitarian | 3746.5 µs | 3563.6 µs |
| Batch, 14 public cases, complete path | 1415.4 µs | 1406.5 µs |
| Batch, 14 public cases, selected two engines | 1222.4 µs | 1232.0 µs |
| Replay a version-1 audit record | 153.0 µs | 155.4 µs |
| Replay a version-2 selected audit record | 125.6 µs | 126.9 µs |
| Warm default profile, `trolley_switch` | 38.7 µs | 37.4 µs |

At the milestone 6 checkpoint, the complete comparison constructed a fresh default runner for each
side; the performance review later reused one runner within each adapter document. The selected
comparison already composed one runner and evaluated both sides under it. The selected sweep and
batch likewise compose the profile once; the sweep's remaining cost is dominated by building and
evaluating 41 assessed cases. The version-2 audit replay is faster than the version-1 replay because
it selects two engines rather than all eight. Replay now validates the recorded premises with the
strict case validator before conversion; this raises replay cost by roughly 45 µs on the recorded
machine, but prevents permissive context defaults from accepting malformed historical premises.

These are the adapter-level measurements at the milestone 6 checkpoint, not the final review
results. The dedicated performance review that followed is recorded below; it met the 2× objective
and removed the unbounded definition-signature caches. The milestone 6 values are preserved as
historical evidence of the regression the review addressed.

## 0.6 performance review

The required pre-release review is recorded in
[`2026-12-07-performance-review.md`](2026-12-07-performance-review.md). On the recorded machine, the
primary full-profile workload fell from 38.74 / 37.43 µs to 16.70 / 15.89 µs (CPython 3.13.9 /
3.15.2), meeting the approved 2× objective of 18.7 / 17.44 µs. The representative `tell_a_lie` case
fell to 17.51 / 16.81 µs. Cold runner construction fell from 41.39 / 43.72 µs to 2.02 / 2.24 µs.
Selected single-engine execution fell from 5.62 / 5.09 µs to 0.89 / 0.76 µs. The final values were
remeasured from a clean worktree after the review corrections; the differential coverage compares
verdicts, consistency messages, and consistency scope on every bundled case and all 255 canonical
subsets.

The review added precomputed complete-context and assessed-case plans, lazy plan construction,
immutable default-profile sharing, adapter runner reuse, internal validation-schema caching, and
per-instance definition metadata. The former unbounded definition-signature caches were removed;
the 500-definition create/discard workload retains about 0.6–0.9 KB and the objects are collectible.

Historical baselines remain unchanged. The review baselines are:

| File | Interpreter | Environment |
| --- | --- | --- |
| `2026-12-07-python313-performance-review.json` | CPython 3.13.9 | macOS arm64, 10 CPUs; clean commit `7288579` |
| `2026-12-07-python315-performance-review.json` | CPython 3.15.2 | macOS arm64, 10 CPUs; clean commit `7288579` |

## 0.7 sufficiency workloads and measured budget defaults

Schema `"2"` replaces the `future_workloads` placeholder with real 0.7 workloads. In addition to
the 0.6 timings, the harness measures:

- preset-domain scans for Rawlsian, Contractualist, Utilitarian, Rossian, and Care;
- Rossian and Care relevance; greedy Rawlsian, Contractualist, and Care reasons;
- Rawlsian-trust and Kantian-self-collapse permissive sets;
- Kantian and Utilitarian minimax, and Utilitarian expected cost with an explicit
  `UniformPrior` and `UnitCostModel`;
- two-engine and all-eight selected profiles; Rawlsian and Contractualist symbolic thresholds;
- all-eight and symbolic-profile sufficiency document serialization; a cold-import subprocess;
- correlated-prior construction plus exact snapshot at the 4096-entry cap versus the factorized
  counterpart; and
- shared-ledger analysis calls: selected Rawlsian+Contractualist, the heaviest single engine (the
  Rossian preset, 729,600 declared completions), all-eight construction+scans+relevance without
  the public acquisition step, and the full public all-eight analysis with minimax as a
  diagnostic. The public `analyze_sufficiency` call always includes acquisition, so the required
  scan+relevance workload invokes the same profile construction, scan, and relevance operations
  directly; the separate profile workload supplies the profile-composition bound.

The `budgets` section records each workload's deterministic cumulative `BudgetUsage` and
completion count from one fresh default-budget ledger. It repeats each required operation once;
it asserts no duration, memory, allocation, or ratio. The existing timing names are unchanged, so
`--compare` still matches a schema-1 baseline by name.

### Measured maxima and frozen defaults

The required shared-ledger workloads are the selected Rawlsian+Contractualist call (with reasons
and permissive sets), the heaviest single engine (the Rossian preset), the all-eight
construction+scans+relevance call without the public acquisition step, and the all-eight profile
determination workload. The full all-eight public analysis with minimax is diagnostic: its
acquisitions may preflight-skip or hard-stop, and it is not a completion promise. The required
all-eight scan/relevance call uses 1,921,428 completions and 1,767,918 evaluations; the all-eight
profile workload uses 1,983,531 and 1,830,037 and supplies those two table maxima. The
deterministic maxima across the required workloads were:

| Pool | Maximum cumulative usage | Twice | Frozen default |
| --- | ---: | ---: | ---: |
| `completions` | 1,983,531 | 3,967,062 | 4,000,000 |
| `evaluations` | 1,830,037 | 3,660,074 | 4,000,000 |
| `validations` | 9,235 | 18,470 | 20,000 |
| `states` | 57,513 | 115,026 | 200,000 |
| `scans` | 19 | 38 | 40 |
| `candidates` | 19 | 38 | 40 |
| `reasons` | 2 | 4 | 10 |
| `forks` | 1 | 2 | 10 |
| `profile_evaluations` | 45,021 | 90,042 | 100,000 |

The formula is twice the maximum cumulative usage, rounded up to one significant figure, with a
floor of ten for the small pools. The separately required symbolic workload uses 2 forks, and the
permissive and reason workloads use at most 7 scans and 6 candidates, so the floored caps cover
them. All required workloads completed with `terminated = false`. The all-eight diagnostic
completed by preflight-skipping acquisitions whose state bound exceeded the remaining `states`
cap. The frozen defaults are the `ResourceBudget` field defaults and are pinned by
`tests/computation/test_budget.py`.

### Correlated-prior gate

The gate constructs a correlated prior over 12 Boolean leaves (4096 completions, the largest leaf
count for a binary product at the cap), takes the same operation-local exact snapshot that
expected-cost acquisition uses, and compares it with the factorized prior over the same domain.
The approved ceilings are 4 MiB peak traced memory and 2 MiB net retained memory in excess of the
factorized prior.

| Interpreter | Correlated net / peak bytes | Factorized net / peak bytes | Incremental net | Peak gate | Incremental gate |
| --- | ---: | ---: | ---: | --- | --- |
| CPython 3.13.9 | 12,623,208 / 12,828,640 | 12,736 / 14,218 | 12,610,472 | exceeded | exceeded |
| CPython 3.15.2 | 14,262,144 / 14,467,456 | 13,360 / 14,530 | 14,248,784 | exceeded | exceeded |

Both committed interpreters exceed both ceilings by a wide margin. **Decision: correlated priors
are deferred to 0.8.** `MAX_CORRELATED_SUPPORT = 4096` is unchanged. The class remains internal
computation code for its tests and this retained evidence, but it is not part of the 0.7 public
root API and the CLI rejects a correlated prior document. The factorized prior is the supported
compact model. The evidence is retained in the two schema-2 baselines below.

## Baseline files

| File | Interpreter | Environment |
| --- | --- | --- |
| `2026-12-07-python313.json` | CPython 3.13.9 | macOS arm64, 10 CPUs; prerequisite baseline |
| `2026-12-07-python315.json` | CPython 3.15.2 | macOS arm64, 10 CPUs; prerequisite baseline |
| `2026-12-07-python313-contract-core.json` | CPython 3.13.9 | macOS arm64, 10 CPUs; milestone 1 baseline |
| `2026-12-07-python315-contract-core.json` | CPython 3.15.2 | macOS arm64, 10 CPUs; milestone 1 baseline |
| `2026-12-07-python313-typed-premise-views.json` | CPython 3.13.9 | macOS arm64, 10 CPUs; milestone 2 baseline |
| `2026-12-07-python315-typed-premise-views.json` | CPython 3.15.2 | macOS arm64, 10 CPUs; milestone 2 baseline |
| `2026-12-07-python313-selection-core.json` | CPython 3.13.9 | macOS arm64, 10 CPUs; milestone 3 baseline |
| `2026-12-07-python315-selection-core.json` | CPython 3.15.2 | macOS arm64, 10 CPUs; milestone 3 baseline |
| `2026-12-07-python313-partial-documents.json` | CPython 3.13.9 | macOS arm64, 10 CPUs; milestone 4 baseline |
| `2026-12-07-python315-partial-documents.json` | CPython 3.15.2 | macOS arm64, 10 CPUs; milestone 4 baseline |
| `2026-12-07-python313-cli-discovery.json` | CPython 3.13.9 | macOS arm64, 10 CPUs; milestone 5 baseline |
| `2026-12-07-python315-cli-discovery.json` | CPython 3.15.2 | macOS arm64, 10 CPUs; milestone 5 baseline |
| `2026-12-07-python313-adapter-audit.json` | CPython 3.13.9 | macOS arm64, 10 CPUs; milestone 6 baseline |
| `2026-12-07-python315-adapter-audit.json` | CPython 3.15.2 | macOS arm64, 10 CPUs; milestone 6 baseline |
| `2026-12-07-python313-performance-review.json` | CPython 3.13.9 | macOS arm64, 10 CPUs; clean commit `7288579`; performance review |
| `2026-12-07-python315-performance-review.json` | CPython 3.15.2 | macOS arm64, 10 CPUs; clean commit `7288579`; performance review |
| `2026-12-09-python313-sufficiency-budgets.json` | CPython 3.13.9 | macOS arm64, 10 CPUs; clean commit `3dfb8ff`; schema 2 sufficiency and budget baseline |
| `2026-12-09-python315-sufficiency-budgets.json` | CPython 3.15.2 | macOS arm64, 10 CPUs; clean commit `3dfb8ff`; schema 2 sufficiency and budget baseline |

The two 2026-12-09 baselines were collected with both interpreter processes sharing the machine,
so their timing medians are indicative rather than isolated; the deterministic budget counts are
identical on both interpreters. Timings are machine-specific. Compare a later run with a baseline
recorded on the same machine and interpreter; do not treat a cross-machine difference as a
regression without checking the recorded environment.
