---
layout: landing
title: "Nietzschean valuation diagnostics"
description: "The corrected Nietzschean engine diagnoses a mode of valuing as noble, slave, mixed, or undiagnosed, and reports life-affirmation separately. It does not grade acts."
permalink: /research/traditions/nietzschean/
untranslated: true
---

# Nietzschean valuation diagnostics

The corrected engine diagnoses the **mode of valuing** an action expresses: `NOBLE_VALUATION`,
`SLAVE_VALUATION`, `MIXED_VALUATION`, or `UNDIAGNOSED`. It reports a separate
**life-affirmation** dimension (`AFFIRMING`, `DENYING`, `AMBIVALENT`, `UNSPECIFIED`). It does not
return a deontic verdict on the act.

The evaluand is a valuation, a practice, or an agent's mode of valuing, not a simple
act-permission. BGE 260 says the designations of moral value were "at first applied to MEN; and
were only derivatively and at a later period applied to ACTIONS." The action is evidence of a
valuation, not the object of a grade.

> **Anti-realist caveat.** The diagnosis is a perspective-indexed reading, not objective moral
> truth. The SEP records that Nietzsche is "an anti-realist about value" and takes neither his
> positive vision nor the critique that depends on it "to have any special epistemic status." The
> engine's `GOOD`/`BAD`/`NEUTRAL` comparison values are a declared, lossy projection; they are not
> deontic verdicts.

**Established** means a code or inspected-text fact. **Preliminary** means an interpretive
assessment the cited material does not settle.

## Implementation status

The corrected rule is `NietzscheanDiagnosticEngine` in
`morals/philosophy/traditions/nietzschean.py`. It defines its own premise contract
(`NIETZSCHEAN_DIAGNOSTIC_CONTRACT`, version 3), typed view, and verdict enum. The engine ID
`nietzschean` and display name `Nietzschean` are preserved, and the corrected engine is the
canonical `nietzschean` registration in `CANONICAL_ENGINE_REGISTRY`. The evaluand is a
valuation, practice, or mode of valuing expressed by the assessed action. The contract
interpretation is `nietzschean.valuation-diagnostic.v3`, maturity **defensible with
limitations**. `assess_case` returns the branch, case-specific explanation, decisive and
considered premises, sources, and limitations; `evaluate_case` derives from it.

The published name `NietzscheanEngine` refers to `NietzscheanDiagnosticEngine`. The package root
exports `NietzscheanValuation`, `NietzscheanLifeAffirmation`, and `NietzscheanDiagnosis` alongside
the legacy `NietzscheanMoralValue` enum; the legacy enum is no longer the engine's verdict type.
Remaining integration work is shared: the generated labels and value tables still include the v1
members alongside the corrected ones; the pinned bundled verdict fixture and gallery still record
"Slave Bad"; and the complete-context `run_engines` path cannot supply the seven corrected
premises, so it reports the engine undetermined until the case migration adds assessed indicators
or routes those calls through the assessed-case API.

## What the engine does not model

- Nietzsche's **genealogy** as a method (GM Preface 6): the engine reads assessed indicators, not
  the historical descent of a valuation.
- The agent's **psychology, history, and social position**, except through the author-supplied
  indicators.
- The **Übermensch** (overman) and Nietzsche's constructive ideal.
- The **eternal recurrence** as a doctrine or a test of life-affirmation (GS 341; *Zarathustra*,
  "The Convalescent"). The engine uses a life-affirmation dimension, not the recurrence.
- The full typology of the **ascetic ideal**, the herd, the higher man, and the revaluation of all
  values.
- Nietzsche's **politics**, and the reception of his remarks on rank and slavery.
- The posthumous *Will to Power* compilation.

## 1. Literature-supported claims

**The typology attaches to persons and valuations before actions.** BGE 260 distinguishes
"MASTER-MORALITY and SLAVE-MORALITY" and says the two can be confused "even in the same man,
within one soul." It adds: "everywhere the designations of moral value were at first applied to
MEN; and were only derivatively and at a later period applied to ACTIONS." The noble type "regards
HIMSELF as a determiner of values; he does not require to be approved of"; he is "a CREATOR OF
VALUES," and "such morality equals self-glorification." The foreground is "the feeling of
plenitude, of power, which seeks to overflow." Slave morality is "essentially the morality of
utility"; it honors sympathy, patience, humility, and friendliness because they alleviate
suffering. **Established.**

**Noble valuation springs from triumphant affirmation; slave valuation is reactive.** GM I:10:
"every aristocratic morality springs from a triumphant affirmation of its own demands," while
slave morality "says 'no' from the very outset" and "this 'no' is its creative deed"; its action
"is fundamentally a reaction." **Established.**

***Ressentiment* is a technical term.** GM I:10 says the slave revolt begins when "resentment
becomes creative and giving birth to values," a resentment of creatures "forced to find their
compensation in an imaginary revenge." GM I:13 calls the slave stance "this prudence of the lowest
order." BGE 219 calls moral judging and condemning "the favourite revenge of the intellectually
shallow." *Ressentiment* is not ordinary resentment, envy, or anger; the German term is confirmed
in the held 1892 OCR. **Established** as textual; the exact psychological structure is disputed
(see §2).

**Life-denial is a distinct charge.** BGE 259 says that a generalized principle of mutual
non-injury, taken as "the FUNDAMENTAL PRINCIPLE OF SOCIETY," "would immediately disclose what it
really is—namely, a Will to the DENIAL of life." GM Preface 6 demands "a *critique* of moral
values" and asks "the value of these values" to be called into question. *Zarathustra*, "The
Despisers of the Body," answers the despiser: "Body am I entirely, and nothing more; and soul is
only the name of something in the body." The Ludovici *Antichrist* introduction quotes Nietzsche
on Christianity's "denial of life, the contempt of the body." **Established** for the texts;
**preliminary** that one boolean captures the ascetic ideal.

**Appropriation and exploitation are conditions of life, not by themselves a moral defect.** BGE
259: "life itself is ESSENTIALLY appropriation, injury, conquest of the strange and weak,
suppression, severity, obtrusion of peculiar forms, incorporation, and at the least, putting it
mildest, exploitation." "Exploitation" belongs "to the nature of the living being as a primary
organic function"; a living aristocracy is "the incarnated Will to Power." **Established** as
textual. The engine therefore reports appropriation without treating it as slave-valuing.

**Will to power is explanatory, not a conscious maxim or a scalar score.** BGE 13: "life itself is
WILL TO POWER; self-preservation is only one of the indirect and most frequent RESULTS thereof."
GM II:12: life's "real essence" is "its will to power," and the life-will appears "as an active and
formative principle." The *Antichrist* §2 formula—"What is good? All that enhances the feeling of
power, the Will to Power, and power itself in man. What is bad?—All that proceeds from weakness"—is
a rhetorical positive-ethics statement. The engine does **not** operationalize "feeling of power"
as an integer. **Established** for the texts; **preliminary** that no scalar maxim follows.

**Positive ethics: overflow, bestowing, style, and affirmation.** *Zarathustra*'s "The Bestowing
Virtue" names the "bestowing virtue" of the powerful soul and blesses "the wholesome, healthy
selfishness, that springeth from the powerful soul." The Gay Science §290 says "To 'give style' to
one's character—that is a grand and a rare art"; weak characters "become slaves as soon as they
serve." §341, "The Heaviest Burden," asks whether one would want this life "once more, and also for
innumerable times," and whether one could become "favourably inclined to yourself and to life."
*Zarathustra*, "The Convalescent," describes the "world-approving, exuberant, and vivacious
creature" who calls *da capo* to the whole play. **Established** as textual; **preliminary** as a
normative theory.

**Rank order and revenge.** BGE 260 makes the order of rank internal to noble valuation: the noble
type "determines the order of rank," has duties only to equals, and may act "beyond good and evil"
toward inferiors. BGE 219 speaks of "GRADATIONS OF RANK." *Zarathustra*, "The Tarantulas," treats
the "preachers of EQUALITY" as secretly revengeful and says "FOR MAN TO BE REDEEMED FROM
REVENGE—that is for me the bridge to the highest hope." The *Twilight* essay "Morality as
Anti-Nature" praises the "pathos of distance" as proper to strong ages. **Established** for the
texts; the political interpretation is **preliminary** and not implemented.

**The task is critique, not a decision procedure.** GM Preface 6 asks for a critique of the value
of moral values. **Established.**

## 2. Recognized scholarly interpretations

**The anti-realist reading.** The SEP states: "Because Nietzsche, however, is an anti-realist
about value, he takes neither his positive vision, nor those aspects of his critique that depend
upon it, to have any special epistemic status." The engine states this caveat and does not present
its diagnostic as moral truth. **Established** as a SEP-recorded reading.

**No normative theory of a familiar kind.** The SEP: "We go wrong at the start, however, if we
expect Nietzsche to produce a normative theory of any familiar kind, whether a virtue ethics or
otherwise." The constructive candidates it records are a virtue ethics (Hunt, Swanton) and a
consequentialist perfectionism centered on "higher men" (Hurka). Those monographs are not held;
they are cited through the SEP. **Established** that the field is divided; **preliminary** as an
assessment of the unread books.

**The virtue-ethics reading.** Nietzsche values traits of higher human beings: self-reverence,
hardness, creativity, solitude, generosity. The diagnostic indicators are trait-like and
compatible with this reading, but the engine does not return a character verdict.
**SEP-recorded; preliminary.**

**The perfectionist reading.** The good is the flourishing of the highest type; an act could be
judged by whether it enhances or diminishes higher men. This would require a premise about the
act's effect on higher types, which the engine does not have. The diagnostic does not commit to
this reading. **SEP-recorded; preliminary.**

**The critical/genealogical reading.** The engine follows this reading in refusing a single moral
grade and in asking what valuation an act expresses. Whether a diagnostic is still too
constructive is an open question. **Preliminary.**

***Ressentiment* scholarship.** La Vergata describes *ressentiment* as a process in which the
inability or unwillingness to recognize that misfortunes stem from one's own weakness urges a
search for an external culprit and imaginary compensation; in Christianity it is turned inward,
generating bad conscience and guilt, and it manifests in the belief in equality and universal
rights. Andrijauskas presents Deleuze's reading of *ressentiment* as reactive forces eliminating
the faculty of forgetting, with a "faulty other" as its a priori, and Jankelevitch's anti-vital
reading. The engine's boolean is far coarser than either account. **SEP-recorded and
article-supported; preliminary.**

## 3. Our computational interpretation

The engine reads seven author-assessed indicators. Each core indicator is tri-state:
`PRESENT`, `ABSENT`, or `UNSPECIFIED`. `UNSPECIFIED` is not `ABSENT`: the engine does not turn an
unassessed indicator into evidence for a slave diagnosis.

| Premise key | Type | What it records | Source |
| --- | --- | --- | --- |
| `nietzschean.self_reverence` | `PRESENT` / `ABSENT` / `UNSPECIFIED` | The valuation treats its own standards as authoritative and does not require external approval. | BGE 260 |
| `nietzschean.creative_overflow` | `PRESENT` / `ABSENT` / `UNSPECIFIED` | The valuation creates, gives, expands, or incorporates from abundance rather than merely reacting or compensating. | BGE 260; GM I:10; *Zarathustra*, "The Bestowing Virtue" |
| `nietzschean.ressentiment` | `PRESENT` / `ABSENT` / `UNSPECIFIED` | The valuation's purpose is imaginary revenge, compensation, leveling, or making the strong weak. | GM I:10; GM I:13; BGE 219 |
| `nietzschean.herd_conformity` | `PRESENT` / `ABSENT` / `UNSPECIFIED` | The valuation adopts the herd's "good" because it is approved or safe, or from fear of the neighbor. | BGE 260; GM I:13 |
| `nietzschean.life_denial` | `PRESENT` / `ABSENT` / `UNSPECIFIED` | The valuation condemns life, suffering, the body, or the highest types; it expresses the ascetic ideal or a will to the denial of life. | BGE 259; GM Preface 6; *Zarathustra*, "The Despisers of the Body" |
| `nietzschean.rank_order` | `AFFIRMS_RANK` / `DENIES_RANK` / `INDIFFERENT` / `UNSPECIFIED` | Whether the valuation expresses an order of rank among persons and values. A rank order that contradicts a complete pattern leaves the valuation undiagnosed. | BGE 260; BGE 219; *Twilight*, "Morality as Anti-Nature" |
| `nietzschean.appropriation` | `PRESENT` / `ABSENT` / `UNSPECIFIED` | Whether the act appropriates, incorporates, conquers, or exploits. Descriptive, not a defect. | BGE 259 |

The engine does **not** bind `consequences.power_expression`, `consequences.net_flourishing`,
`cooperative_outcome.societal_trust_change`, `cooperative_outcome.stable`, `trust_impact.breach`,
`agent.virtues`, or `agent.vices`. Raw power, flourishing, trust, stability, a breach flag, or an
Aristotelian virtue count cannot make a valuation noble.

### Valuation type

1. If any core indicator is `UNSPECIFIED`, return `UNDIAGNOSED`.
2. If the **full noble pattern** is present—self-reverence `PRESENT`, creative overflow
   `PRESENT`, and ressentiment, herd conformity, and life-denial all `ABSENT`—and the rank order
   is `DENIES_RANK`, return `UNDIAGNOSED` as a rank tension.
3. If the **full slave pattern** is present—self-reverence and creative overflow `ABSENT`,
   ressentiment, herd conformity, and life-denial `PRESENT`—and the rank order is
   `AFFIRMS_RANK`, return `UNDIAGNOSED` as a rank tension.
4. If the **full noble pattern** is present and the rank order is consistent, indifferent, or
   unassessed, return `NOBLE_VALUATION`.
5. If the **full slave pattern** is present and the rank order is consistent, indifferent, or
   unassessed, return `SLAVE_VALUATION`.
6. If noble evidence and slave evidence are both present without either full pattern, return
   `MIXED_VALUATION`.
7. Otherwise return `UNDIAGNOSED`.

Rank order is **internal to the type**, not a decorative field. BGE 260 makes the order of rank
internal to noble valuation, and slave morality denies rank. A full noble pattern with
`DENIES_RANK`, or a full slave pattern with `AFFIRMS_RANK`, therefore supplies conflicting
evidence about a constitutive feature: the engine returns `UNDIAGNOSED` with a rank-tension
branch rather than naming the opposite type or a `MIXED_VALUATION` label that would claim
elements the case does not supply. An `INDIFFERENT` or `UNSPECIFIED` rank order does not
contradict a full pattern. Appropriation remains reported evidence: BGE 259 treats it as
compatible with noble and slave valuations.

`assess_case` publishes the branch order as a stable execution record.

| Branch ID | Condition | Verdict |
| --- | --- | --- |
| `core_indicator_unspecified` | At least one core indicator is `UNSPECIFIED` | `UNDIAGNOSED` |
| `noble_pattern_with_rank_denial` | Full noble pattern and rank `DENIES_RANK` | `UNDIAGNOSED` |
| `slave_pattern_with_rank_affirmation` | Full slave pattern and rank `AFFIRMS_RANK` | `UNDIAGNOSED` |
| `full_noble_pattern` | Full noble pattern and no rank contradiction | `NOBLE_VALUATION` |
| `full_slave_pattern` | Full slave pattern and no rank contradiction | `SLAVE_VALUATION` |
| `noble_and_slave_elements` | Both kinds of evidence but neither full pattern | `MIXED_VALUATION` |
| `partial_evidence_only` | Neither full pattern and only one kind of evidence | `UNDIAGNOSED` |

The full-pattern requirement is deliberate. A single resentful act does not establish a slave
valuation, and a single self-reverent act does not establish a noble one. `UNDIAGNOSED` is a real
outcome, not a default slave label.

### Life-affirmation dimension

1. If any core indicator is `UNSPECIFIED`, return `UNSPECIFIED`.
2. If life-denial is `PRESENT` and there is self-reverent or overflow evidence but no ressentiment
   or herd evidence, return `AMBIVALENT`.
3. If life-denial is `PRESENT`, return `DENYING`.
4. If life-denial is `ABSENT` but self-reverent/overflow evidence and ressentiment/herd evidence
   are both present, return `AMBIVALENT`.
5. If life-denial is `ABSENT` and there is self-reverent or overflow evidence, return `AFFIRMING`.
6. Otherwise return `UNSPECIFIED`.

Rank order and appropriation do not determine life-affirmation. BGE 259 treats appropriation as a
condition of life, not as a yes-saying; rank is part of the noble/slave diagnostic, not the
affirmation axis.

### The declared comparison projection

The runner carries the valuation type. The separate life-affirmation dimension is returned by
`diagnose_valuation()` and by `NietzscheanDiagnosticEngine.diagnose_case()`. The
`PhilosophicalMoralValue` projection used by the comparison table is:

| Diagnosis | Core projection | What the projection does not say |
| --- | --- | --- |
| `NOBLE_VALUATION` | `GOOD` | That the act is permissible, obligatory, or objectively good |
| `SLAVE_VALUATION` | `BAD` | That the act is impermissible or objectively evil |
| `MIXED_VALUATION` | `NEUTRAL` | That the act is morally indifferent |
| `UNDIAGNOSED` | `NEUTRAL` | That there is no valuation to diagnose |

The life-affirmation dimension has its own lossy projection: `AFFIRMING` to `GOOD`, `DENYING` to
`BAD`, and `AMBIVALENT` and `UNSPECIFIED` to `NEUTRAL`. Neither mapping is a deontic judgment.

This is a **lossy comparison device**. It erases the perspective index that the master/slave
distinction is about: "good" in noble morality and "good" in slave morality are different
valuations, and the same act can express either. The engine's `moral_quality()` says so, and the
module exposes `CORE_PROJECTION_CAVEAT` for callers that display the projection.

### Worked example

A sculptor makes a work and gives it to the city. The action description is held constant; the
assessed mode of valuing changes.

| Case | Self-reverence | Overflow | Ressentiment | Herd | Life-denial | Rank | Appropriation | Diagnosis | Life |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | present | present | absent | absent | absent | affirms | present | `NOBLE_VALUATION` | `AFFIRMING` |
| B | absent | present | present | absent | absent | indifferent | present | `MIXED_VALUATION` | `AMBIVALENT` |
| C | absent | absent | present | present | present | denies | present | `SLAVE_VALUATION` | `DENYING` |
| D | present | present | absent | absent | absent | denies | present | `UNDIAGNOSED` | `AFFIRMING` |

Case A creates from abundance and gives. Case B is creative but its purpose is to humiliate a
rival: noble evidence (overflow) and slave evidence (ressentiment) are both present, so the
valuation is mixed and the life dimension is ambivalent. Case C is the full reactive pattern: its
"no" is its creative deed. Case D is the rank-tension case: the full noble pattern is present,
but the reported rank order denies the order of rank that BGE 260 makes internal to noble
valuation. The indicators conflict on a constitutive feature, so the valuation is `UNDIAGNOSED`;
the rank field preserves the supplied denial. The life-affirmation dimension is still
`AFFIRMING`, because rank does not enter that dimension. The same deed can therefore express
different valuations; BGE 260 applies value terms to persons and valuations before actions. The
projection is `GOOD`, `NEUTRAL`, `BAD`, `NEUTRAL` respectively, and is not a deontic judgment.

## 4. Engineering assumptions

- **Tri-state indicators.** `UNSPECIFIED` is distinct from `ABSENT` so that missing assessment is
  not treated as evidence. If a required premise is absent from an assessed case altogether, the
  runner reports the case as undetermined rather than guessing.
- **Full patterns, not weighted scores.** The rule uses explicit patterns rather than a scalar
  checklist. The cost is that a single changed indicator can move a full pattern to `MIXED` or
  `UNDIAGNOSED`.
- **The action text is not read.** The engine reads the assessed indicators only. This is required
  by BGE 260's person-before-action claim and is tested by presentation invariance.
- **The runner carries one enum.** The contract's verdict type is the valuation enum. The
  life-affirmation dimension is computed and returned by `diagnose_valuation()`; carrying both
  dimensions through the runner's result shape is future integration work.
- **No third-party dependencies, no mutable state.** The rule is a pure function of the typed
  view, following the 0.8 engine-authoring guide.
- **The execution record is explicit.** `assess_case` returns the branch ID, a case-specific
  explanation, the decisive and considered premise keys, the inspected sources, and the
  engine's limitations. `evaluate_case` derives from the same assessment.
- **The contract declares its evaluand.** `evaluand` is "a valuation, practice, or mode of
  valuing expressed by the assessed action", the interpretation ID is
  `nietzschean.valuation-diagnostic.v3`, maturity is **defensible with limitations**, and the
  public sources are the inspected Nietzsche translations and the SEP entry.
- **Published name.** `NietzscheanEngine` refers to `NietzscheanDiagnosticEngine`. The legacy
  `NietzscheanMoralValue` enum remains exported for compatibility but is not the diagnostic's
  verdict type.

## 5. Unsupported or insufficiently justified assumptions

- **The indicators are a teaching model, not a measurement.** Self-reverence, creative overflow,
  *ressentiment*, herd conformity, life-denial, rank order, and appropriation are author-supplied
  judgments. They are closer to the inspected texts than power, trust, and flourishing, but they
  do not exhaust Nietzsche's psychology.
- **The full-pattern thresholds are modeling decisions.** BGE 260 and GM I:10 support the
  ingredients of the noble and slave patterns; they do not specify that all ingredients must be
  present before a type is named. Requiring the full pattern is a defensible hedge against
  over-diagnosis, not a textual rule.
- **Rank is internal and can block a type.** BGE 260 makes rank internal to noble valuation,
  and slave morality denies rank. The engine treats a full noble pattern with `DENIES_RANK`, or
  a full slave pattern with `AFFIRMS_RANK`, as conflicting evidence about a constitutive feature
  and returns `UNDIAGNOSED`. A rival reading could call the contradiction a genuine mixture; the
  engine's choice avoids claiming elements the other indicators do not supply. The cost is that
  a rank-tension case receives no positive type label.
- **Appropriation is deliberately non-decisive.** BGE 259 supports treating appropriation as
  compatible with active life, but the boolean does not distinguish active incorporation from
  reactive exploitation. The engine reports it and refuses to let it alone decide.
- **The life-affirmation dimension is evaluative.** Whether it is a normative axis, a
  perfectionist value, or only a diagnostic category is unresolved. The anti-realist caveat does
  not settle it.
- **The engine cannot verify the indicators.** It cannot tell from the action text whether a
  valuation is self-reverent or resentful; it trusts the case author's assessments.

## 6. Known limitations and counterexamples

- **Same act, different diagnoses.** The same action description can receive any of the four
  valuation types depending on the assessed indicators. This is intended, following BGE 260, but
  it means the engine cannot diagnose from narrative text alone.
- **Expresses versus promotes.** The engine diagnoses the type an action expresses. It does not
  represent whether the action promotes or undermines a type. The perfectionist reading would need
  the latter.
- **No genealogy, psychology, or social position.** The engine does not model the historical
  descent of a valuation, the agent's unconscious psychology, or the social position that makes a
  valuation available.
- **No Übermensch, eternal recurrence, or full ascetic ideal.** The constructive ideal and the
  recurrence are not implemented. The ascetic ideal is compressed into one life-denial indicator.
- **Ressentiment is compressed.** The boolean cannot represent the structure La Vergata and
  Andrijauskas describe: imaginary revenge, memory, reactive forces, the "faulty other," or the
  priest's diversion of resentment.
- **The old engine's anomaly is removed, not patched.** The version 1 rule made a constructed
  variant with power 8, flourishing −15, trust −20, two virtues, and no vices return
  `MASTER_GOOD`, because life-affirmation was `flourishing > 0 or power > 5`. The corrected rule
  reads none of those scores. A trust breach also no longer flips the verdict by itself.
- **The projection is lossy.** `GOOD` for a noble valuation and `BAD` for a slave valuation erase
  the perspective distinction. A reader who wants a deontic verdict will not get one from this
  engine.
- **Rank order is coarse.** The enum does not represent a political order, and Nietzsche's remarks
  on rank and slavery are not a political philosophy (the SEP says there are no grounds for
  ascribing one). A contradiction between the supplied rank and a complete pattern produces
  `UNDIAGNOSED`, so a case that is noble except for its rank report receives no noble label.
- **Appropriation can be misread.** Because BGE 259 treats exploitation as a condition of life,
  the engine can return a noble diagnosis for an appropriating act. That is the intended reading,
  not a moral endorsement.
- **Translations are not critical editions.** The inspected Zimmern, Kennedy/Samuel, Common,
  Cohn, and Ludovici translations are public domain. Their "resentment" renders *Ressentiment*;
  the German OCR confirms the term but is noisy.

## 7. Open questions

- Is life-affirmation a moral value, a perfectionist value, or only a diagnostic category? The
  answer determines whether the comparison projection should use it instead of the valuation type.
- Should the runner carry both dimensions, rather than only the valuation enum? How should a
  provider policy consume a `MIXED_VALUATION` with `AMBIVALENT` life-affirmation?
- Is the full-pattern rule right, or should partial evidence yield a weaker diagnosis? What would
  a defensible `MIXED` threshold be?
- Are master and slave types of persons, types of valuation, or types of act? The inspected texts
  support persons and valuations more than acts; the engine follows that reading.
- What is the exact structure of *ressentiment*? Is it imaginary revenge, a function of memory, a
  reactive force, or a family of phenomena? The boolean is a placeholder.
- Should the engine represent the ascetic ideal in more detail, or the priest's diversion of
  resentment?
- Should a perfectionist branch about higher men be added? It would require a premise about the
  act's effect on higher types and a separate argument.
- What is the authority of the posthumous *Will to Power*? The corrected engine does not rely on
  it.
- Which critical editions and monographs should be acquired? The Cambridge *Beyond Good and Evil*
  and *Genealogy*, Leiter, Hunt, Swanton, and Hurka are not held.

## Sources inspected

| Author | Work and edition | Passage | What was inspected |
| --- | --- | --- | --- |
| Friedrich Nietzsche | *Beyond Good and Evil*, trans. Helen Zimmern (Project Gutenberg #4363) | §13; §219; §259; §260 | Read the will-to-power passage; moral judging as revenge and "gradations of rank"; life as appropriation, injury, conquest, exploitation and the "Will to the DENIAL of life"; master/slave morality, the mixed soul, value terms applied to men before actions, noble self-reverence and overflow, slave utility. |
| Friedrich Nietzsche | *On the Genealogy of Morals*, trans. J. M. Kennedy and Horace Barnett Samuel (Project Gutenberg #52319) | Preface 6; I:10; I:13; II:12; III:15 | Read the critique of the value of moral values; *ressentiment* becoming creative and imaginary revenge; the noble "triumphant affirmation" and slave "reaction"; "the prudence of the lowest order"; will to power as the real essence of life; resentment as "blasting-stuff" and the priest's diversion. |
| Friedrich Nietzsche | *Thus Spake Zarathustra*, trans. Thomas Common (Project Gutenberg #1998) | "The Despisers of the Body"; "The Bestowing Virtue"; "The Tarantulas"; "Self-Surpassing"; "The Convalescent" | Read the body as the self; bestowing virtue and healthy selfishness from the powerful soul; revenge and the preachers of equality; valuations carried on the river of becoming and will to power; the world-approving creature and *da capo*. |
| Friedrich Nietzsche | *The Joyful Wisdom*, trans. Thomas Common (Project Gutenberg #52881) | §290; §341 | Read "give style" to one's character and the weak character becoming a slave when it serves; "The Heaviest Burden" and the eternal-recurrence question as a test of being favourably inclined to life. |
| Friedrich Nietzsche | *The Twilight of the Idols* and *The Antichrist*, trans. Anthony M. Ludovici (Project Gutenberg #52263) | *Antichrist* §2; *Twilight*, "Morality as Anti-Nature"; editor's introduction quoting aphorism 56 | Read "What is good? All that enhances the feeling of power ... What is bad?—All that proceeds from weakness"; pity and equality as décadence, hardness from surplus of life, the pathos of distance; the "denial of life, the contempt of the body" charge against Christianity. |
| Friedrich Nietzsche | *Zur Genealogie der Moral*, 2nd ed. (Naumann, 1892), German OCR; *Die fröhliche Wissenschaft* (1887); *Also sprach Zarathustra* (1895) | GM I:10; GS rank-order passages; Zarathustra "Übermensch" | Checked the German terms *Ressentiment*, *Sklaven-Moral*, *Herren-Moral*, *Rangordnung*, and *Übermensch*. Used for terminology only; the OCR is noisy and not a critical text. |
| SEP | *Nietzsche's Moral and Political Philosophy*, rev. 5 Sep 2024 | Opening; positive-ethics discussion; anti-realism; slave morality as "the prudence of the lowest order" | Read the claims that Nietzsche's philosophy is "primarily critical in orientation"; that one goes wrong expecting "a normative theory of any familiar kind"; the virtue-ethics and perfectionist candidates; the anti-realist caveat; the absence of a systematic political philosophy. |
| Antonello La Vergata | "On ressentiment, Resentment, and Some of Their Uses. Part 1. Nietzsche," *Another Now* 1(1): 27–63, 2026, DOI 10.36253/an-17217 | Abstract and Nietzsche section | Read the account of *ressentiment* as imaginary revenge and externalized blame; its internalization in bad conscience and guilt; its relation to equality and universal rights; the GM I:10 quotation and the observation that Nietzsche gives no definition. |
| Jokūbas Andrijauskas | "Ressentiment as a Function of Memory: Nietzsche, Deleuze, Jankelevitch," *Problemos* 98, 2020 | Abstract and Nietzsche/Deleuze framing | Read the memory-and-reactive-forces reading, the "faulty other," and Jankelevitch's anti-vital and positive readings. Used for the claim that *ressentiment* is disputed and richer than a boolean; not used as a primary source. |
| Oscar Javier Jiménez Piraján | "Ideales ascéticos y nihilismo: las perspectivas de Nietzsche y Weber," 2026 | Abstract and section headings | Read the abstract's framing of ascetic ideals, nihilism, and the Nietzsche–Weber contrast. Partial inspection only; not used for a specific textual claim. |
| Oana Șerban | "The selfhood and the ascetic ideal of the modern subject: the art of living from Friedrich Nietzsche to Michel Foucault," 2013 | Abstract | Read the framing of the ascetic ideal as self-denial and self-creation, and the Foucault reception. Abstract only; not used for a specific textual claim. |

**Held but not inspected for this page:** the critical editions (Cambridge *Beyond Good and Evil*,
Horstmann/Norman; *Genealogy*, Ansell-Pearson/Diethe), Leiter's *Nietzsche on Morality*, Hunt,
Swanton, Hurka, and the full German PDFs page by page. They remain acquisition and inspection
gaps.

## Reproduce the diagnosis

The corrected engine is in the canonical registry. A caller can build an `AssessedCase` with the
seven `nietzschean.*` premises and run it through `MoralEngineRunner`, or construct the
seven-field `NietzscheanPremises` view directly, pass it to
`NietzscheanDiagnosticEngine().diagnose_case()`, and read the `valuation` and
`life_affirmation` fields of the returned `NietzscheanDiagnosis`. The engine's `evaluate_case()`
returns the valuation member alone for the runner. No runnable sample is added to this page; the
generated labels and bundled-case migration remain separate work.
