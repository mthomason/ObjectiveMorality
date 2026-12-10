#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The utilitarian engine: a comparative act-utilitarian rule.

The implemented reading is maximizing act utilitarianism over a supplied
comparison set. An act is right when its total net good is at least as great
as that of every incompatible feasible alternative available on the occasion;
it is not judged by the sign of its own utility. Mill states the standard as
the "greatest amount of happiness altogether" (*Utilitarianism*, ch. 2);
Sidgwick defines the Greatest Happiness as "the greatest possible surplus of
pleasure over pain" and assumes quantitative commensurability (*The Methods
of Ethics*, IV.1 §2); SEP formulates act consequentialism as maximizing net
good over "any incompatible act available to the agent on that occasion"
(*Consequentialism*, §1). A negative act can be optimal when every feasible
alternative is worse, and a positive act can be suboptimal when a better
alternative exists.

The engine does not measure utility, aggregate persons, or discover
alternatives. The case author supplies the act's total net good and the total
net good of each incompatible feasible alternative, measured on one common
scale, and states whether that list is complete, partial, or unspecified.
The value-theory and aggregation-rule premises declare what the integers mean:
hedonistic, preference, or objective-list value, aggregated as a total or an
average. The rule is the same comparison under any supported declaration, but
the engine never silently substitutes one metric for another. A declaration
outside the implemented theories or rules yields ``UNDETERMINED`` rather than a
comparison whose metric the engine cannot state. A sole feasible act yields
``TRIVIALLY_OPTIMAL``: it satisfies the maximizing comparison only because no
alternative exists, and the verdict does not say its outcome is good. The
earlier engine's ``net_flourishing`` fallback and fixed 0.8/0.6 time-horizon
discount are removed from the criterion; neither has a source in the inspected
texts.

The engine judges an act, not an agent. Mill distinguishes the rule of action
from the motive and assigns the motive to "the worth of the agent" (ch. 2);
praise and blame are out of scope here. ``SUBOPTIMAL`` means "not the
maximizing choice", not "blameworthy" or "punishable". The rival indirect or
rule-utilitarian reading, which evaluates secondary principles rather than
single acts (Mill, ch. 2), is not implemented in this act-level engine.

``UtilitarianEngine`` is the one implementation of this rule. Its contract and
typed view are self-contained in this module. Migrating the shared
complete-context schema, the bundled case data, the shared verdict enum, and
the pinned verdict fixture is integration work owned by the coordinator.
"""

from dataclasses import dataclass
from enum import auto

from ..base import MoralEnumBase
from ..contracts import (
	PREMISE_NET_UTILITY,
	EngineContract,
	EnumType,
	IntegerType,
	ListType,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import MoralEngine
from ..values import MoralValue, PhilosophicalMoralValue


class UtilitarianMoralValue(PhilosophicalMoralValue):
	"""What the implemented comparative act-utilitarian rule can conclude."""

	OPTIMAL = auto()
	TIED_OPTIMAL = auto()
	TRIVIALLY_OPTIMAL = auto()
	SUBOPTIMAL = auto()
	UNDETERMINED = auto()

	def to_core(self) -> MoralValue:
		"""Project the act verdict onto the shared comparison scale.

		The projection is coarse on purpose. It records whether the act is
		permitted or right under the maximizing criterion, not whether its
		outcome is good or whether the agent is praiseworthy. A right act with
		a bad outcome projects to GOOD; ``TRIVIALLY_OPTIMAL`` projects to GOOD
		because the sole feasible act satisfies the criterion, and its gloss
		denies that the outcome is good. An undetermined comparison projects to
		NEUTRAL with a gloss that says "not established", not "neutral in
		value".
		"""
		if self is UtilitarianMoralValue.OPTIMAL:
			return MoralValue.GOOD
		if self is UtilitarianMoralValue.TIED_OPTIMAL:
			return MoralValue.GOOD
		if self is UtilitarianMoralValue.TRIVIALLY_OPTIMAL:
			return MoralValue.GOOD
		if self is UtilitarianMoralValue.SUBOPTIMAL:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Return a one-sentence public gloss for this verdict."""
		if self is UtilitarianMoralValue.OPTIMAL:
			return (
				"The act maximizes net good, under the declared value theory and "
				"aggregation rule, among the complete feasible alternatives"
			)
		if self is UtilitarianMoralValue.TIED_OPTIMAL:
			return "The act ties for the greatest net good among the complete feasible alternatives"
		if self is UtilitarianMoralValue.TRIVIALLY_OPTIMAL:
			return (
				"The act is the only feasible act and satisfies the maximizing criterion "
				"trivially; the outcome may still be harmful, so this is not a claim that "
				"the consequences are good"
			)
		if self is UtilitarianMoralValue.SUBOPTIMAL:
			return (
				"An available alternative has greater net good under the declared "
				"measure; the act is not the maximizing choice"
			)
		return (
			"The comparison set is incomplete or unspecified, or the declared value "
			"theory or aggregation rule is unsupported; optimality is not established"
		)


class ComparisonCompleteness(MoralEnumBase):
	"""Whether the supplied alternative list is the complete feasible set.

	COMPLETE lists every incompatible feasible alternative; PARTIAL lists some
	but not all; UNSPECIFIED does not say which. The flag is the case author's
	statement, not a measurement, and the engine cannot detect an omitted
	alternative.
	"""

	COMPLETE = auto()
	PARTIAL = auto()
	UNSPECIFIED = auto()


class UtilitarianValueTheory(MoralEnumBase):
	"""What the supplied utility integers are declared to measure.

	``UNSUPPORTED`` marks a theory outside the three the engine can compare. The
	engine returns ``UNDETERMINED`` for it instead of pretending the integers
	have a declared meaning.
	"""

	HEDONISTIC = auto()
	PREFERENCE = auto()
	OBJECTIVE_LIST = auto()
	UNSUPPORTED = auto()


class UtilitarianAggregationRule(MoralEnumBase):
	"""How the supplied utility integers combine across persons.

	``UNSUPPORTED`` marks an aggregation rule outside total and average, such
	as prioritarian weighting or limited aggregation. The engine returns
	``UNDETERMINED`` rather than applying one of its implemented rules to a
	declaration it does not support.
	"""

	TOTAL = auto()
	AVERAGE = auto()
	UNSUPPORTED = auto()


# ``consequences.net_utility`` is a shared operational fact: a signed utility
# supplied by the case author. The corrected engine reads it as the act's total
# net good under the declared value theory and aggregation rule, before any
# comparison, and no longer discounts it by time horizon. Value theory and
# aggregation are separate premises rather than a redefinition of the shared
# quantity, so the canonical definition keeps the profile composable with
# Aristotelian and Rossian, which read the same fact for different purposes.
ACT_UTILITY = PREMISE_NET_UTILITY

ALTERNATIVE_UTILITIES = PremiseDefinition(
	key="utilitarian.alternative_utilities",
	title="Alternative utilities",
	description=(
		"The total net good of each incompatible feasible action other than the act, "
		"on the same scale and under the same declared value theory and aggregation "
		"rule."
	),
	semantics=(
		"An ordered list of signed integers. Each entry is one incompatible feasible "
		"act available to the agent on the occasion. An empty list means no other "
		"alternative was supplied; whether that is the complete feasible set is "
		"stated separately by comparison_completeness. Order and multiplicity are "
		"not ethically significant; the rule reads only the maximum."
	),
	semantics_id="utilitarian.alternative_utilities.v1",
	owner="utilitarian",
	value_type=ListType(IntegerType()),
	domain_note="A list of integers; an empty list is allowed.",
)

COMPARISON_COMPLETENESS = PremiseDefinition(
	key="utilitarian.comparison_completeness",
	title="Comparison completeness",
	description=(
		"Whether the alternative list is the complete feasible set, a partial list, "
		"or not specified."
	),
	semantics=(
		"COMPLETE asserts that every incompatible feasible alternative is listed, so "
		"a maximum is the true feasible maximum. PARTIAL asserts that some are listed "
		"and others may exist. UNSPECIFIED withholds the claim. The flag makes the "
		"missing information explicit; a case author can state COMPLETE falsely, and "
		"the engine cannot detect an omitted alternative."
	),
	semantics_id="utilitarian.comparison_completeness.v1",
	owner="utilitarian",
	value_type=EnumType(ComparisonCompleteness),
	domain_note="COMPLETE, PARTIAL, or UNSPECIFIED.",
)

VALUE_THEORY = PremiseDefinition(
	key="utilitarian.value_theory",
	title="Value theory",
	description=(
		"Which theory of value the act and alternative utilities represent: "
		"hedonistic, preference, or objective-list."
	),
	semantics=(
		"A declaration, not a calculation. The engine does not convert one theory's "
		"numbers into another's. Hedonistic value is pleasure and the absence of pain "
		"(Mill, ch. 2); preference value is the satisfaction of informed preferences; "
		"objective-list value is progress on an independently specified list of "
		"goods. Mill's own theory is hedonistic; Moore's ideal utilitarianism is a "
		"pluralist rival. The rule compares integers within one declared theory only. "
		"UNSUPPORTED declares that the case relies on a theory the engine does not "
		"implement; the rule then returns UNDETERMINED rather than substitute a "
		"supported metric."
	),
	semantics_id="utilitarian.value_theory.v2",
	owner="utilitarian",
	value_type=EnumType(UtilitarianValueTheory),
	domain_note="HEDONISTIC, PREFERENCE, OBJECTIVE_LIST, or UNSUPPORTED.",
	version="2",
)

AGGREGATION_RULE = PremiseDefinition(
	key="utilitarian.aggregation_rule",
	title="Aggregation rule",
	description=(
		"Whether the utility integers are total net good across persons or average "
		"net good per person."
	),
	semantics=(
		"A declaration, not a calculation. TOTAL is the classical reading: the sum "
		"of net good across everyone affected (Bentham, ch. IV; Sidgwick, IV.1 §2). "
		"AVERAGE divides that total by the number of persons and is a distinct "
		"variant. The engine does not compute either from individual impacts; the "
		"case author supplies integers already aggregated the declared way. Mixing a "
		"total for the act with an average for an alternative would invalidate the "
		"comparison. UNSUPPORTED declares an aggregation rule the engine does not "
		"implement, such as prioritarian weighting or limited aggregation; the rule "
		"then returns UNDETERMINED rather than apply total or average arithmetic."
	),
	semantics_id="utilitarian.aggregation_rule.v2",
	owner="utilitarian",
	value_type=EnumType(UtilitarianAggregationRule),
	domain_note="TOTAL, AVERAGE, or UNSUPPORTED.",
	version="2",
)


UTILITARIAN_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	ACT_UTILITY,
	ALTERNATIVE_UTILITIES,
	COMPARISON_COMPLETENESS,
	VALUE_THEORY,
	AGGREGATION_RULE,
)


@dataclass(frozen=True, slots=True)
class UtilitarianPremises:
	"""The typed premise view this engine reads, in binding order."""

	net_utility: int
	alternative_utilities: tuple[int, ...]
	comparison_completeness: ComparisonCompleteness
	value_theory: UtilitarianValueTheory
	aggregation_rule: UtilitarianAggregationRule


UTILITARIAN_CONTRACT = EngineContract(
	engine_id="utilitarian",
	display_name="Utilitarian",
	version="2",
	verdict_type=UtilitarianMoralValue,
	premise_type=UtilitarianPremises,
	bindings=(
		PremiseBinding(
			ACT_UTILITY,
			"net_utility",
			"The act's total net good under the declared value theory and aggregation rule.",
		),
		PremiseBinding(
			ALTERNATIVE_UTILITIES,
			"alternative_utilities",
			"The total net good of each incompatible feasible alternative.",
		),
		PremiseBinding(
			COMPARISON_COMPLETENESS,
			"comparison_completeness",
			"Whether the alternative list is complete, partial, or unspecified.",
		),
		PremiseBinding(
			VALUE_THEORY,
			"value_theory",
			"Which value theory the utility integers represent.",
		),
		PremiseBinding(
			AGGREGATION_RULE,
			"aggregation_rule",
			"Whether the utility integers are totals or averages.",
		),
	),
)


class UtilitarianEngine(MoralEngine[UtilitarianPremises, UtilitarianMoralValue]):
	"""The implemented comparative act-utilitarian reading.

	The rule compares the act's total net good with the best supplied
	alternative. It never reads the sign of the act's utility alone, so a
	positive act can be suboptimal and a negative act can be optimal. A sole
	feasible act is TRIVIALLY_OPTIMAL, which records permission without
	endorsing the outcome. An unsupported value theory or aggregation rule
	yields UNDETERMINED. The engine does not read the action text; the case
	author's premises carry the ethically relevant description and measurements.
	"""

	contract = UTILITARIAN_CONTRACT

	def evaluate_case(self, action: str, premises: UtilitarianPremises) -> UtilitarianMoralValue:
		"""Apply the maximizing comparison to one typed premise view.

		The action string is deliberately unread: the same declared premises
		must yield the same verdict however the act is described.
		"""
		# A declaration outside the implemented metric is not a comparison the
		# engine can make. It returns UNDETERMINED rather than silently treating
		# an unsupported theory or rule as hedonistic total utility.
		if premises.value_theory is UtilitarianValueTheory.UNSUPPORTED:
			return UtilitarianMoralValue.UNDETERMINED
		if premises.aggregation_rule is UtilitarianAggregationRule.UNSUPPORTED:
			return UtilitarianMoralValue.UNDETERMINED

		# An unspecified list is not a comparison set. The engine will not treat
		# an unlabeled list as if it were the complete feasible set, and it will
		# not infer optimality from absent alternatives. (The dossier's first
		# branch withholds the comparison entirely; a case author who wants a
		# partial comparison judged must say PARTIAL.)
		if premises.comparison_completeness is ComparisonCompleteness.UNSPECIFIED:
			return UtilitarianMoralValue.UNDETERMINED

		# No other alternative is supplied. If the author states that this is
		# the complete feasible set, the act is the only feasible act and the
		# maximizing criterion selects it trivially. TRIVIALLY_OPTIMAL says the
		# act is permitted for that reason alone, not that its outcome is good:
		# the utility may be negative.
		if not premises.alternative_utilities:
			if premises.comparison_completeness is ComparisonCompleteness.COMPLETE:
				return UtilitarianMoralValue.TRIVIALLY_OPTIMAL
			return UtilitarianMoralValue.UNDETERMINED

		best_alternative: int = max(premises.alternative_utilities)

		# A supplied better alternative is sufficient for suboptimality even in
		# a partial list: the act is not the maximizing choice, whatever else
		# may exist. Completeness is not needed to establish this branch.
		if premises.net_utility < best_alternative:
			return UtilitarianMoralValue.SUBOPTIMAL

		# The act is at least as good as every supplied alternative. It is
		# optimal only if no unlisted alternative could do better. A tie counts
		# as right under maximizing act utilitarianism: the act is one of the
		# acts tied for best.
		if premises.comparison_completeness is ComparisonCompleteness.COMPLETE:
			if premises.net_utility == best_alternative:
				return UtilitarianMoralValue.TIED_OPTIMAL
			return UtilitarianMoralValue.OPTIMAL

		# PARTIAL and the act is at least as good as every supplied alternative:
		# an unlisted alternative may still be better or tied, so optimality is
		# not established.
		return UtilitarianMoralValue.UNDETERMINED


__all__ = [
	"ACT_UTILITY",
	"AGGREGATION_RULE",
	"ALTERNATIVE_UTILITIES",
	"COMPARISON_COMPLETENESS",
	"UTILITARIAN_CONTRACT",
	"UTILITARIAN_PREMISE_DEFINITIONS",
	"VALUE_THEORY",
	"ComparisonCompleteness",
	"UtilitarianAggregationRule",
	"UtilitarianEngine",
	"UtilitarianMoralValue",
	"UtilitarianPremises",
	"UtilitarianValueTheory",
]
