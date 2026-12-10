---
layout: landing
title: Methodology
description: "How computational moral philosophy can be evaluated meaningfully: test cases, sensitivity analysis, numerical stability, moral uncertainty, and why software correctness is not philosophical adequacy."
permalink: /research/methodology/
untranslated: true
---

# Methodology

An ethics engine can be tested in two different senses; conflating them is the mistake this
page prevents.

- **Software correctness:** given these premises and this rule, does the program return the
  value the rule specifies, deterministically, with a stable audit trail?
- **Philosophical adequacy:** is the rule a defensible reading of the tradition, and does the
  verdict track what the tradition would actually say?

The test suite answers the first, not the second. **A formally verified
implementation does not establish that the theory it encodes is correct, and a
benchmark-passing implementation does not establish it either.** Both show only that a
specification or a label set was met.

**Established** below means the claim follows from the inspected source or code contract;
**preliminary** means an interpretive judgment of this workstream; it has been through the AI
critical review, which is not academic peer review.

## Philosophically motivated cases

A test case is an argument in concrete form. In reflective equilibrium, principles and
considered judgments are revised together; no judgment is established a priori (SEP, "Moral
Epistemology," §5.2, rev. 2024). A suite that only confirms expected verdicts is a regression
suite, not an adequacy test. Counterexamples and adversarial cases are the point: paired cases
differing in one morally salient premise, such as the trolley pair, ask whether
the verdict changes for the tradition's reason. Tolmeijer et al. warn that examples give only
"a first indication" and cannot cover all possible situations (arXiv:2001.07573v2, §5.3.3,
p. 132:15); Nallur finds "no generally accepted test cases" (arXiv:2009.00335v1, p. 17).
**Established:** the bundled cases are regression fixtures, not evidence of fidelity.
**Preliminary:** the probative suite pairs cases by one changed premise and includes
proxy-exposing cases.

## Sensitivity analysis and its limits

`morals sweep` varies one scalar premise and reports verdicts, transitions, and stable runs;
`morals compare` reports premise differences and verdict changes. **Established (code
contract):** a sweep is deterministic and observes stability only across tested values
(`stability_scope: tested_values_only`). It is not a probability. A transition is an observed
difference, not a causal claim. Only integers, booleans, and enums can be swept; runs are
capped at 5,000 evaluations. A comparison never names one changed premise as the cause, because
several may change (`morals/adapters/sweep.py`; `morals/adapters/comparison.py`). It locates
boundaries and brittle weights. **Preliminary:** report the tested domain with every stability
claim.

## Semantic-preserving variations

A semantic-preserving variation changes presentation while leaving the morally relevant facts
unchanged. The verdict should not change — but only for engines whose input did not. A missing
optional field and its explicit default are the same premise; no engine reads the case label.
Rewriting `action_description` is not semantic-preserving for Ethics of Care, which reads
care-related keywords (`morals/philosophy/traditions/ethics_of_care.py`;
`docs/reference.md`). **Established:** comparison uses effective premises, so a missing optional
field and an explicit default compare equal (`morals/adapters/comparison.py`).
**Preliminary:** state per-engine expectations in advance; a change when no input changed
reveals a leak or a failed variation.

## Numerical stability

Ethics of Care's `_evaluate_relationship_impact()` adds floating-point relationship weights in
list order, then truncates. Reordering the same set of relationships can change the score at a
boundary and flip the verdict (`docs/reference.md`, "Limitations and non-goals").
**Established:** this is an implementation artifact, not a claim that order carries moral
weight. The philosophical model says order is irrelevant; the computational model says it can
matter. Comparison preserves order and reports it faithfully. Do not
read the artifact as a moral finding; the fixture pins current behavior until a documented,
tested change.

## Cross-engine disagreement as a diagnostic

The runner performs four checks: Kantian–Contractualist, Utilitarian–Rawlsian,
Virtue–Care, and Rossian (`morals/philosophy/runner.py`). These are heuristics. A divergence may
be theoretical disagreement, under-specified premises, a wrong reading, or a bug.
**Established:** the runner does not vote, average, or resolve; batch output reports a
plurality but calls its display order "never a tie-break" (`morals/adapters/batch.py`).
**Preliminary:** consistency notes are hypotheses, not findings; frequent firing may reveal a
shared modelling assumption.

## Moral uncertainty and intertheoretic comparison

The canonical profile returns twenty-eight verdicts and deliberately does not
collapse them into one (`docs/reference.md`). Collapsing requires a common scale and
a decision rule. MacAskill,
Bykvist, and Ord defend maximizing expected choice-worthiness when theories are interval-scale
measurable and intertheoretically comparable (*Moral Uncertainty*, Oxford University Press,
2020, ch. 2). They address merely ordinal theories and intertheoretic comparisons, propose a
Borda-style rule, and record critics who call comparison fatal (ch. 3, pp. 57–58, 73).
**Established:** expected choice-worthiness has substantive preconditions, and intertheoretic
comparison is contested. **Preliminary:** abstention suits a comparison tool.
Twenty-eight verdicts are not probabilities or a parliament; they are inputs to a
provider's policy, and the provider owns the decision rule.

## Causal reasoning and responsibility

The premises are a summary, not a causal model: utility, flourishing, impacts, trust, duties,
virtues, and prose (`morals/philosophy/premises.py`). There is no directed acyclic graph,
counterfactual, probability, or causal attribution; the application supplies the facts. The
engine judges an action under a description, not culpability, foreseeability, or causal
contribution. HERA contrasts: its causal agency models are boolean directed acyclic graphs, and
its principles distinguish intended means from foreseen side effects (Lindner, Bentzen, and
Nebel, IROS 2017, §II–III). **Established:** these premises contain no causal graph.
**Preliminary:** responsibility claims should be limited to what the premises represent; adding
causal structure would change which questions the engine can answer.

## Formal verification

Machine-checking proves theorems, consistency, or models relative to a formalization; not
fidelity to a tradition, nor moral correctness. Tolmeijer et al. put it sharply: the proof
approach "assumes that a correct specification exists a priori and is widely accepted"
(arXiv:2001.07573v2, §5.3.2, p. 132:14). Nallur adds that model checking assumes one foreseen
context and plan (arXiv:2009.00335v1, p. 7). Formalization is substantive: the SEP entry on
deontic logic records that Chisholm's puzzle cannot be faithfully represented in standard
deontic logic, and that Ross's paradox exposes an unwelcome inference (SEP, "Deontic Logic,"
§4.1 and §6.3, rev. 2026). LogiKEy shows the constructive side: logics, theories, and examples vary while
theorem provers and model finders check results (arXiv:1903.10187v6, §1.3, p. 6).
**Established:** verification establishes results relative to a formalization.
**Preliminary:** it is most valuable for making the Kantian and Rossian rules explicit, not as
a certificate that either is correct.

## Benchmarks and their limits

The ETHICS benchmark asks language models to predict human judgments across justice,
well-being, duties, virtues, and commonsense morality (arXiv:2008.02275v6, pp. 1, 6). It
measures accuracy against labels, not theoretical adequacy. Its authors note English-speaking
annotators, avoidance of divisive topics, and cross-cultural disagreement (Indian annotators
scored 93.9% on Commonsense Morality, pp. 6, 9). Hancox-Li and Blili-Hamelin sampled 100 prompts
per theory category: deontology prompts test rule-following, utilitarianism pleasantness, and
virtue trait identification; they report 19% label disagreement on utilitarianism pairs, 18% of
deontology prompts answerable from physical impossibility, and 17%/8% needing more context
(arXiv:2410.13009v2, §§3–4, p. 2). **Established:** a score measures label agreement, not ethical
adequacy. **Preliminary:** failure informs; success is not a certificate, and a benchmark is
useful only when its construct is stated and labels audited.

## Human and expert evaluation

Human evaluation is no escape. Tolmeijer et al.: non-expert ground truth risks moral
parochialism; expert ground truth faces deep disagreement and contestable expertise; law is
silent on much of everyday morality (arXiv:2001.07573v2, §5.3.1, p. 132:14). Krah and Tröschel
find most agents evaluated only informally, and none tested against expert opinion, non-expert
opinion, or law (*AI and Ethics* 6:157, 2026, §5.2.3, §5.3.2).
**Established:** expert judgment is not a gold standard. **Preliminary:** blinded,
pre-registered review that reports disagreement, keeping "is this the tradition's reading?"
separate from "is this morally right?"

## Reproducibility

Each evaluation document echoes the effective premises, package version, and a SHA-256 engine
revision; a replication recipe records the command, inputs, revision, and outputs. Audit records
add request ID, timestamp, policy version, authorization evidence, verdicts, and decision. Replay
compares the verdicts, the provider decision, the package version, the engine revision, and the
policy version; it does not verify the request ID or timestamp
(`morals/adapters/sweep.py`, `morals/adapters/comparison.py`,
`morals/adapters/batch.py`, `morals/application/guardrail.py`). **Established:** a successful
replay shows the recorded premises reproduce the recorded outputs under current versions. It
does not prove provenance: a changed premise can yield the same verdict, and an
output-preserving edit passes; use an append-only or signed store
(`docs/reference.md`). **Preliminary:** reproducibility is necessary
but not sufficient; a reproducible wrong answer is still wrong.

## What would count as progress

Progress would look like a public suite of paired and adversarial cases with stated
expectations and known failures; invariance tests with per-engine expectations; sensitivity
maps reporting tested domains; tested cross-engine notes; formalizations stating what was
proved; expert review reporting disagreement; and a replication recipe of inputs, commands,
revision, and outputs. **Preliminary:** none establishes the theory; together they make the gap
visible.

Sources: [bibliography](/research/bibliography/); known defects:
[limitations](/research/limitations/).
