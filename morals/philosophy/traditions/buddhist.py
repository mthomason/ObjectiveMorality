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

**The roots do the work.** Intention is the kammic core, but the moral quality
of an intention is fixed by its roots. Greed, hatred, and delusion are the
three unskillful roots (AN 3.65:5-24; MN 19:2-3), and the engine treats an
assessed root as decisive. A self-regarding aim is not itself a root. The
first pass treated SELF_SERVING as unskillful; this revision does not. Early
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
absence, and it will not call the act skillful on that basis. A harmful aim
or an assessed unskillful root remains decisive without the missing root
report.

**What MIXED means.** MIXED is a computational verdict, not a canonical third
karmic category. In this reading it marks one specific combination: an aim
that does not seek harm, an affirmative finding of no unskillful root, and a
foreseeable net harm or a precept breach. It no longer covers mixed motives or
a self-regarding aim; those are recorded by the premises and are not thereby
unskillful. A precept breach is an unskillful-making feature because the
precepts are training rules within the path (SN 45.8), not because the engine
treats the five precepts as a standalone calculus.

**Brahmavihāras.** The four immeasurables are positive factors (MN 7;
AN 3.65:42), but the first pass used one to soften a self-regarding aim. That
branch is not supported by the inspected texts and is removed: under this
reading a brahmavihāra does not override a root, a harmful aim, foreseeable
harm, or a precept breach, and its absence is not an unskillful factor. The
premise was therefore verdict-inert, and the second-pass binding was removed
rather than left as a dead input. ``BuddhistBrahmavihara`` and
``BUDDHIST_BRAHMAVIHARA`` remain public vocabulary, but the current contract
does not read them.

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

from ..base import MoralEnumBase
from ..contracts import (
	BooleanType,
	EngineContract,
	EnumType,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import MoralEngine
from ..values import MoralValue, PhilosophicalMoralValue


class BuddhistIntention(MoralEnumBase):
	"""What the agent primarily aims at, as distinct from the roots."""

	NON_HARMFUL = auto()
	HARMFUL = auto()
	SELF_REGARDING = auto()
	MIXED = auto()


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
	establish whether an unskillful root was present, so the rule cannot
	classify the act as skillful or unskillful.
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
				"harm, and no foreseeable net harm or precept breach is recorded; a "
				"self-regarding or mixed aim is not by itself unskillful"
			)
		if self is BuddhistMoralValue.MIXED:
			return (
				"The assessor affirms no unskillful root and the agent does not aim "
				"at harm, but the act is foreseeably harmful, breaks a lay precept, "
				"or both; the non-harmful aim and the unskillful-making feature are "
				"both recorded"
			)
		if self is BuddhistMoralValue.UNDETERMINED:
			return (
				"The case does not report which unskillful root, if any, was present; "
				"the engine will not treat missing information as established "
				"absence, so this is not a neutral verdict about the act"
			)
		return (
			"An unskillful root (greed, hatred, or delusion) is present, or the "
			"agent aims at harm; akusala in intention, whatever the act's outward "
			"result or accompanying attitude"
		)


BUDDHIST_INTENTION = PremiseDefinition(
	key="buddhist.intention",
	title="Intention",
	description=(
		"What the agent primarily aims to bring about by the action, as distinct "
		"from the action's foreseen effects and the agent's passing feelings."
	),
	semantics=(
		"A report of cetanā as the case author understands it. NON_HARMFUL aims "
		"primarily at others' welfare or at avoiding harm, not primarily at the "
		"agent's own gain; HARMFUL aims at injury or another's suffering; "
		"SELF_REGARDING aims primarily at the agent's own gain or pleasure, "
		"without aiming at harm; MIXED combines an other-regarding aim with a "
		"self-regarding aim, without aiming at harm. SELF_REGARDING names the "
		"beneficiary, not an unskillful root: if the aim is grasping or craving, "
		"report GREED in buddhist.mental_root. The engine does not infer this "
		"premise from the action text."
	),
	semantics_id="buddhist.intention.v2",
	owner="buddhist",
	value_type=EnumType(BuddhistIntention),
	domain_note=("BuddhistIntention names: NON_HARMFUL, HARMFUL, SELF_REGARDING, MIXED."),
	version="2",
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
		"the harm prediction, not the judgment that the aim is unskillful."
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
		"the path (SN 45.8; DN 31), so a breach prevents a clean SKILLFUL verdict "
		"but does not by itself settle the all-things-considered judgment. Formal "
		"undertaking of the precepts is not modelled."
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
		"an unskillful root, a harmful aim, foreseeable harm, or a precept breach, "
		"and its absence is not an unskillful factor. The premise was "
		"verdict-inert, so the current engine contract does not bind it. The "
		"engine does not rank the four."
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
	mental_root: BuddhistMentalRoot
	likely_harm: bool
	precept_relation: BuddhistPreceptRelation


BUDDHIST_CONTRACT = EngineContract(
	engine_id="buddhist",
	display_name="Buddhist",
	version="3",
	verdict_type=BuddhistMoralValue,
	premise_type=BuddhistPremises,
	bindings=(
		PremiseBinding(
			BUDDHIST_INTENTION,
			"intention",
			"What the agent primarily aims at, reported as cetanā rather than inferred.",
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


class BuddhistEngine(MoralEngine[BuddhistPremises, BuddhistMoralValue]):
	"""The implemented root-and-intention reading.

	The unskillful roots are the primary akusala-making factor. A harmful aim
	is unskillful in its own right. The remaining aims, including a
	self-regarding aim, are not unskillful merely because of their direction;
	a foreseeable harm or a precept breach prevents a clean SKILLFUL verdict
	but does not override the aim. NONE is an affirmative finding of no
	unskillful root; NOT_REPORTED is missing information and yields
	UNDETERMINED after the decisive root and harmful-aim branches. The action
	text is not read; the premises carry the facts.
	"""

	contract = BUDDHIST_CONTRACT

	def evaluate_case(self, action: str, premises: BuddhistPremises) -> BuddhistMoralValue:
		"""Apply the branch table to the typed premise view."""
		# An assessed unskillful root is the primary akusala-making factor. A
		# self-regarding aim is not itself a root; if the aim is grasping,
		# the case author reports greed in buddhist.mental_root.
		if premises.mental_root in _UNWHOLESOME_ROOTS:
			return BuddhistMoralValue.UNSKILLFUL
		# Aiming at injury is unskillful in its own right, whether or not a
		# root is separately reported (MN 19:2.3-2.6; MN 41:10.3).
		if premises.intention is BuddhistIntention.HARMFUL:
			return BuddhistMoralValue.UNSKILLFUL
		# An unreported root is not an absence. The engine cannot affirm the
		# "no unskillful root" clause that SKILLFUL and MIXED both require, so
		# it declines to classify the act at all.
		if premises.mental_root is BuddhistMentalRoot.NOT_REPORTED:
			return BuddhistMoralValue.UNDETERMINED
		# The remaining aims (NON_HARMFUL, SELF_REGARDING, MIXED) do not seek
		# harm. A foreseeable harm or a precept breach makes the act mixed,
		# but a self-regarding aim without either is not unskillful.
		if premises.likely_harm or premises.precept_relation is BuddhistPreceptRelation.BROKEN:
			return BuddhistMoralValue.MIXED
		return BuddhistMoralValue.SKILLFUL


__all__ = [
	"BUDDHIST_BRAHMAVIHARA",
	"BUDDHIST_CONTRACT",
	"BUDDHIST_INTENTION",
	"BUDDHIST_LIKELY_HARM",
	"BUDDHIST_MENTAL_ROOT",
	"BUDDHIST_PRECEPT_RELATION",
	"BuddhistBrahmavihara",
	"BuddhistEngine",
	"BuddhistIntention",
	"BuddhistMentalRoot",
	"BuddhistMoralValue",
	"BuddhistPreceptRelation",
	"BuddhistPremises",
]
