#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The Environmental (Leopold) engine: a land-ethic reading of the biotic community.

Aldo Leopold's maxim is the normative core of this engine: "A thing is right
when it tends to preserve the integrity, stability, and beauty of the biotic
community. It is wrong when it tends otherwise" (*A Sand County Almanac*,
1949, pp. 224-25, quoted in Wardrope 2019 and the SEP entry *Environmental
Ethics*, section 2).

The engine implements the maxim, not the whole land ethic. It does not model
Leopold's "ethical sequence," his account of the ecological conscience, or the
practice of moral perception through which the maxim is learned. It also does
not settle the metaphysical question of standing. The first-pass contract
recorded the case author's standing scope and the harm's reversibility, but
neither could change a verdict, so the current contract does not bind either.
The version-2 ``StandingScope`` and ``Reversibility`` definitions remain public
vocabulary for the case's assumptions. The verdict remains the
community-level tendency the maxim asks about.

The maxim is read conjunctively. Its "right" clause names integrity, stability,
and beauty together, so the engine returns ``PRESERVES_INTEGRITY`` only when
all three goods are preserved. A case that preserves some of the goods while
leaving the others neutral is ``PARTIALLY_PRESERVES``: the action has a real
preserving tendency, but it does not satisfy the maxim's full condition. The
contrast is not symmetric. The maxim's "wrong" clause says that a thing is
wrong when it "tends otherwise," so a degradation of any one good, with none
preserved, is ``HARMS_INTEGRITY`` even when the other goods are neutral.

The three goods are not ranked. The engine records each as preserved, degraded,
neutral, or uncertain, and returns ``MIXED`` when they conflict rather than
inventing a weight Leopold never supplied. A preserving tendency is qualified
by individual harm above ``LOW``: `MODERATE` and `HIGH` individual harm return
``MIXED`` so that a community-level gain is not reported as an
all-things-considered approval (the "environmental fascism" objection raised
by Regan against Callicott's early holism). ``LOW`` harm does not qualify the
verdict. The threshold is a modeling choice, not a derivation from Leopold or
Regan.

The engine cannot aggregate individual contributions into a cumulative effect.
A case about dispersed emissions or many small actions must supply the
community tendency itself; the engine does not infer it from a single act.
That is the collective-action limit stated on the public research page.
"""

from dataclasses import dataclass
from enum import auto
from types import MappingProxyType
from typing import Mapping, Optional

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


class CommunityEffect(MoralEnumBase):
	"""The tendency of an action toward one of Leopold's three community goods."""

	PRESERVES = auto()
	DEGRADES = auto()
	NEUTRAL = auto()
	UNCERTAIN = auto()


class StandingScope(MoralEnumBase):
	"""Whose good the case assumes when it describes the affected community.

	This is a report of the case's assumptions, not a measure of intrinsic
	value. The engine does not settle the standing debate between
	anthropocentrism, pathocentrism, biocentrism, and ecocentrism.
	"""

	ANTHROPOCENTRIC = auto()
	PATHOCENTRIC = auto()
	BIOCENTRIC = auto()
	ECOCENTRIC = auto()


class IndividualHarm(MoralEnumBase):
	"""Harm to individual living beings, human or nonhuman, affected by the action."""

	NONE = auto()
	LOW = auto()
	MODERATE = auto()
	HIGH = auto()
	UNCERTAIN = auto()


class Reversibility(MoralEnumBase):
	"""Whether the action's harm to the community can be undone."""

	REVERSIBLE = auto()
	PARTIALLY_REVERSIBLE = auto()
	IRREVERSIBLE = auto()
	UNCERTAIN = auto()


class FutureEffect(MoralEnumBase):
	"""The action's tendency for future generations and the future community."""

	PRESERVES = auto()
	DEGRADES = auto()
	NEUTRAL = auto()
	NOT_AFFECTED = auto()
	UNCERTAIN = auto()


class EnvironmentalMoralValue(PhilosophicalMoralValue):
	"""What the implemented Leopoldian land-ethic reading can conclude."""

	PRESERVES_INTEGRITY = auto()
	PARTIALLY_PRESERVES = auto()
	HARMS_INTEGRITY = auto()
	MIXED = auto()
	NOT_APPLICABLE = auto()
	UNDETERMINED = auto()

	def to_core(self) -> MoralValue:
		"""Project the land-ethic verdict onto the shared comparison scale.

		The projection is coarse on purpose. ``PARTIALLY_PRESERVES`` and ``MIXED``
		are not indifference: the first records an incomplete preservation, and
		the second records a conflict among the goods or a qualification of an
		otherwise preserving tendency. ``NOT_APPLICABLE`` and ``UNDETERMINED``
		are likewise reported as ``NEUTRAL`` only because the comparison scale
		has no separate member for them.
		"""
		if self is EnvironmentalMoralValue.PRESERVES_INTEGRITY:
			return MoralValue.GOOD
		if self is EnvironmentalMoralValue.HARMS_INTEGRITY:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		"""Return a one-sentence public gloss for this verdict."""
		if self is EnvironmentalMoralValue.PRESERVES_INTEGRITY:
			return (
				"Tends to preserve all three of the community's integrity, stability, "
				"and beauty, with no established individual harm above LOW and no "
				"degrading or uncertain future effect"
			)
		if self is EnvironmentalMoralValue.PARTIALLY_PRESERVES:
			return (
				"Tends to preserve some but not all of the community's integrity, "
				"stability, and beauty while degrading none"
			)
		if self is EnvironmentalMoralValue.HARMS_INTEGRITY:
			return (
				"Tends to degrade at least one of the community's integrity, "
				"stability, and beauty while preserving none"
			)
		if self is EnvironmentalMoralValue.MIXED:
			return (
				"The community goods conflict, or a preserving tendency is qualified "
				"by established individual harm above LOW or by a degrading future effect"
			)
		if self is EnvironmentalMoralValue.NOT_APPLICABLE:
			return (
				"The action does not engage the maxim: no biotic community is "
				"affected, or none of the three goods is affected"
			)
		return "The supplied premises leave the land-ethic tendency unsettled"


BIOTIC_COMMUNITY_AFFECTED = PremiseDefinition(
	key="environmental.biotic_community_affected",
	title="Biotic community affected",
	description=(
		"Whether the action or policy has a tendency to affect the integrity, "
		"stability, or beauty of a biotic community."
	),
	semantics=(
		"True when the action or policy can be assessed by Leopold's maxim because "
		"it tends to affect the community's composition and function, its resilience, "
		"or its aesthetic value. False when it has no bearing on any biotic community, "
		"in which case the maxim does not apply. False is an applicability judgment, "
		"not a way to avoid an inconvenient ecological finding."
	),
	semantics_id="environmental.biotic_community_affected.v1",
	owner="environmental_ethics",
	value_type=BooleanType(),
	domain_note="True or false.",
)


INTEGRITY_EFFECT = PremiseDefinition(
	key="environmental.integrity_effect",
	title="Effect on integrity",
	description=(
		"How the action tends to change the biotic community's composition, "
		"structure, and function."
	),
	semantics=(
		"PRESERVES when the action tends to maintain the community's native "
		"composition and functioning; DEGRADES when it tends to simplify, fragment, "
		"or disrupt them; NEUTRAL when it has no tendency either way; UNCERTAIN when "
		"the evidence does not settle the tendency. 'Tends to' is forward-looking "
		"and probabilistic, as Leopold's maxim is."
	),
	semantics_id="environmental.integrity_effect.v1",
	owner="environmental_ethics",
	value_type=EnumType(CommunityEffect),
	domain_note="One of PRESERVES, DEGRADES, NEUTRAL, or UNCERTAIN.",
)


STABILITY_EFFECT = PremiseDefinition(
	key="environmental.stability_effect",
	title="Effect on stability",
	description=(
		"How the action tends to change the biotic community's resilience and "
		"persistence through disturbance."
	),
	semantics=(
		"PRESERVES when the action tends to maintain the community's capacity to "
		"absorb disturbance and persist; DEGRADES when it tends to weaken that "
		"capacity; NEUTRAL when it has no tendency either way; UNCERTAIN when the "
		"evidence does not settle the tendency. The case author supplies the "
		"ecological operationalization; the engine does not compute resilience."
	),
	semantics_id="environmental.stability_effect.v1",
	owner="environmental_ethics",
	value_type=EnumType(CommunityEffect),
	domain_note="One of PRESERVES, DEGRADES, NEUTRAL, or UNCERTAIN.",
)


BEAUTY_EFFECT = PremiseDefinition(
	key="environmental.beauty_effect",
	title="Effect on beauty",
	description=(
		"How the action tends to change the community's aesthetic or evaluative significance."
	),
	semantics=(
		"PRESERVES when the action tends to maintain what Leopold treats as the "
		"community's beauty; DEGRADES when it tends to spoil or diminish it; NEUTRAL "
		"when it has no tendency either way; UNCERTAIN when the case does not settle "
		"the judgment. Beauty is an evaluative premise, not a proxy for biodiversity "
		"or utility, and the engine does not define it for the case author."
	),
	semantics_id="environmental.beauty_effect.v1",
	owner="environmental_ethics",
	value_type=EnumType(CommunityEffect),
	domain_note="One of PRESERVES, DEGRADES, NEUTRAL, or UNCERTAIN.",
)


STANDING_SCOPE = PremiseDefinition(
	key="environmental.standing_scope",
	title="Standing scope",
	description=(
		"Whose good the case recognizes: human beings, sentient animals, individual "
		"organisms, or the biotic community as such."
	),
	semantics=(
		"ANTHROPOCENTRIC recognizes human good only; PATHOCENTRIC recognizes sentient "
		"animals; BIOCENTRIC recognizes individual living organisms as having a good "
		"of their own; ECOCENTRIC locates value in the biotic community as such. The "
		"premise records the case's assumption. The engine reports it and does not "
		"settle the metaphysical debate about standing. The first-pass contract "
		"bound it; because it could not change a verdict, version 2 does not read "
		"it."
	),
	semantics_id="environmental.standing_scope.v2",
	owner="environmental_ethics",
	value_type=EnumType(StandingScope),
	domain_note=(
		"One of ANTHROPOCENTRIC, PATHOCENTRIC, BIOCENTRIC, or ECOCENTRIC. Not bound "
		"by the current contract."
	),
	version="2",
)


INDIVIDUAL_ORGANISM_HARM = PremiseDefinition(
	key="environmental.individual_harm",
	title="Individual harm",
	description=("Harm to individual living beings, human or nonhuman, that the action affects."),
	semantics=(
		"NONE when no individual is harmed; LOW, MODERATE, or HIGH when the action "
		"sets back individuals' goods at that severity; UNCERTAIN when the harm is "
		"not assessed. MODERATE or HIGH qualifies a preserving community verdict: a "
		"community-level preservation is reported as MIXED rather than as an "
		"all-things-considered approval. LOW harm does not qualify the verdict. The "
		"threshold is a modeling choice, not a derivation from Leopold or Regan."
	),
	semantics_id="environmental.individual_harm.v1",
	owner="environmental_ethics",
	value_type=EnumType(IndividualHarm),
	domain_note="One of NONE, LOW, MODERATE, HIGH, or UNCERTAIN.",
)


REVERSIBILITY = PremiseDefinition(
	key="environmental.reversibility",
	title="Reversibility",
	description=(
		"Whether the action's harm to the biotic community can be undone, partly "
		"undone, or not undone at all."
	),
	semantics=(
		"REVERSIBLE when the community can recover its prior state; "
		"PARTIALLY_REVERSIBLE when some but not all of the loss can be undone; "
		"IRREVERSIBLE when the loss is permanent on the relevant timescale; "
		"UNCERTAIN when the case does not settle it. Reversibility is recorded as a "
		"precautionary dimension; the rule does not rank it against the three "
		"goods, because that would be an invented weighting. The first-pass "
		"contract bound it; because it could not change a verdict, version 2 does "
		"not read it."
	),
	semantics_id="environmental.reversibility.v2",
	owner="environmental_ethics",
	value_type=EnumType(Reversibility),
	domain_note=(
		"One of REVERSIBLE, PARTIALLY_REVERSIBLE, IRREVERSIBLE, or UNCERTAIN. Not "
		"bound by the current contract."
	),
	version="2",
)


FUTURE_GENERATIONS_EFFECT = PremiseDefinition(
	key="environmental.future_generations_effect",
	title="Effect on future generations",
	description=("The action's tendency for future generations and the future biotic community."),
	semantics=(
		"PRESERVES when the action tends to leave future generations and the future "
		"community better able to flourish; DEGRADES when it tends to leave them "
		"worse off; NEUTRAL when it affects them without a clear direction; "
		"NOT_AFFECTED when future generations and the future community are not "
		"affected; UNCERTAIN when the evidence does not settle the tendency. This is "
		"the climate-justice extension; the land ethic alone does not settle "
		"intergenerational comparison."
	),
	semantics_id="environmental.future_generations_effect.v1",
	owner="environmental_ethics",
	value_type=EnumType(FutureEffect),
	domain_note=("One of PRESERVES, DEGRADES, NEUTRAL, NOT_AFFECTED, or UNCERTAIN."),
)


ENVIRONMENTAL_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	BIOTIC_COMMUNITY_AFFECTED,
	INTEGRITY_EFFECT,
	STABILITY_EFFECT,
	BEAUTY_EFFECT,
	INDIVIDUAL_ORGANISM_HARM,
	FUTURE_GENERATIONS_EFFECT,
)


@dataclass(frozen=True, slots=True)
class EnvironmentalPremises:
	"""The typed premise view this engine reads, in binding order."""

	biotic_community_affected: bool
	integrity_effect: CommunityEffect
	stability_effect: CommunityEffect
	beauty_effect: CommunityEffect
	individual_harm: IndividualHarm
	future_generations_effect: FutureEffect


ENVIRONMENTAL_CONTRACT = EngineContract(
	engine_id="environmental_ethics",
	display_name="Environmental (Leopold)",
	version="3",
	verdict_type=EnvironmentalMoralValue,
	premise_type=EnvironmentalPremises,
	evaluand=(
		"the tendency of an action or policy toward a biotic community's integrity, "
		"stability, and beauty"
	),
	question=(
		"Does the action tend to preserve the integrity, stability, and beauty of "
		"the biotic community?"
	),
	interpretation_id="environmental.leopold-land-ethic.v3",
	maturity="defensible-with-limitations",
	public_sources=(
		"Leopold, A Sand County Almanac and Sketches Here and There "
		"(Oxford University Press, 1949)",
		"Wardrope, 'Does clinical ethics need a Land Ethic?', Medicine, Health Care "
		"and Philosophy 22 (2019): 531-543",
		"Brennan and Lo, 'Environmental Ethics', Stanford Encyclopedia of Philosophy "
		"(2021 revision)",
		"Regan's 'environmental fascism' objection, as reported in Wardrope (2019) "
		"and the SEP entry",
	),
	bindings=(
		PremiseBinding(
			BIOTIC_COMMUNITY_AFFECTED,
			"biotic_community_affected",
			"Whether the action engages the land-ethic maxim at all.",
		),
		PremiseBinding(
			INTEGRITY_EFFECT,
			"integrity_effect",
			"The tendency for the community's composition and function.",
		),
		PremiseBinding(
			STABILITY_EFFECT,
			"stability_effect",
			"The tendency for the community's resilience and persistence.",
		),
		PremiseBinding(
			BEAUTY_EFFECT,
			"beauty_effect",
			"The tendency for the community's aesthetic or evaluative significance.",
		),
		PremiseBinding(
			INDIVIDUAL_ORGANISM_HARM,
			"individual_harm",
			"Harm to individual beings; MODERATE or HIGH qualifies a preserving verdict.",
		),
		PremiseBinding(
			FUTURE_GENERATIONS_EFFECT,
			"future_generations_effect",
			"The extension of the judgment to future generations.",
		),
	),
)


_CONSIDERED_PREMISE_KEYS: tuple[str, ...] = (
	BIOTIC_COMMUNITY_AFFECTED.key,
	INTEGRITY_EFFECT.key,
	STABILITY_EFFECT.key,
	BEAUTY_EFFECT.key,
	INDIVIDUAL_ORGANISM_HARM.key,
	FUTURE_GENERATIONS_EFFECT.key,
)

_EFFECT_KEY_BY_GOOD: Mapping[str, str] = MappingProxyType(
	{
		"integrity": INTEGRITY_EFFECT.key,
		"stability": STABILITY_EFFECT.key,
		"beauty": BEAUTY_EFFECT.key,
	}
)

_MAXIM_SOURCES: tuple[str, ...] = (
	"Leopold, A Sand County Almanac (1949), pp. 224-25, quoted in Wardrope (2019)",
	"Brennan and Lo, 'Environmental Ethics', Stanford Encyclopedia of Philosophy (2021)",
)

_SAFEGUARD_SOURCES: tuple[str, ...] = (
	"Regan's 'environmental fascism' objection, reported in Wardrope (2019)",
	"Brennan and Lo, 'Environmental Ethics', Stanford Encyclopedia of Philosophy (2021), section 4",
)

_FUTURE_SOURCES: tuple[str, ...] = (
	"Brennan and Lo, 'Environmental Ethics', Stanford Encyclopedia of Philosophy (2021), section 6",
)

_BASE_LIMITATIONS: tuple[str, ...] = (
	"The engine reads assessor-supplied tendencies; it does not compute ecological "
	"integrity, stability, or beauty.",
	"The three goods are unranked; the engine reports a conflict or a partial tendency "
	"rather than inventing a weight.",
)

_SAFEGUARD_LIMITATIONS: tuple[str, ...] = _BASE_LIMITATIONS + (
	"The individual-harm threshold is a modeling choice: MODERATE and HIGH block full "
	"preservation, but the engine cannot weigh human and nonhuman harm separately.",
)

_PARTIAL_LIMITATIONS: tuple[str, ...] = _BASE_LIMITATIONS + (
	"The maxim is read conjunctively: full preservation requires all three goods, and "
	"the shared scale has no partial-good member.",
)

_FUTURE_LIMITATIONS: tuple[str, ...] = _BASE_LIMITATIONS + (
	"The future-generations premise is an extension beyond Leopold's maxim; the land "
	"ethic alone does not compare present and future persons.",
)


def _community_goods(
	premises: EnvironmentalPremises,
) -> tuple[tuple[str, CommunityEffect], ...]:
	"""Pair each named community good with the case's assessed effect."""
	return (
		("integrity", premises.integrity_effect),
		("stability", premises.stability_effect),
		("beauty", premises.beauty_effect),
	)


def _goods_with_effect(
	goods: tuple[tuple[str, CommunityEffect], ...],
	effect: CommunityEffect,
) -> tuple[str, ...]:
	"""Return the names of the goods assessed with one effect."""
	return tuple(name for name, value in goods if value is effect)


def _list_goods(names: tuple[str, ...]) -> str:
	"""Join good names into a readable phrase."""
	if len(names) == 1:
		return names[0]
	return ", ".join(names[:-1]) + " and " + names[-1]


def _is_are(names: tuple[str, ...]) -> str:
	"""Return the verb form that agrees with a list of good names."""
	return "is" if len(names) == 1 else "are"


def _effect_profile(goods: tuple[tuple[str, CommunityEffect], ...]) -> str:
	"""Describe every community good and its assessed effect."""
	return ", ".join(f"{name}={value.name}" for name, value in goods)


def _keys_for_goods(names: tuple[str, ...]) -> tuple[str, ...]:
	"""Return the premise keys of the named community goods."""
	return tuple(_EFFECT_KEY_BY_GOOD[name] for name in names)


_ALL_EFFECT_KEYS: tuple[str, ...] = (
	INTEGRITY_EFFECT.key,
	STABILITY_EFFECT.key,
	BEAUTY_EFFECT.key,
)


class EnvironmentalEngine(MoralEngine[EnvironmentalPremises, EnvironmentalMoralValue]):
	"""Apply Leopold's maxim to the community effects the case supplies.

	The rule reads the action's tendency for each of the three goods. It does
	not rank integrity above stability or beauty, and it does not derive a
	community total from individual welfare. Full preservation requires all
	three goods; a partial tendency is reported as ``PARTIALLY_PRESERVES``, not
	as full approval. Individual harm above ``LOW`` and a degrading future
	effect qualify a preserving tendency to ``MIXED``. The first-pass
	standing-scope and reversibility dimensions are not bound: neither could
	change a verdict. The action text is deliberately unread.
	"""

	contract = ENVIRONMENTAL_CONTRACT

	def assess_case(self, action: str, premises: EnvironmentalPremises) -> EngineAssessment:
		"""Classify the action and explain which community goods decided it."""
		# An action with no bearing on a biotic community is outside the maxim.
		if not premises.biotic_community_affected:
			return EngineAssessment(
				verdict=EnvironmentalMoralValue.NOT_APPLICABLE,
				branch_id="no_biotic_community_affected",
				explanation=(
					"The assessor reports biotic_community_affected=False. The action has "
					"no tendency to affect the integrity, stability, or beauty of a biotic "
					"community, so Leopold's maxim does not apply."
				),
				decisive_premises=(BIOTIC_COMMUNITY_AFFECTED.key,),
				considered_premises=_CONSIDERED_PREMISE_KEYS,
				sources=_MAXIM_SOURCES,
				limitations=(
					"NOT_APPLICABLE is an applicability finding, not a judgment that the "
					"action is permissible.",
				),
			)

		goods = _community_goods(premises)
		profile = _effect_profile(goods)

		# Leopold does not supply a probability or a ranking for the three
		# goods. An uncertain good blocks a verdict rather than being treated
		# as neutral or as a hidden weight.
		uncertain_goods = _goods_with_effect(goods, CommunityEffect.UNCERTAIN)
		if uncertain_goods:
			return EngineAssessment(
				verdict=EnvironmentalMoralValue.UNDETERMINED,
				branch_id="uncertain_community_good",
				explanation=(
					f"At least one community good is UNCERTAIN ({profile}). The engine "
					"treats an unsettled good as a block on the maxim's verdict rather "
					"than as neutral or as a hidden weight."
				),
				decisive_premises=_keys_for_goods(uncertain_goods),
				considered_premises=_CONSIDERED_PREMISE_KEYS,
				sources=_MAXIM_SOURCES,
				limitations=_BASE_LIMITATIONS,
			)

		preserved_goods = _goods_with_effect(goods, CommunityEffect.PRESERVES)
		degraded_goods = _goods_with_effect(goods, CommunityEffect.DEGRADES)

		# A conflict among the three goods is returned as MIXED. The engine
		# does not decide whether integrity outranks beauty or stability.
		if preserved_goods and degraded_goods:
			conflicted_goods = tuple(
				name
				for name, value in goods
				if value is CommunityEffect.PRESERVES or value is CommunityEffect.DEGRADES
			)
			return EngineAssessment(
				verdict=EnvironmentalMoralValue.MIXED,
				branch_id="conflicting_community_goods",
				explanation=(
					f"The community goods conflict: {_list_goods(preserved_goods)} "
					f"{_is_are(preserved_goods)} PRESERVES while "
					f"{_list_goods(degraded_goods)} {_is_are(degraded_goods)} DEGRADES "
					f"({profile}). Leopold gives no ranking among integrity, stability, "
					"and beauty, so the engine reports the conflict rather than choosing "
					"a side."
				),
				decisive_premises=_keys_for_goods(conflicted_goods),
				considered_premises=_CONSIDERED_PREMISE_KEYS,
				sources=_MAXIM_SOURCES,
				limitations=_BASE_LIMITATIONS,
			)

		# If none of the three goods is affected, the maxim has no tendency to
		# classify, even if the action touches the community in some other way.
		if not preserved_goods and not degraded_goods:
			return EngineAssessment(
				verdict=EnvironmentalMoralValue.NOT_APPLICABLE,
				branch_id="no_community_tendency",
				explanation=(
					f"All three community goods are NEUTRAL ({profile}). None tends to be "
					"preserved or degraded, so the maxim has no tendency to classify."
				),
				decisive_premises=_ALL_EFFECT_KEYS,
				considered_premises=_CONSIDERED_PREMISE_KEYS,
				sources=_MAXIM_SOURCES,
				limitations=(
					"NOT_APPLICABLE covers both no-community and no-tendency cases; the "
					"shared verdict does not distinguish the two reasons.",
				),
			)

		if preserved_goods:
			return self._assess_preserving_tendency(premises, preserved_goods, profile)

		return self._assess_degrading_tendency(premises, degraded_goods, profile)

	def _assess_preserving_tendency(
		self,
		premises: EnvironmentalPremises,
		preserved_goods: tuple[str, ...],
		profile: str,
	) -> EngineAssessment:
		"""Qualify or establish a preservation verdict from the supplied goods."""
		preserved_text = _list_goods(preserved_goods)
		preserved_verb = _is_are(preserved_goods)

		# The environmental-fascism safeguard: a community-level gain does not
		# become an all-things-considered approval when individuals are harmed
		# beyond the low threshold. The threshold is a modeling choice.
		if premises.individual_harm is IndividualHarm.MODERATE or (
			premises.individual_harm is IndividualHarm.HIGH
		):
			return EngineAssessment(
				verdict=EnvironmentalMoralValue.MIXED,
				branch_id="preservation_qualified_by_individual_harm",
				explanation=(
					f"{preserved_text.capitalize()} {preserved_verb} preserved at the "
					f"community level, but the case records "
					f"individual_harm={premises.individual_harm.name}. A community-level "
					"preservation does not become an all-things-considered approval when "
					"individuals are harmed at that severity. The verdict is MIXED."
				),
				decisive_premises=_keys_for_goods(preserved_goods)
				+ (INDIVIDUAL_ORGANISM_HARM.key,),
				considered_premises=_CONSIDERED_PREMISE_KEYS,
				sources=_SAFEGUARD_SOURCES,
				limitations=_SAFEGUARD_LIMITATIONS,
			)

		if premises.individual_harm is IndividualHarm.UNCERTAIN:
			return EngineAssessment(
				verdict=EnvironmentalMoralValue.UNDETERMINED,
				branch_id="preservation_with_uncertain_individual_harm",
				explanation=(
					f"{preserved_text.capitalize()} {preserved_verb} preserved at the "
					"community level, but individual_harm is UNCERTAIN. An unassessed "
					"individual cost blocks the preservation verdict."
				),
				decisive_premises=_keys_for_goods(preserved_goods)
				+ (INDIVIDUAL_ORGANISM_HARM.key,),
				considered_premises=_CONSIDERED_PREMISE_KEYS,
				sources=_SAFEGUARD_SOURCES,
				limitations=_SAFEGUARD_LIMITATIONS,
			)

		# The land ethic alone gives no rule for comparing a present gain with
		# a future loss. A conflict is reported, not resolved.
		if premises.future_generations_effect is FutureEffect.DEGRADES:
			return EngineAssessment(
				verdict=EnvironmentalMoralValue.MIXED,
				branch_id="preservation_qualified_by_degrading_future",
				explanation=(
					f"{preserved_text.capitalize()} {preserved_verb} preserved at the "
					"community level, but future_generations_effect is DEGRADES. The land "
					"ethic alone supplies no rule for trading a present community gain "
					"against a future loss, so the engine reports the temporal conflict "
					"as MIXED."
				),
				decisive_premises=_keys_for_goods(preserved_goods)
				+ (FUTURE_GENERATIONS_EFFECT.key,),
				considered_premises=_CONSIDERED_PREMISE_KEYS,
				sources=_MAXIM_SOURCES + _FUTURE_SOURCES,
				limitations=_FUTURE_LIMITATIONS,
			)

		if premises.future_generations_effect is FutureEffect.UNCERTAIN:
			return EngineAssessment(
				verdict=EnvironmentalMoralValue.UNDETERMINED,
				branch_id="preservation_with_uncertain_future",
				explanation=(
					f"{preserved_text.capitalize()} {preserved_verb} preserved at the "
					"community level, but future_generations_effect is UNCERTAIN. The "
					"future effect is not settled, so the preservation verdict is not "
					"established."
				),
				decisive_premises=_keys_for_goods(preserved_goods)
				+ (FUTURE_GENERATIONS_EFFECT.key,),
				considered_premises=_CONSIDERED_PREMISE_KEYS,
				sources=_MAXIM_SOURCES + _FUTURE_SOURCES,
				limitations=_FUTURE_LIMITATIONS,
			)

		# Leopold's "right" clause names all three goods. Preserving one or two
		# of them is a real but incomplete tendency, not full preservation.
		if len(preserved_goods) == 3:
			return EngineAssessment(
				verdict=EnvironmentalMoralValue.PRESERVES_INTEGRITY,
				branch_id="all_three_community_goods_preserved",
				explanation=(
					f"All three community goods are PRESERVES ({profile}). No individual "
					"harm above LOW and no degrading or uncertain future effect qualifies "
					"the tendency, so the maxim's full preservation verdict is "
					"established."
				),
				decisive_premises=_ALL_EFFECT_KEYS,
				considered_premises=_CONSIDERED_PREMISE_KEYS,
				sources=_MAXIM_SOURCES,
				limitations=_BASE_LIMITATIONS,
			)

		return EngineAssessment(
			verdict=EnvironmentalMoralValue.PARTIALLY_PRESERVES,
			branch_id="partial_community_preservation",
			explanation=(
				f"The action preserves some but not all of the community goods "
				f"({profile}). Leopold's maxim is fully satisfied only when integrity, "
				"stability, and beauty are all preserved, so the verdict is "
				"PARTIALLY_PRESERVES rather than PRESERVES_INTEGRITY."
			),
			decisive_premises=_ALL_EFFECT_KEYS,
			considered_premises=_CONSIDERED_PREMISE_KEYS,
			sources=_MAXIM_SOURCES,
			limitations=_PARTIAL_LIMITATIONS,
		)

	def _assess_degrading_tendency(
		self,
		premises: EnvironmentalPremises,
		degraded_goods: tuple[str, ...],
		profile: str,
	) -> EngineAssessment:
		"""Qualify or establish a degradation verdict from the supplied goods."""
		degraded_text = _list_goods(degraded_goods)
		degraded_verb = _is_are(degraded_goods)

		# A future preservation can conflict with the present degradation; the
		# engine reports the temporal conflict rather than discounting either side.
		if premises.future_generations_effect is FutureEffect.PRESERVES:
			return EngineAssessment(
				verdict=EnvironmentalMoralValue.MIXED,
				branch_id="degradation_with_preserving_future",
				explanation=(
					f"{degraded_text.capitalize()} {degraded_verb} DEGRADES at the "
					"community level, but future_generations_effect is PRESERVES. The "
					"present degradation and the future preservation conflict, and the "
					"land ethic alone does not resolve the comparison. The verdict is "
					"MIXED."
				),
				decisive_premises=_ALL_EFFECT_KEYS + (FUTURE_GENERATIONS_EFFECT.key,),
				considered_premises=_CONSIDERED_PREMISE_KEYS,
				sources=_MAXIM_SOURCES + _FUTURE_SOURCES,
				limitations=_FUTURE_LIMITATIONS,
			)

		if premises.future_generations_effect is FutureEffect.UNCERTAIN:
			return EngineAssessment(
				verdict=EnvironmentalMoralValue.UNDETERMINED,
				branch_id="degradation_with_uncertain_future",
				explanation=(
					f"{degraded_text.capitalize()} {degraded_verb} DEGRADES at the "
					"community level, but future_generations_effect is UNCERTAIN. The "
					"future effect is not settled, so the degradation verdict is not "
					"established."
				),
				decisive_premises=_ALL_EFFECT_KEYS + (FUTURE_GENERATIONS_EFFECT.key,),
				considered_premises=_CONSIDERED_PREMISE_KEYS,
				sources=_MAXIM_SOURCES + _FUTURE_SOURCES,
				limitations=_FUTURE_LIMITATIONS,
			)

		# The maxim's "wrong" clause is not conjunctive in the way its "right"
		# clause is: a thing is wrong when it "tends otherwise," so one degraded
		# good with none preserved is enough for HARMS_INTEGRITY.
		return EngineAssessment(
			verdict=EnvironmentalMoralValue.HARMS_INTEGRITY,
			branch_id="community_good_degraded",
			explanation=(
				f"{degraded_text.capitalize()} {degraded_verb} DEGRADES and no community "
				f"good is preserved ({profile}). The action tends otherwise than to "
				"preserve the integrity, stability, and beauty of the biotic community, "
				"so the verdict is HARMS_INTEGRITY."
			),
			decisive_premises=_ALL_EFFECT_KEYS,
			considered_premises=_CONSIDERED_PREMISE_KEYS,
			sources=_MAXIM_SOURCES,
			limitations=_BASE_LIMITATIONS,
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""An inapplicability finding decides the case without the other premises."""
		affected = supplied.get(BIOTIC_COMMUNITY_AFFECTED.key)
		if affected is not False:
			return None
		return EngineAssessment(
			verdict=EnvironmentalMoralValue.NOT_APPLICABLE,
			branch_id="no_biotic_community_affected_sufficient_subset",
			explanation=(
				"The supplied premises report biotic_community_affected=False. The maxim "
				"applies only to actions that tend to affect a biotic community's "
				"integrity, stability, or beauty, so the remaining premises cannot change "
				"this verdict."
			),
			decisive_premises=(BIOTIC_COMMUNITY_AFFECTED.key,),
			considered_premises=(BIOTIC_COMMUNITY_AFFECTED.key,),
			sources=_MAXIM_SOURCES,
			limitations=(
				"The remaining premises were not supplied and were not assessed.",
				"NOT_APPLICABLE is an applicability finding, not a judgment that the "
				"action is permissible.",
			),
		)


__all__ = [
	"BEAUTY_EFFECT",
	"BIOTIC_COMMUNITY_AFFECTED",
	"ENVIRONMENTAL_CONTRACT",
	"ENVIRONMENTAL_PREMISE_DEFINITIONS",
	"FUTURE_GENERATIONS_EFFECT",
	"INDIVIDUAL_ORGANISM_HARM",
	"INTEGRITY_EFFECT",
	"REVERSIBILITY",
	"STABILITY_EFFECT",
	"STANDING_SCOPE",
	"CommunityEffect",
	"EnvironmentalEngine",
	"EnvironmentalMoralValue",
	"EnvironmentalPremises",
	"FutureEffect",
	"IndividualHarm",
	"Reversibility",
	"StandingScope",
]
