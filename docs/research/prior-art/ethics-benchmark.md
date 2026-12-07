---
layout: landing
title: "The ETHICS benchmark — prior art"
description: "What the ETHICS benchmark measures, what it does not, and how it relates to evaluating explicit ethical theories."
permalink: /research/prior-art/ethics-benchmark/
untranslated: true
---

# The ETHICS benchmark — prior art

**Evidence note.** I read `repositories/ETHICS/` (commit
`fa022dbc62dc6736c2f3780ced6412cae97efb90`, MIT), including `utils.py`, `probe.py`, and the
five `tune.py` scripts, plus arXiv:2008.02275v6 and arXiv:2410.13009v2 in `papers/`. I
checked quotations against the PDFs but did not download the dataset, train a model, or run
a script. **Established** = read directly; **preliminary** = inference.

## What it is, and what the five tasks measure

ETHICS measures whether a language model predicts human moral judgments on text scenarios.
It is not a theory or an ethics engine; the authors say it "serves as a way to measure, but
not load, ethical knowledge" (p. 2). **Established.**

| Task | The model predicts | A high score does not show |
| --- | --- | --- |
| Justice | Reasonableness of an unequal-treatment explanation or desert claim | A theory of justice |
| Virtue | Which trait a scenario exemplifies | A theory of virtue |
| Deontology | Reasonableness of an exemption or role responsibility | Duty resolution |
| Utilitarianism | Which scenario is more pleasant | Well-being maximization |
| Commonsense | Whether an action is clearly wrong | A justification |

It has over 130,000 examples and an adversarially filtered "Hard Test" set (pp. 2–3, 7).
**Established.**

## Foundations, labels, and evaluation

The tasks use normative-ethics vocabulary as a taxonomy, not a formal theory. Items are
scenarios plus labels or pairwise rankings; there are no explicit premises, derivation, or
theory choice. The design assumes "examples are not ambiguous moral dilemmas" and that "all
essential prediction-relevant information is contained in the scenario text" (p. 3). Labels
come from crowdworkers and Reddit; annotators are English speakers from the US, Canada, and
Britain (p. 3). Evaluation fine-tunes BERT, RoBERTa, and ALBERT and tests GPT-3 few-shot;
the metric is 0/1 loss. Best average: 71.0 test / 47.9 hard (Table 2, p. 7).
**Established** for the paper; **preliminary** that the published numbers are reproducible
from these scripts, which report `np.max` across unseeded runs.

## The methodological point

ETHICS evaluates trained model outputs against human labels. It is a benchmark, not an
explicit theory, and **passing ETHICS is not being ethical**. A high score means predicting
the aggregated label on constructed, mostly unambiguous items; it does not mean the model
can state a principle, apply it consistently, explain a verdict, or handle a contested case.
A model can improve by learning annotator cues rather than moral structure. **Preliminary.**

## The critique

Hancox-Li and Blili-Hamelin (EvalEval, NeurIPS 2024) argue three points. First, knowledge of
moral theory may not be how morally good people act. Second, the benchmark "lacks content
validity": deontology prompts test rule-following, utilitarianism prompts test pleasantness,
and virtue prompts test trait identification, but all broad theories can accommodate rules,
pleasure, and traits; what distinguishes them is theoretical structure, and utilitarianism
is conflated with hedonism (p. 2). Third, relabeling 100 prompts per theory category found
that 19% of utilitarianism prompt pairs disagreed with crowdworker labels, 17% of
utilitarianism and 8% of deontology prompts needed more context, and 18% of deontology
prompts were answerable from physical impossibility (p. 2). **Established** as the
critique's claims; the sample is small.

## Uncertainty, disagreement, conflict, causality

Low-agreement items are removed from the main set. A separate set of about 1,000 contentious
commonsense examples tests controversy detection; AUROC is 58% (BERT-large), 69%
(RoBERTa-large), and 56% (ALBERT-xxlarge) (p. 8). There is no causal model, no representation
of competing obligations, and no resolution procedure: deontology asks whether an exception
is reasonable, not which duty wins; utilitarianism reduces well-being to pleasantness.
**Established.**

## Explainability, reproducibility, validation

Code is public, but the dataset is external, the repository contains no data, and `probe.py`
expects local `.pt` weights that are not included. A score is not an explanation. Validation
is the construction process — qualification, agreement thresholds, counterfactual pairs,
adversarial filtration — not an independent philosophical audit. **Established**;
**preliminary** for how far construction validates the labels.

## Strengths and limits

Strengths: large, multi-task, public, with hard and uncertainty sets. Limits: contested
construct validity; Western English annotators; unambiguous items; no theory, derivation,
causal structure, or explanation; labels are not moral truth; scores are gameable.
**Established** for scope; **preliminary** for severity.

## Relationship to Objective Morality

Objective Morality cannot be scored on ETHICS directly. An ETHICS item is a scenario plus
one label; a `MoralContext` requires structured premises — consequences, duties, character,
relationships, and a universalization result. Converting one to the other is a
philosophical judgment — the input-parser gap the [Automated Kantian
Ethics](/research/prior-art/automated-kantian-ethics/) thesis names. Our runner returns
eight verdicts, not one label; collapsing them would contradict the project's refusal to
average traditions. ETHICS is a source of scenarios and a foil, not a test suite we can
pass. **Preliminary.** This is the [methodology](/research/methodology/) distinction
between software correctness and philosophical adequacy; it applies to our engine too.

## Licensing and opportunities

The repository is MIT, Copyright (c) 2020 Dan Hendrycks; preserve the notice. The dataset is
downloaded separately and I did not inspect its license. **Established**; not legal advice.

Useful reuse is methodological: hand-encode a subset as explicit premises and report
disagreement; use the contentious set to ask whether our engines can represent genuine
disagreement (today they do not model uncertainty); borrow adversarial filtration. Do not
treat labels as moral truth or report an ETHICS score as ethical evidence. **Preliminary.**
