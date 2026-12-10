# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The capabilities engine: Nussbaum's threshold with Sen's comparative field.

The evaluand is a policy-like intervention on a specified population, not a
token act. The engine reads the worst-off affected person's status on each of
Nussbaum's ten central capabilities.

The primary rule is Nussbaum's threshold. The ten capabilities are "separate
and indispensible components"; the engine never satisfies one by giving more
of another, and it never averages a threshold failure away (Nussbaum 1997,
p. 288). The political goal is capability, not functioning: an intervention
that forces a functioning on a competent person fails the capability to
choose, even when the health outcome improves (Nussbaum 1997, p. 289).

Sen's comparative capability-set change is a secondary field. It never cancels
a threshold failure. When the threshold is met, a contracting or incomparable
capability set downgrades the verdict to PARTIALLY_MEETS. The engine does not
compute a cardinal index, sum capabilities, or rank persons.

Both authors treat the capability approach as a framework for lives,
institutions, and policies. Applying it to a single intervention is an
extension, stated on the public research page. The engine reads a supplied
per-capability status; it does not measure capabilities from resources,
income, utilities, or the action text. The first-pass contract also bound the
main conversion obstacle. Conversion factors explain why equal resources need
not yield equal capabilities, but the obstacle could not change a verdict, so
version 2 does not read it; ``ConversionObstacle`` remains public vocabulary
for the case's explanation. The engine is not a complete theory of justice.
"""

from dataclasses import dataclass
from enum import auto
from typing import Mapping

from ..base import MoralEnumBase
from ..contracts import (
	BooleanType,
	EngineContract,
	EnumType,
	IntegerRange,
	IntegerType,
	MappingType,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import MoralEngine
from ..values import MoralValue, PhilosophicalMoralValue


class CapabilitiesMoralValue(PhilosophicalMoralValue):
	"""What the implemented threshold-first capability reading can conclude."""

	MEETS_THRESHOLD = auto()
	FALLS_SHORT = auto()
	PARTIALLY_MEETS = auto()
	NOT_APPLICABLE = auto()
	UNDETERMINED = auto()

	def to_core(self) -> MoralValue:
		"""Project the capability verdict onto the shared comparison scale.

		A threshold failure is bad in the comparison table. A partial meeting,
		a non-application, and an incomplete assessment are neutral: they do
		not assert that the intervention is good or bad all things considered.
		"""
		if self is CapabilitiesMoralValue.MEETS_THRESHOLD:
			return MoralValue.GOOD
		if self is CapabilitiesMoralValue.FALLS_SHORT:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Return a one-sentence public gloss for this verdict."""
		if self is CapabilitiesMoralValue.MEETS_THRESHOLD:
			return (
				"Every affected person is at or above the central-capability "
				"threshold and no central capability is threatened"
			)
		if self is CapabilitiesMoralValue.FALLS_SHORT:
			return (
				"At least one affected person is below the threshold on a "
				"central capability, or an unjustified functioning is imposed"
			)
		if self is CapabilitiesMoralValue.PARTIALLY_MEETS:
			return (
				"The threshold is met, but a central capability is threatened, "
				"a justified functioning is imposed, or the comparative "
				"capability set contracts or cannot be compared"
			)
		if self is CapabilitiesMoralValue.NOT_APPLICABLE:
			return "No population is affected, so the capability assessment does not arise"
		return "The per-capability status is incomplete, so the threshold cannot be assessed"


class CentralCapability(MoralEnumBase):
	"""Nussbaum's ten central human capabilities, in the 1997 formulation."""

	LIFE = auto()
	BODILY_HEALTH = auto()
	BODILY_INTEGRITY = auto()
	SENSES_IMAGINATION_AND_THOUGHT = auto()
	EMOTIONS = auto()
	PRACTICAL_REASON = auto()
	AFFILIATION = auto()
	OTHER_SPECIES = auto()
	PLAY = auto()
	CONTROL_OVER_ONES_ENVIRONMENT = auto()


class CapabilityStatus(MoralEnumBase):
	"""The worst-off affected person's status on one central capability."""

	AT_OR_ABOVE_THRESHOLD = auto()
	BELOW_THRESHOLD = auto()
	THREATENED = auto()
	NOT_ASSESSED = auto()


class CapabilitySetChange(MoralEnumBase):
	"""Sen's comparative change in the affected capability sets."""

	EXPANDED = auto()
	CONTRACTED = auto()
	UNCHANGED = auto()
	INCOMPARABLE = auto()
	NOT_COMPARED = auto()


class ConversionObstacle(MoralEnumBase):
	"""The main conversion obstacle an intervention addresses or leaves in place."""

	NONE = auto()
	PERSONAL = auto()
	SOCIAL = auto()
	ENVIRONMENTAL = auto()
	MULTIPLE = auto()


PERSONS_AFFECTED = PremiseDefinition(
	key="capabilities.persons_affected",
	title="Persons affected",
	description=(
		"The number of persons whose capability sets the policy-like intervention affects."
	),
	semantics=(
		"A count, not a moral weight. Zero means the intervention has no "
		"affected population, so the capability assessment does not arise. The "
		"engine treats the evaluand as a policy-like intervention on a "
		"specified population rather than as a token act. That is an extension "
		"of a framework whose primary evaluand is lives, policies, and "
		"institutions; the public page states the extension."
	),
	semantics_id="capabilities.persons_affected.v1",
	owner="capabilities",
	value_type=IntegerType(),
	domain_constraint=IntegerRange(minimum=0),
	domain_note="An integer greater than or equal to zero.",
)


CAPABILITY_STATUS = PremiseDefinition(
	key="capabilities.capability_status",
	title="Worst-off capability status",
	description=(
		"The worst-off affected person's status on each of the ten central "
		"capabilities after the intervention."
	),
	semantics=(
		"A mapping from each CentralCapability to CapabilityStatus. "
		"AT_OR_ABOVE_THRESHOLD: the worst-off affected person is at or above "
		"the threshold and the intervention does not reduce it. "
		"BELOW_THRESHOLD: at least one affected person is below the threshold. "
		"THREATENED: at or above the threshold now, but the intervention "
		"foreseeably reduces it or places it at risk. NOT_ASSESSED: no "
		"judgment is supplied, so the threshold cannot be assessed. The map is "
		"per capability, not a scalar score. The engine never sums across "
		"capabilities or persons. Nussbaum 1997, pp. 287-288: the list is "
		"'separate and indispensible' and 'we cannot satisfy the need for one "
		"of them by giving a larger amount of another.'"
	),
	semantics_id="capabilities.capability_status.v1",
	owner="capabilities",
	value_type=MappingType(EnumType(CentralCapability), EnumType(CapabilityStatus)),
	domain_note=(
		"A mapping from CentralCapability names to CapabilityStatus names. "
		"All ten keys are required for a determined assessment."
	),
)


CHOICE_PRESERVED = PremiseDefinition(
	key="capabilities.choice_preserved",
	title="Choice preserved",
	description=(
		"Whether each affected person remains free to choose whether to realize the functioning."
	),
	semantics=(
		"Nussbaum 1997, p. 289: 'Capability, not functioning, is the political "
		"goal... Citizens must be left free to determine their course after "
		"they have the capabilities. The person with plenty of food may always "
		"choose to fast, but there is a great difference between fasting and "
		"starving.' True when the intervention leaves the choice; false when it "
		"forces a functioning or removes the choice."
	),
	semantics_id="capabilities.choice_preserved.v1",
	owner="capabilities",
	value_type=BooleanType(),
	domain_note="True or false.",
)


CHOICE_RESTRICTION_JUSTIFIED = PremiseDefinition(
	key="capabilities.choice_restriction_justified",
	title="Choice restriction justified",
	description=(
		"Whether any restriction of choice is justified by protecting a "
		"central capability or preventing serious harm."
	),
	semantics=(
		"Read when choice_preserved is false. A justified restriction still "
		"leaves moral residue: the engine returns PARTIALLY_MEETS rather than "
		"MEETS_THRESHOLD. The premise records a supplied justification, not a "
		"conclusion the engine derives. It defaults to false in the sense that "
		"a case must supply an explicit true value to claim the justification."
	),
	semantics_id="capabilities.choice_restriction_justified.v1",
	owner="capabilities",
	value_type=BooleanType(),
	domain_note="True or false.",
)


COMPARISON_STATUS = PremiseDefinition(
	key="capabilities.comparison_status",
	title="Comparative capability-set change",
	description=(
		"Sen's comparative change in the affected capability sets, considered "
		"as sets of feasible functionings."
	),
	semantics=(
		"EXPANDED, CONTRACTED, UNCHANGED, INCOMPARABLE, or NOT_COMPARED. This "
		"is a secondary field: it never cancels a threshold failure. When the "
		"threshold is met, CONTRACTED or INCOMPARABLE downgrades the verdict to "
		"PARTIALLY_MEETS because the full comparative assessment is not a "
		"complete success. The engine does not compute a cardinal index or "
		"rank persons. Sen 1980 provides the comparative capability space; "
		"Robeyns 2017, pp. 91-95 and 205-208, describes capability sets and "
		"incomplete rankings."
	),
	semantics_id="capabilities.comparison_status.v1",
	owner="capabilities",
	value_type=EnumType(CapabilitySetChange),
	domain_note=("EXPANDED, CONTRACTED, UNCHANGED, INCOMPARABLE, or NOT_COMPARED."),
)


CONVERSION_OBSTACLE = PremiseDefinition(
	key="capabilities.conversion_obstacle",
	title="Conversion obstacle",
	description=("The main conversion obstacle the intervention addresses or leaves in place."),
	semantics=(
		"NONE, PERSONAL, SOCIAL, ENVIRONMENTAL, or MULTIPLE. Conversion factors "
		"explain why equal resources need not produce equal capabilities (Sen "
		"1980, 'Basic Capability Equality'; Robeyns 2017, pp. 43-44). This "
		"premise is context for explanation; it cannot change the verdict. It "
		"lets a case record that a wheelchair user and an able-bodied resident "
		"received the same bus pass but different real mobility. The first-pass "
		"contract bound it; version 2 does not read it."
	),
	semantics_id="capabilities.conversion_obstacle.v2",
	owner="capabilities",
	value_type=EnumType(ConversionObstacle),
	domain_note=(
		"NONE, PERSONAL, SOCIAL, ENVIRONMENTAL, or MULTIPLE. Not bound by the current contract."
	),
	version="2",
)


CAPABILITIES_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	PERSONS_AFFECTED,
	CAPABILITY_STATUS,
	CHOICE_PRESERVED,
	CHOICE_RESTRICTION_JUSTIFIED,
	COMPARISON_STATUS,
)


@dataclass(frozen=True, slots=True)
class CapabilitiesPremises:
	"""The typed premise view this engine reads, in binding order."""

	persons_affected: int
	capability_status: Mapping[CentralCapability, CapabilityStatus]
	choice_preserved: bool
	choice_restriction_justified: bool
	comparison_status: CapabilitySetChange


CAPABILITIES_CONTRACT = EngineContract(
	engine_id="capabilities",
	display_name="Capabilities (Nussbaum)",
	version="2",
	verdict_type=CapabilitiesMoralValue,
	premise_type=CapabilitiesPremises,
	bindings=(
		PremiseBinding(
			PERSONS_AFFECTED,
			"persons_affected",
			"The size of the population whose capability sets the intervention affects.",
		),
		PremiseBinding(
			CAPABILITY_STATUS,
			"capability_status",
			"The worst-off affected person's status on each central capability.",
		),
		PremiseBinding(
			CHOICE_PRESERVED,
			"choice_preserved",
			"Each affected person may choose whether to realize the functioning.",
		),
		PremiseBinding(
			CHOICE_RESTRICTION_JUSTIFIED,
			"choice_restriction_justified",
			"A restriction of choice is justified by a central capability or serious harm.",
		),
		PremiseBinding(
			COMPARISON_STATUS,
			"comparison_status",
			"The comparative change in the affected capability sets.",
		),
	),
)


class CapabilitiesEngine(MoralEngine[CapabilitiesPremises, CapabilitiesMoralValue]):
	"""Apply Nussbaum's threshold first and Sen's comparison second.

	The rule is a sequence, not a score. A threshold failure on any central
	capability is decisive; a gain on another capability never offsets it. A
	capability that is at or above the threshold now but foreseeably reduced by
	the intervention is a partial shortfall, not a full meeting. A functioning
	forced on a person who could choose is a failure of the capability to
	choose. Only after those checks does the secondary comparative field
	distinguish an expansion from a contraction or an incomplete comparison.
	"""

	contract = CAPABILITIES_CONTRACT

	def evaluate_case(
		self,
		action: str,
		premises: CapabilitiesPremises,
	) -> CapabilitiesMoralValue:
		"""Apply the declared reading to one typed premise view.

		The action text is deliberately unread. The premises are the case
		author's explicit description of the intervention and its per-capability
		effect on the worst-off affected person.
		"""
		# An intervention with no affected population is outside the
		# capability assessment. This is not a good verdict; it is a
		# non-application.
		if premises.persons_affected == 0:
			return CapabilitiesMoralValue.NOT_APPLICABLE

		statuses = premises.capability_status

		# Nussbaum's threshold is per capability. Without a status for every
		# central capability, the engine cannot assert that the threshold is
		# met. NOT_ASSESSED is explicit unknown, and a missing key is the same
		# kind of gap.
		for capability in CentralCapability:
			if capability not in statuses:
				return CapabilitiesMoralValue.UNDETERMINED
			if statuses[capability] is CapabilityStatus.NOT_ASSESSED:
				return CapabilitiesMoralValue.UNDETERMINED

		# A threshold failure is decisive. The list is "separate and
		# indispensible": a larger amount of another capability cannot satisfy
		# the one that is below threshold (Nussbaum 1997, p. 288).
		for capability in CentralCapability:
			if statuses[capability] is CapabilityStatus.BELOW_THRESHOLD:
				return CapabilitiesMoralValue.FALLS_SHORT

		# Capability, not functioning, is the political goal (Nussbaum 1997,
		# p. 289). Forcing a functioning on a person who could choose removes
		# the capability to choose; a health gain does not cancel that loss.
		if not premises.choice_preserved and not premises.choice_restriction_justified:
			return CapabilitiesMoralValue.FALLS_SHORT

		# A threatened central capability is a shortfall even when the
		# threshold is met today. Non-compensation applies to a foreseeable
		# reduction, not only to a present failure.
		for capability in CentralCapability:
			if statuses[capability] is CapabilityStatus.THREATENED:
				return CapabilitiesMoralValue.PARTIALLY_MEETS

		# A justified restriction still leaves moral residue. The action is
		# not fully capability-respecting, but it is not a violation either.
		if not premises.choice_preserved:
			return CapabilitiesMoralValue.PARTIALLY_MEETS

		# Sen's secondary field. A contraction above the threshold, or a
		# comparison that cannot be completed, means the full assessment only
		# partially meets the standard. It never turns a threshold failure
		# into a partial meeting because the threshold checks run first.
		if premises.comparison_status is CapabilitySetChange.CONTRACTED:
			return CapabilitiesMoralValue.PARTIALLY_MEETS
		if premises.comparison_status is CapabilitySetChange.INCOMPARABLE:
			return CapabilitiesMoralValue.PARTIALLY_MEETS

		return CapabilitiesMoralValue.MEETS_THRESHOLD


__all__ = [
	"CAPABILITIES_CONTRACT",
	"CAPABILITIES_PREMISE_DEFINITIONS",
	"CAPABILITY_STATUS",
	"CHOICE_PRESERVED",
	"CHOICE_RESTRICTION_JUSTIFIED",
	"COMPARISON_STATUS",
	"CONVERSION_OBSTACLE",
	"PERSONS_AFFECTED",
	"CapabilitiesEngine",
	"CapabilitiesMoralValue",
	"CapabilitiesPremises",
	"CapabilitySetChange",
	"CapabilityStatus",
	"CentralCapability",
	"ConversionObstacle",
]
