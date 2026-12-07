---
layout: landing
title: Engine experiments
description: "Reproducible probes of questionable engine behavior: exact inputs, commands, observed verdicts, the engine revision, and what they do and do not show."
permalink: /research/experiments/
untranslated: true
---

# Engine experiments

This page records reproducible probes of engine behavior that the audits in
[Traditions](/research/traditions/) flagged as questionable. It reports **what the code does**,
not what the philosophy should say.

- **Observed behavior** below is **established**: the engines are deterministic, and every
  result here was reproduced against the release.
- **Philosophical significance** is **preliminary** until it survives the independent critical
  review noted on the [research index](/research/).

The probes ran against **Objective Morality 0.5.0**, engine revision
`46bc6bff8bb6427532c223bdb99e1ba927d00a34fc0250a2f48e75ef973e3292` (the SHA-256 over the
engine source computed by `morals.adapters.revision.engine_revision`). The probe script and
raw transcript are preserved in the research library under `analysis/engine-probes/`, outside
this repository. These are one-off investigation transcripts, not part of the shipped example
suite.

## Method

Two instruments, both existing and unmodified:

- The public Python API (`MoralContext`, the eight engines, `MoralEngineRunner`).
- The CLI: `morals batch --bundled -f json` and
  `morals sweep --case trolley_switch --premise consequences.net_utility --from -20 --to 20 --step 10`.

## Finding 1 — the engines classify pre-encoded premises; the reasoning is in the input

`MoralContext` carries the moral facts already decided: `universalized_result` (booleans),
`consequences` (integers), `cooperative_outcome`, `trust_impact`, `agent`, and
`duty_assessment`. Each engine maps those facts to a verdict. The only use of the action text
is keyword matching in the Ethics of Care engine (`_responds_to_concrete_needs`). The hard
philosophical work — deciding universalisability, computing utility, weighing duties — happens
in whatever fills the context, not in the engine.

Evidence: an entirely empty `MoralContext()` still produces a full comparison table, and the
empty context is read positively by four engines:

```
Kantian         Permissible              core=GOOD
Utilitarian     Neutral                  core=NEUTRAL
Aristotelian    Continent                core=NEUTRAL
Contractualist  Permissible              core=GOOD
Rossian         Conflicting              core=NEUTRAL
Nietzschean     Slave Good               core=GOOD
Ethics of Care  Neutral                  core=NEUTRAL
Rawlsian        Just                     core=GOOD
```

Absence of adverse premises is read as good. This is a design property to document plainly,
not necessarily a bug: an engine that compares explicit premises can only be as good as the
premises. But it means "the engine says the action is good" is a statement about the supplied
context.

## Finding 2 — Ethics of Care discards most nurturing relationships

`_evaluate_relationship_impact` accumulates a floating-point score, truncates it with
`int(score)` (toward zero), and compares `> 1` / `< -1`. A net-positive relational impact
from 0 up to but not including 2 is therefore read as neutral. With no care keywords and no positive vulnerable
impact, so that the relationship path is reached:

```text
PARENT_CHILD       + NURTURES       -> CARING     (weight 3.0 -> int 3)
FRIEND_FRIEND      + NURTURES       -> NEUTRAL    (weight 1.5 -> int 1; 1 > 1 is false)
SIBLING_SIBLING    + STRENGTHENS    -> NEUTRAL    (2.0 * 0.8 = 1.6 -> int 1)
SPOUSE_SPOUSE      + BUILDS_TRUST   -> NEUTRAL    (2.5 * 0.6 = 1.5 -> int 1)
NEIGHBOR_NEIGHBOR  + NURTURES       -> NEUTRAL    (weight 1.0 -> int 1)
STRANGER_STRANGER  + NURTURES       -> NEUTRAL    (weight 0.3 -> int 0)
```

Nurturing a friendship, a sibling bond, or a marriage is reported as neutral unless some other
path in the engine already fires. This is the numerical-truncation and strict-threshold
artifact in concrete form (the floating-point ordering problem is a separate boundary effect):
the philosophical intent ("this strengthens a relationship") is destroyed by the truncation and
the strict `> 1` test.

## Finding 3 — Rossian: an empty assessment is a dilemma, and adding an upheld duty can create one

`_get_uncertainty_threshold` is `2 + (#duties) + (#relationships)`, and a difference smaller
than the threshold returns `CONFLICTING`.

```text
empty duty assessment                                 -> CONFLICTING
BENEFICENCE upheld vs NON_MALEFICENCE violated        -> IMPERMISSIBLE
same, plus SELF_IMPROVEMENT upheld                    -> CONFLICTING
```

Adding an upheld duty — doing more of what is required — turned a clear `IMPERMISSIBLE` into
`CONFLICTING`, because the difference shrank and the threshold rose. Rossian verdicts are not
monotonic in the duties upheld. An empty duty assessment, meanwhile, is a dilemma rather than
an absence of information.

Contextual weights are also truncated with `int(weight * modifier)`:

```text
SHORT   NON_MALEFICENCE=9  BENEFICENCE=4
MEDIUM  NON_MALEFICENCE=12 BENEFICENCE=6
LONG    NON_MALEFICENCE=14 BENEFICENCE=7
```

## Finding 4 — Utilitarian: a small negative utility becomes neutral when the horizon changes

`effective_utility` is `int(net_utility * factor)`, and `int` truncates toward zero; when the
result is exactly 0 the engine falls back to `net_flourishing`. With `net_utility = -1` and
`net_flourishing = 0`:

```text
SHORT   -> IMPERMISSIBLE   (factor 1.0, effective -1)
MEDIUM  -> NEUTRAL         (0.8, int(-0.8) = 0, falls back to 0)
LONG    -> NEUTRAL         (0.6, int(-0.6) = 0, falls back to 0)
```

A loss of 1 is impermissible in the short run and neutral over the medium and long run. The
discontinuity is visible between `net_utility = -1` (neutral) and `-2` (impermissible) at the
medium horizon.

## Finding 5 — Rawlsian is a sign test on one trust proxy, not the difference principle

The Rawlsian engine returns `UNJUST` iff `societal_trust_change < 0`; its own comment calls
that field "a proxy for social stability/justice." The Contractualist engine returns
`IMPERMISSIBLE` iff `trust_impact.breach or societal_trust_change < 0`.

```text
trust 0,  no breach   Rawlsian=JUST   Contractualist=PERMISSIBLE
trust -1, no breach   Rawlsian=UNJUST Contractualist=IMPERMISSIBLE
trust 0,  breach      Rawlsian=JUST   Contractualist=IMPERMISSIBLE
trust +5, no breach   Rawlsian=JUST   Contractualist=PERMISSIBLE
```

The two engines share the same driving premise and differ only on `breach`. Neither represents
the veil of ignorance or the difference principle as such. Rawlsian is a sign test on one trust
integer; Contractualist reads that integer plus a breach flag.

## Finding 6 — Nietzschean never returns a master verdict on the bundled cases

Running `morals batch --bundled` over the fourteen public bundled cases yields, for the
Nietzschean engine, only **Slave Bad (8)** and **Slave Good (6)** — no `MASTER_GOOD` and no
`MASTER_BAD`. Separately, `to_core()` maps **both** `MASTER_GOOD` and `SLAVE_GOOD` to core
`GOOD`, so the master/slave distinction disappears in the comparison table.

```text
pork_premodern       Slave Bad    Rawlsian Just    Care Neutral    Rossian Impermissible
pork_modern          Slave Good   Just             Neutral         Permissible
tell_a_lie           Slave Bad    Unjust           Caring          Conflicting
charitable_donation  Slave Good   Just             Caring          Permissible
...
trolley_switch       Slave Good   Just             Neutral         Permissible
trolley_fat_man      Slave Bad    Unjust           Uncaring        Impermissible
```

An engine named for Nietzsche, on the project's own curated cases, never evaluates anything from
the master perspective, and a neutral action such as `library_shift` is labelled "Slave Good."

## Finding 7 — "permissible" is mapped to core GOOD

The shared `GOOD`/`BAD`/`NEUTRAL` scale conflates "permissible" with "good." A Kantian action
with no contradiction is `PERMISSIBLE` and therefore core `GOOD`; a merely permitted action and
an obligatory one look identical in the comparison table. The same mapping is used for the
Utilitarian, Contractualist, and Rawlsian verdicts.

## Finding 8 — a `net_utility` sweep moves the Utilitarian and Rossian engines

`morals sweep` on `consequences.net_utility` from -20 to 20 (step 10) for `trolley_switch`
transitions **Utilitarian** (impermissible → permissible) and **Rossian**, and leaves
Kantian, Aristotelian, Contractualist, Nietzschean, Ethics of Care, and Rawlsian unchanged.
Only engines that read the swept premise move; here two do, so a single-premise sweep is not
a whole-model sensitivity analysis.

## What this does and does not show

It shows that the engines are deterministic classifiers of pre-encoded premises, that several
numeric thresholds have artifacts (truncation, non-monotonicity, a proxy standing in for a
principle), and that one tradition's vocabulary collapses in the shared comparison scale.

It does **not** show that the design is wrong. A premise-driven comparator can be the right
architecture for teaching and auditing. It does show that any claim of the form "the engine
endorses X" must be read as "given these premises, this classifier returns X" — and that the
philosophical work is in the premises, which the engine does not check.
