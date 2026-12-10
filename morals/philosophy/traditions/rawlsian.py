#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Rawls's justice as fairness, read as an institutional rule.

Justice as fairness evaluates the basic structure of society: the political
constitution, the legal system, the economy, the family, and other major
institutions that distribute fundamental rights and duties. It does not
evaluate individual acts.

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

The engine is a lexical aggregator plus a maximin comparison over four
assessor findings, not a self-contained Rawlsian assessment and not a
measurement device. The assessor supplies the liberties judgment, the
opportunity judgment, the primary-goods index, and the best-alternative index.
The assessor also chooses the least-advantaged group, the primary-goods
components and weights, the feasible alternatives, and whether those
alternatives satisfy the prior principles. The engine applies the lexical order
and the maximin comparison; it does not derive, measure, or audit the supplied
assessments. In particular, ``equal_basic_liberties`` and
``fair_equality_of_opportunity`` are principle conclusions already reached by
the assessor and relabeled by the engine. The public research page records that
division of labor.

Readiness is all-or-nothing. The shared contract machinery supplies a premise
view only when all four premises are exact. A first-principle violation is
lexically decisive once the engine runs, but if a later distribution fact is
missing or inapplicable, the engine does not run and the runner returns an
undetermined decision rather than the violation verdict. Making the first
principle decisive at the readiness layer would require conditional bindings,
which this framework does not provide.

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

from ..contracts import (
	BooleanType,
	EngineContract,
	IntegerRange,
	IntegerType,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import MoralEngine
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
	VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY = auto()
	VIOLATES_DIFFERENCE_PRINCIPLE = auto()

	def to_core(self) -> MoralValue:
		"""Map the institutional verdict to the shared comparison projection."""
		if self is RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE:
			return MoralValue.GOOD
		if (
			self is RawlsianInstitutionalVerdict.VIOLATES_EQUAL_BASIC_LIBERTIES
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
				"The assessor reports equal basic liberties and fair equality of "
				"opportunity, and a least-advantaged index at least as high as the "
				"best feasible alternative; on those findings the basic structure "
				"satisfies the two principles"
			)
		if self is RawlsianInstitutionalVerdict.VIOLATES_EQUAL_BASIC_LIBERTIES:
			return (
				"The assessor's first-principle finding is that some citizens do "
				"not have the same secure basic liberties; the engine treats that "
				"supplied finding as lexically decisive"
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
	fair_equality_of_opportunity: bool
	least_advantaged_position: int
	best_alternative_least_advantaged_position: int


RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT = EngineContract(
	engine_id="rawlsian",
	display_name="Rawlsian",
	version="2",
	verdict_type=RawlsianInstitutionalVerdict,
	premise_type=RawlsianInstitutionalPremises,
	bindings=(
		PremiseBinding(
			RAWLSIAN_EQUAL_BASIC_LIBERTIES,
			"equal_basic_liberties",
			"Whether the first principle's equal basic liberties are secured.",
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


class RawlsianJusticeAsFairnessEngine(
	MoralEngine[RawlsianInstitutionalPremises, RawlsianInstitutionalVerdict]
):
	"""Evaluate a basic-structure institution against Rawls's two principles.

	The engine is a lexical aggregator plus a maximin comparison over four
	assessor findings. It applies the first principle before the second, and
	fair equality of opportunity before the difference principle. The difference
	principle is a maximin comparison: the least advantaged must be at least as
	well off as under the best feasible alternative arrangement that satisfies
	the prior principles. The action text names the institution or policy under
	assessment; the verdict depends only on the four institutional premises.

	``equal_basic_liberties`` and ``fair_equality_of_opportunity`` are principle
	conclusions the assessor has already reached. The engine relabels them as
	first- and second-principle verdicts; it does not derive them. It also does
	not decide scope, construct the primary-goods index, identify the
	least-advantaged group, determine feasibility, or verify that the best
	alternative satisfies the prior principles. See the premise semantics and
	the public research page.

	All four premises must be exact before the rule runs. A first-principle
	violation is decisive within the rule, but a missing later distribution fact
	makes the decision undetermined under the shared readiness check rather than
	returning the violation verdict. This is a framework limitation, not a
	Rawlsian conclusion.
	"""

	contract = RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT

	def evaluate_case(
		self, action: str, premises: RawlsianInstitutionalPremises
	) -> RawlsianInstitutionalVerdict:
		# The first principle is lexically prior to the second. Unequal basic
		# liberties are unjust even when the distribution is otherwise favorable.
		if not premises.equal_basic_liberties:
			return RawlsianInstitutionalVerdict.VIOLATES_EQUAL_BASIC_LIBERTIES

		# Within the second principle, fair equality of opportunity is prior to
		# the difference principle. An unfair opportunity structure is unjust even
		# when the least advantaged position is high.
		if not premises.fair_equality_of_opportunity:
			return RawlsianInstitutionalVerdict.VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY

		# The difference principle selects the arrangement that does best for the
		# least advantaged. The assessor's comparison maximum is the best feasible
		# alternative that satisfies the prior principles. A position below that
		# maximum violates the principle; equality with it satisfies it.
		least_advantaged_position = premises.least_advantaged_position
		best_alternative_position = premises.best_alternative_least_advantaged_position
		if least_advantaged_position < best_alternative_position:
			return RawlsianInstitutionalVerdict.VIOLATES_DIFFERENCE_PRINCIPLE

		return RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE


# The published class name refers to the one canonical implementation.
RawlsianEngine = RawlsianJusticeAsFairnessEngine


__all__ = [
	"RAWLSIAN_BEST_ALTERNATIVE_LEAST_ADVANTAGED_POSITION",
	"RAWLSIAN_EQUAL_BASIC_LIBERTIES",
	"RAWLSIAN_FAIR_EQUALITY_OF_OPPORTUNITY",
	"RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT",
	"RAWLSIAN_LEAST_ADVANTAGED_POSITION",
	"RawlsianEngine",
	"RawlsianInstitutionalPremises",
	"RawlsianInstitutionalVerdict",
	"RawlsianJusticeAsFairnessEngine",
]
