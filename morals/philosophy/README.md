# The coded philosophy

This folder is the part of the project a philosophy student can read without knowing
Python well. It contains no file I/O, no provider policy, and no command-line code.

## Reading order

1. **[`contracts.py`](contracts.py)** — premise definitions, the stated
   interpretation of each tradition's facts, and the contract that binds them.
2. **[`values.py`](values.py)** — what a verdict means. `MoralValue` is the shared
   `GOOD`/`BAD`/`NEUTRAL` projection; each tradition also has its own more precise
   verdict type and a short explanation of its moral quality.
3. **[`assessment.py`](assessment.py)** — the keyed case: exact values,
   constraints, inapplicability reasons, and the difference between unknown and
   neutral.
4. **[`engine.py`](engine.py)** — the one method every tradition implements:
   `assess_case(action, premise_view)`, which returns the verdict, branch,
   explanation, decisive premises, sources, and limitations. The inherited
   `evaluate_case` returns the same verdict; `partial_judgment` is the optional
   decisive-subset hook.
5. **[`traditions/`](traditions/)** — one file per ethical tradition. Start with the
   tradition you care about; each file contains the rule and the comments that
   explain it.
6. **[`canonical.py`](canonical.py)** — the canonical registry, in public profile
   order.
7. **[`runner.py`](runner.py)** — runs the selected engines on the same assessed
   case, preserves their order, and records their scoped disagreements.

## What each tradition file answers

See [`traditions/README.md`](traditions/README.md) for the one-line question each
engine asks. The files are listed in registry order in `canonical.py`; the first
eight are the corrected classics, followed by the expansion traditions.

## Adding a tradition

1. Add `philosophy/traditions/<tradition>.py` with a class that extends `MoralEngine`, its own contract, and a typed premise view.
2. Re-export it from `philosophy/traditions/__init__.py` and `philosophy/__init__.py`.
3. Register it in `philosophy/canonical.py`; `registry.py` and the CLI read that registry.
4. Add it to the package-root `__all__` in `morals/__init__.py`.
5. Add it to `adapters/revision.py`; `tests/test_revision.py` fails if you forget.
6. Add a test for each verdict it can return and for its place in the registry order.

The dependency rule: this folder imports nothing from `application/`, `adapters/`, or
`cli/`.
