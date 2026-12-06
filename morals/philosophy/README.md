# The coded philosophy

This folder is the part of the project a philosophy student can read without knowing
Python well. It contains no file I/O, no provider policy, and no command-line code.

## Reading order

1. **[`premises.py`](premises.py)** — what a case states: the action, its
   consequences, the agent's duties and character, and the relationships affected.
   These are the facts each tradition is given.
2. **[`values.py`](values.py)** — what a verdict means. `MoralValue` is the shared
   `GOOD`/`BAD`/`NEUTRAL` scale; each tradition also has its own more precise
   verdict type and a short explanation of its moral quality.
3. **[`engine.py`](engine.py)** — the one method every tradition implements:
   `evaluate(action, context)`.
4. **[`traditions/`](traditions/)** — one file per ethical tradition. Start with the
   tradition you care about; each file contains the rule and the comments that
   explain it.
5. **[`runner.py`](runner.py)** — runs all eight engines on the same premises,
   preserves their order, and logs interesting disagreements between traditions.

## What each tradition file answers

See [`traditions/README.md`](traditions/README.md) for the one-line question each
engine asks. The files are:

`kantian.py`, `utilitarian.py`, `aristotelian.py`, `contractualist.py`,
`rossian.py`, `nietzschean.py`, `ethics_of_care.py`, `rawlsian.py`.

## Adding a tradition

1. Add `philosophy/traditions/<tradition>.py` with a class that extends `MoralEngine`.
2. Re-export it from `philosophy/traditions/__init__.py` and `philosophy/__init__.py`.
3. Register it in `MoralEngineRunner.engines` in `philosophy/runner.py`.
4. Add it to the package-root `__all__` in `morals/__init__.py`.
5. Add it to `adapters/revision.py`; `tests/test_revision.py` fails if you forget.
6. Add a test for each verdict it can return and for its place in the registry order.

The dependency rule: this folder imports nothing from `application/`, `adapters/`, or
`cli/`.
