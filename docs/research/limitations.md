---
layout: landing
title: Limitations and register
description: "The prioritized register of what the research found wrong, simplified, or missing in Objective Morality, with evidence and a recommended response."
permalink: /research/limitations/
untranslated: true
---

# Limitations and register

> **0.8 status note (2026-12-10).** This register documents the 0.7-era eight-engine architecture
> and preserves its findings as research provenance. The 0.8 canonical engines replace the Ethics
> of Care keyword parser, the Rossian additive score, and the Utilitarian fallback discussed below;
> those descriptions are historical, not current engine behavior. The 0.8 contracts publish their
> own limitations in the [reference]({{ '/reference/' | relative_url }}), the
> [maturity inventory]({{ '/maturity/' | relative_url }}), and each tradition's research page.

This is the synthesis of the research workstream: what the eight engines actually compute, where
that diverges from the traditions they name, which limits are deliberate simplifications and
which are defects, and what to do next.

Two labels are used throughout.

- **Established** — a fact about the code, reproducible, and not contested.
- **Preliminary** — an interpretive judgment of this research. It has been through an AI critical
  review, but that is not academic peer review.

Every software claim links to a reproducible probe in [Engine experiments](/research/experiments/)
or to the engine source. Every philosophical claim links to a [tradition audit](/research/traditions/)
that records its sources and library gaps.

## 1. The central architectural finding

**Established.** The engines are deterministic classifiers of pre-encoded premises, not reasoners
over an action. `MoralContext` carries the moral facts already decided — `universalized_result`
(two booleans), `consequences` (integers), `cooperative_outcome`, `trust_impact`, `agent`, and
`duty_assessment` — and each engine maps those facts to a verdict. The action text is read only
for keyword matching in the Ethics of Care engine. An empty `MoralContext()` yields four core
`GOOD` verdicts and no `BAD`, because absence of an adverse premise is read as positive
(Experiments, Finding 1).

**Consequence.** "The engine says X" means "given these premises, this classifier returns X." The
hard philosophical work — deciding universalisability, measuring utility, weighing duties,
judging character — happens in whatever fills the context, and the engine does not check it. This
is defensible as a comparison-and-teaching architecture. It is not a claim that the engine
performs the tradition's reasoning, and the documentation must say so plainly.

## 2. Philosophical inaccuracies and category errors

These are the findings most likely to mislead a reader who takes an engine's verdict as the
tradition's view. Each row's **code behavior is established**; the judgment that it is a gap is
**preliminary**, except where the row names a **demonstrable incompatibility**, which the audit
supports on the inspected text.

**Four kinds of finding.** This register keeps apart: a **software defect** (behavior that
contradicts the code's own contract, reproducible — for example, the Care truncation); an
**unsupported implementation choice** (a design decision the literature does not supply — for
example, the Care weight table); a **recognized philosophical disagreement** (scholars disagree,
and our reading is one — for example, whether care ethics permits quantification); and a
**demonstrable incompatibility** (the implementation conflicts with a specific, well-supported
interpretation — for example, Rawls's institutional subject versus an action-level verdict).
They are not interchangeable, and the evidence each requires differs.

| Engine | Kind | The gap | Evidence |
| --- | --- | --- | --- |
| Rawlsian | Demonstrable incompatibility | A sign test on `societal_trust_change`; no veil, two principles, or difference principle; the 1958, 1971, and 1985 texts take institutions or the basic structure as the subject, but the engine judges one action | [Rawlsian audit](/research/traditions/rawlsian/) |
| Contractualist | Unsupported implementation choice | Reads `breach` or the sign of trust; no principles, reasonable rejection, or standing to object; the docstring conflates Scanlon with a veil of ignorance | [Contractualist audit](/research/traditions/contractualist/) |
| Nietzschean | Unsupported implementation choice | `MASTER_BAD` is unreachable and no master verdict occurs on the 14 public cases; an action with neutral Nietzschean inputs is "Slave Good"; `to_core` maps both master-good and slave-good to `GOOD` | [Nietzschean audit](/research/traditions/nietzschean/) |
| Rossian | Unsupported implementation choice | A fixed additive score with a rigid hierarchy where Ross denies general rules; treats duties as commensurable when Ross gives no arithmetic | [Rossian audit](/research/traditions/rossian/) |
| Kantian | Unsupported implementation choice | Does not compute universalisation; applies an OR of two case-supplied booleans; perfect and imperfect duty collapse; the humanity and autonomy formulas are absent | [Kantian audit](/research/traditions/kantian/) |
| Utilitarian | Unsupported implementation choice | A single-action sign test; no measurement, aggregation over persons, or comparison of alternatives; `individual_impact` is unread | [Utilitarian audit](/research/traditions/utilitarian/) |
| Aristotelian | Unsupported implementation choice | Labels an occasion, not character; the zero-flourishing branch ignores the virtue and vice lists; the test suite asserts `VIRTUOUS` for an action described as exploiting a close relationship | [Aristotelian audit](/research/traditions/aristotelian/) |
| Ethics of Care | Unsupported choice + recognized disagreement | A cardinal weight table is an unsupported implementation choice; whether care ethics permits any numerical representation is a recognized scholarly disagreement we cannot settle from Noddings alone; the direction of care is unrepresented | [Ethics of Care audit](/research/traditions/ethics-of-care/) |

**Cross-cutting (established mapping, preliminary significance):** the shared scale maps each
tradition's permitted, just, or right verdict to core `GOOD` (`values.py`). A merely permitted act
is therefore indistinguishable from a good or obligatory one in the comparison table
(Experiments, Finding 7). This flattens the very disagreements the engine is meant to surface.

## 3. Numerical and algorithmic behaviors

These are reproducible. They are not all defects: the Care truncation is a fault against the
engine's own stated intent, while the Rossian threshold and the Utilitarian fallback are
deliberate choices whose consequences are unsupported, not contradictions of the code's contract.

- **Ethics of Care truncation — software defect (established).** `_evaluate_relationship_impact`
  returns `int(score)` and compares to `> 1` / `< -1`, so a net-positive relational impact below
  2 is read as neutral. Nurturing a friendship, sibling bond, or marriage is `NEUTRAL`
  (Experiments, Finding 2). Weakening a friendship is also `NEUTRAL`. This contradicts the
  engine's own stated intent that nurturing a relationship is caring.
- **Rossian uncertainty threshold — unsupported implementation choice (established behavior).**
  Adding a duty to a side is monotone in the core order (verified exhaustively): it never
  reverses the moral direction. But the threshold counts duties and relationships, so an empty
  assessment is `CONFLICTING` rather than "no information," and adding relationships can move any
  definite verdict toward `CONFLICTING` — including `PERMISSIBLE` to `CONFLICTING` — without
  changing the duties (Experiments, Finding 3). Five of the fourteen public cases are
  `CONFLICTING`. Whether counting entries as uncertainty is a defect or a design is a judgment.
- **Utilitarian fallback — unsupported implementation choice (established behavior).**
  `int(net_utility * factor)` truncates toward zero and substitutes `net_flourishing` at exactly
  zero, so a small utility of either sign loses its sign. The verdict remains monotone in
  `net_utility` for a fixed flourishing (no reversal); the concern is a discontinuity and an
  information loss. On `trolley_switch` (LONG, flourishing 4), a loss of 1 is discarded and
  reported `PERMISSIBLE`, while a loss of 2 is `IMPERMISSIBLE` (Experiments, Finding 4). Whether
  the fallback is a legitimate proxy is a judgment.
- **Weight truncation across the time horizon — unsupported implementation choice (established).**
  Rossian and `effective_utility` truncate `int(weight * modifier)`, losing up to 0.9 and making
  the horizon a coarse switch. The truncation is deliberate; its cost is the concern.

**Recommended response (not done in this workstream):** fix the Care truncation; decide whether
the Rossian threshold and the Utilitarian fallback are defects or design choices; state exact
arithmetic or documented ordinal comparisons instead of `int()` truncation; add monotonicity
tests; separate "insufficient premises" from "genuine conflict." Any verdict change is an
intentional behavior change requiring a fixture update, a new test, and a MINOR release increment.

## 4. Deliberate simplifications that need clearer documentation

The reference already names several proxies; they deserve to be visible at the verdict, not only
in a limitations section.

- **Proxies (established).** Trust change stands in for Rawlsian justice; flourishing and
  stability for Aristotelian character; power expression and flourishing for Nietzschean
  life-affirmation.
- **Premise-driven design (established).** The engine classifies; the caller reasons. This should
  be the first sentence of any "what the engine does" claim.
- **Single-action, non-comparative (established).** Utilitarian, Rossian, Contractualist, and
  Rawlsian judge one action in isolation; utilitarianism and Rawlsian justice are comparative or
  institutional, and Scanlonian contractualism tests principles, not single acts.

## 5. Missing representational capabilities

Grouped by what a more faithful model would need. None requires changing the engine in this
workstream; each is a candidate for future design.

- **Kantian:** a maxim type, a willing predicate, an effectiveness condition, a universalisation
  relation, and separate perfect/imperfect duties. The automated-Kantian-Ethics formalisation
  shows the shape and the cost.
- **Utilitarian:** alternatives to compare, person-level aggregation, and a stated value theory.
- **Rawlsian:** a distribution and a worst-off position, plus an institutional mode.
- **Aristotelian:** character dispositions, *phronesis*, degrees of virtue, and a history of
  habituation, rather than a single occasion's label.
- **Contractualist:** principles, the standing to object, and the reasons individuals have,
  rather than a breach flag and a trust integer.
- **Rossian:** degrees of duty, closeness, and promise seriousness; ordinal or partial-order
  comparison; an admissible-act set.
- **Nietzschean:** reactive psychology (ressentiment), self-reverence, and a perspective-indexed
  output rather than a single grade.
- **Ethics of Care:** a directed relation (who cares for whom), an explicit need, and
  responsiveness rather than outcome.
- **Cross-cutting:** causal structure and responsibility; credences and moral uncertainty;
  permission versus obligation versus moral worth.

## 6. What prior art offers

- **Formal verification** (LogiKEy, automated Kantian ethics): machine-checked runner invariants
  and proof-carrying audits are concept-reusable; the code is largely unlicensed, so cite and
  reimplement, do not copy.
- **Causal agency and explanation** (HERA): richer causal models and explanation machinery; its
  probabilistic proposal is unimplemented even upstream.
- **Reproducible generation and consistency probes** (switchyard): a seedable generator and a
  reframing-and-noise-floor method are directly useful for testing our cases.
- **Moral uncertainty** (deliberatio): expected choice-worthiness is a policy layer, not a core
  engine change, and it needs the intertheoretic scale our runner deliberately avoids.
- **Benchmark methodology** (ETHICS): a foil, not a test we can pass; passing it is not being
  ethical.

## 7. Additional traditions and research opportunities

Adding more traditions (Divine Command, Existentialist, Buddhist) is on the roadmap. The research
suggests a sequence rather than a veto: adding traditions before documenting the current reading
and its gaps multiplies the same category errors. The higher-value next steps are the ones below.

**Preliminary classification (2026-12-07).** This is an orientation judgment from the expanded
library and the new SEP entries, not a result of new engine experiments, and it is not a roadmap
commitment. The distinctions matter more than the labels.

| Candidate | Preliminary classification | Why |
| --- | --- | --- |
| Divine command / natural law | Plausible engine after an authority-and-law premise model | It can be stated as rule- and authority-based premises, but the Euthyphro dilemma and the natural-law account of practical reason must be represented, not assumed. |
| Confucian ethics | Plausible engine, but relational premises are required | Roles, *li*, cultivation, and relational obligation do not fit a single-agent consequence/duty schema; the existing relationship premises are a start, not a model. |
| Mohism | Plausible comparative engine | Impartial concern (*jian ai*) and collective benefit give a distinctive consequentialist alternative to the Utilitarian engine. |
| Stoicism | Plausible engine, with a virtue/agency premise model | The dichotomy of control, *oikeiosis*, and rational agency are representable, but the school is internally diverse. |
| Buddhist ethics | Supporting research first; an engine only after tradition-specific work | Intention, non-harm, compassion, and cultivation are central, but Theravada, Mahayana, and Vajrayana accounts differ; there is no single algorithm. |
| Hindu and Jain ethics | Supporting research first | Duty, attachment, *ahimsa*, and karma are substantive, but the traditions are internally diverse and the primary-text coverage is uneven. |
| Existentialist ethics | Supporting research, not a decision procedure | Freedom, authenticity, bad faith, and ambiguity are diagnostic concepts; existentialism does not supply a standardized verdict rule. |
| Nietzschean revaluation | Already an engine, but the current one is a proxy | The audit's finding stands; richer reactive psychology and perspectival output need a different representation. |
| Ubuntu / African relational ethics | Plausible engine, but requires a communal-personhood model | Relational personhood and communal obligation are not individual utility or duty premises; the literature is internally diverse. |
| Pragmatism | Supporting research | It offers a method of inquiry and experimentalism, not a settled normative decision procedure. |
| Rights-based ethics | Supporting research / shared abstraction | Hohfeldian incidents (claim, liberty, power, immunity) could become a premise vocabulary; it is not a separate tradition with one verdict rule. |
| Discourse ethics | Supporting research | The ideal speech situation and universalization are procedural; they inform premise justification, not a per-action classifier. |
| Republican and communitarian ethics | Supporting research | Non-domination, civic virtue, and the common good are diagnostic and institutional; they do not reduce to one action-level rule. |
| Moral particularism | Methodological constraint, not an engine | It challenges fixed weights and general rules; it should inform how the engine reports context-sensitivity, not add another score. |
| Moral uncertainty and pluralism | Shared abstraction | Credences, intertheoretic comparison, and incommensurability affect verdict semantics across engines; they are not a tradition. |
| Double effect, omissions, supererogation | Shared premise and verdict distinctions | They cut across engines and should shape premise types and the permission/obligation distinction. |

The practical conclusion is the same as before: a new engine should ship with an audit-shaped
docstring, a stated representation, and tests, and it should not be added merely to increase the
count of traditions.

## 8. Library gaps and unresolved questions

See the [Bibliography](/research/bibliography/) for the full list. The consequential gaps as
recorded before the 2026-12-07 expansion:

- No critical edition or PDF of Kant's *Groundwork* or Aristotle's *Nicomachean Ethics*.
- No Gilligan, Held, or Tronto care-ethics text; Noddings is present only as a 2012 article.
- *A Theory of Justice* (an excerpt), Rawls 1985, and Scanlon 1982 are now present; still absent
  are Scanlon's *What We Owe to Each Other* and Gauthier.
- No Moore or Hume read; no ETHICS dataset locally.

**Library update (2026-12-07).** A bounded acquisition pass changed several availability
statements without changing any finding above:

- The **ETHICS dataset** is now held and verified byte-for-byte against the Berkeley
  distribution; its code is MIT and its dataset licensing remains unresolved. The
  construct-validity critique stands, and archive inspection adds a cross-split duplication
  caveat. See [The ETHICS benchmark](/research/prior-art/ethics-benchmark/).
- **Scanlon's *What We Owe to Each Other* (1998) and Gauthier's *Morals by Agreement* (1986)**
  are now complete private holdings. The contractualist audit's conclusion — that the engine
  implements neither Scanlonian contractualism nor Gauthierian contractarianism — is unchanged.
- **Kant and Aristotle pagination.** Pluhar's *Critique of Practical Reason* (Hackett, 2002)
  supplies marginal Academy pagination, and Bartlett and Collins's *Nicomachean Ethics* prints
  Bekker numbers. The original audits did not use either. A critical *Groundwork* with Academy
  pagination and a scholarly Bentham remain absent.
- **Ross.** A complete 1930 scan of *The Right and the Good* is held, but its licensing and
  provenance are unresolved (Columbia University microfilm; UK copyright to 2041; US URAA status
  not established). The 2002 partial scan remains the inspected source. *The Foundations of
  Ethics* (1939) remains purchase-only.
- **Care ethics.** The four book-length sources (Gilligan, Noddings's *Caring*, Held, Tronto)
  remain purchase-only. Legitimate open substitutes were acquired: Gilligan's 1977 article in
  the 2024 *Harvard Educational Review* reprint, a three-page Held extract on care and the
  social contract, Tronto 2017 and 2024, and Noddings's 2019 interviews. They do not replace
  the books, and the audit's care-ethics gap is unchanged.
- **Rawls.** The full 1971 book, *Political Liberalism*, and *Justice as Fairness: A Restatement*
  remain purchase-only; the 1958, 1971-excerpt, and 1985 materials are unchanged.
- **Prospective traditions and computational research** were added to the bibliography, together
  with 37 new SEP orientation entries. They are research material, not commitments to implement
  a tradition or an architecture.

Unresolved scholarly questions are recorded at the end of each tradition audit.

## 9. Prioritized recommendations

| Priority | Recommendation | Evidence | Validation |
| --- | --- | --- | --- |
| P0 | Document the computational reading, the proxies, and the premise-driven design at the point of each verdict | §1, §4 | Docs review; a "proxy" note in `moral_quality` or the reference |
| P0 | Separate "permitted" from "good" in the shared scale, or state that the scale conflates them | §2 (experiments Finding 7) | A mapping table and a test that a merely permitted act is not shown as `GOOD` |
| P1 | Fix the Care truncation; decide whether the Rossian threshold and Utilitarian fallback are defects | §3 | Monotonicity and boundary tests; fixture update; MINOR increment |
| P1 | Add premise validation and per-case citations (trace a premise to a source) | §1; roadmap's "per-case citations" | Schema test; a citation field with a default |
| P2 | Add alternatives/comparison, distribution, and causal structure as optional premises | §5 | New cases exercising them; no verdict change for old cases |
| P2 | Formalize runner invariants and adopt a generator plus consistency probe | §6 | Proof or property tests; a seeded case generator |
| P3 | Add more traditions only after the P0/P1 documentation lands | §7 | Each new engine ships with an audit-shaped docstring and tests |

## 10. Roadmap recommendation

The existing roadmap's "Next" list (a resolution engine, more traditions, an MCP server, a web
playground, probabilistic uncertainty, per-case citations) is sound in ambition but is ordered
as if the engines already mean what they are named. The third pass adds a second axis: before
building explainability or an MCP tool, the project needs to know which premises each engine
requires and whether a partial set already determines a verdict.

**Suggested sequence.** Promote above "more traditions":

1. **Engine requirements manifest and partial-premise representation** — implemented in 0.6 as
   premise definitions, engine contracts, typed views, assessment documents, selected profiles, and
   determined/undetermined decisions.
2. **Sufficiency layer (0.7)** — released in 0.7.0 as
   `analyze_sufficiency` and `morals analyze`: it reports which verdicts a partial premise set
   determines over an explicit domain or audited symbolic fragment, which leaves can still change
   them, and the next question under minimax or an explicit model.
3. **Per-case citations and proxy documentation** — as before.
4. **Explainability reports and an MCP tool** — built on the layer above.
5. **More traditions** — after the documentation and the sufficiency layer land.

**Dependencies.**

| Capability | Depends on | Type |
| --- | --- | --- |
| Engine selection | requirements manifest | Foundational |
| Premise discovery / sufficiency | requirements manifest, partial premises | Foundational |
| Unknown vs neutral | partial-premise representation | Foundational |
| Explainability | execution traces, sufficiency | Dependent |
| MCP integration | engine selection, sufficiency, partial premises | Dependent |
| More expressive verdicts | shared-scale revision | Cross-cutting |
| Causal representations | new premise model | Independent, large |
| Formal verification | explicit rules | Independent |
| Reproducible scenario generation | none | Independent |

The first recommendation is now implemented in the 0.6.0 release. The sufficiency, relevance, and
acquisition layer was released in 0.7.0, within the finite-domain, explicit model, and audited
symbolic scopes those surfaces document. The earlier research findings and their
provenance are preserved; this status note does not retroactively change them. See
[Premise sufficiency]({{ '/research/premise-sufficiency/' | relative_url }}) and
[Agents and MCP]({{ '/research/agents-mcp/' | relative_url }}).
