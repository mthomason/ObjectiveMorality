---
layout: landing
title: "Deliberatio — prior art"
description: "A browser tool combining ethical theories under expected choice-worthiness: what it demonstrates about moral uncertainty, and how it relates to Objective Morality."
permalink: /research/prior-art/deliberatio/
untranslated: true
---

# Deliberatio

Deliberatio is a browser tool for reasoning through difficult personal decisions under moral
uncertainty. Its README describes a single local HTML file. At
`repositories/deliberatio/`, commit `a172dbee6e3ddb31ca3915f00f1e99b81eb1f736` (remote
`https://github.com/milanjuza/deliberatio`), the git tree tracks only `README.md`;
`deliberatio.html` is distributed through GitHub releases and is not in the tree. We downloaded
the v1.0 release asset (2026-07-11, 174,951 bytes) and inspected its inline JavaScript
**statically**; we did not execute it or exercise the UI. The formula and tie-breakers below are
**independently verified from the released code**, not merely the README. We also checked the
theory against MacAskill, Bykvist, and Ord, *Moral Uncertainty* (Oxford University Press, 2020),
in `books/MacAskill-Bykvist-Ord-2020-Moral-Uncertainty.pdf`.

## Objective and audience

It is for a person whose ethical theories conflict. The README says it "doesn't tell you what
is morally right" but helps the user reason consistently. It is not a research instrument, API,
or benchmark. **Established** from the README.

## The published theory

The README says Deliberatio implements Will MacAskill's Maximising
Expected Choice-Worthiness (MEC). The book states MEC on p. 48: "A is an appropriate option iff A
has the maximal expected choiceworthiness." It defends MEC conditionally, for theories that are
interval-scale measurable and unit-comparable (pp. 48, 57), and defines expected choiceworthiness
as the credence-weighted average of an option's choiceworthiness on each theory (p. 48 n. 14).
**Established** from the book.

## Representation

The README says the user selects theories (22 built in), sets a credence
range for each, and scores every option under each. The theories are not
algorithms: each has an explanation and a SEP link; the user supplies the score. The formula
is `CW(j) = Σᵢ [ wᵢ · ( sᵢⱼ / maxⱼ|sᵢⱼ| ) ]`, with normalized credences. **Established**
as a README claim; **unverified** as an implementation.

## Evaluation

**Established from the v1.0 code.** `weightedScores(d)` divides each theory's scores by
`max(|score|)` for that theory, skips a theory whose maximum is below 0.001, and weights by
`wt(t) = mpv(t) / sum(mpv)`, where `mpv(t)` is the midpoint of the credence range; if the
credences sum to zero it uses equal weights. That is the README's formula exactly.
`dominantIdx(d)` returns a weakly dominant option if one exists across every active theory. A
close-call threshold of 0.12 normalised (0.06 when stakes are irreversible) surfaces tie-breakers
T1–T6: status quo, reversibility, minimal harm, contextual sensitivity, practical wisdom, and
randomisation. The tie-breakers are the app's addition, not MEC. How the *width* of the credence
range affects the result is unstated. **Preliminary** for that point.

## The contested step

The normalization is the loaded part: dividing by the largest absolute
score sets each theory's say. The book warns that a theory's representation is "unique only up to
a positive affine transformation: the unit is arbitrary" (p. 114) and treats intertheoretic
comparison as contested (pp. 112-114). It argues for variance voting over incomparable theories,
normalizing by spread (pp. 86-87), not the top score; it later rejects structural normalization
(pp. 147-149). Deliberatio's max-normalization fixes the largest magnitude, not the spread.
**Preliminary**: the MEC claim holds at the level of the weighted sum, but the intertheoretic
comparison is assumed.

## Uncertainty, disagreement, causality, obligations

Uncertainty is credences over theories.
Disagreement is preserved in per-theory breakdowns but then collapsed into one recommendation.
It does not represent causal structure, empirical uncertainty, or competing prima facie duties
beyond the user's scores. **Established** from the README; **preliminary**
about UI details.

## Explainability and reproducibility

The README promises full explainability: each theory's contribution and a scoring breakdown,
plus anti-anchoring. Decisions are stored locally with JSON export. The released v1.0 asset is a
single HTML file with readable inline JavaScript, so the algorithm is now inspectable — but the
tree has no source, version tag in the code, hash, or tests, and no license. A third party can
read the released algorithm but cannot pin it to a source revision. **Established** for the
release inspection; **preliminary** about exports.

## Validation and datasets

The tree contains no tests, benchmark, validation report, or
dataset; the only example is a hypothetical job decision. **Established.**

## Architecture

Strengths: one local file, no server, anti-anchoring, transparent breakdowns, export, and — in
v1.0 — a readable inline implementation of the README formula. Limitations: the distribution has
no source revision or license, no API, no algorithm version, no tests, and the normalization
question. The single-file design suits a personal, not a research, instrument. **Established**
from the README and the v1.0 code.

## Relationship to Objective Morality

Deliberatio addresses the moral-uncertainty problem
Objective Morality's runner deliberately does not solve. The runner returns eight verdicts and
records tensions, with no credence model; it "does not average the eight verdicts into one score"
(`docs/ai-guardrail.md`), because "the runner reports the disagreement" (`docs/reference.md`).
Deliberatio aggregates per-theory scores. Composition would require the intertheoretic scale
Objective Morality avoids. Its categorical verdicts are not cardinal;
converting them into MEC scores is a substantive decision. **Established** from project docs and
code.

## Licensing and attribution

At the inspected commit the tree tracks only `README.md`; no `LICENSE` file was found, and the
v1.0 release asset carries none either. The README's "Free for personal use" is not an
open-source license; reuse should not be assumed. The README credits Milan Juza. **Established**;
not legal advice.

## Opportunities

An independent implementation could state its scale assumptions, show how the
recommendation changes under different normalizations, and version the output. It would let
Objective Morality study its verdicts under an explicit uncertainty policy.
The book, not the formula, is the authority.
