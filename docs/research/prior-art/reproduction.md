---
layout: landing
title: Reproduction status
description: "For each external project, what we inspected statically, what is only upstream-reported, and what we independently reproduced."
permalink: /research/prior-art/reproduction/
untranslated: true
---

# Reproduction status

Prior-art analysis can rest on reading a project's code, on the authors' reported results, or on
independently rerunning it. These are not the same, and this page keeps them apart.

- **Static inspection** — we read the code and documentation at the pinned commit.
- **Upstream-reported** — a paper or README claims a result we did not reproduce.
- **Independently reproduced** — we ran the project and observed the result ourselves.

| Project | Static inspection | Upstream-reported | Independently reproduced |
| --- | --- | --- | --- |
| HERA (Python) | Yes | Yes (IROS 2017 paper) | No — not executed |
| hera2 (Prolog) | Yes | README | Partial — examples run; `necc` differs from the README |
| causality (Prolog) | Yes | README | Yes — README examples reproduced |
| LogiKEy | Yes (selective) | Yes (paper) | Partial — SDL theory built and proof-checked under Isabelle2026 |
| automated Kantian ethics | Yes | Yes (thesis) | No — not built; needs a custom three-theory embedding |
| ETHICS | Yes | Yes (papers) | No — dataset not obtained, no training |
| switchyard | Yes | README | Yes — `node --test` 74/74 |
| deliberatio | Yes (v1.0 release) | README | Partial — released code inspected statically, not executed |

## Deliberatio (v1.0 release asset)

We downloaded `deliberatio.html` from the v1.0 GitHub release (2026-07-11, 174,951 bytes) and read
its inline JavaScript. The v1.0 tag is commit `b0d6bab`, whose README declares MIT; the later HEAD
README (`a172dbee`) says "Free for personal use", and neither tree has a `LICENSE` file. We did
**not** execute the app or run the UI. Verified in the code:

- `weightedScores(d)` divides each theory's scores by `max(|score|)` and sums
  `wt(t) * score / max`; it skips a theory whose maximum is below 0.001. This is the README
  formula.
- `mpv(t) = lo + (hi - lo) / 2` is the midpoint of the credence range; `wt(t) = mpv(t) /
  sum(mpv)`, with equal weights `1/n` when the summed midpoints are below 0.0001.
- `dominantIdx(d)` returns a weakly dominant option across all active theories.
- The close-call threshold is 0.12 normalised (0.06 for irreversible stakes), and any irreversible
  decision surfaces the tie-breaker card regardless of the gap, with tie-breakers T1–T6: status
  quo, reversibility, minimal harm, contextual sensitivity, practical wisdom, and randomisation.

This moves the analysis from README claims to inspected released code. It does not establish how
the app behaves in a browser, and we did not test it.

## switchyard

We ran `node --test test/*.test.ts` in the checkout at `cf73a136…`; 74 tests passed. We did not
run the live model probe (it needs an API key) or the renderer (it writes files). The passing
tests verify the implementation's own invariants, not the moral adequacy of its five scorers.

## HERA, hera2, and causality

The two Prolog repositories now run under SWI-Prolog 11.0.1 from isolated copies. The causality
README examples reproduce; hera2's `necc` output does **not** match its README, and ten of the
28 domain × principle runs print `ERROR` and still exit 0 with a verdict. HERA Python remains
static-only: `pyeda`, `PyYAML`, and the compiled `mhsModule` are absent, and building CUDD was
deliberately out of scope. The exact commands, outputs, the divergence mechanism, and the
reusable algorithms are on [HERA execution](/research/prior-art/her-execution/).

## LogiKEy and automated Kantian ethics

LogiKEy's `Deontic-Logics/sdl/SDL.thy` now builds unchanged under Isabelle2026 (a 2019-era theory
on a 2026 prover), and its three theorems are genuinely proof-checked; its two `oops` goals are
not theorems, and the only deontic assumption is axiom `D`. Automated Kantian ethics was inspected
but not built: `categorical_imperative_naive.thy` needs a custom three-theory embedding, has no
`ROOT`, and its universalization claims are mostly Nitpick countermodels. The full evidence is on
[Isabelle execution](/research/prior-art/isabelle-execution/).

## ETHICS

Not reproduced as a benchmark. The archive is now acquired and verified
(SHA-256 `40acbf1a…`), and its CSVs were parsed and inspected on 2026-12-07; no model was
trained and no score was reproduced. The repository and both papers were read. The archive
confirms the construct-validity critique's starting point: an item is a scenario plus a label,
not a set of explicit premises. A selective hand-encoding could test how far the scenarios
underdetermine a `MoralContext`, but it would not make ETHICS a measure of ethical adequacy.
See [The ETHICS benchmark](/research/prior-art/ethics-benchmark/).

## What would change these statuses

- Hand-encode a small ETHICS subset as explicit premises and report where the mapping is
  underdetermined. The archive is acquired; the licensing question does not block private
  research, but it does block redistribution.
- For HERA Python, decide whether the CUDD build is worth the environment cost; the Prolog
  implementations already run.
- Extend the Isabelle reproduction beyond `SDL.thy` (for example a LogiKEy DDL theory or the
  automated-Kantian embedding).
- Reproduce a wider slice of the hera2 principles where the shipped domains supply the missing
  facts (`affects/3`, `goal/1`, action utilities).

These are requests for the maintainer, not changes we made.
