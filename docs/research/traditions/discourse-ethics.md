---
layout: landing
title: "Discourse Ethics (Habermas)"
description: "An audit of the discourse-ethics engine: Habermas's (D) and (U), the discourse rules, the distinction between invalid tests and unjustified norms, and the limits of a norm-justification verdict."
permalink: /research/traditions/discourse-ethics/
untranslated: true
---

# Discourse Ethics (Habermas)

Discourse ethics asks whether a norm could be accepted by all who are affected by it, under
conditions that make rational agreement possible. The engine implements one declared
reconstruction of Jürgen Habermas's principles (D) and (U) and of the discourse rules of
inclusion, equal standing, freedom to question, and non-coercion. It assesses a **norm**, not
a token act, and it does not simulate a discourse. **Defensible with limitations.**

> **Library status.** *Moral Consciousness and Communicative Action* (trans. Lenhardt and
> Nicholsen, 1990) is now held and inspected. The formulations of (D) and (U) are checked
> against pp. 65–66, the discourse rules against pp. 89–93, and the distinction between a
> practical discourse about a common interest and a fair compromise against pp. 72–73.
> *Justification and Application* (1993) and *Between Facts and Norms* (1996) are not held;
> their application and democratic-theory claims remain reported through the SEP or the 1988
> Howison lectures. Forst (2016), Wang (2007), and the SEP entry "Public Reason" were also
> inspected. See the source table below and the
> [bibliography]({{ '/research/bibliography/' | relative_url }}).

## 1. Literature-supported claims

**Established as readings of the inspected texts.**

- **Discourse is argumentation aimed at rationally motivated consensus.** "Discourse is not
  a synonym for language or speech. Only speech that is explicitly oriented towards reaching
  rationally motivated consensus counts as discourse" (SEP, §3.1, reporting Habermas).
- **The discourse rules are inclusion, freedom to question and assert, and non-coercion.**
  Habermas proposes: "(1) Every subject with the competence to speak and act is allowed to
  take part in a discourse. (2) a. Everyone is allowed to question any assertion whatever.
  b. Everyone is allowed to introduce any assertion whatever into the discourse. c. Everyone
  is allowed to express his attitudes, desires, and needs. (3) No speaker may be prevented,
  by internal or external coercion, from exercising his rights as laid down in (1) and (2)"
  (quoted in SEP, §3.1, from Habermas 1983/1990: 89). The SEP notes that this list is "not
  intended to be complete" and that Habermas "nowhere provides a complete list."
- **Principle (D) applies to action norms.** "Only those action norms are valid to which all
  possibly affected persons could agree as participants in rational discourse" (Habermas
  1992b/1996b: 107, quoted in SEP, §3.3). The scope of the consensus is "all those affected."
- **Principle (U) asks about consequences and alternatives.** "All affected can accept the
  consequences and the side effects its general observance can be anticipated to have for
  the satisfaction of everyone's interests (and these consequences are preferred to those of
  known alternative possibilities)" (Habermas 1983/1990: 65; verified in the held English
  edition, p. 65).
- **A fair compromise is not yet a moral norm.** Habermas distinguishes a practical
  discourse, in which participants "strive to clarify a common interest," from negotiating a
  compromise, in which they "try to strike a balance between conflicting particular
  interests." A compromise has its own conditions of fairness, but it is not the same as a
  discursively justified moral norm (Habermas 1990, pp. 72–73).
- **(U) is dialogical, not monological.** The SEP reports that Kant's universalization test
  is "monological," because each person can perform it alone, while the procedure captured
  by (U) is "dialogical" because it "must involve other people acting together" (SEP, §3.4).
- **(U) reconstructs an actual practice.** "(U) is not a hypothetical test for generating
  moral norms. It rationally reconstructs an actual practice by which real moral agents, as
  participants in an actual discourse, themselves ascertain the validity of moral norms, or
  institute them" (SEP, §3.4). This is why the engine reads assessor-supplied premises
  rather than pretending to run an ideal speech situation.
- **Justification and application are distinct.** In the 1988 Howison lecture "The Concept
  of Practical Reason," Habermas says that "the application of laws requires an additional
  argumentation of its own" and that "the procedure of justification remains uncomplete
  until it is complemented by an as rational procedure of application." He calls the
  additional principle a "principle of appropriateness": it selects which already-justified
  norm is most suited to a situation described as exhaustively as possible.
- **The derivation of (U) is contested.** The SEP reports that "neither Habermas's
  followers, with the possible exception of Rehg (1991 & 1994), nor any of his critics,
  think that this logical derivation of (U) goes through," and that Habermas "gradually backs
  away from the claim that (U) can be given a logical or formal derivation" (SEP, §3.3).
- **Forst grounds basic rights in a right to justification.** "Basic rights are reciprocally
  and generally valid — i.e., mutually justifiable — claims on others"; "Reciprocity means
  that no one may make demands that he or she denies to others and no one may impose his or
  her non-generalizable views, interests or values on others. Generality means that all
  those for whom norms claim to be valid have to be equally involved" (Forst 2016, pp. 7,
  13). Forst's theory is a bridge to the rights tradition, not the core of this engine.

## 2. Recognized scholarly interpretations

**Preliminary: these are positions serious interpreters hold, not settled doctrine.**

- **Apelian transcendental pragmatics.** Karl-Otto Apel tries to derive a minimal ethics
  from the pragmatic preconditions of communication, using a performative-contradiction
  argument. Habermas adopts the discourse rules but distances himself from Apel's "ultimate
  justification": the SEP says the test of performative contradiction identifies rules of
  discourse but does not justify them (SEP, §3.2). The engine does not implement the
  transcendental derivation.
- **Forstian justification theory.** Forst grounds basic rights in each person's right to
  justification and in the criteria of reciprocity and generality (2016, pp. 7–14). This is
  a powerful Kantian-constructivist theory of rights, but it is not Habermas's general
  norm-testing procedure. The engine cites it as a rival and a bridge, not as its rule.
- **Benhabib's supplementary-premises objection.** The SEP reports that Benhabib argues
  that (U) is redundant and that (D) needs "supplementary moral premises of 'universal
  respect' and 'egalitarian reciprocity'" (SEP, §3.3). The engine does not settle whether
  the discourse rules are sufficient or need those supplementary premises; it treats them
  as the conditions of a valid test.
- **Rawlsian public reason.** Rawlsian public reason asks whether coercive political power
  can be justified by reasons all reasonable citizens can accept. It is narrower than
  discourse ethics: it applies to constitutional essentials and political values, not to all
  action norms, and it does not require an actual discourse (SEP, "Public Reason," §1).
  The engine does not implement public reason.
- **Ideal discourse as a counterfactual test.** One could ask whether a norm would be
  accepted in an ideal speech situation. The engine refuses to treat that counterfactual as
  a decision procedure. Habermas says (U) reconstructs an actual practice, and the engine
  records the assessor's judgment about the actual or possible acceptability instead.
- **Discourse as a decision procedure.** One could simulate deliberation and output a
  consensus. The premise types cannot carry agent models, preferences, or a deliberation
  protocol, and the SEP's account of (U) resists treating it as a generative algorithm. The
  engine records the conditions and the acceptability state; it does not decide the norm.

## 3. Our computational interpretation

**Declared interpretation.** The engine assesses whether the action norm under which an act
falls could be accepted by all affected persons under conditions of inclusion, equal
standing, freedom to question, non-coercion, and consideration of consequences and
alternatives. It distinguishes a norm that fails a valid discursive test from a test that
was never validly conducted. It does not run a discourse, count votes, or generate a norm.
**Every premise is assessor-supplied.**

The engine reads ten premises:

| Key | Type | Role |
| --- | --- | --- |
| `discourse_ethics.affects_others` | boolean | Does the norm affect anyone other than the agent? |
| `discourse_ethics.affected_included` | boolean | Discourse rule (1): are all affected included? |
| `discourse_ethics.equal_standing` | boolean | Can participants question and assert with equal standing? |
| `discourse_ethics.freedom_to_question` | boolean | Discourse rule (2): freedom to question, assert, and express needs |
| `discourse_ethics.coercion_absent` | boolean | Discourse rule (3): no internal or external coercion |
| `discourse_ethics.consequences_considered` | boolean | Principle (U): consequences of general observance considered |
| `discourse_ethics.alternatives_considered` | boolean | Principle (U): known alternatives considered |
| `discourse_ethics.consequences_preferred` | boolean | Principle (U): the consequences of general observance are preferred to those of known alternatives |
| `discourse_ethics.acceptability` | `ALL_ACCEPT`, `ALL_ACCEPT_COMPROMISE`, `SOME_REJECT_WITH_GENERALIZABLE_REASON`, `SOME_REJECT_WITH_REASON`, `SOME_REJECT_NO_REASON`, `UNTESTED` | The assessor's acceptability judgment, not a vote count |
| `discourse_ethics.application_contested` | boolean | Is applying the justified norm to this situation contested? |

Branch order (`morals/philosophy/traditions/discourse_ethics.py`):

| Order | Test | Verdict |
| --- | --- | --- |
| 1 | The norm affects no one else | `NO_NORMATIVE_CLAIM` |
| 2 | Inclusion, equal standing, freedom to question, or non-coercion is absent | `DISCOURSE_CONDITIONS_UNMET` |
| 3 | Acceptability is untested, or consequences or alternatives were not considered | `JUSTIFICATION_UNDERDETERMINED` |
| 4 | The consequences of general observance are not preferred to a known alternative | `DISCURSIVELY_UNJUSTIFIED` |
| 5 | Every affected person accepts a fair compromise among particular interests, but no common interest is established | `JUSTIFICATION_UNDERDETERMINED` |
| 6 | A valid test yields a generalizable, reciprocal reasoned rejection | `DISCURSIVELY_UNJUSTIFIED` |
| 7 | A valid test yields a reasoned rejection not shown to be generalizable | `JUSTIFICATION_UNDERDETERMINED` |
| 8 | A valid test yields a bare rejection | `JUSTIFICATION_UNDERDETERMINED` |
| 8 | The norm is justified but its application here is contested | `APPLICATION_UNCERTAIN` |
| 9 | All affected could accept, conditions met, consequences preferred to known alternatives | `DISCURSIVELY_JUSTIFIED` |

The comparison projection maps `DISCURSIVELY_JUSTIFIED` to `GOOD`, `DISCURSIVELY_UNJUSTIFIED`
to `BAD`, and the four non-verdict-of-the-norm outcomes to `NEUTRAL`. The projection is for
comparison, not a claim that a norm's justification is exhausted by three values.

**Worked examples** (executable in `tests/test_tradition_discourse_ethics.py`):

- *Excluded workers.* A scheduling norm is adopted by managers while the affected workers are
  not included. All other premises may be favorable; the verdict is
  `DISCOURSE_CONDITIONS_UNMET`. The engine does not say the norm is unjustified, because no
  valid test occurred.
- *Coerced consent.* A policy is "accepted" after managers threaten to fire anyone who
  objects. `acceptability` is `ALL_ACCEPT` and `coercion_absent` is false. The verdict is
  `DISCOURSE_CONDITIONS_UNMET`, not `DISCURSIVELY_JUSTIFIED`.
- *Generalizable rejection.* A norm imposes a burden that the minority can show applies to
  everyone affected, and the minority rejects it with that generalizable, reciprocal reason.
  Conditions are met; the verdict is `DISCURSIVELY_UNJUSTIFIED`.
- *Self-serving rejection.* A single affected person rejects the norm with a reason that
  exempts that person or imposes a non-generalizable burden on others. The verdict is
  `JUSTIFICATION_UNDERDETERMINED`: (U) asks whether all affected could accept, and one
  self-serving objection is not a discursive defeat.
- *Worse than an alternative.* Everyone affected could accept the norm, but the assessor
  records that the consequences of a known alternative are preferred. The verdict is
  `DISCURSIVELY_UNJUSTIFIED`: universal acceptance alone does not satisfy (U)'s comparative
  clause.
- *Bare rejection.* The same minority rejects the norm but gives no articulated reason. The
  verdict is `JUSTIFICATION_UNDERDETERMINED`: the engine will not treat an unreasoned
  objection as a decisive discursive defeat.
- *Contested application.* A confidentiality norm is justified in general, but a clinician
  disputes whether it applies when disclosure could prevent serious harm. The verdict is
  `APPLICATION_UNCERTAIN`; the norm's justification is not reopened.
- *Private norm.* A norm affects no one else. The verdict is `NO_NORMATIVE_CLAIM`; there is
  no discourse claim to test.

## 4. Engineering assumptions

**Established (code):**

- **Six verdict members.** The enum separates `DISCURSIVELY_JUSTIFIED`,
  `DISCURSIVELY_UNJUSTIFIED`, `DISCOURSE_CONDITIONS_UNMET`,
  `JUSTIFICATION_UNDERDETERMINED`, `APPLICATION_UNCERTAIN`, and `NO_NORMATIVE_CLAIM`.
- **The conditions are separate premises.** A single `conditions_met` boolean would hide
  which condition failed. The enum does not name the failed condition, but the premise block
  and the quality gloss show it; this is a deliberate first-pass choice.
- **`affects_others` is a verdict member, not an applicability path.** The runner's
  inapplicability mechanism could carry it, but the engine returns a neutral verdict so that
  the case remains auditable as a norm with no affected others.
- **`acceptability` is a six-member enum, not a count.** A majority preference is not a
  consensus. A reasoned minority rejection blocks the claim that all could accept only when
  its reason is generalizable and reciprocal; a single self-serving objection does not.
- **The comparative clause is a separate premise.** `consequences_preferred` records whether
  the consequences of general observance are preferred to those of known alternatives. The
  checklist premises (`consequences_considered`, `alternatives_considered`) record only that
  the comparison was made; they do not settle its result.
- **The norm description is public vocabulary, not a bound premise.** Contract v2 removed
  `norm_description` because the rule did not read it; a premise that cannot change the
  verdict is not bound. The definition and enum remain public.
- **The action text is presentation.** The rule is a pure function of the declared premises;
  the action string and case label do not affect the verdict.
- **No simulation, no vote counting, no norm generation.** The engine records an assessor's
  judgments about the conditions and the acceptability state.
- **One verdict enum.** There is no second moral verdict. The engine's output is about a
  norm's justification status, not the moral worth of a person.

## 5. Unsupported or insufficiently justified assumptions

**Preliminary: choices the code needs but the literature does not settle.**

- **Booleans cannot represent degree.** Inclusion, equal standing, freedom to question, and
  non-coercion are graded in practice. A participant can be partly included, or coerced by
  structural dependence rather than a threat. The engine reads a binary assessment.
- **The generalizability judgment is supplied, not tested.** The engine reads an
  `acceptability` member that says whether the rejection's reason is generalizable and
  reciprocal; it does not examine the reason. Forst's reciprocity criterion is the
  interpretive basis, and Habermas's (U) may or may not require it. A case author can
  misclassify a self-serving objection as generalizable.
- **A bare rejection is underdetermined.** A Habermasian might say that an actual rejection
  still blocks actual consensus, even if no reason has been articulated. The engine chooses
  to distinguish actual rejection from a reasoned discursive objection; that choice is ours,
  not a quotation from Habermas.
- **`affects_others` can be wrong.** The assessor decides who is affected. A norm with
  indirect or future effects may be misclassified as private, and the engine has no
  independent check.
- **The engine models moral discourse only.** Habermas distinguishes pragmatic, ethical, and
  moral uses of practical reason. The rule does not represent that distinction, and its
  verdicts should not be read as the result of an ethical or pragmatic discourse.
- **Actual and hypothetical acceptability are not distinguished.** Habermas says (U)
  reconstructs an actual practice. The `acceptability` premise does not say whether the
  acceptance is actual, possible, or hypothetical, and the engine cannot tell.
- **The application layer is provisional.** The justification/application distinction is
  supported by the 1988 lecture, but the detailed theory of application discourse (Günther
  1993) is not held or implemented. `APPLICATION_UNCERTAIN` is a placeholder, not a complete
  application rule.
- **The derivation of (U) is not established.** The engine uses (D) and (U) as a normative
  procedure, not as a proven theorem. The SEP reports that the logical derivation is
  contested.
- **The discourse rules are not complete.** Habermas's list is representative, not
  exhaustive. The engine implements four conditions, not the whole ideal speech situation.

## 6. Known limitations and counterexamples

- **The engine cannot run a discourse.** It cannot generate arguments, test the
  generalizability of reasons, or discover who is affected. Its verdict is only as good as
  the assessor's premises.
- **A coerced "consensus" is caught only if the assessor records it.** If `coercion_absent`
  is supplied as true, an actually coerced agreement returns `DISCURSIVELY_JUSTIFIED`. The
  fault is in the assessment, but the engine offers no independent check.
- **Exclusion can be invisible.** If `affected_included` is supplied as true while a
  stakeholder group was excluded, the engine cannot detect the exclusion.
- **A generalizability label can be mistaken or parochial.** A case author can describe a
  self-serving objection as generalizable, or a generalizable objection as self-serving. The
  engine does not weigh the reason's quality; it reads the supplied classification.
- **A majority cannot legitimate a norm over a generalizable reasoned objection.** This is a
  feature, not a bug, but it means the engine can return `DISCURSIVELY_UNJUSTIFIED` for a
  norm that is popular and legally enacted.
- **Justified norms can be misapplied.** `APPLICATION_UNCERTAIN` flags the problem but does
  not decide which norm applies or how it applies.
- **The verdict is about a norm, not an act.** A user who asks "was this act right?" will
  receive an answer about the norm under which the act falls. That is the intended
  Habermasian structure, but it is easy to misread.
- **The comparative preference is supplied, not computed.** The engine reads whether the
  assessor judges the norm's consequences preferable to known alternatives. It does not
  compare outcomes itself or aggregate interests.
- **No power analysis beyond the coercion premise.** Structural injustice, background
  inequality, and ideological distortion are not modeled except as they appear in the
  assessor's judgments.
- **No learning or revision.** A real discourse can revise the agenda, the norm, and the
  participants' preferences. The engine sees a snapshot.

## 7. Open questions

- Should the four discourse conditions be graded rather than binary?
- Is the generalizable/self-serving distinction the right reconstruction of (U), or should
  the engine test a rejection's reason more directly? The current rule reads the assessor's
  classification.
- Should the comparative-preference judgment be a boolean, or should it report which
  alternative is preferred and by whom?
- Should the engine distinguish actual, possible, and hypothetical acceptance?
- Should `affects_others` be handled by the runner's applicability path instead of a verdict
  member?
- Should the verdict record name the failed condition, as the research dossier suggested,
  or is the premise block sufficient?
- How should the engine represent the difference between moral, ethical, and pragmatic
  discourse?
- Can an application-discourse layer be implemented without Günther's *The Sense of
  Appropriateness*?
- Would Habermas scholars accept the six-verdict vocabulary, or does it conflate questions
  Habermas keeps apart?
- What would a discourse participant say about the engine's treatment of unreasoned
  rejection? The choice is philosophically contestable.

## Source table

| Author | Title | Edition / venue | Passage inspected | What was inspected |
| --- | --- | --- | --- | --- |
| Finlayson, James Gordon | "Jürgen Habermas" | *Stanford Encyclopedia of Philosophy*, first published 2023-09-15 | §§3.1–3.4, 4.2–4.3 | Canonical HTML; discourse rules (1)–(3), (D) and (U), dialogical vs. monological, the contested derivation, co-originality, the democratic principle |
| Habermas, Jürgen | "The Concept of Practical Reason" | Howison Lecture in Philosophy, UC Berkeley, 4 October 1988; public lecture transcript | The application-problem passage | Transcript; justification/application distinction, "principle of appropriateness," the incompleteness of justification without application |
| Habermas, Jürgen | "Morality, Law and Politics" | Howison Lecture in Philosophy, UC Berkeley, 5 October 1988; public lecture transcript | Passages on moral discourses of justification and application, equal consideration of interests, and the public sphere | Transcript; the impartiality of moral discourse and its institutional conditions |
| Forst, Rainer | "The Justification of Basic Rights: A Discourse-Theoretical Approach" | *Netherlands Journal of Legal Philosophy* 45(3) (2016): 7–27 | pp. 7–14 | Open-access PDF; reciprocity and generality, the right to justification, basic rights as reciprocally and generally justifiable claims |
| Wang, Peng-Hsiang | "Coherence and Revision: Critical Remarks on the Günther–Alexy Debate" | Author-hosted offprint, 2007, pp. 23–30; volume not printed in the PDF | pp. 23–24 | Offprint; Günther's distinction between justification (validity) and application (appropriateness), norm collisions, the coherence criterion |
| Quong, Jonathan | "Public Reason" | *Stanford Encyclopedia of Philosophy*, substantive revision 2022-04-20 | §1 | Canonical HTML; the contrast between public reason, consent, and truth; Habermas's discourse ethics as one grounding of public reason |
| Habermas, Jürgen | *Moral Consciousness and Communicative Action* | Trans. Christian Lenhardt and Shierry Weber Nicholsen (Polity Press, 1990; 2007 reprint) | pp. 65–66 ((U) and (D)); pp. 72–73 (practical discourse versus compromise); pp. 89–93 (discourse rules and the derivation of (U)) | Inspected: held PDF and text companion |
| Habermas, Jürgen | *Justification and Application: Remarks on Discourse Ethics* | Trans. Ciaran Cronin (MIT Press, 1993) | Not inspected | **Not held**; the application layer is provisional |
| Habermas, Jürgen | *Between Facts and Norms* | Trans. William Rehg (MIT Press, 1996) | Not inspected | **Not held**; the democratic principle is reported through the SEP |
| Apel, Karl-Otto | *Towards a Transformation of Philosophy* | Trans. Glyn Adey and David Frisby (Routledge & Kegan Paul, 1980) | Not inspected | **Not held**; the transcendental-pragmatic rival is reported through the SEP |
| Günther, Klaus | *The Sense of Appropriateness* | Trans. John Farrell (SUNY Press, 1993) | Not inspected | **Not held**; the application layer is not implemented |
| Benhabib, Seyla | *Situating the Self* | Routledge, 1992 | Not inspected | **Not held**; the supplementary-premises objection is reported through the SEP |
| Rehg, William | *Insight and Solidarity* | University of California Press, 1994 | Not inspected | **Not held**; the sympathetic reconstruction of the derivation is reported through the SEP |

The engine's worked examples are executable in `tests/test_tradition_discourse_ethics.py`:
an inclusive norm accepted by all, with consequences preferred to known alternatives, is
`DISCURSIVELY_JUSTIFIED`; excluding an affected group, or coercing the agreement, returns
`DISCOURSE_CONDITIONS_UNMET`; a generalizable reasoned rejection, or a norm whose
consequences are worse than a known alternative, returns `DISCURSIVELY_UNJUSTIFIED`; a
self-serving or bare rejection returns `JUSTIFICATION_UNDERDETERMINED`.
