# Benchmark baselines

`scripts/benchmark.py` measures the current engine with the Python standard library only. It is a
development tool, not a CI gate. The committed baselines record the machine, interpreter, package
version, repository revision, workloads, repetition count, and measurement method.

## Run it

From a checkout:

```sh
python3 -m scripts.benchmark
python3 -m scripts.benchmark --repeats 7 --json research/benchmarks/YYYY-MM-DD-pythonNNN.json
python3 -m scripts.benchmark --compare research/benchmarks/2026-12-07-python313.json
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

The baseline also names the architectural workloads it cannot measure yet: typed premise views,
assessment-document validation, native assessed-case evaluation, requirement composition, and
selected-profile execution. They are added as those milestones land.

## Representative cases

The timing set includes `trolley_switch`, `trolley_fat_man`, `tell_a_lie`, `charitable_donation`,
`library_shift`, `mass_surveillance`, `pork_modern`, and `cook_warned`, plus all 14 public cases
through `build_batch_document`. A single case is not a representative workload.

## Baseline files

| File | Interpreter | Environment |
| --- | --- | --- |
| `2026-12-07-python313.json` | CPython 3.13.9 | macOS arm64, 10 CPUs; see the file for the exact build and platform |
| `2026-12-07-python315.json` | CPython 3.15.2 | macOS arm64, 10 CPUs; see the file for the exact build and platform |

Timings are machine-specific. Compare a later run with a baseline recorded on the same machine and
interpreter; do not treat a cross-machine difference as a regression without checking the recorded
environment.
