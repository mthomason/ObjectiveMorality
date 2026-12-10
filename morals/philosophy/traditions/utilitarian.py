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
scale, and states whether that list is complete, partial, or unspecified. A
nonempty supplied better alternative establishes ``SUBOPTIMAL`` before the
completeness declaration is read: one supplied feasible alternative already
proves that the act is not the maximizing choice, and completeness is needed
only to establish that no better alternative exists.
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
from typing import Mapping, Optional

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
from ..engine import EngineAssessment, MoralEngine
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
	evaluand=(
		"an act compared with the complete set of incompatible feasible alternatives "
		"available to the agent on the occasion"
	),
	question=(
		"Does the act's net good equal or exceed the net good of every incompatible "
		"feasible alternative, under the declared value theory and aggregation rule?"
	),
	interpretation_id="utilitarian.act-maximizing.v2",
	maturity="defensible-with-limitations",
	public_sources=(
		"Mill, Utilitarianism, 7th ed. (1879), ch. 2",
		"Sidgwick, The Methods of Ethics, 7th ed. (1907), IV.1 §2",
		"Bentham, An Introduction to the Principles of Morals and Legislation (1823), ch. IV",
		"Stanford Encyclopedia of Philosophy: 'Consequentialism', §1",
	),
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


_CONSIDERED_PREMISES: tuple[str, ...] = tuple(
	binding.definition.key for binding in UTILITARIAN_CONTRACT.bindings
)

_UTILITARIAN_SOURCES: tuple[str, ...] = (
	"Mill, Utilitarianism (7th ed., 1879), ch. 2",
	"Sidgwick, The Methods of Ethics (7th ed., 1907), IV.1 §2",
	"Bentham, An Introduction to the Principles of Morals and Legislation (1823), ch. IV",
	"Stanford Encyclopedia of Philosophy: 'Consequentialism', §1",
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

	def assess_case(self, action: str, premises: UtilitarianPremises) -> EngineAssessment:
		"""Apply the maximizing comparison and explain the branch taken.

		The action string is deliberately unread: the same declared premises
		must yield the same verdict however the act is described.
		"""
		# A declaration outside the implemented metric is not a comparison the
		# engine can make. It returns UNDETERMINED rather than silently treating
		# an unsupported theory or rule as hedonistic total utility.
		if premises.value_theory is UtilitarianValueTheory.UNSUPPORTED:
			return EngineAssessment(
				verdict=UtilitarianMoralValue.UNDETERMINED,
				branch_id="unsupported_value_theory",
				explanation=(
					"The case declares a value theory outside the implemented "
					"hedonistic, preference, and objective-list theories. The engine "
					"will not compare integers under a metric it cannot state."
				),
				decisive_premises=(VALUE_THEORY.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_UTILITARIAN_SOURCES,
				limitations=(
					"An unsupported declaration is not a verdict; it is a refusal to "
					"substitute a supported metric silently.",
				),
			)
		if premises.aggregation_rule is UtilitarianAggregationRule.UNSUPPORTED:
			return EngineAssessment(
				verdict=UtilitarianMoralValue.UNDETERMINED,
				branch_id="unsupported_aggregation_rule",
				explanation=(
					"The case declares an aggregation rule outside total and average, "
					"such as prioritarian weighting or limited aggregation. The engine "
					"will not apply a rule it does not implement."
				),
				decisive_premises=(AGGREGATION_RULE.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_UTILITARIAN_SOURCES,
				limitations=(
					"An unsupported declaration is not a verdict; it is a refusal to "
					"substitute total or average arithmetic silently.",
				),
			)

		# A supplied better alternative is decisive before the completeness
		# gate. One supplied feasible alternative already proves that the act is
		# not the maximizing choice, whatever else may exist. Completeness is
		# needed only to establish that no better alternative exists.
		if premises.alternative_utilities:
			best_alternative: int = max(premises.alternative_utilities)
			if premises.net_utility < best_alternative:
				return EngineAssessment(
					verdict=UtilitarianMoralValue.SUBOPTIMAL,
					branch_id="supplied_better_alternative",
					explanation=(
						f"The act's net good is {premises.net_utility}, while a supplied "
						f"feasible alternative has net good {best_alternative}. One "
						"supplied better alternative is sufficient: the act is not the "
						"maximizing choice even when the comparison set is marked "
						"UNSPECIFIED, because completeness is needed only to establish "
						"that no better alternative exists."
					),
					decisive_premises=(ACT_UTILITY.key, ALTERNATIVE_UTILITIES.key),
					considered_premises=_CONSIDERED_PREMISES,
					sources=_UTILITARIAN_SOURCES,
					limitations=(
						"The engine compares supplied integers and cannot verify that "
						"they were measured on one scale or under one value theory.",
					),
				)

		# An unspecified list with no supplied better alternative is not a
		# comparison set. The engine will not treat an unlabeled list as if it
		# were the complete feasible set, and it will not infer optimality from
		# absent alternatives.
		if premises.comparison_completeness is ComparisonCompleteness.UNSPECIFIED:
			return EngineAssessment(
				verdict=UtilitarianMoralValue.UNDETERMINED,
				branch_id="unspecified_comparison",
				explanation=(
					"The case does not state whether the supplied alternative list is "
					"complete, and no supplied alternative is better than the act. "
					"Optimality is therefore not established: an unlisted alternative "
					"could do better."
				),
				decisive_premises=(COMPARISON_COMPLETENESS.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_UTILITARIAN_SOURCES,
				limitations=(
					"The completeness flag is the case author's statement; the engine "
					"cannot detect an omitted alternative.",
				),
			)

		# No other alternative is supplied. If the author states that this is
		# the complete feasible set, the act is the only feasible act and the
		# maximizing criterion selects it trivially. TRIVIALLY_OPTIMAL says the
		# act is permitted for that reason alone, not that its outcome is good:
		# the utility may be negative.
		if not premises.alternative_utilities:
			if premises.comparison_completeness is ComparisonCompleteness.COMPLETE:
				return EngineAssessment(
					verdict=UtilitarianMoralValue.TRIVIALLY_OPTIMAL,
					branch_id="sole_feasible_act",
					explanation=(
						"No incompatible feasible alternative is supplied, and the list "
						"is declared complete. The act is the only feasible act, so the "
						"maximizing criterion selects it trivially. Its net good is "
						f"{premises.net_utility}; the verdict does not claim that the "
						"outcome is good."
					),
					decisive_premises=(
						ALTERNATIVE_UTILITIES.key,
						COMPARISON_COMPLETENESS.key,
					),
					considered_premises=_CONSIDERED_PREMISES,
					sources=_UTILITARIAN_SOURCES,
					limitations=(
						"Trivial optimality records permission under the criterion, not "
						"a good outcome or a praiseworthy agent.",
					),
				)
			return EngineAssessment(
				verdict=UtilitarianMoralValue.UNDETERMINED,
				branch_id="partial_comparison_without_alternatives",
				explanation=(
					"No alternative is supplied, and the list is marked PARTIAL. A "
					"partial list with no alternatives records no comparison at all, so "
					"optimality is not established."
				),
				decisive_premises=(
					ALTERNATIVE_UTILITIES.key,
					COMPARISON_COMPLETENESS.key,
				),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_UTILITARIAN_SOURCES,
				limitations=(
					"The completeness flag is the case author's statement; the engine "
					"cannot detect an omitted alternative.",
				),
			)

		# The act is at least as good as every supplied alternative. It is
		# optimal only if no unlisted alternative could do better. A tie counts
		# as right under maximizing act utilitarianism: the act is one of the
		# acts tied for best.
		if premises.comparison_completeness is ComparisonCompleteness.COMPLETE:
			if premises.net_utility == best_alternative:
				return EngineAssessment(
					verdict=UtilitarianMoralValue.TIED_OPTIMAL,
					branch_id="tied_optimal",
					explanation=(
						f"The act's net good is {premises.net_utility}, equal to the best "
						"supplied alternative, and the list is declared complete. The act "
						"is one of the acts tied for best, so it satisfies the maximizing "
						"criterion."
					),
					decisive_premises=(ACT_UTILITY.key, ALTERNATIVE_UTILITIES.key),
					considered_premises=_CONSIDERED_PREMISES,
					sources=_UTILITARIAN_SOURCES,
					limitations=(
						"The verdict does not choose among tied acts; it records that "
						"this act is permitted.",
					),
				)
			return EngineAssessment(
				verdict=UtilitarianMoralValue.OPTIMAL,
				branch_id="strictly_optimal",
				explanation=(
					f"The act's net good is {premises.net_utility}, strictly above the "
					f"best supplied alternative ({best_alternative}), and the list is "
					"declared complete. No incompatible feasible alternative does better, "
					"so the act maximizes net good."
				),
				decisive_premises=(ACT_UTILITY.key, ALTERNATIVE_UTILITIES.key),
				considered_premises=_CONSIDERED_PREMISES,
				sources=_UTILITARIAN_SOURCES,
				limitations=(
					"The engine compares supplied integers and cannot verify that they "
					"were measured on one scale or under one value theory.",
				),
			)

		# PARTIAL and the act is at least as good as every supplied alternative:
		# an unlisted alternative may still be better or tied, so optimality is
		# not established.
		return EngineAssessment(
			verdict=UtilitarianMoralValue.UNDETERMINED,
			branch_id="partial_comparison_not_decisive",
			explanation=(
				f"The act's net good is {premises.net_utility}, at least the best "
				f"supplied alternative ({best_alternative}), but the list is marked "
				"PARTIAL. An unlisted alternative may be better or tied, so optimality "
				"is not established."
			),
			decisive_premises=(
				ACT_UTILITY.key,
				ALTERNATIVE_UTILITIES.key,
				COMPARISON_COMPLETENESS.key,
			),
			considered_premises=_CONSIDERED_PREMISES,
			sources=_UTILITARIAN_SOURCES,
			limitations=(
				"An unlisted alternative may exist; the engine does not discover alternatives.",
			),
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""Return a suboptimality finding fixed by supplied numbers, if any.

		One supplied feasible alternative with greater net good proves that the
		act is not maximizing, whatever the completeness declaration and the
		remaining premises would say. Both metric declarations must be supplied
		and supported first: a missing or unsupported declaration could make the
		full rule decline the comparison, so the suboptimality is not stable
		until the integers' meaning is stated.
		"""
		value_theory = supplied.get(VALUE_THEORY.key)
		if value_theory is None or value_theory is UtilitarianValueTheory.UNSUPPORTED:
			return None
		aggregation_rule = supplied.get(AGGREGATION_RULE.key)
		if aggregation_rule is None or aggregation_rule is UtilitarianAggregationRule.UNSUPPORTED:
			return None
		net_utility = supplied.get(ACT_UTILITY.key)
		alternatives = supplied.get(ALTERNATIVE_UTILITIES.key)
		if isinstance(net_utility, bool) or not isinstance(net_utility, int):
			return None
		if not isinstance(alternatives, tuple) or not alternatives:
			return None
		for alternative in alternatives:
			if isinstance(alternative, bool) or not isinstance(alternative, int):
				return None
		best_alternative = max(alternatives)
		if net_utility >= best_alternative:
			return None
		considered: list[str] = [ACT_UTILITY.key, ALTERNATIVE_UTILITIES.key]
		for key in (
			COMPARISON_COMPLETENESS.key,
			VALUE_THEORY.key,
			AGGREGATION_RULE.key,
		):
			if key in supplied:
				considered.append(key)
		return EngineAssessment(
			verdict=UtilitarianMoralValue.SUBOPTIMAL,
			branch_id="supplied_better_alternative_sufficient_subset",
			explanation=(
				f"The supplied act utility is {net_utility}, below the supplied "
				f"alternative of {best_alternative}. One supplied feasible alternative "
				"with greater net good proves that the act is not maximizing; the "
				"completeness declaration and the remaining premises cannot restore "
				"optimality."
			),
			decisive_premises=(ACT_UTILITY.key, ALTERNATIVE_UTILITIES.key),
			considered_premises=tuple(considered),
			sources=_UTILITARIAN_SOURCES,
			limitations=(
				"The completeness declaration and the remaining premises were not "
				"supplied and were not assessed.",
			),
		)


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
