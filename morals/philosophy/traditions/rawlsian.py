#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Rawls's justice-as-fairness engine.

The implemented reading is institutional. Justice as fairness evaluates the
basic structure of society: the political constitution, the legal system, the
economy, the family, and other major institutions that distribute fundamental
rights and duties. It does not evaluate individual acts by the sign of a
social-trust proxy. An object outside the basic structure receives an explicit
scope verdict, and a case that supplies no institutional premises is left
undetermined by the runner.

``RawlsianJusticeAsFairnessEngine`` is the corrected engine. The older
``RawlsianEngine`` below is the version 1 trust-sign proxy, retained only
because the version 1 registry still binds it. It is not the corrected
judgment, and integrating this correction replaces its registration.
"""

from dataclasses import dataclass
from enum import auto

from ..contracts import (
	RAWLSIAN_CONTRACT,
	BooleanType,
	EngineContract,
	IntegerRange,
	IntegerType,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import MoralEngine
from ..premise_views import RawlsianPremises
from ..values import MoralValue, PhilosophicalMoralValue, RawlsianMoralValue


class RawlsianInstitutionalVerdict(PhilosophicalMoralValue):
	"""What the implemented institutional reading can conclude.

	The verdict is about a basic-structure institution or policy, not about an
	individual's conduct. ``OUTSIDE_BASIC_STRUCTURE`` is a scope verdict: the
	object is not the kind of thing to which justice as fairness assigns a
	justice judgment.
	"""

	JUST_BASIC_STRUCTURE = auto()
	UNJUST_BASIC_STRUCTURE = auto()
	OUTSIDE_BASIC_STRUCTURE = auto()

	def to_core(self) -> MoralValue:
		"""Map the institutional verdict to the shared comparison projection."""
		if self == RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE:
			return MoralValue.GOOD
		elif self == RawlsianInstitutionalVerdict.UNJUST_BASIC_STRUCTURE:
			return MoralValue.BAD
		else:
			return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Describe what the institutional rule concluded in one sentence."""
		if self == RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE:
			return "The basic structure satisfies the two principles of justice"
		elif self == RawlsianInstitutionalVerdict.UNJUST_BASIC_STRUCTURE:
			return "The basic structure violates a principle of justice"
		else:
			return "The object is not part of the basic structure; no justice verdict applies"


RAWLSIAN_BASIC_STRUCTURE = PremiseDefinition(
	key="rawlsian.basic_structure",
	title="Basic-structure institution",
	description=(
		"Whether the assessed object is a major social institution or a "
		"constitutional essential of the basic structure."
	),
	semantics=(
		"True when the object is part of the basic structure: the political "
		"constitution, the legal system, the economy, the family, or another "
		"major institution that distributes fundamental rights and duties. "
		"False when the object is not a basic-structure institution. This is a "
		"scope judgment, not a justice verdict."
	),
	semantics_id="rawlsian.basic_structure.v1",
	owner="rawlsian",
	value_type=BooleanType(),
	domain_note="A boolean; false means justice as fairness does not assess the object.",
)

RAWLSIAN_EQUAL_BASIC_LIBERTIES = PremiseDefinition(
	key="rawlsian.equal_basic_liberties",
	title="Equal basic liberties",
	description="Whether every citizen is secure in the same scheme of basic liberties.",
	semantics=(
		"True when the institution secures the same basic liberties for every "
		"citizen: liberty of conscience and thought, freedom of speech and "
		"assembly, political liberties, freedom of the person, and the rule of "
		"law. False when some citizens have lesser or insecure basic liberties. "
		"This is the dimension the first principle assesses, not the final verdict."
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
		"True when citizens with similar talents and willingness to use them "
		"have similar educational and economic prospects regardless of the "
		"social class into which they were born. False when class origin "
		"determines access to education, training, or positions. This is the "
		"dimension the first part of the second principle assesses, not the "
		"final verdict."
	),
	semantics_id="rawlsian.fair_equality_of_opportunity.v1",
	owner="rawlsian",
	value_type=BooleanType(),
	domain_note="A boolean; false means the opportunity requirement is violated.",
)

RAWLSIAN_LEAST_ADVANTAGED_POSITION = PremiseDefinition(
	key="rawlsian.least_advantaged_position",
	title="Least advantaged primary-goods position",
	description=(
		"The index of primary goods available to the least advantaged group "
		"under the assessed institution."
	),
	semantics=(
		"A non-negative index of the primary goods available to the least "
		"advantaged group. Higher is better. The assessor supplies the index; "
		"the engine does not derive it from income, wealth, or a list of "
		"primary goods."
	),
	semantics_id="rawlsian.least_advantaged_position.v1",
	owner="rawlsian",
	value_type=IntegerType(),
	domain_note="A non-negative integer index; higher values mean more primary goods.",
	domain_constraint=IntegerRange(minimum=0),
)

RAWLSIAN_BEST_ALTERNATIVE_LEAST_ADVANTAGED_POSITION = PremiseDefinition(
	key="rawlsian.best_alternative_least_advantaged_position",
	title="Best alternative for the least advantaged",
	description=(
		"The highest primary-goods index the least advantaged could attain "
		"under a feasible alternative that also satisfies the prior principles."
	),
	semantics=(
		"The maximum index attainable by the least advantaged under any "
		"feasible alternative arrangement that satisfies equal basic liberties "
		"and fair equality of opportunity, including an equal distribution as "
		"a benchmark. If the assessed institution's position is below this "
		"maximum, it does not satisfy the difference principle."
	),
	semantics_id="rawlsian.best_alternative_least_advantaged_position.v1",
	owner="rawlsian",
	value_type=IntegerType(),
	domain_note="A non-negative integer index; it is the comparison maximum.",
	domain_constraint=IntegerRange(minimum=0),
)


@dataclass(frozen=True, slots=True)
class RawlsianInstitutionalPremises:
	"""The institutional facts the corrected Rawlsian rule reads."""

	basic_structure: bool
	equal_basic_liberties: bool
	fair_equality_of_opportunity: bool
	least_advantaged_position: int
	best_alternative_least_advantaged_position: int


RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT = EngineContract(
	engine_id="rawlsian_justice_as_fairness",
	display_name="Rawlsian justice as fairness",
	version="1",
	verdict_type=RawlsianInstitutionalVerdict,
	premise_type=RawlsianInstitutionalPremises,
	bindings=(
		PremiseBinding(
			RAWLSIAN_BASIC_STRUCTURE,
			"basic_structure",
			"Whether the assessed object is a basic-structure institution.",
		),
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

	The rule applies the first principle before the second, and fair equality
	of opportunity before the difference principle. The difference principle is
	implemented as a maximin comparison: the least advantaged must be at least
	as well off as under the best feasible alternative that satisfies the prior
	principles. The action text names the institution or policy under
	assessment; the verdict depends only on the institutional premises.
	"""

	contract = RAWLSIAN_JUSTICE_AS_FAIRNESS_CONTRACT

	def evaluate_case(
		self, action: str, premises: RawlsianInstitutionalPremises
	) -> RawlsianInstitutionalVerdict:
		# Scope comes first: justice as fairness does not assign a justice
		# verdict to an object outside the basic structure.
		if not premises.basic_structure:
			return RawlsianInstitutionalVerdict.OUTSIDE_BASIC_STRUCTURE

		# The first principle is lexically prior: unequal basic liberties are
		# unjust even when the distribution is otherwise favorable.
		if not premises.equal_basic_liberties:
			return RawlsianInstitutionalVerdict.UNJUST_BASIC_STRUCTURE

		# Within the second principle, fair equality of opportunity is prior to
		# the difference principle.
		if not premises.fair_equality_of_opportunity:
			return RawlsianInstitutionalVerdict.UNJUST_BASIC_STRUCTURE

		# The difference principle selects the arrangement that does best for
		# the least advantaged. A lower position than the best feasible
		# alternative violates it.
		if premises.least_advantaged_position < premises.best_alternative_least_advantaged_position:
			return RawlsianInstitutionalVerdict.UNJUST_BASIC_STRUCTURE

		return RawlsianInstitutionalVerdict.JUST_BASIC_STRUCTURE


class RawlsianEngine(MoralEngine[RawlsianPremises, RawlsianMoralValue]):
	"""Version 1 proxy: an action is unjust when societal trust change is negative.

	This class is not the corrected judgment. The rule judges one action by
	one social-trust integer. The institutional reading is implemented by
	:class:`RawlsianJusticeAsFairnessEngine`; the version 1 registry still
	binds this class until integration replaces it.
	"""

	contract = RAWLSIAN_CONTRACT

	def evaluate_case(self, action: str, premises: RawlsianPremises) -> RawlsianMoralValue:
		if premises.societal_trust_change < 0:
			return RawlsianMoralValue.UNJUST
		else:
			return RawlsianMoralValue.JUST


__all__ = [
	"RAWLSIAN_BASIC_STRUCTURE",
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
