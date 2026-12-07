---
layout: landing
title: Prior art
description: "What other computational-ethics projects have built, what each actually demonstrates, and how Objective Morality relates to them."
permalink: /research/prior-art/
untranslated: true
---

# Prior art

Computational ethics is not a new field, and Objective Morality is not the first attempt to
put a moral theory into a program. This section surveys the projects we could inspect
directly, records what each one actually demonstrates (as opposed to what its description
claims), and says plainly where Objective Morality sits relative to them.

We did not set out to rank these projects. A project that solves a different problem well is
not inferior to ours. The useful question is narrower: *what can we learn, what can we
legitimately reuse, and what are we doing that nobody else does?*

## What we looked at

| Project | What it is | Judgement model | Relationship to Objective Morality |
| --- | --- | --- | --- |
| [HERA](/research/prior-art/her/) (Python) | Moral planner and explanation engine for robots | Action sequences judged against moral principles; causal agency models | Closest in spirit: many premise-driven scenarios, explanations. Ours compares traditions; theirs plans and explains against one principle or model at a time. |
| [hera2](/research/prior-art/her/) (Prolog) | Prolog reimplementation of HERA principles | Declarative principles (DDE, DNH, humanity) over a domain | A reference for explicit, inspectable rules; an alternative implementation strategy. |
| [causality](/research/prior-art/her/) | Prolog causal-reasoning library | Causal structure behind actions (e.g. Suzy and Billy) | Informs how we model causation and responsibility, which our premises only gesture at. |
| [LogiKEy](/research/prior-art/logikey/) | Logic-pluralistic framework in Isabelle/HOL | Deontic logics and preference logics, machine-checked | Formal verification and logic embeddings; a different foundation than our hand-coded rules. |
| [automatedkantianethics](/research/prior-art/automated-kantian-ethics/) | Isabelle/HOL formalisation of a Kantian test | Dyadic deontic logic and the categorical imperative | Within the projects surveyed here, the most rigorous Kantian formalisation we located; a benchmark for our Kantian engine's rigor. |
| [ETHICS](/research/prior-art/ethics-benchmark/) | Benchmark dataset and probes | Model outputs scored against human labels | Evaluates trained models, not explicit theories; a validation methodology, not a rival engine. |
| [switchyard](/research/prior-art/switchyard/) | Typed, seedable dilemma generator | Scenarios scored against five heuristic, framework-inspired scorers | Reproducible scenario generation; complementary to our fixed bundled cases. |
| [deliberatio](/research/prior-art/deliberatio/) | Browser tool combining theories | Maximising expected choice-worthiness (MacAskill), with an assumed intertheoretic scale | Directly relevant to the moral-uncertainty problem our runner avoids. |

## How to read each analysis

Each project page follows the same checklist: research objective and audience; philosophical
and mathematical foundations; how actions, scenarios, premises, and judgments are
represented; the evaluation algorithm; treatment of uncertainty, disagreement, causality, and
competing obligations; explainability and reproducibility; validation methodology and
datasets; architectural strengths and limitations; relationship to Objective Morality;
licensing and attribution; and opportunities for independent implementation or permitted
reuse.

Every project also appears in the [reproduction status](/research/prior-art/reproduction/)
table, which separates static inspection from upstream-reported and independently reproduced
results. The HERA family has an [execution page](/research/prior-art/her-execution/) recording
the Prolog commands, outputs, and a README divergence; LogiKEy has an
[Isabelle execution page](/research/prior-art/isabelle-execution/) recording a machine-checked
SDL build.

## A note on claims versus demonstrations

Project descriptions say what their authors hope the system does. We record what we could
verify by reading the code and, where noted, running the documented examples, and we separate
the two. Where we did not run something, we say so.

## Licensing

The license recorded for each project is the one present at the inspected commit (see the
[bibliography](/research/bibliography/)). Several projects carry no license file at all,
which means reuse is **not** permitted by default. Nothing here should be read as legal
advice; it is a record of what we saw.
