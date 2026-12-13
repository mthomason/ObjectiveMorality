---
layout: landing
title: "Project reference"
description: "Every part of Objective Morality: architecture, the canonical engine profile, the keyed case document, statuses, reports, JSON, CLI, extension points, limitations, and audit replay."
permalink: /reference/
---

# Project reference

This page explains the whole project. It is the page to read when you need to know what a field means, which model reads it, how a verdict is produced, or where to change something. It assumes you can read Python but not that you have seen this repository before.

## Contents

- [What this project is](#what-this-project-is)
- [Design principles](#design-principles)
- [Repository map](#repository-map)
- [Execution flow](#execution-flow)
- [The canonical engine profile](#the-canonical-engine-profile)
- [The case document](#the-case-document)
- [The runner and decision statuses](#the-runner-and-decision-statuses)
- [Reports](#reports)
- [JSON format and document families](#json-format-and-document-families)
- [CLI](#cli)
- [Scripts and generated docs](#scripts-and-generated-docs)
- [Packaging and Python API](#packaging-and-python-api)
- [Extension points](#extension-points)
- [Limitations and non-goals](#limitations-and-non-goals)
- [Audit-trail recipe: historical records and re-evaluation](#audit-trail-recipe-historical-records-and-re-evaluation)
- [Glossary](#glossary)

## What this project is

Objective Morality has two goals.

1. **Make moral disagreement testable.** Different traditions often converge on a particular case for different reasons. This project makes twenty-eight traditions evaluate the same explicit premises, so a student can ask where they converge and which assumption accounts for a disagreement. The canonical registry holds one implementation per tradition.
2. **Give an AI provider something to point at.** An application can call the engine before an assistant answers or acts, apply its own policy to the verdicts, and keep an audit record of the premises, the judgments, the engine version, the engine revision, the policy version, and the decision. A reviewer can then replay the record and separate "the engine judged this" from "the provider chose this."

The engine returns every selected engine's own verdict. It does not average the verdicts into one answer and does not elect a winner. The `GOOD`/`BAD`/`NEUTRAL` value is a lossy comparison projection, never a consensus.

"Objective" here does not mean that the engine discovers a single moral truth. It means the inputs are explicit, the rules are deterministic and inspectable, and two people can reproduce the same comparison.

## Design principles

- **Explicit premises.** Each engine reads only the premise keys its contract declares. Case authors supply the facts, predictions, intentions, and institutional judgments; the engine does not infer them from prose. The corrected Ethics of Care engine also does not parse the action description.
- **Absence is unknown.** A keyed case carries only what the caller assessed. A missing key is unknown, not zero, false, or neutral. The loader never substitutes a default.
- **Deterministic and offline.** Given the same case document, selected profile, and engine revision, the verdicts are the same. There is no network call, hidden model call, or randomness.
- **Independent traditions.** Each engine has its own question, verdict vocabulary, and rule. The runner compares them rather than merging them.
- **Comparison over consensus.** Agreement is information; disagreement is also information. The report states the comparison projection and its lossiness instead of treating agreement as correctness.
- **Auditable records.** An audit record keeps the premises, selected profile, statuses, verdicts, versions, and decision so a third party can re-evaluate or replay them.
- **Human judgment stays visible.** The interpretations, ordinal degrees, proxy choices, case selection, and release policy are choices. The documentation says so.

## Repository map

```text
ObjectiveMorality/
├── morals/                        The engine package
│   ├── README.md                  Package navigation and reading order
│   ├── __init__.py                Public API re-exports
│   ├── _version.py                Runtime version (keep in sync with pyproject.toml)
│   ├── philosophy/                The coded philosophy: no I/O, no provider policy
│   │   ├── premises.py            Legacy complete-case dataclasses and shared enums
│   │   ├── values.py              Legacy verdict types and the core projection
│   │   ├── engine.py              EngineDecision, DecisionStatus, MoralEngine
│   │   ├── contracts.py           Premise definitions, engine contracts, profile composition
│   │   ├── canonical.py           The 28-engine canonical registry
│   │   ├── expanded_registry.py   The 0.8 alias for the canonical registry
│   │   ├── assessment.py          AssessedCase and the exact/constrained/inapplicable entries
│   │   ├── consistency.py         Scoped cross-engine checks and skip records
│   │   ├── runner.py              Selection and the single run_case evaluation core
│   │   └── traditions/            One file per ethical tradition
│   ├── application/
│   │   ├── evaluation_report.py   One authoritative report and its text/Markdown/JSON forms
│   │   ├── agent_authoring.py     JSON-compatible guided-authoring protocol for non-terminal clients
│   │   ├── authoring.py           The interactive session, question planning, and case assembly
│   │   ├── guidance.py            Plain-language labels and descriptions for premises and enums
│   │   └── guardrail.py           Authorization policy, audit records, replay
│   ├── adapters/
│   │   ├── case_document.py       Keyed-premise case document parser and schema
│   │   ├── case_conversion.py     Complete-case to keyed-document migration helper
│   │   ├── keyed.py               Shared keyed comparison/sweep/batch helpers
│   │   ├── comparison.py          Versioned comparison documents (complete, selected, keyed)
│   │   ├── sweep.py               Versioned sweep documents (complete, selected, keyed)
│   │   ├── batch.py               Versioned batch documents (complete, selected, keyed)
│   │   ├── results.py             Complete and profile result documents
│   │   ├── sufficiency*.py        The 0.7 sufficiency analysis and its document
│   │   ├── serialization.py       Legacy complete-case save/load manager
│   │   ├── schema.py              Legacy complete-case JSON Schema and validator
│   │   └── revision.py            Deterministic engine source revision
│   ├── data/                      Bundled keyed cases and the public catalog
│   ├── cli/                       One-shot CLI, presentation, and the demo
│   ├── __main__.py                `python3 -m morals`
│   └── py.typed                   Typed-package marker
├── integrations/                  Agent launch specification, shared skills, and the MCP server
│   ├── mcp/                       The independent objective-morality-mcp distribution
│   ├── mcp_launcher/              Private-environment launcher and hash-pinned lock
│   └── workflows/skills/          Shared demo, interview, and what-if skills
├── plugins/                       Generated native plugin directories
│   └── objective-morality/mcp/    Generated MCP bundle for the Claude Code plugin
├── .claude-plugin/                Claude Code marketplace index
├── .vscode/mcp.json               Standalone VS Code MCP fallback
├── server.json                    Published MCP Registry metadata
├── scripts/                       Generators, checks, and the replay CLI
├── docs/                          Jekyll site
├── tests/                         Pytest suite and regression fixtures
├── AGENTS.md                      Engineering standards for humans and agents
├── CLAUDE.md                      Imports AGENTS.md
├── pyproject.toml                 Packaging, ruff, mypy, pytest configuration
├── LICENSE                        MIT
├── CHANGELOG.md                   Development milestones and release notes
└── RELEASING.md                   Maintainer release procedure and versioning policy
```

Dependencies point inward: `cli/` and `application/` depend on `philosophy/`; `adapters/` depends on `philosophy/`; `philosophy/` imports nothing outside its folder. Consumers import from the package root, `from morals import ...`.

## Execution flow

```text
keyed case document, complete case, or assessment document
  → parse_case_document / load_assessment_document / AssessedCase.from_context
  → AssessedCase (exact, constrained, inapplicable, or absent entries)
  → MoralEngineRunner.run_case(action, assessed_case)
  → one EngineDecision per selected engine (determined or undetermined)
  → ProfileResult
  → build_evaluation_report → EvaluationReport
  → text (summary/standard/verbose), Markdown (same levels), or versioned JSON
  → optional keyed comparison, sweep, batch, or audit record → replay
```

`run_engines(action, context)` is the legacy complete-case adapter. It calls the same `run_case` core through an all-exact conversion and returns the version-1 dictionary keyed by display name.

## The canonical engine profile

The canonical registry in `morals/philosophy/canonical.py` is the default registry. It holds twenty-eight engines in a stable public order. Each engine appears once. Eight were corrected in the 0.8 research pass; twenty are first-pass implementations with their own declared readings and public limitation statements. "First pass" is a maturity statement, not a claim that the tradition is exhausted by the rule.

`morals engines` prints the live identities, contract versions, premise counts, implementation IDs, and verdict values. The generated inventory below comes from the same registry:

{% include generated/engine-inventory.md %}

### Profile order and identities

| # | Engine ID | Display name | Verdict vocabulary | Premises |
| --- | --- | --- | --- | --- |
| 1 | `kantian` | Kantian | Impermissible perfect duty, Impermissible imperfect duty, Obligatory from duty, Obligatory without moral worth, Permissible from duty, Permissible from inclination | 6 |
| 2 | `utilitarian` | Utilitarian | Optimal, Tied optimal, Trivially optimal, Suboptimal, Undetermined | 5 |
| 3 | `aristotelian` | Aristotelian | Virtuous, Continent, Incontinent, Vicious, Not assessed | 6 |
| 4 | `contractualist` | Contractualist | Justifiable, Unjustifiable, Undetermined, Not applicable | 9 |
| 5 | `rossian` | Rossian | Not overridden, Prima facie overridden, Judgment required, Insufficient information | 4 |
| 6 | `nietzschean` | Nietzschean | Noble valuation, Slave valuation, Mixed valuation, Undiagnosed | 7 |
| 7 | `ethics_of_care` | Ethics of Care | Caring, Uncaring, Neutral, Insufficient information | 3 |
| 8 | `rawlsian` | Rawlsian | Just basic structure, Violates equal basic liberties, Violates fair value of political liberties, Violates fair equality of opportunity, Violates difference principle | 5 |
| 9 | `buddhist` | Buddhist | Skillful, Mixed, Unskillful, Undetermined | 5 |
| 10 | `confucian` | Confucian | Exemplary, Ritualistic, Unrefined, Petty, Unfilial, Public duty violated, Ungraded care, Unformed | 6 |
| 11 | `mohist` | Mohist | Right, Partial care, Unestablished, No benefit, Harmful, Group harm, Exclusionary, Aggressive war | 6 |
| 12 | `natural_law` | Natural Law | Ordinate, Indifferent, Licit side effect, Disordered object, Disordered intention, Disordered means, Disordered circumstances | 6 |
| 13 | `stoic` | Stoic | Right action, Appropriate action, Wrong action, Outside control | 6 |
| 14 | `ubuntu` | Ubuntu | Harmonious, Goodwill without identity, Identity without goodwill, Costly harmony, Harms flourishing, Discordant, Violates recognition, Relationally idle | 4 |
| 15 | `divine_command` | Divine Command (Adams) | Obligatory, Wrong, Permitted, Supererogatory, Not binding, Conflict, Undetermined | 7 |
| 16 | `existentialist` | Existentialist (Beauvoir/Sartre) | Freedom affirmed, Freedom denied, Ambiguous, Undetermined | 6 |
| 17 | `islamic_ethics` | Islamic (Ashʿarī) | Obligatory, Recommended, Permitted, Disapproved, Forbidden, Interpretive conflict, Undetermined | 3 |
| 18 | `jewish_ethics` | Jewish (Maimonidean) | Body and soul, Body only, Soul only, Body against soul, Soul against body, Neither, Harmful, Conventional detail, Violates prohibition, Conflict, Undetermined | 4 |
| 19 | `bhagavad_gita` | Bhagavad Gītā (Nishkama Karma) | Dharma fulfilled, Dharma fulfilled for world, Dharma neglected, Attached action, Dharma conflict, Undetermined | 6 |
| 20 | `jain` | Jain (Ahimsa) | Careful nonharm, Careless action, Graded harm, Careless harm, Violent intention, Vow violation, Perspective undetermined | 9 |
| 21 | `daoist` | Daoist (Wuwei/Ziran) | Effortless responsiveness, Contrived action, Coercive action, Perspective undetermined | 7 |
| 22 | `pragmatist` | Pragmatist (Dewey) | Warranted experiment, Unreflective habit, Dogmatic fixation, Inquiry foreclosed, Plural demands unresolved, Inquiry incomplete, No problem | 8 |
| 23 | `capabilities` | Capabilities (Nussbaum) | Meets threshold, Falls short, Partially meets, Incomparable, Not applicable, Undetermined | 5 |
| 24 | `rights_based` | Rights (Hohfeldian) | Rights respected, Rights infringed justified, Rights violated, Rights conflict, Rights prioritized, Not applicable, Undetermined | 13 |
| 25 | `discourse_ethics` | Discourse Ethics (Habermas) | Discursively justified, Discursively unjustified, Discourse conditions unmet, Justification underdetermined, Application uncertain, No normative claim | 10 |
| 26 | `moral_sentimentalism` | Sentimentalism (Humean) | Approved, Approved as artificial, Disapproved, Mixed, Undetermined | 6 |
| 27 | `environmental_ethics` | Environmental (Leopold) | Preserves integrity, Partially preserves, Harms integrity, Mixed, Not applicable, Undetermined | 6 |
| 28 | `epicurean` | Epicurean | Choiceworthy, Unchoiceworthy, Unjust but secure, Neutral, Undetermined | 8 |

The current profile composes 175 distinct premise definitions across these 28 contracts. The number is computed from the live engines; it is not a frozen promise. A tradition-specific verdict is always authoritative. Its `to_core()` mapping is a comparison projection, and a determined engine can project to `NEUTRAL` even though its own verdict is substantive (for example, a Kantian action permitted but done from inclination). `UNDETERMINED` and scope findings are also not claims of neutrality.

The engine sections below state the implemented interpretation, the premises a case must assess, the rule, the verdicts, the known limits, and the principal sources. The research pages under `docs/research/traditions/` record exactly what was inspected, what was read through a secondary source, and what remains an acquisition gap. A source named here does not imply that the engine reproduces the whole tradition.

### Kantian

**Question:** Could everyone act on this maxim without contradiction, and does the action treat humanity as an end?

**Implemented reading:** the two formulations of the categorical imperative are kept distinct. The Formula of Universal Law tests a contradiction in conception (perfect duty) and a contradiction in the will (imperfect duty). The Formula of Humanity tests using humanity merely as a means (perfect duty) and adopting humanity's obligatory ends (imperfect duty). A maxim that fails either formulation fails duty; the first failure found decides whether the duty is perfect or imperfect. The two formulations are treated as convergent in practice, not analytically identical. The case supplies facts about the maxim and its tests, not the verdict.

**Premises:** `kantian.maxim_fails_conception`, `kantian.maxim_fails_will`, `kantian.omission_fails_conception`, `kantian.humanity_used_merely_as_means`, `kantian.humanity_end_adopted`, `kantian.motive`.

**Rule:** a contradiction in conception or using humanity merely as a means yields `IMPERMISSIBLE_PERFECT_DUTY`. Otherwise, if universalizing the omission fails conception, the action is required: `OBLIGATORY_FROM_DUTY` when the motive is duty, `OBLIGATORY_WITHOUT_MORAL_WORTH` otherwise. Otherwise a contradiction in will or a failure to adopt humanity's ends yields `IMPERMISSIBLE_IMPERFECT_DUTY`. Otherwise the action is permitted, with moral worth only when the motive is duty.

**Core projection:** both impermissible members are `BAD`; the two obligatory members and `PERMISSIBLE_FROM_DUTY` are `GOOD`; `PERMISSIBLE_FROM_INCLINATION` is `NEUTRAL`, because legality without moral worth is not the same Kantian judgment as acting from duty.

**Limitations:** the engine does not resolve genuine conflicts between perfect duties, cannot infer a maxim from an action description, and depends on the case author's universalization and humanity judgments. A complete `MoralContext` supplies only the old two-boolean compatibility contract, so the canonical six-premise Kantian engine is undetermined on it.

**Sources:** Kant, *Groundwork of the Metaphysics of Morals*, with the formulations and examples cited in the module and research page. The research page records the editions inspected.

### Utilitarian

**Question:** Is this act at least as good as every incompatible feasible alternative, under the declared value theory and aggregation rule?

**Implemented reading:** maximizing act utilitarianism over a supplied comparison set. The act is right when its total net good is at least as great as that of every incompatible feasible alternative available on the occasion; it is not judged by the sign of its own utility. A negative act can be optimal when every alternative is worse, and a positive act can be suboptimal when a better alternative exists.

**Premises:** `consequences.net_utility` (the act's total net good), `utilitarian.alternative_utilities`, `utilitarian.comparison_completeness`, `utilitarian.value_theory`, `utilitarian.aggregation_rule`.

**Rule:** an `UNSPECIFIED` comparison set is undetermined. With no alternatives, `COMPLETE` yields `OPTIMAL` and a partial or unspecified set yields `UNDETERMINED`. With alternatives, a lower act value than the best alternative yields `SUBOPTIMAL`; a tie under `COMPLETE` yields `TIED_OPTIMAL`; equality or a higher value under `COMPLETE` yields `OPTIMAL`; and a partial list that the act matches can still hide a better unlisted alternative, so it yields `UNDETERMINED`.

**Core projection:** optimal and tied optimal are `GOOD`; suboptimal is `BAD`; undetermined is `NEUTRAL` with a gloss that says optimality is not established.

**Limitations:** the engine does not measure utility, aggregate persons, or discover alternatives. The case author supplies the integers and states whether the list is complete. A false `COMPLETE` cannot be detected. Value theory and aggregation are declarations, not conversions.

**Sources:** Mill, *Utilitarianism*, ch. 2; Sidgwick, *The Methods of Ethics*, IV.1 §2; SEP "Consequentialism" §1, as recorded on the research page.

### Aristotelian

**Question:** What does this action, and the disposition it expresses on this occasion, say about the agent's character?

**Implemented reading:** two judgments are kept separate: the action's quality relative to the mean (`NOBLE`, `BASE`, `MIXED`, `UNDETERMINED`) and the agent's character state (`VIRTUOUS`, `CONTINENT`, `INCONTINENT`, `VICIOUS`, `NOT_ASSESSED`). The case author supplies the phronimos's judgment that the action is in the mean, the excess, or the deficiency, plus the agent's knowledge, choice for the action's own sake, stable disposition, and desire alignment. The engine does not compute the mean, practical wisdom, or habituation.

**Premises:** `aristotelian.action_mean`, `aristotelian.knowledge`, `aristotelian.coercion`, `aristotelian.for_its_own_sake`, `aristotelian.stable_disposition`, `aristotelian.desire_alignment`.

**Rule:** a mixed or unspecified relation to the mean, missing knowledge of particulars, coercion, or an unspecified desire relation yields `NOT_ASSESSED`. A mean action with opposed desire is `CONTINENT`; a mean action with aligned desire, choice for its own sake, and stable disposition is `VIRTUOUS`; a mean action missing those conditions is not assessed. An excess or deficiency with opposed desire is `INCONTINENT`; with aligned desire, choice for its own sake, and stable disposition it is `VICIOUS`; otherwise it is not assessed. `evaluate_aristotelian_case()` returns the action quality alongside the character state; the runner carries the character state.

**Core projection:** virtue and continence are `GOOD`; incontinence and vice are `BAD`; `NOT_ASSESSED` is `NEUTRAL` because it is not a moral status.

**Limitations:** one occasion is not a whole life; natural virtue, habituation, and luck can produce the same surface act without the settled state; the action quality is supplied by the assessor, not derived from outcomes.

**Sources:** Aristotle, *Nicomachean Ethics* II.4, II.6, III.2, VI.13, VII.1, VII.8, and SEP "Aristotle's Ethics" (Kraut), as recorded on the research page.

### Contractualist

**Question:** Could any person with standing reasonably reject the principle that permits this act, compared with the best alternative principle?

**Implemented reading:** Scanlon's contractualism and the simplified Complaint Model. The engine compares each standing personal complaint against the strongest complaint under the alternative. It never sums burdens across persons; a thousand small costs do not together outweigh one great cost.

**Premises:** `contractualist.principle`, `contractualist.alternative_principle`, `contractualist.objection_burdens`, `contractualist.alternative_burdens`, `contractualist.standing`, `contractualist.informed`, `contractualist.unforced`, `contractualist.general`.

**Rule:** if the agreement is not informed, unforced, and general, the verdict is `NOT_APPLICABLE`. Blank principles, empty or mismatched burden lists, negative burdens, or no person with standing yield `UNDETERMINED`. Otherwise, if any standing person's burden under the principle exceeds the strongest alternative burden, the verdict is `UNJUSTIFIABLE`; otherwise `JUSTIFIABLE`. Equality is not enough to reject.

**Core projection:** justifiable is `GOOD`; unjustifiable is `BAD`; undetermined and not applicable are `NEUTRAL` because no justifiability verdict was reached.

**Limitations:** the engine does not generate principles, search alternatives, verify feasibility, or measure burdens. It has no agent-blame verdict and does not implement Gauthier's contractarian bargaining.

**Sources:** Scanlon, *What We Owe to Each Other*, pp. 153, 229-230; Scanlon, "Contractualism and Utilitarianism," p. 110; SEP "Contractualism" §3.1, as recorded on the research page.

### Rossian

**Question:** Which prima facie duties does the action uphold or violate, and can the listed tendencies be ranked without case judgment?

**Implemented reading:** an ordinal partial order over prima facie duties, not cardinal weights. Non-maleficence is weightier than beneficence at an equal or higher degree; fidelity, reparation, and gratitude (the perfect obligations) are weightier than beneficence or self-improvement at an equal or higher degree; the same duty at a higher degree is weightier. Every other cross-duty comparison is unranked. The engine returns prima facie status only; it does not compare every act open to the agent, so it does not assert all-things-considered actual duty.

**Premises:** `duty_assessment.duties_upheld`, `duty_assessment.duties_violated`, `rossian.upheld_degrees`, `rossian.violated_degrees`. Each listed duty needs a `SLIGHT`, `MODERATE`, or `SERIOUS` degree.

**Rule:** a missing degree or an empty duty assessment yields `INSUFFICIENT_INFORMATION`. No violated duties yields `NOT_OVERRIDDEN`; no upheld duties yields `PRIMA_FACIE_OVERRIDDEN`. Otherwise, if every violated tendency is weightier than every upheld tendency, the verdict is `PRIMA_FACIE_OVERRIDDEN`; if every upheld tendency is weightier, `NOT_OVERRIDDEN`; if any comparison is unranked, `JUDGMENT_REQUIRED`.

**Core projection:** not overridden is `GOOD`; prima facie overridden is `BAD`; judgment required and insufficient information are `NEUTRAL` because no prima facie verdict was derived.

**Limitations:** the three degrees are a coarse modeling device, not Ross's own scale. The engine does not resolve an unranked conflict; it reports that judgment is required. The old cardinal-weight rule remains only as an unregistered compatibility class.

**Sources:** Ross, *The Right and the Good*, pp. 21-22 and 41-42, as recorded on the research page.

### Nietzschean

**Question:** What type of valuation does this action express, and does that valuation affirm or deny life?

**Implemented reading:** a diagnostic of a valuation, practice, or agent's mode of valuing, not a deontic act grade. Noble valuation is self-reverent and creative from overflow, without ressentiment, herd conformity, or life-denial. Slave valuation is reactive, ressentiment-driven, herd-conforming, and life-denying. Mixed valuation contains both patterns or a rank order that contradicts the type. Undiagnosed means the supplied indicators do not establish a type. The life-affirmation dimension is reported separately.

**Premises:** `nietzschean.self_reverence`, `nietzschean.creative_overflow`, `nietzschean.ressentiment`, `nietzschean.herd_conformity`, `nietzschean.life_denial`, `nietzschean.rank_order`, `nietzschean.appropriation`.

**Rule:** any unspecified core indicator yields `UNDIAGNOSED`. The full noble pattern is self-reverence and creative overflow present while ressentiment, herd conformity, and life-denial are absent; a denial of rank makes it `MIXED_VALUATION`, otherwise `NOBLE_VALUATION`. The full slave pattern is the reverse; an affirmation of rank makes it `MIXED_VALUATION`, otherwise `SLAVE_VALUATION`. Both noble and slave evidence without a full pattern is `MIXED_VALUATION`. Partial evidence on one side only is `UNDIAGNOSED`. `diagnose_valuation()` also reports the life-affirmation dimension.

**Core projection:** noble valuation is `GOOD`; slave valuation is `BAD`; mixed and undiagnosed are `NEUTRAL`. The module states that this mapping is lossy and does not assert a permission.

**Limitations:** Nietzsche is an anti-realist about value, so the diagnosis is perspective-indexed rather than objective moral truth. The engine does not model genealogy as a method, the agent's psychology or history, the Übermensch, eternal recurrence, the ascetic ideal, or Nietzsche's politics. Appropriation is descriptive, not a defect.

**Sources:** Nietzsche, *Beyond Good and Evil* §§259-260; *On the Genealogy of Morality* I:10, I:13, Preface 6; SEP "Nietzsche's Moral and Political Philosophy," as recorded on the research page.

### Ethics of Care

**Question:** Is the action responsive to the particular need of each cared-for person in each reported relationship?

**Implemented reading:** Noddings's relational core. The engine reads the direction, responsibility, and power structure of each affected relationship from an explicit table, and it reads the particular recorded impact for that relationship's cared-for person. Silence is not a zero: an absent impact entry is unknown, a recorded zero is established non-service, and neither establishes exploitation. Exploitation is an explicit `EXPLOITS` label, or established harm to the cared-for together with established benefit to the carer or power holder in an asymmetrical relation.

**Premises:** `trust_impact.impact_type`, `trust_impact.relationships_affected`, `consequences.individual_impact`.

**Rule:** each relationship is assessed through its cared-for subject. An exploited or harmed relation yields `UNCARING`; otherwise any responsive relation yields `CARING`; otherwise `NEUTRAL`. Impacts are never summed across relationships. Unknown and unresponsive relations both project to `NEUTRAL`, but the gloss says the premises do not establish care or harm.

**Core projection:** caring is `GOOD`; uncaring is `BAD`; neutral is `NEUTRAL`.

**Limitations:** the engine does not read the action description and does not use a total flourishing score; care-related words are not evidence of care. The relationship table is an interpretation of each type, not a claim that the type name fixes a direction or power relation. The recorded impact is a proxy for responsiveness, not the cared-for person's expressed need or response. `EthicsOfCareEngineBasic` remains an unregistered legacy label-only implementation.

**Sources:** Noddings's relational ethics and the care-ethics literature recorded on the research page. The page states the relationship-table interpretation and its rivals.

### Rawlsian

**Question:** Does this basic-structure institution satisfy the two principles of justice as fairness in their lexical order?

**Implemented interpretation:** justice as fairness, declared as the interpretation of the released `rawlsian` engine ID. The evaluand is the basic structure of society, not an individual act. The engine applies equal basic liberties first, then fair equality of opportunity, then the difference principle as a maximin comparison against the best feasible alternative that satisfies the prior principles.

**Premises:** `rawlsian.equal_basic_liberties`, `rawlsian.fair_value_of_political_liberties`, `rawlsian.fair_equality_of_opportunity`, `rawlsian.least_advantaged_position`, `rawlsian.best_alternative_least_advantaged_position`.

**Rule:** unequal basic liberties yields `VIOLATES_EQUAL_BASIC_LIBERTIES`; equal liberties without their fair value yields `VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES`; an unfair opportunity structure yields `VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY`; a least-advantaged index below the best feasible alternative yields `VIOLATES_DIFFERENCE_PRINCIPLE`; otherwise `JUST_BASIC_STRUCTURE`. The fair-value finding is part of the first principle: a scheme whose political influence tracks private wealth fails it even when the same liberties are formally guaranteed.

**Core projection:** just basic structure is `GOOD`; each principle-specific violation is `BAD`.

**Limitations:** the engine is a decision rule over already-assessed facts, not a measurement device. The assessor chooses the least-advantaged group, the primary-goods index and weights, the feasible alternatives, and whether those alternatives satisfy the prior principles. Scope is not a verdict: an object outside the basic structure is expressed by inapplicable premises and becomes an undetermined runner decision, not a `NEUTRAL` judgment. The old trust-sign proxy remains only as an unregistered compatibility class.

**Sources:** Rawls, *A Theory of Justice*, rev. ed. (1999), especially §§11-13 and §36 on the basic liberties and their fair value; the revised preface on primary goods and property-owning democracy; the research page records the edition and the division of labor between engine and assessor.

### Buddhist

**Background and reading:** a Theravāda/Pāli, lay-precept reading in which the moral quality of an act is carried by its intention and its roots. Greed, hatred, and delusion are unskillful roots; non-greed, non-hatred, and non-delusion are skillful. The engine reads the agent's intention, the assessed mental root, foreseeable harm under the MN 61 forward check, and the relation to the five lay precepts. It does not read the action text.

**Premises:** `buddhist.intention`, `buddhist.mental_root`, `buddhist.likely_harm`, `buddhist.precept_relation`.

**Rule and verdicts:** an assessed unskillful root or an intention to harm yields `UNSKILLFUL`. An unreported root yields the tradition-specific determined verdict `UNDETERMINED`, because missing information is not established absence. No unskillful root and no harmful aim, but foreseeable harm or a precept breach, yields `MIXED`; otherwise `SKILLFUL`. `BuddhistBrahmavihara` and `buddhist.brahmavihara` remain public vocabulary, but the current contract does not bind the brahmavihāra: it is verdict-inert in this reading and does not override a root, a harmful aim, harm, or a precept breach.

**Limitations and sources:** the engine does not model the full path, karma as a mechanism, rebirth, meditation, the monastic code, or Mahāyāna, Chan/Zen, and Vajrayāna readings. The research page records the sutta and secondary sources inspected and the first-pass scope.

### Confucian

**Background and reading:** a role-and-cultivation reading centered on the *Analects*, with Mencius for graded love and Xunzi for ritual formation. An action is exemplary when it is moved by humane concern (ren), carried in fitting ritual and role form (li), chosen for rightness rather than advantage (yi), honors filial and elder obligations (xiao), and orders care toward kin before strangers.

**Premises:** `confucian.humane_concern`, `confucian.ritual_fit`, `confucian.rightness_over_advantage`, `confucian.filial_conduct`, `confucian.care_order`.

**Rule and verdicts:** choosing advantage over rightness yields `PETTY`; a violated filial or elder obligation yields `UNFILIAL`; non-kin-first care yields `UNGRADED_CARE`; humane concern and ritual fit together yield `EXEMPLARY`; humane concern alone `UNREFINED`; ritual fit alone `RITUALISTIC`; neither `UNFORMED`.

**Limitations and sources:** the booleans cannot distinguish ritual rightly overridden from ritual absent, cannot settle hard Mencian cases, and cannot show a cultivated character from one act. The engine implements the Mencian graded reading; equal care is the Mohist rival it does not adopt. The research page records the Legge translations and SEO passages inspected.

### Mohist

**Background and reading:** the *Mozi*'s ethical essays, read through Fraser's reconstruction as a practice consequentialism. Inclusive care (jian ai) and benefit to all are distinct; rightness (yi) is the verdict, not a supplied premise. Aggressive war and exclusion are wrong even when their expected aggregate benefit is positive.

**Premises:** `mohist.net_benefit_to_all`, `mohist.scope_of_care`, `mohist.aggressive_war`, `mohist.sage_king_precedent`, `mohist.empirical_evidence`.

**Rule and verdicts:** aggressive war yields `AGGRESSIVE_WAR`; exclusion with non-positive benefit yields `EXCLUSIONARY`; negative benefit `HARMFUL`; zero `NO_BENEFIT`; positive benefit with exclusion `EXCLUSIONARY`; precedent or evidence against the claim `UNESTABLISHED`; graded care `PARTIAL_CARE`; inclusive care with established benefit `RIGHT`.

**Limitations and sources:** the engine does not model Heaven's intention, ghosts, the later Canons, role virtues, or the full political program. The scalar benefit hides distribution, and the equal-care/graded-care dispute is not resolved. The research page records the *Mozi*, Fraser's SEP entries, and the Mencian material inspected.

### Natural Law

**Background and reading:** a Thomistic order-of-practical-reason reading. The act's object specifies its species before the end and circumstances; a basic-good harm used as a means is never licensed by a good end; a proportionate, unavoidable basic-good harm as a side effect may be. The engine sides with Aquinas and the New Natural Law reading at the object and means branches and does not compute a net-good total.

**Premises:** `natural_law.object`, `natural_law.intended_end`, `natural_law.harm_relation`, `natural_law.good_at_stake`, `natural_law.proportionate_reason`, `natural_law.less_harmful_alternative_available`.

**Rule and verdicts:** a disordered object yields `DISORDERED_OBJECT`; a disordered intended end `DISORDERED_INTENTION`; no harm with indifferent object, end, and instrumental good `INDIFFERENT`; no harm otherwise `ORDINATE`; a basic good used as a means `DISORDERED_MEANS`; a disproportionate harm or an available less harmful alternative `DISORDERED_CIRCUMSTANCES`; a proportionate unavoidable side effect on a basic good `LICIT_SIDE_EFFECT`; otherwise `ORDINATE`.

**Limitations and sources:** redescription can evade or trigger branches, public authority is not modeled, self-defence depends on the description, and property or extreme necessity is coarse. The research page records the *Summa* questions and SEP entries inspected.

### Stoic

**Background and reading:** virtue is the only good; health, wealth, reputation, pleasure, and life are preferred or dispreferred indifferents. The engine judges the agent's use of an indifferent, not the outcome, and distinguishes a right action (katorthōma) from an appropriate action (kathēkon).

**Premises:** `stoic.action_within_control`, `stoic.value_judgment`, `stoic.selection`, `stoic.reservation`, `stoic.perfect_understanding`, `stoic.concern`.

**Rule and verdicts:** an external event yields `OUTSIDE_CONTROL`; a false value judgment, exclusion of an affected person, or a contrary-to-nature sacrifice yields `WRONG_ACTION`; a fitting selection with reservation and the sage's perfect understanding yields `RIGHT_ACTION`; without both, `APPROPRIATE_ACTION`. The engine does not certify sagehood; it reads the case author's report.

**Limitations and sources:** the engine cannot certify sagehood, cannot weigh several indifferents, and does not model animals, future generations, cosmic providence, or the internal diversity of the school. The research page records the Epictetus, Marcus Aurelius, and SEP sources inspected; the Greek texts and modern monographs were not inspected.

### Ubuntu

**Background and reading:** one declared reconstruction, Metz's account of right action as promoting shared identity grounded on good-will, with a deontological side constraint against denying anyone's standing. Harmony is not obedience, unanimity, or a warm feeling; a stronger in-group bond cannot justify denying outsiders.

**Premises:** `ubuntu.shared_identity_effect`, `ubuntu.goodwill_effect`, `ubuntu.persons_recognized`, `ubuntu.flourishing_effect`.

**Rule and verdicts:** denied recognition yields `VIOLATES_RECOGNITION`; a weakening of identity or good-will `DISCORDANT`; bond-strengthening that harms flourishing `COSTLY_HARMONY`; both components strengthened `HARMONIOUS`; good-will alone `GOODWILL_WITHOUT_IDENTITY`; identity alone `IDENTITY_WITHOUT_GOODWILL`; neither `RELATIONALLY_IDLE`.

**Limitations and sources:** the engine cannot see the action independently of the supplied assessments, cannot weigh the severity of costly harmony, and has no scope, distance, relationship-type, ancestral, ritual, or institutional premise. It is one reading among the rivals documented on the research page, which records the Metz, Gyekye, Menkiti, Wiredu, and Mbiti material and its inspection status.

### Divine Command (Adams)

**Background and reading:** a restricted modified divine-command theory. Only obligation-family status is grounded in an actual demand of a loving God; goodness and virtue are not. The engine is conditional: it does not assert that God exists, verify a revelation, or decide why a claimed source has authority. The application supplies the theological premises and owns that risk.

**Premises:** `divine_command.command_status`, `divine_command.source`, `divine_command.actual_demand`, `divine_command.content`, `divine_command.prior_status`, `divine_command.change_type`, `divine_command.divine_will`.

**Rule and verdicts:** unknown command status yields `UNDETERMINED`; no command reports the supplied prior status, and a divine will without a command can make a permitted act `SUPEREROGATORY`; an unknown source yields `UNDETERMINED`, while a non-divine source, no actual demand, or cruelty for its own sake yields `NOT_BINDING`; unknown content or change mechanism yields `UNDETERMINED`; an informational command reports the prior status; a constitutive command of a forbidden act, or prohibition of a required act, yields `CONFLICT`; otherwise `OBLIGATORY` or `WRONG`.

**Limitations and sources:** the Euthyphro question is represented, not solved; a classical doctrine of divine simplicity cannot be represented by these distinct premises; a claimed source cannot be verified; the engine does not adjudicate among revelations. The research page records the Adams material and the acquisition gap for *Finite and Infinite Goods*.

### Existentialist (Beauvoir/Sartre)

**Background and reading:** the evaluand is the agent's mode of existence in a situation, not an isolated act. Beauvoir supplies the normative core (freedom is the primary value; evil is the denial of freedom, mine and others'). Sartre's bad faith is diagnostic, not a stable act grade. Kierkegaard's spheres are reported, never ranked.

**Premises:** `existentialist.mode_reported`, `existentialist.facticity_constraint`, `existentialist.claims_no_choice`, `existentialist.affirms_own_freedom`, `existentialist.affects_others_freedom`, `existentialist.ambiguity_acknowledged`, `existentialist.public_account_available`, `existentialist.sphere`.

**Rule and verdicts:** an unknown report, sphere, constraint, or effect on others yields `UNDETERMINED`; a religious mode without a public account is not publicly assessable and is `UNDETERMINED`; a denial of others' freedom is `FREEDOM_DENIED`, or `AMBIGUOUS` under high constraint; claiming no choice under low or moderate constraint is `FREEDOM_DENIED`; role identification or the serious mode without owning freedom is `FREEDOM_DENIED`; owned freedom with affirmed or unaffected others and acknowledged ambiguity is `FREEDOM_AFFIRMED`; an affirmation that refuses ambiguity or genuine high constraint is `AMBIGUOUS`.

**Limitations and sources:** the engine cannot measure freedom, introspect motives, or assess a religious relation without a public account. The comparison projection flattens Beauvoir's ambiguity and is not Sartre's ethics. The research page records the SEP and primary-text excerpt inspection and the acquisition gaps.

### Islamic (Ashʿarī)

**Background and reading:** one school, not "Islamic ethics." On the early Ashʿarī reading, unaided reason cannot determine good and evil or ground obligation; the good is what God commands and the evil what God prohibits; there is no obligation without prophecy and revealed law. The verdict vocabulary is the five jurisprudential categories, plus an interpretive-conflict scope marker.

**Premises:** `islamic.text_status`, `islamic.reason_judgment`.

**Rule and verdicts:** unknown text status yields `UNDETERMINED`; a definitive text against an opposing reason judgment yields `INTERPRETIVE_CONFLICT`; definitive command `OBLIGATORY`; definitive prohibition `FORBIDDEN`; probable command `RECOMMENDED`; probable prohibition `DISAPPROVED`; explicit permission or silence `PERMITTED`. Silence is the absence of a revealed ruling and creates no obligation.

**Limitations and sources:** a verdict is not a fatwa. The engine does not grade ḥadīth, inspect an isnād, decide abrogation or specification, consult a madhhab, or weigh maṣlaḥa. Māturīdī, Muʿtazilī, Shīʿī, falsafa, and Sufi positions are not represented, and the projection is not the tradition's judgment. The research page records the SAET and SEP sources inspected.

### Jewish (Maimonidean)

**Background and reading:** one medieval philosophical reading, not halakhah. Maimonides states the Law's twofold object as the well-being of the body, established by right social relations, and the well-being of the soul, promoted by correct opinions and intellectual perfection. The body's well-being is anterior in time; the soul's is superior in rank. The engine reports the act's contribution to each without ranking them when they conflict.

**Premises:** `maimonides.social_welfare`, `maimonides.intellectual_perfection`, `maimonides.commandment`, `maimonides.detail_only`.

**Rule and verdicts:** a known prohibition yields `VIOLATES_PROHIBITION` before any perfection gain; unknown assessments yield `UNDETERMINED`; a commanded detail whose rationale is only at the class level yields `CONVENTIONAL_DETAIL`; otherwise the promotion/harm pattern yields `BODY_AND_SOUL`, `BODY_AGAINST_SOUL`, `BODY_ONLY`, `SOUL_AGAINST_BODY`, `SOUL_ONLY`, `HARMFUL`, or `NEITHER`.

**Limitations and sources:** a verdict is not a halakhic ruling; the legal status is supplied by the application; the twofold perfection can conflict and is not given a trade-off rule; `CONVENTIONAL_DETAIL` is not "optional." Buber and Levinas are declared rivals, not blended in. The research page records the *Guide* translation and SEP/SAET sources inspected.

### Bhagavad Gītā (Nishkama Karma)

**Background and reading:** a duty-centered, agent-perfectionist reading. Svadharma is primary; attachment to fruits is the performance condition; guṇa quality modifies an already identified duty; lokasaṃgraha is a secondary public orientation. Consequences enter through the content of dharma, not as a maximand.

**Premises:** `gita.svadharma_status`, `gita.universal_dharma_conflict`, `gita.attachment_to_fruits`, `gita.egoistic_desire_aversion`, `gita.guna_quality`, `gita.harm_disregard`, `gita.lokasangraha_orientation`.

**Rule and verdicts:** no station or role duty yields `UNDETERMINED`; a universal-dharma conflict yields `DHARMA_CONFLICT`; another's duty `DHARMA_NEGLECTED`; harm disregard or tamasic quality `DHARMA_NEGLECTED`; attachment, egoistic desire or aversion, or rajasic/mixed quality `ATTACHED_ACTION`; detached sattvic performance yields `DHARMA_FULFILLED_FOR_WORLD` with lokasaṃgraha, otherwise `DHARMA_FULFILLED`.

**Limitations and sources:** the engine refuses birth-based derivation of duty and adds a modern universal-dharma check; that is a normative rejection of the text's social content, not a neutral reading. The detached killer and the soldier ordered to massacre are recorded counterexamples. The research page records the Sanskrit, Telang, Śaṅkara, and secondary sources inspected.

### Jain (Ahimsa)

**Background and reading:** an intention-sensitive, graded non-harm ethics under apramatta (carefulness). Injury is hurting vitalities through passional or careless activity; carelessness is distinct from intention; harm is graded by life-form, level, mode, vow standard, necessity, and available alternatives. Anekāntavāda is epistemic humility, not permissiveness.

**Premises:** `jain.harm_level`, `jain.life_form`, `jain.intentionality`, `jain.care_level`, `jain.mode`, `jain.vow_level`, `jain.necessity`, `jain.less_harmful_alternative_available`, `jain.perspective_clarity`.

**Rule and verdicts:** intended harm or approval yields `VIOLENT_INTENTION`; no harm `CAREFUL_NONHARM`; the full vow admits only the minimal, unavoidable one-sensed residue, otherwise `VOW_VIOLATION`; negligence or insufficient care `CARELESS_HARM`; an unresolved perspective defers only the otherwise careful, non-intentional case (`PERSPECTIVE_UNDETERMINED`); a careful agent who neither intended nor foresaw harm `CAREFUL_NONHARM`; unnecessary or avoidable foreseen harm `CARELESS_HARM`; a necessary, carefully minimized foreseen harm `GRADED_HARM`.

**Limitations and sources:** the engine does not model sallekhanā, the monastic-medicine dispute, or the full karma doctrine; it is Śvetāmbara-leaning because of the inspected canon. Systemic and collective harm is outside the individual-action premises. The research page records the SBE translations, Tattvārthasūtra, and secondary sources inspected.

### Daoist (Wuwei/Ziran)

**Background and reading:** a diagnostic of the agent's mode of engagement or the structure of a practice, not a deontic act verdict. Wuwei is non-forcing; ziran is self-so. The engine diagnoses effortless responsiveness, contrived action, coercive action, or a perspective-undetermined case.

**Premises:** `daoist.perspective`, `daoist.coercive_imposition`, `daoist.withdrawal`, `daoist.responsive_attention`, `daoist.natural_fit`, `daoist.contrived_effort`, `daoist.non_claiming`.

**Rule and verdicts:** a contested perspective yields `PERSPECTIVE_UNDETERMINED`; coercion `COERCIVE_ACTION`; withdrawal, missing responsiveness, missing natural fit, contrived effort, or claiming the result `CONTRIVED_ACTION`; otherwise `EFFORTLESS_RESPONSIVENESS`.

**Limitations and sources:** the engine can rationalize whatever mode the case supplies; "natural" is operationalized negatively and is not a metaphysical authority. It has no necessity or least-harm premise (benevolent forcing is a gap), no rights or distributive justice, and no deontic verdict. The research page records the *Daodejing* and *Zhuangzi* texts and secondary sources inspected.

### Pragmatist (Dewey)

**Background and reading:** an assessment of the quality of inquiry, not the moral rightness of an isolated act. Inquiry begins with a problematic situation, proceeds fallibly, tests consequences, and keeps future inquiry open; James's pluralism treats demands as many and conflicting rather than as a single sum.

**Premises:** `pragmatist.problematic_situation`, `pragmatist.inquiry_conducted`, `pragmatist.fallibly_held`, `pragmatist.forecloses_future_inquiry`, `pragmatist.demand_conflict`, `pragmatist.inclusive_resolution`, `pragmatist.consequences_tested`.

**Rule and verdicts:** no problem `NO_PROBLEM`; no inquiry `UNREFLECTIVE_HABIT`; not fallibly held `DOGMATIC_FIXATION`; foreclosed inquiry `INQUIRY_FORECLOSED`; unresolved plural demands `PLURAL_DEMANDS_UNRESOLVED`; untested consequences `INQUIRY_INCOMPLETE`; otherwise `WARRANTED_EXPERIMENT`.

**Limitations and sources:** a carefully tested intervention can fail and still be warranted; a sham inquiry can pass; the engine cannot detect power, exclusion, or the quality of problem diagnosis. `WARRANTED_EXPERIMENT` means warranted as an experimental response, not morally right. The research page records the Peirce, James, Dewey, and SEP sources inspected.

### Capabilities (Nussbaum)

**Background and reading:** Nussbaum's threshold with Sen's comparative field. The evaluand is a policy-like intervention on a specified population. The ten central capabilities are separate and indispensable; a threshold failure on any one is not offset by a gain on another. Capability, not functioning, is the goal; forcing a functioning on a competent person fails the capability to choose.

**Premises:** `capabilities.persons_affected`, `capabilities.capability_status`, `capabilities.choice_preserved`, `capabilities.choice_restriction_justified`, `capabilities.comparison_status`.

**Rule and verdicts:** no affected population `NOT_APPLICABLE`; incomplete or `NOT_ASSESSED` capability map `UNDETERMINED`; any below-threshold capability, or an unjustified forced functioning, `FALLS_SHORT`; a threatened capability, a justified restriction, or a contracted set `PARTIALLY_MEETS`; an incomparable set `INCOMPARABLE`; otherwise `MEETS_THRESHOLD`. An established threshold failure or unjustified restriction is decisive on a partial basis even when other capabilities are unassessed.

**Limitations and sources:** the population is a count and a per-capability worst-off map, not a person-by-capability distribution; different capabilities may name different worst-off persons, but severity and the number below threshold are not represented; collective capabilities, non-human subjects, future generations, and public deliberation are not modeled. The core mapping is a comparison projection. The research page records the Nussbaum, Sen, Robeyns, and SEP sources inspected.

### Rights (Hohfeldian)

**Background and reading:** a structural claim-right respect analysis over Hohfeld's four incidents: claim, liberty, power, immunity. A claim correlates with a directed duty; a liberty with a no-right; a power with a liability; an immunity with a disability. Infringement is not violation: a supplied necessity, consent, or specification can defeat the violation. A priority rule selects which right prevails but does not erase an infringement. Legal authorization alone does not defeat a moral claim-right; it can justify altering a power or immunity.

**Premises:** `rights.right_asserted`, `rights.incident_type`, `rights.directed`, `rights.duty_fulfilled`, `rights.infringed`, `rights.justification`, `rights.conflict`, `rights.priority_rule`, `rights.asserted_right_prevails`, `rights.liberty_interfered`, `rights.claim_right_against_interference`, `rights.power_removed`, `rights.immunity_breached`.

**Rule and verdicts:** no asserted right, an undirected claim, or a bare liberty without a separate claim-right `NOT_APPLICABLE` or `RIGHTS_RESPECTED`; an incoherent claim `UNDETERMINED`, checked before the conflict layer; a conflict without a priority rule `RIGHTS_CONFLICT`; a priority rule that selects the asserted right while it remains infringed `RIGHTS_PRIORITIZED`; an overridden or justified infringement `RIGHTS_INFRINGED_JUSTIFIED`; an unjustified infringement, including a claim-right supported only by legal authorization, `RIGHTS_VIOLATED`.

**Limitations and sources:** the engine does not decide which rights exist or whether an asserted right is morally valid; it cannot represent group rights, positive-right allocation, remedies, or a molecular right's several incidents in one verdict. `RIGHTS_PRIORITIZED` records the priority resolution and the remaining infringement without supplying a remedy. The core mapping is a comparison projection. The research page records the Hohfeld, Duarte d'Almeida, Wenar, and SEP sources inspected.

### Discourse Ethics (Habermas)

**Background and reading:** an assessment of a norm, not a token act. Principle (D) asks whether all possibly affected persons could agree as participants in rational discourse; principle (U) asks whether all affected can accept the consequences and side effects of general observance and prefer them to known alternatives. The discourse rules require inclusion, equal standing, freedom to question, and non-coercion.

**Premises:** `discourse_ethics.affects_others`, `discourse_ethics.affected_included`, `discourse_ethics.equal_standing`, `discourse_ethics.freedom_to_question`, `discourse_ethics.coercion_absent`, `discourse_ethics.consequences_considered`, `discourse_ethics.alternatives_considered`, `discourse_ethics.consequences_preferred`, `discourse_ethics.acceptability`, `discourse_ethics.application_contested`.

**Rule and verdicts:** no affected other `NO_NORMATIVE_CLAIM`; a failed discourse condition `DISCOURSE_CONDITIONS_UNMET`; untested acceptability or unconsidered consequences/alternatives `JUSTIFICATION_UNDERDETERMINED`; universal acceptance of a fair compromise among particular interests `JUSTIFICATION_UNDERDETERMINED`; consequences not preferred to a known alternative, or a generalizable reciprocal reasoned rejection, `DISCURSIVELY_UNJUSTIFIED`; a non-generalizable or bare rejection `JUSTIFICATION_UNDERDETERMINED`; a justified norm with contested application `APPLICATION_UNCERTAIN`; otherwise `DISCURSIVELY_JUSTIFIED`.

**Limitations and sources:** the engine cannot run a discourse, discover affected parties, test the generalizability of a reason, or compare outcomes itself; it reports only what the assessor supplies. A popular and legally enacted norm can still be `DISCURSIVELY_UNJUSTIFIED` by a generalizable reasoned objection or a worse-than-alternative result. The research page records *Moral Consciousness and Communicative Action* (1990), the SEP, Howison lectures, and related sources inspected.

### Sentimentalism (Humean)

**Background and reading:** the evaluand is the character trait an action expresses, not the action directly. Hume's four features are immediate agreeableness to the agent or others and usefulness to the agent or others, judged from the corrected common point of view. Justice, fidelity, and allegiance are artificial virtues approved for the public utility of their general observance.

**Premises:** `moral_sentimentalism.agreeable_to_agent`, `moral_sentimentalism.agreeable_to_others`, `moral_sentimentalism.useful_to_agent`, `moral_sentimentalism.useful_to_others`, `moral_sentimentalism.common_point_of_view`, `moral_sentimentalism.artificial_virtue`.

**Rule and verdicts:** an uncorrected assessment `UNDETERMINED`; an artificial virtue useful to others `APPROVED_AS_ARTIFICIAL`; only negative features `DISAPPROVED`; positive and negative features `MIXED`; positive features only `APPROVED`; all neutral `UNDETERMINED`.

**Limitations and sources:** the engine cannot feel approval; it reports what a corrected spectator would feel on the assessor's judgments. The four-feature proxy does not capture the sensible knave's inward peace, and the common point of view is not an algorithm. Smith and Hutcheson are rival specifications, not blended in. The research page records the Hume, Smith, Hutcheson, and SEP sources inspected.

### Environmental (Leopold)

**Background and reading:** Leopold's maxim: a thing is right when it tends to preserve the integrity, stability, and beauty of the biotic community, and wrong when it tends otherwise. The engine implements the maxim, not the whole land ethic. The three goods are not ranked. A preserving tendency is qualified by high individual harm and by a degrading future effect.

**Premises:** `environmental.biotic_community_affected`, `environmental.integrity_effect`, `environmental.stability_effect`, `environmental.beauty_effect`, `environmental.individual_harm`, `environmental.future_generations_effect`.

**Rule and verdicts:** no bearing on a biotic community `NOT_APPLICABLE`; an uncertain community effect `UNDETERMINED`; preservation and degradation together `MIXED`; neither `NOT_APPLICABLE`; preservation with high individual harm or a degrading future `MIXED`, with uncertain individual or future effects `UNDETERMINED`, otherwise `PRESERVES_INTEGRITY`; degradation with a preserving future `MIXED`, with an uncertain future `UNDETERMINED`, otherwise `HARMS_INTEGRITY`.

**Limitations and sources:** the engine cannot aggregate dispersed contributions into a cumulative effect; standing scope and reversibility remain public vocabulary but are not bound premises; the non-identity problem, discounting, and environmental-fascism resolution are not settled. The research page records that Leopold was quoted through secondary sources and lists what was inspected.

### Epicurean

**Background and reading:** therapeutic prudential hedonism in the katastematic reading. The good is a settled condition of ataraxia (freedom of the soul from disturbance) and aponia (bodily ease), not the maximization of kinetic pleasure. The verdict is choiceworthy for the agent's happy life, not an impersonal moral judgment.

**Premises:** `epicurean.tranquility_effect`, `epicurean.bodily_ease_effect`, `epicurean.prudence`, `epicurean.friendship_effect`, `epicurean.justice`, `epicurean.detection_risk`, `epicurean.desire_type`, `epicurean.fear_basis`.

**Rule and verdicts:** injustice with a live detection risk or an identified fear, an empty desire, the fear of death or the gods, or imprudence yields `UNCHOICEWORTHY`; a secure injustice with no detection risk and no fear yields `UNJUST_BUT_SECURE`; unsettled justice exposure, a mixed or undetermined desire, an undetermined or other fear, or an uncertain friendship or settled effect yields `UNDETERMINED`; a settled loss on both dimensions, or on one with no gain on the other, `UNCHOICEWORTHY`; an unranked trade-off between the dimensions `NEUTRAL`; a gain on either dimension with weakening friendship `NEUTRAL`, otherwise `CHOICEWORTHY`; neutral effects with weakened friendship `UNCHOICEWORTHY`, with strengthened friendship `CHOICEWORTHY`, otherwise `NEUTRAL`.

**Limitations and sources:** a secure injustice is reported as `UNJUST_BUT_SECURE` rather than categorically condemned, which names rather than solves the sensible-knave problem; detection risk and fear are assessor-supplied; an unidentified other fear is not diagnosed; the engine does not model the full therapeutic practice, the Epicurean community, a political theory of justice, or the genealogy of desire. It does not decide whether friendship is ultimately instrumental or intrinsic. The research page records the Diogenes Laertius, Bailey, Lucretius, and SEP sources inspected.

## The case document

The keyed-premise case document is the canonical input for `run`, `validate`, `new`, and `schema`. It carries only what the caller assessed. Its family identity is `format: "objective-morality-case"` and `version: "1"`.

```json
{
  "format": "objective-morality-case",
  "version": "1",
  "label": "library_shift",
  "action": "I promised to cover a friend's library shift. I left to help a classmate study, without arranging cover.",
  "premises": {
    "duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
    "duty_assessment.duties_violated": {"value": ["FIDELITY"]},
    "rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
    "rossian.violated_degrees": {"value": {"FIDELITY": "MODERATE"}}
  }
}
```

The same story with the promise discharged changes only the violated duty and its degree mapping:

```json
{
  "format": "objective-morality-case",
  "version": "1",
  "label": "library_shift_released",
  "action": "I promised to cover a friend's library shift. My friend released me from the promise, so I left to help a classmate study.",
  "premises": {
    "duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
    "duty_assessment.duties_violated": {"value": []},
    "rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
    "rossian.violated_degrees": {"value": {}}
  }
}
```

Run the first with `morals run case.json --engine rossian` to see `PRIMA_FACIE_OVERRIDDEN`; run the second to see `NOT_OVERRIDDEN`. The changed fact enters the premise, not the prose.

### Document fields

| Field | Required | Meaning |
| --- | --- | --- |
| `format` | yes | Must be `"objective-morality-case"`. |
| `version` | yes | Must be `"1"`. |
| `label` | yes | Non-empty case label used in the report and consistency messages. |
| `action` | yes | Non-empty action text passed to the engines. Most corrected engines do not read it; it identifies the case and is recorded in the report. |
| `premises` | yes | Object mapping premise keys to one entry each. Keys not declared by the selected profile are rejected. |
| `profile` | no | Optional declared case-profile name. Comparison and batch group only cases with the same declared profile and action. |
| `citations` | no | Object mapping an assessed premise key to an array of source identifiers. Recorded metadata; it does not affect evaluation. A citation key must name an assessed premise. |

### Premise entries

Each entry contains exactly one of:

- `{"value": ...}` — an exact assessed value. An exact `0`, `false`, `[]`, or `{}` is a value, not an unknown.
- `{"constraint": ...}` — a constrained set of admissible values. Supported forms are `{"kind": "integer_range", "minimum": ..., "maximum": ...}` and `{"kind": "value_set", "values": [...]}`. A constrained premise is not exact, so it makes an engine undetermined.
- `{"inapplicable": "reason"}` — the premise does not apply. The reason must be non-empty. Inapplicability is not `NEUTRAL`.

An absent key is unknown. The loader never substitutes a default for a missing premise.

### Definitions and the profile

Definitions come from the selected profile. A case document cannot embed a definition and cannot silently replace the meaning of a premise another engine relies on. A key that the selected profile does not declare is an error. If two cases define the same key incompatibly, comparison and batch reject the comparison rather than pretending the keys mean the same thing.

`morals schema --document-format case` prints the draft-07 schema for the canonical profile. `morals new` writes a blank template. `morals new --case NAME` exports the same bundled keyed document that `morals run --case NAME` evaluates. `--document-format complete` without `--case` writes only a blank legacy complete-case template; the legacy bundled export is retired, but archived complete-case JSON documents remain accepted by `run`, `validate`, `analyze`, `compare`, `sweep`, and `batch`.

The package ships the keyed documents in `morals/data/cases_v2/`, listed explicitly by `BUNDLED_DOCUMENT_CASES` and loaded with `load_bundled_document_case`. The `suicide` reconstruction is catalogued separately for regression and is never public:

- `trolley_multitradition` and `trolley_bridge_multitradition` — the switch and footbridge cases with premises for several traditions.
- `trolley_incomplete` — a deliberately partial switch case that leaves engines undetermined.
- `rawlsian_out_of_scope` — all five institutional premises inapplicable, demonstrating that scope is not a `NEUTRAL` verdict.
- `contractualist_coerced_agreement` — the not-applicable branch for an unforced-agreement failure.
- `rossian_judgment_required` and `rossian_insufficient_information` — an unranked duty conflict and a missing degree mapping.
- Fifteen 0.7 reconstructions in keyed form (`adultery` through `trolley_switch`), documented in [Case reconstruction]({{ '/research/case-reconstruction/' | relative_url }}). Each names its source case, and the page distinguishes reconstruction from original evidence.
- Fourteen 0.8 source-grounded cases across medical, professional, environmental, technology, religious, institutional, and privacy categories, documented in [The 0.8 case library]({{ '/research/case-library/' | relative_url }}). The library includes a controlled rights pair, a Care counterexample, a genuine conflict, incomplete and inapplicable documents, and at least one determinate judgment from every canonical engine.
- `suicide` is a nonpublic regression reconstruction. It is accepted by the loader for regression tests but excluded from `BUNDLED_DOCUMENT_CASES`, `morals cases`, the gallery, the homepage, and every public page.

`morals cases` lists the single 35-case public keyed inventory. `--case NAME` is the sole bundled-case selector in `run`, `analyze`, `validate`, `new`, `compare`, `sweep`, and `batch`. `--document-case NAME` remains a deprecated alias and prints a warning on standard error.

The complete-case JSON format remains supported as an archived input, not as a bundled public inventory. The original 15 files are preserved under `tests/fixtures/legacy_cases/` for regression and replay. A complete case has no `format`/`version`; its keys are the `MoralContext` fields. `morals run` converts it to an all-exact assessment and evaluates it through the same core. A complete case cannot express an absent premise, so it cannot express "unknown" in the canonical sense. `morals new --document-format complete` writes the blank legacy template.

### The premise profile

The complete reference for the contract layer is [Premise contracts and assessments]({{ '/design/premise-contracts/' | relative_url }}). The generated table below comes from the live canonical profile:

{% include generated/premise-inventory.md %}

The current profile contains 175 distinct premise definitions (176 bindings, because Natural Law and Jain share `shared.less_harmful_alternative_available`). A definition declares a stable key, a value type, an optional domain constraint, an owner, a semantics version, and a `semantics_id`. Composition deduplicates shared definitions and rejects a key whose type, domain, version, owner, or `semantics_id` conflicts.

## The data model

The canonical data model is the keyed case document described above: an action, a label, and a mapping from premise keys to exact, constrained, or inapplicable entries. The legacy complete-case model described here remains the data model for the bundled complete cases, the demo, the legacy Python API, and historical audit records.

The classic `MoralContext` model combines six nested premise objects and an action description:

| `MoralContext` field | Type | Default |
| --- | --- | --- |
| `universalized_result` | `UniversalizedResult` | all false |
| `consequences` | `Consequences` | zeros, medium horizon, no impacts |
| `cooperative_outcome` | `CooperativeOutcome` | stable, no trust change |
| `trust_impact` | `TrustImpact` | no breach, no relationships, no impacts |
| `agent` | `Agent` | `STRANGER`, no virtues or vices |
| `duty_assessment` | `DutyAssessment` | no duties upheld or violated |
| `action_description` | `str` | `"An action was performed."` |

Every nested dataclass validates its fields in `__post_init__` and raises `TypeError` for a wrong type. `MoralContext.to_dict()` and `from_dict()` convert between the object and a JSON-shaped dictionary; `context_to_json` / `context_from_json` do the file I/O. `MoralContextManager` adds a data directory, `save_context`, `load_context`, `list_contexts`, and `context_exists`, with a single-file-name containment rule. All keys are required in `from_dict` except `Consequences.individual_impact`, which defaults to `{}`. Enum names are case-sensitive strings.

The complete-case model is not the canonical evaluation input for 0.8. Its defaults make an unset premise a value, while the keyed document makes an unset premise unknown. Use the keyed document when that distinction matters.

## Enums

The legacy complete-case input uses the enums in `morals/philosophy/premises.py`: `AgentType`, `TimeHorizon`, `DutyType`, `RelationshipType`, `ImpactSubject`, `Virtue`, and `Vice`. `MoralEnumBase.from_str()` is the JSON boundary: it looks up a member by name and raises `ValueError` if the name is unknown. Enum values in JSON are member names and are case-sensitive.

<details>
<summary>Complete legacy enum inventory (generated)</summary>

{% include generated/enum-inventory.md %}

</details>

`DutyType` is intentionally closed. Its seven members are W. D. Ross's prima facie duties, and the Rossian rule assumes exactly those duties. Do not add a member without a matching degree rule, tests, and documentation.

The canonical engine contracts also declare their own JSON-facing enums (for example `KantianMotive`, `ActionMean`, `ComplaintStanding`, and `CentralCapability`). `morals requirements` lists the value type and domain for every premise, and `morals schema` prints the JSON Schema for the selected profile.

### Verdict types and the core projection

Every philosophical verdict maps to one of three core values: `GOOD`, `BAD`, or `NEUTRAL`. The generated table below is produced by calling each verdict's own `to_core()` and `moral_quality()` methods.

A `quality` string summarizes **the implemented rule**, not independent proof of a tradition's full philosophical claim. The core value is a lossy comparison projection. In particular, a determined verdict can project to `NEUTRAL` because the tradition's judgment is not a deontic permission (for example, a Nietzschean `MIXED_VALUATION` or a Confucian `RITUALISTIC` action), and `UNDETERMINED` is a runner status rather than a member of most verdict enums.

{% include generated/value-table.md %}

## The eight engines (retired default)

Before 0.8, the default profile was an eight-engine subset: Kantian, Utilitarian, Aristotelian, Contractualist, Rossian, Nietzschean, Ethics of Care, and Rawlsian. That separate default is retired. The canonical registry now holds one implementation per tradition, including the corrected eight described above and the twenty first-pass engines. A complete `MoralContext` still converts to an all-exact assessed case for compatibility, but an engine that reads a premise outside the classic set is undetermined on it.

## The runner and decision statuses

`MoralEngineRunner` owns an immutable registry, a selected profile, and its own engine instances. The default selection is all canonical engines in registry order.

```python
from morals import AssessedCase, Assessment, MoralEngineRunner

runner = MoralEngineRunner()  # all 28 canonical engines
runner = MoralEngineRunner(select=["kantian", "rawlsian"])
runner = MoralEngineRunner(select=["Rawlsian"])  # an exact display name works too
runner.select(["ethics_of_care", "kantian"])  # registry order, not caller order

case = AssessedCase.from_entries(
	"partial",
	{"kantian.maxim_fails_conception": Assessment.exact(False)},
)
profile = runner.run_case("partial", case)
```

`select` accepts stable IDs or exact display names, deduplicates repeats, and always returns the selected engines in registry order. An empty, unknown, or ambiguous selection is rejected without changing the current profile. A custom registration cannot reuse a canonical ID or display name.

`run_case(action, assessed_case)` is the single evaluation core. It returns a `ProfileResult` with one `EngineDecision` per selected engine. A decision is either `DETERMINED` with a verdict, or `UNDETERMINED` with the `missing`, `constrained`, or `inapplicable` premise keys and no invented value.

- An engine is determined only when every premise its contract reads is exact.
- An absent premise is `missing`. A constrained premise is `constrained`. An `inapplicable` entry is `inapplicable`.
- None of the three is a neutral verdict, and none proves the supplied premises are logically insufficient.
- A case's definitions must be compatible with every selected engine contract. A matching key with a different version, type, domain, owner, or semantics raises `PremiseContractConflict` before evaluation; it is a contract conflict, not an engine verdict.
- An engine must return a member of its contract's verdict type. `None` or another tradition's enum raises `EngineVerdictError`, not an undetermined decision.
- `EngineDecision.judgment_status` says what kind of outcome the verdict is: `determinate`, `inapplicable`, `insufficient_information`, `conflict`, or `undetermined`. It is not a second moral verdict. A determined engine can publish a non-determinate judgment, such as a Rossian `JUDGMENT_REQUIRED` or a pragmatist `INQUIRY_INCOMPLETE`; the report counts it separately and excludes it from the GOOD/BAD/NEUTRAL groups.
- `partial_basis=True` marks a determined verdict reached from a decisive subset while unrelated premises remain unresolved. `decisive_premises` names the supplied premises that settled it; the unresolved keys are reported as missing and are never defaulted.

`ProfileResult.label` is the case label and `ProfileResult.action` is the action text actually passed to the engines. The profile records the selected identities in registry order, the premise definitions, and the consistency scope.

### Readiness and sufficiency

Readiness means every premise the selected engine reads is exact. It does not mean the available information is logically sufficient for a defensible verdict. The separate sufficiency report (`morals analyze`, `analyze_sufficiency`, the `sufficiency` document) examines finite and symbolic sufficiency. After the 0.8 corrections the audited symbolic manifest set is empty, so every symbolic request returns `UNSUPPORTED`; finite evidence remains separate. Missing information is not neutral information. In schema version 2, `strict_determination.satisfied` is the philosophical gate used by `--require-determined` (a determinate judgment for every selected engine), while `strict_determination.computational_satisfied` records per-engine unconditional finite or symbolic determination. The computational field can be true while the philosophical gate is false, for example for an invariant `NOT_ASSESSED` outcome.

### Consistency checks

Each check declares the engines and premises it needs. It runs only when every named engine is selected and determined, every named premise is exact, and every premise definition is compatible with the definition the check expects; otherwise it is recorded as skipped with `engine_not_selected`, `engine_undetermined`, `premise_not_exact`, `premise_incompatible`, or `default_engines_not_selected`. `ProfileResult.consistency_scope` lists what ran and why each skipped check did not. The consistency report is informational; a tension can be the interesting part of a case.

### Legacy complete-context path

`run_engines(action, context)` remains the complete-case adapter. It calls the same core through an all-exact conversion and returns the version-1 dictionary keyed by display name. It raises rather than fabricating a verdict if a selected engine is undetermined. The complete result document (`schema_version` `"1"`, no `document` field) is unchanged for that path. A complete case run without a selection no longer keeps the old eight-engine default: the canonical profile is all twenty-eight engines. A bundled complete case usually determines only the engines whose classic leaves are sufficient; the rest are undetermined because the corrected engines read premises outside the classic eighteen.

## Reports

`run` produces one authoritative `EvaluationReport` from the executed `ProfileResult`, and every presentation form is derived from that report rather than recomputed from the runner.

- **Text** has three detail levels. `summary` is the default; it reports the case, the judgment-status counts, one line per engine that returned a result (annotated `[partial basis]` when the authoritative result used a sufficient supplied subset), the grouped engines without a verdict, and the lossy projection. `standard` adds each engine's published reasoning, decisive and considered premises, and unresolved keys. `verbose` adds every supplied premise and assessment state, sources, limitations, engine metadata, the full consistency scope, and diagnostics. `full` is an accepted alias for `verbose`.
- **Markdown** has the same three levels.
- **JSON** is always the complete deterministic `evaluation-report` document with `schema_version` `"2"` and `"document": "evaluation-report"`. Detail changes presentation only; it never changes the JSON.

The report carries the case label, action, supplied premises with assessment kind and source, the selected profile and premise keys, one entry per engine, summary judgment counts, projection groups over determinate judgments only, divergence notes, the consistency scope and notes, and the engine version and source revision. The summary also names execution-level counts explicitly with `engines_with_verdict`, `engines_without_verdict`, `determinate_judgments`, and `non_determinate_judgments`; the existing `determined` and `undetermined` names are retained with their execution-level meaning.

```json
{
  "schema_version": "2",
  "document": "evaluation-report",
  "case": {"label": "trolley_switch", "action": "A bystander pulls a railway switch...", "premises": []},
  "profile": {"contract_version": "1", "engine_ids": ["kantian"], "premise_keys": []},
  "summary": {
    "total": 1,
    "determined": 1,
    "undetermined": 0,
    "judgment_counts": {"determinate": 1}
  },
  "engines": [
    {
      "engine_id": "kantian",
      "display_name": "Kantian",
      "contract_version": "2",
      "implementation_id": "morals.philosophy.traditions.kantian:CorrectedKantianEngine",
      "canonical": true,
      "status": "determined",
      "judgment_status": "determinate",
      "partial_basis": false,
      "evaluand": "an action under a maxim",
      "question": "Can the maxim be willed as universal law, and does the action treat humanity as an end?",
      "interpretation_id": "kantian.dual-formulation-practical.v2",
      "maturity": "defensible-with-limitations",
      "premises": ["kantian.maxim_fails_conception"],
      "verdict": {
        "label": "Permissible From Inclination",
        "member": "PERMISSIBLE_FROM_INCLINATION",
        "verdict_type": "KantianMoralVerdict",
        "quality": "Permissible, but the action lacks moral worth because it is done from inclination",
        "judgment_status": "determinate"
      },
      "core_projection": "NEUTRAL",
      "missing": [],
      "constrained": [],
      "inapplicable": [],
      "branch_id": "permitted_from_inclination",
      "decisive_premises": ["kantian.maxim_fails_conception"],
      "considered_premises": ["kantian.humanity_used_merely_as_means"],
      "explanation": "The maxim can be conceived as universal law ...",
      "sources": ["Kant, Groundwork of the Metaphysics of Morals (1785)"],
      "public_sources": ["Kant, Groundwork of the Metaphysics of Morals (1785)"],
      "limitations": ["The case author supplies the maxim facts ..."]
    }
  ],
  "projection": {
    "scale": "GOOD/BAD/NEUTRAL",
    "groups": [{"core": "NEUTRAL", "engines": ["Kantian"]}],
    "caveat": "The GOOD/BAD/NEUTRAL core is a lossy comparison projection..."
  },
  "divergence_notes": ["Only one engine is determined; no cross-engine projection comparison is available."],
  "consistency": {"checks_run": [], "checks_skipped": [], "notes": []},
  "engine": {"version": "0.10.0", "revision": "...", "revision_scope": "builtin_engine_sources_only", "revision_authentication": false, "premise_contract_version": "1"}
}
```

Every engine entry always carries `status`, `judgment_status`, `partial_basis`, the contract's `evaluand`, `question`, `interpretation_id`, `maturity`, the read `premises`, the unresolved `missing`/`constrained`/`inapplicable` keys, `branch_id`, `decisive_premises`, `considered_premises`, `explanation`, `sources`, `public_sources`, and `limitations`. `verdict` and `core_projection` appear only when the engine returned a verdict. An engine that publishes no execution explanation has `explanation: null` and the report says the reason was not published; it never reconstructs one.

The `core_projection` is a lossy comparison device. Equal core values do not show that engines agree, and different core values do not show that one engine is wrong. The authoritative verdict is the engine's own verdict. Only determinate judgments enter the projection groups; inapplicable, insufficient-information, conflict, and undetermined outcomes are counted in `judgment_counts` and listed separately. An execution failure is not a report at all: the command exits with an error and no report is produced.

### The profile-result document

`build_profile_result_document(result)` remains the versioned machine document for a selected or partial evaluation. Its family is `"document": "profile-result"` with `schema_version` `"2"`. It records the action, effective assessment, definitions, readiness, selected identities, every determined or undetermined decision, consistency scope, and revision metadata. A determined decision carries its `judgment_status`, `partial_basis`, `branch_id`, `explanation`, `decisive_premises`, `considered_premises`, `sources`, and `limitations`; an undetermined decision carries its `outcome` and `judgment_status`. It is available from the Python API and is used by callers that need the assessment-layer fields; the CLI `run` presentation is the evaluation report.

### Keyed comparison, sweep, and batch

The Python API has keyed adapters (`build_keyed_comparison_document`, `build_keyed_sweep_document`, `build_keyed_batch_document`) with `schema_version` `"4"` and `"document"` values `"keyed-comparison"`, `"keyed-sweep"`, and `"keyed-batch"`. They evaluate through `run_case` and preserve each engine's determined or undetermined status and judgment status.

- A keyed comparison reports each side's case document, definitions, readiness, statuses, verdicts, consistency, and a premise diff over keyed entries. A row is `comparable` and reports `value_changed`/`core_changed` only when both sides are determinate judgments; a determined conflict or insufficient-information finding is not a comparable value change. The summary reports `non_determinate` separately. The two cases must share a declared profile and compatible definitions.
- A keyed sweep varies one exact integer, boolean, or enum premise. Every other entry stays as assessed. A point records the assessment, statuses, verdicts, and consistency; a transition records status changes, including a judgment-status change, and reports a verdict change only between determinate judgments. A stable run records its `judgment_status`; `verdict` and `core` are `null` for a non-determinate run. List, mapping, and text premises are reported as unsupported rather than given an invented domain.
- A keyed batch preserves per-engine statuses and groups cases by declared profile and action. Verdict and core distributions are computed only within a group and only over determinate judgments; a determined non-determinate finding is counted in `non_determinate`, never in the GOOD/BAD/NEUTRAL distributions. Unrelated actions or profiles are never pooled. `partial` means some engines produced a verdict and some did not.

The version-1 and version-2 complete-case comparison, sweep, and batch documents remain available for their existing callers. The version-2 forms record a selected profile and preserve the old complete-case semantics.

## JSON format and document families

A complete case input (legacy) looks like the bundled case files: `action_description` plus the six nested premise objects, with enum member names as case-sensitive strings. A keyed case document is the canonical input described above. The generated table below lists the curated public cases; the `suicide` case is bundled for regression testing but is deliberately excluded from public surfaces.

{% include generated/case-inventory.md %}

| Input or output | Identity | Version |
| --- | --- | --- |
| Keyed case input | `format: "objective-morality-case"`, `version: "1"` | `1` |
| Assessment input | `format: "objective-morality-assessment"`, `version: "1"` | `1` |
| Complete case input | `MoralContext` JSON, no `format`/`version` | input schema `1` |
| Evaluation report | `document: "evaluation-report"`; `schema_version` | `2` |
| Profile result | `document: "profile-result"`; `schema_version` | `2` |
| Complete result | No `document` field; `schema_version` | `1` |
| Comparison | shape; `schema_version` | `1` complete, `2` selected, `4` keyed |
| Sweep | shape; `schema_version` | `1` complete, `2` selected, `4` keyed |
| Batch | shape; `schema_version` | `1` complete, `2` selected, `4` keyed |
| Sufficiency analysis | `document: "sufficiency"`; `schema_version` | `2` |
| Analysis domain/prior/cost input | `format` and `version` on the document | `1` |
| Audit record | no `schema_version` for version 1; `"2"` selected complete; `"4"` keyed | `1` / `2` / `4` |

An explicit selected profile is signalled by `profile` in the version-2 adapter documents and by the `profile` block in the version-2 audit record. A keyed document is identified by its `format`/`version`; a keyed adapter document by its `"document"` field. A consumer should reject an unsupported version rather than guessing.

## CLI

The `morals` command is a one-shot interface to the same engine. The installed console script and `python3 -m morals` behave identically. Most commands are one-shot; `morals new --interactive` adds the optional Twenty Questions authoring flow, which uses the same premise contracts and writes the same keyed case document.

```sh
morals --help
morals --version          # 0.10.0
```

With no arguments, `morals` prints a concise quick start with runnable examples and exits 0. `morals --help` prints the full command reference. It does not run the demo; use `morals demo` for that.

| Command | What it does |
| --- | --- |
| `morals demo` | Compare the trolley switch and footbridge side by side for 13 selected traditions. |
| `morals run INPUT` | Evaluate a keyed case document, complete case, or assessment document through the selected engines, or all canonical engines by default. `INPUT` is a JSON file, `-` for standard input, or `--case NAME` for a bundled public keyed case. |
| `morals analyze INPUT` | Report finite determination, relevance, reasons, acquisition, symbolic evidence, profile determination, and budget use. Symbolic requests currently return `UNSUPPORTED` for every canonical engine. |
| `morals validate INPUT` | Validate a keyed case document, complete case, or assessment and report readiness. |
| `morals new [--case NAME]` | Write a keyed case template, export the bundled keyed case, or author interactively. `--document-format complete` without `--case` writes a blank legacy template. |
| `morals compare INPUT INPUT` | Compare two keyed case documents, complete cases, or assessment documents. Bundled keyed cases can be named with `--case`. |
| `morals sweep INPUT` | Vary one exact scalar premise across a range or a set of values. |
| `morals batch [INPUT ...]` | Evaluate many keyed case documents, complete cases, or assessment documents and report descriptive aggregates. |
| `morals schema` | Print the JSON Schema for a case input. `--document-format complete` prints the legacy complete-case schema. |
| `morals replay FILE [--allow-semantic-match]` | Replay or re-evaluate a saved audit record; strict by default. |
| `morals engines` | List canonical engine IDs, names, contract versions, premise counts, and verdict values. |
| `morals requirements` | Show the selected profile's premise requirements and interpretations. |
| `morals cases` | List the 35 public bundled keyed cases, one line per case. |

```sh
morals run --case trolley_multitradition --detail verbose
morals run --case trolley_switch
morals run case.json --format json
morals run case.json --engine rawlsian --detail verbose
morals run partial.json --engine rawlsian --format json
morals run partial.json --engine rawlsian --require-determined
morals analyze partial.json --engine rawlsian --reason
morals validate case.json --engine rawlsian
morals requirements --engine rawlsian
cat case.json | morals run - --engine rawlsian --format json
morals new -o my_case.json
morals new --case trolley_switch -o my_case.json
morals new --case trolley_multitradition -o my_case.json
morals compare case.json modified.json
morals sweep case.json --premise kantian.maxim_fails_conception --values false,true
morals batch --bundled
```

`--engine` is repeatable and accepts stable IDs or exact display names; `compare`, `sweep`, and `batch` accept it as well. Without `--engine`, `run` evaluates every canonical engine. An undetermined decision and a non-determinate judgment are valid outcomes and exit 0; `run --require-determined` still writes the report but exits 1 when any selected engine is undetermined or its judgment is not determinate. Malformed input, an unsupported document family or version, and an unknown engine exit 1.

`compare` accepts keyed case documents, complete cases, and assessment documents as file inputs, and bundled keyed cases directly with `--case`. It reports verdict and judgment-status differences first, followed by the full engine table and premise differences at standard detail. A row compares verdict values only when both sides are determinate judgments; a determined conflict or insufficient-information finding is not a comparable value. The two cases must share a declared case profile and compatible definitions. `sweep` requires the case entry for the swept key to be exact and supports only integer, boolean, and enum premises; a list, mapping, or text premise is refused rather than given an invented domain. Its summary separates stable determinate verdicts, unchanged non-determinate outcomes, unchanged no-verdict outcomes, verdict transitions, judgment-status transitions, and execution-status changes. `batch` accepts keyed documents, complete cases, and assessment documents; it groups cases by declared profile and action, and distributions are computed only inside a group and only over determinate judgments. A determined non-determinate finding is counted in `non_determinate`, never in the GOOD/BAD/NEUTRAL distributions. A batch of successfully evaluated cases exits 0 even when judgments are unresolved; `--require-determined` makes unresolved judgments exit 1. Genuine input or execution errors always exit 1; undetermined is never counted as `NEUTRAL`.

Every output-producing command accepts `-o/--output FILE`; the default is standard output. `run` accepts `-f/--format text|json|markdown` and `--detail summary|standard|verbose` (`full` is an alias for `verbose`). `validate` supports `text` and `json`; `replay`, `engines`, `requirements`, and `cases` support `text`, `json`, and `markdown`. An output file that resolves to the command's own input file is refused, as is a path that would overwrite a packaged case.

### Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Success: help, version, demo, a completed evaluation (any verdict), validation, a written case file, schema, a matching replay or accepted semantic match, engines, requirements, cases, a valid analysis (including unsupported, conditional, incomplete, unknown, or counterexample results), or a soft budget stop |
| 1 | Runtime error: missing or unreadable file, invalid UTF-8, invalid or too-deeply-nested JSON, a number too large to parse, invalid case or document, malformed analysis input, replay mismatch, output write failure, refusing to replace an existing file without `--force`, refusing to overwrite a packaged case, input/output collision, a sweep that cannot be built, a batch with a failed case or an unmet `--require-determined`, a hard analysis budget stop, or an unmet strict-determination gate |
| 2 | Usage error: missing or conflicting input, mixed comparison inputs, an invalid sweep domain, an evaluation cap exceeded, unknown flag, conflicting analysis inputs, domain plus preset, prior/cost mismatch or multi-engine use, an empty engine token, multi-engine foil, or an invalid budget override |
| 141 | A downstream pipe closed (128 + SIGPIPE). The command writes no traceback and silences the final flush. |

An unfavorable moral verdict is not a failure. `morals run --case mass_surveillance` exits 0 even when the engines return unfavorable verdicts. With `--format json`, a runtime or usage error is written to standard error as a JSON document with an `error`, an `error_type`, and an `"errors"` list when the case failed validation. A strict-gate failure is also JSON on standard error when JSON output was requested; standard output remains a complete valid report.

`morals cases` lists only the public keyed inventory. The `suicide` reconstruction remains in `tests/fixtures/legacy_cases/` and in the nonpublic keyed document catalog for regression; it is never listed, and `--case suicide` is refused. The current demo uses the keyed trolley switch and footbridge cases.

## Scripts and generated docs

| Script | What it does |
| --- | --- |
| `python3 -m scripts.generate_docs` | Regenerates the data, README blocks, example output, enum/value/case inventories, and the saved audit record. `--check` writes nothing and fails if anything is stale. |
| `python3 -m scripts.generate_research_reports` | Regenerates the checked-in real CLI outputs under `docs/research/reports/` for every presentation level and document family, preserving each page's front matter. |
| `python3 -m scripts.build_versioned_docs --staging build/pages --check` | Builds the root, `/dev/`, and archived documentation versions and runs the rendered localization and internal-link checks. |
| `python3 -m scripts.generate_comparison` | Refreshes `docs/_data/trolley.json` for the homepage. |
| `python3 -m scripts.generate_gallery` | Explains why the 0.7-era `docs/_data/gallery.json` is a frozen historical record; it does not regenerate the retired verdicts. |
| `python3 -m scripts.check` | Runs ruff, ruff format check, mypy, pytest, `generate_docs --check`, and `generate_agent_integrations --check`. |
| `python3 -m scripts.benchmark` | Measures representative workloads with median timings and distinct memory metrics. |
| `python3 -m scripts.replay_audit <file>` | Replays a saved complete-case audit record and reports the verdict, decision, profile, contract-identity, package-version, engine-revision, and policy-version comparisons. |
| `morals/data/catalog.py` | Not a command; the module exposes the canonical `BUNDLED_CASES`/`PUBLIC_CASES` keyed names and the historical documentation tuples. |

CI runs pytest and `generate_docs --check` on Python 3.11, 3.12, 3.13, 3.14, and 3.15, with a non-blocking experimental 3.16 job. Linting is local only; `scripts.check` is the local gate.

## Packaging and Python API

Objective Morality 0.10.0 was published on 2026-12-13 as an immutable GitHub Release, on TestPyPI, and on PyPI. It adds the public guided-authoring helpers and the separately versioned MCP server; no philosophical rule or canonical verdict changed. The package requires Python 3.11 or later and has no runtime dependencies; the optional interactive authoring extra is installed by default by the Homebrew formula. The 0.9.1, 0.9.0, 0.8.1, 0.8.0, 0.7.0, and 0.6.0 releases remain available.

The separate `objective-morality-mcp` 0.1.0 server was published on 2026-12-13 and is described in
the [agent guide]({{ '/agents/' | relative_url }}). Its
[MCP Registry listing](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.mthomason/objective-morality)
is active with version 0.1.0.

```sh
python3 -m pip install objective-morality
python3 -m pip install -e ".[dev]"   # contributors, from a clone
morals --help     # console script, same as python3 -m morals
```

The public API is the `morals` package root: `from morals import ...`. It exports the complete-case types (`MoralContext` and its nested types), the legacy verdict types, the engines and `MoralEngineRunner`, `MoralContextManager`, the guardrail policy and replay functions, the complete-case schema and result builders, and the contract/assessment surface (`PremiseDefinition`, `EngineContract`, `PremiseBinding`, `ProfileContract`, `AssessedCase`, `Assessment`, `IntegerRange`, `ValueSet`, `EngineDecision`, `ProfileResult`, `PREMISE_DEFINITIONS`, `build_assessment_schema`, `validate_assessment_for`, `build_profile_result_document`).

The 0.8 and 0.9 surfaces add:

- The canonical-default aliases `DEFAULT_ENGINE_REGISTRY`, `EXPANDED_ENGINE_REGISTRY`, `EXPANDED_ENGINE_IDS`, `EXPANDED_DISPLAY_NAMES`, and `expanded_runner()`. The canonical registry itself is an internal module; consumers use the package-root aliases and `morals engines`.
- `CASE_DOCUMENT_FORMAT`, `CASE_DOCUMENT_VERSION`, `CaseDocumentError`, `LoadedCase`, `load_case_document`, `parse_case_document`, `build_case_document_schema`, `build_case_document_template`, `definitions_from_profile`, `case_document_from_context`, `write_case_document`, `BUNDLED_DOCUMENT_CASES`, `CANONICAL_DOCUMENT_PROFILE`, and `load_bundled_document_case`.
- `build_evaluation_report`, `EvaluationReport`, `render_text`, `render_markdown`, `report_document`, `REPORT_SCHEMA_VERSION`, `REPORT_DOCUMENT_KIND`, `REPORT_DETAIL_LEVELS`, and `PROJECTION_CAVEAT`.
- The keyed adapters: `build_keyed_comparison_document`, `compare_keyed_assessments`, `build_keyed_sweep_document`, `keyed_sweep_support`, `keyed_sweep_premise_kind`, `build_keyed_batch_document`, and the `*_KEYED_SCHEMA_VERSION` constants; `status_verdicts`, `evaluation_document`, `normalize_keyed_case`, `KeyedCaseInput`, and `case_document_from_input`.
- The keyed audit surface: `KeyedAuditRecord`, `build_keyed_audit_record`, `replay_keyed_audit`, `replay_keyed_audit_file`, `KeyedReplayReport`, and `AUDIT_KEYED_SCHEMA_VERSION`.

The 0.10 surface adds the public guided-authoring and resolver helpers used by the local MCP server:
`start_agent_authoring`, `advance_agent_authoring`, `AUTHORING_PROTOCOL_VERSION`, `AgentAuthoringError`,
`STARTER_ENGINE_IDS`, `load_public_document_case`, `document_case_kind`, and
`parse_premise_constraint`. These are additive; no philosophical rule, premise definition, canonical
verdict, or existing document schema changed. In the guided protocol, a `skip` only defers an
unanswered question; changing a confirmed answer requires an explicit revision or `remove`, and a
misdirected skip returns `skip_conflicts_with_answer`. The separately versioned MCP server lives in
`integrations/mcp/`. The Claude Code plugin's local provisioning launcher lives in
`integrations/mcp_launcher/`; `scripts/generate_agent_integrations.py` packages it into the generated
MCP bundle, and `scripts/generate_plugin_lock.py` maintains its hash-pinned runtime lock. The agent
routes are documented in the [agent guide]({{ '/agents/' | relative_url }}).

The 0.7 sufficiency surface remains: `analyze_sufficiency`, `build_sufficiency_document`, `SufficiencyAnalysis`, `EngineSufficiency`, the analysis record and status types, the budget types, and the explicit prior/cost models. These names are resolved lazily on first access so `import morals` does not load the computation or analysis adapters.

`morals.__version__` is the package version. It is declared in `morals/_version.py` and `pyproject.toml`; bump both together at release time. `morals/py.typed` marks the package as typed.

In 0.2.0 the `MoralContext.to_json` and `MoralContext.from_json` convenience methods were removed. In 0.3.0 the console script became a one-shot CLI and the bundled cases moved into the package. In 0.4.0 the CLI gained `new` and `compare`. In 0.5.0 it gained `sweep` and `batch`. The 0.6 and 0.7 releases added the contract, assessment, selection, adapter, and sufficiency surfaces. The 0.8 work replaces the eight-engine default with the canonical 28-engine profile and makes the keyed case document and evaluation report the first path.

## Extension points

- **Read the 0.8 engine authoring guide:** [0.8 engine authoring guide]({{ '/design/0.8-engine-authoring/' | relative_url }}) gives the file layout, premise and verdict rules, tests, and research record for a new tradition.
- **Read the second-pass integration decisions:** [0.8 second-pass integration decisions]({{ '/design/0.8-second-pass/' | relative_url }}) records the canonical registry, keyed case model, report, historical replay, and the analysis projection scope.
- **Migrate a 0.7 caller:** [Migrating from 0.7 to 0.8]({{ '/design/0.8-migration/' | relative_url }}) lists the profile change, case conversion, report levels, document schemas, intentional verdict changes, and the historical replay boundary.
- **Check interpretation scope and maturity:** [engine maturity and interpretation scope]({{ '/maturity/' | relative_url }}) lists each engine's evaluand, declared interpretation, evidential maturity, and public sources.
- **Use the implemented contract layer:** [Premise contracts and assessments]({{ '/design/premise-contracts/' | relative_url }}) documents the definitions, engine contracts, typed views, assessed cases, and profile-result document.
- **Start the current workflow:** [Start with the canonical profile]({{ '/guides/getting-started/' | relative_url }}).
- **Analyze a partial case:** [Analyze a case]({{ '/guides/analyze/' | relative_url }}).
- **Read the analysis vocabulary:** [Analysis semantics]({{ '/research/analysis-semantics/' | relative_url }}).
- **Review acceptance:** the [0.7.0 release acceptance and publication record]({{ '/design/0.7-acceptance/' | relative_url }}) and the [0.8.0 release acceptance and publication record]({{ '/design/0.8-acceptance/' | relative_url }}) cover the completed releases, artifact digests, workflows, and verified publication.
- **Add a case:** [Add a case]({{ '/guides/add-a-case/' | relative_url }}). The canonical path is a keyed case document; a legacy complete case needs `MoralContext` and a catalog entry if it is public.
- **Add an engine:** [Add a framework]({{ '/guides/add-a-framework/' | relative_url }}). Define a contract, a frozen premise view, and `evaluate_case`, register it on one runner, and add tests and a research page. The coordinator integrates a canonical registration.
- **Add a verdict type:** subclass `PhilosophicalMoralValue`, implement `to_core()` and `moral_quality()`, and decide whether the new type needs a new consistency check or a reporting detail attribute.
- **Add an enum member:** do this deliberately. `DutyType` is closed because the Rossian rule assumes its seven members. Update the reference, the generated inventory, and the tests.

## Limitations and non-goals

- **Not a moral oracle.** The engine compares explicit models; it does not discover a single correct answer.
- **No resolution engine.** When models disagree, the runner reports the disagreement. It does not decide which model wins, and it does not average the verdicts.
- **The comparison projection is lossy.** `GOOD`/`BAD`/`NEUTRAL` does not exhaust a tradition's verdict. Equal core values are not agreement in reasoning; different core values are not proof that one engine is wrong.
- **First-pass traditions.** Twenty engines are declared first-pass readings. Their research pages state what was inspected, what is contested, and what remains unmodeled. A determined verdict is the implemented rule's result, not a claim that the tradition has been exhaustively captured.
- **Case-supplied judgments.** Many engines depend on assessor judgments such as "the maxim fails conception," "the action is in the mean," "the principle could reasonably be rejected," or "the least advantaged index is 4." The engine applies the rule; it does not verify those judgments.
- **Limited text parsing.** The corrected engines do not parse the action description. The action text names the case and is recorded; the premises carry the ethically relevant facts.
- **Proxies and coarse devices.** Ross's three degrees, the Rawlsian primary-goods index, the capability status map, the contractualist burden scale, and the utilitarian integers are modeling devices. Name the proxy when you rely on it.
- **No empirical calibration.** The interpretations and coarse scales are choices, not estimates from a study.
- **No LLM in the loop.** The engine does not call a model and does not know facts outside the case.
- **No persistence beyond JSON.** The engine does not keep a database. The guardrail module writes a JSON audit record; the caller decides where to store it.
- **Not legal, medical, or safety advice.** A provider's release policy remains the provider's responsibility.

## Audit-trail recipe: historical records and re-evaluation

The guardrail functions build three generations of audit record.

- **Version 1 (unversioned):** a complete `MoralContext` premises record and the retired default profile's verdicts. It predates contract identities and has no `schema_version` or `profile` field. Replay validates the recorded premises strictly, re-runs them under the current default profile, and compares verdicts, policy decision, package version, source revision, and policy version. Contract identities, revision-scope metadata, and the premise-contract version are not available to compare. A historical record whose complete classic premises do not satisfy the corrected engines' new contracts will re-evaluate them as undetermined, so it will not reproduce its recorded verdicts. Genuine version-1 records keep their shape and remain replayable as history; use the release artifacts that produced them to reproduce their original output.
- **Version 2 (`schema_version: "2"`):** a selected complete-case profile. It adds a `profile` block with each engine's ID, display name, contract version, implementation ID, canonical flag, and revision coverage. Replay selects exactly the recorded profile. A recorded custom implementation, an unregistered engine, or an implementation-identity mismatch is unsupported and raises rather than substituting canonical code. A changed contract version alone is metadata drift that a semantic match may accept. The same corrected-contract limitation applies to a historical version-2 record whose selected engines now read new premises.
- **Version 4 (`schema_version: "4"`, `document: "keyed-audit"`):** the 0.8 keyed record. It stores the complete keyed case document, the selected profile's canonical identities, each engine's determined or undetermined outcome with its judgment status and execution path, the revision identities, the consistency scope, and a deterministic explanation identity. Replay parses the stored document against the recorded profile, re-evaluates it through `run_case` under the recorded canonical implementations, and reports recorded versus re-evaluated statuses and verdicts. The explanation entry fields are part of the recorded outcome, so a schema change that adds a field requires a new record version rather than a silently non-matching replay.

The version-4 replay distinguishes the **historical record** from its **re-evaluation**. `recorded_verdicts` is what the record says happened. `reevaluated_verdicts` is what the current recorded implementations produce from the stored case. `status_match` and `verdicts_match` compare them. `semantic_match` requires the case, statuses, verdicts, and profile to match. `strict_match` (also `exact_match`) additionally requires the package version, engine source revision, contract identities, revision metadata, premise-contract version, and explanation identity to match. `rules_changed` is true when the revision, contract, or premise-contract version changed. A rule change therefore never produces an exact match, even when the stable verdicts happen to agree.

The explanation identity is a SHA-256 digest over the canonical JSON of the keyed case document, the recorded profile, and the recorded per-engine outcomes. It names the inputs an explanation would be built from. It is not proof that an explanation exists and is not an authentication signature.

Replay is a reproducibility check, not proof that a record was never edited: a changed premise can yield the same verdict, and an edit that preserves every output would pass. Store the record in an append-only or signed store if provenance matters. `morals replay --allow-semantic-match` accepts matching results with metadata drift, prints a warning, and exits 0; the report still exposes the field-level differences. A semantic match is a statement about verdicts, statuses, profile, and policy, not authentication of the record.

The engine revision is a SHA-256 digest over every module that can change a verdict: all of `morals/philosophy/` plus `morals/adapters/serialization.py`. Provider policy, revision tracking, and the CLI are excluded. Historical records keep the revision they recorded; replay reports a mismatch rather than rewriting them. Bump `POLICY_VERSION` when the provider's release policy changes. Do not put wall-clock time inside the engine; the caller supplies the timestamp.

## Glossary

- **Keyed case document:** the canonical JSON input. It maps premise keys to exact, constrained, or inapplicable entries, and an absent key means unknown.
- **Assessment:** one premise entry. `exact` supplies a value; `constrained` supplies an admissible set; `inapplicable` supplies a reason why the premise does not apply.
- **Determined:** every premise the engine's contract reads is exact, so the engine produced its verdict.
- **Determinate judgment:** the verdict reports a moral conclusion. A determined engine can publish a non-determinate judgment (inapplicable, insufficient information, or conflict); that is not counted as a moral conclusion and is excluded from the projection groups.
- **Undetermined:** at least one required premise is missing, constrained, or inapplicable. It is not a verdict and not `NEUTRAL`.
- **Inapplicable:** the premise does not apply. It is a reason for an undetermined decision, not a neutral value. An engine whose own question does not apply can return a determined `NOT_APPLICABLE` verdict with judgment status `inapplicable`.
- **Contract conflict:** two incompatible definitions claim the same premise key. The evaluation is rejected rather than comparing different premises.
- **Comparison projection:** the lossy `GOOD`/`BAD`/`NEUTRAL` mapping of a tradition-specific verdict. It is for comparison only.
- **Declared case profile:** an optional profile name on a keyed case. Comparison and batch group only cases with the same declared profile and action.
- **Prima facie duty:** a duty that is binding unless it conflicts with a stronger duty. Ross's seven duties are fidelity, reparation, gratitude, justice, beneficence, self-improvement, and non-maleficence.
- **Universalizability:** the Kantian test of whether a principle could be adopted by everyone without contradiction.
- **Categorical imperative:** Kant's test of a maxim that binds regardless of desire.
- **Veil of ignorance:** Rawls's device for choosing principles without knowing one's place in society.
- **Eudaimonia:** Aristotle's flourishing, the end of virtuous activity.
- **Ethics of care:** an approach that starts from relationships, dependence, and concrete needs rather than abstract rules.
- **Convergence:** different traditions reaching the same verdict for different reasons.
- **Audit trail:** the record of inputs, evidence, verdicts, versions, and decisions that lets a reviewer replay or re-evaluate a judgment.
