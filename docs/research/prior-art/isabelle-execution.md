---
layout: landing
title: "Isabelle execution — prior art"
description: "Building LogiKEy's Standard Deontic Logic theory under Isabelle2026, verifying that its proofs are checked rather than admitted, and what that does and does not show."
permalink: /research/prior-art/isabelle-execution/
untranslated: true
---

# Isabelle execution: LogiKEy SDL

This page records the first independently reproduced Isabelle theory in the workstream. The target
is LogiKEy's `Deontic-Logics/sdl/SDL.thy` (Standard Deontic Logic, attributed in-file to Benzmüller
and Parent, 2019), built under **Isabelle2026** — a 2019-era theory on a 2026 prover.

## Artifact and pin

- Repository: `github.com/cbenzmueller/LogiKEy`, commit `34f2369…`.
- `SDL.thy` blob `39eb8ec6…`; last commit touching it `d194a71` (2026-01-28).
- Original SHA-256 `136ccb88…` (preserved as `SDL.thy.orig`).
- The shipped generated HTML says `Isabelle2019: June 2019`.

Why this theory: it imports only `Main`, so it is self-contained, and it models obligation,
permission (the dual of obligation), and the consistency of obligations (axiom `D`). The
automated-Kantian `categorical_imperative_naive.thy` was inspected as an alternative and rejected
for this reproduction: it depends on a three-theory custom embedding, has no upstream `ROOT`, and
its universalization claims are mostly Nitpick countermodels rather than checked proofs.

## Build

LogiKEy has no `ROOT` under `Deontic-Logics/sdl/`. Adding a minimal one:

```text
session SDL = HOL +
  theories SDL
```

and building without document generation:

```sh
/Applications/Isabelle2026.app/bin/isabelle build -b -d <work>/sdl SDL
```

observed:

```text
Building HOL ...
Finished HOL (0:03:44 elapsed time, ...)
Building SDL ...
Finished SDL (0:00:03 elapsed time, ...)
EXIT=0
```

HOL was rebuilt once in the standard Isabelle user cache; the SDL theory itself took about four
seconds. **No adaptation to the theory text was needed**: the original compiled unchanged.
Only a minimal `ROOT` and separate diagnostic sessions were added.

## Is the proof checked?

A static token audit of the unmodified theory: `sorry` 0, `oops` 2 (lines 41 and 44),
`axiomatization` 1 (axiom `D`), `nitpick` 2 (both on the `oops` goals), `sledgehammer` 1
(diagnostic). Three theorems are genuinely proved:

1. `seriality : (∀w. ∃v. w R v)` — from `D` by `using D by fastforce`.
2. `Barcan : ⌊(∀d. OB φ(d)) → OB(∀d. φ(d))⌋` — `by simp`.
3. `ConverseBarcan : ⌊OB(∀d. φ(d)) → (∀d. OB φ(d))⌋` — `by simp`.

The two `oops` goals (a consistency/Nitpick query and an iterated-obligation countermodel query)
register no theorem.

Two mutation tests show the checker is active:

- Negating the Barcan statement while keeping `by simp` fails to build ("Failed to finish proof").
- Removing `using D` from `seriality` fails to build.

A `no-sledgehammer` variant still builds, confirming `sledgehammer` is diagnostic; the
tamper-no-`D` build is what shows the proof depends on `D`. The only SDL-local axioms are `SDL.D` (the consistency schema) and
the standard `typedecl i` arity axiom; everything else is inherited HOL/Pure infrastructure.

## What it demonstrates — and does not

**Demonstrates (established):** a theory assuming the `D` consistency schema is machine-checked,
and `D`'s seriality consequence is proved; the Barcan and Converse Barcan formulas hold for `OB`
in this shallow embedding; and the artifact reproduces from a pinned public commit.

**Does not demonstrate:** that SDL is the correct deontic logic or that `D` is morally true (it is
assumed); soundness, completeness, or absolute consistency (the only consistency evidence is a
bounded Nitpick search); any Objective Morality premise, verdict, case, or engine behavior; or a
Kantian universalization test (the Barcan formulas quantify over individuals in a constant domain
and contain no maxims, acts, or agents). It also does not represent competing duties: `D` excludes
`OB φ ∧ OB ¬φ` by axiom, so if genuine dilemmas are the goal, SDL is too strong.

**Static versus reproduced:** the build, the theorem checks, the mutation tests, and the axiom
audit were run; the philosophical interpretation of the Barcan formulas, the inference that
Nitpick met its `expect=genuine` outcomes, and the claim that compatibility generalizes beyond this
theory are preliminary.

## Reproduce it

```sh
set -eu
WORK="$(mktemp -d)"; mkdir -p "$WORK/sdl"; cd "$WORK/sdl"
curl -fsSL \
  https://raw.githubusercontent.com/cbenzmueller/LogiKEy/34f2369cc779d0b35b363a40459286ddd2749013/Deontic-Logics/sdl/SDL.thy \
  -o SDL.thy
printf 'session SDL = HOL +\n  theories SDL\n' > ROOT
/Applications/Isabelle2026.app/bin/isabelle build -b -d . SDL
```

Expect `Finished SDL (...)`, exit 0. This establishes forward compatibility for this one theory
only; it should not be generalized to the rest of LogiKEy or to automated Kantian ethics without
testing.
