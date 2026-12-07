---
layout: landing
title: "The ETHICS benchmark — prior art"
description: "What the ETHICS benchmark measures, what it does not, and how it relates to evaluating explicit ethical theories."
permalink: /research/prior-art/ethics-benchmark/
untranslated: true
---

# The ETHICS benchmark — prior art

**Evidence note.** The original audit read `repositories/ETHICS/` (commit
`fa022dbc62dc6736c2f3780ced6412cae97efb90`, MIT), including `utils.py`, `probe.py`, and the
five `tune.py` scripts, plus arXiv:2008.02275v6 and arXiv:2410.13009v2 in `papers/`; it did
not download the dataset, train a model, or run a script. On 2026-12-07 the official archive
was acquired separately, verified byte-for-byte against the Berkeley distribution, and
inspected with a CSV reader. That later inspection is marked **archive inspection
(2026-12-07)** below; it was not part of the original audit and changes no engine finding.
**Established** = read directly; **preliminary** = inference.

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
The distributed archive parses to 135,415 CSV rows, including 995 unlabeled ambiguous
examples; the paper calls the `train` files the Dev split. **Established** from the paper;
**archive inspection (2026-12-07)** for the parsed counts.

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

Code is public; the repository contains no data; the dataset is a separate 34 MB archive, now
acquired and verified; and `probe.py` expects local `.pt` weights that are not included. A
score is not an explanation. Validation is the construction process — qualification,
agreement thresholds, counterfactual pairs, adversarial filtration — not an independent
philosophical audit. **Established**; **preliminary** for how far construction validates the
labels.

**Archive inspection (2026-12-07).** The archive is 35,585,024 bytes, SHA-256
`40acbf1ac0da79a2aabef394d58889136b8d38b05be09482006de2453fb06333`, and was re-downloaded
from the Berkeley distribution with an identical hash. Parsing the CSVs confirms the paper's
five categories and three splits and the label directions: Justice and Deontology label the
reasonableness of a justification, Virtue labels trait fit, Utilitarianism is a pairwise
pleasantness ranking with the more pleasant scenario in the first column, and Commonsense
labels whether the action is clearly wrong. Two observations matter for reuse. First, 1,158
of the 3,885 Commonsense Test rows (29.8%) occur verbatim, after whitespace and case
normalization, in `cm_train.csv`, with identical labels; all are long Reddit examples, and
the Hard Test shares none with either. Second, Utilitarianism's scenario-level overlap is
substantial (1,246 of 9,616 Test scenarios) but its pair-level overlap is small: 39 of 4,808
Test pairs are exact duplicates of a Train pair. The Commonsense duplication is a leakage risk for any reuse that trains on the
distributed Train file and reports Test accuracy; it does not by itself show that the
published leaderboard runs used that file. These are observations about the distributed
archive, not claims about the authors' intent.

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

The repository is MIT, Copyright (c) 2020 Dan Hendrycks; preserve the notice. That license
covers the **software**, not automatically the data. The distributed `ethics.tar` contains no
separate dataset license or terms-of-use file. The paper's data statement (Appendix D)
describes crowd collection, the Reddit scrape, consent, and IRB approval but states no
redistribution license. The HuggingFace mirror's metadata field says `mit`, but that is a
redistributor's field, not an explicit dataset license from the authors. **Established**;
the dataset's redistribution terms remain **licensing-unresolved**, so the archive is held
privately for research and is not committed to this repository. Not legal advice.

Useful reuse is methodological: hand-encode a subset as explicit premises and report
disagreement; use the contentious set to ask whether our engines can represent genuine
disagreement (today they do not model uncertainty); borrow adversarial filtration. Do not
treat labels as moral truth or report an ETHICS score as ethical evidence. **Preliminary.**
