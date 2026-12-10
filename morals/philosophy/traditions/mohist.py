#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A Mohist engine: inclusive care, benefit to all, and rightness.

The implemented reading follows the Mozi's ethical essays and Fraser's
reconstruction of them as a practice consequentialism. Three things stay
separate:

1. ``mohist.net_benefit_to_all`` is the expected effect on the welfare of
   everyone, the third of the three standards (its "use").
2. ``mohist.scope_of_care`` is whose interests the action includes: inclusive
   care (jian ai), graded care, or exclusion (bie). This is a fact about the
   action's pattern of concern, not a conclusion about its benefit.
3. Rightness (yi) is the engine's verdict, not a supplied premise.

The first two standards are supplied as their own premises: the precedent of
the sage-kings and the evidence of the people's senses. The rule treats
aggressive war as wrong even when the expected aggregate benefit is positive,
and it treats exclusion as wrong even when the aggregate benefit is positive.
That is why the engine is not a crude act-utilitarian calculator.

Two weighting choices are interpretive. First, an OPPOSES finding from either
of the first two standards defeats a positive benefit claim; silence does not.
This is stricter than Fraser's suggestion that the third standard has priority,
and the texts do not settle the conflict. Second, the engine marks graded care
as PARTIAL_CARE rather than full RIGHT, even though the later Canons permit
graded treatment when care remains inclusive ("in care, no degrees; in
practice, begin from what is close"). The early essays' inclusive-care ideal is
the standard this first-pass reading implements, and the verdict is a declared
reading rather than a claim that the Canons condemn graded care.

The reading is deliberately incomplete: it does not model Heaven's intention,
the later Mohist Canons, role virtues, or the full Mohist political theory.
Those omissions are recorded on the public research page.
"""

from dataclasses import dataclass
from enum import auto

from ..base import MoralEnumBase
from ..contracts import (
	BooleanType,
	EngineContract,
	EnumType,
	IntegerType,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import MoralEngine
from ..values import MoralValue, PhilosophicalMoralValue


class MohistCareScope(MoralEnumBase):
	"""Whose interests the action's pattern of concern includes."""

	INCLUSIVE = auto()
	GRADED = auto()
	EXCLUSIONARY = auto()


class MohistStandardFinding(MoralEnumBase):
	"""What one of the first two standards says about the action."""

	SUPPORTS = auto()
	OPPOSES = auto()
	SILENT = auto()


class MohistMoralValue(PhilosophicalMoralValue):
	"""What the implemented Mohist reading can conclude about an action."""

	RIGHT = auto()
	PARTIAL_CARE = auto()
	UNESTABLISHED = auto()
	NO_BENEFIT = auto()
	HARMFUL = auto()
	EXCLUSIONARY = auto()
	AGGRESSIVE_WAR = auto()

	def __str__(self) -> str:
		"""Print the verdict as words rather than an underscored name."""
		return self.name.title().replace("_", " ")

	def to_core(self) -> MoralValue:
		"""Map the Mohist verdict onto the shared comparison scale."""
		if self is MohistMoralValue.RIGHT:
			return MoralValue.GOOD
		if self is MohistMoralValue.PARTIAL_CARE:
			return MoralValue.NEUTRAL
		if self is MohistMoralValue.UNESTABLISHED:
			return MoralValue.NEUTRAL
		if self is MohistMoralValue.NO_BENEFIT:
			return MoralValue.NEUTRAL
		if self is MohistMoralValue.HARMFUL:
			return MoralValue.BAD
		if self is MohistMoralValue.EXCLUSIONARY:
			return MoralValue.BAD
		if self is MohistMoralValue.AGGRESSIVE_WAR:
			return MoralValue.BAD
		raise ValueError(f"Unknown Mohist value: {self}")

	def moral_quality(self) -> str:
		"""State what the implemented rule concluded, in Mohist terms."""
		if self is MohistMoralValue.RIGHT:
			return "Inclusive care promotes benefit for all; the action is right (yi)"
		if self is MohistMoralValue.PARTIAL_CARE:
			return "Benefits all, but its graded care falls short of inclusive care"
		if self is MohistMoralValue.UNESTABLISHED:
			return "The claimed benefit is not established by precedent or evidence"
		if self is MohistMoralValue.NO_BENEFIT:
			return "Neither benefits nor harms; it does not meet the benefit standard"
		if self is MohistMoralValue.HARMFUL:
			return "Produces net harm to all; it is not right (yi)"
		if self is MohistMoralValue.EXCLUSIONARY:
			return "Excludes others from moral concern; it is not right (yi)"
		if self is MohistMoralValue.AGGRESSIVE_WAR:
			return "Aggressive war against another state; it is not right (yi)"
		raise ValueError(f"Unknown Mohist value: {self}")


MOHIST_NET_BENEFIT_TO_ALL = PremiseDefinition(
	key="mohist.net_benefit_to_all",
	title="Net benefit to all under heaven",
	description=(
		"The expected net effect of the action on the welfare of everyone, "
		"counting material wealth, population, and social order."
	),
	semantics=(
		"A signed integer estimate supplied by the case author. Positive values "
		"are expected benefit (li), negative values expected harm. It is the "
		"'use' standard of the three fa, not a measurement."
	),
	semantics_id="mohist.net_benefit_to_all.v1",
	owner="mohist",
	value_type=IntegerType(),
	domain_note="Any integer; positive benefits, negative harms, zero is neutral.",
)

MOHIST_SCOPE_OF_CARE = PremiseDefinition(
	key="mohist.scope_of_care",
	title="Scope of care",
	description=(
		"Whose interests the action's pattern of concern includes: everyone "
		"(inclusive care), everyone with priority for close relations (graded "
		"care), or only one's own group, with others excluded (bie)."
	),
	semantics=(
		"INCLUSIVE includes everyone without priority; GRADED keeps everyone in "
		"concern but gives close relations priority in treatment; EXCLUSIONARY "
		"leaves others outside moral concern (bie). The later Canons allow graded "
		'treatment while holding care equal ("in care, no degrees; in practice, '
		'begin from what is close"). This engine still marks GRADED as falling '
		"short of the early essays' inclusive-care standard; that is a declared "
		"interpretive choice, not a claim that the Canons condemn graded care. "
		"The premise is descriptive and is not a conclusion about expected benefit "
		"or rightness."
	),
	semantics_id="mohist.scope_of_care.v1",
	owner="mohist",
	value_type=EnumType(MohistCareScope),
	domain_note="INCLUSIVE, GRADED, or EXCLUSIONARY.",
)

MOHIST_AGGRESSIVE_WAR = PremiseDefinition(
	key="mohist.aggressive_war",
	title="Aggressive war",
	description=(
		"True when the action is an offensive war of aggrandizement against "
		"another state, rather than defensive force or a punishment the Mohists "
		"attribute to Heaven's mandate."
	),
	semantics=(
		"A boolean classification of the action's kind. True marks the kind of "
		"war the Mozi condemns as unrighteous regardless of its expected gain."
	),
	semantics_id="mohist.aggressive_war.v1",
	owner="mohist",
	value_type=BooleanType(),
	domain_note="True for offensive war; false for defensive or punitive force.",
)

MOHIST_SAGE_KING_PRECEDENT = PremiseDefinition(
	key="mohist.sage_king_precedent",
	title="Sage-king precedent",
	description=(
		"Whether the deeds of the ancient sage-kings support the action or "
		"practice, oppose it, or are silent."
	),
	semantics=(
		"The first of the three fa: the 'root' in historical precedent. SUPPORTS "
		"means the practice has a precedent; OPPOSES means it contradicts one; "
		"SILENT means no clear precedent is available."
	),
	semantics_id="mohist.sage_king_precedent.v1",
	owner="mohist",
	value_type=EnumType(MohistStandardFinding),
	domain_note="SUPPORTS, OPPOSES, or SILENT.",
)

MOHIST_EMPIRICAL_EVIDENCE = PremiseDefinition(
	key="mohist.empirical_evidence",
	title="Empirical evidence",
	description=(
		"Whether the senses of hearing and sight of the people support the "
		"claimed benefit, contradict it, or provide no evidence."
	),
	semantics=(
		"The second of the three fa: the empirical 'source' of a claim. SUPPORTS "
		"means the claimed benefit is observed; OPPOSES means observation "
		"contradicts it; SILENT means there is no evidence either way."
	),
	semantics_id="mohist.empirical_evidence.v1",
	owner="mohist",
	value_type=EnumType(MohistStandardFinding),
	domain_note="SUPPORTS, OPPOSES, or SILENT.",
)


@dataclass(frozen=True, slots=True)
class MohistPremises:
	"""The five leaves the implemented Mohist rule reads."""

	net_benefit_to_all: int
	scope_of_care: MohistCareScope
	aggressive_war: bool
	sage_king_precedent: MohistStandardFinding
	empirical_evidence: MohistStandardFinding


MOHIST_CONTRACT = EngineContract(
	engine_id="mohist",
	display_name="Mohist",
	version="1",
	verdict_type=MohistMoralValue,
	premise_type=MohistPremises,
	bindings=(
		PremiseBinding(
			MOHIST_NET_BENEFIT_TO_ALL,
			"net_benefit_to_all",
			"Expected net welfare effect for everyone; the use standard.",
		),
		PremiseBinding(
			MOHIST_SCOPE_OF_CARE,
			"scope_of_care",
			"Whether care is inclusive, graded, or exclusionary.",
		),
		PremiseBinding(
			MOHIST_AGGRESSIVE_WAR,
			"aggressive_war",
			"Whether the action is an offensive war of aggrandizement.",
		),
		PremiseBinding(
			MOHIST_SAGE_KING_PRECEDENT,
			"sage_king_precedent",
			"Whether the sage-kings' deeds support, oppose, or are silent.",
		),
		PremiseBinding(
			MOHIST_EMPIRICAL_EVIDENCE,
			"empirical_evidence",
			"Whether the people's hearing and sight support the claimed benefit.",
		),
	),
)


class MohistEngine(MoralEngine[MohistPremises, MohistMoralValue]):
	"""Apply the implemented inclusive-care and benefit reading of the Mozi."""

	contract = MOHIST_CONTRACT

	def evaluate_case(self, action: str, premises: MohistPremises) -> MohistMoralValue:
		"""Return the Mohist rightness verdict for the action's premises."""
		# The Mozi condemns aggressive war as unrighteous even when it profits
		# the aggressor. This constraint is not traded against net benefit.
		if premises.aggressive_war:
			return MohistMoralValue.AGGRESSIVE_WAR

		# Exclusion (bie) is the attitude the Mozi replaces with inclusive care.
		# When it coincides with harm or a zero result, it is the decisive fault.
		if premises.scope_of_care is MohistCareScope.EXCLUSIONARY:
			if premises.net_benefit_to_all <= 0:
				return MohistMoralValue.EXCLUSIONARY

		if premises.net_benefit_to_all < 0:
			return MohistMoralValue.HARMFUL
		if premises.net_benefit_to_all == 0:
			return MohistMoralValue.NO_BENEFIT

		# A positive sum does not excuse excluding others from concern.
		if premises.scope_of_care is MohistCareScope.EXCLUSIONARY:
			return MohistMoralValue.EXCLUSIONARY

		# A claimed benefit must pass the first two standards. OPPOSES from
		# either one blocks the claim; SILENT does not. This gives the first two
		# standards a veto rather than making the third standard decisive, which
		# is an interpretive choice: Fraser suggests the third standard has
		# priority, and the texts do not settle how to weigh a clear benefit
		# against an opposing precedent or observation.
		if premises.sage_king_precedent is MohistStandardFinding.OPPOSES:
			return MohistMoralValue.UNESTABLISHED
		if premises.empirical_evidence is MohistStandardFinding.OPPOSES:
			return MohistMoralValue.UNESTABLISHED

		# The early essays' standard is inclusive care. The later Canons allow
		# graded treatment when care remains inclusive ("in care, no degrees; in
		# practice, begin from what is close"), but this engine still marks
		# graded care as PARTIAL_CARE, short of full yi. That is a declared
		# interpretive choice of this first-pass reading, not a claim that the
		# Canons condemn graded care.
		if premises.scope_of_care is MohistCareScope.GRADED:
			return MohistMoralValue.PARTIAL_CARE

		if premises.scope_of_care is MohistCareScope.INCLUSIVE:
			return MohistMoralValue.RIGHT

		raise ValueError(f"Unhandled scope of care: {premises.scope_of_care}")


__all__ = [
	"MOHIST_AGGRESSIVE_WAR",
	"MOHIST_CONTRACT",
	"MOHIST_EMPIRICAL_EVIDENCE",
	"MOHIST_NET_BENEFIT_TO_ALL",
	"MOHIST_SAGE_KING_PRECEDENT",
	"MOHIST_SCOPE_OF_CARE",
	"MohistCareScope",
	"MohistEngine",
	"MohistMoralValue",
	"MohistPremises",
	"MohistStandardFinding",
]
