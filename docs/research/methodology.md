---
layout: landing
title: Methodology
description: "How computational moral philosophy can be evaluated meaningfully: test cases, sensitivity analysis, numerical stability, moral uncertainty, and why software correctness is not philosophical adequacy."
permalink: /research/methodology/
untranslated: true
---

# Methodology

An ethics engine can be tested in two completely different senses, and conflating them is the
central methodological mistake this section exists to prevent.

- **Software correctness:** given these premises and this rule, does the program return the
  value the rule specifies, deterministically, with a stable audit trail?
- **Philosophical adequacy:** is the rule a defensible reading of the tradition, and does the
  verdict track what the tradition would actually say?

The test suite in this repository answers the first question. It cannot answer the second.
Agreement with a dataset does not establish moral truth, and a formally verified
implementation does not establish that the theory it encodes is correct.

## What we can evaluate

This section will treat, with sources, the following:

- **Philosophically motivated test cases**, including counterexamples and adversarial cases
  designed to break an engine's reading rather than confirm it.
- **Sensitivity analysis** — the existing `morals sweep` and `morals compare` commands as
  instruments, and their limits (they are deterministic, test-value-only scans, not
  probability).
- **Semantic-preserving variations** — changing a scenario in ways that should not change the
  verdict, and checking whether the engine agrees.
- **Numerical stability** — where floating-point comparison changes a verdict, as in the
  documented Ethics of Care ordering problem.
- **Cross-engine disagreement** — using the eight verdicts as a diagnostic, not a vote.
- **Moral uncertainty and intertheoretic comparison** — expected choice-worthiness and
  related proposals, and why the runner deliberately does not collapse eight verdicts into
  one.
- **Causal reasoning and responsibility** — what the premises do and do not represent.
- **Formal verification** — what machine-checked properties would and would not establish.
- **Benchmarks and their methodological limits**, including the ETHICS benchmark.
- **Human and expert evaluation** — calibration and its difficulties.

## Status

*Not yet written.* This page will be filled as the research workstream proceeds; the
bibliography and [prior art](/research/prior-art/) pages bracket it.
