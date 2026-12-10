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
- **Philosophical significance** is **preliminary**: it has been through the workstream's AI
  critical review, which is not academic peer review.

The historical probes ran against **Objective Morality 0.5.0**, engine revision
`46bc6bff8bb6427532c223bdb99e1ba927d00a34fc0250a2f48e75ef973e3292` (the SHA-256 over the
engine source computed by `morals.adapters.revision.engine_revision`). The current source tree
prints a different revision because the 0.6 contract and assessment foundation adds modules to the
hashed source; the engine rules and the verdicts observed on this page are unchanged. The public
probe scripts are in `docs/assets/examples/` and print the revision of the source they actually
run against; see [Reproduce the experiments](/research/reproduce/). The original probe and its raw
transcript are also preserved in the private research library for provenance. These are research
probes, not regression fixtures.

## Method

Two instruments, both existing and unmodified:

- The public Python API (`MoralContext`, the eight classic engines, `MoralEngineRunner`).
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

## Finding 3 — Rossian: adding a duty is monotone, but the uncertainty threshold erodes definiteness

Order the core verdicts `IMPERMISSIBLE` (BAD) < `CONFLICTING` (NEUTRAL) < `PERMISSIBLE` (GOOD).
Adding a duty to `duties_upheld` is **monotone** if it never lowers that order; adding to
`duties_violated` is monotone if it never raises it. We checked every pair of duty sets (128 ×
128) in three contexts (MEDIUM/stranger, SHORT/friend, LONG/family with the harm and trust
modifiers): **zero violations in either direction.** The engine does not reverse its moral
direction when a duty is added.

What it does do is change its *definiteness*. `_get_uncertainty_threshold` is
`2 + (#upheld) + (#violated) + (#relationships)`, so every listed duty and relationship raises
the bar for a definite verdict:

```text
empty duty assessment                                 -> CONFLICTING   (threshold 2, margin 0)
BENEFICENCE upheld vs NON_MALEFICENCE violated        -> IMPERMISSIBLE (margin 6, threshold 4)
same, plus SELF_IMPROVEMENT upheld                    -> CONFLICTING   (margin 1, threshold 5)
same duties, three relationships listed               -> CONFLICTING   (margin 6, threshold 7)
```

Adding an upheld duty moved `IMPERMISSIBLE` to `CONFLICTING` — in the core order an
improvement (BAD to NEUTRAL), but a loss of determinacy. The threshold effect is
direction-agnostic: adding three `FRIEND_FRIEND` relationships to a `PERMISSIBLE` case
(`FIDELITY` upheld against `SELF_IMPROVEMENT` violated) makes it `CONFLICTING` — a *lowering* of
a definite verdict, with no duty change. **Established:** adding a duty to a side is monotone in
the core order, and the threshold depends on counts. **Preliminary:** whether counting duties and
relationships as uncertainty is a justified design or a defect is a design judgment, not a
proven reversal; the same duty on both sides (as with `tell_a_lie`'s `FIDELITY`) cancels from the
margin, though each side still raises the threshold, which is a separate input-model issue.

Contextual weights are also truncated with `int(weight * modifier)`:

```text
SHORT   NON_MALEFICENCE=9  BENEFICENCE=4
MEDIUM  NON_MALEFICENCE=12 BENEFICENCE=6
LONG    NON_MALEFICENCE=14 BENEFICENCE=7
```

## Finding 4 — Utilitarian: truncation to zero substitutes the flourishing sign

`effective_utility` is `int(net_utility * factor)` (1.0, 0.8, 0.6), and `int` truncates toward
zero; when the result is exactly 0 the engine falls back to `net_flourishing`. For integer
inputs, `net_utility` in {-1, 0, 1} discounts to 0 at MEDIUM and LONG, so the fallback governs
the verdict.

We checked `net_utility` from −8 to 8, all three horizons, and `net_flourishing` in {−6, 0, 6}.
For a fixed `net_flourishing`, the verdict is **monotone non-decreasing in `net_utility`** in
all nine combinations: there is no reversal. The defects are a discontinuity and a substitution
of sign:

```text
net_flourishing = +6, LONG:  net_utility -1 (a loss) -> PERMISSIBLE   (effective 0, fallback +6)
                             net_utility -2          -> IMPERMISSIBLE (effective -1)
net_flourishing = -6, LONG:  net_utility +1 (a gain) -> IMPERMISSIBLE (effective 0, fallback -6)
                             net_utility +2          -> PERMISSIBLE   (effective +1)
trolley_switch (LONG, flourishing 4):  net_utility -1 -> PERMISSIBLE,  -2 -> IMPERMISSIBLE
```

**Established:** a discontinuity and a loss of information — the sign of a small utility is
discarded and replaced by the opposite metric — not a non-monotonicity in `net_utility`. Whether
using `net_flourishing` as a fallback is a legitimate proxy is **preliminary**.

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
the master perspective, and an action with neutral Nietzschean inputs such as `library_shift`
is labelled "Slave Good."

## Finding 7 — "permissible" is mapped to core GOOD

The shared `GOOD`/`BAD`/`NEUTRAL` scale conflates "permissible" with "good." A Kantian action
with no contradiction is `PERMISSIBLE` and therefore core `GOOD`; a merely permitted action and
an obligatory one look identical in the comparison table. The same mapping is used for the
Utilitarian, Contractualist, Rawlsian, and Rossian verdicts, among others.

## Finding 8 — a `net_utility` sweep moves the Utilitarian and Rossian engines

`morals sweep` on `consequences.net_utility` from -20 to 20 (step 10) for `trolley_switch`
transitions **Utilitarian** (impermissible → permissible) and **Rossian**, and leaves
Kantian, Aristotelian, Contractualist, Nietzschean, Ethics of Care, and Rawlsian unchanged.
Only engines that read the swept premise move; here two do, so a single-premise sweep is not
a whole-model sensitivity analysis.

## What this does and does not show

It shows that the engines are deterministic classifiers of pre-encoded premises, that several
numeric thresholds have artifacts (truncation, discontinuity, a proxy standing in for a
principle), and that one tradition's vocabulary collapses in the shared comparison scale.

It does **not** show that the design is wrong. A premise-driven comparator can be the right
architecture for teaching and auditing. It does show that any claim of the form "the engine
endorses X" must be read as "given these premises, this classifier returns X" — and that the
philosophical work is in the premises, which the engine does not check.
