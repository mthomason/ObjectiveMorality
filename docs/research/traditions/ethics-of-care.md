---
layout: landing
title: "Ethics of Care"
description: "An audit of the Ethics of Care engine: relational care versus relationship weights, the truncation artifact, the keyword shortcut, and its open questions."
permalink: /research/traditions/ethics-of-care/
untranslated: true
---

# Ethics of Care

This audit separates what care ethics says, what scholars dispute, what the engine computes,
and what is engineering convenience. **Established** findings follow from the inspected source;
**preliminary** findings are interpretive judgments that have been through the workstream's AI
review, not academic peer review.

> **Library status.** Noddings 2012, "The caring relation in teaching" (*Oxford Review of
> Education* 38, no. 6: 771–781), is now the primary source; the SEP entry "Feminist Ethics" is
> secondary. **Held and Tronto are still absent** (only secondary citations), so the
> institutional and political dimensions of care are not grounded in primary texts. This audit is
> stronger on the relational core than before, but not comprehensive.
>
> **Library update (2026-12-07).** The four book-length sources — Gilligan, *In a Different
> Voice*; Noddings, *Caring*; Held, *The Ethics of Care*; and Tronto, *Moral Boundaries* — remain
> purchase-only and were not acquired. Legitimate open substitutes were acquired: Gilligan's
> 1977 article in the 2024 *Harvard Educational Review* reprint (personal-use copy, reprint
> pp. 65–66 / original pp. 491–492); a three-page Held extract, "Caring and the Social
> Contract," in Cologni's *CARE: From Periphery to Centre* (2020), pp. 35–37; Tronto 2017 on
> boundaries and institutions (CC BY) and Tronto 2024 in conversation (CC BY); and Noddings's
> 2019 interviews (CC BY-NC-ND). These articles, extracts, and interviews do not replace the
> books, and the audit's gap is unchanged. See the [bibliography](/research/bibliography/).

## 1. Literature-supported claims

From Noddings 2012 (verified page references):

- **Relation is basic.** "In care ethics, relation is ontologically basic, and the caring
  relation is ethically (morally) basic" (p. 771); the article's substantive discussion begins
  "with neither the
  individual nor the collective, but with the relation" (p. 772).
- **Two roles.** A caring encounter has a carer and a cared-for (p. 772); the carer is "first of
  all attentive" and undergoes "motivational displacement" toward the cared-for's needs (p. 772).
- **The response is constitutive.** "The response of the cared-for completes the caring
  relation. Without it, there is no caring relation" (p. 773).
- **Expressed versus assumed needs.** Care ethics "emphasises the difference between assumed
  needs and expressed needs" (p. 773); a "virtue carer" acts on assumed needs, a "relational
  carer" listens (p. 773).
- **Not reducible to empathy.** "Caring cannot be reduced to empathy" (p. 775); it is cognitive,
  affective, and relational, and "implies competence" (p. 776).
- **Diachronic and institutional.** The article discusses continuity of persons and place, and a
  school climate in which caring relations flourish (pp. 776–779).

**Established** as readings of the inspected text. The SEP's formulation (relational ontology,
concrete particularity, partiality) is consistent but secondary.

## 2. Recognized scholarly interpretations

**Preliminary:** standard interpretations, not settled doctrine.

- **Against virtue ethics.** Virtue ethics evaluates the agent's character and flourishing;
  care ethics locates the moral unit in the relation and responsiveness.
- **Against impartialism.** Kantian and utilitarian theories abstract from relationships and
  count each person equally; care ethics endorses partiality, which Noddings treats as morally
  valuable.
- **Not a warm feeling.** The SEP treats care as responsibility and practice.

## 3. Our computational interpretation

It reads trust impact, consequences, action keywords
(`morals/philosophy/traditions/ethics_of_care.py:34-157`). Three gates run in order:

| Order | Test | Code | Verdict |
| --- | --- | --- | --- |
| 1 | Any `EXPLOITS`, or a caregiver relationship with `WEAKENS`/`BREACHES_TRUST` | `:59-83` | `UNCARING` |
| 2 | Positive impact on a listed vulnerable subject, or `net_flourishing > 0`, plus a care keyword or that vulnerable impact | `:85-118` | `CARING` |
| 3 | Weighted relationship score truncated and compared to `> 1` / `< -1` | `:120-157` | `CARING` / `UNCARING` / `NEUTRAL` |

The legacy `EthicsOfCareEngineBasic` is unregistered but exported (`:17-30`;
`morals/__init__.py:78-79`).
**Established:** this is heuristic relationship weighting. **Preliminary:** it is not relational
care in the tradition's sense. It never represents who acted toward whom, what the need was, or
whether the action responded.

## 4. Engineering assumptions

**Established (code):**

- **Weights.** `PARENT_CHILD` 3; `SPOUSE_SPOUSE`/`CAREGIVER_RECEIVER` 2.5;
  `CHILD_PARENT`/`SIBLING_SIBLING`/`FAMILY_MEMBER`/`TEACHER_STUDENT` 2; `FRIEND_FRIEND` 1.5;
  `NEIGHBOR_NEIGHBOR`/`COMMUNITY_MEMBER` 1; `HUMAN_HUMAN` 0.5; `STRANGER_STRANGER` 0.3;
  `CITIZEN_STATE` 0.2; unlisted types 0.5 (`:125-142`), including `ROMANTIC_PARTNERS` and
  `PROFESSIONAL_CLIENT`.
- **Modifiers.** `NURTURES` +1.0, `STRENGTHENS` +0.8, `BUILDS_TRUST` +0.6, `BREACHES_TRUST`
  −1.2, `WEAKENS` −1.0, `EXPLOITS` −1.5, times the weight, summed (`:144-155`).
- **Truncation.** `int(score)` truncates toward zero; comparison is strict `> 1` / `< -1`
  (`:157`, `:52-55`).
- **Keywords.** `care`, `help`, `protect`, `nurture`, `support`, `feed`, `shelter`, `heal`,
  matched as substrings of the lowercased description (`:107-110`).
- **Vulnerable subjects.** A fixed list including `CHILD`, `PARENT`, `STUDENT`, `EMPLOYEE`,
  `DISSIDENT` (`:88-97`); friends, spouses, strangers, and caregivers are absent.

## 5. Unsupported or insufficiently justified assumptions

**Preliminary:** choices the code needs but the literature does not supply.

- That relationship types are cardinally comparable, impacts additive and compensable,
  truncation meaningful, and care a lexical property of English text unaffected by negation or
  context.
- That vulnerability is a fixed category rather than a feature of the situation — the opposite
  of concrete particularity.
- That the sign of `net_flourishing` shows the action was responsive to a need.
- That partiality matters: the docstring promises it, and `_assess_partiality` exists
  (`:159-190`), but is never called (`docs/reference.md:334`).
- That one impact applies to every listed relationship. Because the lists are independent, one
  `WEAKENS` scores against every relationship, and any caregiver relationship triggers the
  exploitation gate (`:73-81`, `:141-155`). **Established** as code behavior.

**Preliminary, but central:** Noddings gives **no** formal, quantitative, or cardinal model of
care; her unit is the relation, the expressed need, and the cared-for's response, not a scalar.
The article criticizes quantitative educational evaluation (p. 777), but it does **not** state a
general prohibition on every cardinal representation, so "care ethics forbids numbers" would
overstate the text. The honest conclusion: the weight table has no licence in the inspected
literature, and a scalar looks unfaithful to the relation described; the demonstrated defects
(truncation, keyword matching) are software faults independent of that question.

A faithful computational model of the relation Noddings describes would need at least: two roles
(carer and cared-for) and the relation between them; receptive attention to **expressed** needs,
distinguished from assumed needs; motivational displacement, so the objective is oriented to the
cared-for's expressed need; a response, including a refusal or a maintenance response; the
cared-for's reception as constitutive, not an optional satisfaction score; temporal continuity
and power asymmetry; and a non-reductive treatment of empathy and competence. The current engine
models relationship type, impact type, and vulnerable subjects; it does not model expressed
needs, the cared-for's response, or the constitutive completion of the relation.

## 6. Known limitations and counterexamples

The truncation artifact is reproduced in [Engine experiments](/research/experiments/), Finding 2
(Finding 2). With no keyword and no vulnerable positive:

| Premises | Score | `int` | Verdict |
| --- | --- | --- | --- |
| `PARENT_CHILD` + `NURTURES` | 3.0 | 3 | `CARING` |
| `FRIEND_FRIEND` + `NURTURES` | 1.5 | 1 | `NEUTRAL` |
| `SIBLING_SIBLING` + `STRENGTHENS` | 1.6 | 1 | `NEUTRAL` |
| `SPOUSE_SPOUSE` + `BUILDS_TRUST` | 1.5 | 1 | `NEUTRAL` |

**Established:** nurturing a friendship, sibling bond, or marriage is neutral. Truncation hides
harm: `FRIEND_FRIEND` + `WEAKENS` is −1.5, `int` gives −1, and `< -1` is false, so weakening a
friendship is `NEUTRAL`. Order can flip a boundary (Methodology, Numerical stability).

**Established:** the `EXPLOITS` subtraction at `:154-155` is unreachable; any `EXPLOITS` already
returns `UNCARING` at `:43-44`. Without an `EXPLOITS` impact, and without care keywords, the
rule can fall through to the score. With
positive `net_flourishing`, a substring match is enough: the pinned test returns `CARING` for
`"I helped carry the boxes."` and `NEUTRAL` for `"I carried the boxes."`
(`tests/test_description.py:19-21`). `"feedback"` contains `feed`, `"scared"` contains `care`,
and `"I did not help"` contains `help`; with positive flourishing each can return `CARING`.
**Established** by direct code inspection; not exercised in the public probe.

**Established:** exploitation is an absolute first gate; a relationship both nurtured and
exploited is `UNCARING`. **Preliminary:** the gate is direction-blind, since `TrustImpact`
records no actor and does not link a relationship to an impact.

## 7. Open questions

- Can relational care be represented without cardinal weights? If not, what justifies them?
- Should the engine evaluate responsiveness rather than outcome? A need met by accident is not
  care.
- How should direction, dependency, and power be represented, so a receiver's action is not
  scored as a caregiver's exploitation?
- Is care ethics a decision procedure, or does a single verdict distort it? Held's and Tronto's
  social and political dimensions remain unread here (Held and Tronto are absent from the
  library); would care ethicists accept these verdicts? That needs expert review, not a benchmark.

**What a more faithful model would require (preliminary):** a directed, contextual relation
(who cares for whom, under what dependency and history); an explicit need and the action's
response; attention and responsiveness as primary; a non-compensatory structure, or an argued
case for compensation; partiality represented rather than promised in a dead helper; the social
distribution of care; exact arithmetic or documented ordinal comparisons instead of `int()`
truncation; and an explanatory, contestable verdict. Until then, `CARING` means "a keyword fired
or a weight crossed a threshold," not "this action cared for someone."
