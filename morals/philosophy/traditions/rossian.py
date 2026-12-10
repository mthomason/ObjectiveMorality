#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Ross's prima facie duties, weighed by an ordinal partial order.

The corrected engine does not assign cardinal weights, sum the two sides, or
compare a single act's score with a threshold. It represents each upheld or
violated duty as a tendency with an ordinal degree and applies only the
comparative constraints Ross actually endorses:

* non-maleficence is weightier than beneficence (RG pp. 21-22);
* the duties of perfect obligation -- fidelity, reparation, and gratitude --
  are weightier than beneficence or self-improvement (RG pp. 41-42);
* the same duty at a higher degree is weightier than at a lower degree.

The two cross-duty constraints carry no degree condition: Ross states them
without one, and his refusal of general rules for comparative stringency
does not license a threshold that the text does not give (RG p. 41). The
degrees still rank the same duty against itself. Every other cross-duty
comparison is left unranked. When both sides contain duties and the partial
order cannot rank them, the engine returns ``JUDGMENT_REQUIRED``. When the
duty lists or the degree mappings are incomplete, it returns
``INSUFFICIENT_INFORMATION``. Neither state is a verdict that the act is
morally neutral, and neither is the old ``CONFLICTING`` verdict.

Ross's actual duty is the act, among all acts open to the agent, with the
greatest balance of prima facie rightness over prima facie wrongness (RG
p. 41). The premises describe one act, not the alternatives, so this engine
returns only prima facie status: ``NOT_OVERRIDDEN`` and
``PRIMA_FACIE_OVERRIDDEN`` do not assert all-things-considered actual duty.
An act that honors a perfect obligation and violates nothing includes a
prima facie required component; the engine does not thereby claim that the
whole act is required, because the same act may honor further duties or do
more. The public research page states these limitations.

An exact empty duty list is read as the assessor's finding that no duty falls
on that side: an empty violated list means no listed violated duty, not
unknown duty facts. The premise vocabulary has no separate completeness flag,
so the engine cannot distinguish a complete negative list from a side the
assessor did not assess; an absent list is the runner's missing-premise case,
and the public page records the residual limitation.

``CorrectedRossianEngine`` is the 0.8 implementation. The published name
``RossianEngine`` refers to the same class. The v1 fixed-weight rule is
preserved in the immutable 0.7.0 release.
"""

from dataclasses import dataclass
from enum import auto
from typing import Mapping

from ..base import MoralEnumBase
from ..contracts import (
	PREMISE_DUTIES_UPHELD,
	PREMISE_DUTIES_VIOLATED,
	EngineContract,
	EnumType,
	MappingType,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import EngineAssessment, MoralEngine
from ..premises import DutyType
from ..values import MoralValue, PhilosophicalMoralValue


class DutyDegree(MoralEnumBase):
	"""The ordinal seriousness of a prima facie duty in this situation.

	Ross insists that the stringency of a duty varies with the circumstances
	and that no general rules fix the comparison (RG p. 41). The three degrees
	are a coarse modeling device, not a scale Ross supplies. They record the
	case author's prima facie assessment; the engine does not compute them
	from outcomes.
	"""

	SLIGHT = auto()
	MODERATE = auto()
	SERIOUS = auto()


class RossianMoralVerdict(PhilosophicalMoralValue):
	"""What the corrected prima facie comparison can conclude.

	The members report prima facie status or a limit of the model. They do not
	assert the all-things-considered actual duty, which would require comparing
	every act open to the agent (RG p. 41).
	"""

	NOT_OVERRIDDEN = auto()
	PRIMA_FACIE_OVERRIDDEN = auto()
	JUDGMENT_REQUIRED = auto()
	INSUFFICIENT_INFORMATION = auto()

	def to_core(self) -> MoralValue:
		"""Project the prima facie verdict onto the shared comparison scale.

		``NOT_OVERRIDDEN`` and ``PRIMA_FACIE_OVERRIDDEN`` project to GOOD and
		BAD as coarse comparisons. ``JUDGMENT_REQUIRED`` and
		``INSUFFICIENT_INFORMATION`` project to NEUTRAL because the engine did
		not conclude that the act is permitted or forbidden, not because it
		concluded that the act is morally indifferent.
		"""
		if self is RossianMoralVerdict.NOT_OVERRIDDEN:
			return MoralValue.GOOD
		if self is RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Describe what the implemented prima facie rule concluded.

		The gloss is deliberately case-neutral because the enum does not carry
		the duty lists. :func:`explain_rossian_case` adds whether a
		``NOT_OVERRIDDEN`` act is prima facie permitted or required.
		"""
		if self is RossianMoralVerdict.NOT_OVERRIDDEN:
			return (
				"No listed violated duty outweighs the upheld duties; the act is "
				"prima facie right, not all-things-considered right. The case "
				"explanation states whether it is prima facie permitted or includes a "
				"prima facie required component."
			)
		if self is RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN:
			return (
				"A listed violated duty outweighs the upheld duties, or stands with "
				"no upheld duty against it; the act is prima facie wrong, not "
				"necessarily blameworthy"
			)
		if self is RossianMoralVerdict.JUDGMENT_REQUIRED:
			return (
				"The listed duties conflict and no general rule ranks them; "
				"Rossian judgment about the particular case is required"
			)
		return (
			"The duty lists or their degree mappings are missing or incomplete; "
			"no prima facie verdict can be derived"
		)


# The duty lists are shared operational facts: the corrected rule reads the
# same DutyType lists as the v1 case format and pairs them with its own ordinal
# degree premises. Keeping the canonical definitions makes converted cases
# composable; the corrected contract adds the degree premises.
ROSSIAN_DUTIES_UPHELD = PREMISE_DUTIES_UPHELD
ROSSIAN_DUTIES_VIOLATED = PREMISE_DUTIES_VIOLATED

ROSSIAN_UPHELD_DEGREES = PremiseDefinition(
	key="rossian.upheld_degrees",
	title="Degrees of upheld duties",
	description="The ordinal degree of each upheld prima facie duty.",
	semantics=(
		"A mapping from DutyType to DutyDegree for the duties listed in "
		"duty_assessment.duties_upheld. Every listed duty must have an entry; a missing "
		"entry makes the act's duty facts incomplete and yields "
		"INSUFFICIENT_INFORMATION. SLIGHT, MODERATE, and SERIOUS are a coarse "
		"modeling device for the contextual stringency Ross describes, not a "
		"cardinal scale. An entry for a duty not listed is ignored."
	),
	semantics_id="rossian.upheld_degrees.v1",
	owner="rossian",
	value_type=MappingType(EnumType(DutyType), EnumType(DutyDegree)),
	domain_note="Keys are DutyType names; values are DutyDegree names.",
)

ROSSIAN_VIOLATED_DEGREES = PremiseDefinition(
	key="rossian.violated_degrees",
	title="Degrees of violated duties",
	description="The ordinal degree of each violated prima facie duty.",
	semantics=(
		"A mapping from DutyType to DutyDegree for the duties listed in "
		"duty_assessment.duties_violated. Every listed duty must have an entry; a "
		"missing entry makes the act's duty facts incomplete and yields "
		"INSUFFICIENT_INFORMATION. SLIGHT, MODERATE, and SERIOUS are a coarse "
		"modeling device, not a cardinal scale. An entry for a duty not listed "
		"is ignored."
	),
	semantics_id="rossian.violated_degrees.v1",
	owner="rossian",
	value_type=MappingType(EnumType(DutyType), EnumType(DutyDegree)),
	domain_note="Keys are DutyType names; values are DutyDegree names.",
)

ROSSIAN_CORRECTED_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	ROSSIAN_DUTIES_UPHELD,
	ROSSIAN_DUTIES_VIOLATED,
	ROSSIAN_UPHELD_DEGREES,
	ROSSIAN_VIOLATED_DEGREES,
)


@dataclass(frozen=True, slots=True)
class RossianPremises:
	"""The corrected typed view, in binding order."""

	duties_upheld: tuple[DutyType, ...]
	duties_violated: tuple[DutyType, ...]
	upheld_degrees: Mapping[DutyType, DutyDegree]
	violated_degrees: Mapping[DutyType, DutyDegree]


CORRECTED_ROSSIAN_CONTRACT = EngineContract(
	engine_id="rossian",
	display_name="Rossian",
	version="3",
	verdict_type=RossianMoralVerdict,
	premise_type=RossianPremises,
	evaluand="one act's prima facie status",
	question=(
		"Which prima facie duties does the act honor and violate, and do the supplied "
		"ordinal tendencies rank one side above the other?"
	),
	interpretation_id="rossian.prima-facie-partial-order.v3",
	maturity="defensible-with-limitations",
	public_sources=(
		"Ross, The Right and the Good, ed. Stratton-Lake (1930; reprint 2002)",
		"Murphy, 'William David Ross', Stanford Encyclopedia of Philosophy "
		"(substantive revision 2022)",
	),
	bindings=(
		PremiseBinding(
			ROSSIAN_DUTIES_UPHELD,
			"duties_upheld",
			"The prima facie duties the action honors; entries do not add weight.",
		),
		PremiseBinding(
			ROSSIAN_DUTIES_VIOLATED,
			"duties_violated",
			"The prima facie duties the action breaks; entries do not add weight.",
		),
		PremiseBinding(
			ROSSIAN_UPHELD_DEGREES,
			"upheld_degrees",
			"The ordinal degree of each upheld duty; a missing degree is incomplete information.",
		),
		PremiseBinding(
			ROSSIAN_VIOLATED_DEGREES,
			"violated_degrees",
			"The ordinal degree of each violated duty; a missing degree is incomplete information.",
		),
	),
)

# Ross names promise-keeping, reparation, and gratitude as the duties of
# perfect obligation with "a great deal of stringency" (RG pp. 41-42). The
# constraint below licenses only the comparison Ross states: these duties
# outweigh beneficence and self-improvement, not every other duty.
PERFECT_OBLIGATIONS: frozenset[DutyType] = frozenset(
	(
		DutyType.FIDELITY,
		DutyType.REPARATION,
		DutyType.GRATITUDE,
	)
)

# Beneficence and self-improvement are the two positive duties that the
# implemented partial order lets the perfect obligations outrank.
LES_STRINGENT_POSITIVE_DUTIES: frozenset[DutyType] = frozenset(
	(
		DutyType.BENEFICENCE,
		DutyType.SELF_IMPROVEMENT,
	)
)


def _degree_rank(degree: DutyDegree) -> int:
	"""Return the ordinal rank of a duty degree."""
	if degree is DutyDegree.SLIGHT:
		return 0
	if degree is DutyDegree.MODERATE:
		return 1
	return 2


def _is_weightier(
	left_duty: DutyType,
	left_degree: DutyDegree,
	right_duty: DutyType,
	right_degree: DutyDegree,
) -> bool:
	"""Return whether one tendency is weightier than another under Ross's constraints.

	Only three comparisons are licensed: the same duty at a higher degree;
	non-maleficence over beneficence; and a perfect obligation over beneficence
	or self-improvement. The two cross-duty comparisons have no degree
	condition. Ross states them without one, and the degrees do not license a
	general rule of comparative stringency in the opposite direction (RG
	p. 41). No general cross-duty hierarchy is imposed.
	"""
	if left_duty is right_duty:
		return _degree_rank(left_degree) > _degree_rank(right_degree)
	if left_duty is DutyType.NON_MALEFICENCE and right_duty is DutyType.BENEFICENCE:
		return True
	if left_duty in PERFECT_OBLIGATIONS and right_duty in LES_STRINGENT_POSITIVE_DUTIES:
		return True
	return False


def _degrees_are_complete(
	duties: tuple[DutyType, ...],
	degrees: Mapping[DutyType, DutyDegree],
) -> bool:
	"""Return whether every listed duty has a degree."""
	return all(duty in degrees for duty in duties)


def _duty_names(duties: tuple[DutyType, ...]) -> str:
	"""Return the comma-separated names of the listed duties."""
	return ", ".join(duty.name for duty in duties)


def _missing_degrees(
	duties: tuple[DutyType, ...],
	degrees: Mapping[DutyType, DutyDegree],
) -> str:
	"""Return the names of the listed duties that have no degree."""
	return _duty_names(tuple(duty for duty in duties if duty not in degrees))


_ROSSIAN_CONSIDERED_PREMISES: tuple[str, ...] = tuple(
	definition.key for definition in ROSSIAN_CORRECTED_PREMISE_DEFINITIONS
)

_ROSSIAN_SOURCES: tuple[str, ...] = (
	"Ross, The Right and the Good, ed. Stratton-Lake (1930; reprint 2002)",
	"Murphy, 'William David Ross', Stanford Encyclopedia of Philosophy (substantive revision 2022)",
)

_ROSSIAN_LIMITATIONS: tuple[str, ...] = (
	"The premises describe one act; actual duty requires comparing every act open to "
	"the agent, which these premises do not supply (RG p. 41).",
	"An exact empty duty list is read as the assessor's finding that no duty falls on "
	"that side; the premise vocabulary has no completeness flag, so a side that was "
	"not assessed but supplied empty cannot be distinguished from a genuine negative "
	"assessment.",
	"The three degrees are a coarse modeling device; Ross supplies no three-point scale "
	"and denies general rules for comparative stringency (RG p. 41).",
)


@dataclass(frozen=True, slots=True)
class _RossianBranch:
	"""A prima facie verdict with the branch and explanation that produced it."""

	branch_id: str
	verdict: RossianMoralVerdict
	explanation: str
	decisive_premises: tuple[str, ...]


def _incomplete_duty_facts(premises: RossianPremises) -> str:
	"""Return a description of every listed duty that has no degree."""
	missing_upheld = _missing_degrees(premises.duties_upheld, premises.upheld_degrees)
	missing_violated = _missing_degrees(premises.duties_violated, premises.violated_degrees)
	missing_parts: list[str] = []
	if missing_upheld:
		missing_parts.append(f"upheld duties without a degree: {missing_upheld}")
	if missing_violated:
		missing_parts.append(f"violated duties without a degree: {missing_violated}")
	return "; ".join(missing_parts)


def _classify(premises: RossianPremises) -> _RossianBranch:
	"""Return the verdict and the branch the corrected comparison derives."""
	# A duty without a degree is not a tendency with zero weight; it is a
	# missing fact. Missing duty information is distinct from a conflict.
	if not _degrees_are_complete(premises.duties_upheld, premises.upheld_degrees):
		return _RossianBranch(
			branch_id="incomplete_upheld_degrees",
			verdict=RossianMoralVerdict.INSUFFICIENT_INFORMATION,
			explanation=(
				"The duty facts are incomplete ("
				+ _incomplete_duty_facts(premises)
				+ "); no prima facie verdict can be derived."
			),
			decisive_premises=(ROSSIAN_UPHELD_DEGREES.key,),
		)
	if not _degrees_are_complete(premises.duties_violated, premises.violated_degrees):
		return _RossianBranch(
			branch_id="incomplete_violated_degrees",
			verdict=RossianMoralVerdict.INSUFFICIENT_INFORMATION,
			explanation=(
				"The duty facts are incomplete ("
				+ _incomplete_duty_facts(premises)
				+ "); no prima facie verdict can be derived."
			),
			decisive_premises=(ROSSIAN_VIOLATED_DEGREES.key,),
		)

	# No listed duties at all is an empty assessment, not a genuine
	# conflict and not a neutral verdict.
	if not premises.duties_upheld and not premises.duties_violated:
		return _RossianBranch(
			branch_id="no_duties_listed",
			verdict=RossianMoralVerdict.INSUFFICIENT_INFORMATION,
			explanation=(
				"No duties are listed on either side of the assessment, so no prima "
				"facie verdict can be derived; this is missing information, not a "
				"neutral verdict."
			),
			decisive_premises=(ROSSIAN_DUTIES_UPHELD.key, ROSSIAN_DUTIES_VIOLATED.key),
		)

	if not premises.duties_violated:
		perfect_upheld = tuple(
			duty for duty in premises.duties_upheld if duty in PERFECT_OBLIGATIONS
		)
		if perfect_upheld:
			explanation = (
				"The act honors "
				+ _duty_names(premises.duties_upheld)
				+ " and violates none. Because it includes "
				+ _duty_names(perfect_upheld)
				+ ", a duty of perfect obligation, the act includes a prima facie "
				"required component; that does not make the whole act prima facie "
				"required, since the same act may honor other duties or do more."
			)
		else:
			explanation = (
				"The act honors "
				+ _duty_names(premises.duties_upheld)
				+ " and violates none; it is prima facie permitted, though not shown to "
				"include a required component."
			)
		return _RossianBranch(
			branch_id="no_duties_violated",
			verdict=RossianMoralVerdict.NOT_OVERRIDDEN,
			explanation=explanation,
			decisive_premises=(ROSSIAN_DUTIES_UPHELD.key, ROSSIAN_DUTIES_VIOLATED.key),
		)

	if not premises.duties_upheld:
		return _RossianBranch(
			branch_id="no_duties_upheld",
			verdict=RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN,
			explanation=(
				"The act violates "
				+ _duty_names(premises.duties_violated)
				+ "; no upheld duty is listed to set against it, so on the supplied duty "
				"facts the act is prima facie wrong. An empty upheld list is read as the "
				"assessor's finding that no upheld duty falls on this side; the engine "
				"has no completeness premise to verify that reading."
			),
			decisive_premises=(ROSSIAN_DUTIES_UPHELD.key, ROSSIAN_DUTIES_VIOLATED.key),
		)

	# The violated side decides only when every violated tendency is
	# weightier than every upheld tendency, and conversely. A single
	# unranked comparison means the general rules run out.
	every_violated_tendency_weightier = all(
		_is_weightier(
			violated_duty,
			premises.violated_degrees[violated_duty],
			upheld_duty,
			premises.upheld_degrees[upheld_duty],
		)
		for violated_duty in premises.duties_violated
		for upheld_duty in premises.duties_upheld
	)
	every_upheld_tendency_weightier = all(
		_is_weightier(
			upheld_duty,
			premises.upheld_degrees[upheld_duty],
			violated_duty,
			premises.violated_degrees[violated_duty],
		)
		for upheld_duty in premises.duties_upheld
		for violated_duty in premises.duties_violated
	)

	if every_violated_tendency_weightier:
		return _RossianBranch(
			branch_id="violated_tendencies_outweigh_upheld",
			verdict=RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN,
			explanation=(
				"The violated side ("
				+ _duty_names(premises.duties_violated)
				+ ") outweighs the upheld side ("
				+ _duty_names(premises.duties_upheld)
				+ ") under the licensed partial order; the act is prima facie wrong, "
				"not necessarily blameworthy."
			),
			decisive_premises=_ROSSIAN_CONSIDERED_PREMISES,
		)
	if every_upheld_tendency_weightier:
		return _RossianBranch(
			branch_id="upheld_tendencies_outweigh_violated",
			verdict=RossianMoralVerdict.NOT_OVERRIDDEN,
			explanation=(
				"The upheld side ("
				+ _duty_names(premises.duties_upheld)
				+ ") outweighs the violated side ("
				+ _duty_names(premises.duties_violated)
				+ ") under the licensed partial order; the act is prima facie permitted, "
				"not shown to be required."
			),
			decisive_premises=_ROSSIAN_CONSIDERED_PREMISES,
		)
	return _RossianBranch(
		branch_id="unranked_duties_require_judgment",
		verdict=RossianMoralVerdict.JUDGMENT_REQUIRED,
		explanation=(
			"The listed upheld duties ("
			+ _duty_names(premises.duties_upheld)
			+ ") and violated duties ("
			+ _duty_names(premises.duties_violated)
			+ ") conflict, and no general rule ranks them; Rossian judgment about the "
			"particular case is required."
		),
		decisive_premises=_ROSSIAN_CONSIDERED_PREMISES,
	)


@dataclass(frozen=True, slots=True)
class RossianAssessment:
	"""The verdict and the case-specific explanation for one act."""

	verdict: RossianMoralVerdict
	explanation: str

	def __post_init__(self) -> None:
		if not isinstance(self.verdict, RossianMoralVerdict):
			raise TypeError("verdict must be a RossianMoralVerdict member")
		if not isinstance(self.explanation, str) or not self.explanation.strip():
			raise ValueError("explanation must be a non-empty string")


def evaluate_rossian_case(premises: RossianPremises) -> RossianAssessment:
	"""Return the prima facie verdict and its case-specific explanation.

	The explanation distinguishes an act that violates no duty, one that is
	prima facie permitted because its violations are outweighed, and one that
	includes a prima facie required component because it honors a perfect
	obligation. It never asserts all-things-considered actual duty, which
	would require comparing every act open to the agent (RG p. 41).
	"""
	branch = _classify(premises)
	return RossianAssessment(branch.verdict, branch.explanation)


class CorrectedRossianEngine(MoralEngine[RossianPremises, RossianMoralVerdict]):
	"""Compare prima facie tendencies without cardinal weights or a threshold.

	The rule never sums, never compares a score with a threshold, and never
	lets one duty cancel another across the two sides. It reports prima facie
	status only; actual duty would require the comparison of every act open to
	the agent, which these premises do not supply (RG p. 41).
	:func:`evaluate_rossian_case` adds the case-specific explanation of
	whether a ``NOT_OVERRIDDEN`` act is permitted or includes a prima facie
	required component.
	"""

	contract = CORRECTED_ROSSIAN_CONTRACT

	def assess_case(self, action: str, premises: RossianPremises) -> EngineAssessment:
		"""Return the prima facie verdict and the branch that produced it."""
		branch = _classify(premises)
		return EngineAssessment(
			verdict=branch.verdict,
			branch_id=branch.branch_id,
			explanation=branch.explanation,
			decisive_premises=branch.decisive_premises,
			considered_premises=_ROSSIAN_CONSIDERED_PREMISES,
			sources=_ROSSIAN_SOURCES,
			limitations=_ROSSIAN_LIMITATIONS,
		)


# The published class name refers to the one canonical implementation.
RossianEngine = CorrectedRossianEngine


__all__ = [
	"CORRECTED_ROSSIAN_CONTRACT",
	"CorrectedRossianEngine",
	"DutyDegree",
	"PERFECT_OBLIGATIONS",
	"ROSSIAN_CORRECTED_PREMISE_DEFINITIONS",
	"ROSSIAN_DUTIES_UPHELD",
	"ROSSIAN_DUTIES_VIOLATED",
	"ROSSIAN_UPHELD_DEGREES",
	"ROSSIAN_VIOLATED_DEGREES",
	"RossianAssessment",
	"RossianEngine",
	"RossianMoralVerdict",
	"RossianPremises",
	"evaluate_rossian_case",
]
