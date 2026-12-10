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
neither could change a verdict, so version 2 does not bind either.
``StandingScope`` and ``Reversibility`` remain public vocabulary for the case's
assumptions. The verdict remains the community-level tendency the maxim asks
about.

The three goods are not ranked. The engine records each as preserved, degraded,
neutral, or uncertain, and returns ``MIXED`` when they conflict rather than
inventing a weight Leopold never supplied. A preserving tendency is qualified
by high individual harm (the "environmental fascism" objection raised by Regan
against Callicott's early holism) and by a future effect that degrades the
community.

The engine cannot aggregate individual contributions into a cumulative effect.
A case about dispersed emissions or many small actions must supply the
community tendency itself; the engine does not infer it from a single act.
That is the collective-action limit stated on the public research page.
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
	HARMS_INTEGRITY = auto()
	MIXED = auto()
	NOT_APPLICABLE = auto()
	UNDETERMINED = auto()

	def to_core(self) -> MoralValue:
		"""Project the land-ethic verdict onto the shared comparison scale.

		The projection is coarse on purpose. ``MIXED`` is not indifference: it
		records a real conflict among the goods or a qualification of an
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
				"Tends to preserve at least one of the community's integrity, "
				"stability, and beauty while degrading none, with no unqualified "
				"individual or future cost"
			)
		if self is EnvironmentalMoralValue.HARMS_INTEGRITY:
			return (
				"Tends to degrade at least one of the community's integrity, "
				"stability, and beauty while preserving none"
			)
		if self is EnvironmentalMoralValue.MIXED:
			return (
				"The community goods conflict, or a preserving tendency is qualified "
				"by high individual harm or a degrading future effect"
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
		"not assessed. HIGH triggers the engine's environmental-fascism safeguard: "
		"a community-level preservation verdict is returned as MIXED rather than as "
		"an all-things-considered approval."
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
	version="2",
	verdict_type=EnvironmentalMoralValue,
	premise_type=EnvironmentalPremises,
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
			"Harm to individual beings; HIGH qualifies a preserving verdict.",
		),
		PremiseBinding(
			FUTURE_GENERATIONS_EFFECT,
			"future_generations_effect",
			"The extension of the judgment to future generations.",
		),
	),
)


class EnvironmentalEngine(MoralEngine[EnvironmentalPremises, EnvironmentalMoralValue]):
	"""Apply Leopold's maxim to the community effects the case supplies.

	The rule reads the action's tendency for each of the three goods. It does
	not rank integrity above stability or beauty, and it does not derive a
	community total from individual welfare. The first-pass standing-scope and
	reversibility dimensions are not bound: neither could change a verdict. The
	action text is deliberately unread.
	"""

	contract = ENVIRONMENTAL_CONTRACT

	def evaluate_case(
		self,
		action: str,
		premises: EnvironmentalPremises,
	) -> EnvironmentalMoralValue:
		"""Return the verdict the implemented land-ethic rule derives."""
		# An action with no bearing on a biotic community is outside the maxim.
		if not premises.biotic_community_affected:
			return EnvironmentalMoralValue.NOT_APPLICABLE

		community_effects = (
			premises.integrity_effect,
			premises.stability_effect,
			premises.beauty_effect,
		)

		# Leopold does not supply a probability or a ranking for the three
		# goods. An uncertain good blocks a verdict rather than being treated
		# as neutral or as a hidden weight.
		if any(effect is CommunityEffect.UNCERTAIN for effect in community_effects):
			return EnvironmentalMoralValue.UNDETERMINED

		preserves_any = any(effect is CommunityEffect.PRESERVES for effect in community_effects)
		degrades_any = any(effect is CommunityEffect.DEGRADES for effect in community_effects)

		# A conflict among the three goods is returned as MIXED. The engine
		# does not decide whether integrity outranks beauty or stability.
		if preserves_any and degrades_any:
			return EnvironmentalMoralValue.MIXED

		# If none of the three goods is affected, the maxim has no tendency to
		# classify, even if the action touches the community in some other way.
		if not preserves_any and not degrades_any:
			return EnvironmentalMoralValue.NOT_APPLICABLE

		if preserves_any:
			# The environmental-fascism safeguard: a community-level gain does
			# not become an all-things-considered approval when individual harm
			# is high. An unassessed individual cost also blocks the verdict.
			if premises.individual_harm is IndividualHarm.HIGH:
				return EnvironmentalMoralValue.MIXED
			if premises.individual_harm is IndividualHarm.UNCERTAIN:
				return EnvironmentalMoralValue.UNDETERMINED

			# The land ethic alone gives no rule for comparing a present gain
			# with a future loss. A conflict is reported, not resolved.
			if premises.future_generations_effect is FutureEffect.DEGRADES:
				return EnvironmentalMoralValue.MIXED
			if premises.future_generations_effect is FutureEffect.UNCERTAIN:
				return EnvironmentalMoralValue.UNDETERMINED

			return EnvironmentalMoralValue.PRESERVES_INTEGRITY

		# The action degrades at least one good and preserves none. A future
		# preservation can conflict with the present degradation; the engine
		# reports the temporal conflict rather than discounting either side.
		if premises.future_generations_effect is FutureEffect.PRESERVES:
			return EnvironmentalMoralValue.MIXED
		if premises.future_generations_effect is FutureEffect.UNCERTAIN:
			return EnvironmentalMoralValue.UNDETERMINED

		return EnvironmentalMoralValue.HARMS_INTEGRITY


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
