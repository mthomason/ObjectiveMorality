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
The public research page states this limitation.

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
from ..engine import MoralEngine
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
				"explanation states whether it is prima facie permitted or required."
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
	version="2",
	verdict_type=RossianMoralVerdict,
	premise_type=RossianPremises,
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


def _evaluate_premises(premises: RossianPremises) -> RossianMoralVerdict:
	"""Return the verdict the corrected prima facie comparison derives."""
	# A duty without a degree is not a tendency with zero weight; it is a
	# missing fact. Missing duty information is distinct from a conflict.
	if not _degrees_are_complete(premises.duties_upheld, premises.upheld_degrees):
		return RossianMoralVerdict.INSUFFICIENT_INFORMATION
	if not _degrees_are_complete(premises.duties_violated, premises.violated_degrees):
		return RossianMoralVerdict.INSUFFICIENT_INFORMATION

	# No listed duties at all is an empty assessment, not a genuine
	# conflict and not a neutral verdict.
	if not premises.duties_upheld and not premises.duties_violated:
		return RossianMoralVerdict.INSUFFICIENT_INFORMATION

	if not premises.duties_violated:
		return RossianMoralVerdict.NOT_OVERRIDDEN
	if not premises.duties_upheld:
		return RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN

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
		return RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN
	if every_upheld_tendency_weightier:
		return RossianMoralVerdict.NOT_OVERRIDDEN
	return RossianMoralVerdict.JUDGMENT_REQUIRED


def _missing_degrees(
	duties: tuple[DutyType, ...],
	degrees: Mapping[DutyType, DutyDegree],
) -> str:
	"""Return the names of the listed duties that have no degree."""
	return _duty_names(tuple(duty for duty in duties if duty not in degrees))


def _explain_verdict(premises: RossianPremises, verdict: RossianMoralVerdict) -> str:
	"""Return the case-specific explanation for one prima facie verdict.

	The verdict enum is case-neutral, so it cannot say whether a
	``NOT_OVERRIDDEN`` act is permitted or required. This explanation reads
	the duty lists and distinguishes the no-violation, permitted, and
	required cases. It is not a claim about all-things-considered duty.
	"""
	if verdict is RossianMoralVerdict.INSUFFICIENT_INFORMATION:
		if not premises.duties_upheld and not premises.duties_violated:
			return (
				"No duties are listed, so no prima facie verdict can be derived; "
				"this is missing information, not a neutral verdict."
			)
		missing_upheld = _missing_degrees(premises.duties_upheld, premises.upheld_degrees)
		missing_violated = _missing_degrees(premises.duties_violated, premises.violated_degrees)
		missing_parts: list[str] = []
		if missing_upheld:
			missing_parts.append(f"upheld duties without a degree: {missing_upheld}")
		if missing_violated:
			missing_parts.append(f"violated duties without a degree: {missing_violated}")
		return (
			"The duty facts are incomplete ("
			+ "; ".join(missing_parts)
			+ "); no prima facie verdict can be derived."
		)

	if verdict is RossianMoralVerdict.JUDGMENT_REQUIRED:
		return (
			"The listed upheld duties ("
			+ _duty_names(premises.duties_upheld)
			+ ") and violated duties ("
			+ _duty_names(premises.duties_violated)
			+ ") conflict, and no general rule ranks them; Rossian judgment about "
			"the particular case is required."
		)

	if verdict is RossianMoralVerdict.PRIMA_FACIE_OVERRIDDEN:
		if not premises.duties_upheld:
			return (
				"The act violates "
				+ _duty_names(premises.duties_violated)
				+ "; no upheld duty is listed to set against it, so the act is "
				"prima facie wrong."
			)
		return (
			"The violated side ("
			+ _duty_names(premises.duties_violated)
			+ ") outweighs the upheld side ("
			+ _duty_names(premises.duties_upheld)
			+ "); the act is prima facie wrong, not necessarily blameworthy."
		)

	# NOT_OVERRIDDEN: distinguish no violation, permission, and requirement.
	if not premises.duties_violated:
		perfect_upheld = tuple(
			duty for duty in premises.duties_upheld if duty in PERFECT_OBLIGATIONS
		)
		if perfect_upheld:
			return (
				"The act honors "
				+ _duty_names(premises.duties_upheld)
				+ " and violates none; because it includes "
				+ _duty_names(perfect_upheld)
				+ ", a duty of perfect obligation, the act is prima facie required, "
				"not merely permitted."
			)
		return (
			"The act honors "
			+ _duty_names(premises.duties_upheld)
			+ " and violates none; it is prima facie permitted, though not shown to "
			"be required."
		)
	return (
		"The violated side is outweighed by the upheld side ("
		+ _duty_names(premises.duties_upheld)
		+ "); the act is prima facie permitted, not required."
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
	is prima facie required because it honors a perfect obligation. It never
	asserts all-things-considered actual duty, which would require comparing
	every act open to the agent (RG p. 41).
	"""
	verdict = _evaluate_premises(premises)
	return RossianAssessment(verdict, _explain_verdict(premises, verdict))


class CorrectedRossianEngine(MoralEngine[RossianPremises, RossianMoralVerdict]):
	"""Compare prima facie tendencies without cardinal weights or a threshold.

	The rule never sums, never compares a score with a threshold, and never
	lets one duty cancel another across the two sides. It reports prima facie
	status only; actual duty would require the comparison of every act open to
	the agent, which these premises do not supply (RG p. 41).
	:func:`evaluate_rossian_case` adds the case-specific explanation of
	whether a ``NOT_OVERRIDDEN`` act is permitted or required.
	"""

	contract = CORRECTED_ROSSIAN_CONTRACT

	def evaluate_case(self, action: str, premises: RossianPremises) -> RossianMoralVerdict:
		"""Return the verdict the corrected prima facie comparison derives."""
		return evaluate_rossian_case(premises).verdict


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
