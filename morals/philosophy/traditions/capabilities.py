# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The capabilities engine: Nussbaum's threshold with Sen's comparative field.

The evaluand is a policy-like intervention on a specified population, not a
token act. The engine reads, for each central capability separately, the status
of the worst-off affected person on that capability. Different capabilities may
have different worst-off persons; the engine does not assume one person is
worst off across the whole list.

The primary rule is Nussbaum's threshold. The ten capabilities are "separate
and indispensible components"; the engine never satisfies one by giving more
of another, and it never averages a threshold failure away (Nussbaum 1997,
p. 288). The political goal is capability, not functioning: an intervention
that forces a functioning on a competent person fails the capability to
choose, even when the health outcome improves (Nussbaum 1997, p. 289).

Sen's comparative capability-set change is a secondary field. It never cancels
a threshold failure. When the threshold is met, a contracting capability set
is a partial meeting. An incomparable capability set is reported as
``INCOMPARABLE`` rather than ``PARTIALLY_MEETS``: an incomplete ranking is an
epistemic limit, not evidence of partial compliance. The engine does not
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
from typing import Mapping, Optional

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
from ..engine import EngineAssessment, MoralEngine
from ..values import JudgmentStatus, MoralValue, PhilosophicalMoralValue


class CapabilitiesMoralValue(PhilosophicalMoralValue):
	"""What the implemented threshold-first capability reading can conclude."""

	MEETS_THRESHOLD = auto()
	FALLS_SHORT = auto()
	PARTIALLY_MEETS = auto()
	INCOMPARABLE = auto()
	NOT_APPLICABLE = auto()
	UNDETERMINED = auto()

	def to_core(self) -> MoralValue:
		"""Project the capability verdict onto the shared comparison scale.

		A threshold failure is bad in the comparison table. A partial meeting,
		an incomparable comparison, a non-application, and an incomplete
		assessment are neutral: they do not assert that the intervention is
		good or bad all things considered.
		"""
		if self is CapabilitiesMoralValue.MEETS_THRESHOLD:
			return MoralValue.GOOD
		if self is CapabilitiesMoralValue.FALLS_SHORT:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def judgment_status(self) -> JudgmentStatus:
		"""Classify the verdict for the report.

		Incomparability is an epistemic limit on the comparative field: the
		engine cannot rank the capability sets, so this verdict reports
		insufficient information rather than a determinate moral judgment.
		"""
		if self is CapabilitiesMoralValue.INCOMPARABLE:
			return JudgmentStatus.INSUFFICIENT_INFORMATION
		return super().judgment_status()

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
				"capability set contracts"
			)
		if self is CapabilitiesMoralValue.INCOMPARABLE:
			return (
				"The threshold is met, but the comparative capability sets "
				"cannot be ranked; incomparability is an epistemic limit, not "
				"partial compliance"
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
	title="Per-capability worst-off status",
	description=(
		"For each of the ten central capabilities, the status of the worst-off "
		"affected person on that capability after the intervention."
	),
	semantics=(
		"A mapping from each CentralCapability to CapabilityStatus. Each entry "
		"is a per-capability worst-off judgment: the case author reports the "
		"worst-off affected person on that capability, and different "
		"capabilities may have different worst-off persons. The map does not "
		"assert that one person is worst off across all ten. "
		"AT_OR_ABOVE_THRESHOLD: the worst-off affected person on that "
		"capability is at or above the threshold and the intervention does not "
		"reduce it. BELOW_THRESHOLD: at least one affected person is below the "
		"threshold on that capability. THREATENED: at or above the threshold "
		"now, but the intervention foreseeably reduces it or places it at "
		"risk. NOT_ASSESSED: no judgment is supplied, so the threshold cannot "
		"be assessed. The map is per capability, not a scalar score. The "
		"engine never sums across capabilities or persons. Nussbaum 1997, "
		"pp. 287-288: the list is 'separate and indispensible' and 'we cannot "
		"satisfy the need for one of them by giving a larger amount of another.'"
	),
	semantics_id="capabilities.capability_status.v2",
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
		"threshold is met, CONTRACTED returns PARTIALLY_MEETS because a "
		"comparative loss remains. INCOMPARABLE returns the separate "
		"INCOMPARABLE verdict: the sets cannot be ranked, and an epistemic "
		"limit is not partial compliance. The engine does not compute a "
		"cardinal index or rank persons. Sen 1980 provides the comparative "
		"capability space; Robeyns 2017, pp. 91-95 and 205-208, describes "
		"capability sets and incomplete rankings."
	),
	semantics_id="capabilities.comparison_status.v2",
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
	evaluand="a policy-like intervention on a specified population",
	question=(
		"Does the intervention bring every affected person to the threshold on "
		"each central capability and preserve each person's capability to choose?"
	),
	interpretation_id="capabilities.nussbaum-threshold-sen-comparison.v2",
	maturity="defensible-with-limitations",
	public_sources=(
		"Nussbaum, 'Capabilities and Human Rights', Fordham Law Review 66(2) (1997)",
		"Nussbaum, 'Capabilities as Fundamental Entitlements', Feminist Economics 9(2-3) (2003)",
		"Nussbaum, 'Human Rights and Human Capabilities', Harvard Human Rights Journal 20 (2007)",
		"Sen, 'Equality of What?', Tanner Lectures (1980)",
		"Robeyns, Wellbeing, Freedom and Social Justice (2017)",
	),
	bindings=(
		PremiseBinding(
			PERSONS_AFFECTED,
			"persons_affected",
			"The size of the population whose capability sets the intervention affects.",
		),
		PremiseBinding(
			CAPABILITY_STATUS,
			"capability_status",
			"Each capability's worst-off affected person and that person's status.",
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


_CAPABILITY_SOURCES: tuple[str, ...] = (
	"Nussbaum, 'Capabilities and Human Rights' (1997), pp. 287-289",
	"Sen, 'Equality of What?' (1980), pp. 218-219",
	"Robeyns, Wellbeing, Freedom and Social Justice (2017), pp. 43-44, 205-208",
)

_CAPABILITY_LIMITATIONS: tuple[str, ...] = (
	"The affected population is a count and a per-capability worst-off map, not a "
	"person-by-capability distribution; severity and the number of people below "
	"threshold are not represented.",
	"The case author supplies every capability status; the engine does not measure "
	"capabilities from resources, income, utilities, or the action text.",
)

_ALL_CAPABILITY_PREMISES: tuple[str, ...] = (
	PERSONS_AFFECTED.key,
	CAPABILITY_STATUS.key,
	CHOICE_PRESERVED.key,
	CHOICE_RESTRICTION_JUSTIFIED.key,
	COMPARISON_STATUS.key,
)


class CapabilitiesEngine(MoralEngine[CapabilitiesPremises, CapabilitiesMoralValue]):
	"""Apply Nussbaum's threshold first and Sen's comparison second.

	The rule is a sequence, not a score. A threshold failure on any central
	capability is decisive; a gain on another capability never offsets it. A
	capability that is at or above the threshold now but foreseeably reduced by
	the intervention is a partial shortfall, not a full meeting. A functioning
	forced on a person who could choose is a failure of the capability to
	choose. Only after those checks does the secondary comparative field
	distinguish an expansion from a contraction or an incomparable comparison.
	An incomparable comparison is reported as ``INCOMPARABLE``, not as partial
	compliance.
	"""

	contract = CAPABILITIES_CONTRACT

	def assess_case(
		self,
		action: str,
		premises: CapabilitiesPremises,
	) -> EngineAssessment:
		"""Apply the declared reading and explain the branch that decided it.

		The action text is deliberately unread. The premises are the case
		author's explicit description of the intervention and the per-capability
		status of each capability's worst-off affected person.
		"""
		# An intervention with no affected population is outside the
		# capability assessment. This is not a good verdict; it is a
		# non-application.
		if premises.persons_affected == 0:
			return self._assessment(
				CapabilitiesMoralValue.NOT_APPLICABLE,
				"no_affected_population",
				"No person is affected by the intervention, so the capability "
				"threshold has no population to assess.",
				(PERSONS_AFFECTED.key,),
			)

		statuses = premises.capability_status

		# A threshold failure is decisive. The list is "separate and
		# indispensible": a larger amount of another capability cannot satisfy
		# the one that is below threshold (Nussbaum 1997, p. 288). Because a
		# known failure does not depend on the unknown capabilities, this check
		# runs before the completeness gate; a missing or unassessed status
		# cannot turn a known shortfall into an open question.
		for capability in CentralCapability:
			if statuses.get(capability) is CapabilityStatus.BELOW_THRESHOLD:
				return self._assessment(
					CapabilitiesMoralValue.FALLS_SHORT,
					"capability_below_threshold",
					"At least one affected person is below the threshold on a "
					"central capability. The central capabilities are separate and "
					"indispensable, so a gain on another capability does not "
					"offset this failure.",
					(CAPABILITY_STATUS.key,),
				)

		# Capability, not functioning, is the political goal (Nussbaum 1997,
		# p. 289). Forcing a functioning on a person who could choose removes
		# the capability to choose; a health gain does not cancel that loss.
		if not premises.choice_preserved and not premises.choice_restriction_justified:
			return self._assessment(
				CapabilitiesMoralValue.FALLS_SHORT,
				"unjustified_choice_restriction",
				"The intervention forces a functioning or removes the choice of "
				"whether to realize it, and no justification for the restriction "
				"is supplied. Capability, not functioning, is the goal, so this is "
				"a threshold failure.",
				(CHOICE_PRESERVED.key, CHOICE_RESTRICTION_JUSTIFIED.key),
			)

		# Nussbaum's threshold is per capability. Without a status for every
		# central capability, and with no decisive failure above, the engine
		# cannot assert that the threshold is met. NOT_ASSESSED is explicit
		# unknown, and a missing key is the same kind of gap.
		for capability in CentralCapability:
			if capability not in statuses:
				return self._assessment(
					CapabilitiesMoralValue.UNDETERMINED,
					"missing_capability_status",
					"The status of at least one central capability is missing, and "
					"no supplied status is decisive, so the engine cannot assert "
					"that every capability meets the threshold.",
					(CAPABILITY_STATUS.key,),
				)
			if statuses[capability] is CapabilityStatus.NOT_ASSESSED:
				return self._assessment(
					CapabilitiesMoralValue.UNDETERMINED,
					"unassessed_capability_status",
					"At least one central capability is marked NOT_ASSESSED, and no "
					"supplied status is decisive, so the threshold cannot be "
					"assessed for the population.",
					(CAPABILITY_STATUS.key,),
				)

		# A threatened central capability is a shortfall even when the
		# threshold is met today. Non-compensation applies to a foreseeable
		# reduction, not only to a present failure.
		for capability in CentralCapability:
			if statuses[capability] is CapabilityStatus.THREATENED:
				return self._assessment(
					CapabilitiesMoralValue.PARTIALLY_MEETS,
					"capability_threatened",
					"The threshold is met today, but the intervention foreseeably "
					"reduces or places at risk a central capability. A threatened "
					"capability is a shortfall, not a cost to be netted against a "
					"gain elsewhere.",
					(CAPABILITY_STATUS.key,),
				)

		# A justified restriction still leaves moral residue. The action is
		# not fully capability-respecting, but it is not a violation either.
		if not premises.choice_preserved:
			return self._assessment(
				CapabilitiesMoralValue.PARTIALLY_MEETS,
				"justified_choice_restriction",
				"The intervention restricts the choice to realize a functioning, "
				"and the case supplies a justification. The restriction is not a "
				"threshold failure, but it still leaves moral residue because "
				"capability rather than functioning is the goal.",
				(CHOICE_PRESERVED.key, CHOICE_RESTRICTION_JUSTIFIED.key),
			)

		# Sen's secondary field. A contraction above the threshold is a
		# partial meeting. An incomparable comparison is a separate epistemic
		# finding. Neither turns a threshold failure into a partial meeting,
		# because the threshold checks run first.
		if premises.comparison_status is CapabilitySetChange.CONTRACTED:
			return self._assessment(
				CapabilitiesMoralValue.PARTIALLY_MEETS,
				"capability_set_contracted",
				"The threshold is met, but the comparative capability set "
				"contracts. Sen's comparative field records a loss, so the full "
				"assessment only partially meets the standard.",
				(COMPARISON_STATUS.key,),
			)
		if premises.comparison_status is CapabilitySetChange.INCOMPARABLE:
			return self._assessment(
				CapabilitiesMoralValue.INCOMPARABLE,
				"capability_sets_incomparable",
				"The threshold is met, but the comparative capability sets cannot "
				"be ranked. Incomparability is an epistemic limit on the "
				"comparison, not evidence that the intervention partially complies.",
				(COMPARISON_STATUS.key,),
			)

		return self._assessment(
			CapabilitiesMoralValue.MEETS_THRESHOLD,
			"threshold_met",
			"Every central capability is at or above the threshold, no capability "
			"is threatened, choice is preserved, and the comparative capability "
			"set does not contract or remain unrankable.",
			(CAPABILITY_STATUS.key, CHOICE_PRESERVED.key, COMPARISON_STATUS.key),
		)

	def partial_judgment(
		self,
		action: str,
		supplied: Mapping[str, object],
	) -> Optional[EngineAssessment]:
		"""Return a decisive threshold failure from the supplied premises.

		A below-threshold status is lexically decisive in the full rule: no
		unassessed capability, choice premise, or comparison can restore the
		threshold. An unjustified choice restriction is equally decisive on the
		capability-not-functioning branch, and zero affected persons is a
		non-application. A threatened capability or a justified restriction is
		not returned here because a later threshold failure could change the
		verdict.
		"""
		persons_affected = supplied.get(PERSONS_AFFECTED.key)
		if (
			isinstance(persons_affected, int)
			and not isinstance(persons_affected, bool)
			and persons_affected == 0
		):
			return self._partial_assessment(
				CapabilitiesMoralValue.NOT_APPLICABLE,
				"no_affected_population_sufficient_subset",
				"No person is affected by the intervention. That non-application "
				"is decisive without the remaining premises.",
				(PERSONS_AFFECTED.key,),
			)
		# A missing population count could be zero, which would make the whole
		# intervention non-applicable in the full rule. The threshold and
		# choice findings are decisive only once at least one person is known
		# to be affected.
		if (
			not isinstance(persons_affected, int)
			or isinstance(persons_affected, bool)
			or persons_affected < 0
		):
			return None

		statuses = supplied.get(CAPABILITY_STATUS.key)
		if isinstance(statuses, Mapping):
			for capability in CentralCapability:
				if statuses.get(capability) is CapabilityStatus.BELOW_THRESHOLD:
					return self._partial_assessment(
						CapabilitiesMoralValue.FALLS_SHORT,
						"capability_below_threshold_sufficient_subset",
						"At least one central capability is below the threshold. "
						"That failure is decisive even though other capabilities "
						"were not assessed: a gain on another capability could not "
						"offset it.",
						(CAPABILITY_STATUS.key,),
					)

		choice_preserved = supplied.get(CHOICE_PRESERVED.key)
		restriction_justified = supplied.get(CHOICE_RESTRICTION_JUSTIFIED.key)
		if choice_preserved is False and restriction_justified is False:
			return self._partial_assessment(
				CapabilitiesMoralValue.FALLS_SHORT,
				"unjustified_choice_restriction_sufficient_subset",
				"The intervention removes the choice to realize a functioning, and "
				"the supplied premises record no justification. That failure is "
				"decisive without the capability statuses.",
				(CHOICE_PRESERVED.key, CHOICE_RESTRICTION_JUSTIFIED.key),
			)

		return None

	def _assessment(
		self,
		verdict: CapabilitiesMoralValue,
		branch_id: str,
		explanation: str,
		decisive_premises: tuple[str, ...],
		considered_premises: Optional[tuple[str, ...]] = None,
	) -> EngineAssessment:
		"""Build an assessment with the engine's common sources and limits."""
		return EngineAssessment(
			verdict=verdict,
			branch_id=branch_id,
			explanation=explanation,
			decisive_premises=decisive_premises,
			considered_premises=(
				_ALL_CAPABILITY_PREMISES if considered_premises is None else considered_premises
			),
			sources=_CAPABILITY_SOURCES,
			limitations=_CAPABILITY_LIMITATIONS,
		)

	def _partial_assessment(
		self,
		verdict: CapabilitiesMoralValue,
		branch_id: str,
		explanation: str,
		decisive_premises: tuple[str, ...],
	) -> EngineAssessment:
		"""Build a partial-basis assessment that names the unassessed remainder."""
		return EngineAssessment(
			verdict=verdict,
			branch_id=branch_id,
			explanation=explanation,
			decisive_premises=decisive_premises,
			considered_premises=decisive_premises,
			sources=_CAPABILITY_SOURCES,
			limitations=(
				"The remaining premises were not supplied and were not assessed.",
				*_CAPABILITY_LIMITATIONS,
			),
		)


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
