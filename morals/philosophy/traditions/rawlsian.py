#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Rawls's justice as fairness, read as an institutional rule.

Justice as fairness evaluates the basic structure of society: the political
constitution, the legal system, the economy, the family, and other major
institutions that distribute fundamental rights and duties. The evaluand is a
basic-structure institution or policy arrangement, not an individual act.

The engine applies the two principles in their lexical order:

1. equal basic liberties;
2. fair equality of opportunity;
3. the difference principle.

A violation of the first principle is decisive even when the distribution is
otherwise favorable. Within the second principle, fair equality of opportunity
is decisive before the difference principle. The difference principle is
implemented as a maximin comparison: the least advantaged under the assessed
institution must be at least as well off, on the assessor's primary-goods
index, as under the best feasible alternative arrangement that satisfies the
two prior requirements.

The engine is a lexical aggregator plus a maximin comparison over five
assessor findings, not a self-contained Rawlsian assessment and not a
measurement device. The assessor supplies the liberties judgment, the
fair-value judgment, the opportunity judgment, the primary-goods index, and
the best-alternative index.
The assessor also chooses the least-advantaged group, the primary-goods
components and weights, the feasible alternatives, and whether those
alternatives satisfy the prior principles. The engine applies the lexical order
and the maximin comparison; it does not derive, measure, or audit the supplied
assessments. In particular, ``equal_basic_liberties`` and
``fair_equality_of_opportunity`` are principle conclusions already reached by
the assessor and relabeled by the engine. The public research page records that
division of labor.

The first principle and fair equality of opportunity have a defensible
early-conclusion structure, so the engine publishes a partial judgment for
them. When an exact first-principle or fair-value finding is false, or an
exact opportunity finding is false, that supplied finding decides the verdict
even if the distribution facts are missing; the runner marks the unrelated
facts absent and the decision records a partial basis. Fair value is not
conclusive unless equal basic liberties are supplied True, because a
lexically prior equal-liberties violation would give a different first-principle
verdict. The difference principle has no such structure: it requires full
readiness of the five premises, because its maximin comparison needs both
indices and the prior principles. This is a conditional-readiness
demonstration, not a general relaxation of readiness.

Scope is not a verdict. An object outside the basic structure is expressed by
inapplicable assessments of the institutional premises. The runner then returns
an undetermined decision with the inapplicable premise keys and no value. The
engine does not project scope onto the shared ``NEUTRAL`` comparison value and
does not fall back to a trust proxy. If the assessor supplies exact dimension
facts for an object outside the basic structure, the engine cannot detect the
scope error; applicability is the assessor's responsibility.

``RawlsianJusticeAsFairnessEngine`` is the corrected institutional engine.
The canonical 0.8 registry binds it under the released engine ID
``rawlsian``. The published name ``RawlsianEngine`` refers to the same class.
The version 1 trust-sign proxy is preserved in the immutable 0.7.0 release.
"""

from dataclasses import dataclass
from enum import auto
from typing import Mapping, Optional

from ..contracts import (
	BooleanType,
	EngineContract,
	IntegerRange,
	IntegerType,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import EngineAssessment, MoralEngine
from ..values import MoralValue, PhilosophicalMoralValue


class RawlsianInstitutionalVerdict(PhilosophicalMoralValue):
	"""What the implemented institutional reading can conclude.

	Each determined member names the principle that failed. The lexical order
	is therefore visible in the verdict, not only in the rule's branch order.
	An object outside the basic structure has no member here: the runner reports
	it as inapplicable, because justice as fairness does not assign it a justice
	judgment. The first-pass ``OUTSIDE_BASIC_STRUCTURE`` member was removed for
	that reason; it projected a scope finding onto ``MoralValue.NEUTRAL``. The
	first-pass ``UNJUST_BASIC_STRUCTURE`` member is replaced by the three
	principle-specific failure members, so the lexical order is visible.
	"""

	JUST_BASIC_STRUCTURE = auto()
	VIOLATES_EQUAL_BASIC_LIBERTIES = auto()
	VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES = auto()
	VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY = auto()
	VIOLATES_DIFFERENCE_PRINCIPLE = auto()

	def to_core(self) -> MoralValue:
		"""Map the institutional verdict to the shared comparison projection."""
		if self is RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE:
			return MoralValue.GOOD
		if (
			self is RawlsianInstitutionalVerdict.VIOLATES_EQUAL_BASIC_LIBERTIES
			or self is RawlsianInstitutionalVerdict.VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES
			or self is RawlsianInstitutionalVerdict.VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY
			or self is RawlsianInstitutionalVerdict.VIOLATES_DIFFERENCE_PRINCIPLE
		):
			return MoralValue.BAD
		raise ValueError(f"Unhandled Rawlsian institutional verdict: {self}")

	def moral_quality(self) -> str:
		"""Describe the principle the institutional rule found violated, or none.

		The qualities attribute the principle conclusions to the assessor. The
		engine applies the lexical order and the maximin comparison; it does not
		derive those conclusions from the action.
		"""
		if self is RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE:
			return (
				"The assessor reports equal basic liberties and their fair value, "
				"fair equality of opportunity, and a least-advantaged index at least "
				"as high as the best feasible alternative; on those findings the "
				"basic structure satisfies the two principles"
			)
		if self is RawlsianInstitutionalVerdict.VIOLATES_EQUAL_BASIC_LIBERTIES:
			return (
				"The assessor's first-principle finding is that some citizens do "
				"not have the same secure basic liberties; the engine treats that "
				"supplied finding as lexically decisive"
			)
		if self is RawlsianInstitutionalVerdict.VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES:
			return (
				"The assessor finds that the equal political liberties lack their "
				"fair value: economic and social inequality controls political "
				"influence. The first principle requires both the equal liberties "
				"and their fair value, so the engine treats that finding as "
				"lexically decisive"
			)
		if self is RawlsianInstitutionalVerdict.VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY:
			return (
				"The assessor's opportunity finding is that class origin determines "
				"educational and economic prospects; the engine treats that "
				"supplied finding as a violation of fair equality of opportunity "
				"and as prior to the difference principle"
			)
		if self is RawlsianInstitutionalVerdict.VIOLATES_DIFFERENCE_PRINCIPLE:
			return (
				"The assessor's least-advantaged index is below the assessor's best "
				"feasible alternative that satisfies the prior principles; the "
				"engine treats that supplied comparison as a difference-principle "
				"violation"
			)
		raise ValueError(f"Unhandled Rawlsian institutional verdict: {self}")


RAWLSIAN_EQUAL_BASIC_LIBERTIES = PremiseDefinition(
	key="rawlsian.equal_basic_liberties",
	title="Equal basic liberties",
	description="Whether every citizen is secure in the same scheme of basic liberties.",
	semantics=(
		"True when the basic structure secures the same basic liberties for every "
		"citizen: liberty of conscience and thought, freedom of speech and assembly, "
		"the political liberties, freedom of the person, and the rule of law. False "
		"when some citizens have lesser or insecure basic liberties. The assessor "
		"judges which liberties are basic, whether the scheme is fully adequate, and "
		"whether it is equally secured. The engine applies the first principle's "
		"lexical priority; it does not derive this judgment."
	),
	semantics_id="rawlsian.equal_basic_liberties.v1",
	owner="rawlsian",
	value_type=BooleanType(),
	domain_note="A boolean; false means the first principle is violated.",
)

RAWLSIAN_FAIR_VALUE_OF_POLITICAL_LIBERTIES = PremiseDefinition(
	key="rawlsian.fair_value_of_political_liberties",
	title="Fair value of the political liberties",
	description=("Whether the equal political liberties have their fair value for every citizen."),
	semantics=(
		"True when citizens similarly endowed and motivated have roughly the same "
		"chance to take part in and influence the political process regardless of "
		"economic and social class, and when public debate and parties are not "
		"controlled by private wealth. False when greater private means control "
		"public debate or give some citizens a preponderant influence over "
		"legislation. Rawls distinguishes the equal political liberties from their "
		"fair value and includes both in the first principle; fair value is not a "
		"welfare benefit traded against liberty. The assessor supplies this "
		"judgment; the engine does not measure wealth, influence, or party finance."
	),
	semantics_id="rawlsian.fair_value_of_political_liberties.v1",
	owner="rawlsian",
	value_type=BooleanType(),
	domain_note=("A boolean; false means the equal political liberties lack their fair value."),
)

RAWLSIAN_FAIR_EQUALITY_OF_OPPORTUNITY = PremiseDefinition(
	key="rawlsian.fair_equality_of_opportunity",
	title="Fair equality of opportunity",
	description=(
		"Whether positions of advantage are open to all under fair equality of opportunity."
	),
	semantics=(
		"True when citizens with similar talents and willingness to use them have "
		"similar educational and economic prospects regardless of the social class "
		"into which they were born. False when class origin determines access to "
		"education, training, or positions. The assessor judges similarity of "
		"talents, the relevant prospects, and whether the requirement is met. The "
		"engine applies the requirement's priority over the difference principle; "
		"it does not derive this judgment."
	),
	semantics_id="rawlsian.fair_equality_of_opportunity.v1",
	owner="rawlsian",
	value_type=BooleanType(),
	domain_note="A boolean; false means the opportunity requirement is violated.",
)

RAWLSIAN_LEAST_ADVANTAGED_POSITION = PremiseDefinition(
	key="rawlsian.least_advantaged_position",
	title="Least advantaged primary-goods index",
	description=(
		"The assessor's primary-goods index for the least advantaged under the "
		"assessed institution."
	),
	semantics=(
		"A non-negative integer ordinal index of the primary goods available to the "
		"least advantaged group under the assessed institution. The assessor "
		"chooses the group, the primary-goods components, their weights, and the "
		"aggregation. Rawls's list includes basic rights and liberties, freedom of "
		"movement and occupation, powers of office, income and wealth, and the "
		"social bases of self-respect; one integer is a coarse comparison device, "
		"not Rawls's own metric. The index must be comparable with the "
		"best-alternative index. The engine does not derive it from income, "
		"wealth, utility, or any other premise."
	),
	semantics_id="rawlsian.least_advantaged_position.v1",
	owner="rawlsian",
	value_type=IntegerType(),
	domain_note=(
		"A non-negative ordinal index; higher means more primary goods for the "
		"least advantaged. It is not a monetary measure."
	),
	domain_constraint=IntegerRange(minimum=0),
)

RAWLSIAN_BEST_ALTERNATIVE_LEAST_ADVANTAGED_POSITION = PremiseDefinition(
	key="rawlsian.best_alternative_least_advantaged_position",
	title="Best feasible alternative for the least advantaged",
	description=(
		"The highest primary-goods index the least advantaged could attain under a "
		"feasible alternative arrangement that satisfies the prior principles."
	),
	semantics=(
		"The maximum index attainable by the least advantaged under a feasible "
		"basic-structure arrangement other than the assessed arrangement, where "
		"that alternative also satisfies equal basic liberties and fair equality of "
		"opportunity. A feasible equal distribution is one candidate; the maximum "
		"is taken over every feasible alternative that satisfies the prior "
		"principles. The assessor identifies the feasible set, verifies the "
		"alternatives' compliance with the prior principles, and supplies the "
		"maximum. The engine only compares the two indices. If no such alternative "
		"is identified, the premise is absent and the decision is undetermined; do "
		"not supply the assessed institution's own index as the alternative."
	),
	semantics_id="rawlsian.best_alternative_least_advantaged_position.v1",
	owner="rawlsian",
	value_type=IntegerType(),
	domain_note=(
		"A non-negative ordinal index; it is the comparison maximum among feasible "
		"alternatives, not the status quo and not the assessed institution's own index."
	),
	domain_constraint=IntegerRange(minimum=0),
)


@dataclass(frozen=True, slots=True)
class RawlsianInstitutionalPremises:
	"""The institutional facts the corrected Rawlsian rule reads."""

	equal_basic_liberties: bool
	fair_value_of_political_liberties: bool
	fair_equality_of_opportunity: bool
	least_advantaged_position: int
	best_alternative_least_advantaged_position: int


RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT = EngineContract(
	engine_id="rawlsian",
	display_name="Rawlsian",
	version="4",
	verdict_type=RawlsianInstitutionalVerdict,
	premise_type=RawlsianInstitutionalPremises,
	evaluand="a basic-structure institution or policy arrangement",
	question=(
		"Does the assessed basic-structure arrangement satisfy equal basic "
		"liberties and their fair value, fair equality of opportunity, and the "
		"difference principle in lexical order?"
	),
	interpretation_id="rawlsian.institutional-lexical-maximin.v4",
	maturity="preview",
	public_sources=(
		"Rawls, 'Justice as Fairness', The Philosophical Review 67(2) (1958)",
		"Rawls, A Theory of Justice, rev. ed. (1999)",
		"Rawls, 'Justice as Fairness: Political not Metaphysical', Philosophy & "
		"Public Affairs 14(3) (1985)",
		"Stanford Encyclopedia of Philosophy: Wenar, 'John Rawls' (revision 2025)",
	),
	bindings=(
		PremiseBinding(
			RAWLSIAN_EQUAL_BASIC_LIBERTIES,
			"equal_basic_liberties",
			"Whether the first principle's equal basic liberties are secured.",
		),
		PremiseBinding(
			RAWLSIAN_FAIR_VALUE_OF_POLITICAL_LIBERTIES,
			"fair_value_of_political_liberties",
			"Whether the equal political liberties have their fair value.",
		),
		PremiseBinding(
			RAWLSIAN_FAIR_EQUALITY_OF_OPPORTUNITY,
			"fair_equality_of_opportunity",
			"Whether fair equality of opportunity is secured.",
		),
		PremiseBinding(
			RAWLSIAN_LEAST_ADVANTAGED_POSITION,
			"least_advantaged_position",
			"The least advantaged group's primary-goods index under this institution.",
		),
		PremiseBinding(
			RAWLSIAN_BEST_ALTERNATIVE_LEAST_ADVANTAGED_POSITION,
			"best_alternative_least_advantaged_position",
			"The best feasible alternative index for the least advantaged.",
		),
	),
)


_RAWLSIAN_CONSIDERED_PREMISES: tuple[str, ...] = (
	RAWLSIAN_EQUAL_BASIC_LIBERTIES.key,
	RAWLSIAN_FAIR_VALUE_OF_POLITICAL_LIBERTIES.key,
	RAWLSIAN_FAIR_EQUALITY_OF_OPPORTUNITY.key,
	RAWLSIAN_LEAST_ADVANTAGED_POSITION.key,
	RAWLSIAN_BEST_ALTERNATIVE_LEAST_ADVANTAGED_POSITION.key,
)

_RAWLSIAN_SOURCES: tuple[str, ...] = (
	"Rawls, 'Justice as Fairness', The Philosophical Review 67(2) (1958)",
	"Rawls, A Theory of Justice, rev. ed. (1999), §§11-13, 36",
	"Rawls, 'Justice as Fairness: Political not Metaphysical', Philosophy & Public "
	"Affairs 14(3) (1985)",
	"Stanford Encyclopedia of Philosophy: Wenar, 'John Rawls' (revision 2025)",
)

_RAWLSIAN_LIMITATIONS: tuple[str, ...] = (
	"The assessor supplies every principle finding and both primary-goods indices; the "
	"engine applies lexical order and maximin without deriving or auditing them.",
	"The primary-goods index is one ordinal comparison device, not Rawls's own metric.",
	"The engine does not decide scope, identify the least advantaged, or verify that "
	"the best alternative satisfies the prior principles.",
	"Rawls's difference principle is a principle of reciprocity in a property-owning "
	"democracy or liberal socialist regime; the engine's maximin comparison does not "
	"distinguish those regimes from a welfare state or assess the background "
	"institutions that disperse productive assets.",
)


class RawlsianJusticeAsFairnessEngine(
	MoralEngine[RawlsianInstitutionalPremises, RawlsianInstitutionalVerdict]
):
	"""Evaluate a basic-structure institution against Rawls's two principles.

	The engine is a lexical aggregator plus a maximin comparison over five
	assessor findings. It applies the first principle before the second, and
	fair equality of opportunity before the difference principle. The difference
	principle is a maximin comparison: the least advantaged must be at least as
	well off as under the best feasible alternative arrangement that satisfies
	the prior principles. The action text names the institution or policy under
	assessment; the verdict depends only on the five institutional premises.

	``equal_basic_liberties`` and ``fair_equality_of_opportunity`` are principle
	conclusions the assessor has already reached. The engine relabels them as
	first- and second-principle verdicts; it does not derive them. It also does
	not decide scope, construct the primary-goods index, identify the
	least-advantaged group, determine feasibility, or verify that the best
	alternative satisfies the prior principles. See the premise semantics and
	the public research page.

	The first principle and fair equality of opportunity publish a partial
	judgment: an exact violation of either is decisive even when the
	distribution facts are absent. The difference principle does not: its
	maximin comparison needs full readiness of the five premises.
	"""

	contract = RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT

	def assess_case(self, action: str, premises: RawlsianInstitutionalPremises) -> EngineAssessment:
		"""Return the institutional verdict and the principle that decided it."""
		# The first principle is lexically prior to the second. Unequal basic
		# liberties are unjust even when the distribution is otherwise favorable.
		if not premises.equal_basic_liberties:
			return EngineAssessment(
				verdict=RawlsianInstitutionalVerdict.VIOLATES_EQUAL_BASIC_LIBERTIES,
				branch_id="unequal_basic_liberties",
				explanation=(
					"The assessor finds that citizens do not have the same secure basic "
					"liberties. The first principle is lexically prior to fair equality "
					"of opportunity and the difference principle, so that finding decides "
					"the verdict even if the distribution is otherwise favorable."
				),
				decisive_premises=(RAWLSIAN_EQUAL_BASIC_LIBERTIES.key,),
				considered_premises=_RAWLSIAN_CONSIDERED_PREMISES,
				sources=_RAWLSIAN_SOURCES,
				limitations=_RAWLSIAN_LIMITATIONS,
			)

		# Rawls distinguishes the equal political liberties from their fair
		# value and includes both in the first principle. A scheme whose
		# political influence tracks wealth fails the first principle even when
		# the same liberties are formally guaranteed.
		if not premises.fair_value_of_political_liberties:
			return EngineAssessment(
				verdict=(RawlsianInstitutionalVerdict.VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES),
				branch_id="political_liberties_without_fair_value",
				explanation=(
					"The assessor finds that the equal political liberties lack their "
					"fair value: economic and social inequality controls political "
					"influence, so citizens do not have roughly the same chance to take "
					"part in and influence the political process. Rawls treats fair "
					"value as part of the first principle, which is lexically prior to "
					"fair equality of opportunity and the difference principle. The "
					"finding therefore decides the verdict even if the distribution is "
					"otherwise favorable."
				),
				decisive_premises=(
					RAWLSIAN_EQUAL_BASIC_LIBERTIES.key,
					RAWLSIAN_FAIR_VALUE_OF_POLITICAL_LIBERTIES.key,
				),
				considered_premises=_RAWLSIAN_CONSIDERED_PREMISES,
				sources=_RAWLSIAN_SOURCES,
				limitations=_RAWLSIAN_LIMITATIONS,
			)

		# Within the second principle, fair equality of opportunity is prior to
		# the difference principle. An unfair opportunity structure is unjust even
		# when the least advantaged position is high.
		if not premises.fair_equality_of_opportunity:
			return EngineAssessment(
				verdict=(RawlsianInstitutionalVerdict.VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY),
				branch_id="unfair_equality_of_opportunity",
				explanation=(
					"The assessor finds that fair equality of opportunity is not "
					"secured, while equal basic liberties are secured. Fair equality of "
					"opportunity is prior to the difference principle, so the "
					"opportunity finding decides the verdict even if the least "
					"advantaged position is high."
				),
				decisive_premises=(
					RAWLSIAN_EQUAL_BASIC_LIBERTIES.key,
					RAWLSIAN_FAIR_EQUALITY_OF_OPPORTUNITY.key,
				),
				considered_premises=_RAWLSIAN_CONSIDERED_PREMISES,
				sources=_RAWLSIAN_SOURCES,
				limitations=_RAWLSIAN_LIMITATIONS,
			)

		# The difference principle selects the arrangement that does best for the
		# least advantaged. The assessor's comparison maximum is the best feasible
		# alternative that satisfies the prior principles. Rawls presents the
		# principle as a principle of reciprocity for a property-owning democracy
		# or liberal socialist regime, not a welfare-state transfer rule. A
		# position below that maximum violates the principle; equality with it
		# satisfies it.
		least_advantaged_position = premises.least_advantaged_position
		best_alternative_position = premises.best_alternative_least_advantaged_position
		if least_advantaged_position < best_alternative_position:
			return EngineAssessment(
				verdict=RawlsianInstitutionalVerdict.VIOLATES_DIFFERENCE_PRINCIPLE,
				branch_id="least_advantaged_below_best_alternative",
				explanation=(
					"The assessor's least-advantaged index is "
					+ str(least_advantaged_position)
					+ ", below the best feasible alternative's "
					+ str(best_alternative_position)
					+ ". Equal basic liberties and fair equality of opportunity are "
					"secured, so the arrangement fails the difference principle's "
					"maximin comparison."
				),
				decisive_premises=(
					RAWLSIAN_LEAST_ADVANTAGED_POSITION.key,
					RAWLSIAN_BEST_ALTERNATIVE_LEAST_ADVANTAGED_POSITION.key,
				),
				considered_premises=_RAWLSIAN_CONSIDERED_PREMISES,
				sources=_RAWLSIAN_SOURCES,
				limitations=_RAWLSIAN_LIMITATIONS,
			)

		return EngineAssessment(
			verdict=RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE,
			branch_id="just_basic_structure",
			explanation=(
				"The assessor reports equal basic liberties and their fair value, "
				"fair equality of opportunity, and a least-advantaged index of "
				+ str(least_advantaged_position)
				+ " that is at least the best feasible alternative's "
				+ str(best_alternative_position)
				+ ". On those findings the basic structure satisfies the two "
				"principles."
			),
			decisive_premises=_RAWLSIAN_CONSIDERED_PREMISES,
			considered_premises=_RAWLSIAN_CONSIDERED_PREMISES,
			sources=_RAWLSIAN_SOURCES,
			limitations=_RAWLSIAN_LIMITATIONS,
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""Return a verdict an exact prior-principle finding establishes alone.

		An exact false finding for equal basic liberties, their fair value, or
		fair equality of opportunity is lexically decisive, so the missing
		distribution facts do not block the verdict. The difference principle has
		no early-conclusion structure and is not decided here.
		"""
		equal_basic_liberties = supplied.get(RAWLSIAN_EQUAL_BASIC_LIBERTIES.key)
		fair_value = supplied.get(RAWLSIAN_FAIR_VALUE_OF_POLITICAL_LIBERTIES.key)
		fair_equality_of_opportunity = supplied.get(RAWLSIAN_FAIR_EQUALITY_OF_OPPORTUNITY.key)

		if equal_basic_liberties is False:
			return EngineAssessment(
				verdict=RawlsianInstitutionalVerdict.VIOLATES_EQUAL_BASIC_LIBERTIES,
				branch_id="unequal_basic_liberties_sufficient_subset",
				explanation=(
					"The case supplies an exact first-principle finding that equal "
					"basic liberties are not secured. That violation is lexically "
					"decisive; the opportunity and distribution premises are not "
					"needed to reach it."
				),
				decisive_premises=(RAWLSIAN_EQUAL_BASIC_LIBERTIES.key,),
				considered_premises=(RAWLSIAN_EQUAL_BASIC_LIBERTIES.key,),
				sources=_RAWLSIAN_SOURCES,
				limitations=(
					"The remaining premises were not supplied and were not assessed.",
					"The verdict does not report whether the arrangement also violates "
					"fair value, fair equality of opportunity, or the difference "
					"principle.",
				),
			)

		if fair_value is False and equal_basic_liberties is True:
			return EngineAssessment(
				verdict=(RawlsianInstitutionalVerdict.VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES),
				branch_id="unfair_political_liberty_value_sufficient_subset",
				explanation=(
					"The case supplies exact findings that equal basic liberties are "
					"secured and that the equal political liberties lack their fair "
					"value. Rawls includes fair value in the first principle, which is "
					"lexically prior to the opportunity and distribution requirements, "
					"so the fair-value violation is decisive without those premises."
				),
				decisive_premises=(
					RAWLSIAN_EQUAL_BASIC_LIBERTIES.key,
					RAWLSIAN_FAIR_VALUE_OF_POLITICAL_LIBERTIES.key,
				),
				considered_premises=(
					RAWLSIAN_EQUAL_BASIC_LIBERTIES.key,
					RAWLSIAN_FAIR_VALUE_OF_POLITICAL_LIBERTIES.key,
				),
				sources=_RAWLSIAN_SOURCES,
				limitations=(
					"The opportunity and distribution premises were not supplied and "
					"were not assessed.",
				),
			)

		if (
			fair_equality_of_opportunity is False
			and equal_basic_liberties is True
			and fair_value is True
		):
			return EngineAssessment(
				verdict=(RawlsianInstitutionalVerdict.VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY),
				branch_id="unfair_equality_of_opportunity_sufficient_subset",
				explanation=(
					"The case supplies exact findings that equal basic liberties are "
					"secured and that fair equality of opportunity is not. The "
					"opportunity violation is prior to the difference principle, so "
					"the distribution premises are not needed to reach it."
				),
				decisive_premises=(
					RAWLSIAN_EQUAL_BASIC_LIBERTIES.key,
					RAWLSIAN_FAIR_EQUALITY_OF_OPPORTUNITY.key,
				),
				considered_premises=(
					RAWLSIAN_EQUAL_BASIC_LIBERTIES.key,
					RAWLSIAN_FAIR_EQUALITY_OF_OPPORTUNITY.key,
				),
				sources=_RAWLSIAN_SOURCES,
				limitations=("The distribution premises were not supplied and were not assessed.",),
			)

		# Without the first-principle and fair-value findings, an opportunity
		# violation is not decisive: a lexically prior first-principle violation
		# would change the verdict. The engine leaves that case undetermined
		# rather than naming the opportunity verdict for a case whose highest
		# violation may differ.
		return None


# The published class name refers to the one canonical implementation.
RawlsianEngine = RawlsianJusticeAsFairnessEngine


__all__ = [
	"RAWLSIAN_BEST_ALTERNATIVE_LEAST_ADVANTAGED_POSITION",
	"RAWLSIAN_EQUAL_BASIC_LIBERTIES",
	"RAWLSIAN_FAIR_EQUALITY_OF_OPPORTUNITY",
	"RAWLSIAN_FAIR_VALUE_OF_POLITICAL_LIBERTIES",
	"RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT",
	"RAWLSIAN_LEAST_ADVANTAGED_POSITION",
	"RawlsianEngine",
	"RawlsianInstitutionalPremises",
	"RawlsianInstitutionalVerdict",
	"RawlsianJusticeAsFairnessEngine",
]
