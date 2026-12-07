# Premise-sufficiency prototypes

Research prototypes, not part of the package and not executed by `scripts.generate_docs`. They
require the Z3 binary (`z3` on the PATH; installed at `/opt/homebrew/bin/z3` on this host).

The dependency-free reproduction of the same results is
`docs/assets/examples/research_premises.py`, which is executed by `scripts.generate_docs` and
`tests/test_examples.py`.

Each `.smt2` file asks whether a partial premise constraint is **sufficient** for a verdict: it
asserts the constraint and the negation of the verdict, then calls `(check-sat)`. `unsat` means no
admissible completion has a different verdict, so the constraint is sufficient. `sat` returns a
counterexample.

```sh
z3 kantian.smt2
z3 rawlsian.smt2
z3 contractualist.smt2
z3 rawlsian_unbounded.smt2
z3 contractualist_unbounded.smt2
```

The bounded files use a finite domain so they can be compared with the Python enumeration. The
`*_unbounded.smt2` files use `Int`, Z3's unbounded mathematical integer type, and assert no domain
bound; their `unsat` answers are proofs over all integers. For properties that need induction or a
richer logic, Isabelle is the appropriate tool; Z3 handles the simple threshold rules over
unbounded integers.
