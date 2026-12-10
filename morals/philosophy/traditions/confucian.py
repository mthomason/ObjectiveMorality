# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The Confucian engine: a role-and-cultivation reading of the Analects.

The implemented reading treats an action as exemplary when it is moved by
humane concern (ren), carried in the ritual and role form appropriate to the
relation (li), chosen for rightness rather than advantage (yi), honors filial
and elder obligations where they bear on the case (xiao), and, where kin and
non-kin claims genuinely compete, orders care toward kin before strangers
(graded love).

The synthesis is centered on the Analects. Mencius supplies the account of
graded love and its extension outward; Xunzi supplies the emphasis on ritual
formation. The engine does not implement the Mohist rival of equal care, the
Mencian doctrine of innate sprouts as a causal mechanism, the Xunzian claim
that human nature is bad, or the Neo-Confucian metaphysics of pattern (li 理)
and vital energy (qi 氣). It judges one action-context through supplied
premises; it does not model a whole life of cultivation.

Every premise is an input the case author supplies, not a conclusion the
engine derives. ``humane_concern`` and ``rightness_over_advantage`` record
the agent's governing motive; ``ritual_fit`` records the fit of the outward
form; ``filial_conduct`` and ``care_order`` record the relational shape of
the action. The rule then applies the declared reading.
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


class ConfucianMoralValue(PhilosophicalMoralValue):
	"""What the implemented role-and-cultivation reading can conclude."""

	EXEMPLARY = auto()
	RITUALISTIC = auto()
	UNREFINED = auto()
	PETTY = auto()
	UNFILIAL = auto()
	UNGRADED_CARE = auto()
	UNFORMED = auto()

	def to_core(self) -> MoralValue:
		"""Project the tradition's verdict onto the shared comparison scale.

		The projection is coarse on purpose. ``PETTY`` and ``UNFILIAL`` name
		clear failures. The remaining verdicts name ways of falling short of
		the exemplary person without asserting that the action harms anyone,
		so they project to NEUTRAL rather than to BAD.
		"""
		if self is ConfucianMoralValue.EXEMPLARY:
			return MoralValue.GOOD
		if self is ConfucianMoralValue.PETTY:
			return MoralValue.BAD
		if self is ConfucianMoralValue.UNFILIAL:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Return a one-sentence public gloss for this verdict."""
		if self is ConfucianMoralValue.EXEMPLARY:
			return "Acts with humane concern, ritual and role fit, and rightness over advantage"
		if self is ConfucianMoralValue.RITUALISTIC:
			return "Keeps the ritual and role form but lacks humane concern"
		if self is ConfucianMoralValue.UNREFINED:
			return "Acts with humane concern and rightness but without the fitting ritual form"
		if self is ConfucianMoralValue.PETTY:
			return "Chooses advantage over rightness"
		if self is ConfucianMoralValue.UNFILIAL:
			return "Fails the filial and elder obligations that root the tradition's ethics"
		if self is ConfucianMoralValue.UNGRADED_CARE:
			return "Extends care without the graded priority of kin that the implemented reading requires"
		return "Aims at rightness but is neither humane nor ritually formed"


class FilialConduct(MoralEnumBase):
	"""How an action treats the agent's obligations to parents and elders."""

	HONORED = auto()
	VIOLATED = auto()
	NOT_AT_ISSUE = auto()


class CareOrder(MoralEnumBase):
	"""How an action orders care among kin and non-kin when claims compete.

	``NOT_AT_ISSUE`` is the honest label for a case in which no kin claim
	competes with a non-kin claim, such as saving one of two strangers. The
	order of care is not a failure there because there is no kin priority to
	honor or invert.
	"""

	KIN_FIRST = auto()
	EQUAL_CARE = auto()
	KIN_LAST = auto()
	NOT_AT_ISSUE = auto()


HUMANE_CONCERN = PremiseDefinition(
	key="confucian.humane_concern",
	title="Humane concern",
	description="Whether the action is moved by concern for the good of the person affected.",
	semantics=(
		"True when the agent acts from care for the affected person's good, the "
		"affective core the Analects calls ren (4.3, 6.30, 12.22). False when "
		"the action is performed only for appearance, obedience, or advantage. "
		"This is a premise about the agent's motive, not a conclusion that the "
		"act is ren."
	),
	semantics_id="confucian.humane_concern.v1",
	owner="confucian",
	value_type=BooleanType(),
	domain_note="True or false.",
)


RITUAL_FIT = PremiseDefinition(
	key="confucian.ritual_fit",
	title="Ritual and role fit",
	description="Whether the action's form and manner fit the agent's role and the occasion.",
	semantics=(
		"True when the outward conduct follows the li appropriate to the "
		"relation and occasion, including the reverence or grief the occasion "
		"calls for (Analects 3.3, 3.26, 12.1). False when the form is absent, "
		"misplaced, or merely decorative (17.11). The premise records the fit of "
		"form; humane motive is recorded separately."
	),
	semantics_id="confucian.ritual_fit.v1",
	owner="confucian",
	value_type=BooleanType(),
	domain_note="True or false.",
)


RIGHTNESS_OVER_ADVANTAGE = PremiseDefinition(
	key="confucian.rightness_over_advantage",
	title="Rightness over advantage",
	description="Whether the action is chosen because it is fitting, not because it is advantageous.",
	semantics=(
		"True when the agent's governing reason is yi, the fitting course for "
		"this relation and situation, rather than gain (li 利). The Analects "
		"contrasts the junzi, who understands yi, with the petty person, who "
		"understands advantage (4.16); Mencius 6A10 chooses righteousness over "
		"life. The premise records the agent's reason, not an independent "
		"verdict that the act is right."
	),
	semantics_id="confucian.rightness_over_advantage.v1",
	owner="confucian",
	value_type=BooleanType(),
	domain_note="True or false.",
)


FILIAL_CONDUCT = PremiseDefinition(
	key="confucian.filial_conduct",
	title="Filial conduct",
	description=(
		"How the action treats the agent's obligations to parents and elders "
		"where the case raises them."
	),
	semantics=(
		"HONORED when the action gives parents and elders the reverence and "
		"care that xiao requires in this situation (Analects 1.2, 2.5-2.8, "
		"4.18-4.21; Mencius 4A27, 7A15); VIOLATED when it disregards or "
		"dishonors them; NOT_AT_ISSUE when no parental or elder obligation "
		"bears on the case. This is the engine's declared operationalization of "
		"a thick virtue; the case author must judge it, and the public page "
		"states the limitation."
	),
	semantics_id="confucian.filial_conduct.v1",
	owner="confucian",
	value_type=EnumType(FilialConduct),
	domain_note="HONORED, VIOLATED, or NOT_AT_ISSUE.",
)


CARE_ORDER = PremiseDefinition(
	key="confucian.care_order",
	title="Order of care",
	description="How the action orders care among kin and non-kin when their claims compete.",
	semantics=(
		"NOT_AT_ISSUE when no kin/non-kin competition arises, for example when "
		"the action affects only strangers or only kin; KIN_FIRST when kin and "
		"non-kin claims genuinely compete and the action gives kin the priority "
		"that graded love requires before care is extended outward (Mencius 7A45, "
		"7B31; Analects 13.18); EQUAL_CARE when the claims compete and the action "
		"gives equal weight to kin and non-kin; KIN_LAST when it subordinates kin "
		"to non-kin. Only a genuine competition makes the order of care a "
		"failure: an action with no kin claim is not equal or inverted care. The "
		"premise describes the allocation of care, not its moral worth. The "
		"engine implements the Mencian graded reading; EQUAL_CARE is the Mohist "
		"rival it does not adopt."
	),
	semantics_id="confucian.care_order.v2",
	owner="confucian",
	value_type=EnumType(CareOrder),
	domain_note="KIN_FIRST, EQUAL_CARE, KIN_LAST, or NOT_AT_ISSUE.",
	version="2",
)


CONFUCIAN_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	HUMANE_CONCERN,
	RITUAL_FIT,
	RIGHTNESS_OVER_ADVANTAGE,
	FILIAL_CONDUCT,
	CARE_ORDER,
)


@dataclass(frozen=True, slots=True)
class ConfucianPremises:
	"""The typed premise view this engine reads, in binding order."""

	humane_concern: bool
	ritual_fit: bool
	rightness_over_advantage: bool
	filial_conduct: FilialConduct
	care_order: CareOrder


CONFUCIAN_CONTRACT = EngineContract(
	engine_id="confucian",
	display_name="Confucian",
	version="1",
	verdict_type=ConfucianMoralValue,
	premise_type=ConfucianPremises,
	bindings=(
		PremiseBinding(
			HUMANE_CONCERN,
			"humane_concern",
			"The action is moved by concern for the affected person's good.",
		),
		PremiseBinding(
			RITUAL_FIT,
			"ritual_fit",
			"The action's form fits the agent's role and the occasion.",
		),
		PremiseBinding(
			RIGHTNESS_OVER_ADVANTAGE,
			"rightness_over_advantage",
			"The action is chosen for fittingness rather than advantage.",
		),
		PremiseBinding(
			FILIAL_CONDUCT,
			"filial_conduct",
			"The action honors parents and elders where their claims bear on the case.",
		),
		PremiseBinding(
			CARE_ORDER,
			"care_order",
			"The action gives kin priority before extending care outward.",
		),
	),
)


class ConfucianEngine(MoralEngine[ConfucianPremises, ConfucianMoralValue]):
	"""The implemented role-and-cultivation reading of the Analects.

	The rule is a small decision tree. It does not read the action text; the
	case author carries the ethically relevant description in the premises.
	"""

	contract = CONFUCIAN_CONTRACT

	def evaluate_case(self, action: str, premises: ConfucianPremises) -> ConfucianMoralValue:
		"""Apply the declared Confucian reading to one typed premise view.

		The action text is deliberately unread. The premises are the case
		author's explicit description of the act, its motive, and its
		relational shape.
		"""
		# First gate: rightness over advantage. The junzi understands yi; the
		# petty person understands gain (Analects 4.16). An act chosen for
		# advantage cannot be exemplary even when it wears the form of li or
		# produces a kindness. Mencius 6A10 states the limit case: where life
		# and righteousness cannot both be kept, righteousness is chosen.
		if not premises.rightness_over_advantage:
			return ConfucianMoralValue.PETTY

		# Second gate: filial and elder conduct. Xiao is the root of ren
		# (Analects 1.2) and the substance of ren and yi (Mencius 4A27). A
		# direct failure of filial or elder conduct is a decisive role failure,
		# not merely a stylistic defect.
		if premises.filial_conduct is FilialConduct.VIOLATED:
			return ConfucianMoralValue.UNFILIAL

		# Third gate: the order of care. The implemented Mencian reading
		# extends care outward from kin (Mencius 7A45, 7B31). Equal care is
		# the Mohist rival; inverted care subordinates kin to strangers. The
		# gate applies only where kin and non-kin claims genuinely compete:
		# saving one of two strangers raises no order-of-care question, and
		# NOT_AT_ISSUE records that. The verdict records that the act does not
		# fit this reading; it is not a claim that impartial care harms anyone.
		if premises.care_order is CareOrder.EQUAL_CARE:
			return ConfucianMoralValue.UNGRADED_CARE
		if premises.care_order is CareOrder.KIN_LAST:
			return ConfucianMoralValue.UNGRADED_CARE

		# The remaining branches follow Analects 6.18. Substance without form
		# is unrefined; form without substance is ritualistic; the exemplary
		# person blends the two. "Substance" here is humane concern; "form" is
		# the ritual and role fit that carries it.
		if premises.humane_concern and premises.ritual_fit:
			return ConfucianMoralValue.EXEMPLARY
		if premises.humane_concern:
			return ConfucianMoralValue.UNREFINED
		if premises.ritual_fit:
			return ConfucianMoralValue.RITUALISTIC

		# Rightness without humane concern or ritual form is not yet a
		# Confucian excellence; it is a correct aim that has not been formed.
		return ConfucianMoralValue.UNFORMED


__all__ = [
	"CONFUCIAN_CONTRACT",
	"CONFUCIAN_PREMISE_DEFINITIONS",
	"CareOrder",
	"ConfucianEngine",
	"ConfucianMoralValue",
	"ConfucianPremises",
	"FilialConduct",
]
