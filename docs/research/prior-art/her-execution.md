---
layout: landing
title: "HERA execution — prior art"
description: "Running the Prolog implementations and reading HERA's explanation machinery: commands, observed outputs, a README divergence, and the algorithms worth reimplementing."
permalink: /research/prior-art/her-execution/
untranslated: true
---

# HERA, hera2, and causality: execution

This page extends the [static HERA analysis](/research/prior-art/her/) to execution. The two
Prolog repositories were run from isolated copies with SWI-Prolog 11.0.1; the Python
implementation was read statically because its native dependencies were not built. The pinned
commits are causality `6f81fd6…`, hera2 `93e486a…`, and HERA Python `4ab7ea9…`.

## causality

From the repository root, with the checkout at `6f81fd6…`:

```console
$ ./causality ./examples/suzybilly1.pl throwsuzy:throwbilly shattered but_for
[]
$ ./causality ./examples/suzybilly1.pl throwsuzy:throwbilly shattered temporal_empty
[(throwsuzy,empty:throwbilly)]
$ ./causality ./examples/suzybilly1.pl throwsuzy:throwbilly throwsuzy reason_temporal_empty
[(shattered,empty:throwbilly)]
$ ./causality ./examples/suzybilly1.pl throwsuzy:throwbilly throwbilly reason_temporal_empty
[]
$ ./causality ./examples/ex_cake_con1.pl steal_cake:eat pain temporal_nonempty
[]
$ ./causality ./examples/ex_cake_con2.pl steal_cake:eat pain temporal_nonempty
[(steal_cake,steal_banana:eat)]
```

The Suzy-and-Billy structure is reproduced. Both actions share the precondition
`not(shattered)` and the effect `shattered`; Suzy acts first. The but-for test is empty (Billy
also throws), while the temporal-empty test finds Suzy because removing her delays the shattering.
The README's claim that "Billy throws only if Suzy does not hit" is not literally an action
precondition; it is encoded only through the effect precondition.

Two cautions. The bundled `examples/tests/` scripts are not a test runner: run with
`swipl -g start -t halt`, one runs and three exit with code 2 because they call predicates that
are not exported or are misnamed. And
`temporal_nonempty` needs `contrast/2` facts, so it crashes on a domain that lacks them.

## hera2

The two checkouts must be siblings and the causality directory must be named exactly `causality`.
From `hera2`:

```console
$ swipl hera.pl flowers humanity evaluate
false
$ swipl hera.pl flowers humanity explain
{suff:[[means(celia),not(end(celia))]],
 necc:[[means(celia)],[means(alice),means(celia)],
       [not(end(celia)),means(alice)],[not(end(celia))]],
 inus:[[means(celia)],[not(end(celia))]]}
$ swipl hera.pl trolley_dnh_permissible dnh evaluate
true
$ swipl hera.pl trolley_dnh_impermissible dnh evaluate
false
$ swipl hera.pl bridge dde evaluate
false
```

**A real divergence.** The README reports a two-set `necc` for the flowers/humanity example. The
actual output has four sets, and the README's two-set value is exactly the observed `inus`. The
mechanism is in `explanation/hera_explain.pl`: necessary reasons are the minimal hitting sets of
the satisfying models, then each is **restricted to the literals true in the actual model**, and
the results are only deduplicated. Restricting two incomparable minimal hitting sets can yield
comparable clauses; without re-minimizing, the larger restriction remains and is subsumed by the
smaller, so the printed `necc` contains non-minimal clauses. `inus` removes them incidentally by
requiring containment in a sufficient reason. A reimplementation must **minimize after
restricting**, or label the field "candidate necessary literals."

**Errors that still print a verdict.** A 4 × 7 domain × principle matrix (the four shipped
domains, the seven principles) exposed ten runs that print `ERROR` during `:- init_principle` and
then print `true` or `false` anyway, with exit code 0. `util` fails on every domain
(`lists:subset/2` is given a conjunction, not a list). `humanity` needs `affects/3`, which the
trolley and bridge domains lack. `dnih` and `dde` need `goal/1`, which the trolleys lack; `dnih`
happens to judge the permissible plan before reaching the missing call and crashes on the
impermissible one. `deon` is vacuously true on both trolleys because they assign utilities to
facts, not actions. These `E` cells are initialization failures, not moral verdicts, and a reader
who consumes only stdout cannot tell.

## HERA Python (static)

The Python implementation could not be imported in the interpreter used: `pyeda` and the compiled
`mhsModule` are absent, and `PyYAML` was also missing there; building CUDD was deliberately out of
scope. Static reading gives the
explanation machinery:

- **Prime implicates** are the minimal hitting sets of the BDD-enumerated models, minus
  tautologies; **prime implicants** are the minimal hitting sets of the implicates, minus
  unsatisfiable terms (`ethics/explanations.py`).
- A **sufficient reason** is a prime implicant true in the actual model; a **necessary reason**
  is a prime implicate's true literals; an **INUS** condition is a necessary clause contained in
  a sufficient reason's term.
- **CAM causation** is a do-intervention negating the cause, a but-for test on the effect, and a
  check that no proper sub-disjunction is a cause — a Halpern-Pearl-style approximation. The
  plan side simulates and, when `CAUSALITY` is set, shells out to the Prolog tool.

The native pieces (`pyeda`, CUDD, `mhsModule`) are not reusable as-is. The ideas are.

## What could inform Objective Morality

- **A pure-Python minimal-hitting-set function** (Berge's algorithm) plus a **dualization**
  helper. The models of a verdict over a finite premise grid are true-literal sets; their minimal
  hitting sets are the minimal clauses (necessary reasons), and dualizing again gives the minimal
  terms (sufficient reasons). This is HERA's `compute_primes` with explicit finite enumeration
  replacing the BDD.
- **A finite-abstraction builder** that mirrors `morals sweep`: choose scalar premise paths,
  enumerate a tested grid, evaluate the real runner at each point, and record the true atoms and
  the verdict. The scope is "tested grid only," never untested values.
- **A versioned reasons document** with `sufficient`, `necessary`, and `inus` reason kinds over
  `(path, comparison, value)` atoms, additive to the existing adapters.
- **Minimal premise-change sets**: a set of premise changes flips the verdict iff applying it
  flips, applying it without any member does not, and no proper subset flips. These are the prime
  implicants of the flipped verdict over the tested grid, computable with the same
  minimal-hitting-set function. Report them as observed premise-change sets, not causes in the
  world.

Do **not** import the causal agency model, the modal architecture, or the claim that a cause in
the model is a cause in the world. The [premise-sufficiency](/research/premise-sufficiency/)
investigation is the natural home for these algorithms.

## Reproduce it

These repositories cannot ship with Objective Morality, so the recipe and the expected output are
the artifact. With `swipl` on `PATH`:

```sh
git clone https://github.com/existenzquantor/causality.git
git clone https://github.com/existenzquantor/hera2.git
cd causality && git checkout 6f81fd6d674097f372771e22b9b57ba30c56fcf3 && chmod +x causality
# run the causality commands above from this directory
cd ../hera2 && git checkout 93e486ad3812e5065c825c16ba2ae58156990c56
swipl hera.pl flowers humanity explain
```

Expect the `necc` output above, not the README's. Redirect stderr separately; an `ERROR:` line
means the verdict is not an evaluation.

## Established versus preliminary

**Established** (run on this host): the causality outputs; the hera2 `necc` divergence and the
trolley/bridge results; the ten initialization errors. **Preliminary** (static reading of the
Python source): the prime-implicant/implicate and INUS definitions and the CAM causation
algorithm. **Not reproduced**: any HERA Python execution.
