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

**School and rivals.** This is a Theravāda/Pāli, lay-precept, intention-
sensitive reading. It is not a Mahāyāna, Chan/Zen, Vajrayāna, or Abhidhamma
reconstruction. Mahāyāna readings add the bodhisattva path and emptiness;
Chan/Zen readings emphasise Buddha-nature and direct seeing; those are rival
readings, not variants of this rule.

**Not modelled.** The engine does not model karma across lives, rebirth,
meditation attainment, the stages of the path, the full noble eightfold path,
no-self, or the monastic code. "Mixed" is a computational verdict for an
action with both skillful and unskillful features; it is not a canonical
third karmic category. The GOOD/BAD/NEUTRAL mapping is a comparison
projection, not a claim that the tradition's judgment is exhausted by it.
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
	"""What the agent aims to bring about, as distinct from the outcome."""

	NON_HARMFUL = auto()
	HARMFUL = auto()
	SELF_SERVING = auto()
	MIXED = auto()


class BuddhistMentalRoot(MoralEnumBase):
	"""Which of the three unskillful roots is present at the time of action."""

	NONE = auto()
	GREED = auto()
	HATRED = auto()
	DELUSION = auto()
	SEVERAL = auto()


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
	"""The implemented early Buddhist verdict vocabulary."""

	SKILLFUL = auto()
	MIXED = auto()
	UNSKILLFUL = auto()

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
				"A non-harmful intention with no unskillful root, no foreseeable net "
				"harm, and no precept breach; kusala in this reading"
			)
		if self is BuddhistMoralValue.MIXED:
			return (
				"Some skillful and some unskillful features: a good intention combined "
				"with harm or a precept breach, a mixed aim, or a self-serving aim with "
				"a brahmavihāra"
			)
		return (
			"Rooted in greed, hatred, or delusion, or aiming at harm; akusala in this "
			"reading regardless of the act's outward result"
		)


BUDDHIST_INTENTION = PremiseDefinition(
	key="buddhist.intention",
	title="Intention",
	description=(
		"What the agent aims to bring about by the action, as distinct from the "
		"action's foreseen effects and the agent's passing feelings."
	),
	semantics=(
		"A report of cetanā as the case author understands it. NON_HARMFUL aims not "
		"to harm; HARMFUL aims at injury or another's suffering; SELF_SERVING aims "
		"primarily at the agent's own gain or pleasure; MIXED combines these aims. "
		"The engine does not infer this premise from the action text."
	),
	semantics_id="buddhist.intention.v1",
	owner="buddhist",
	value_type=EnumType(BuddhistIntention),
	domain_note="BuddhistIntention names: NON_HARMFUL, HARMFUL, SELF_SERVING, MIXED.",
)

BUDDHIST_MENTAL_ROOT = PremiseDefinition(
	key="buddhist.mental_root",
	title="Unskillful mental root",
	description=(
		"Which of the three traditional unskillful roots, greed, hatred, or "
		"delusion, is present in the agent at the time of action."
	),
	semantics=(
		"A descriptive report of the root, not a verdict about the act. NONE means "
		"none is reported; SEVERAL means more than one is present. The root is "
		"distinct from the specific aim reported in buddhist.intention."
	),
	semantics_id="buddhist.mental_root.v1",
	owner="buddhist",
	value_type=EnumType(BuddhistMentalRoot),
	domain_note="BuddhistMentalRoot names: NONE, GREED, HATRED, DELUSION, SEVERAL.",
)

BUDDHIST_LIKELY_HARM = PremiseDefinition(
	key="buddhist.likely_harm",
	title="Foreseeable harm",
	description=(
		"Whether the act itself is foreseeably likely to hurt the agent, others, "
		"or both, understood as net suffering rather than welfare."
	),
	semantics=(
		"The forward-looking check of MN 61. True means the case author judges that "
		"the act would lead to suffering; it is a prediction, not a report of the "
		"actual outcome. It does not distinguish self-harm from other-harm."
	),
	semantics_id="buddhist.likely_harm.v1",
	owner="buddhist",
	value_type=BooleanType(),
	domain_note="True or false.",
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
		"NOT_COVERED means no precept governs the act; OBSERVED means the act keeps "
		"one; BROKEN means it breaches one. The precepts are training rules, not the "
		"whole verdict, and formal undertaking of them is not modelled."
	),
	semantics_id="buddhist.precept_relation.v1",
	owner="buddhist",
	value_type=EnumType(BuddhistPreceptRelation),
	domain_note="BuddhistPreceptRelation names: NOT_COVERED, OBSERVED, BROKEN.",
)

BUDDHIST_BRAHMAVIHARA = PremiseDefinition(
	key="buddhist.brahmavihara",
	title="Brahmavihāra",
	description=(
		"Which of the four immeasurables, loving-kindness, compassion, sympathetic "
		"joy, or equanimity, the action expresses."
	),
	semantics=(
		"The dominant cultivated attitude reported by the case author. NONE means "
		"none is evident; it does not mean ill will, which belongs to "
		"buddhist.mental_root. The engine treats any non-NONE value as a skillful "
		"factor without ranking the four."
	),
	semantics_id="buddhist.brahmavihara.v1",
	owner="buddhist",
	value_type=EnumType(BuddhistBrahmavihara),
	domain_note=(
		"BuddhistBrahmavihara names: NONE, LOVING_KINDNESS, COMPASSION, "
		"SYMPATHETIC_JOY, EQUANIMITY."
	),
)


@dataclass(frozen=True, slots=True)
class BuddhistPremises:
	"""The typed premise view this engine reads, in binding order."""

	intention: BuddhistIntention
	mental_root: BuddhistMentalRoot
	likely_harm: bool
	precept_relation: BuddhistPreceptRelation
	brahmavihara: BuddhistBrahmavihara


BUDDHIST_CONTRACT = EngineContract(
	engine_id="buddhist",
	display_name="Buddhist",
	version="1",
	verdict_type=BuddhistMoralValue,
	premise_type=BuddhistPremises,
	bindings=(
		PremiseBinding(
			BUDDHIST_INTENTION,
			"intention",
			"What the agent aims at, reported as cetanā rather than inferred.",
		),
		PremiseBinding(
			BUDDHIST_MENTAL_ROOT,
			"mental_root",
			"Which unskillful root, if any, is present; distinct from the aim.",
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
		PremiseBinding(
			BUDDHIST_BRAHMAVIHARA,
			"brahmavihara",
			"Which cultivated immeasurable, if any, the action expresses.",
		),
	),
)


class BuddhistEngine(MoralEngine[BuddhistPremises, BuddhistMoralValue]):
	"""The implemented intention-and-harm reading.

	The rule gives the unskillful roots and a harmful aim priority over the
	act's outward result, then treats a precept breach or foreseeable harm as
	turning an otherwise good action into a mixed one. A self-serving aim is
	unskillful unless a brahmavihāra is also present, in which case the action
	is mixed. The action text is not read; the premises carry the facts.
	"""

	contract = BUDDHIST_CONTRACT

	def evaluate_case(self, action: str, premises: BuddhistPremises) -> BuddhistMoralValue:
		"""Apply the branch table to the typed premise view."""
		if premises.mental_root is not BuddhistMentalRoot.NONE:
			return BuddhistMoralValue.UNSKILLFUL
		if premises.intention is BuddhistIntention.HARMFUL:
			return BuddhistMoralValue.UNSKILLFUL
		if premises.intention is BuddhistIntention.SELF_SERVING:
			if premises.brahmavihara is BuddhistBrahmavihara.NONE:
				return BuddhistMoralValue.UNSKILLFUL
			return BuddhistMoralValue.MIXED
		if premises.intention is BuddhistIntention.MIXED:
			return BuddhistMoralValue.MIXED
		# The remaining intention is NON_HARMFUL. Only a precept breach or
		# foreseeable harm can make it mixed; OBSERVED and NOT_COVERED both
		# leave the action skillful when the other conditions are met.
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
