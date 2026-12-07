---
layout: landing
title: "Aristotelian virtue ethics"
description: "An audit of the Aristotelian engine: what it encodes, how it relates to the Nicomachean Ethics, where it simplifies, and its open questions."
permalink: /research/traditions/aristotelian/
untranslated: true
---

# Aristotelian virtue ethics

This audits `AristotelianEngine` against the *Nicomachean Ethics*; findings are **established**
(observable in code or text) or **preliminary** (interpretive).

## Library and evidence gap

**Primary:** the Project Gutenberg plain text at
`books/Aristotle-Nicomachean-Ethics.txt` (eBook #8438), Books I, II, VI, VII.
**Established:** no PDF of the *Ethics* exists in the library. The file names an introduction
by J. A. Smith (line 36) but no translator; D. P. Chase appears only in a bibliography (line
802). It lacks Bekker numbers and Bekker-style section references, so line references cannot
become standard citations. Not inspected: the Greek, *Eudemian Ethics*, *Magna Moralia*, *Politics*.

**Secondary:** SEP, Kraut "Aristotle's Ethics" and Hursthouse and Pettigrove "Virtue Ethics"
(local HTML), cited by section. Engine behavior comes from the code, `docs/reference.md` lines
239-254, and [Engine experiments](/research/experiments/).

> **Library update (2026-12-07).** A PDF of Bartlett and Collins's translation (University of
> Chicago Press) is now held. It prints Bekker numbers and its translation of the *Ethics* is
> complete; the volume's Introduction and Interpretive Essay are not in the scan. A
> public-domain Oxford Classical Text (Bywater, 1894) with Bekker margins and Ross's 1925
> translation with bracketed Bekker references were also acquired; the scanned Ross volume is
> licensing-unresolved because it includes later editorial matter. None was used in this audit,
> whose line citations still refer to the Gutenberg text. See the
> [bibliography](/research/bibliography/).

## 1. Literature-supported claims

- *Eudaimonia* is the final, self-sufficient end (Book I, lines 1212-1240); the human good is
  "a working of the Soul in the way of Excellence" over a complete life (lines 1280-1286).
  **Established** as text.
- Virtue is a *hexis* involving choice: "a state apt to exercise deliberate choice, being in
  the relative mean, determined by reason" (Book II, lines 2124-2126); the mean is relative to
  agent and circumstances (lines 2105-2110). **Established** as text.
- Virtue comes by habituation: "we are perfected in them through custom" (Book II, lines
  1778-1780); we become just by doing just actions (lines 1792-1794). **Established** as text.
- Book VII, ch. I separates virtue, vice, self-control, and imperfect self-control, adding
  brutishness and superhuman virtue (lines 6339-6352); it calls imperfect self-control "low and
  blameworthy" (lines 6378-6380). **Established** as text.

## 2. Recognized scholarly interpretations

- **The mean relative to us.** SEP Kraut §5.1 (citing 1106a36-b7) reads the mean as
  circumstance-dependent; the reading is mainstream. **Preliminary.**
- **Unity of the virtues.** Book VI says the virtues "will all belong to him together with the
  one faculty of Practical Wisdom" (lines 6229-6230). Its strength is disputed (SEP
  bibliography lists Halper, line 2455). **Preliminary.**
- **No decision procedure.** SEP Kraut §5.2 denies that the mean is a decision procedure or
  that any rulebook solves every case. **Preliminary** as interpretation; **established** that
  the SEP says it.
- **Eudaimonism.** SEP Hursthouse and Pettigrove §2.1 defines virtues as contributing to or
  constituting *eudaimonia*; inclusive versus dominant readings are disputed. **Preliminary.**

## 3. Our computational interpretation

The engine reads `net_flourishing` (integer), `stable` (boolean), nonempty `virtues` and
`vices` lists, and `time_horizon`/`effective_utility()` in the short-horizon override
(`morals/philosophy/traditions/aristotelian.py` lines 18-29). The rule is
`docs/reference.md` lines 239-254. Positive flourishing, stable cooperation, one virtue, and no
vice yield `VIRTUOUS` (lines 38-40); negative flourishing with instability yields `VICIOUS`
(lines 31-32); zero
flourishing yields `CONTINENT` when stable, otherwise `INCONTINENT`, ignoring both lists (lines
48-52). An empty context is therefore `CONTINENT` (Experiments, Finding 1). On `trolley_switch`
(`LONG`), a `net_utility` sweep leaves the verdict unchanged (Experiments, Finding 8); in
general the `SHORT`-horizon override makes `net_utility` decisive when flourishing is positive
(a probe with `net_flourishing=10`, `SHORT`, one virtue: `net_utility=1` is `VIRTUOUS`,
`net_utility=-1` is `INCONTINENT`). **Established** as code.

### Can this verdict enum represent character?

Not as implemented. The labels name character states (`morals/philosophy/values.py` lines
118-126), but the computation classifies one action-context. `Agent` is a static list, not a
disposition, history, or degree (`premises.py` lines 358-366); the mean, *phronesis*,
habituation, and the unity of the virtues have no representation. A richer model could
represent character; this one labels occasions. **Established** as structure.

`to_core` sends both `CONTINENT` and `INCONTINENT` to `NEUTRAL` (`values.py` lines 128-135), so
the table cannot distinguish self-control from weakness of will. Worse, `INCONTINENT` is
glossed as "wrong action + right desire" (`values.py` lines 126, 146), yet a wrong action is
not core `BAD`; Aristotle calls imperfect self-control blameworthy (Book VII, lines 6378-6380).
`NEUTRAL`'s own comment calls it "the continent state" (`values.py` line 25), suggesting the
scale was built around continence. **Established** as code; **preliminary** as evaluation.

## 4. Engineering assumptions

- A boolean `stable` on `CooperativeOutcome` stands for character stability (documented "Game
  Theory / Aristotelian", `premises.py` lines 289-293), though cooperative stability is not
  character stability.
- Listing a virtue means possessing it, and one suffices (`len(...) > 0`, line 20). No degree,
  exercise, or relevance to the action is required.
- Any vice blocks `VIRTUOUS` in the positive-and-stable branch (lines 39-42), but vices are
  ignored in the zero and positive-and-unstable branches (lines 43-52).
- `AgentType.VIRTUOUS`/`VICIOUS` are never read (`premises.py` lines 35-36), and only the sign
  of `net_flourishing` matters; magnitude is discarded. **Established.**
- `time_horizon` matters only in the override, and the docstring claims "trust" (line 16)
  though neither `trust_impact` nor `societal_trust_change` is read. **Established** mismatch.

## 5. Unsupported or insufficiently justified assumptions

- That one integer can test virtue. In the *Ethics*, *eudaimonia* is constituted by virtuous
  activity, not an independent output; treating it as input risks circularity or
  consequentialism. **Preliminary.**
- That the lists exhaust the character facts. The engine implicitly rejects the unity thesis:
  one `TEMPERANCE` with positive flourishing and stability is `VIRTUOUS` (lines 38-40).
  **Preliminary.**
- The short-horizon override contradicts its comment: the comment says "Long-term negative
  consequences" (line 23), but the branch requires `TimeHorizon.SHORT` (line 26) and compares
  positive `net_flourishing` with negative `net_utility`. *Akrasia* is not short-sightedness.
  **Established** mismatch; **preliminary** interpretation.
- The enums are undefended. `WISDOM` is an intellectual virtue in Book VI, and `DESPAIR` and
  `SELFISHNESS` are not the excess-and-deficiency vices of Book II (`premises.py` lines 39-66).
  **Preliminary.**

## 6. Known limitations and counterexamples

- **Built-in counterexample.** `tests/test_runner.py` lines 50-68 describes "Exploited a close
  relationship while appearing virtuous", with `breach=True` and `EXPLOITS`, but
  `net_flourishing=10`, stable cooperation, `LOYALTY`, and no vices; the suite asserts
  `VIRTUOUS` (lines 108, 118). **Established.** Breach and exploitation are ignored.
- Zero flourishing with stability and vices yields `CONTINENT` (a cruel, dishonest agent is
  labelled self-controlled); negative flourishing with instability and virtues yields
  `VICIOUS` (lines 31-32, 48-50). **Established**; reproduced.
- A virtue plus a vice yields `CONTINENT` despite positive flourishing (lines 39-42); bundled
  `tell_a_lie` is `CONTINENT`. **Established.**
- **Does `VIRTUOUS` track "right action + right desire"?** No. Book II requires acting
  knowingly, from choice, for the act's sake, and from a stable state (lines 1968-1983). The
  engine tests outcome sign, cooperation, and list membership. **Preliminary** as philosophy,
  **established** as code.
- It omits brutishness and superhuman virtue (Book VII, lines 6339-6352), and an empty context
  reads as `CONTINENT`, turning absence of information into continence (Experiments, Finding 1). **Established.**

## 7. Open questions

- Could degrees, trait-action fit, *phronesis*, and diachronic history be added without
  changing the verdict enum, and should `CONTINENT`/`INCONTINENT` map differently to the
  shared scale without calling *akrasia* neutral?
- Should `AgentType.VIRTUOUS`/`VICIOUS` be read, or removed as a misleading unused premise?
- Is a rule engine appropriate for an ethics that denies a decision procedure (SEP Kraut
  §5.2), or only a classifier of already-described contexts?
- Which edition and translation should be authoritative, and can Bekker numbers be added?
- Should the unity thesis be enforced or rejected in the documentation?
