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
```

The domain bounds (for example `t` in `[-2, 2]`) are finite research domains, not claims about the
full integer range. For unbounded-domain or general theorems (for example, "for every integer `t`,
the verdict depends only on the sign"), an interactive theorem prover such as Isabelle is the
appropriate tool; Z3 and enumeration only sample finite domains.
