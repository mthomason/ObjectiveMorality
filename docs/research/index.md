---
layout: landing
title: Research
description: "The intellectual foundations of Objective Morality: what the eight engines encode, how they relate to the philosophical literature, what other computational-ethics projects have done, and where our interpretation is uncertain or wrong."
permalink: /research/
---

# Research

Objective Morality returns eight verdicts from eight ethical traditions. The engine is a
deterministic Python program with a public API and an audit trail, but the interesting
question was never *does it run* — it is *does what it computes mean anything*.

This research area is where we ask that question honestly. It is **investigation, not
justification**. We do not assume the eight engines faithfully represent the traditions
whose names they bear. We read the primary literature, compare our implementations against
it, survey what other researchers have built, and record — plainly — where we are faithful,
where we chose one interpretation among several, and where we are simply wrong.

## Why this exists

A deterministic ethics engine is a tempting thing to overclaim. It is easy to say the
Kantian engine *is* Kant, or that agreement with a benchmark *is* moral correctness. Neither
is true. The purpose of this work is to make the gap between our software and the
philosophy it draws on small, visible, and honest — so that a student, a teacher, or an AI
provider can see exactly what they are relying on.

## Scope and non-goals

**In scope:**

- The philosophical content of each of the eight engines, checked against the literature.
- The relationship between our implementations and the original philosophical texts.
- Prior art in computational ethics: what others have built and demonstrated.
- How computational moral philosophy can be evaluated meaningfully and reproducibly.
- A register of deficiencies, simplifications, and research opportunities.

**Not in scope (for now):**

- Changing any engine's algorithm. This is research first; implementation changes come
  later, as separate, reviewed work.
- Proving the project's name. We investigate moral realism and anti-realism without
  assuming a conclusion.
- A claim to moral truth. The engine compares; it does not decide, and neither do these
  notes.

## Reading order

1. [Bibliography](/research/bibliography/) — the sources we inspect, with precise
   identifiers and the revisions of every external repository we examined.
2. [Prior art](/research/prior-art/) — the computational-ethics projects we surveyed and
   what each actually demonstrates.
3. [Traditions](/research/traditions/) — one audit per engine: literature-supported claims,
   recognized interpretations, our particular reading, engineering conveniences,
   unsupported assumptions, and open questions.
4. [Engine experiments](/research/experiments/) — reproducible probes of questionable
   behavior, with inputs, commands, outputs, and the engine revision.
5. [Methodology](/research/methodology/) — how we plan to evaluate the engine
   scientifically, and why software correctness is not the same as philosophical adequacy.
6. [Limitations](/research/limitations/) — the prioritized register of what we found wrong
   or missing, and what to do about it.

## Status and checkpoint

This area is being written incrementally. The current state is tracked here so a future
session can resume without re-deriving it. Anything marked **preliminary** is a working
conclusion that has not yet survived critical review; anything marked **established** has.

- **Bibliography** — seeded from the local research library inventory; bibliographic
  details (editions, translators, page numbers) are being verified against authoritative
  sources. *In progress.*
- **Prior art** — the eight external repositories have been inventoried (URLs and inspected
  commit SHAs recorded); per-project analysis is *in progress*.
- **Traditions** — audits are *in progress*.
- **Engine experiments** — probes of truncation, non-monotonicity, proxy premises, and the
  master/slave core mapping are recorded against revision `46bc6bff…`. *Observed behavior
  established; significance pending critical review.*
- **Methodology** — *in progress.*
- **Limitations** — the register will be written after the prior-art and tradition work
  converges. *Not started.*

### Remaining questions

To be filled in as the work proceeds. See each page for its own open questions.

---

The research library lives outside this repository at `~/Projects/OMResearch/` and is kept
separate from the distributable package. No third-party text is copied into this project;
we cite and point, we do not reproduce.
