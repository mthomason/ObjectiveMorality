#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A Mohist engine: inclusive care, benefit to all, and rightness.

The implemented reading follows the Mozi's ethical essays and Fraser's
reconstruction of them as a practice consequentialism. Three things stay
separate:

1. ``mohist.net_benefit_to_all`` is the expected effect on the welfare of
   everyone, the third of the three standards (its "use").
2. ``mohist.no_group_harmed`` is the distribution check on that aggregate: a
   positive total is not yet benefit to all if an affected group is left worse
   off. The premise keeps the engine from licensing a large gain for many at a
   small cost to a minority.
3. ``mohist.scope_of_care`` is whose interests the action includes: inclusive
   care (jian ai), graded care, or exclusion (bie). This is a fact about the
   action's pattern of concern, not a conclusion about its benefit.
4. Rightness (yi) is the engine's verdict, not a supplied premise.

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
from typing import Mapping, Optional

from ..base import MoralEnumBase
from ..contracts import (
	BooleanType,
	EngineContract,
	EnumType,
	IntegerType,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import EngineAssessment, MoralEngine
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
	GROUP_HARM = auto()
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
		if self is MohistMoralValue.GROUP_HARM:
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
		if self is MohistMoralValue.GROUP_HARM:
			return (
				"Leaves an affected group worse off while the total is zero or "
				"positive; that aggregate is not benefit to all (yi)"
			)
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

MOHIST_NO_GROUP_HARMED = PremiseDefinition(
	key="mohist.no_group_harmed",
	title="No affected group is harmed",
	description=(
		"Whether the expected gain leaves every affected group at least as well "
		"off, rather than concentrating the gain while one group bears a loss."
	),
	semantics=(
		"True when the expected net effect does not leave any affected group worse "
		"off. False when at least one affected group is expected to bear a net "
		"loss even though the total for everyone is zero or positive. This is a "
		"distribution check on the aggregate, not a second sum: the Mozi's "
		"standard is benefit to all, and a gain for many that costs a minority is "
		"not yet benefit to all. The premise is supplied by the case author; it "
		"does not name groups, weights, or a baseline, and it does not measure "
		"severity."
	),
	semantics_id="mohist.no_group_harmed.v1",
	owner="mohist",
	value_type=BooleanType(),
	domain_note="True when no affected group bears a net expected loss; false otherwise.",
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
	"""The six leaves the implemented Mohist rule reads, in binding order."""

	net_benefit_to_all: int
	no_group_harmed: bool
	scope_of_care: MohistCareScope
	aggressive_war: bool
	sage_king_precedent: MohistStandardFinding
	empirical_evidence: MohistStandardFinding


MOHIST_CONTRACT = EngineContract(
	engine_id="mohist",
	display_name="Mohist",
	version="2",
	verdict_type=MohistMoralValue,
	premise_type=MohistPremises,
	evaluand="an action or practice",
	question=(
		"Does the action promote inclusive benefit for everyone, pass the "
		"precedent and evidence standards, and avoid leaving any affected group "
		"worse off?"
	),
	interpretation_id="mohist.inclusive-benefit-fraser.v2",
	maturity="defensible-with-limitations",
	public_sources=(
		"Mozi, The Ethical and Political Works of Motse, trans. Yi-Pao Mei (1929)",
		"Chris Fraser, 'Mohism', Stanford Encyclopedia of Philosophy, rev. 2024",
		"Chris Fraser, 'Mohist Canons', Stanford Encyclopedia of Philosophy, rev. 2024",
		"Mencius, trans. James Legge, The Chinese Classics II (1895)",
	),
	bindings=(
		PremiseBinding(
			MOHIST_NET_BENEFIT_TO_ALL,
			"net_benefit_to_all",
			"Expected net welfare effect for everyone; the use standard.",
		),
		PremiseBinding(
			MOHIST_NO_GROUP_HARMED,
			"no_group_harmed",
			"Whether the expected gain leaves every affected group at least as well off.",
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


_CONSIDERED_PREMISES: tuple[str, ...] = (
	MOHIST_NET_BENEFIT_TO_ALL.key,
	MOHIST_NO_GROUP_HARMED.key,
	MOHIST_SCOPE_OF_CARE.key,
	MOHIST_AGGRESSIVE_WAR.key,
	MOHIST_SAGE_KING_PRECEDENT.key,
	MOHIST_EMPIRICAL_EVIDENCE.key,
)


class MohistEngine(MoralEngine[MohistPremises, MohistMoralValue]):
	"""Apply the implemented inclusive-care and benefit reading of the Mozi.

	The rule keeps the aggregate benefit, its distribution, and the scope of
	care apart. Aggressive war and exclusion remain non-tradeable findings. A
	positive aggregate that leaves an affected group worse off is not benefit
	to all, so it is reported as GROUP_HARM rather than RIGHT.
	"""

	contract = MOHIST_CONTRACT

	def assess_case(self, action: str, premises: MohistPremises) -> EngineAssessment:
		"""Return the Mohist rightness verdict and the branch that produced it."""
		# The Mozi condemns aggressive war as unrighteous even when it profits
		# the aggressor. This constraint is not traded against net benefit.
		if premises.aggressive_war:
			return EngineAssessment(
				verdict=MohistMoralValue.AGGRESSIVE_WAR,
				branch_id="aggressive_war",
				explanation=(
					"The action is an offensive war of aggrandizement. The Mozi "
					"condemns that kind of war as unrighteous regardless of its "
					"expected gain, so the benefit standard is not reached."
				),
				decisive_premises=(MOHIST_AGGRESSIVE_WAR.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Mozi, 'Condemning Offensive War I' and 'III' (Mei, pp. 98-115)",),
				limitations=(
					"Classifying a war as aggressive rather than defensive or "
					"Heaven-authorized punishment is a substantive case-author judgment.",
				),
			)

		# Exclusion (bie) is the attitude the Mozi replaces with inclusive care.
		# When it coincides with harm or a zero result, it is the decisive fault.
		if (
			premises.scope_of_care is MohistCareScope.EXCLUSIONARY
			and premises.net_benefit_to_all <= 0
		):
			return EngineAssessment(
				verdict=MohistMoralValue.EXCLUSIONARY,
				branch_id="exclusionary_care_without_positive_benefit",
				explanation=(
					"The action leaves others outside moral concern and does not even "
					"claim a positive expected benefit for everyone. Exclusion is the "
					"attitude inclusive care replaces, so it is the decisive fault."
				),
				decisive_premises=(MOHIST_SCOPE_OF_CARE.key, MOHIST_NET_BENEFIT_TO_ALL.key),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Mozi, 'Inclusive Care I' and 'II' (Mei, pp. 79-82)",),
				limitations=(
					"Exclusion is a supplied classification; the engine does not infer "
					"whose interests the action includes from its text.",
				),
			)

		if premises.net_benefit_to_all < 0:
			return EngineAssessment(
				verdict=MohistMoralValue.HARMFUL,
				branch_id="net_harm",
				explanation=(
					"The expected net effect on everyone's welfare is negative. The "
					"first two standards do not need to be reached: an action expected "
					"to harm the world does not meet the benefit standard."
				),
				decisive_premises=(MOHIST_NET_BENEFIT_TO_ALL.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Mozi, 'Condemning Music', quoted in Fraser, 'Mohism', §7",),
				limitations=(
					"The integer is a supplied summary of wealth, population, and order, "
					"not a measurement.",
				),
			)
		if premises.net_benefit_to_all == 0:
			if not premises.no_group_harmed:
				return EngineAssessment(
					verdict=MohistMoralValue.GROUP_HARM,
					branch_id="zero_aggregate_with_group_harm",
					explanation=(
						"The expected net effect on everyone's welfare is exactly zero, "
						"and at least one affected group is left worse off. Offsetting "
						"gains elsewhere do not make the action benefit to all, so it is "
						"not reported as merely no benefit."
					),
					decisive_premises=(
						MOHIST_NET_BENEFIT_TO_ALL.key,
						MOHIST_NO_GROUP_HARMED.key,
					),
					considered_premises=_CONSIDERED_PREMISES,
					sources=("Mozi, 'Inclusive Care II' (Mei, pp. 81-82)",),
					limitations=(
						"The distribution check is a supplied boolean. It does not name "
						"the harmed group or measure its loss.",
					),
				)
			return EngineAssessment(
				verdict=MohistMoralValue.NO_BENEFIT,
				branch_id="no_net_benefit",
				explanation=(
					"The expected net effect on everyone's welfare is exactly zero, and "
					"no affected group is left worse off. The action neither benefits "
					"nor harms on the aggregate, so it does not meet the benefit "
					"standard."
				),
				decisive_premises=(MOHIST_NET_BENEFIT_TO_ALL.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Mozi, 'Condemning Music', quoted in Fraser, 'Mohism', §7",),
				limitations=(
					"A zero estimate can hide offsetting gains and losses; the "
					"distribution premise checks only whether a group is left worse off.",
				),
			)

		# A positive sum does not excuse excluding others from concern.
		if premises.scope_of_care is MohistCareScope.EXCLUSIONARY:
			return EngineAssessment(
				verdict=MohistMoralValue.EXCLUSIONARY,
				branch_id="exclusionary_care_with_positive_benefit",
				explanation=(
					"The action is expected to produce a positive aggregate benefit, "
					"but it leaves others outside moral concern. A positive sum does "
					"not excuse exclusion; inclusive care is the Mohist standard."
				),
				decisive_premises=(MOHIST_SCOPE_OF_CARE.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Mozi, 'Inclusive Care I' and 'II' (Mei, pp. 79-82)",),
				limitations=(
					"Exclusion is a supplied classification; the engine does not weigh "
					"the excluded group's loss against the aggregate gain.",
				),
			)

		# A claimed benefit must pass the first two standards. OPPOSES from
		# either one blocks the claim; SILENT does not. This gives the first two
		# standards a veto rather than making the third standard decisive, which
		# is an interpretive choice: Fraser suggests the third standard has
		# priority, and the texts do not settle how to weigh a clear benefit
		# against an opposing precedent or observation.
		if premises.sage_king_precedent is MohistStandardFinding.OPPOSES:
			return EngineAssessment(
				verdict=MohistMoralValue.UNESTABLISHED,
				branch_id="sage_king_precedent_opposes",
				explanation=(
					"The claimed benefit is expected to be positive, but the first "
					"standard opposes the action: it contradicts the deeds of the "
					"sage-kings. In this reading an opposing precedent blocks the claim."
				),
				decisive_premises=(MOHIST_SAGE_KING_PRECEDENT.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Mozi, 'Against Fatalism I' (Mei, p. 183); Fraser, 'Mohism', §4",),
				limitations=(
					"The first two standards are given a veto; Fraser suggests the third "
					"standard may have priority, and the texts do not settle the conflict.",
				),
			)
		if premises.empirical_evidence is MohistStandardFinding.OPPOSES:
			return EngineAssessment(
				verdict=MohistMoralValue.UNESTABLISHED,
				branch_id="empirical_evidence_opposes",
				explanation=(
					"The claimed benefit is expected to be positive, but the second "
					"standard opposes it: the evidence of the people's hearing and "
					"sight contradicts the claim. In this reading that evidence blocks it."
				),
				decisive_premises=(MOHIST_EMPIRICAL_EVIDENCE.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Mozi, 'Against Fatalism I' (Mei, p. 183); Fraser, 'Mohism', §4",),
				limitations=(
					"The first two standards are given a veto; Fraser suggests the third "
					"standard may have priority, and the texts do not settle the conflict.",
				),
			)

		# A positive aggregate is not yet benefit to all. If an affected group
		# bears a net expected loss, the distribution check reports it rather
		# than letting the sum license the harm.
		if not premises.no_group_harmed:
			return EngineAssessment(
				verdict=MohistMoralValue.GROUP_HARM,
				branch_id="positive_aggregate_with_group_harm",
				explanation=(
					"The expected aggregate benefit is positive, but at least one "
					"affected group is left worse off. The Mohist standard is benefit "
					"to all, not a larger total that costs a minority, so this is not "
					"right (yi)."
				),
				decisive_premises=(
					MOHIST_NET_BENEFIT_TO_ALL.key,
					MOHIST_NO_GROUP_HARMED.key,
				),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Mozi, 'Inclusive Care II' (Mei, pp. 81-82); Fraser, 'Mohism', §7",),
				limitations=(
					"The distribution check is a supplied boolean. It does not name the "
					"harmed group, measure its loss, or weigh it against the gain.",
				),
			)

		# The early essays' standard is inclusive care. The later Canons allow
		# graded treatment when care remains inclusive ("in care, no degrees; in
		# practice, begin from what is close"), but this engine still marks
		# graded care as PARTIAL_CARE, short of full yi. That is a declared
		# interpretive choice of this first-pass reading, not a claim that the
		# Canons condemn graded care.
		if premises.scope_of_care is MohistCareScope.GRADED:
			return EngineAssessment(
				verdict=MohistMoralValue.PARTIAL_CARE,
				branch_id="graded_care",
				explanation=(
					"The action benefits everyone and harms no group, but its care is "
					"graded rather than inclusive. The early essays' standard is "
					"inclusive care, so the action falls short of full yi; this is a "
					"declared reading, not a claim that the Canons condemn graded care."
				),
				decisive_premises=(MOHIST_SCOPE_OF_CARE.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Mozi, 'Inclusive Care I' and 'II' (Mei, pp. 79-84)",),
				limitations=(
					"The later Canons allow graded treatment while care remains "
					"inclusive; this engine's PARTIAL_CARE is an interpretive choice.",
				),
			)

		if premises.scope_of_care is MohistCareScope.INCLUSIVE:
			return EngineAssessment(
				verdict=MohistMoralValue.RIGHT,
				branch_id="inclusive_benefit_to_all",
				explanation=(
					"The action is expected to benefit everyone, leaves no affected "
					"group worse off, includes everyone in its care, is not aggressive "
					"war, and is not opposed by the precedent or evidence standards. "
					"It is right (yi)."
				),
				decisive_premises=(
					MOHIST_NET_BENEFIT_TO_ALL.key,
					MOHIST_NO_GROUP_HARMED.key,
					MOHIST_SCOPE_OF_CARE.key,
				),
				considered_premises=_CONSIDERED_PREMISES,
				sources=("Mozi, 'Inclusive Care II' (Mei, pp. 81-82); Fraser, 'Mohism', §7",),
				limitations=(
					"Inclusive care is a supplied classification and the benefit is a "
					"supplied aggregate; the engine does not measure either.",
				),
			)

		raise ValueError(f"Unhandled scope of care: {premises.scope_of_care}")

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""An aggressive-war finding decides the case without other premises."""
		if supplied.get(MOHIST_AGGRESSIVE_WAR.key) is not True:
			return None
		return EngineAssessment(
			verdict=MohistMoralValue.AGGRESSIVE_WAR,
			branch_id="aggressive_war_sufficient_subset",
			explanation=(
				"The supplied aggressive-war premise is true. The Mozi's condemnation "
				"of offensive war is lexical in this rule, so the benefit, "
				"distribution, scope, and standard premises are not needed to reach "
				"the verdict."
			),
			decisive_premises=(MOHIST_AGGRESSIVE_WAR.key,),
			considered_premises=(MOHIST_AGGRESSIVE_WAR.key,),
			sources=("Mozi, 'Condemning Offensive War I' and 'III' (Mei, pp. 98-115)",),
			limitations=("The remaining premises were not supplied and were not assessed.",),
		)


__all__ = [
	"MOHIST_AGGRESSIVE_WAR",
	"MOHIST_CONTRACT",
	"MOHIST_EMPIRICAL_EVIDENCE",
	"MOHIST_NET_BENEFIT_TO_ALL",
	"MOHIST_NO_GROUP_HARMED",
	"MOHIST_SAGE_KING_PRECEDENT",
	"MOHIST_SCOPE_OF_CARE",
	"MohistCareScope",
	"MohistEngine",
	"MohistMoralValue",
	"MohistPremises",
	"MohistStandardFinding",
]
