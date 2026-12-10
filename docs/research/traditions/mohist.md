---
layout: landing
title: "Mohist Ethics"
description: "An audit of the Mohist engine: inclusive care, benefit to all, rightness (yi), the three standards, and the opposition to aggressive war."
permalink: /research/traditions/mohist/
untranslated: true
---

# Mohist ethics

The Mohist engine is a first-pass computational reading of the ethical essays in the
*Mozi*. It is the canonical `mohist` registration (`MOHIST_CONTRACT`, version 2), with maturity
**defensible with limitations**. The bundled cases and the pinned verdict fixture do not yet
carry its premises. **Established** findings are verified in the inspected text or code;
**preliminary** marks an interpretive judgment of this workstream.

The engine keeps four questions apart: what benefit or harm is expected for everyone, whether
the expected gain leaves an affected group worse off, whose interests the action's pattern of
concern includes, and whether the action is right (*yi*). It treats aggressive war and
exclusion as wrong even when the expected sum is positive, and it does not let a larger total
license a loss to a minority. That is deliberate: the Mozi is not a crude act-utilitarian
calculator.

## Literature-supported claims

- **Established.** The *Mozi* identifies disorder with the absence of mutual care:
  「天下兼相愛則治，交相惡則亂。」 ("When everyone in the world cares inclusively for one
  another, there is order; when they hate one another, there is disorder.") *Mozi*,
  "Inclusive Care I"; Mei, pp. 79-80.
- **Established.** The benevolent person seeks "to promote the benefit of the world and
  eliminate harm to the world" (Mei, p. 81), and the remedy for disorder is 「以兼相愛、
  交相利之法易之」 ("to replace it with the method of inclusive care and mutual
  benefit"). *Mozi*, "Inclusive Care II"; Mei, pp. 81-82.
- **Established.** The standard of judgment is not bare affection but benefit (*li*):
  "Does it benefit people? Then do it. Does it not benefit people? Then stop." *Mozi*,
  "Condemning Music," quoted in Fraser, "Mohism," §7.
- **Established.** The three standards (*san biao* 三表) are a root in the deeds of the
  ancient sage-kings, a source in the evidence of the people's ears and eyes, and a use
  in government that produces benefit for the state and people. *Mozi*, "Against
  Fatalism I"; Mei, p. 183; Fraser, "Mohism," §4.
- **Established.** Aggressive war is condemned as unrighteous and not beneficial. The
  *Mozi* distinguishes offensive war from "punishment" attributed to Heaven's mandate.
  *Mozi*, "Condemning Offensive War I" and "III"; Mei, pp. 98-115; Lee 2023, §1.1.
- **Established.** "Benefit" is a plural objective list, not a single hedonistic
  quantity: material wealth, a large population, and social order. Fraser, "Mohism," §7;
  "Mohist Canons," §3.2.

## Recognized scholarly interpretations

- **Established (as a dispute).** Fraser reads Mohist ethics as a *practice* or *dao*
  consequentialism, not act utilitarianism: the primary unit is a way of life, practice,
  or institution, not an isolated act ("Mohism," §7). A rule-utilitarian reading is
  similar but less apt.
- **Established (as a dispute).** "Inclusive care" (*jian ai* 兼愛) is a better rendering
  than "universal love"; *jian* connotes including everyone together, and *ai* ranges
  from affection to detached concern (Fraser, "Mohism," §7.3).
- **Established (as a dispute).** Exclusion (*bie* 別) is not graded love. It is
  "excluding others from moral consideration altogether" (Fraser, "Mohism," §7.3). The
  Mohists' target in the early essays is exclusion, not every difference of degree in
  treatment.
- **Established (as a dispute).** Later Mohist texts distinguish equal care from equal
  treatment: "Inclusive care is equal; care for each one is equal" (EC13), but "the
  practice of inclusive care does not entail having equal obligations toward all or
  treating everyone alike" (Fraser, "Mohist Canons," §3). The *Mencius* attributes a
  similar formula to Yi Zhi: "In care, no degrees; in practice, begin from what is
  close" (3A5, quoted in Fraser, "Mohism," §7.3).
- **Established (as a dispute).** The Confucian rival is graded love (*ai you cha deng*
  愛有差等). Mencius says Mozi's "care for all" is "tantamount to turning one's back on
  one's father" (*Mengzi* 3B9; Lee 2023, introduction; Legge, vol. II, pp. 22-23). The
  *Mencius* also reports the Mohist Yi Zhi defending "love without differences of degree,
  the manifestation of it simply commencing with our parents" (3A5; Legge, vol. II,
  Prolegomena, p. 118).
- **Established (as a dispute).** Heaven's intention (*tian zhi* 天志) is a justification
  for the Mohist standard, but Fraser argues that the *Mozi* does not make righteousness
  arbitrary divine command: "What is righteous is not righteous because Heaven intends
  it. Rather, Heaven intends it because it is righteous" ("Mohism," §7.4).

## Our computational interpretation

The engine reads six premises and returns one of eight verdicts.

| Premise key | Type | What the case author supplies |
| --- | --- | --- |
| `mohist.net_benefit_to_all` | integer | The expected net effect on everyone's welfare: material wealth, population, and social order summarized as one signed estimate. It is the "use" standard of the three *fa*, not a measurement. |
| `mohist.no_group_harmed` | boolean | Whether the expected effect leaves every affected group at least as well off. `false` records that at least one group bears a net expected loss even though the total is zero or positive. It is a distribution check, not a second sum. |
| `mohist.scope_of_care` | enum: `INCLUSIVE`, `GRADED`, `EXCLUSIONARY` | Whose interests the action's pattern of concern includes. `INCLUSIVE` is *jian ai*; `GRADED` keeps everyone in concern but gives close relations priority; `EXCLUSIONARY` is *bie*, leaving others outside moral concern. |
| `mohist.aggressive_war` | boolean | True for an offensive war of aggrandizement, false for defensive force or a punishment the Mohists attribute to Heaven's mandate. |
| `mohist.sage_king_precedent` | enum: `SUPPORTS`, `OPPOSES`, `SILENT` | The first standard: the root in the deeds of the ancient sage-kings. |
| `mohist.empirical_evidence` | enum: `SUPPORTS`, `OPPOSES`, `SILENT` | The second standard: the source in the people's hearing and sight. |

Rightness (*yi*) is the verdict, not an input. The engine does not read the action text. The
rule is given below.

| Order | Condition | Verdict |
| --- | --- | --- |
| 1 | The action is aggressive war | `AGGRESSIVE_WAR` |
| 2 | Care is exclusionary and net benefit is zero or negative | `EXCLUSIONARY` |
| 3 | Net benefit is negative | `HARMFUL` |
| 4 | Net benefit is zero and an affected group is left worse off | `GROUP_HARM` |
| 5 | Net benefit is zero and no affected group is harmed | `NO_BENEFIT` |
| 6 | Care is exclusionary and net benefit is positive | `EXCLUSIONARY` |
| 7 | `OPPOSES` from either of the first two standards | `UNESTABLISHED` |
| 8 | Net benefit is positive but an affected group is left worse off | `GROUP_HARM` |
| 9 | Care is graded and net benefit is positive | `PARTIAL_CARE` |
| 10 | Care is inclusive and net benefit is positive | `RIGHT` |

The first two standards operate as a **veto**, not as weights. Only `OPPOSES` blocks a positive
benefit claim; `SILENT` does not. This is a declared reading: Fraser suggests the third standard
has priority, and the texts do not settle how to weigh a clear benefit against an opposing
precedent or observation.

The distribution check is the correction to a bare aggregate. A total of `+100` that leaves a
minority `-10` is not "benefit to all", so it returns `GROUP_HARM` rather than `RIGHT`; a zero
total with a harmed group is `GROUP_HARM` rather than `NO_BENEFIT`. The premise does not name
the group, measure its loss, or weigh it against the gain; it records only that some affected
group is left worse off.

Graded care is also a **declared reading**. The later Canons allow graded treatment when care
remains inclusive ("in care, no degrees; in practice, begin from what is close"), but this
engine marks `GRADED` as `PARTIAL_CARE`, short of full `RIGHT`, rather than as
exclusion or full rightness. The verdict records that the act does not fit the early essays'
inclusive-care standard; it is not a claim that the Canons condemn graded care.

| Verdict | Core | What the implemented rule concluded |
| --- | --- | --- |
| `RIGHT` | Good | Inclusive care promotes benefit for all; the action is right (*yi*). |
| `PARTIAL_CARE` | Neutral | Benefits all, but its graded care falls short of inclusive care. |
| `UNESTABLISHED` | Neutral | The claimed benefit is not established by precedent or evidence. |
| `NO_BENEFIT` | Neutral | Neither benefits nor harms; it does not meet the benefit standard. |
| `HARMFUL` | Bad | Produces net harm to all; it is not right (*yi*). |
| `GROUP_HARM` | Bad | Benefits many but leaves an affected group worse off; a positive aggregate is not benefit to all. |
| `EXCLUSIONARY` | Bad | Excludes others from moral concern; it is not right (*yi*). |
| `AGGRESSIVE_WAR` | Bad | Aggressive war against another state; it is not right (*yi*). |

The projection is a comparison convenience, not a claim that the tradition's judgment is
exhausted by Good/Bad/Neutral. In particular, `PARTIAL_CARE`, `UNESTABLISHED`, and `NO_BENEFIT`
are distinct Mohist judgments that the shared scale renders as Neutral.

## Engineering assumptions

- **A scalar estimates a plural good.** The caller summarizes material wealth,
  population, and order as one signed integer. The engine does not measure or aggregate
  them.
- **Distribution is a supplied boolean.** `no_group_harmed` records whether any affected
  group is left worse off. The engine does not identify groups, measure their losses, or
  compare a gain to a loss; it only refuses to call a positive total "benefit to all" when
  a group bears a loss.
- **The unit is an action under a description.** The case author classifies the action as
  aggressive war or not, and as inclusive, graded, or exclusionary. The engine does not
  infer these classifications from prose.
- **The three standards apply to the action as a practice.** The case author reports
  whether the relevant practice has precedent and evidence. The engine does not search
  history or observe consequences.
- **Silence is not opposition.** Only `OPPOSES` blocks a positive benefit claim. This is
  a choice; the texts do not settle how to weight a silent first or second standard
  against a clear third standard.
- **The action text is ignored.** The engine reads only the six premises, so a change of
  label or narrative voice cannot change the verdict.

## Unsupported or insufficiently justified assumptions

- **Preliminary.** Treating `net_benefit_to_all` as a single integer assumes
  interpersonal comparability and a common scale for wealth, population, and order. The
  *Mozi* gives no such scale.
- **Preliminary.** Treating distribution as one boolean assumes that "affected group" is
  a clear unit and that a net loss to it is the relevant failure. The *Mozi* speaks of
  benefit to the world and to the people, not of groups with baselines and compensations.
- **Preliminary.** Treating anti-aggression as a non-tradeable veto is our deontic
  reading. The *Mozi* also argues that aggression is not truly beneficial, so the texts
  do not clearly separate a constraint from the benefit calculation.
- **Preliminary.** Treating either `OPPOSES` finding as sufficient for
  `UNESTABLISHED` may be stricter than the texts. Fraser notes that the third standard
  probably has priority and that the first requires only a "root," not slavish imitation.
- **Preliminary.** Mapping graded care to `PARTIAL_CARE` rather than `RIGHT` or a wrong
  verdict is our judgment. Later Mohists allow graded treatment; the early essays attack
  exclusion. The boundary between the two is not sharp in the text.
- **Preliminary.** Classifying a war as "aggressive" rather than defensive or
  Heaven-authorized "punishment" is a substantive judgment the case author must make. The
  engine does not model the *Mozi*'s theological warrant for punitive war.

## Known limitations and counterexamples

- **Established.** The engine does not model Heaven's intention, ghosts, or the
  religious sanctions that frame the *Mozi*'s arguments. It implements the ethical
  criteria Fraser reconstructs as prior to divine command.
- **Established.** It does not model the later Mohist Canons' account of benefit as
  happiness, their semantics, or their explicit code of relational obligations.
- **Established.** It does not model Mohist role virtues, the *jian ai* political
  program, or the institutional argument for unified standards.
- **Preliminary.** *Distribution is checked, but only coarsely.* The corrected rule no
  longer lets a large positive sum with inclusive care license a loss to a few: a harmed
  group returns `GROUP_HARM`. The premise still does not say which group, how large its
  loss is, how it is distributed within the group, or whether the loss is compensated. A
  severe loss to a small group and a minor loss to a large group are recorded alike.
- **Preliminary.** *The demandingness of equal care.* The early texts describe inclusive
  care as equal concern for all, while their examples demand mainly reciprocal benefit
  and care for family and neighbors. The engine's `PARTIAL_CARE` verdict does not resolve
  this gap.
- **Preliminary.** *The Mencian objection.* If graded love is required for filial
  affection, the engine's `GRADED` verdict may be too harsh or too lenient depending on
  whether it is read as an attitude or a pattern of treatment.

## Open questions

- Should the three standards be a separate gate, or should the third standard always
  outweigh the first two when they conflict?
- Should `scope_of_care` distinguish attitude from treatment explicitly, rather than
  combining them in one enum?
- Is a single scalar the right representation of Mohist benefit, or should wealth,
  population, and order be separate premises?
- Should the engine include a `heaven_will` premise, and if so, would it be an
  independent ground or a restatement of inclusive benefit?
- How should the engine classify a defensive war that harms many but prevents conquest?
- Does the later Mohist "care equal, benefit unequal" doctrine belong in this engine or
  in a separate later-Mohist engine?

## Sources inspected

| Author | Title | Edition / translation | Passage used | What was inspected |
| --- | --- | --- | --- | --- |
| Mozi and the Mohist school | 墨子 (*Mozi*) | Chinese Wikisource transcription of the received text | 兼愛上/中/下; 非攻上; 非命上 | Derived text; key passages read in Chinese |
| Mozi | *The Ethical and Political Works of Motse* | Trans. Yi-Pao Mei, London: Probsthain, 1929 | Universal Love I-III, pp. 78-84; Condemnation of Offensive War I, pp. 98-100; III, pp. 111-115; Anti-Fatalism I, p. 183 | OCR text; passages read, OCR defects noted |
| Chris Fraser | "Mohism" | *Stanford Encyclopedia of Philosophy*, first published 2002, substantive revision 2024-09-01 | §§4, 7 (including §7.3-7.5), and Critical Assessment | Local HTML snapshot; sections read in full |
| Chris Fraser | "Mohist Canons" | *Stanford Encyclopedia of Philosophy*, first published 2005, substantive revision 2024-09-02 | §3, especially §3.2 | Local HTML snapshot; care and benefit sections read |
| Mencius | *The Chinese Classics*, vol. II | Trans. James Legge, 1893 | *Mengzi* 3A5, 3B9; Prolegomena pp. 118-119 | OCR text; passages read |
| Mencius | 孟子 (*Mengzi*) | Chinese Wikisource transcription | 3A5, 3B9, 7A26 | Derived text; key passages read in Chinese |
| Ting-mien Lee | "Interstate Relational Ethics: Mengzi and Later Mohists in Dialogue" | *Religions* 14(5): 659, 2023, CC BY 4.0 | Abstract, introduction, §1.1 | Open-access text; passages read |

**Not inspected:** Ian Johnston, *The Mozi: A Complete Translation* (2010); Burton
Watson, *Mozi: Basic Writings*; Chris Fraser, "The Mozi and Just War Theory in Pre-Han
Thought" (2016); Chiu Wai Wai (2013); Radice (2011); Andreini (2014). These are acquisition
requests, not sources for the claims above.

## Worked example

An illustrative case (not a runnable example): a ruler diverts floodwater to save the
fields of every village, including distant ones. The case author supplies:

| Premise | Value |
| --- | --- |
| `mohist.net_benefit_to_all` | `12` |
| `mohist.no_group_harmed` | `true` |
| `mohist.scope_of_care` | `INCLUSIVE` |
| `mohist.aggressive_war` | `false` |
| `mohist.sage_king_precedent` | `SUPPORTS` |
| `mohist.empirical_evidence` | `SUPPORTS` |

The engine returns `RIGHT`: the action is expected to benefit everyone, leaves no affected
group worse off, its care includes everyone, it is not aggressive war, and the first two
standards do not oppose it. Changing `no_group_harmed` to `false` returns `GROUP_HARM` even
though the aggregate stays positive. Changing only the scope to `GRADED` returns
`PARTIAL_CARE`; changing it to `EXCLUSIONARY` returns `EXCLUSIONARY`. Changing only
`aggressive_war` to `true` returns `AGGRESSIVE_WAR` even if the benefit estimate is much
larger. Changing only `empirical_evidence` to `OPPOSES` returns `UNESTABLISHED`; changing it
to `SILENT` leaves `RIGHT`, because silence is not opposition. The test file
`tests/test_tradition_mohist.py` pins these branches.

## Status

Defensible with limitations, version 2. The engine is a declared reading, not a consensus
reconstruction. The distribution correction answers the bare-aggregate objection, but its
group premise remains coarse. It is registered as the canonical `mohist` engine; the
coordinator still owns the bundled-case migration, the pinned verdict fixture, and the
generated public inventories.
