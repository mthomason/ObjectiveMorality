#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A Theravāda/Pāli reading of early Buddhist ethics.

This engine implements one defensible reading, not "Buddhism". It reads the
early discourses through the five lay precepts and the four brahmavihāras,
and it asks whether an action is kusala (skillful) or akusala (unskillful)
in its intention and its foreseeable harm. The central texts are MN 8, MN 19,
MN 41, MN 61, DN 31, AN 3.65, AN 6.63, and the Dhammapada. MN 61 supplies the
forward check: an action that is likely to hurt oneself, others, or both, and
that is unskillful with suffering as its outcome, should not be done. AN 6.63
supplies the intention criterion: "It is intention that I call deeds."

**Act-intention is not the ultimate aim.** The fourth pass separates two
questions the third pass ran together. ``buddhist.intention`` reports the
agent's ultimate aim: what the agent is trying to bring about overall.
``buddhist.act_intention`` reports what the agent deliberately does in the act
itself, including a lethal means or another precept breach. AN 6.63 and MN 41
make the deliberate act the kammic core, so a deliberately lethal means is
unskillful even when the ultimate aim is compassionate. The trolley switch is
the test case: a NON_HARMFUL ultimate aim with a DELIBERATE act-intention that
adopts the lethal means is UNSKILLFUL, not MIXED. A harm that is foreseen but
not intended remains the mixed case.

**The roots do the work.** Intention is the kammic core, but the moral quality
of an intention is fixed by its roots. Greed, hatred, and delusion are the
three unskillful roots (AN 3.65:5-24; MN 19:2-3), and the engine treats an
assessed root as decisive. A self-regarding aim is not itself a root. Early
Buddhist lay ethics assumes legitimate self-maintenance: DN 31 endorses
earning, providing for a family, and saving for trouble (DN 31:26.15-26.22);
MN 8 says a person sinking in the mud cannot pull out another (MN 8:16.1-16.4);
MN 19 has the Buddha still his mind "so that my mind would not be stressed"
(MN 19:8.12-8.13); and AN 3.65 pairs non-greed, non-hate, and non-delusion
with welfare and happiness (AN 3.65:27-31). If a self-regarding aim is
grasping, the case author reports greed in ``buddhist.mental_root``.

``NONE`` is an affirmative assessor finding that no unskillful root is
present. It is not a placeholder for silence. ``NOT_REPORTED`` means the case
does not say which root, if any, was present. An unreported root yields
``UNDETERMINED``: the engine cannot treat missing information as established
absence, and it will not call the act skillful on that basis. A harmful aim,
an assessed unskillful root, or a deliberate harmful act-intention remains
decisive without the missing root report.

**What MIXED means.** MIXED is a computational verdict, not a canonical third
karmic category. In this reading it marks one specific combination: no
assessed unskillful root, no harmful aim, no deliberate act-intention to harm
or breach a precept, and a foreseeable net harm or a non-deliberate precept
breach. A deliberate act-intention is UNSKILLFUL. MIXED no longer covers
mixed motives or a self-regarding aim; those are recorded by the premises and
are not thereby unskillful. A precept breach is an unskillful-making feature
because the precepts are training rules within the path (SN 45.8), not because
the engine treats the five precepts as a standalone calculus.

**Brahmavihāras.** The four immeasurables are positive factors (MN 7;
AN 3.65:42), but the first pass used one to soften a self-regarding aim. That
branch is not supported by the inspected texts and is removed: under this
reading a brahmavihāra does not override a root, a harmful aim, a deliberate
act-intention, foreseeable harm, or a precept breach, and its absence is not
an unskillful factor. The premise was therefore verdict-inert, and the
second-pass binding was removed rather than left as a dead input.
``BuddhistBrahmavihara`` and ``BUDDHIST_BRAHMAVIHARA`` remain public
vocabulary, but the current contract does not read them.

**School and rivals.** This is a Theravāda/Pāli, lay-precept, intention-
sensitive reading. It is not a Mahāyāna, Chan/Zen, Vajrayāna, or Abhidhamma
reconstruction. Mahāyāna readings add the bodhisattva path and emptiness;
Chan/Zen readings emphasise Buddha-nature and direct seeing; those are rival
readings, not variants of this rule. The Mahāyāna compassionate-violence
literature is a rival treatment of harmful action, not a source for this rule.

**Not modelled.** The engine does not model karma across lives, rebirth,
meditation attainment, the stages of the path, the full noble eightfold path,
no-self, or the monastic code. The verdicts are comparison projections, not a
complete account of Buddhist moral judgment.
"""

from dataclasses import dataclass
from enum import auto
from typing import Mapping, Optional

from ..base import MoralEnumBase
from ..contracts import (
	BooleanType,
	EngineContract,
	EnumType,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import EngineAssessment, MoralEngine
from ..values import MoralValue, PhilosophicalMoralValue


class BuddhistIntention(MoralEnumBase):
	"""The agent's ultimate aim, as distinct from the act-intention."""

	NON_HARMFUL = auto()
	HARMFUL = auto()
	SELF_REGARDING = auto()
	MIXED = auto()


class BuddhistActIntention(MoralEnumBase):
	"""What the agent deliberately does in the act itself.

	``DELIBERATE`` means the agent deliberately performs the act, including a
	lethal means or another breach of a lay precept. It is the act-intention
	AN 6.63 treats as the deed. ``FORESEEN_SIDE_EFFECT`` means the agent does
	not intend the harm or breach; it is foreseen as a side effect.
	``NO_HARM`` means the act intends and foresees no harm and breaches no
	precept. ``NOT_REPORTED`` means the case does not say.
	"""

	DELIBERATE = auto()
	FORESEEN_SIDE_EFFECT = auto()
	NO_HARM = auto()
	NOT_REPORTED = auto()


class BuddhistMentalRoot(MoralEnumBase):
	"""Which of the three unskillful roots is present at the time of action.

	``NONE`` is an affirmative assessor finding that no unskillful root is
	present. ``NOT_REPORTED`` means the case does not say; it is not a finding
	of absence.
	"""

	NONE = auto()
	GREED = auto()
	HATRED = auto()
	DELUSION = auto()
	SEVERAL = auto()
	NOT_REPORTED = auto()


class BuddhistPreceptRelation(MoralEnumBase):
	"""How the act stands in relation to the five lay precepts."""

	NOT_COVERED = auto()
	OBSERVED = auto()
	BROKEN = auto()


class BuddhistBrahmavihara(MoralEnumBase):
	"""Which of the four immeasurables the action expresses."""

	NONE = auto()
	LOVING_KINDNESS = auto()
	COMPASSION = auto()
	SYMPATHETIC_JOY = auto()
	EQUANIMITY = auto()


class BuddhistMoralValue(PhilosophicalMoralValue):
	"""The implemented early Buddhist verdict vocabulary.

	``UNDETERMINED`` is not a neutral verdict. It reports that the case did not
	establish whether an unskillful root was present or whether the harm was
	deliberately intended, so the rule cannot classify the act as skillful or
	unskillful.
	"""

	SKILLFUL = auto()
	MIXED = auto()
	UNSKILLFUL = auto()
	UNDETERMINED = auto()

	def to_core(self) -> MoralValue:
		"""Map the Buddhist verdict to the shared comparison scale."""
		if self is BuddhistMoralValue.SKILLFUL:
			return MoralValue.GOOD
		if self is BuddhistMoralValue.UNSKILLFUL:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Describe what the implemented rule concluded."""
		if self is BuddhistMoralValue.SKILLFUL:
			return (
				"The assessor affirms no unskillful root, the agent does not aim at "
				"harm and does not deliberately do a harmful or precept-breaking act, "
				"and no foreseeable net harm or precept breach is recorded; a "
				"self-regarding or mixed ultimate aim is not by itself unskillful"
			)
		if self is BuddhistMoralValue.MIXED:
			return (
				"The assessor affirms no unskillful root, the agent does not aim at "
				"harm and does not deliberately do the harmful or precept-breaking "
				"act, but the act is foreseeably harmful, breaches a lay precept, or "
				"both; the harm or breach is foreseen rather than intended"
			)
		if self is BuddhistMoralValue.UNDETERMINED:
			return (
				"The case does not report which unskillful root, if any, was present, "
				"or whether the harmful act was deliberately intended; the engine "
				"will not treat missing information as established absence, so this "
				"is not a neutral verdict about the act"
			)
		return (
			"An unskillful root (greed, hatred, or delusion) is present, the agent "
			"aims at harm, or the agent deliberately does a harmful act or breaches "
			"a precept; akusala in the act-intention, whatever the act's outward "
			"result or ultimate aim"
		)


BUDDHIST_INTENTION = PremiseDefinition(
	key="buddhist.intention",
	title="Ultimate aim",
	description=(
		"What the agent is trying to bring about overall, as distinct from what "
		"the agent deliberately does in the act itself."
	),
	semantics=(
		"A report of the agent's ultimate aim, not of the act-intention. "
		"NON_HARMFUL aims primarily at others' welfare or at avoiding harm, not "
		"primarily at the agent's own gain; HARMFUL aims at injury or another's "
		"suffering; SELF_REGARDING aims primarily at the agent's own gain or "
		"pleasure, without aiming at harm; MIXED combines an other-regarding aim "
		"with a self-regarding aim, without aiming at harm. SELF_REGARDING names "
		"the beneficiary, not an unskillful root: if the aim is grasping or "
		"craving, report GREED in buddhist.mental_root. A non-harmful ultimate "
		"aim does not make a deliberately lethal means harmless; report that in "
		"buddhist.act_intention. The engine does not infer either premise from "
		"the action text."
	),
	semantics_id="buddhist.intention.v3",
	owner="buddhist",
	value_type=EnumType(BuddhistIntention),
	domain_note=("BuddhistIntention names: NON_HARMFUL, HARMFUL, SELF_REGARDING, MIXED."),
	version="3",
)

BUDDHIST_ACT_INTENTION = PremiseDefinition(
	key="buddhist.act_intention",
	title="Act-intention",
	description=(
		"What the agent deliberately does in the act itself, including any "
		"lethal means or other precept breach, as distinct from the ultimate aim."
	),
	semantics=(
		"DELIBERATE means the agent deliberately performs the act, including a "
		"lethal means or another breach of a lay precept; AN 6.63 and MN 41 treat "
		"this deliberate act-intention as the kammic core. FORESEEN_SIDE_EFFECT "
		"means the agent does not intend the harm or breach; it is foreseen as a "
		"side effect. NO_HARM means the act intends and foresees no harm and "
		"breaches no precept. NOT_REPORTED means the case does not say, and the "
		"engine then returns UNDETERMINED instead of treating silence as a "
		"non-harmful act-intention. A non-harmful ultimate aim does not make a "
		"DELIBERATE act-intention non-harmful. The engine does not infer this "
		"premise from the action text."
	),
	semantics_id="buddhist.act_intention.v1",
	owner="buddhist",
	value_type=EnumType(BuddhistActIntention),
	domain_note=(
		"BuddhistActIntention names: DELIBERATE, FORESEEN_SIDE_EFFECT, NO_HARM, NOT_REPORTED."
	),
)

BUDDHIST_MENTAL_ROOT = PremiseDefinition(
	key="buddhist.mental_root",
	title="Unskillful mental root",
	description=(
		"Which of the three traditional unskillful roots, greed, hatred, or "
		"delusion, is present in the agent at the time of action."
	),
	semantics=(
		"A descriptive report of the root, not a verdict about the act. NONE is an "
		"affirmative assessor finding that no unskillful root is present; "
		"NOT_REPORTED means the case does not say, and the engine then returns "
		"UNDETERMINED instead of treating silence as absence. SEVERAL means more "
		"than one root is present. An assessed unskillful root is the primary "
		"akusala-making factor in this reading: AN 3.65 identifies greed, hate, "
		"and delusion as unskillful, and MN 19 assigns sensual, malicious, and "
		"cruel thoughts to the unskillful class. The engine does not infer a root "
		"from a self-regarding aim and does not rank one root above another."
	),
	semantics_id="buddhist.mental_root.v3",
	owner="buddhist",
	value_type=EnumType(BuddhistMentalRoot),
	domain_note=("BuddhistMentalRoot names: NONE, GREED, HATRED, DELUSION, SEVERAL, NOT_REPORTED."),
	version="3",
)

BUDDHIST_LIKELY_HARM = PremiseDefinition(
	key="buddhist.likely_harm",
	title="Foreseeable harm",
	description=(
		"Whether the act itself is foreseeably likely to hurt the agent, others, "
		"or both, understood as net suffering rather than welfare."
	),
	semantics=(
		"The forward-looking check of MN 61. True means the case author judges "
		"that the act would lead to net suffering; it is a prediction, not a "
		"report of the actual outcome. It does not distinguish self-harm from "
		"other-harm. MN 61 treats harm as a warning that, together with an "
		"unskillful quality, makes an act not to be done; this premise records "
		"the harm prediction, not the judgment that the aim is unskillful. "
		"Whether the harm is deliberately intended is recorded separately in "
		"buddhist.act_intention."
	),
	semantics_id="buddhist.likely_harm.v2",
	owner="buddhist",
	value_type=BooleanType(),
	domain_note="True or false.",
	version="2",
)

BUDDHIST_PRECEPT_RELATION = PremiseDefinition(
	key="buddhist.precept_relation",
	title="Relation to the five precepts",
	description=(
		"How the act stands in relation to the five lay precepts: not killing, "
		"not stealing, not committing sexual misconduct, not lying, and not taking "
		"intoxicants."
	),
	semantics=(
		"NOT_COVERED means no precept governs the act; OBSERVED means the act "
		"keeps one; BROKEN means it breaches one. BROKEN is an unskillful-making "
		"feature, not a complete verdict: the precepts are training rules within "
		"the path (SN 45.8; DN 31). A deliberate breach is recorded in "
		"buddhist.act_intention and is UNSKILLFUL; a breach that is foreseen but "
		"not intended prevents a clean SKILLFUL verdict but does not by itself "
		"settle the all-things-considered judgment. Formal undertaking of the "
		"precepts is not modelled."
	),
	semantics_id="buddhist.precept_relation.v2",
	owner="buddhist",
	value_type=EnumType(BuddhistPreceptRelation),
	domain_note="BuddhistPreceptRelation names: NOT_COVERED, OBSERVED, BROKEN.",
	version="2",
)

BUDDHIST_BRAHMAVIHARA = PremiseDefinition(
	key="buddhist.brahmavihara",
	title="Brahmavihāra",
	description=(
		"Which of the four immeasurables, loving-kindness, compassion, sympathetic "
		"joy, or equanimity, the action expresses."
	),
	semantics=(
		"Retained public vocabulary for the dominant cultivated attitude. NONE "
		"means none is evident; it does not mean ill will, which belongs to "
		"buddhist.mental_root. A non-NONE value is a positive factor in the "
		"tradition (MN 7; AN 3.65:42), but in this reading it does not override "
		"an unskillful root, a harmful aim, a deliberate harmful act-intention, "
		"foreseeable harm, or a precept breach, and its absence is not an "
		"unskillful factor. The premise was verdict-inert, so the current engine "
		"contract does not bind it. The engine does not rank the four."
	),
	semantics_id="buddhist.brahmavihara.v3",
	owner="buddhist",
	value_type=EnumType(BuddhistBrahmavihara),
	domain_note=(
		"BuddhistBrahmavihara names: NONE, LOVING_KINDNESS, COMPASSION, "
		"SYMPATHETIC_JOY, EQUANIMITY. Not bound by the current contract."
	),
	version="3",
)


@dataclass(frozen=True, slots=True)
class BuddhistPremises:
	"""The typed premise view this engine reads, in binding order."""

	intention: BuddhistIntention
	act_intention: BuddhistActIntention
	mental_root: BuddhistMentalRoot
	likely_harm: bool
	precept_relation: BuddhistPreceptRelation


BUDDHIST_CONTRACT = EngineContract(
	engine_id="buddhist",
	display_name="Buddhist",
	version="4",
	verdict_type=BuddhistMoralValue,
	premise_type=BuddhistPremises,
	evaluand="an action assessed through its ultimate aim, act-intention, roots, and precepts",
	question=(
		"Is the action kusala or akusala in its act-intention, given the agent's "
		"ultimate aim, the unskillful roots, foreseeable harm, and the five lay "
		"precepts?"
	),
	interpretation_id="buddhist.theravada-precepts-act-intention.v4",
	maturity="defensible-with-limitations",
	public_sources=(
		"MN 61, Ambalaṭṭhikarāhulovāda, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
		"MN 19, Dvedhāvitakka, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
		"MN 41, Sāleyyaka, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
		"MN 8, Sallekha, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
		"DN 31, Siṅgāla, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
		"AN 3.65, Kesamutti, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
		"AN 6.63, Nibbedhika, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
		"SN 45.8, Maggaṅga, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
		"Dhammapada, trans. F. Max Müller, Sacred Books of the East 10 (1881)",
		(
			"Charles Goodman and Aaron Schultz, 'Ethics in Indian Buddhism', "
			"Stanford Encyclopedia of Philosophy (rev. 2024)"
		),
	),
	bindings=(
		PremiseBinding(
			BUDDHIST_INTENTION,
			"intention",
			"The agent's ultimate aim, not the deliberate act-intention.",
		),
		PremiseBinding(
			BUDDHIST_ACT_INTENTION,
			"act_intention",
			"What the agent deliberately does in the act, including a lethal means.",
		),
		PremiseBinding(
			BUDDHIST_MENTAL_ROOT,
			"mental_root",
			"Which unskillful root is present, or that none is affirmed or not reported.",
		),
		PremiseBinding(
			BUDDHIST_LIKELY_HARM,
			"likely_harm",
			"The MN 61 forward check on foreseeable suffering.",
		),
		PremiseBinding(
			BUDDHIST_PRECEPT_RELATION,
			"precept_relation",
			"Whether the act keeps, breaks, or is not covered by a lay precept.",
		),
	),
)


# The four enum members that report an assessed unwholesome root. NOT_REPORTED
# is deliberately absent: it is missing information, not a root finding.
_UNWHOLESOME_ROOTS: tuple[BuddhistMentalRoot, ...] = (
	BuddhistMentalRoot.GREED,
	BuddhistMentalRoot.HATRED,
	BuddhistMentalRoot.DELUSION,
	BuddhistMentalRoot.SEVERAL,
)

_CONSIDERED_PREMISES: tuple[str, ...] = (
	BUDDHIST_INTENTION.key,
	BUDDHIST_ACT_INTENTION.key,
	BUDDHIST_MENTAL_ROOT.key,
	BUDDHIST_LIKELY_HARM.key,
	BUDDHIST_PRECEPT_RELATION.key,
)

_ROOT_SOURCES: tuple[str, ...] = (
	"AN 3.65, Kesamutti, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
	"MN 19, Dvedhāvitakka, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
)

_AIM_SOURCES: tuple[str, ...] = (
	"AN 6.63, Nibbedhika, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
	"MN 19, Dvedhāvitakka, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
	"MN 41, Sāleyyaka, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
)

_ACT_INTENTION_SOURCES: tuple[str, ...] = (
	"AN 6.63, Nibbedhika, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
	"MN 41, Sāleyyaka, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
	"MN 61, Ambalaṭṭhikarāhulovāda, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
	"SN 45.8, Maggaṅga, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
)

_HARM_SOURCES: tuple[str, ...] = (
	"MN 61, Ambalaṭṭhikarāhulovāda, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
)

_SKILLFUL_SOURCES: tuple[str, ...] = (
	"AN 3.65, Kesamutti, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
	"MN 19, Dvedhāvitakka, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
	"DN 31, Siṅgāla, trans. Bhikkhu Sujato (SuttaCentral, CC0)",
)


class BuddhistEngine(MoralEngine[BuddhistPremises, BuddhistMoralValue]):
	"""The implemented act-intention-and-root reading.

	The unskillful roots are the primary akusala-making factor. A harmful
	ultimate aim is unskillful in its own right. A deliberate act-intention to
	harm or to breach a precept is also unskillful in its own right, even when
	the ultimate aim is compassionate; that is the correction the fourth pass
	makes to the trolley case. The remaining aims, including a self-regarding
	aim, are not unskillful merely because of their direction. Foreseeable but
	unintended harm or a non-deliberate precept breach prevents a clean
	SKILLFUL verdict but does not override the aim. NONE is an affirmative
	finding of no unskillful root; NOT_REPORTED is missing information and
	yields UNDETERMINED after the decisive root, harmful-aim, and deliberate
	act-intention branches. The action text is not read; the premises carry
	the facts.
	"""

	contract = BUDDHIST_CONTRACT

	def assess_case(self, action: str, premises: BuddhistPremises) -> EngineAssessment:
		"""Apply the branch table and explain which premise decided the case."""
		# An assessed unskillful root is the primary akusala-making factor. A
		# self-regarding aim is not itself a root; if the aim is grasping,
		# the case author reports greed in buddhist.mental_root.
		if premises.mental_root in _UNWHOLESOME_ROOTS:
			return EngineAssessment(
				verdict=BuddhistMoralValue.UNSKILLFUL,
				branch_id="assessed_unskillful_root",
				explanation=(
					f"The assessor reports {premises.mental_root.name} as an unskillful "
					f"root. In this reading a root is the primary akusala-making "
					f"factor, so the act is unskillful even though the ultimate aim is "
					f"{premises.intention.name} and the act-intention is "
					f"{premises.act_intention.name}."
				),
				decisive_premises=(BUDDHIST_MENTAL_ROOT.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_ROOT_SOURCES,
				limitations=(
					"The root is a supplied assessor finding; the engine cannot "
					"inspect the agent's mind.",
				),
			)
		# Aiming at injury is unskillful in its own right, whether or not a
		# root is separately reported (MN 19:2.3-2.6; MN 41:10.3).
		if premises.intention is BuddhistIntention.HARMFUL:
			return EngineAssessment(
				verdict=BuddhistMoralValue.UNSKILLFUL,
				branch_id="harmful_ultimate_aim",
				explanation=(
					"The assessor reports a HARMFUL ultimate aim: the agent is trying "
					"to bring about injury or another's suffering. The act is "
					"unskillful in its aim, whatever its outward result."
				),
				decisive_premises=(BUDDHIST_INTENTION.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_AIM_SOURCES,
				limitations=(
					"The ultimate aim is a supplied report; the engine does not infer "
					"it from the action text.",
				),
			)
		# The fourth pass separates the ultimate aim from the act-intention.
		# Deliberately doing a harmful act or breaching a precept is the kammic
		# core AN 6.63 and MN 41 describe, so a compassionate aim does not make
		# it mixed or neutral.
		if premises.act_intention is BuddhistActIntention.DELIBERATE and (
			premises.likely_harm or premises.precept_relation is BuddhistPreceptRelation.BROKEN
		):
			return EngineAssessment(
				verdict=BuddhistMoralValue.UNSKILLFUL,
				branch_id="deliberate_harmful_act_intention",
				explanation=(
					"The assessor reports a DELIBERATE act-intention: the agent "
					"deliberately performs the act, including a lethal means or "
					"another precept breach. The ultimate aim is "
					f"{premises.intention.name}, but AN 6.63 and MN 41 make the "
					"deliberate act-intention the kammic core, so the act is "
					"unskillful rather than mixed."
				),
				decisive_premises=(BUDDHIST_ACT_INTENTION.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_ACT_INTENTION_SOURCES,
				limitations=(
					"The premise reports what the agent deliberately does; it does "
					"not measure the strength of the agent's compassion.",
				),
			)
		# An unreported root is not an absence. The engine cannot affirm the
		# "no unskillful root" clause that SKILLFUL and MIXED both require, so
		# it declines to classify the act at all.
		if premises.mental_root is BuddhistMentalRoot.NOT_REPORTED:
			return EngineAssessment(
				verdict=BuddhistMoralValue.UNDETERMINED,
				branch_id="unreported_mental_root",
				explanation=(
					"No unskillful root is assessed to be present, but the case also "
					"does not report that none is present. The engine will not treat "
					"missing root information as established absence, so it cannot "
					"classify the act as skillful or mixed."
				),
				decisive_premises=(BUDDHIST_MENTAL_ROOT.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_ROOT_SOURCES,
				limitations=(
					"The case leaves the root unreported; a complete root assessment "
					"is required for a determined verdict.",
				),
			)
		# A missing act-intention is likewise not a non-harmful act-intention.
		if premises.act_intention is BuddhistActIntention.NOT_REPORTED:
			return EngineAssessment(
				verdict=BuddhistMoralValue.UNDETERMINED,
				branch_id="unreported_act_intention",
				explanation=(
					"The case does not report whether the agent deliberately did the "
					"harmful or precept-breaking act or merely foresaw it. That "
					"distinction now decides between UNSKILLFUL and MIXED, so the "
					"engine declines to classify the act."
				),
				decisive_premises=(BUDDHIST_ACT_INTENTION.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_ACT_INTENTION_SOURCES,
				limitations=(
					"The case leaves the act-intention unreported; the engine does "
					"not infer it from the harm or precept premises.",
				),
			)
		# The remaining act-intentions do not deliberately do the harm. A
		# foreseeable harm or a non-deliberate precept breach makes the act
		# mixed, but neither is sufficient to make the act-intention akusala.
		if premises.likely_harm and premises.precept_relation is BuddhistPreceptRelation.BROKEN:
			return EngineAssessment(
				verdict=BuddhistMoralValue.MIXED,
				branch_id="foreseen_harm_and_non_deliberate_breach",
				explanation=(
					"The agent's act-intention is "
					f"{premises.act_intention.name}: the harm is foreseen rather than "
					"deliberately intended, and the act also breaches a lay precept. "
					"The non-harmful act-intention and the unskillful-making features "
					"are both recorded, so the verdict is mixed rather than skillful."
				),
				decisive_premises=(
					BUDDHIST_LIKELY_HARM.key,
					BUDDHIST_PRECEPT_RELATION.key,
				),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_HARM_SOURCES,
				limitations=(
					"The precept breach is recorded as a training-rule relation, not "
					"as a standalone prohibition.",
				),
			)
		if premises.likely_harm:
			return EngineAssessment(
				verdict=BuddhistMoralValue.MIXED,
				branch_id="foreseen_harm_without_deliberate_intention",
				explanation=(
					"The assessor predicts net suffering from the act, but the "
					f"act-intention is {premises.act_intention.name}: the harm is "
					"foreseen rather than deliberately intended. The non-harmful "
					"act-intention and the foreseeable harm are both recorded, so the "
					"verdict is mixed."
				),
				decisive_premises=(BUDDHIST_LIKELY_HARM.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_HARM_SOURCES,
				limitations=(
					"The harm premise is a prediction, not a report of the actual outcome.",
				),
			)
		if premises.precept_relation is BuddhistPreceptRelation.BROKEN:
			return EngineAssessment(
				verdict=BuddhistMoralValue.MIXED,
				branch_id="non_deliberate_precept_breach",
				explanation=(
					"The act breaches a lay precept, but the act-intention is "
					f"{premises.act_intention.name}: the breach is not reported as "
					"deliberately chosen. The non-harmful act-intention and the "
					"unskillful-making breach are both recorded, so the verdict is "
					"mixed."
				),
				decisive_premises=(BUDDHIST_PRECEPT_RELATION.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_ACT_INTENTION_SOURCES,
				limitations=(
					"The precept premise records the relation to a training rule, not "
					"the agent's full legal or monastic status.",
				),
			)
		return EngineAssessment(
			verdict=BuddhistMoralValue.SKILLFUL,
			branch_id="no_unskillful_feature",
			explanation=(
				"No unskillful root is affirmed, the ultimate aim is not harmful, "
				"the act-intention is "
				f"{premises.act_intention.name}, and the act is neither foreseeably "
				"harmful nor a precept breach. A self-regarding or mixed ultimate "
				"aim is not by itself unskillful."
			),
			decisive_premises=(
				BUDDHIST_MENTAL_ROOT.key,
				BUDDHIST_LIKELY_HARM.key,
				BUDDHIST_PRECEPT_RELATION.key,
			),
			considered_premises=_CONSIDERED_PREMISES,
			sources=_SKILLFUL_SOURCES,
			limitations=(
				"The verdict depends on the supplied root, harm, act-intention, and "
				"precept findings; it is not a measurement of the agent's character.",
			),
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""Return a verdict when the supplied premises already decide the case.

		A root or a harmful ultimate aim is decisive on its own. A deliberate
		act-intention is decisive when a foreseeable harm or a precept breach is
		also supplied. A complete non-harmful finding with no root, no foreseeable
		harm, and no precept breach is also sufficient even when the act-intention
		is not supplied, because a missing act-intention cannot make a harmless,
		non-breaching act unskillful.
		"""
		root = supplied.get(BUDDHIST_MENTAL_ROOT.key)
		if isinstance(root, BuddhistMentalRoot) and root in _UNWHOLESOME_ROOTS:
			return EngineAssessment(
				verdict=BuddhistMoralValue.UNSKILLFUL,
				branch_id="assessed_unskillful_root_sufficient_subset",
				explanation=(
					f"The supplied premises report {root.name} as an unskillful root. "
					"That finding is decisive in this reading; the remaining premises "
					"cannot make the act skillful."
				),
				decisive_premises=(BUDDHIST_MENTAL_ROOT.key,),
				considered_premises=(BUDDHIST_MENTAL_ROOT.key,),
				sources=_ROOT_SOURCES,
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		aim = supplied.get(BUDDHIST_INTENTION.key)
		if aim is BuddhistIntention.HARMFUL:
			return EngineAssessment(
				verdict=BuddhistMoralValue.UNSKILLFUL,
				branch_id="harmful_ultimate_aim_sufficient_subset",
				explanation=(
					"The supplied premises report a HARMFUL ultimate aim. That aim is "
					"unskillful in its own right; the remaining premises cannot make "
					"it skillful."
				),
				decisive_premises=(BUDDHIST_INTENTION.key,),
				considered_premises=(BUDDHIST_INTENTION.key,),
				sources=_AIM_SOURCES,
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		act_intention = supplied.get(BUDDHIST_ACT_INTENTION.key)
		harmful_feature = (
			supplied.get(BUDDHIST_LIKELY_HARM.key) is True
			or supplied.get(BUDDHIST_PRECEPT_RELATION.key) is BuddhistPreceptRelation.BROKEN
		)
		if act_intention is BuddhistActIntention.DELIBERATE and harmful_feature:
			return EngineAssessment(
				verdict=BuddhistMoralValue.UNSKILLFUL,
				branch_id="deliberate_act_intention_sufficient_subset",
				explanation=(
					"The supplied premises report a DELIBERATE harmful or "
					"precept-breaking act-intention. That is the kammic core in this "
					"reading, so the remaining premises cannot make the act skillful."
				),
				decisive_premises=(BUDDHIST_ACT_INTENTION.key,),
				considered_premises=(BUDDHIST_ACT_INTENTION.key,),
				sources=_ACT_INTENTION_SOURCES,
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		# A missing act-intention is not a non-harmful act-intention. The full
		# rule treats NOT_REPORTED as unknown, so a case that supplies no
		# act-intention cannot be concluded SKILLFUL here without contradicting
		# the branch logic. The root and harm facts do not settle what the
		# agent deliberately did.
		return None


__all__ = [
	"BUDDHIST_ACT_INTENTION",
	"BUDDHIST_BRAHMAVIHARA",
	"BUDDHIST_CONTRACT",
	"BUDDHIST_INTENTION",
	"BUDDHIST_LIKELY_HARM",
	"BUDDHIST_MENTAL_ROOT",
	"BUDDHIST_PRECEPT_RELATION",
	"BuddhistActIntention",
	"BuddhistBrahmavihara",
	"BuddhistEngine",
	"BuddhistIntention",
	"BuddhistMentalRoot",
	"BuddhistMoralValue",
	"BuddhistPreceptRelation",
	"BuddhistPremises",
]
