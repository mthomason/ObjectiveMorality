# Inside the `morals` package

This package has two ways in.

**If you came for the philosophy,** start at [`philosophy/README.md`](philosophy/README.md).
You do not need to read the JSON, policy, or CLI code to understand how the eight
traditions judge a case.

**If you are writing software,** import from the package root:

```python
from morals import MoralContext, MoralEngineRunner
```

`morals/__init__.py` is the public API. The folders below it are internal and may
change between releases.

## The layers

| Folder | Responsibility | Depends on |
|---|---|---|
| `philosophy/` | Structured premises, verdict types, the eight engines, the runner | nothing outside itself |
| `application/` | Provider policy: what to do with the verdicts, audit record, replay | `philosophy`, `adapters` |
| `adapters/` | JSON serialization, the input JSON Schema and template, structured results, two-case comparison, sensitivity analysis, batch evaluation, the engine revision, and the 0.7 real-engine sufficiency report, versioned analysis document/input families, and profile bridge | `philosophy`, `computation` |
| `computation/` | Generic sufficiency computation: typed statuses, cumulative budgets, finite domains, scans, relevance, reasons, acquisition, symbolic proofs, and profile determination | standard library only |
| `data/` | The bundled case files and the explicit public catalog | `philosophy` |
| `cli/` | The one-shot CLI, the demonstration command, and their rendering | `application`, `adapters`, `data`, `philosophy` |

Dependencies point inward. Nothing in `philosophy/` imports a file I/O module, a
provider policy, or the CLI. That is what keeps the philosophy readable on its own.

## Where to make a change

- **A new ethical tradition:** add a file under `philosophy/traditions/`.
- **A new verdict type:** add it to `philosophy/values.py`.
- **A new premise:** add it to `philosophy/premises.py`.
- **A new file format or storage rule:** `adapters/serialization.py`.
- **A new structured document:** `adapters/results.py`, `adapters/comparison.py`, `adapters/sweep.py`, or `adapters/batch.py`.
- **A provider policy:** `application/guardrail.py`.
- **A new command:** `cli/main.py`; the original demo is `cli/demo.py`.
- **A bundled case:** add the JSON file under `data/cases/` and its name to `data/catalog.py`.

The package-root `__init__.py` re-exports anything consumers should rely on. Add new
public names there and to `__all__`.
