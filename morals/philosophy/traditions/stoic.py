#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Stoic ethics: the virtuous use of indifferents.

This engine implements a mainstream Stoic reading with Chrysippus in the
background and Epictetus and Marcus Aurelius as the practical sources. Virtue
is the only good. Health, wealth, reputation, pleasure, life, and their
opposites are preferred or dispreferred indifferents, not goods. The engine
judges the agent's use of an indifferent, not the outcome.

It distinguishes a right action (katorthōma) from an appropriate action
(kathēkon) that fits nature but is not yet virtuous. A fitting selection with
reservation is a right action only when the case also reports the sage's
perfected understanding; otherwise it is an appropriate action. The engine
does not certify sagehood, and it refuses to treat an event outside the
agent's control as virtuous. The rule does not read success, utility, or
flourishing: a preferred outcome never makes an action right.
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


class StoicMoralValue(PhilosophicalMoralValue):
	"""What the implemented Stoic rule can conclude about one action."""

	RIGHT_ACTION = auto()
	APPROPRIATE_ACTION = auto()
	WRONG_ACTION = auto()
	OUTSIDE_CONTROL = auto()

	def to_core(self) -> MoralValue:
		"""Project the Stoic verdict onto the shared comparison scale."""
		if self is StoicMoralValue.RIGHT_ACTION:
			return MoralValue.GOOD
		if self is StoicMoralValue.WRONG_ACTION:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Return a one-sentence public gloss for this verdict."""
		if self is StoicMoralValue.RIGHT_ACTION:
			return (
				"A right action (katorthōma): the agent uses the indifferent "
				"correctly, with reservation, from the sage's perfect understanding, "
				"and with due concern for others"
			)
		if self is StoicMoralValue.APPROPRIATE_ACTION:
			return (
				"An appropriate action (kathēkon) that fits nature but is not "
				"yet a virtuous right action: the report lacks reservation or the "
				"sage's perfect understanding"
			)
		if self is StoicMoralValue.WRONG_ACTION:
			return "A wrong action (hamartēma): false valuation, passion, or injustice"
		return "Outside the agent's control; not thereby virtuous or vicious"


class StoicValueJudgment(MoralEnumBase):
	"""How the agent values the indifferent at stake."""

	CORRECT = auto()
	FALSE = auto()


class StoicSelection(MoralEnumBase):
	"""What the action selects among preferred and dispreferred indifferents."""

	PREFERRED_ACCORDING_TO_NATURE = auto()
	DISPREFERRED_FOR_VIRTUE = auto()
	DISPREFERRED_WITHOUT_VIRTUE = auto()


class StoicConcern(MoralEnumBase):
	"""The scope of the agent's concern relative to affected people."""

	NO_OTHERS_AFFECTED = auto()
	INCLUDES_ALL_AFFECTED = auto()
	EXCLUDES_SOME_AFFECTED = auto()


ACTION_WITHIN_CONTROL = PremiseDefinition(
	key="stoic.action_within_control",
	title="Action within the agent's control",
	description=(
		"Whether the item assessed is the agent's own act of assent or choice, "
		"rather than an external event, bodily state, or outcome."
	),
	semantics=(
		"True when the action is within the sphere of the agent's volition "
		"(prohairesis). It does not ask whether the outcome is up to the agent: "
		"a virtuous action can have an outcome outside the agent's control."
	),
	semantics_id="stoic.action_within_control.v1",
	owner="stoic",
	value_type=BooleanType(),
	domain_note="True for the agent's own act; false for an external event or outcome.",
)

VALUE_JUDGMENT = PremiseDefinition(
	key="stoic.value_judgment",
	title="Value judgment about the indifferent",
	description=(
		"Whether the agent treats the indifferent at stake as indifferent or as itself good or bad."
	),
	semantics=(
		"CORRECT when the agent judges health, wealth, reputation, life, and the "
		"like to be neither good nor bad but only preferred or dispreferred. "
		"FALSE when the agent judges such an indifferent itself to be good or "
		"bad, which is the cognitive core of a Stoic passion."
	),
	semantics_id="stoic.value_judgment.v1",
	owner="stoic",
	value_type=EnumType(StoicValueJudgment),
	domain_note="CORRECT or FALSE.",
)

SELECTION = PremiseDefinition(
	key="stoic.selection",
	title="Selection among indifferents",
	description="What the action selects among preferred and dispreferred indifferents.",
	semantics=(
		"PREFERRED_ACCORDING_TO_NATURE selects a preferred indifferent such as "
		"health, property, or reputation. DISPREFERRED_FOR_VIRTUE accepts a "
		"dispreferred indifferent because virtue or justice requires it. "
		"DISPREFERRED_WITHOUT_VIRTUE accepts a dispreferred indifferent without "
		"a virtuous reason."
	),
	semantics_id="stoic.selection.v1",
	owner="stoic",
	value_type=EnumType(StoicSelection),
	domain_note=(
		"PREFERRED_ACCORDING_TO_NATURE, DISPREFERRED_FOR_VIRTUE, or DISPREFERRED_WITHOUT_VIRTUE."
	),
)

RESERVATION = PremiseDefinition(
	key="stoic.reservation",
	title="Selection with reservation",
	description=(
		"Whether the agent selects the indifferent with reservation "
		"(hupexairesis), not staking happiness on the outcome."
	),
	semantics=(
		"True when the agent pursues or accepts the indifferent without treating "
		"its attainment or loss as good or bad for happiness. The Stoic sage "
		"selects preferred indifferents with this reservation."
	),
	semantics_id="stoic.reservation.v1",
	owner="stoic",
	value_type=BooleanType(),
	domain_note="True when the selection is made with reservation.",
)

PERFECT_UNDERSTANDING = PremiseDefinition(
	key="stoic.perfect_understanding",
	title="The sage's perfect understanding",
	description=(
		"Whether the agent acts from the perfected practical understanding that "
		"Stoicism attributes to the sage."
	),
	semantics=(
		"True when the action flows from the sage's perfected reason and knowledge "
		"of what is good, bad, and indifferent, so that the fitting selection is a "
		"right action (katorthōma). False when the agent is a progressor who judges "
		"and selects correctly on this occasion without the sage's stable "
		"understanding; the act is then an appropriate action (kathēkon), not a "
		"katorthōma. The premise is a case-author report about the agent's "
		"understanding, not a claim the engine can verify: katorthōma is the act of "
		"the wise person, done from understanding (Kamtekar 2025, section 2.1, "
		"citing Arius Didymus 8; Vogt 2024, section 4.1)."
	),
	semantics_id="stoic.perfect_understanding.v1",
	owner="stoic",
	value_type=BooleanType(),
	domain_note="True for the sage's perfected understanding; false for a progressor.",
)

CONCERN = PremiseDefinition(
	key="stoic.concern",
	title="Scope of concern for affected people",
	description="Whether the agent's concern extends to the people affected by the action.",
	semantics=(
		"NO_OTHERS_AFFECTED when no one else's interests are at stake. "
		"INCLUDES_ALL_AFFECTED when the agent's concern extends to everyone "
		"affected. EXCLUDES_SOME_AFFECTED when at least one affected person lies "
		"outside the agent's concern; this is the action-level failure of "
		"oikeiosis and justice."
	),
	semantics_id="stoic.concern.v1",
	owner="stoic",
	value_type=EnumType(StoicConcern),
	domain_note=("NO_OTHERS_AFFECTED, INCLUDES_ALL_AFFECTED, or EXCLUDES_SOME_AFFECTED."),
)

STOIC_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	ACTION_WITHIN_CONTROL,
	VALUE_JUDGMENT,
	SELECTION,
	RESERVATION,
	PERFECT_UNDERSTANDING,
	CONCERN,
)


@dataclass(frozen=True, slots=True)
class StoicPremises:
	"""The six facts this engine reads, in binding order."""

	action_within_control: bool
	value_judgment: StoicValueJudgment
	selection: StoicSelection
	reservation: bool
	perfect_understanding: bool
	concern: StoicConcern


STOIC_CONTRACT = EngineContract(
	engine_id="stoic",
	display_name="Stoic",
	version="2",
	verdict_type=StoicMoralValue,
	premise_type=StoicPremises,
	bindings=(
		PremiseBinding(
			ACTION_WITHIN_CONTROL,
			"action_within_control",
			"Whether the item assessed is the agent's own act of assent or choice.",
		),
		PremiseBinding(
			VALUE_JUDGMENT,
			"value_judgment",
			"Whether the agent treats the indifferent as indifferent or as good or bad.",
		),
		PremiseBinding(
			SELECTION,
			"selection",
			"What the action selects among preferred and dispreferred indifferents.",
		),
		PremiseBinding(
			RESERVATION,
			"reservation",
			"Whether the agent selects the indifferent with reservation.",
		),
		PremiseBinding(
			PERFECT_UNDERSTANDING,
			"perfect_understanding",
			"Whether the agent acts from the sage's perfected practical understanding.",
		),
		PremiseBinding(
			CONCERN,
			"concern",
			"Whether the agent's concern extends to everyone affected.",
		),
	),
)


class StoicEngine(MoralEngine[StoicPremises, StoicMoralValue]):
	"""Judge the agent's use of an indifferent, not the outcome.

	The rule follows Epictetus's dichotomy of control and the Stoic distinction
	between an appropriate action and a right action. A false value judgment,
	injustice toward an affected person, or a contrary-to-nature sacrifice is a
	wrong action. A fitting selection is a right action only when it is made
	with reservation and the case reports the sage's perfect understanding.
	Otherwise it is an appropriate action. The engine does not certify the
	agent's sagehood; it reads the case author's report.
	"""

	contract = STOIC_CONTRACT

	def evaluate_case(self, action: str, premises: StoicPremises) -> StoicMoralValue:
		"""Apply the Stoic rule to one typed premise view."""
		if not premises.action_within_control:
			return StoicMoralValue.OUTSIDE_CONTROL
		if premises.value_judgment is StoicValueJudgment.FALSE:
			return StoicMoralValue.WRONG_ACTION
		if premises.concern is StoicConcern.EXCLUDES_SOME_AFFECTED:
			return StoicMoralValue.WRONG_ACTION
		if premises.selection is StoicSelection.DISPREFERRED_WITHOUT_VIRTUE:
			return StoicMoralValue.WRONG_ACTION
		if premises.reservation and premises.perfect_understanding:
			return StoicMoralValue.RIGHT_ACTION
		return StoicMoralValue.APPROPRIATE_ACTION


__all__ = [
	"ACTION_WITHIN_CONTROL",
	"CONCERN",
	"PERFECT_UNDERSTANDING",
	"RESERVATION",
	"SELECTION",
	"STOIC_CONTRACT",
	"STOIC_PREMISE_DEFINITIONS",
	"StoicConcern",
	"StoicEngine",
	"StoicMoralValue",
	"StoicPremises",
	"StoicSelection",
	"StoicValueJudgment",
	"VALUE_JUDGMENT",
]
