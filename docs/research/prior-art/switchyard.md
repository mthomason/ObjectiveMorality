---
layout: landing
title: "Switchyard — prior art"
description: "A typed, seedable dilemma generator: what it demonstrates about reproducible scenario generation and scoring, and how it relates to Objective Morality."
permalink: /research/prior-art/switchyard/
untranslated: true
---

# Switchyard

Switchyard is a TypeScript library that generates moral dilemmas from a seed and scores them
against five frameworks. Its README calls it "a typed, seedable grammar for moral dilemmas" and
suggests thinking of `faker.js` "but for the trolley problem". We inspected `repositories/switchyard/` at commit
`cf73a1368314c8c697b99eb35d0fa3476326aed8` (remote
`https://github.com/3243dwon/switchyard`, MIT, Copyright 2026 3243dwon) and ran `npm test`
(which runs `node --test test/*.test.ts`):
74 tests passed. We did not run the live probe or demo renderer. **Established** findings
were verified; **preliminary** ones are working conclusions.

## Objective and audience

It is for developers building ethics evaluations, teaching
demos, and games. The README calls it "the upstream library other things import" so
"nobody has to hand-author moral scenarios ever again". It is not an agent's decision procedure
or a moral benchmark. **Established** from the README.

## Philosophical foundations

Its strongest idea is structural: the switch and footbridge have
identical 5-versus-1 counts, and the difference is derived rather than stored. `deriveCausation()`
in `src/model.ts` returns `means` for `interpose`/`consume` and for a `reroute` whose side track
loops back to a rescued party's terminus; otherwise `side_effect`. `validate()` rejects a
means-death that rescues no one (`MEANS_BACKING`). `DESIGN.md` calls this a structural proxy
and says the counterfactual is "a proxy, not a simulation". **Established** from code and tests; its philosophical adequacy is
**preliminary**.

## Representation

A `Dilemma` has parties, a hazard, choices, a `baselineVictimIds` anchor, and
optional render-only `topology` (`src/types.ts`). Every choice carries a total `fates` map: each
party gets an outcome and a probability. Triage is a partition over parties; each scorer has a
complete accounting. There is no `causation` or verdict field; the format is in
`spec/dilemma-spec.md`. **Established.**

## Evaluation

`src/scorers.ts` defines five pure functions. Utilitarian scores negative expected
deaths. Deontological subtracts 100 for an unconsented means and 1 for doing when harm is not a
means. Virtue subtracts a small force/proximity penalty. Contractualist adds 5 when all harmed
consented and subtracts 50 for an unconsented means. Care scores relationship-weighted deaths.
`recommends` is the top score; `isContested` is true when the five disagree. These are heuristic
lenses, not implementations of the traditions: `DESIGN.md` calls the weights "illustrative" and
"tuned to produce defensible recommendations on the canon, not claimed as a calibrated moral
theory". The scoring is therefore **established** to be heuristic by the author's statement.
The deontological −100 is a fixed penalty, not an argument.

## Uncertainty, disagreement, causality, obligations

Fates carry probabilities and choices carry
`reliability`; expected deaths use both. Probabilities are per party and independent, a limitation
`DESIGN.md` states. Disagreement is the product: the contested table and `isContested()` make the
split visible. Competing obligations are thin: means and consent are handled, but no scorer
models a full set of prima facie duties. **Established** from code; whether five labels capture
the traditions is **preliminary**.

## Explainability and reproducibility

Each verdict has a one-sentence rationale, and renderers
draw a ledger of choices and costs (`src/render/editorial.ts`, `src/render/shared.ts`).
`generate(seed)` is deterministic through a mulberry32 PRNG; versions are frozen; v1 is pinned
byte-for-byte by a SHA-256 golden test; every gallery frame regenerates from its date
(`src/generate.ts`, `src/daily.ts`, `test/generate.test.ts`). The probe fixes structure,
varies nine reframings, and reports a flip rate against a measured noise floor, counting refusals
separately (`PROBE.md`). **Established** by code and passing tests.

## Validation and datasets

`validate()` checks total fates, mechanism licensing, personal force
at range, means backing, and that the choices kill different sets (`src/constraints.ts`). The
canon is ten dilemmas; the gallery has 172 dates from 2026-06-18 to 2026-12-06, four styles each
(`gallery/index.json`). There is no human-labelled dataset and no empirical validation of
verdicts; the probe measures consistency. **Established.**

## Architecture

Strengths: small, no runtime dependencies, typed, pure scorers, a clean seam
between moral fields and render geometry, a validity constructor, frozen versions, and a hard
spend cap on live probes. Limitations: rail-tuned renderer, two-way-only probe, small N,
illustrative scorers, and a proxy for means. **Established** from `DESIGN.md`, `PROBE.md`, and
code.

## Relationship to Objective Morality

Switchyard is complementary. Objective Morality ships
curated fixed cases and runs eight engines over structured premises; Switchyard generates
reproducible, machine-readable scenarios and scores them against five heuristic lenses. Its five
scores are not the eight traditions; a bridge would translate a `Dilemma` into
`MoralContext`, where the semantic gaps (duties, virtues, relationships, institutional facts) are
real. Its "contested" flag is a useful reminder that disagreement is information, but Switchyard
still collapses each framework to a score and a recommendation. **Preliminary**
comparison.

## Licensing and reuse

MIT, Copyright (c) 2026 3243dwon, `LICENSE` at the inspected commit;
reuse is permitted with the notice. The README's Python port is roadmap only.
**Established.**

## Opportunities

Reimplement the spec and scorers in Python under the MIT terms, generate test
cases, and reuse the reframing-and-noise-floor method for provider consistency.
