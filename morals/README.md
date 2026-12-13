# Inside the `morals` package

This package has two ways in.

**If you came for the philosophy,** start at [`philosophy/README.md`](philosophy/README.md).
You do not need to read the JSON, policy, or CLI code to understand how the
canonical traditions judge a case.

**If you are writing software,** import from the package root:

```python
from morals import MoralEngineRunner, load_bundled_document_case
```

`morals/__init__.py` is the public API. The folders below it are internal and may
change between releases.

## The layers

| Folder | Responsibility | Depends on |
|---|---|---|
| `philosophy/` | Premises, verdict types, the canonical engines, the registry, the assessment model, and the runner | nothing outside itself |
| `application/` | Provider policy, the authoritative evaluation report, audit record and replay, and the terminal-free guided-authoring protocol | `philosophy`, `adapters`, `computation` |
| `adapters/` | The keyed case document and schema, legacy serialization, structured results, comparison, sensitivity analysis, batch evaluation, audit adapters, the engine revision, and the sufficiency document/input families | `philosophy`, `computation` |
| `computation/` | Generic sufficiency computation: typed statuses, cumulative budgets, finite domains, scans, relevance, reasons, acquisition, symbolic proofs, and profile determination | standard library only |
| `data/` | The bundled keyed document cases and the explicit public catalogs | `philosophy`, `adapters` |
| `cli/` | The one-shot CLI, the demonstration command, and their rendering | `application`, `adapters`, `data`, `philosophy` |

Dependencies point inward. Nothing in `philosophy/` imports a file I/O module, a
provider policy, or the CLI. That is what keeps the philosophy readable on its own.

## Where to make a change

- **A new ethical tradition:** add a file under `philosophy/traditions/`, then register it in `philosophy/canonical.py`.
- **A new verdict type:** define it in the tradition module; add a shared type to `philosophy/values.py` only if more than one engine uses it.
- **A new premise:** define it in the tradition module; add a genuinely shared fact to `philosophy/contracts.py`.
- **A new file format or storage rule:** `adapters/case_document.py` for the keyed format, or `adapters/serialization.py` for the legacy complete context.
- **A new structured document:** `adapters/results.py`, `adapters/comparison.py`, `adapters/sweep.py`, `adapters/batch.py`, or `application/evaluation_report.py`.
- **A provider policy:** `application/guardrail.py`.
- **A non-terminal question flow:** `application/agent_authoring.py`; the interactive session and question planning stay in `application/authoring.py`.
- **A new command:** `cli/main.py`; the canonical demo is `cli/demo.py`.
- **A bundled keyed document:** add the JSON file under `data/cases_v2/` and its name to `data/document_cases.py`. Public selection and the historical gallery tuples are in `data/catalog.py`.

The package-root `__init__.py` re-exports anything consumers should rely on. Add new
public names there and to `__all__`.

The local MCP server and agent integrations are a separate distribution under
`../integrations/mcp/`; they consume this package through the public root API. The base
`objective-morality` package does not depend on them.
