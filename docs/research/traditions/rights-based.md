---
layout: landing
title: "Rights (Hohfeldian)"
description: "An audit of the Rights engine: Hohfeldian claim, liberty, power, and immunity, directed duties, conflicts, and the distinction between a justified infringement and a violation."
permalink: /research/traditions/rights-based/
untranslated: true
---

# Rights (Hohfeldian)

The Rights engine returns `RIGHTS_RESPECTED`, `RIGHTS_INFRINGED_JUSTIFIED`,
`RIGHTS_VIOLATED`, `RIGHTS_CONFLICT`, `RIGHTS_PRIORITIZED`, `NOT_APPLICABLE`, or
`UNDETERMINED`. It implements a Hohfeldian claim-right respect analysis with an
explicit conflict-and-justification layer. The engine assesses an asserted right;
it does not decide which rights exist. Hohfeld's analysis is legal, and applying
it to moral rights is an extension. **Defensible with limitations.**

## 1. Literature-supported claims

Hohfeld distinguishes eight jural positions in four correlative pairs: claim and
duty, privilege (liberty) and no-right, power and liability, immunity and
disability. A claim-right is directed: "If X has a right against Y that he shall
stay off the former's land, the correlative (and equivalent) is that Y is under a
duty toward X to stay off the place" (Hohfeld 1913, p. 32). A liberty is the
absence of a duty and correlates with a no-right: "the correlative of X's
privilege of entering himself is manifestly Y's 'no-right' that X shall not
enter" (p. 33). **Established** (text).

A liberty does not entail a claim-right against interference: "Liberties do not
entail claim-rights. In particular, a liberty to phi does not entail duties on
others not to interfere with the liberty-holder's phi-ing" (Duarte d'Almeida
2016, p. 15). A power is "the ability to alter (through volitional action) the
normative landscape"; an immunity protects the holder against another's power,
and its correlative is disability (SEP Legal Rights, sections 3.1.3-3.1.4;
Wenar 2005). **Established** (text).

Rights are often molecular: "what we call 'a right' is best understood as a
cluster of several different positions (a cluster that may or may not include
claim-rights)" (Duarte d'Almeida 2016, p. 15). The stock example is ownership,
which includes claim-rights, liberties, powers, and immunities (SEP Legal Rights,
section 3.1.5; Wenar 2005). **Established** (text).

Not every duty is a claim-right. Undirected duties, such as criminal-law duties
owed to the public, do not correlate with a claim-right and are outside Hohfeld's
scheme (Duarte d'Almeida 2016, pp. 15-16). The engine reports an undirected
"claim" as `NOT_APPLICABLE` rather than treating the duty as a claim-right.
**Established** (text).

Rights can conflict. Conflicts may be dissolved by specifying the scope of the
rights or resolved by a hierarchy or by balancing their normative weight (SEP
Legal Rights, section 8.5; SEP Rights, section 5.2). Human rights are
high-priority but not absolute; the right to life generally outweighs the right
to privacy when they conflict (SEP Human Rights, section 1). **Established**
(text).

Infringement is not violation: "X's right that Y phi is infringed on if Y fails
to phi; yet an infringement is not necessarily also a violation. X's right is
violated if and only if it is infringed wrongfully" (SEP Legal Rights, section
8.6, citing Thomson). A right overridden by competing reasons is infringed but
not violated. **Established** (text).

Hohfeld's framework is analytical, not a normative theory of which rights exist:
Hohfeld "disambiguated 'right,' but did not provide complete accounts of any of
the disambiguated notions" (Duarte d'Almeida 2016, p. 24). The engine therefore
takes the asserted right as input and assesses its structure. **Established**
(text and secondary interpretation).

## 2. Recognized scholarly interpretations

**Interest theory.** A right protects an interest of the right-holder (Raz;
MacCormick). This is a substantive justification theory, not a structural
analysis. It would require the engine to weigh interests. It is not the engine's
core. **Preliminary** (the primary texts are not held; see the source gap).

**Will theory.** A right gives the holder control over the duty-bearer's
performance; the holder can waive or enforce it. This captures powers and
immunities well but struggles with inalienable rights and the rights of children
or animals. The engine's power and immunity incidents represent part of it.
**Preliminary.**

**Status theory.** Rights are grounded in the status or dignity of persons.
This is compatible with the Hohfeldian structure but does not supply it.
**Preliminary.**

**Discourse-theoretic justification.** Forst grounds basic rights in a right to
justification and the criteria of reciprocity and generality: "Basic rights are
reciprocally and generally valid—i.e., mutually justifiable—claims on others"
(Forst 2016, p. 7). He calls the right to justification "the right of all rights"
(p. 13). This is a justification layer, not a first-order incident. **Preliminary.**

**Agency-based justification.** Griffin grounds human rights in normative agency:
autonomy, liberty, and minimum provision (Cruft 2014, pp. 1-3, reporting Griffin
2008). Griffin treats normative agency as a threshold concept. Cruft argues that
Griffin's account is too narrow and that some just punishments should not be
described as justified human-rights violations (Cruft 2014, pp. 2-4).
**Preliminary** (Griffin's book is not held; the account is read through Cruft and
the SEP).

**Political conception.** Raz argues that human rights are not the pre-political
moral rights of a traditionalist account but a political conception that limits
sovereignty and justifies international action. He criticizes the traditionalist
approach for reflecting "a misguided understanding of the role of rights in
morality, and in the justification of political and legal institutions" (Raz
2007, p. 322). The engine does not adopt this or any other substantive
justification. **Preliminary.**

**Republican alternative.** Pettit grounds a right to basic income in
non-domination rather than in a Hohfeldian claim (Pettit 2007, pp. 1-4). This is a
rival justification and a rival conception of freedom. **Preliminary.**

## 3. Our computational interpretation

The engine reads thirteen premises for one asserted incident. It does not read
the action text, a case label, or a pre-labelled verdict.

| Premise | Type | Role |
| --- | --- | --- |
| `rights.right_asserted` | boolean | Whether a Hohfeldian incident is asserted. False yields `NOT_APPLICABLE`. |
| `rights.incident_type` | enum `HohfeldIncident` | `CLAIM`, `LIBERTY`, `POWER`, or `IMMUNITY`. The structural branch. |
| `rights.directed` | boolean | For a claim: whether the correlative duty is owed to the right-holder. |
| `rights.duty_fulfilled` | boolean | For a claim: whether the correlative duty is fulfilled. |
| `rights.infringed` | boolean | For a claim: whether the duty is not fulfilled or the right is otherwise interfered with. |
| `rights.justification` | enum `JustificationType` | `NONE`, `COMPETING_RIGHT`, `NECESSITY`, `CONSENT`, `LEGAL_AUTHORIZATION`, or `SPECIFICATION`. Legal authorization alone does not defeat a moral claim-right. |
| `rights.conflict` | boolean | Whether another claim-right conflicts with the asserted right. |
| `rights.priority_rule` | enum `PriorityRule` | `NONE`, `HIERARCHY`, `SPECIFICATION`, or `BALANCING`. A priority rule selects a prevailing right; it does not erase an infringement. |
| `rights.asserted_right_prevails` | boolean | Whether the supplied priority rule resolves the conflict in favor of the asserted right. If the right is still infringed, the verdict is `RIGHTS_PRIORITIZED`. |
| `rights.liberty_interfered` | boolean | For a liberty: whether the action interferes with it. |
| `rights.claim_right_against_interference` | boolean | For a liberty: whether a separate claim-right against the interference is asserted. |
| `rights.power_removed` | boolean | For a power: whether the action removes or nullifies it. |
| `rights.immunity_breached` | boolean | For an immunity: whether another party alters the holder's position despite it. |

The verdicts are a tradition-specific vocabulary, projected onto the shared
comparison scale for cross-tradition display only.

| Verdict | Core | What the implemented rule concluded |
| --- | --- | --- |
| `RIGHTS_RESPECTED` | GOOD | The claim-right is fulfilled or the incident is not improperly affected. A bare liberty is not a claim-right against interference. |
| `RIGHTS_INFRINGED_JUSTIFIED` | NEUTRAL | The right is infringed or overridden, but a supplied justification, or a priority rule that overrides the asserted right, defeats the violation. The right remains a pro tanto reason. |
| `RIGHTS_VIOLATED` | BAD | The claim-right, power, or immunity is infringed without a sufficient supplied justification or priority rule. |
| `RIGHTS_CONFLICT` | NEUTRAL | Claim-rights conflict and no priority rule is supplied. The engine reports the conflict rather than balancing silently. |
| `RIGHTS_PRIORITIZED` | NEUTRAL | A priority rule selects the asserted right as prevailing, but the asserted right is still infringed. Priority does not erase the infringement. |
| `NOT_APPLICABLE` | NEUTRAL | No claim-right is asserted; the duty is undirected; or the asserted incident is a bare liberty. |
| `UNDETERMINED` | NEUTRAL | The premise set is structurally inconsistent or incomplete. |

The rule is a sequence, not a score:

1. If no right is asserted, return `NOT_APPLICABLE`.
2. If the incident is a claim and the duty is undirected, return `NOT_APPLICABLE`.
3. If a priority rule or a competing-right justification is supplied without a recorded conflict, return `UNDETERMINED`.
4. For a claim: if `duty_fulfilled` and `infringed` disagree, return `UNDETERMINED`. This check runs **before** the conflict and priority layer: an inconsistent claim cannot be rescued by a priority rule.
5. For a liberty: if it is not interfered with, or if no separate claim-right against interference is asserted, return `RIGHTS_RESPECTED`.
6. If a conflict is recorded and no priority rule is supplied, return `RIGHTS_CONFLICT`.
7. If a conflict is recorded and a priority rule is supplied:
   - if the asserted incident is unaffected, return `RIGHTS_RESPECTED`;
   - if the asserted right is still affected and the rule selects it, return `RIGHTS_PRIORITIZED`;
   - if the rule overrides it, return `RIGHTS_INFRINGED_JUSTIFIED`.
8. If the incident is not affected, return `RIGHTS_RESPECTED`.
9. If the incident is affected, return `RIGHTS_INFRINGED_JUSTIFIED` for necessity, consent, or specification; for legal authorization, return `RIGHTS_INFRINGED_JUSTIFIED` only for a power or immunity, and `RIGHTS_VIOLATED` for a claim-right or protected liberty. Otherwise return `RIGHTS_VIOLATED`.

### Worked example: claim-right versus liberty

A landowner has a claim-right that others not enter her land. A neighbor enters
without permission. In the paired case, the same landowner walks across a public
park that the city closes for repairs.

| Premise | Neighbor enters land | City closes park |
| --- | --- | --- |
| `incident_type` | `CLAIM` | `LIBERTY` |
| `directed` | true | true |
| `duty_fulfilled` | false | true |
| `infringed` | true | false |
| `justification` | `NONE` | `NONE` |
| `liberty_interfered` | false | true |
| `claim_right_against_interference` | false | false |
| **Verdict** | **`RIGHTS_VIOLATED`** | **`RIGHTS_RESPECTED`** |

The city's closure interferes with a liberty, but a liberty is not a claim-right
against interference. If the case also asserts a separate claim-right against
the interference, the engine assesses that claim-right and may return
`RIGHTS_VIOLATED`. The pair is the clearest test that the engine does not
conflate the incidents.

### Worked example: conflict and justified infringement

A patient refuses a life-saving blood transfusion. The clinician believes there
is a duty to preserve life. The patient's claim-right to bodily integrity
conflicts with a claim-right to life.

| Premise | No priority rule | Priority rule, asserted right overridden | Priority rule, asserted right prevails |
| --- | --- | --- | --- |
| `incident_type` | `CLAIM` | `CLAIM` | `CLAIM` |
| `duty_fulfilled` | false | false | false |
| `infringed` | true | true | true |
| `justification` | `COMPETING_RIGHT` | `COMPETING_RIGHT` | `COMPETING_RIGHT` |
| `conflict` | true | true | true |
| `priority_rule` | `NONE` | `HIERARCHY` | `HIERARCHY` |
| `asserted_right_prevails` | false | false | true |
| **Verdict** | **`RIGHTS_CONFLICT`** | **`RIGHTS_INFRINGED_JUSTIFIED`** | **`RIGHTS_PRIORITIZED`** |

Without a priority rule, the engine reports the conflict. With a supplied rule,
it applies the case author's resolution; it does not decide which right should
prevail. When the asserted right prevails but the duty remains unfulfilled, the
verdict is `RIGHTS_PRIORITIZED`, not `RIGHTS_RESPECTED`: the priority rule
records which right should prevail, but it cannot make the infringement
disappear. The `RIGHTS_INFRINGED_JUSTIFIED` and `RIGHTS_PRIORITIZED` verdicts
both record that the asserted right remains a pro tanto reason.

## 4. Engineering assumptions

- **One incident per evaluation.** The engine assesses a single Hohfeldian
  incident. A molecular right such as property requires several evaluations, one
  per incident, or a liberty evaluation with the protecting claim-right made
  explicit.
- **The asserted right is an input.** The engine does not decide which rights
  exist. A case can assert a morally dubious right, and the engine will assess
  whether the action respects it.
- **The `RightType` enum is provisional.** It is a case vocabulary, not a
  canonical human-rights list. The engine does not treat the name as a moral
  justification.
- **Directedness is a boolean.** It records that the duty is owed to the holder,
  not who the parties are. Group rights and positive-right duty allocation are
  not represented.
- **The conflict layer is supplied, not computed.** The engine reports an
  unresolved conflict and applies a supplied priority rule. A `BALANCING` value
  records that the case author supplied a balance, not that the engine performed
  one.
- **A priority rule does not erase an infringement.** When the asserted right
  prevails but the duty remains unfulfilled, the engine returns
  `RIGHTS_PRIORITIZED`. The rule records which right should prevail; it does not
  convert the infringement into respect.
- **Justification labels are supplied arguments.** The engine does not verify
  that the necessity was real, the consent valid, or the specification
  plausible. It treats legal authorization differently: because the engine
  assesses the incident as a moral claim, legal permission alone does not justify
  infringing a claim-right or a protected liberty. It can justify altering a
  power or immunity, where the incident is itself legal-structural.
- **Every premise is required.** The runner treats all bindings as required.
  Premises for incidents not under evaluation are supplied and ignored on that
  branch.

## 5. Unsupported or insufficiently justified assumptions

- **That Hohfeld's legal framework can be applied to moral rights without loss.**
  The framework is legal-analytical; moral rights may have a different structure
  or justification.
- **That one incident per evaluation is enough for the first pass.** Molecular
  rights are common; the one-incident model is a simplification.
- **That the `RightType` enum is a reasonable case vocabulary.** It is
  provisional and may bias cases toward the listed rights.
- **That directedness can be a boolean.** The relation between right-holder and
  duty-bearer is richer than a flag.
- **That an infringement and a violation can be distinguished by one
  justification label.** The label does not carry the argument.
- **That conflicts should be reported rather than resolved.** This is our
  choice. A user may want a verdict; the engine's answer is that the literature
  disagrees and the priority is a substantive choice.
- **That human rights should not receive automatic priority.** The SEP says they
  are high-priority but not absolute. The engine has no human-right flag; a case
  must supply a priority rule.
- **That a bare liberty interference is `RIGHTS_RESPECTED`.** This is the
  Hohfeldian structural result, not a claim that the interference is morally
  good. The public page and premise semantics say so explicitly.

## 6. Known limitations and counterexamples

- **The asserted unjust right.** A case asserts a "right" to exclude people from
  a public accommodation on discriminatory grounds. The engine assesses whether
  the action respects the asserted right; it may return `RIGHTS_RESPECTED` for
  the discriminator. The engine does not evaluate the right's moral validity.
- **The unjustified infringement without a remedy.** The engine reports
  `RIGHTS_VIOLATED` but has no remedy, compensation, or punishment premise.
- **The positive right.** A right to health or subsistence imposes duties on
  multiple agents. The engine has one duty-bearer relation and cannot represent
  the allocation.
- **The group right.** A community's right to its language or land is not
  reducible to individual claims. The engine has no group subject.
- **The right to do wrong.** A claim-right that others not interfere with an act
  one has a duty not to do requires a separate privilege premise; the engine
  cannot represent the combination.
- **The molecular right.** A property or free-speech right includes several
  incidents. The engine returns one verdict per incident; it does not aggregate
  them.
- **The conflict without a priority rule.** The engine returns
  `RIGHTS_CONFLICT`. A user may want an answer; the engine's answer is that the
  conflict is genuine.
- **The justified infringement with residue.** The engine returns
  `RIGHTS_INFRINGED_JUSTIFIED`, a neutral verdict. It does not model apology,
  compensation, or the full moral remainder.
- **The prioritized but still-infringed right.** When a priority rule selects the
  asserted right but the duty is still unfulfilled, the engine returns
  `RIGHTS_PRIORITIZED`, a neutral verdict. It records the priority resolution and
  the remaining infringement; it does not supply a remedy for the right that
  should have prevailed.
- **Legal permission is not moral justification.** A case that supplies only
  `LEGAL_AUTHORIZATION` for infringing a moral claim-right returns
  `RIGHTS_VIOLATED`. The engine cannot tell whether the asserted right is legal or
  moral, and it does not read `RightType`; a legal-right case needs a different
  engine or an explicit moral justification the current contract does not carry.
- **The bare liberty may look permissive.** Returning `RIGHTS_RESPECTED` when a
  liberty is interfered with can be read as approving the interference. The
  engine is reporting only that no claim-right is infringed; a separate
  claim-right or a different tradition may judge the interference differently.
- **The core mapping is a comparison projection.** `RIGHTS_RESPECTED` maps to
  `GOOD`, but a rights-respecting action can be morally terrible in other
  respects. The verdict is about the asserted right, not all-things-considered
  rightness.

## 7. Open questions

1. What is the moral force of a Hohfeldian claim-right? The framework tells us
   how to represent a relation, not why it is morally binding.
2. Which theory of rights should the engine presuppose: interest, will, status,
   discourse, or a political conception? The engine is structural and avoids
   choosing. Is that a virtue or an emptiness?
3. Are human rights absolute? The SEP says high-priority but not absolute. Should
   the engine have a human-right flag or a lexical priority rule?
4. When is an infringement justified? The engine reads a label. What makes a
   necessity real, a consent valid, or a specification plausible? Should a
   separate premise record an independent moral justification when the case
   supplies legal authorization?
5. How should conflicts be resolved? Specification, hierarchy, and balancing are
   rival approaches. The engine reports or applies a supplied rule; does that
   defer the hard question? Should a prevailing right that remains infringed
   return `RIGHTS_PRIORITIZED` or a violation?
6. Can a right be directed to a group? The engine's subject is a single
   right-holder.
7. What is the relation between legal and moral rights? Hohfeld analyses legal
   rights; the engine's use for moral rights is an extension.
8. Should the engine represent a molecular right as a bundle of incidents with
   one verdict, or continue with one incident per evaluation?
9. Should the engine represent positive-right duty allocation, remedies, and
   group rights? Each would require new premise types.

## Sources inspected

The Hohfeld, Duarte d'Almeida, Markovich, Forst, and Pettit files were read from
the local OMResearch acquisition batches (2026-12-07 and 2026-12-09). Wenar,
Raz, and Cruft were read from the 2026-12-09 batch. The SEP entries were read
from local snapshots collected 2026-12-07 and 2026-12-09.

| Author | Title | Edition / venue | Passage | What was inspected |
| --- | --- | --- | --- | --- |
| Wesley Newcomb Hohfeld | "Some Fundamental Legal Conceptions as Applied in Judicial Reasoning" | *Yale Law Journal* 23(1): 16-59 (1913) | pp. 30-33: the table of opposites and correlatives; p. 32: claim/duty; pp. 32-33: privilege/no-right; p. 33: "the correlative of X's privilege... is manifestly Y's 'no-right'" | Held PDF; pages 30-33 read |
| Luís Duarte d'Almeida | "Fundamental Legal Concepts: The Hohfeldian Framework" | *Philosophy Compass* 11: 554-569 (2016) | pp. 14-16: claim-right versus liberty; "Liberties do not entail claim-rights"; "a cluster of several different positions"; undirected duties; p. 24: framework not substance | Held PDF; selected pages read |
| Réka Markovich | "Understanding Hohfeld and Formalizing Legal Rights" | *Studia Logica* 108: 129-158 (2020) | pp. 131-132: "resolutely relational"; conditional consequences; "if we do something without power, we actually do not do it" | Held PDF; selected pages read |
| Leif Wenar | "The Nature of Rights" | *Philosophy & Public Affairs* 33(3): 223-252 (2005) | Opening: all rights are Hohfeldian incidents; claims, privileges, powers, immunities; molecular rights; three functions of claim-rights; interest/will debate | Held PDF; selected passages read |
| Leif Wenar | "Rights" | *Stanford Encyclopedia of Philosophy*, substantive revision 7 June 2025 | Sections 2.1 (the Hohfeldian system), 5.2 (conflicts), 6 and 6.3 (justification) | Local SEP HTML snapshot; selected sections read |
| Ori Herstein | "Legal Rights" | *Stanford Encyclopedia of Philosophy*, first published 27 January 2023 | Sections 3.1.1-3.1.5 (claim, privilege, power, immunity, complex rights), 8.5 (conflicts), 8.6 (infringement versus violation) | Local SEP HTML snapshot; selected sections read |
| James Nickel | "Human Rights" | *Stanford Encyclopedia of Philosophy*, substantive revision 31 May 2024 | Section 1: most human rights are claim rights; high priority but not absolute; section 2.2: justifications | Local SEP HTML snapshot; selected sections read |
| Rainer Forst | "The Justification of Basic Rights" | *Netherlands Journal of Legal Philosophy* 45(3): 7-27 (2016) | pp. 7-14: basic rights as reciprocally and generally valid claims; the right to justification; "the right of all rights" | Held PDF; pages 7-14 read |
| Philip Pettit | "A Republican Right to Basic Income?" | *Basic Income Studies* 2(2): 1-8 (2007) | pp. 1-4: republicanism and a right to basic income; non-domination | Held PDF; pages 1-4 read |
| Joseph Raz | "Human Rights Without Foundations" | In *The Philosophy of International Law*, ed. Besson and Tasioulas (Oxford University Press, 2010), pp. 321-338 | p. 322: the traditionalist approach and "a misguided understanding of the role of rights in morality, and in the justification of political and legal institutions"; critique of Griffin's agency account | Held PDF; selected passages read |
| Rowan Cruft | "Human Rights, Human Agency and Respect: Extending Griffin's View" | Open-access article (2014) | pp. 1-4: Griffin's normative agency; the three highest-level human rights; the conflict/override critique | Held PDF; selected pages read |

**Located but not held.** Hohfeld, *Fundamental Legal Conceptions as Applied in
Judicial Reasoning*, ed. W. W. Cook (1923), the standard edition; Raz, *The
Morality of Freedom* (1986); Thomson, *The Realm of Rights* (1990); Feinberg,
*Rights, Justice, and the Bounds of Liberty* (1980); Waldron, *Liberal Rights*
(1993); Griffin, *On Human Rights* (2008); Hart, "Are There Any Natural Rights?"
(1955). The interest, will, and status theories and the infringement/violation
distinction are therefore known through the SEP and the held articles, not
through all the primary books. The UDHR, ICCPR, and ICESCR are held as official
UN documents but are not used as evidence for the engine's structural rule.

## See also

- [Traditions](/research/traditions/) for the seven-way distinction used here.
- [Capabilities (Nussbaum)](/research/traditions/capabilities/) for the adjacent
  capability engine; Nussbaum treats capabilities and rights as closely related,
  but this engine does not reduce rights to capabilities.
- [Methodology](/research/methodology/) for software correctness versus
  philosophical adequacy.
- [Bibliography](/research/bibliography/) for source and licensing notes.
