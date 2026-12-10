# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A Thomistic natural-law engine over the order of practical reason.

The rule begins from Aquinas's first precept of practical reason -- good is
to be done and pursued, and evil avoided (ST I-II q. 94 a. 2) -- and from his
account of a human act as specified by its object, its circumstances, and its
end (ST I-II q. 18 aa. 2-4). It asks, in order:

1. Is the act's object a privation of a basic human good? If so the act is
   disordered in its species, whatever its end or consequences (ST I-II
   q. 18 a. 2; q. 18 a. 4).
2. Is the further end the agent intends a privation of a basic good?
3. Is a harm used as the means to the intended end? The doctrine of double
   effect forbids using a basic-good harm as a means; a foreseen side effect
   may be permitted if the act is ordered, the harm is not intended, the
   reason is proportionate, and no less harmful alternative was available.
   The means/side-effect distinction has its locus classicus in ST II-II
   q. 64 a. 7.
4. If a harm is foreseen, is it proportionate and unavoidable? The
   proportionality condition belongs to the later four-condition formulation
   of double effect. The minimize-harm condition is post-classical: it is
   stated in later just-war and double-effect discussion (SEP, "Doctrine of
   Double Effect," §§1, 3, reporting Walzer 1977), not in the inspected
   portion of ST II-II q. 64 a. 7, whose moderation language concerns
   excessive violence in self-defence. The engine does not claim that article
   states a general less-harmful-alternative rule.

This is one Thomistic reading, not the only natural-law reading. The New
Natural Law reading of Grisez and Finnis shares the first principle and the
means/side-effect distinction but treats basic goods as incommensurable and
denies that a direct choice of a basic-good harm can be justified by a
proportionate good. Proportionalism would permit that choice. This engine
sides with Aquinas and the New Natural Law reading at the object and means
branches. It does not compute a net-good total: ``proportionate_reason`` is a
judgment supplied by the case author, so the rule does not encode a
maximizing calculus.

The engine judges an act, not a person's character. Aquinas treats all acts
of virtue as prescribed by natural law considered as virtuous (ST I-II
q. 94 a. 3), but virtue is not taken as an input; the verdict is derived from
the order of the act itself.
"""

from dataclasses import dataclass
from enum import auto

from ..base import MoralEnumBase
from ..contracts import (
	BooleanType,
	EngineContract,
	EnumType,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import MoralEngine
from ..values import MoralValue, PhilosophicalMoralValue


class ActObject(MoralEnumBase):
	"""The object of an act, under the description it has in deliberation."""

	BASIC_GOOD_ORIENTED = auto()
	INDIFFERENT = auto()
	PRIVATION_OF_BASIC_GOOD = auto()


class IntendedEnd(MoralEnumBase):
	"""The further end the agent intends, as distinct from the object chosen."""

	BASIC_GOOD = auto()
	INDIFFERENT = auto()
	PRIVATION_OF_BASIC_GOOD = auto()


class HarmRelation(MoralEnumBase):
	"""How a foreseen harm stands to the agent's intended end."""

	NONE = auto()
	MEANS = auto()
	SIDE_EFFECT = auto()


class GoodAtStake(MoralEnumBase):
	"""The good an act serves or threatens.

	The basic goods are the implemented subset of Aquinas's open-ended list
	(ST I-II q. 94 a. 3) as read by Finnis. ``INSTRUMENTAL_ONLY`` marks
	property, money, and convenience, which are not basic goods.
	"""

	LIFE_AND_HEALTH = auto()
	KNOWLEDGE_AND_TRUTH = auto()
	FRIENDSHIP_AND_SOCIAL_LIFE = auto()
	MARRIAGE_AND_FAMILY = auto()
	PRACTICAL_REASONABLENESS = auto()
	RELIGION_OR_TRANSCENDENCE = auto()
	INSTRUMENTAL_ONLY = auto()


class NaturalLawMoralValue(PhilosophicalMoralValue):
	"""What the implemented Thomistic reading can conclude about an act."""

	ORDINATE = auto()
	INDIFFERENT = auto()
	LICIT_SIDE_EFFECT = auto()
	DISORDERED_OBJECT = auto()
	DISORDERED_INTENTION = auto()
	DISORDERED_MEANS = auto()
	DISORDERED_CIRCUMSTANCES = auto()

	def to_core(self) -> MoralValue:
		"""Map the natural-law verdict to the shared comparison scale.

		``LICIT_SIDE_EFFECT`` projects to NEUTRAL, not GOOD: the act is
		permitted despite a foreseen harm, not positively ordered or commended.
		``ORDINATE`` carries the positive projection.
		"""
		if self is NaturalLawMoralValue.ORDINATE:
			return MoralValue.GOOD
		if self is NaturalLawMoralValue.INDIFFERENT:
			return MoralValue.NEUTRAL
		if self is NaturalLawMoralValue.LICIT_SIDE_EFFECT:
			return MoralValue.NEUTRAL
		return MoralValue.BAD

	def moral_quality(self) -> str:
		"""Describe what the rule concluded in one sentence."""
		if self is NaturalLawMoralValue.ORDINATE:
			return "Object and circumstances are rightly ordered and no disordered end is intended"
		if self is NaturalLawMoralValue.INDIFFERENT:
			return "Object, end, and good at stake are indifferent; natural law neither commands nor forbids"
		if self is NaturalLawMoralValue.LICIT_SIDE_EFFECT:
			return (
				"A proportionate, unavoidable harm to a basic good is foreseen as a side "
				"effect; the act is permitted, not required"
			)
		if self is NaturalLawMoralValue.DISORDERED_OBJECT:
			return "The act's object is a privation of a basic human good; a good end cannot justify it"
		if self is NaturalLawMoralValue.DISORDERED_INTENTION:
			return (
				"The object is not disordered, but the intended end is a privation of a basic good"
			)
		if self is NaturalLawMoralValue.DISORDERED_MEANS:
			return "A basic good is destroyed or damaged as the means to the intended end"
		return "A foreseen harm is disproportionate or avoidable by a less harmful alternative"


NATURAL_LAW_OBJECT = PremiseDefinition(
	key="natural_law.object",
	title="Act-object",
	description=(
		"The conduct chosen, considered apart from further ends and consequences: "
		"ordered to a basic good, morally indifferent, or itself a privation of a "
		"basic good."
	),
	semantics=(
		"The act's object, under the description it has in the agent's deliberation. "
		"BASIC_GOOD_ORIENTED means the object is directed toward a basic human good; "
		"INDIFFERENT means it is morally indifferent in its species; "
		"PRIVATION_OF_BASIC_GOOD means the object is itself the destruction or "
		"damage of a basic good. This is the source of the act's species, not the "
		"final verdict."
	),
	semantics_id="natural_law.object.v1",
	owner="natural_law",
	value_type=EnumType(ActObject),
	domain_note="An ActObject member name.",
)

NATURAL_LAW_INTENDED_END = PremiseDefinition(
	key="natural_law.intended_end",
	title="Intended end",
	description=(
		"The further end the agent intends, as distinct from the object chosen: "
		"a basic good, an indifferent advantage, or a privation of a basic good."
	),
	semantics=(
		"The agent's further end, as distinct from the object chosen. BASIC_GOOD "
		"means the end is a basic human good; INDIFFERENT means it is an "
		"indifferent advantage such as money or reputation; PRIVATION_OF_BASIC_GOOD "
		"means the end is the destruction or damage of a basic good, such as "
		"another person's death or humiliation as a goal."
	),
	semantics_id="natural_law.intended_end.v1",
	owner="natural_law",
	value_type=EnumType(IntendedEnd),
	domain_note="An IntendedEnd member name.",
)

NATURAL_LAW_HARM_RELATION = PremiseDefinition(
	key="natural_law.harm_relation",
	title="Harm relation",
	description=(
		"How a foreseen harm stands to the intended end: no harm, harm used as a "
		"means, or harm beside the intention as a side effect."
	),
	semantics=(
		"How a foreseen harm stands to the intended end. NONE means no harm is "
		"foreseen; MEANS means the harm is the means by which the intended end is "
		"achieved; SIDE_EFFECT means the harm accompanies the act but is outside "
		"the intention. The means/side-effect distinction is the second condition "
		"of the doctrine of double effect."
	),
	semantics_id="natural_law.harm_relation.v1",
	owner="natural_law",
	value_type=EnumType(HarmRelation),
	domain_note="A HarmRelation member name.",
)

NATURAL_LAW_GOOD_AT_STAKE = PremiseDefinition(
	key="natural_law.good_at_stake",
	title="Good at stake",
	description=(
		"Which basic human good the act serves or threatens, or that only an "
		"instrumental good such as property or convenience is at stake."
	),
	semantics=(
		"The good an act serves or threatens. The members other than "
		"INSTRUMENTAL_ONLY name basic human goods: life and health, knowledge and "
		"truth, friendship and social life, marriage and family, practical "
		"reasonableness, and religion or transcendence. INSTRUMENTAL_ONLY means "
		"only property, money, or convenience is at stake. The catalog is the "
		"implemented subset of Aquinas's open-ended list (ST I-II q. 94 a. 3) as "
		"read by Finnis."
	),
	semantics_id="natural_law.good_at_stake.v1",
	owner="natural_law",
	value_type=EnumType(GoodAtStake),
	domain_note="A GoodAtStake member name.",
)

NATURAL_LAW_PROPORTIONATE_REASON = PremiseDefinition(
	key="natural_law.proportionate_reason",
	title="Proportionate reason",
	description=(
		"Whether the intended good is a proportionate reason for permitting the foreseen harm."
	),
	semantics=(
		"True when the good effect is grave enough to permit the foreseen harm, "
		"judged without a net-utility calculation; false when the harm is out of "
		"proportion to the end. This is the fourth condition of the doctrine of "
		"double effect, supplied by the case author rather than computed."
	),
	semantics_id="natural_law.proportionate_reason.v1",
	owner="natural_law",
	value_type=BooleanType(),
	domain_note="True or false.",
)

NATURAL_LAW_LESS_HARMFUL_ALTERNATIVE = PremiseDefinition(
	key="natural_law.less_harmful_alternative_available",
	title="Less harmful alternative available",
	description=(
		"Whether the agent could have achieved the same intended good with less harm; "
		"a post-classical minimize-harm condition."
	),
	semantics=(
		"True when a less harmful alternative was available; false when the harm "
		"was unavoidable for the intended good. This is a post-classical "
		"minimize-harm condition stated in later just-war and double-effect "
		'discussion (SEP, "Doctrine of Double Effect," §§1, 3, reporting '
		"Walzer 1977). It is not one of the four classical conditions and is not "
		"attributed to ST II-II q. 64 a. 7: the inspected portion of that article "
		"concerns excessive violence in self-defence, not a general last-resort "
		"requirement for every foreseen harm."
	),
	semantics_id="natural_law.less_harmful_alternative_available.v1",
	owner="natural_law",
	value_type=BooleanType(),
	domain_note="True or false.",
)


@dataclass(frozen=True, slots=True)
class NaturalLawPremises:
	"""The typed view this engine reads; fields follow the binding order."""

	object: ActObject
	intended_end: IntendedEnd
	harm_relation: HarmRelation
	good_at_stake: GoodAtStake
	proportionate_reason: bool
	less_harmful_alternative_available: bool


NATURAL_LAW_CONTRACT = EngineContract(
	engine_id="natural_law",
	display_name="Natural Law",
	version="1",
	verdict_type=NaturalLawMoralValue,
	premise_type=NaturalLawPremises,
	bindings=(
		PremiseBinding(
			NATURAL_LAW_OBJECT,
			"object",
			"The act's object under the description it has in deliberation.",
		),
		PremiseBinding(
			NATURAL_LAW_INTENDED_END,
			"intended_end",
			"The further end the agent intends, as distinct from the object.",
		),
		PremiseBinding(
			NATURAL_LAW_HARM_RELATION,
			"harm_relation",
			"Whether a foreseen harm is a means or a side effect.",
		),
		PremiseBinding(
			NATURAL_LAW_GOOD_AT_STAKE,
			"good_at_stake",
			"Which basic good is at stake, or whether only an instrumental good is.",
		),
		PremiseBinding(
			NATURAL_LAW_PROPORTIONATE_REASON,
			"proportionate_reason",
			"Whether the good end is proportionate to the foreseen harm.",
		),
		PremiseBinding(
			NATURAL_LAW_LESS_HARMFUL_ALTERNATIVE,
			"less_harmful_alternative_available",
			"Whether a less harmful alternative could have achieved the same end.",
		),
	),
)


class NaturalLawEngine(MoralEngine[NaturalLawPremises, NaturalLawMoralValue]):
	"""Apply the order of practical reason in the order of its conditions.

	The object decides first, then the intended end, then the relation of any
	foreseen harm to the end. Circumstances enter through the last two
	premises: proportionate reason and the availability of a less harmful
	alternative. The latter is a post-classical minimize-harm condition, not a
	rule stated in ST II-II q. 64 a. 7. A basic-good harm used as a means is
	never licensed by a good end; a proportionate, unavoidable basic-good harm
	as a side effect is permitted, not commended.
	"""

	contract = NATURAL_LAW_CONTRACT

	def evaluate_case(self, action: str, premises: NaturalLawPremises) -> NaturalLawMoralValue:
		"""Return the verdict the implemented natural-law rule derives."""
		# The object gives the act its species before ends and consequences are
		# weighed; a good end cannot make an intrinsically disordered object good.
		if premises.object is ActObject.PRIVATION_OF_BASIC_GOOD:
			return NaturalLawMoralValue.DISORDERED_OBJECT

		# A good object chosen for an evil further end is still disordered by
		# the end, because the will is specified by what it intends.
		if premises.intended_end is IntendedEnd.PRIVATION_OF_BASIC_GOOD:
			return NaturalLawMoralValue.DISORDERED_INTENTION

		if premises.harm_relation is HarmRelation.NONE:
			if (
				premises.object is ActObject.INDIFFERENT
				and premises.intended_end is IntendedEnd.INDIFFERENT
				and premises.good_at_stake is GoodAtStake.INSTRUMENTAL_ONLY
			):
				return NaturalLawMoralValue.INDIFFERENT
			return NaturalLawMoralValue.ORDINATE

		# Double effect, condition 2: a basic good may never be destroyed or
		# damaged as the means to the intended end. An instrumental good used as
		# a means may be justified by a proportionate reason.
		if (
			premises.harm_relation is HarmRelation.MEANS
			and premises.good_at_stake is not GoodAtStake.INSTRUMENTAL_ONLY
		):
			return NaturalLawMoralValue.DISORDERED_MEANS

		# Double effect, condition 4: the foreseen harm must be proportionate to
		# the good end. Conditions 2 and 4 are distinct, so the means branch above
		# is not rescued by a proportionate reason.
		if not premises.proportionate_reason:
			return NaturalLawMoralValue.DISORDERED_CIRCUMSTANCES

		# The moderation condition: if the same good could have been achieved
		# with less harm, the greater harm was avoidable and is not permitted.
		if premises.less_harmful_alternative_available:
			return NaturalLawMoralValue.DISORDERED_CIRCUMSTANCES

		# A proportionate, unavoidable side effect on a basic good is permitted.
		if (
			premises.harm_relation is HarmRelation.SIDE_EFFECT
			and premises.good_at_stake is not GoodAtStake.INSTRUMENTAL_ONLY
		):
			return NaturalLawMoralValue.LICIT_SIDE_EFFECT

		# An instrumental harm used as a means, or an instrumental loss as a side
		# effect, does not by itself disorder an otherwise ordered act.
		return NaturalLawMoralValue.ORDINATE


__all__ = [
	"ActObject",
	"GoodAtStake",
	"HarmRelation",
	"IntendedEnd",
	"NATURAL_LAW_CONTRACT",
	"NATURAL_LAW_GOOD_AT_STAKE",
	"NATURAL_LAW_HARM_RELATION",
	"NATURAL_LAW_INTENDED_END",
	"NATURAL_LAW_LESS_HARMFUL_ALTERNATIVE",
	"NATURAL_LAW_OBJECT",
	"NATURAL_LAW_PROPORTIONATE_REASON",
	"NaturalLawEngine",
	"NaturalLawMoralValue",
	"NaturalLawPremises",
]
