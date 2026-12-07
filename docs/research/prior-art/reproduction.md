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
| hera2 (Prolog) | Yes | README | No — SWI-Prolog not installed |
| causality (Prolog) | Yes | README | No — SWI-Prolog not installed |
| LogiKEy | Yes (selective) | Yes (paper) | No — Isabelle not installed |
| automated Kantian ethics | Yes | Yes (thesis) | No — Isabelle not installed |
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

Not executed. HERA's `setup.py` downloads and compiles CUDD 3.0.0 native extensions and has
unpinned dependencies; hera2 and causality need SWI-Prolog. Reproducing their paper results would
require installing that toolchain. We did not modify the environment; see
[Next steps](/research/next-steps/) for the request.

## LogiKEy and automated Kantian ethics

Not executed. Both need Isabelle/HOL. A minimal reproduction would be one small theory (for
example `Deontic-Logics/sdl/SDL.thy` or `categorical_imperative_1.thy`) built with a pinned
Isabelle release. We did not install Isabelle.

## ETHICS

Not reproduced. The dataset is distributed externally; we did not download it or train a model.
The repository and both papers were read. A selective inspection of a licensed subset could test
the construct-validity critique, but it would not make ETHICS a measure of ethical adequacy.

## What would change these statuses

- Install SWI-Prolog, then run the hera2 and causality examples.
- Install Isabelle, then build one small theory and record the result.
- Obtain the ETHICS dataset under its license, then hand-encode a subset as explicit premises.
- For HERA, decide whether the CUDD build is worth the environment cost.

These are requests for the maintainer, not changes we made.
