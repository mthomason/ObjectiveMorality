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

- **Consistency log:** a reused runner with its log cleared and a reused runner whose log
  accumulates are separate workloads, and the output reports the log length after each.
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

The baseline also names the architectural workloads it cannot measure yet: native assessed-case
evaluation and selected or partial profile execution. They are added as those milestones land.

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

## Baseline files

| File | Interpreter | Environment |
| --- | --- | --- |
| `2026-12-07-python313.json` | CPython 3.13.9 | macOS arm64, 10 CPUs; prerequisite baseline |
| `2026-12-07-python315.json` | CPython 3.15.2 | macOS arm64, 10 CPUs; prerequisite baseline |
| `2026-12-07-python313-contract-core.json` | CPython 3.13.9 | macOS arm64, 10 CPUs; milestone 1 baseline |
| `2026-12-07-python315-contract-core.json` | CPython 3.15.2 | macOS arm64, 10 CPUs; milestone 1 baseline |
| `2026-12-07-python313-typed-premise-views.json` | CPython 3.13.9 | macOS arm64, 10 CPUs; milestone 2 baseline |
| `2026-12-07-python315-typed-premise-views.json` | CPython 3.15.2 | macOS arm64, 10 CPUs; milestone 2 baseline |

Timings are machine-specific. Compare a later run with a baseline recorded on the same machine and
interpreter; do not treat a cross-machine difference as a regression without checking the recorded
environment.
