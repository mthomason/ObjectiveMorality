---
layout: landing
title: Research
description: "The intellectual foundations of Objective Morality: what the canonical engines encode, how they relate to the philosophical literature, what other computational-ethics projects have done, and where our interpretation is uncertain or wrong."
permalink: /research/
---

# Research

> **0.8 update (2026-12-10).** The canonical profile now evaluates **28 engines**: the original
> eight, corrected from primary literature, and twenty expansion traditions with their own declared
> readings, sources, limitations, and maturity labels. The pages below are the **0.7-era research
> record** for the original eight; they are kept as history, not as a current inventory. Current
> 0.8 pages: [tradition research]({{ '/research/traditions/' | relative_url }}), [case reconstruction]({{ '/research/case-reconstruction/' | relative_url }}),
> [the 0.8 case library]({{ '/research/case-library/' | relative_url }}),
> [maturity]({{ '/maturity/' | relative_url }}), and the [methodology]({{ '/research/methodology/' | relative_url }}). The three-pass AI-assisted
> research, implementation, and criticism are disclosed there; they are not external peer review.

Objective Morality returns eight verdicts from eight ethical traditions in the 0.7 record. The engine is a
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
- Proving the project's name. We do not assume a metaethical conclusion; the tradition audits
  touch realism and anti-realism only where a tradition requires it.
- A claim to moral truth. The engine compares; it does not decide, and neither do these
  notes.

## Reading order

1. [Bibliography](/research/bibliography/) — the sources we inspect, with precise
   identifiers and the revisions of every external repository we examined.
2. [Prior art](/research/prior-art/) — the computational-ethics projects we surveyed and
   what each actually demonstrates.
3. [Traditions](/research/traditions/) — one audit per engine: literature-supported claims,
   recognized interpretations, our particular reading, engineering conveniences,
   unsupported assumptions, known limitations and counterexamples, and open questions.
4. [Engine experiments](/research/experiments/) — reproducible probes of questionable
   behavior, with inputs, commands, outputs, and the engine revision.
5. [Reproduce the experiments](/research/reproduce/) — run the public probes against 0.7.0.
6. [Premise sufficiency](/research/premise-sufficiency/) — which premises each engine needs,
   when a partial set determines a verdict, and why computational sufficiency is not
   philosophical sufficiency.
7. [Analysis semantics](/research/analysis-semantics/) — how to read the sufficiency report:
   verdict versus gloss, declared versus relevant, established versus compatible, finite versus
   symbolic, conditional versus unconditional, counterexample versus incomplete, and profile
   versus consensus.
8. [Agents and MCP](/research/agents-mcp/) — how an agent could use the engine without knowing
   its implementation.
9. [Methodology](/research/methodology/) — how we plan to evaluate the engine
   scientifically, and why software correctness is not the same as philosophical adequacy.
10. [Limitations](/research/limitations/) — the prioritized register of what we found wrong
    or missing, and what to do about it.
11. [Next steps](/research/next-steps/) — prioritized source and tool requests, and open
    questions.

## Status and checkpoint

This workstream is ongoing; this checkpoint records its current state so a future session can
resume. In these pages, **established** means a claim that follows from the inspected source,
a code contract, or a reproduced observation; **preliminary** means an interpretive judgment that
has been through the AI critical review, which is not academic peer review.

- **Bibliography** — written. Inspection status, verified repository revisions, and the
  library's known gaps are recorded. *Complete for this pass.*
- **Prior art** — all eight external repositories analyzed, with pinned SHAs, licenses, and the
  demonstrated-versus-claimed distinction. *Complete for this pass.*
- **Traditions** — all eight engines audited against the available primary texts, the SEP, and
  the code; the Ethics of Care audit is grounded in Noddings 2012, with Gilligan, Held, and
  Tronto absent. *Complete for this pass.*
- **Engine experiments** — probes of truncation, discontinuity, proxy premises, and the
  master/slave core mapping are recorded against revision `46bc6bff…`. *Observed behavior
  established; significance preliminary (AI-reviewed, not peer-reviewed).*
- **Reproduce the experiments** — public probes in `docs/assets/examples/`, executed by
  `generate_docs` and tested. *Complete for this pass.*
- **Premise sufficiency** — engine dependencies, minimal sufficient sets, the
  computational-versus-philosophical distinction, a public probe, bounded and unbounded Z3
  cross-checks, and the 0.6 representational layer. The separate sufficiency report was released in
  0.7.0. *Research pass complete; implementation status updated for the 0.7 release.*
- **Agents and MCP** — a research sketch of the acquisition workflow and the separation of
  responsibilities. *Complete for this pass.*
- **Methodology** — written. *Complete for this pass.*
- **Limitations** — the prioritized register is written. *Complete for this pass.*
- **Next steps** — prioritized source and tool requests. *Complete for this pass.*
- **Library expansion (2026-12-07)** — a bounded acquisition pass added verified editions and
  primary texts for the existing traditions, prospective traditions, and computational research,
  plus the ETHICS archive and 37 new SEP orientation entries. The
  [bibliography](/research/bibliography/) records each item's status, licensing, and what remains
  purchase-only. *Complete for this pass; no engine finding changed.*

### Review status

An AI critical-review pass checked the citations against the primary sources, re-ran
the probes, and challenged the prior-art claims; each round's corrections are recorded in the
branch commits. This is **not
academic peer review**. Findings marked **preliminary** remain this workstream's judgment, not
scholarly consensus. The [limitations register](/research/limitations/) separates what is settled
at the code level from what is interpretive.

### Remaining questions

Most tradition audits end with open questions; the highest-value ones are:

- Which of the eight engines are defensibly described by the tradition's name, and which should
  be relabeled a heuristic until a more faithful model exists?
- Should the shared `GOOD`/`BAD`/`NEUTRAL` scale separate "permitted" from "good"?
- Can the Care truncation be fixed without changing any recorded verdict, and are the Rossian
  threshold and the Utilitarian fallback defects or design choices?
- Which missing capabilities (maxims, distributions, causal structure, credences) are worth the
  representational cost, and in what order?
- Which cross-tradition comparisons remain philosophically meaningful for a selected engine
  subset, now that 0.6 runs profiles with scoped checks and recorded skip reasons?
- Which sufficiency, relevance, and adaptive-acquisition questions remain open after the 0.7
  finite, explicit-model, and audited-symbolic report, without changing the eight philosophical
  rules?

---

The research library lives outside this repository at `~/Projects/OMResearch/` and is kept
separate from the distributable package. No third-party text is copied into this project;
we cite and point, we do not reproduce.
