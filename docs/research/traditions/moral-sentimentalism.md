---
layout: landing
title: "Moral Sentimentalism (Humean)"
description: "An audit of the Humean sentimentalist engine: the trait as evaluand, the four features, the common point of view, artificial virtues, and the limits of a proxy for moral sentiment."
permalink: /research/traditions/moral-sentimentalism/
untranslated: true
---

# Moral Sentimentalism (Humean)

Moral sentimentalism holds that moral distinctions are grounded in sentiment rather than
reason alone. This page audits one declared Humean implementation. The primary evaluand is
the **character trait** an action expresses; the action verdict is derivative. The engine
reads Hume's four sources of approval plus a common-point-of-view gate, and it reports what
a corrected spectator would feel. It cannot feel approval or disapproval itself. Its
declared maturity is **defensible with limitations** (`defensible-with-limitations`), and
every verdict publishes the branch that decided it.

> **Library status.** Hume's *Treatise of Human Nature* and *An Enquiry Concerning the
> Principles of Morals* were inspected in public-domain Project Gutenberg editions. Adam
> Smith's *Theory of Moral Sentiments* (1777) was inspected in a public-domain Gutenberg
> edition. Hutcheson's *Inquiry* (1726) and *Essay on the Nature and Conduct of the
> Passions* (1728) were inspected in public-domain Internet Archive scans with OCR text; the
> OCR is noisy, and the quotations below were checked against it. Critical editions of Hume,
> Smith, and Hutcheson are **not held**. The SEP entries on Hume's moral philosophy, moral
> sentimentalism, Smith, and Hutcheson were inspected, along with recent work by Chamberlain
> (2022) and Mueller (2016). See the source table below and the
> [bibliography](/research/bibliography/).

## 1. Literature-supported claims

**Established as readings of the inspected texts.**

- **Morality is felt, not judged by reason alone.** "Morality, therefore, is more properly
  felt than judged of; though this feeling or sentiment is commonly so soft and gentle, that
  we are apt to confound it with an idea" (*Treatise* 3.1.2, Gutenberg edition).
- **The sense of virtue is a satisfaction from contemplating a character.** "To have the
  sense of virtue, is nothing but to feel a satisfaction of a particular kind from the
  contemplation of a character. The very feeling constitutes our praise or admiration"
  (*Treatise* 3.1.2).
- **The standard object of evaluation is a quality of mind.** The SEP reports that "the
  standard object of moral evaluation is a 'quality of mind,' a character trait," and that
  "evaluation of an action is derived from evaluation of the inner quality we suppose to
  have given rise to it" (SEP, "Hume's Moral Philosophy," §9).
- **Approval has four sources.** "Every quality of the mind is denominated virtuous, which
  gives pleasure by the mere survey; as every quality, which produces pain, is called
  vicious. This pleasure and this pain may arise from four different sources. For we reap a
  pleasure from the view of a character, which is naturally fitted to be useful to others,
  or to the person himself, or which is agreeable to others, or to the person himself"
  (*Treatise* 3.3.1). The SEP calls these "empirical generalizations about the traits as
  first identified by their effects on the moral sentiments," not a definition (SEP, §7).
- **The common point of view corrects partiality and distance.** "We give the same
  approbation to the same moral qualities in China as in England"; to avoid continual
  contradiction, "we fix on some steady and general points of view; and always, in our
  thoughts, place ourselves in them" (*Treatise* 3.3.1).
- **Justice and fidelity are artificial virtues.** Hume treats justice, fidelity, and
  allegiance as virtues approved for the public utility of their general observance, not for
  a natural sentiment independent of convention (*Treatise* 3.2.1–3.2.12; *Enquiry* V: "the
  utility, resulting from the social virtues, forms, at least, a PART of their merit").
- **Reason discovers facts; sentiment pronounces.** "Reason and sentiment concur in almost
  all moral determinations and conclusions"; "the final sentence ... depends on some internal
  sense or feeling, which nature has made universal in the whole species" (*Enquiry* I).
- **Hume blocks the deduction of an ought from an is.** "I meet with no proposition that is
  not connected with an ought, or an ought not ... how this new relation can be a deduction
  from others, which are entirely different from it" (*Treatise* 3.1.1). The engine's
  normative premise is stipulated, not derived.
- **Smith's standard is the impartial spectator.** "We examine it as we imagine an impartial
  spectator would examine it" (*Theory of Moral Sentiments*, Part III, ch. II). Smith
  describes "an impartial spectator who considers our conduct with the same indifference
  with which we regard that of other people," and says it is the impartial spectator who
  "shows us the propriety of generality and the deformity of injustice."
- **Hutcheson's moral sense perceives virtue and vice.** "The fourth Class we may call the
  Moral Sense; by which we perceive Virtue, or Vice in our selves, or others" (*Essay on the
  Nature and Conduct of the Passions*, 1728, p. 5 of the treatise). Hutcheson treats
  benevolence as the primary virtuous motive: "the Person whom we imagine perfectly
  virtuous, acts immediately from the Love of others" (*Inquiry*, 1726, Treatise II).

## 2. Recognized scholarly interpretations

**Preliminary: these are positions serious interpreters hold, not settled doctrine.**

- **The Humean four-feature/sympathy reading (implemented).** Moral approval is caused by
  pleasure of a special kind, elicited by contemplating a character from a corrected point
  of view; the four features are the empirical sources of that pleasure. The SEP lists four
  interpretations of Hume's moral judgment — non-propositional, subjective-description,
  dispositional, and moral-sensing — and says all four have textual support (SEP, §6). The
  engine's output is compatible with a dispositional reading ("the trait is such as to elicit
  approval from a corrected spectator"), but the implementation does not settle the
  metaethical debate.
- **The Smithian impartial-spectator reading.** Smith's sympathy is projective: we imagine
  how we would feel in another's circumstances, and we approve when our sentiments concord
  with those of an informed, impartial spectator. Propriety is the fit between conduct and
  motive. A Smithian engine would assess the propriety of the motive and the spectator's
  sympathy, and would distinguish approval of the conduct from approval of the agent.
- **The Hutchesonian moral-sense reading.** Hutcheson's moral sense is an inward faculty
  that perceives virtue and vice and yields the simple ideas of approbation and condemnation.
  The primary virtuous motive is benevolence, ideally "universal calm Benevolence"; reason is
  instrumental. A Hutchesonian engine would assess the benevolence of motive, not the four
  Humean features.
- **Empathy-based and ideal-observer descendants.** Contemporary sentimentalisms (for example
  Slote's empathy-based account) and ideal-observer theories inherit the Humean and Smithian
  idea that moral judgments are responses of a suitably corrected observer. The SEP's
  "Moral Sentimentalism" entry surveys these positions; this engine implements none of them
  directly.
- **The rationalist/sentimentalist hybrid.** Hume allows reason to discover facts,
  consequences, and the general tendency of a trait, while sentiment pronounces the final
  sentence. The engine reads factual and evaluative features as premises; it does not claim
  that the features alone entail the verdict.
- **Recent challenges to the standard reading of the common point of view.** Chamberlain
  (2022) argues that Hume's "common point of view" is not best read as an imaginative
  correction of variable sentiments; in the *Enquiry*, he argues, it is closer to a choice to
  express calm moral sentiments. Mueller (2016) treats Smith's ideal impartial spectator as a
  constructed ideal or representative spectator rather than a literal person. These readings
  are recorded as live disputes; the engine's gate is a modeling choice, not a claim that the
  dispute is settled.

## 3. Our computational interpretation

**Declared interpretation.** Interpretation ID `sentimentalism.humean-four-feature.v2`,
contract version 2. The engine evaluates the character trait an action expresses, using
Hume's four features and a common-point-of-view gate. It distinguishes natural virtues from
artificial virtues, and it refuses to blend Smith's impartial spectator or Hutcheson's moral
sense into the Humean rule. The engine cannot feel; its verdict is a proxy report.

The engine binds six premises. Each carries a distinction that the rule uses, and none is
verdict-inert: each can change a verdict in at least one branch.

| Key | Type | Role in the rule |
| --- | --- | --- |
| `moral_sentimentalism.agreeable_to_agent` | `POSITIVE`, `NEUTRAL`, `NEGATIVE` | Hume's first feature, judged from the common point of view; a source of approval or disapproval in the feature comparison |
| `moral_sentimentalism.agreeable_to_others` | `POSITIVE`, `NEUTRAL`, `NEGATIVE` | Hume's second feature; a source of approval or disapproval in the feature comparison |
| `moral_sentimentalism.useful_to_agent` | `POSITIVE`, `NEUTRAL`, `NEGATIVE` | Hume's third feature; a source of approval or disapproval in the feature comparison |
| `moral_sentimentalism.useful_to_others` | `POSITIVE`, `NEUTRAL`, `NEGATIVE` | Hume's fourth feature, and the public-utility test that reaches the artificial-virtue branch |
| `moral_sentimentalism.common_point_of_view` | boolean | The gate: is the assessment corrected for partiality and distance? |
| `moral_sentimentalism.artificial_virtue` | boolean | Is the trait approved as an artificial virtue for public utility? |

The first-pass contract also bound a free-text trait description. It was verdict-inert and
was removed from the contract; the trait is named by the case's action text. The public
definition and version remain for records, but a missing description cannot change a
verdict.

The three-valued feature premise is a deliberate refinement. A boolean "useful: true/false"
cannot distinguish "not useful" from "harmful," and a set of booleans with no negative
features cannot make `MIXED` reachable without inventing a weighting Hume does not supply.
Hume's own text treats each source as capable of giving pleasure or pain; the engine's
`POSITIVE` / `NEUTRAL` / `NEGATIVE` records that direction.

Branch order (`morals/philosophy/traditions/moral_sentimentalism.py`). Every assessment
names the branch that decided it and explains which spectator correction or public-utility
test was decisive:

| Order | Branch ID | Test | Verdict |
| --- | --- | --- | --- |
| 1 | `uncorrected_common_point_of_view` | The assessment is not from the common point of view | `UNDETERMINED` |
| 2 | `artificial_virtue_public_utility` | The trait is artificial and useful to others | `APPROVED_AS_ARTIFICIAL` |
| 3 | `only_disapproving_features` | At least one feature is negative and none is positive | `DISAPPROVED` |
| 4 | `conflicting_features` | At least one feature is positive and at least one is negative | `MIXED` |
| 5 | `approving_features_only` | At least one feature is positive and none is negative | `APPROVED` |
| 6 | `no_feature_established` | All four features are neutral | `UNDETERMINED` |

The common-point gate is checked first. The artificial-virtue branch is lexical: with a
corrected point of view, an artificial virtue useful to others is approved for public
utility even when other features are disagreeable or costly to the agent. The remaining
branches count positive and negative features; the engine does not weight them.

### Verdicts

| Verdict | Meaning | Core projection |
| --- | --- | --- |
| `APPROVED` | A corrected spectator finds at least one source of approval and no source of disapproval | `GOOD` |
| `APPROVED_AS_ARTIFICIAL` | An artificial virtue is approved for its public utility, though its observance may cost the agent | `GOOD` |
| `DISAPPROVED` | Every established feature is a source of disapproval | `BAD` |
| `MIXED` | The features conflict; Hume supplies no exchange rate | `NEUTRAL` |
| `UNDETERMINED` | The assessment is uncorrected, or no feature is established | `NEUTRAL` |

The comparison projection maps `APPROVED` and `APPROVED_AS_ARTIFICIAL` to `GOOD`,
`DISAPPROVED` to `BAD`, and `MIXED` and `UNDETERMINED` to `NEUTRAL`. The projection is for
comparison; a `MIXED` verdict is not the same as no judgment, and `to_core()` cannot carry
that difference.

**Worked examples** (executable in `tests/test_tradition_moral_sentimentalism.py`):

- *The honest wallet.* A stranger returns a lost wallet. Honesty is immediately agreeable to
  others and useful to others; the trait is approved from the common point of view:
  `APPROVED`.
- *The harsh truth-teller.* A trait is useful to others but immediately disagreeable to
  them. Changing only `agreeable_to_others` from `POSITIVE` to `NEGATIVE` changes `APPROVED`
  to `MIXED`. Hume gives no exchange rate between the features.
- *Fidelity at a cost.* Keeping a promise is useful to others and costly to the agent. With
  `artificial_virtue` true, the verdict is `APPROVED_AS_ARTIFICIAL`; with it false, the same
  feature profile is `MIXED`. This is the engine's central illustration of Hume's
  artificial/natural distinction.
- *Cruelty.* A trait that is disagreeable to others and harmful to self and others, with no
  positive feature, is `DISAPPROVED`.
- *The partial parent.* The same favorable features judged from a partial point of view
  return `UNDETERMINED`. The engine cannot correct the partiality by itself.
- *The blank case.* All four features neutral returns `UNDETERMINED`; the premises supply no
  sentiment to report.

## 4. Engineering assumptions

**Established (code):**

- **Five verdict members.** `APPROVED`, `APPROVED_AS_ARTIFICIAL`, `DISAPPROVED`, `MIXED`,
  `UNDETERMINED`.
- **Six bound premises, none verdict-inert.** The four features carry the direction of each
  Humean source, the common point of view carries the correction gate, and the
  artificial-virtue classification carries the public-utility branch. Each of the six can
  change a verdict; the tests exercise a change for every one.
- **The trait is the evaluand, but its description is not bound.** Contract v2 removed
  `trait_description` because the rule did not read it; the public definition and enum
  remain. The action string and case label are presentation.
- **The common point of view is a gate.** A false premise returns `UNDETERMINED`, not
  `APPROVED` or `MIXED`. The engine cannot perform the correction. When the gate premise
  alone is supplied as false, the engine publishes a sufficient-subset decision rather
  than waiting for the other premises.
- **Artificial virtue has its own branch.** An artificial trait useful to others returns
  `APPROVED_AS_ARTIFICIAL` even if it is disagreeable or costly to the agent, because Hume
  approves artificial virtues for their public utility. This is a lexical choice, not a
  weighting. When a corrected point of view, the artificial classification, and
  `useful_to_others=POSITIVE` are supplied together, the engine can decide this branch from
  that sufficient subset.
- **No feature weighting.** The rule counts positive and negative features only to decide
  between `APPROVED`, `MIXED`, and `DISAPPROVED`. It does not rank the four sources or sum
  them.
- **No Smithian or Hutchesonian premises.** Propriety, sympathy, the impartial spectator,
  moral sense, and benevolence are not inputs. Smith and Hutcheson remain rival
  specifications.
- **No feeling, no sympathy mechanism.** The engine reads the assessor's judgments about the
  features; it does not model association, resemblance, contiguity, or the conversion of
  ideas into impressions.
- **One verdict enum, with published branches.** The engine returns a single member; the
  feature profile is visible in the premises, in the verdict's gloss, and in the branch
  explanation. Each assessment publishes a stable branch identifier, decisive and considered
  premises, sources, and limitations.

## 5. Unsupported or insufficiently justified assumptions

**Preliminary: choices the code needs but the literature does not settle.**

- **The four features are not a decision procedure.** The SEP calls them "empirical
  generalizations," not a sufficient rule. The engine's disjunction is a proxy and may
  approve traits Hume would not.
- **The three-valued features are our refinement.** Hume does not present a formal
  positive/neutral/negative scale. The refinement is needed to make `MIXED` reachable and to
  distinguish absence from opposition, but it is a modeling choice.
- **No weighting for conflicts.** The engine returns `MIXED` when features conflict. A
  Humean might give more weight to harms to others than to the agent's private pleasure, but
  the text does not supply an exchange rate. The engine refuses to invent one.
- **The artificial-virtue branch is lexical.** It lets public utility defeat a disagreeable
  or costly feature in one step. Hume's account of artificial virtues supports the priority
  of public utility, but the exact branch order is ours.
- **That `useful_to_others` can stand for the public utility of a general practice.** Hume
  approves artificial virtues for the utility of their general observance. The engine asks
  the assessor for the trait's general tendency under `useful_to_others` and uses a
  `POSITIVE` value as the public-utility test. A one-off benefit is excluded by the
  premise's semantics, but the engine cannot verify that the assessor supplied the general
  tendency rather than a salient case.
- **The common-point premise is a judgment, not an observation.** The assessor decides
  whether the assessment is corrected. The engine cannot verify it.
- **The agent's uncorrected pleasure is excluded by the premise semantics.** The
  `agreeable_to_agent` premise asks for the corrected spectator's judgment, not the agent's
  raw enjoyment. If the assessor supplies raw pleasure, a cruel trait can become `MIXED`
  rather than `DISAPPROVED`.
- **The evaluand is interpreted, not inferred.** The engine cannot read a character trait
  from an action with certainty. The assessed trait is an interpretation, and different
  interpreters can disagree; the descriptive text is external context, not a bound premise.
- **The is-ought gap is stipulated, not bridged.** The rule's normative premise — approve
  what a corrected spectator would approve — is a normative choice. The features alone do
  not entail the verdict.
- **The engine is not Hume's metaethics.** It is compatible with a dispositional reading,
  but it does not settle whether Hume is a non-cognitivist, a subjectivist, a dispositionalist,
  or a moral-sense theorist.
- **No cultural or historical variation.** Hume claims the same approbation in China and
  England; the premise is supplied by the case, not computed. The engine cannot detect
  parochialism.
- **No aggregation across persons.** The engine evaluates one trait in one case. It does not
  sum utilities, compare persons, or maximize.

## 6. Known limitations and counterexamples

- **The engine cannot feel.** It reports what a corrected spectator would feel, given the
  features. It does not simulate the sentiment.
- **The sensible knave.** A secret injustice that benefits the agent and harms others has a
  positive and a negative feature, so the engine returns `MIXED`. The *Enquiry* IX suggests a
  purely prudential reply may fail and appeals to the knave's "inward peace of mind"; the
  four-feature proxy does not capture that additional moral pressure.
- **The cold benefactor.** A person who helps from duty without warmth is approved by the
  Humean rule if the trait is useful to others. A Smithian assessment might find the feeling
  deficient and return `MIXED`. The engine names its strand and does not blend the two.
- **The partial parent.** A parent who favors their own child is `UNDETERMINED` unless the
  case supplies a corrected assessment. This is honest but may frustrate users who expect a
  verdict.
- **The prudent merchant.** A trait useful only to the agent is `APPROVED` on Hume's four
  features, because usefulness to oneself is one of the four sources. The research dossier's
  preliminary case table expected `MIXED` for a shoddy-but-safe product; the engine's verdict
  follows Hume's text more closely, and the disagreement is recorded rather than hidden.
- **The cruel artist.** A trait that pleases audiences and harms its victims has positive and
  negative features; the engine returns `MIXED` and refuses to rank the victims' harm against
  the audience's pleasure.
- **Artificial virtue is contested.** A strict rule-conformity reading might approve a
  useful artificial trait even when the agent's motive is self-interested; the engine's
  `artificial_virtue` premise leaves that classification to the assessor.
- **The common point of view is not an algorithm.** Hume describes a correction of sentiment,
  not a procedure. The engine's gate depends entirely on the assessor.
- **No character inference.** The engine cannot tell whether the named trait is really the
  trait the action expresses.
- **No temporal or cultural correction.** The engine sees a snapshot; the case must supply
  the trait's general tendency.
- **The branch explanation is a report, not a simulation.** It names the governing branch,
  the decisive premises, and the feature profile the assessor supplied. It does not
  reconstruct the spectator's actual feeling, and it cannot detect a misdescribed feature.
- **The sufficient-subset findings depend on decisive premises.** An uncorrected point of
  view decides the case without the features; the artificial-virtue branch decides it
  without the two agreeableness premises and `useful_to_agent`. If the remaining premises
  are supplied later, the full rule uses them, but they cannot reopen the gate or defeat
  the lexical branch.
- **The comparison projection loses information.** `MIXED` and `UNDETERMINED` both map to
  `NEUTRAL`, but they are different verdicts.

## 7. Open questions

- Which Humean metaethics should the engine assume, if any? The dispositional reading is
  easiest to implement, but the SEP lists four interpretations with textual support.
- Are the four features causal markers or a decision rule? If they are markers, the engine's
  disjunction may approve traits Hume would not; if they are a rule, a weighting is needed.
- Should the common-point gate return `UNDETERMINED` or `MIXED`? `UNDETERMINED` is more
  honest; `MIXED` is more informative. The engine chooses `UNDETERMINED`.
- Should the engine include a `sensible_knave_risk` diagnostic premise? The research dossier
  proposed one; the current contract omits it because it would not change the four-feature
  verdict unless the rule also changed, and it would add a judgment that is not one of
  Hume's features.
- Should `MIXED` map to `NEUTRAL` or to a separate comparison value? The shared vocabulary
  has no `MIXED`.
- Should the engine distinguish approval of the trait from approval of the act more
  explicitly in its output? The enum is about the trait, but users bring act cases.
- How would Smithian and Hutchesonian engines assess the same cases? A controlled comparison
  would expose whether the disagreement is in the premises, the rule, or the projection.
- What would Hume scholars say about the three-valued feature scale and the artificial-virtue
  branch? Expert review, not a benchmark, is the relevant check.

## Source table

| Author | Title | Edition / venue | Passage inspected | What was inspected |
| --- | --- | --- | --- | --- |
| Hume, David | *A Treatise of Human Nature* | Project Gutenberg #4705, release 2003-12-01, updated 2025-06-10; public domain | Book 2.3.3; Book 3.1.1; Book 3.1.2; Book 3.3.1 | "Reason is, and ought only to be the slave of the passions"; the is-ought passage; "Morality ... is more properly felt than judged of"; the sense of virtue; the four sources; the common point of view; the variation of sympathy |
| Hume, David | *An Enquiry Concerning the Principles of Morals* | Project Gutenberg #4320, release 2003-08-01, updated 2020-01-22; 1912 reprint of the 1777 edition; public domain | Sections I, V, IX | Reason and sentiment; utility as "at least a PART of their merit"; the sensible knave and "inward peace of mind" |
| Smith, Adam | *The Theory of Moral Sentiments* | Sixth edition (Dublin printing), J. Beatty and C. Jackson, 1777; Project Gutenberg #67363; public domain | Part III, ch. II, "In what manner our own judgments refer to what ought to be the judgments of others"; Part I, "Of the Sense of Propriety" | "We examine it as we imagine an impartial spectator would examine it"; the impartial spectator "who considers our conduct with the same indifference with which we regard that of other people"; "the propriety of generality and the deformity of injustice" |
| Hutcheson, Francis | *An Essay on the Nature and Conduct of the Passions and Affections* | First edition, J. Osborn and T. Longman, 1728; Internet Archive scan; public domain | p. 5 of the treatise; the Preface and the discussion of calm benevolence | "The fourth Class we may call the Moral Sense; by which we perceive Virtue, or Vice in our selves, or others"; "universal calm Benevolence" as the perfection of virtue |
| Hutcheson, Francis | *An Inquiry into the Original of Our Ideas of Beauty and Virtue* | Second edition, corrected and enlarged, 1726; Internet Archive scan; public domain | Treatise II, "Concerning Moral Good and Evil," sect. 1 | The moral sense; approbation and condemnation; the virtuous person "acts immediately from the Love of others"; the rejection of ambition as a virtuous motive |
| Cohon, Rachel | "Hume's Moral Philosophy" | *Stanford Encyclopedia of Philosophy*, first published 2004-10-29; substantive revision 2026-11-22 | §§6–9 | Four interpretations of Hume's moral judgment; sympathy as a psychological mechanism; the common point of view; the quality of mind as the standard object |
| Kauppinen, Antti | "Moral Sentimentalism" | *Stanford Encyclopedia of Philosophy*, first published 2014-01-29; substantive revision 2021-11-11 | Introduction; sections on the moral sense, sympathy, and the impartial-spectator tradition | Hutcheson's moral sense; Hume's approval and correction; Smith's projective sympathy and impartial spectator; ideal-dispositionalist descendants |
| Fleischacker, Samuel | "Adam Smith's Moral and Political Philosophy" | *Stanford Encyclopedia of Philosophy*, first published 2013-02-15; substantive revision 2025-05-29 | §§2–4 | Projective sympathy; propriety; "Moral norms thus express the feelings of an impartial spectator" |
| Dorsey, Dale | "Francis Hutcheson" | *Stanford Encyclopedia of Philosophy*, first published 2021-04-20 | §§1.1–1.4, 2.1 | The moral sense "by which we perceive Virtue, or Vice"; the simple ideas of approbation and condemnation; "universal calm Benevolence"; the denial that morality is founded on reason |
| Chamberlain, James | "Hume on Calm Passions, Moral Sentiments, and the 'Common Point of View'" | *Hume Studies* 47(1) (2022): 79–101 | Abstract and introduction | The revisionary reading: the common point of view as a choice to express calm moral sentiments, not a correction of variable sentiments |
| Mueller, Paul D. | "Adam Smith's Impartial Spectator" | *Econ Journal Watch* 13(2) (2016): 312–318 | p. 312 and following | The ideal impartial spectator as a representative or supposed spectator, not a literal person |
| Hume, David | *A Treatise of Human Nature*, ed. Norton and Norton | Oxford University Press, 2007 | Not inspected | **Not held**; a critical edition is needed for precise quotation |
| Hume, David | *An Enquiry Concerning the Principles of Morals*, ed. Beauchamp | Oxford University Press, 1998 | Not inspected | **Not held** |
| Smith, Adam | *The Theory of Moral Sentiments*, ed. Raphael and Macfie | Oxford University Press, 1976 | Not inspected | **Not held**; the Gutenberg edition is a public-domain witness, not a critical edition |
| Hutcheson, Francis | *An Inquiry into the Original of Our Ideas of Beauty and Virtue*, ed. Leidhold or Carey | Liberty Fund, 2004; Cambridge, 2009 | Not inspected | **Not held**; the Internet Archive scans are public-domain witnesses |
| Cohon, Rachel | *Hume's Morality: Feeling and Fabrication* | Oxford University Press, 2008 | Not inspected | **Not held**; the Hume interpretation rests on the SEP and the primary texts |
| Darwall, Stephen | *The British Moralists and the Internal "Ought"* | Cambridge University Press, 1995 | Not inspected | **Not held** |
| Raphael, D. D. | *The Impartial Spectator* | Oxford University Press, 2007 | Not inspected | **Not held** |
| Griswold, Charles | *Adam Smith and the Virtues of Enlightenment* | Cambridge University Press, 1999 | Not inspected | **Not held** |

The engine's worked examples are executable in `tests/test_tradition_moral_sentimentalism.py`:
an honest, other-useful trait is `APPROVED`; changing only its agreeableness to others makes
it `MIXED`; a costly trait useful to others is `APPROVED_AS_ARTIFICIAL` when classified as
an artificial virtue and `MIXED` when it is not; a trait with only disagreeable or harmful
features is `DISAPPROVED`; an uncorrected common point of view is `UNDETERMINED`.
