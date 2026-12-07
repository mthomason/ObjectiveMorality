---
layout: landing
title: "Nietzschean ethics"
description: "An audit of the Nietzschean engine: master and slave morality as verdicts, the critique of morality, the core-scale collapse, and its open questions."
permalink: /research/traditions/nietzschean/
untranslated: true
---

# Nietzschean ethics

The engine returns `MASTER_GOOD`, `MASTER_BAD`, `SLAVE_GOOD`, or `SLAVE_BAD`. The hard
question is whether a *Nietzschean verdict* is coherent at all, given that the inspected texts
put morality itself in question. **Preliminary:** the engine is a defensible teaching
classifier of explicit premises, but not a Nietzschean decision procedure, and one verdict
cannot occur.

## Sources inspected and the library gap

**Primary:** *Beyond Good and Evil* (Gutenberg #4363; trans. Helen Zimmern) and *On the
Genealogy of Morals* (Gutenberg #52319; trans. J. M. Kennedy and Horace Barnett Samuel). These
public-domain translations are not critical editions; citations give work, aphorism, and line.
**Secondary:** SEP, "Nietzsche's Moral
and Political Philosophy" (rev. 5 Sep 2024). **Not inspected:** *Zarathustra*, *The Gay
Science*, *Twilight of the Idols*, *Ecce Homo*, *The Will to Power*, and monographs; section 2
rests on the SEP, not Leiter, Hunt, Swanton, or Hurka.

> **Library update (2026-12-07).** The public-domain Zimmern and Kennedy/Samuel translations
> remain the inspected sources. Public-domain German originals were acquired: *Jenseits von Gut
> und Böse* (Naumann, 1900) and *Zur Genealogie der Moral*, 2nd ed. (Naumann, 1892). They allow
> the translation of *Ressentiment*, *Rangordnung*, and related terms to be checked. Critical
> editions (for example the Cambridge Horstmann/Norman *Beyond Good and Evil* and
> Ansell-Pearson/Diethe *Genealogy*) and Leiter's *Nietzsche on Morality* remain purchase-only.
> Open-access scholarship acquired in the expansion was not used in this audit. See the
> [bibliography](/research/bibliography/).

## 1. Literature-supported claims

**Master and slave morality.** BGE 260 (lines 5150–5237) distinguishes two types. The noble
separates "good" from "bad" and "regards HIMSELF as a determiner of values" (line 5177); slave
morality separates "good" from "evil" and begins from the oppressed (line 5223).
**Established.**

**Ressentiment.** GM I:10 (lines 826–843) says the slave revolt begins when "resentment"
becomes creative (line 827) and slave valuation "is fundamentally a reaction" (line 839).
GM I:13 (from line 1077) calls the stance "this prudence of the lowest order" (lines 1133–1134).
**Established.**

**Revaluation.** GM Preface 6 (lines 290–292) demands a "*critique* of moral values, *the value
of these values* is for the first time to be called into question." **Established:** revaluation
critiques the value of valuations, not a table of acts.

**Will to power as diagnostic, not maxim.** BGE 13 (lines 512–515): "life itself is WILL TO
POWER"; GM II:12 (lines 2155, 2204): ends are "only *signs* that a Will to Power has mastered a
less powerful force." **Established** as explanatory; **preliminary** that no maxim follows.

## 2. Recognized scholarly interpretations

The SEP calls Nietzsche's philosophy "primarily critical in orientation" and says "we go wrong
at the start … if we expect Nietzsche to produce a normative theory of any familiar kind."
Constructive candidates: virtue ethics (Hunt, Swanton) and perfectionism (Hurka), centered on
"higher men." It records both the descriptive reading of slave morality as "the prudence of the
lowest order" (GM I:13) and the anti-realist reading, on which no objective fact privileges
Nietzsche's perspective. **Established:** the field is divided. **Preliminary:** any single
integer scheme is one reading.

## 3. Our computational interpretation

`morals/philosophy/traditions/nietzschean.py:22–41` computes six booleans: active (power
`> 2`, no breach), reactive (breach or power `< 0`), life-affirming (flourishing `> 0` or
power `> 5`), life-denying (flourishing `< -5` or trust `< -3`), strength (power `> 3`, more
virtues than vices), and fear (power `< 0` or cooperation unstable). Lines 44–57 return
`MASTER_GOOD` when active, affirming, strong; `SLAVE_BAD` when reactive, denying, afraid;
`SLAVE_GOOD` when no breach and flourishing non-negative; else `SLAVE_BAD`.

Mastery is read from power and character; slavery from breach, negative power, low flourishing
or trust, and instability. The engine never reads `AgentType.MASTER`/`SLAVE`
(`premises.py:33–34`); it counts virtues and vices instead (`premises.py:365–366`). The `else`
is "a deliberately skeptical default" (`docs/reference.md:317`).

## 4. Engineering assumptions

- **A verdict enum is the output type.** The tradition is critical; the program must return a
  value.
- **"Slave good" is returned in the engine's voice.** The enum says "from perspective of slave
  morality" (`values.py:158`), but `to_core` maps it to `GOOD` without marking the shift
  (`values.py:167–168`).
- **Master and slave are scored with integers.** Thresholds 2, 3, 5, −3, −5 are stipulations,
  and the Aristotelian `Virtue`/`Vice` lists (`premises.py:39–66`) were built for character
  ethics. `docs/reference.md:695` concedes the proxies: power and flourishing for
  life-affirmation, stability for fear, breach for reactivity.

## 5. Unsupported or insufficiently justified assumptions

- **Thresholds unargued.** No inspected passage licenses "greater than two" or "less than
  minus five." **Established.**
- **Power conflated with life-affirmation.** Because affirming is `flourishing > 0 or power
  > 5`, `mass_surveillance` (power 8, flourishing −15, trust −20) is affirming and denying.
  **Established** by trace.
- **`MASTER_BAD` unreachable.** Defined and described (`values.py:157, 176`) but never
  returned. **Established.** The skeptical default does moral work: `report_misaddressed`
  reaches `SLAVE_BAD` while reactive but not life-denying or afraid.
- **"Authentic" overstates. Preliminary:** the docstring (line 15) claims authenticity;
  revaluation is not implemented at all—the engine classifies inside the existing vocabulary.

## 6. Known limitations and counterexamples

Experiments Finding 6 reports eight `Slave Bad` and
six `Slave Good` across the fourteen public cases, no master verdict. I reproduced this across
all fifteen bundled cases: nine `SLAVE_BAD`, six `SLAVE_GOOD`; excluding `suicide`, eight and
six. **Established.**

`MASTER_GOOD` is unreachable on the suite: strength needs power `> 3` and more virtues than
vices, and no case meets both. `charitable_donation` and `trolley_switch` sit at exactly 3;
`mass_surveillance` has power 8 but one virtue against three vices. **Established.**

An action with neutral Nietzschean inputs is `SLAVE_GOOD`: `library_shift` has zero power,
flourishing, and trust, although it does list `BENEFICENCE` upheld and `FIDELITY` violated,
which the Nietzschean engine does not read.
**Established.** The comparison table erases the distinction: `to_core` maps both "good"
verdicts to `GOOD` and both "bad" to `BAD` (`values.py:163–170`), and
`tests/test_comparison.py:132–141` asserts value changes while core does not. **Established.**
`tell_a_lie` has flourishing +10 but a breach and returns `SLAVE_BAD`; the breach blocks
`SLAVE_GOOD`, and power does not outweigh flourishing.

## The deep issue: a verdict against verdicts

In the inspected texts, "slave morality" names the reactive *origin* of a valuation, not a
grade for an action (GM I:10, I:13), and the task is to question the value of moral values (GM
Preface 6). Turning that vocabulary into a classifier risks inverting the point: the engine asks
whether an act matches the master profile, then labels the residue "slave," when Nietzsche asks
what life produced the valuation. `SLAVE_GOOD` for a neutral library shift is the symptom: a
fallback label from an unargued perspective. The research frame rightly says a computational
reading is not the tradition (`docs/research/traditions/index.md:11–13`), but "verdict" and
"authentic" claim more. **Preliminary, strongly supported:** a Nietzschean verdict is coherent
only as a perspective-indexed diagnostic, not an all-things-considered grade.

## 7. Open questions

- Should the engine return one verdict, a perspective-indexed pair, or an explicit "critique"
  value, and should `to_core` preserve master/slave rather than collapse both to `GOOD`?
- Can life-affirmation, self-reverence, solitude, and a unifying project be operationalized
  better than raw `power_expression`?
- How represent ressentiment when the premises encode consequences and character but not
  reactive psychology?
- Should the no-branch default be `SLAVE_BAD`, `NEUTRAL`, or abstention? Which critical edition
  should be authoritative, given "resentment" is not *ressentiment*?
