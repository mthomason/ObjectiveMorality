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
does not certify sagehood. The rule does not read success, utility, or
flourishing: a preferred outcome never makes an action right.

An event outside the agent's control is not a moral verdict. The
``OUTSIDE_CONTROL`` member reports that the question of a virtuous use of an
indifferent does not arise for that event, and its judgment status is
``INAPPLICABLE``. It is not a third moral grade beside right and wrong. An
appropriate action is a fitting act, so it projects to the shared ``GOOD``
comparison value even though the tradition-specific verdict reserves
``RIGHT_ACTION`` for the sage's act.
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
from ..values import JudgmentStatus, MoralValue, PhilosophicalMoralValue


class StoicMoralValue(PhilosophicalMoralValue):
	"""What the implemented Stoic rule can conclude about one action."""

	RIGHT_ACTION = auto()
	APPROPRIATE_ACTION = auto()
	WRONG_ACTION = auto()
	OUTSIDE_CONTROL = auto()

	def to_core(self) -> MoralValue:
		"""Project the Stoic verdict onto the shared comparison scale.

		``RIGHT_ACTION`` and ``APPROPRIATE_ACTION`` both project to GOOD: an
		appropriate action is a fitting act, not a morally indifferent one, and
		the tradition-specific verdict carries the distinction from the sage's
		right action. ``OUTSIDE_CONTROL`` reports that the moral question does
		not arise, so its NEUTRAL projection is not a moral grade.
		"""
		if self is StoicMoralValue.RIGHT_ACTION:
			return MoralValue.GOOD
		if self is StoicMoralValue.APPROPRIATE_ACTION:
			return MoralValue.GOOD
		if self is StoicMoralValue.WRONG_ACTION:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def judgment_status(self) -> JudgmentStatus:
		"""Classify an outside-control finding as inapplicable, not a verdict."""
		if self is StoicMoralValue.OUTSIDE_CONTROL:
			return JudgmentStatus.INAPPLICABLE
		return JudgmentStatus.DETERMINATE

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
				"An appropriate action (kathēkon) that fits nature and is morally "
				"good, but falls short of the sage's right action (katorthōma): the "
				"report lacks reservation or the sage's perfect understanding"
			)
		if self is StoicMoralValue.WRONG_ACTION:
			return "A wrong action (hamartēma): false valuation, passion, or injustice"
		return (
			"An event outside the agent's control; the question of a virtuous use of "
			"an indifferent does not arise, so this is not a moral verdict"
		)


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
	version="3",
	verdict_type=StoicMoralValue,
	premise_type=StoicPremises,
	evaluand="the agent's use of an indifferent",
	question=(
		"Does the agent use the indifferent at stake virtuously, with correct "
		"valuation, a fitting selection, reservation, and concern for everyone "
		"affected?"
	),
	interpretation_id="stoic.dichotomy-of-control-katorthoma.v3",
	maturity="defensible",
	public_sources=(
		"Epictetus, Discourses, with the Encheiridion and Fragments, trans. George Long (1888)",
		"Marcus Aurelius, The Thoughts of Marcus Aurelius Antoninus, trans. George Long (1862)",
		"Marion Durand, 'Stoicism', Stanford Encyclopedia of Philosophy (2023)",
		"Rachana Kamtekar, 'Marcus Aurelius', Stanford Encyclopedia of Philosophy, rev. 2025",
		"Margaret Graver, 'Epictetus', Stanford Encyclopedia of Philosophy, rev. 2025",
		"Katja Vogt, 'Seneca', Stanford Encyclopedia of Philosophy, rev. 2024",
	),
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


_CONSIDERED_PREMISES: tuple[str, ...] = (
	ACTION_WITHIN_CONTROL.key,
	VALUE_JUDGMENT.key,
	SELECTION.key,
	RESERVATION.key,
	PERFECT_UNDERSTANDING.key,
	CONCERN.key,
)


class StoicEngine(MoralEngine[StoicPremises, StoicMoralValue]):
	"""Judge the agent's use of an indifferent, not the outcome.

	The rule follows Epictetus's dichotomy of control and the Stoic distinction
	between an appropriate action and a right action. A false value judgment,
	injustice toward an affected person, or a contrary-to-nature sacrifice is a
	wrong action. A fitting selection is a right action only when it is made
	with reservation and the case reports the sage's perfect understanding.
	Otherwise it is an appropriate action. An event outside the agent's control
	is reported as inapplicable: the rule assesses the agent's use of an
	indifferent, and there is no such use to assess. The engine does not
	certify the agent's sagehood; it reads the case author's report.
	"""

	contract = STOIC_CONTRACT

	def assess_case(self, action: str, premises: StoicPremises) -> EngineAssessment:
		"""Apply the Stoic rule and explain the branch taken."""
		if not premises.action_within_control:
			return EngineAssessment(
				verdict=StoicMoralValue.OUTSIDE_CONTROL,
				branch_id="event_outside_control",
				explanation=(
					"The item assessed is an external event, bodily state, or outcome "
					"rather than the agent's own act of assent or choice. The question "
					"of a virtuous or vicious use of an indifferent does not arise, so "
					"the engine reports inapplicability rather than a moral verdict."
				),
				decisive_premises=(ACTION_WITHIN_CONTROL.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Epictetus, Encheiridion 1 (trans. Long)",),
				limitations=(
					"The control premise is supplied by the case author; the engine "
					"has no causal model and does not infer control from the action "
					"text.",
				),
			)
		if premises.value_judgment is StoicValueJudgment.FALSE:
			return EngineAssessment(
				verdict=StoicMoralValue.WRONG_ACTION,
				branch_id="false_value_judgment",
				explanation=(
					"The action is within the agent's control, but the agent judges the "
					"indifferent at stake to be itself good or bad. That false value "
					"judgment is the cognitive core of a Stoic passion, so the action is "
					"wrong regardless of the selection's outcome."
				),
				decisive_premises=(ACTION_WITHIN_CONTROL.key, VALUE_JUDGMENT.key),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Durand, 'Stoicism', SEP §4.7; Graver, 'Epictetus', SEP §4.5",),
				limitations=(
					"The premise collapses the passion genera and pre-emotions into one "
					"supplied judgment.",
				),
			)
		if premises.concern is StoicConcern.EXCLUDES_SOME_AFFECTED:
			return EngineAssessment(
				verdict=StoicMoralValue.WRONG_ACTION,
				branch_id="concern_excludes_affected",
				explanation=(
					"The action is within the agent's control and the valuation is "
					"correct, but at least one affected person lies outside the agent's "
					"concern. That failure of oikeiosis is an action-level injustice."
				),
				decisive_premises=(ACTION_WITHIN_CONTROL.key, CONCERN.key),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Durand, 'Stoicism', SEP §§4.5-4.6; Kamtekar, 'Marcus Aurelius', SEP §3",),
				limitations=(
					"Concern is a three-member action-level premise; the engine does not "
					"model the developmental stages of oikeiosis.",
				),
			)
		if premises.selection is StoicSelection.DISPREFERRED_WITHOUT_VIRTUE:
			return EngineAssessment(
				verdict=StoicMoralValue.WRONG_ACTION,
				branch_id="dispreferred_selection_without_virtue",
				explanation=(
					"The action accepts a dispreferred indifferent without a virtuous "
					"reason. A fitting selection follows nature or accepts a "
					"dispreferred indifferent for virtue; this one does neither."
				),
				decisive_premises=(ACTION_WITHIN_CONTROL.key, SELECTION.key),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Durand, 'Stoicism', SEP §§4.3-4.4",),
				limitations=(
					"A single selection value cannot represent a trade-off among "
					"several indifferents.",
				),
			)
		if premises.reservation and premises.perfect_understanding:
			return EngineAssessment(
				verdict=StoicMoralValue.RIGHT_ACTION,
				branch_id="right_action_from_understanding",
				explanation=(
					"The selection fits nature and is made with reservation, and the "
					"case reports the sage's perfected understanding. On that report "
					"the fitting act is a right action (katorthōma), not merely an "
					"appropriate one."
				),
				decisive_premises=(
					ACTION_WITHIN_CONTROL.key,
					RESERVATION.key,
					PERFECT_UNDERSTANDING.key,
				),
				considered_premises=_CONSIDERED_PREMISES,
				sources=(
					"Kamtekar, 'Marcus Aurelius', SEP §2.1 (citing Arius Didymus 8); "
					"Vogt, 'Seneca', SEP §4.1",
				),
				limitations=(
					"The engine cannot verify the sagehood report; a progressor can "
					"receive RIGHT_ACTION if the report is wrong.",
				),
			)
		if not premises.reservation:
			return EngineAssessment(
				verdict=StoicMoralValue.APPROPRIATE_ACTION,
				branch_id="appropriate_action_without_reservation",
				explanation=(
					"The selection fits nature and no wrong-making premise is present, "
					"but the agent selects the indifferent without reservation, staking "
					"happiness on its attainment or loss. The act is appropriate "
					"(kathēkon), not a right action (katorthōma)."
				),
				decisive_premises=(ACTION_WITHIN_CONTROL.key, RESERVATION.key),
				considered_premises=_CONSIDERED_PREMISES,
				sources=(
					"Epictetus, Discourses 2.5.1, 2.5.6 (trans. Long); Durand, 'Stoicism', SEP §4.4",
				),
				limitations=(
					"The reservation premise is a supplied report, not a measured "
					"psychological state.",
				),
			)
		return EngineAssessment(
			verdict=StoicMoralValue.APPROPRIATE_ACTION,
			branch_id="appropriate_action_without_perfect_understanding",
			explanation=(
				"The selection fits nature and is made with reservation, and no "
				"wrong-making premise is present, but the case does not report the "
				"sage's perfected understanding. A progressor's fitting act is an "
				"appropriate action (kathēkon), not a right action (katorthōma)."
			),
			decisive_premises=(ACTION_WITHIN_CONTROL.key, PERFECT_UNDERSTANDING.key),
			considered_premises=_CONSIDERED_PREMISES,
			sources=(
				"Kamtekar, 'Marcus Aurelius', SEP §2.1 (citing Arius Didymus 8); "
				"Vogt, 'Seneca', SEP §4.1",
			),
			limitations=(
				"Perfect understanding is a supplied boolean; the engine cannot "
				"certify the agent's sagehood.",
			),
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""Return a verdict fixed by a decisive early branch, if supplied.

		An outside-control finding decides the case on its own. Once control is
		affirmed, a false value judgment, an excluded affected person, or a
		contrary-to-nature selection is decisive; the remaining premises cannot
		rescue the action. A right or appropriate verdict needs the full view.
		"""
		if supplied.get(ACTION_WITHIN_CONTROL.key) is False:
			return EngineAssessment(
				verdict=StoicMoralValue.OUTSIDE_CONTROL,
				branch_id="event_outside_control_sufficient_subset",
				explanation=(
					"The supplied control premise says the item assessed is not the "
					"agent's own act. The Stoic question of a virtuous use of an "
					"indifferent therefore does not arise, and the remaining premises "
					"are not needed."
				),
				decisive_premises=(ACTION_WITHIN_CONTROL.key,),
				considered_premises=(ACTION_WITHIN_CONTROL.key,),
				sources=("Epictetus, Encheiridion 1 (trans. Long)",),
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		if supplied.get(ACTION_WITHIN_CONTROL.key) is not True:
			return None
		if supplied.get(VALUE_JUDGMENT.key) is StoicValueJudgment.FALSE:
			return EngineAssessment(
				verdict=StoicMoralValue.WRONG_ACTION,
				branch_id="false_value_judgment_sufficient_subset",
				explanation=(
					"The action is supplied as within the agent's control, and the "
					"supplied value judgment is false. That passion is wrong-making "
					"whatever the selection, reservation, understanding, or concern."
				),
				decisive_premises=(ACTION_WITHIN_CONTROL.key, VALUE_JUDGMENT.key),
				considered_premises=(ACTION_WITHIN_CONTROL.key, VALUE_JUDGMENT.key),
				sources=("Durand, 'Stoicism', SEP §4.7",),
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		if supplied.get(CONCERN.key) is StoicConcern.EXCLUDES_SOME_AFFECTED:
			return EngineAssessment(
				verdict=StoicMoralValue.WRONG_ACTION,
				branch_id="concern_excludes_affected_sufficient_subset",
				explanation=(
					"The action is supplied as within the agent's control, and the "
					"supplied concern excludes an affected person. That injustice is "
					"wrong-making whatever the remaining premises."
				),
				decisive_premises=(ACTION_WITHIN_CONTROL.key, CONCERN.key),
				considered_premises=(ACTION_WITHIN_CONTROL.key, CONCERN.key),
				sources=("Durand, 'Stoicism', SEP §§4.5-4.6",),
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		if supplied.get(SELECTION.key) is StoicSelection.DISPREFERRED_WITHOUT_VIRTUE:
			return EngineAssessment(
				verdict=StoicMoralValue.WRONG_ACTION,
				branch_id="dispreferred_selection_sufficient_subset",
				explanation=(
					"The action is supplied as within the agent's control, and the "
					"supplied selection accepts a dispreferred indifferent without a "
					"virtuous reason. That is wrong-making whatever the remaining "
					"premises."
				),
				decisive_premises=(ACTION_WITHIN_CONTROL.key, SELECTION.key),
				considered_premises=(ACTION_WITHIN_CONTROL.key, SELECTION.key),
				sources=("Durand, 'Stoicism', SEP §§4.3-4.4",),
				limitations=("The remaining premises were not supplied and were not assessed.",),
			)
		return None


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
