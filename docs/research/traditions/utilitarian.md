---
layout: landing
title: "Utilitarianism"
description: "An audit of the Utilitarian engine: what it encodes, how it relates to Mill, Bentham, and Sidgwick, where it simplifies, and its open questions."
permalink: /research/traditions/utilitarian/
untranslated: true
---

# Utilitarianism

The Utilitarian engine is 29 lines: it reads a utility integer (with a fallback flourishing
integer) and returns a sign verdict. **Established** findings are verified in the code or cited text; **preliminary** marks
an interpretive judgment. Code citations are under `morals/`; book citations are line numbers in
the named text.

## Literature-supported claims

- **Established.** Mill: actions are right "in proportion as they tend to promote happiness,
  wrong as they tend to produce the reverse of happiness"; happiness is "pleasure, and the
  absence of pain" (*Utilitarianism*, ch. 2; `OMResearch/books/Mill-Utilitarianism.txt`,
  291-295). The standard is the "greatest amount of happiness altogether" (465-467), applied
  impartially (682-684).
- **Established.** Sidgwick's "Greatest Happiness" is "the greatest possible surplus of
  pleasure over pain," assuming quantitative commensurability (*The Methods of Ethics*, IV.1
  §2; `OMResearch/books/Sidgwick-Methods-of-Ethics.txt`, 16980-16992); each person's happiness
  counts as "equally important" (10536-10538).
- **Established.** Bentham's calculus uses intensity, duration, certainty, propinquity,
  fecundity, purity, and extent, "the number of persons to whom it extends" (*An Introduction
  to the Principles of Morals and Legislation*, ch. 4;
  `OMResearch/books/An Introduction to the Principles of Morals and Legislation.txt`,
  5691-5728), then sums within and across persons (5765-5804).
- **Established.** The criterion is comparative: SEP defines act consequentialism as maximizing
  net good over "any incompatible act available" (*Consequentialism*, §1; secondary).
  Mill warns against trying "to test each individual action directly by the first principle"
  (940-944).

## Recognized scholarly interpretations

- **Established (as a dispute).** Whether Mill and Bentham are act- or rule-utilitarians is
  contested; SEP records act-utilitarian (Crisp 1997) and indirect readings of Mill (*History
  of Utilitarianism*, §2; secondary). Mill's defense of "secondary principles" (930-967)
  supports the indirect reading.
- **Established (as a taxonomy).** Value may be hedonistic (Bentham, Mill, Sidgwick),
  preference-based, or ideal/pluralist (Moore); SEP distinguishes them, and Mill's qualitative
  hedonism is disputed (*Consequentialism*, §3; *History*, §4; secondary).
- **Established.** The demandingness objection: utilitarianism "demands too much, because it
  requires us to do acts that are or should be moral options" (*Consequentialism*, §6;
  secondary). Mill separates the standard from the motive (711-731) and confines most
  deliberation to particular persons (734-742).
- **Preliminary.** The separateness-of-persons objection, attributed to Rawls (*A Theory of
  Justice*, 1971), says aggregation treats a community as one agent. That book is not in our
  library, so the formulation is unverified; SEP notes one may "aggregate
  goods for each individual but not aggregate goods of separate individuals" (Roberts 2002, in
  *Consequentialism*, §5; secondary).

## Our computational interpretation

- **Established.** `evaluate` takes `effective_utility()`, falls back to `net_flourishing` when
  that is exactly zero, and returns `PERMISSIBLE`/`IMPERMISSIBLE`/`NEUTRAL` for
  positive/negative/zero (`philosophy/traditions/utilitarian.py:17-26`). The docstring says "net
  flourishing > 0" (line 15), but the code tests discounted `net_utility` first; the docstring
  is inaccurate.
- **Established.** `effective_utility()` multiplies `net_utility` by 1.0/0.8/0.6 for
  `SHORT`/`MEDIUM`/`LONG` and truncates with `int()` (`philosophy/premises.py:254-261`). Both
  integers are caller-supplied (`philosophy/premises.py:231-235`).
- **Established.** `PERMISSIBLE` maps to core `GOOD` (`philosophy/values.py:100-107`).
- **Established.** The engine is act-level and non-comparative; it does not itself aggregate
  person-level impacts: it sees one action, consumes a scalar that is already an aggregate, and
  never reads `individual_impact` (`philosophy/premises.py:235`).

## Engineering assumptions

- **Established.** A scalar summarizes total good. The caller has already measured utility,
  compared persons, and, if maximizing, compared alternatives.
- **Established.** Time is discounted by fixed factors 0.8 and 0.6. No text supplies them;
  Bentham's propinquity is one dimension, not a two-bracket discount (5691-5728).
- **Established.** `int()` truncates toward zero; zero then triggers an undiscounted fallback
  to `net_flourishing` (`philosophy/traditions/utilitarian.py:17-19`).
- **Established.** `individual_impact` is keyed by role or group, not person; `SAVED_PEOPLE: 5`
  is one entry (`philosophy/premises.py:174-179`; `data/cases/trolley_switch.json`). Even if
  read, it would not aggregate persons.

## Unsupported or insufficiently justified assumptions

- **Established.** The engine does not measure, aggregate, or compare; every hard problem is
  assumed solved by the input. It classifies a completed judgment, not a calculation
  (cf. `docs/research/experiments.md`, Finding 1).
- **Preliminary.** `net_utility` is documented as "Overall effect on well-being"
  (`docs/reference.md:137`), not "advantage over the best alternative." A sign test is a
  net-benefit threshold, not the maximizing criterion: a positive net does not show the act is
  right, since a better alternative may exist. It is a proxy, not utilitarianism. Defining it
  as advantage over the best alternative would fit maximization; the zero-fallback still
  misroutes the best option.
- **Established.** The fallback can discard a small utility's sign. On `trolley_switch` (`LONG`,
  `net_flourishing` 4), `net_utility` -1 truncates to 0 and falls back to +4, so a loss is
  Permissible, while -2 discounts to -1 and is Impermissible (`docs/reference.md:528-539`). With
  `net_flourishing` 0, the same -1 at `MEDIUM` or `LONG` is Neutral. The verdict is monotone in
  `net_utility` for fixed flourishing; the defect is the discontinuity, not a reversal
  (`docs/research/experiments.md`, Finding 4).
- **Preliminary.** Mapping "permissible" to `GOOD` conflates what is permitted with what is
  best or required; the table reads "not worse than nothing" as "good."
- **Established.** The engine commits to neither hedonism, preference satisfaction, nor ideal
  goods; `net_flourishing` is not a hedonistic quantity, so the fallback mixes metrics without
  argument.

## Known limitations and counterexamples

- **Preliminary.** *Threshold vs. maximization.* A net +1 and B net +100: the engine permits A;
  a maximizing act-utilitarian rejects A if B is available.
- **Preliminary.** *All options negative.* A -1 and B -100: the engine rejects both. A
  maximizing utilitarian may require A as least bad.
- **Preliminary.** *Distribution.* +10 concentrated on one person vs. +9 spread across many:
  the engine sees only the totals and ignores `individual_impact`. Here the
  separateness-of-persons objection bites.
- **Established.** *Empty context.* The default `MoralContext()` yields Neutral: both integers
  default to zero; absence of adverse premises reads as neutral, not unknown
  (`docs/research/experiments.md`, Finding 1, 44-56).
- **Established.** *Motive.* The engine ignores motive, which Mill permits: "the motive has
  nothing to do with the morality of the action, though much with the worth of the agent"
  (725-727). Ignoring distribution is not similarly defensible.

## Open questions

- Should it accept alternatives and return a ranking or maximum, not one action and a sign?
- Should `individual_impact` compute the net and expose distribution, or should distribution be
  a separate premise?
- Which value theory should `net_utility` represent, and should the engine say?
- Is a threshold test a defensible satisficing or "negative" variant, and which literature
  supports it? (preliminary)
- Should zero mean neutral, unknown, or "not established"? The fallback conflates all three.

## Sources and gaps

**Primary inspected:** Mill, *Utilitarianism* (Gutenberg text of the 1879 Longmans "Seventh
Edition"); Sidgwick, *The Methods of Ethics* (Gutenberg text of the 1907 seventh edition);
Bentham, *An Introduction to the Principles of Morals and Legislation* (World Public Library
OCR; no scholarly edition; reliable only for short phrases).

**Primary not inspected:** Moore, *Principia Ethica* (in the library; ideal utilitarianism
discussed only via SEP); Rawls, *A Theory of Justice* (not in the library; separateness
formulation unverified); MacAskill, Bykvist, and Ord, *Moral Uncertainty* (not read for this
audit; it is inspected elsewhere in the workstream).

**Secondary:** SEP *Consequentialism*, *The History of Utilitarianism*, and *Henry Sidgwick*
(HTML snapshots in `OMResearch/references/`). These do not establish comprehensiveness.

> **Library update (2026-12-07).** A public-domain 1823 Pickering edition of Bentham, in two
> volumes and with the original pagination, is now held; it supersedes the unpaginated World
> Public Library reprint for citation. The Burns and Hart scholarly edition remains
> purchase-only. Open-access work on act versus rule utilitarianism, well-being, and aggregation
> was added where legitimate, and the ETHICS archive was acquired and inspected. ETHICS supplies
> scenarios and labels, not explicit utility premises, so it does not close the engine's
> measurement gap. No finding in this audit changed. See the
> [bibliography](/research/bibliography/).
