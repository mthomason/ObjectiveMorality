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

Justice is read through the fear of detection rather than as an independent
absolute. An injustice with a live risk of detection, or with an identified
fear, is unchoiceworthy because the fear disturbs tranquility (PD 34-36). A
secret injustice with no detection risk and no fear is reported separately as
``UNJUST_BUT_SECURE``: the sensible-knave case, where the engine does not
manufacture a disturbance the premises do not supply. A weakened friendship
with no settled gain is unchoiceworthy, because friendship is the greatest
external good (PD 27). A choice driven by an unidentified fear is not treated
as either a proven empty fear or a settled good; it is undetermined.

The engine does not decide whether Epicurean friendship is ultimately
instrumental or intrinsic. It reads the friendship effect as a good in the
agent's life, as the texts do. It does not assess whether the gods exist; it
records the fear the action expresses or relieves. It does not model the full
therapeutic practice, the Epicurean community, or a political theory of
justice.
"""

from dataclasses import dataclass
from enum import auto
from typing import Optional

from ..base import MoralEnumBase
from ..contracts import (
	BooleanType,
	EngineContract,
	EnumType,
	PremiseBinding,
	PremiseDefinition,
)
from ..engine import EngineAssessment, MoralEngine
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


class DetectionRisk(MoralEnumBase):
	"""How likely an unjust choice is to be detected and punished."""

	LOW = auto()
	MODERATE = auto()
	HIGH = auto()
	UNDETERMINED = auto()


class EpicureanMoralValue(PhilosophicalMoralValue):
	"""What the implemented Epicurean reading can conclude about a choice."""

	CHOICEWORTHY = auto()
	UNCHOICEWORTHY = auto()
	UNJUST_BUT_SECURE = auto()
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
				"Undermines the agent's happy life through injustice with detection "
				"or fear, imprudence, an empty desire, a false fear, a weakened "
				"friendship without a settled gain, or a settled loss of "
				"tranquility or bodily ease"
			)
		if self is EpicureanMoralValue.UNJUST_BUT_SECURE:
			return (
				"Breaks the covenant of non-harm, but no detection risk or fear is "
				"supplied, so the Epicurean account identifies no disturbance that "
				"makes the choice unchoiceworthy for the agent; this is the "
				"sensible-knave limit"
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
		"which disturbs the agent's tranquility (Principal Doctrine 34). The "
		"engine therefore reads detection_risk when this premise is false. The "
		"premise records the covenant relation, not a separate moral absolute."
	),
	semantics_id="epicurean.justice.v2",
	owner="epicurean",
	value_type=BooleanType(),
	domain_note="True or false.",
)


DETECTION_RISK = PremiseDefinition(
	key="epicurean.detection_risk",
	title="Detection risk",
	description=(
		"How likely an unjust choice is to be detected and punished, as judged by the case author."
	),
	semantics=(
		"LOW when the injustice is secret or no realistic detection or punishment "
		"is expected; MODERATE or HIGH when detection or punishment is a live "
		"prospect. Read only when justice is false. Principal Doctrine 34 grounds "
		"the badness of injustice in the fear of not escaping punishment, and "
		"Principal Doctrines 35-36 tie that fear to disturbance. A secure injustice "
		"with LOW risk and no identified fear is reported as UNJUST_BUT_SECURE "
		"rather than UNCHOICEWORTHY; the engine does not invent a disturbance the "
		"premises do not supply. The engine does not measure detection."
	),
	semantics_id="epicurean.detection_risk.v1",
	owner="epicurean",
	value_type=EnumType(DetectionRisk),
	domain_note="One of LOW, MODERATE, HIGH, or UNDETERMINED.",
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
	DETECTION_RISK,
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
	detection_risk: DetectionRisk
	desire_type: DesireType
	fear_basis: FearBasis


EPICUREAN_CONTRACT = EngineContract(
	engine_id="epicurean",
	display_name="Epicurean",
	version="2",
	verdict_type=EpicureanMoralValue,
	premise_type=EpicureanPremises,
	evaluand="a choice assessed for the agent's own happy life",
	question=(
		"Does the choice tend toward the agent's settled tranquility and bodily "
		"ease through prudence, friendship, and justice, or does it rest on an "
		"empty desire or a false fear?"
	),
	interpretation_id="epicurean.katastematic-therapeutic.v2",
	maturity="defensible-with-limitations",
	public_sources=(
		"Diogenes Laertius, Lives of Eminent Philosophers, Book X (Epicurus), "
		"Letter to Menoeceus and Principal Doctrines, trans. Yonge",
		"Epicurus, The Extant Remains, ed. and trans. Bailey (1926)",
		"Lucretius, On the Nature of Things, trans. Leonard, Book III",
		"O'Connor, 'The Invulnerable Pleasures of Epicurean Friendship' (1989)",
		"Stanford Encyclopedia of Philosophy, 'Epicurus', sections 4-6",
	),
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
			DETECTION_RISK,
			"detection_risk",
			"Whether an unjust choice is likely to be detected and punished.",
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


_EPICUREAN_SOURCES: tuple[str, ...] = (
	"Diogenes Laertius X, Letter to Menoeceus and Principal Doctrines, trans. Yonge",
	"Epicurus, The Extant Remains, ed. and trans. Bailey (1926)",
	"Lucretius, On the Nature of Things, Book III, trans. Leonard",
	"O'Connor, 'The Invulnerable Pleasures of Epicurean Friendship' (1989)",
	"Stanford Encyclopedia of Philosophy, 'Epicurus', sections 4-6",
)

_EPICUREAN_LIMITATIONS: tuple[str, ...] = (
	"The verdict is agent-relative: GOOD means good for the agent's happy life, "
	"not impersonally good, and the engine does not aggregate across persons.",
	"The case author supplies the settled tendencies, the desire classification, "
	"the fear diagnosis, and the detection risk; the engine does not measure them "
	"or diagnose a real person.",
)

_ALL_EPICUREAN_PREMISES: tuple[str, ...] = (
	TRANQUILITY_EFFECT.key,
	BODILY_EASE_EFFECT.key,
	PRUDENCE.key,
	FRIENDSHIP_EFFECT.key,
	JUSTICE.key,
	DETECTION_RISK.key,
	DESIRE_TYPE.key,
	FEAR_BASIS.key,
)

_SETTLED_PREMISES: tuple[str, ...] = (
	TRANQUILITY_EFFECT.key,
	BODILY_EASE_EFFECT.key,
)

_JUSTICE_PREMISES: tuple[str, ...] = (
	JUSTICE.key,
	DETECTION_RISK.key,
	FEAR_BASIS.key,
)


class EpicureanEngine(MoralEngine[EpicureanPremises, EpicureanMoralValue]):
	"""Apply the implemented katastematic and therapeutic reading.

	The rule is a small decision tree. Justice with detection or fear, empty
	desires, the fear of death or the gods, and imprudence are constraints that
	defeat choiceworthiness before the settled effects are compared. The effects
	are then read as the case author's long-term tendencies, not as a sum of
	kinetic pleasures. A secure injustice is reported separately, and a
	weakened friendship with no settled gain is unchoiceworthy.
	"""

	contract = EPICUREAN_CONTRACT

	def assess_case(self, action: str, premises: EpicureanPremises) -> EngineAssessment:
		"""Apply the declared reading and explain the branch that decided it."""
		if not premises.justice:
			return self._assess_injustice(premises)

		# Serving an empty desire is the therapeutic target. Empty desires are
		# insatiable and produce disturbance (Principal Doctrines 14-15, 29-30).
		if premises.desire_type is DesireType.EMPTY:
			return self._assessment(
				EpicureanMoralValue.UNCHOICEWORTHY,
				"empty_desire",
				"The choice serves an empty desire. Empty desires are insatiable "
				"and rest on a vain opinion, so the choice is unchoiceworthy for "
				"the agent's happy life.",
				(DESIRE_TYPE.key,),
			)

		# A choice driven by the fear of death or the gods rests on a false
		# belief, one of the main disturbances the therapy addresses
		# (Principal Doctrines 1-2; Letter to Menoeceus; Lucretius III).
		if premises.fear_basis is FearBasis.DEATH or premises.fear_basis is FearBasis.GODS:
			return self._assessment(
				EpicureanMoralValue.UNCHOICEWORTHY,
				"false_fear_of_death_or_gods",
				"The choice is driven by the fear of death or of the gods. "
				"Epicurus treats that fear as a false belief and a main source of "
				"disturbance, so the choice is unchoiceworthy.",
				(FEAR_BASIS.key,),
			)

		# Prudence is the chief virtue and the art of choosing among desires
		# and pains (Letter to Menoeceus; Principal Doctrine 5).
		if not premises.prudence:
			return self._assessment(
				EpicureanMoralValue.UNCHOICEWORTHY,
				"imprudent_choice",
				"The choice is imprudent. Prudence is the chief virtue and the "
				"selection procedure for pleasures and pains, so an imprudent "
				"choice is unchoiceworthy even when it yields an immediate "
				"pleasure.",
				(PRUDENCE.key,),
			)

		# The remaining diagnostic uncertainty blocks a determinate verdict.
		if premises.desire_type is DesireType.MIXED:
			return self._assessment(
				EpicureanMoralValue.UNDETERMINED,
				"mixed_desire_type",
				"The choice serves more than one kind of desire, so the engine "
				"cannot settle its tendency for the agent's happy life.",
				(DESIRE_TYPE.key,),
			)
		if premises.desire_type is DesireType.UNDETERMINED:
			return self._assessment(
				EpicureanMoralValue.UNDETERMINED,
				"unclassified_desire_type",
				"The case does not classify the desire the choice serves, so the "
				"engine cannot settle its tendency for the agent's happy life.",
				(DESIRE_TYPE.key,),
			)
		if premises.fear_basis is FearBasis.UNDETERMINED:
			return self._assessment(
				EpicureanMoralValue.UNDETERMINED,
				"unclassified_fear_basis",
				"The case does not say whether a fear is at issue, so the "
				"therapeutic diagnosis is unsettled.",
				(FEAR_BASIS.key,),
			)
		if premises.fear_basis is FearBasis.OTHER:
			return self._assessment(
				EpicureanMoralValue.UNDETERMINED,
				"other_fear_unclassified",
				"The case identifies another fear driving the choice. The engine "
				"treats the fear of death and of the gods as false beliefs with a "
				"settled Epicurean diagnosis, but it does not assess whether this "
				"other fear is empty or well-founded, so the diagnostic verdict is "
				"undetermined.",
				(FEAR_BASIS.key,),
			)
		if premises.friendship_effect is FriendshipEffect.UNCERTAIN:
			return self._assessment(
				EpicureanMoralValue.UNDETERMINED,
				"uncertain_friendship_effect",
				"The effect on the agent's friendships is unsettled. Friendship is "
				"the greatest external good, so the engine cannot rank the choice "
				"without it.",
				(FRIENDSHIP_EFFECT.key,),
			)
		if premises.tranquility_effect is SettledEffect.UNCERTAIN:
			return self._assessment(
				EpicureanMoralValue.UNDETERMINED,
				"uncertain_tranquility_effect",
				"The settled effect on the agent's tranquility is unsettled, so "
				"the engine cannot rank the choice.",
				(TRANQUILITY_EFFECT.key,),
			)
		if premises.bodily_ease_effect is SettledEffect.UNCERTAIN:
			return self._assessment(
				EpicureanMoralValue.UNDETERMINED,
				"uncertain_bodily_ease_effect",
				"The settled effect on the agent's bodily ease is unsettled, so "
				"the engine cannot rank the choice.",
				(BODILY_EASE_EFFECT.key,),
			)

		tranquility = premises.tranquility_effect
		bodily_ease = premises.bodily_ease_effect

		# A settled loss on both dimensions is a loss of the goal itself.
		if tranquility is SettledEffect.DECREASES and bodily_ease is SettledEffect.DECREASES:
			return self._assessment(
				EpicureanMoralValue.UNCHOICEWORTHY,
				"settled_loss_on_both_dimensions",
				"The choice decreases both tranquility and bodily ease. Both are "
				"dimensions of the Epicurean goal, so a settled loss on both is "
				"unchoiceworthy.",
				_SETTLED_PREMISES,
			)

		# A settled loss on one dimension with no gain on the other is not
		# choiceworthy; nothing in the texts supplies a compensating good here.
		if tranquility is SettledEffect.DECREASES and bodily_ease is SettledEffect.NEUTRAL:
			return self._assessment(
				EpicureanMoralValue.UNCHOICEWORTHY,
				"settled_loss_without_compensating_gain",
				"The choice decreases tranquility while leaving bodily ease "
				"unchanged. With no gain on the other dimension, nothing in the "
				"supplied premises compensates for the settled loss.",
				_SETTLED_PREMISES,
			)
		if bodily_ease is SettledEffect.DECREASES and tranquility is SettledEffect.NEUTRAL:
			return self._assessment(
				EpicureanMoralValue.UNCHOICEWORTHY,
				"settled_loss_without_compensating_gain",
				"The choice decreases bodily ease while leaving tranquility "
				"unchanged. With no gain on the other dimension, nothing in the "
				"supplied premises compensates for the settled loss.",
				_SETTLED_PREMISES,
			)

		# One dimension increases while the other decreases. Epicurus gives no
		# common metric for ataraxia and aponia, so the engine reports an
		# unranked trade-off rather than inventing a rate of exchange.
		if tranquility is SettledEffect.DECREASES or bodily_ease is SettledEffect.DECREASES:
			return self._assessment(
				EpicureanMoralValue.NEUTRAL,
				"unranked_settled_tradeoff",
				"One settled dimension increases while the other decreases. "
				"Epicurus gives no common metric for ataraxia and aponia, so the "
				"engine reports an unranked trade-off rather than inventing an "
				"exchange rate.",
				_SETTLED_PREMISES,
			)

		# From here neither settled effect decreases. A gain on either
		# dimension tends toward the goal; a weakening of friendship qualifies
		# it because friendship is the greatest external good (PD 27).
		if tranquility is SettledEffect.INCREASES or bodily_ease is SettledEffect.INCREASES:
			if premises.friendship_effect is FriendshipEffect.WEAKENS:
				return self._assessment(
					EpicureanMoralValue.NEUTRAL,
					"settled_gain_with_weakened_friendship",
					"The choice increases tranquility or bodily ease, but it weakens "
					"friendship, the greatest external good. The gain and the loss "
					"have no common metric, so the engine reports an unranked "
					"trade-off.",
					(*_SETTLED_PREMISES, FRIENDSHIP_EFFECT.key),
				)
			return self._assessment(
				EpicureanMoralValue.CHOICEWORTHY,
				"settled_gain_without_friendship_loss",
				"The choice increases tranquility or bodily ease without weakening "
				"friendship, so it tends toward the agent's happy life.",
				(*_SETTLED_PREMISES, FRIENDSHIP_EFFECT.key),
			)

		# Both settled effects are neutral. A natural but unnecessary pleasure
		# diversifies the good without increasing it (PD 18); friendship can
		# still make the choice choiceworthy on its own (PD 27). A weakened
		# friendship with no settled gain is a loss of the greatest external
		# good, not a neutral result.
		if premises.friendship_effect is FriendshipEffect.WEAKENS:
			return self._assessment(
				EpicureanMoralValue.UNCHOICEWORTHY,
				"friendship_weakened_without_settled_gain",
				"Neither settled dimension increases, and the choice weakens "
				"friendship, the greatest external good (PD 27). With no "
				"compensating settled gain, the choice is unchoiceworthy for the "
				"agent's happy life.",
				(*_SETTLED_PREMISES, FRIENDSHIP_EFFECT.key),
			)
		if premises.friendship_effect is FriendshipEffect.STRENGTHENS:
			return self._assessment(
				EpicureanMoralValue.CHOICEWORTHY,
				"neutral_effects_with_strengthened_friendship",
				"Neither settled dimension changes, but the choice strengthens "
				"friendship, the greatest external good, so it is choiceworthy on "
				"that ground (PD 27).",
				(*_SETTLED_PREMISES, FRIENDSHIP_EFFECT.key),
			)
		return self._assessment(
			EpicureanMoralValue.NEUTRAL,
			"neutral_effects_without_friendship_change",
			"Neither settled dimension changes and friendship is unchanged. A "
			"natural but unnecessary pleasure diversifies the good without "
			"increasing it (PD 18), so the choice is permissible but not "
			"choiceworthy on the supplied premises.",
			(*_SETTLED_PREMISES, FRIENDSHIP_EFFECT.key),
		)

	def _assess_injustice(self, premises: EpicureanPremises) -> EngineAssessment:
		"""Assess an unjust choice through detection, fear, and security.

		Epicurus does not treat injustice as an independent absolute. Its
		prudential badness is the fear of detection and punishment, which
		disturbs tranquility (PD 34-36). A secure injustice with no detection
		risk and no identified fear is therefore reported separately rather than
		categorically called unchoiceworthy.
		"""
		if (
			premises.detection_risk is DetectionRisk.MODERATE
			or premises.detection_risk is DetectionRisk.HIGH
		):
			return self._assessment(
				EpicureanMoralValue.UNCHOICEWORTHY,
				"injustice_with_detection_risk",
				"The choice breaks the covenant of non-harm, and detection or "
				"punishment is a live prospect. The fear of detection disturbs the "
				"agent's tranquility, so the choice is unchoiceworthy for the "
				"agent's happy life.",
				_JUSTICE_PREMISES,
			)
		if (
			premises.fear_basis is FearBasis.DEATH
			or premises.fear_basis is FearBasis.GODS
			or premises.fear_basis is FearBasis.OTHER
		):
			return self._assessment(
				EpicureanMoralValue.UNCHOICEWORTHY,
				"injustice_with_identified_fear",
				"The choice breaks the covenant of non-harm, and the case "
				"identifies a fear the choice expresses or relieves. The fear is "
				"itself a disturbance, so the choice is unchoiceworthy on the "
				"supplied diagnosis.",
				_JUSTICE_PREMISES,
			)
		if premises.detection_risk is DetectionRisk.LOW and premises.fear_basis is FearBasis.NONE:
			return self._assessment(
				EpicureanMoralValue.UNJUST_BUT_SECURE,
				"secure_injustice_without_detection_or_fear",
				"The choice breaks the covenant of non-harm, but the case reports "
				"that detection is unlikely and supplies no fear. Principal "
				"Doctrine 34 grounds the badness of injustice in the fear of "
				"punishment; with no detection and no fear, the supplied premises "
				"identify no disturbance that makes the choice unchoiceworthy for "
				"the agent. This is the sensible-knave limit, not an endorsement.",
				_JUSTICE_PREMISES,
			)
		return self._assessment(
			EpicureanMoralValue.UNDETERMINED,
			"injustice_exposure_unsettled",
			"The choice breaks the covenant of non-harm, but the premises do not "
			"settle whether detection or fear is present. The agent-relative "
			"verdict is therefore undetermined.",
			_JUSTICE_PREMISES,
		)

	def _assessment(
		self,
		verdict: EpicureanMoralValue,
		branch_id: str,
		explanation: str,
		decisive_premises: tuple[str, ...],
		considered_premises: Optional[tuple[str, ...]] = None,
	) -> EngineAssessment:
		"""Build an assessment with the engine's common sources and limits."""
		return EngineAssessment(
			verdict=verdict,
			branch_id=branch_id,
			explanation=explanation,
			decisive_premises=decisive_premises,
			considered_premises=(
				_ALL_EPICUREAN_PREMISES if considered_premises is None else considered_premises
			),
			sources=_EPICUREAN_SOURCES,
			limitations=_EPICUREAN_LIMITATIONS,
		)


__all__ = [
	"BODILY_EASE_EFFECT",
	"DESIRE_TYPE",
	"DETECTION_RISK",
	"EPICUREAN_CONTRACT",
	"EPICUREAN_PREMISE_DEFINITIONS",
	"FEAR_BASIS",
	"FRIENDSHIP_EFFECT",
	"JUSTICE",
	"PRUDENCE",
	"TRANQUILITY_EFFECT",
	"DesireType",
	"DetectionRisk",
	"EpicureanEngine",
	"EpicureanMoralValue",
	"EpicureanPremises",
	"FearBasis",
	"FriendshipEffect",
	"SettledEffect",
]
