#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The Epicurean engine: therapeutic prudential hedonism, katastematic reading.

Epicurus calls pleasure "the beginning and end of living happily" (Diogenes
Laertius X, *Letter to Menoeceus*, trans. Yonge), but he glosses the goal as
"the freedom of the body from pain, and of the soul from confusion" (ibid.).
This engine follows the katastematic reading: the good is a settled condition
of *ataraxia* (unperturbedness) and *aponia* (bodily ease), not the
maximization of kinetic pleasure. Once pain and disturbance are removed, more
kinetic pleasure only diversifies the good; it does not increase it (Principal
Doctrines 3 and 18).

The verdict is *choiceworthy for the agent's happy life*, not an impersonal
moral judgment. The case author supplies effects indexed to the agent's
circumstances; the engine does not sum pleasures across persons or compare one
person's good with another's. Prudence is the chief virtue and the selection
procedure (Letter to Menoeceus; Principal Doctrine 5). Friendship is the
greatest external good (Principal Doctrine 27). Justice is a covenant of
mutual non-harm whose violation produces fear (Principal Doctrines 31-38).
The fear of death and of the gods is a false belief and a main source of
disturbance (Principal Doctrines 1-2; Lucretius III).

The engine does not decide whether Epicurean friendship is ultimately
instrumental or intrinsic. It reads the friendship effect as a good in the
agent's life, as the texts do. It does not assess whether the gods exist; it
records the fear the action expresses or relieves. It does not model the full
therapeutic practice, the Epicurean community, or a political theory of
justice.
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


class SettledEffect(MoralEnumBase):
	"""How a choice tends to change one settled dimension of the agent's good."""

	INCREASES = auto()
	DECREASES = auto()
	NEUTRAL = auto()
	UNCERTAIN = auto()


class FriendshipEffect(MoralEnumBase):
	"""How a choice tends to change the agent's friendships."""

	STRENGTHENS = auto()
	WEAKENS = auto()
	NEUTRAL = auto()
	UNCERTAIN = auto()


class DesireType(MoralEnumBase):
	"""The kind of desire the choice serves, following Epicurus' classification."""

	NATURAL_NECESSARY = auto()
	NATURAL_UNNECESSARY = auto()
	EMPTY = auto()
	MIXED = auto()
	UNDETERMINED = auto()


class FearBasis(MoralEnumBase):
	"""The false fear a choice expresses or relieves, where the case identifies one."""

	DEATH = auto()
	GODS = auto()
	OTHER = auto()
	NONE = auto()
	UNDETERMINED = auto()


class EpicureanMoralValue(PhilosophicalMoralValue):
	"""What the implemented Epicurean reading can conclude about a choice."""

	CHOICEWORTHY = auto()
	UNCHOICEWORTHY = auto()
	NEUTRAL = auto()
	UNDETERMINED = auto()

	def to_core(self) -> MoralValue:
		"""Project the Epicurean verdict onto the shared comparison scale.

		``GOOD`` here means good for the agent's happy life, not impersonally
		good. The projection is a comparison convenience, not a claim that
		Epicurus' ethics is a form of utilitarianism or that it aggregates
		across persons.
		"""
		if self is EpicureanMoralValue.CHOICEWORTHY:
			return MoralValue.GOOD
		if self is EpicureanMoralValue.UNCHOICEWORTHY:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Return a one-sentence public gloss for this verdict."""
		if self is EpicureanMoralValue.CHOICEWORTHY:
			return (
				"Tends to the agent's tranquil and physically easeful life through "
				"prudence, friendship, justice, and a non-empty desire"
			)
		if self is EpicureanMoralValue.UNCHOICEWORTHY:
			return (
				"Undermines the agent's happy life through injustice, imprudence, an "
				"empty desire, a false fear, or a settled loss of tranquility or "
				"bodily ease"
			)
		if self is EpicureanMoralValue.NEUTRAL:
			return (
				"Permissible but not necessary, or an unranked trade-off between "
				"tranquility, bodily ease, and friendship"
			)
		return (
			"The supplied premises do not settle the choice's tendency for the agent's happy life"
		)


TRANQUILITY_EFFECT = PremiseDefinition(
	key="epicurean.tranquility_effect",
	title="Effect on tranquility",
	description=(
		"How the choice tends to change the agent's *ataraxia*, the settled freedom "
		"of the soul from disturbance."
	),
	semantics=(
		"INCREASES when the choice tends to remove or reduce mental disturbance and "
		"leave the agent more settled; DECREASES when it tends to introduce fear, "
		"anxiety, or confusion; NEUTRAL when it leaves the agent's settled state "
		"unchanged; UNCERTAIN when the case does not settle the tendency. The case "
		"author supplies the long-term settled tendency, not the immediate feeling."
	),
	semantics_id="epicurean.tranquility_effect.v1",
	owner="epicurean",
	value_type=EnumType(SettledEffect),
	domain_note="One of INCREASES, DECREASES, NEUTRAL, or UNCERTAIN.",
)


BODILY_EASE_EFFECT = PremiseDefinition(
	key="epicurean.bodily_ease_effect",
	title="Effect on bodily ease",
	description=(
		"How the choice tends to change the agent's *aponia*, the settled freedom "
		"of the body from pain."
	),
	semantics=(
		"INCREASES when the choice tends to remove or reduce bodily pain and leave "
		"the agent more at ease; DECREASES when it tends to introduce or worsen "
		"bodily pain; NEUTRAL when it leaves the settled bodily state unchanged; "
		"UNCERTAIN when the case does not settle the tendency. The case author "
		"supplies the long-term settled tendency, not the immediate sensation."
	),
	semantics_id="epicurean.bodily_ease_effect.v1",
	owner="epicurean",
	value_type=EnumType(SettledEffect),
	domain_note="One of INCREASES, DECREASES, NEUTRAL, or UNCERTAIN.",
)


PRUDENCE = PremiseDefinition(
	key="epicurean.prudence",
	title="Prudence",
	description=(
		"Whether the choice is prudent, considering the agent's circumstances, "
		"needs, and the limits of the goods."
	),
	semantics=(
		"True when the choice reflects the art of selecting among pleasures and "
		"pains that Epicurus calls prudence (phronesis), the chief virtue from which "
		"the others depend (Letter to Menoeceus; Principal Doctrine 5). False when "
		"the choice is imprudent even if it yields an immediate pleasure. The "
		"premise is the case author's assessment of the choice, not a conclusion "
		"the engine derives from the effects."
	),
	semantics_id="epicurean.prudence.v1",
	owner="epicurean",
	value_type=BooleanType(),
	domain_note="True or false.",
)


FRIENDSHIP_EFFECT = PremiseDefinition(
	key="epicurean.friendship_effect",
	title="Effect on friendship",
	description=(
		"How the choice tends to change the agent's friendships, the greatest external good."
	),
	semantics=(
		"STRENGTHENS when the choice tends to deepen or secure the agent's "
		"friendships; WEAKENS when it tends to damage or lose them; NEUTRAL when it "
		"leaves them unchanged; UNCERTAIN when the case does not settle the effect. "
		"Principal Doctrine 27 calls friendship the most important of the things "
		"wisdom provides for a happy life. The engine records the effect and does "
		"not decide whether friendship is ultimately instrumental or intrinsic."
	),
	semantics_id="epicurean.friendship_effect.v1",
	owner="epicurean",
	value_type=EnumType(FriendshipEffect),
	domain_note="One of STRENGTHENS, WEAKENS, NEUTRAL, or UNCERTAIN.",
)


JUSTICE = PremiseDefinition(
	key="epicurean.justice",
	title="Justice",
	description=("Whether the choice honors the covenant neither to harm others nor to be harmed."),
	semantics=(
		"True when the choice keeps the mutual compact of non-harm that Epicurus "
		"calls natural justice (Principal Doctrines 31-38); false when it violates "
		"that compact. Justice is not treated as an independent Platonic reality: "
		"injustice is bad because it brings the fear of detection and punishment, "
		"which disturbs the agent's tranquility (Principal Doctrine 34). The premise "
		"records the covenant relation, not a separate moral absolute."
	),
	semantics_id="epicurean.justice.v1",
	owner="epicurean",
	value_type=BooleanType(),
	domain_note="True or false.",
)


DESIRE_TYPE = PremiseDefinition(
	key="epicurean.desire_type",
	title="Desire type",
	description=(
		"The kind of desire the choice serves: natural and necessary, natural but "
		"unnecessary, empty, mixed, or undetermined."
	),
	semantics=(
		"NATURAL_NECESSARY when the desire removes pain or is required for life or "
		"happiness; NATURAL_UNNECESSARY when it diversifies pleasure without "
		"removing pain; EMPTY when it rests on a vain opinion such as wealth, fame, "
		"or immortality and is insatiable (Principal Doctrines 29-30; Letter to "
		"Menoeceus); MIXED when the choice serves more than one kind; UNDETERMINED "
		"when the case does not classify it. An empty desire is the therapeutic "
		"target, not a source of the good."
	),
	semantics_id="epicurean.desire_type.v1",
	owner="epicurean",
	value_type=EnumType(DesireType),
	domain_note=("One of NATURAL_NECESSARY, NATURAL_UNNECESSARY, EMPTY, MIXED, or UNDETERMINED."),
)


FEAR_BASIS = PremiseDefinition(
	key="epicurean.fear_basis",
	title="Fear basis",
	description=(
		"The fear the choice expresses or relieves, where the case identifies one: "
		"death, the gods, another fear, none, or undetermined."
	),
	semantics=(
		"DEATH when the choice is driven by the fear of death or the longing for "
		"immortality; GODS when it is driven by the fear of divine punishment; OTHER "
		"when another fear is at issue; NONE when no fear is at issue; UNDETERMINED "
		"when the case does not say. Epicurus holds that death is nothing to us and "
		"that the gods are blessed and unconcerned with human affairs (Principal "
		"Doctrines 1-2; Lucretius III). The premise records the diagnosis; the "
		"engine does not assess whether the gods exist."
	),
	semantics_id="epicurean.fear_basis.v1",
	owner="epicurean",
	value_type=EnumType(FearBasis),
	domain_note="One of DEATH, GODS, OTHER, NONE, or UNDETERMINED.",
)


EPICUREAN_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	TRANQUILITY_EFFECT,
	BODILY_EASE_EFFECT,
	PRUDENCE,
	FRIENDSHIP_EFFECT,
	JUSTICE,
	DESIRE_TYPE,
	FEAR_BASIS,
)


@dataclass(frozen=True, slots=True)
class EpicureanPremises:
	"""The typed premise view this engine reads, in binding order."""

	tranquility_effect: SettledEffect
	bodily_ease_effect: SettledEffect
	prudence: bool
	friendship_effect: FriendshipEffect
	justice: bool
	desire_type: DesireType
	fear_basis: FearBasis


EPICUREAN_CONTRACT = EngineContract(
	engine_id="epicurean",
	display_name="Epicurean",
	version="1",
	verdict_type=EpicureanMoralValue,
	premise_type=EpicureanPremises,
	bindings=(
		PremiseBinding(
			TRANQUILITY_EFFECT,
			"tranquility_effect",
			"The tendency for the agent's settled freedom from mental disturbance.",
		),
		PremiseBinding(
			BODILY_EASE_EFFECT,
			"bodily_ease_effect",
			"The tendency for the agent's settled freedom from bodily pain.",
		),
		PremiseBinding(
			PRUDENCE,
			"prudence",
			"Whether the choice is prudent; the chief virtue selects.",
		),
		PremiseBinding(
			FRIENDSHIP_EFFECT,
			"friendship_effect",
			"The tendency for the agent's friendships, the greatest external good.",
		),
		PremiseBinding(
			JUSTICE,
			"justice",
			"Whether the choice keeps the covenant of mutual non-harm.",
		),
		PremiseBinding(
			DESIRE_TYPE,
			"desire_type",
			"The kind of desire the choice serves.",
		),
		PremiseBinding(
			FEAR_BASIS,
			"fear_basis",
			"The fear the choice expresses or relieves.",
		),
	),
)


class EpicureanEngine(MoralEngine[EpicureanPremises, EpicureanMoralValue]):
	"""Apply the implemented katastematic and therapeutic reading.

	The rule is a small decision tree. Justice, empty desires, the fear of
	death or the gods, and imprudence are constraints that defeat
	choiceworthiness before the settled effects are compared. The effects are
	then read as the case author's long-term tendencies, not as a sum of
	kinetic pleasures.
	"""

	contract = EPICUREAN_CONTRACT

	def evaluate_case(self, action: str, premises: EpicureanPremises) -> EpicureanMoralValue:
		"""Return the verdict the implemented Epicurean rule derives."""
		# Justice is a constraint. Injustice is not an independent evil, but
		# the fear of detection and punishment disturbs the agent's life
		# (Principal Doctrines 31-38), so an unjust choice cannot be
		# choiceworthy for the agent's happy life.
		if not premises.justice:
			return EpicureanMoralValue.UNCHOICEWORTHY

		# Serving an empty desire is the therapeutic target. Empty desires are
		# insatiable and produce disturbance (Principal Doctrines 14-15, 29-30).
		if premises.desire_type is DesireType.EMPTY:
			return EpicureanMoralValue.UNCHOICEWORTHY

		# A choice driven by the fear of death or the gods rests on a false
		# belief, one of the main disturbances the therapy addresses
		# (Principal Doctrines 1-2; Letter to Menoeceus; Lucretius III).
		if premises.fear_basis is FearBasis.DEATH or premises.fear_basis is FearBasis.GODS:
			return EpicureanMoralValue.UNCHOICEWORTHY

		# Prudence is the chief virtue and the art of choosing among desires
		# and pains (Letter to Menoeceus; Principal Doctrine 5).
		if not premises.prudence:
			return EpicureanMoralValue.UNCHOICEWORTHY

		# The remaining diagnostic uncertainty blocks a determinate verdict.
		if premises.desire_type is DesireType.MIXED:
			return EpicureanMoralValue.UNDETERMINED
		if premises.desire_type is DesireType.UNDETERMINED:
			return EpicureanMoralValue.UNDETERMINED
		if premises.fear_basis is FearBasis.UNDETERMINED:
			return EpicureanMoralValue.UNDETERMINED
		if premises.friendship_effect is FriendshipEffect.UNCERTAIN:
			return EpicureanMoralValue.UNDETERMINED
		if premises.tranquility_effect is SettledEffect.UNCERTAIN:
			return EpicureanMoralValue.UNDETERMINED
		if premises.bodily_ease_effect is SettledEffect.UNCERTAIN:
			return EpicureanMoralValue.UNDETERMINED

		tranquility = premises.tranquility_effect
		bodily_ease = premises.bodily_ease_effect

		# A settled loss on both dimensions is a loss of the goal itself.
		if tranquility is SettledEffect.DECREASES and bodily_ease is SettledEffect.DECREASES:
			return EpicureanMoralValue.UNCHOICEWORTHY

		# A settled loss on one dimension with no gain on the other is not
		# choiceworthy; nothing in the texts supplies a compensating good here.
		if tranquility is SettledEffect.DECREASES and bodily_ease is SettledEffect.NEUTRAL:
			return EpicureanMoralValue.UNCHOICEWORTHY
		if bodily_ease is SettledEffect.DECREASES and tranquility is SettledEffect.NEUTRAL:
			return EpicureanMoralValue.UNCHOICEWORTHY

		# One dimension increases while the other decreases. Epicurus gives no
		# common metric for ataraxia and aponia, so the engine reports an
		# unranked trade-off rather than inventing a rate of exchange.
		if tranquility is SettledEffect.DECREASES or bodily_ease is SettledEffect.DECREASES:
			return EpicureanMoralValue.NEUTRAL

		# From here neither settled effect decreases. A gain on either
		# dimension tends toward the goal; a weakening of friendship qualifies
		# it because friendship is the greatest external good (PD 27).
		if tranquility is SettledEffect.INCREASES or bodily_ease is SettledEffect.INCREASES:
			if premises.friendship_effect is FriendshipEffect.WEAKENS:
				return EpicureanMoralValue.NEUTRAL
			return EpicureanMoralValue.CHOICEWORTHY

		# Both settled effects are neutral. A natural but unnecessary pleasure
		# diversifies the good without increasing it (PD 18); friendship can
		# still make the choice choiceworthy on its own (PD 27).
		if premises.friendship_effect is FriendshipEffect.STRENGTHENS:
			return EpicureanMoralValue.CHOICEWORTHY
		return EpicureanMoralValue.NEUTRAL


__all__ = [
	"BODILY_EASE_EFFECT",
	"DESIRE_TYPE",
	"EPICUREAN_CONTRACT",
	"EPICUREAN_PREMISE_DEFINITIONS",
	"FEAR_BASIS",
	"FRIENDSHIP_EFFECT",
	"JUSTICE",
	"PRUDENCE",
	"TRANQUILITY_EFFECT",
	"DesireType",
	"EpicureanEngine",
	"EpicureanMoralValue",
	"EpicureanPremises",
	"FearBasis",
	"FriendshipEffect",
	"SettledEffect",
]
