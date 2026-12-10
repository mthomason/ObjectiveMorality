#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The Ubuntu engine: a relational reading of harmonious relationships.

Ubuntu is a Nguni word for humanness and for the maxim "a person is a person
through other persons." This module does not implement "the African view."
It implements one declared rational reconstruction: Thaddeus Metz's account
of right action as promoting shared identity among people grounded on
good-will, together with his proposed deontological restriction against
using division or ill-will to produce harmony.

The engine keeps four observations apart:

* the action's effect on shared identity (a "we" with common ends);
* its effect on good-will (acting for others' sake);
* whether it recognizes every affected person as a person whose good counts;
* its effect on members' basic flourishing within the community.

Harmony is not obedience, unanimity, or a warm feeling. An action that
strengthens an in-group by denying outsiders' standing is not harmonious on
this reading, because recognition is a side constraint. An action that
strengthens bonds while materially harming members is costly harmony, not
full harmony, and an action that harms members without strengthening a bond
is reported as harming their flourishing, not as relationally idle.

This is one reading among rivals documented in
``docs/research/traditions/ubuntu.md``: Gyekye's moderate communitarianism,
Menkiti's communal personhood, Wiredu's harmonization of interests, Mbiti's
relational account of wrongness, and the six readings Metz distinguishes.
The engine does not model ancestors, ritual, communal ontology, or the full
diversity of African ethics.

The asymmetric comparison projection is explicitly sourced. Metz argues that
good-will without shared identity is morally more valuable than shared
identity without good-will, while the fullest harmony includes both (Metz,
"Toward an African Moral Theory", rev. 2017, pp. 114-115). The engine encodes
that comparative ranking as GOOD for good-will alone and NEUTRAL for identity
alone. It is a coarse use of the shared scale, not a lexical rule: the
tradition-specific verdict keeps the two partial harmonies distinct, and the
assessment limitation says so.
"""

from dataclasses import dataclass
from enum import auto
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


class RelationshipEffect(MoralEnumBase):
	"""How an action changes one component of a communal relationship."""

	STRENGTHENS = auto()
	PRESERVES = auto()
	WEAKENS = auto()


class FlourishingEffect(MoralEnumBase):
	"""How an action changes affected members' basic flourishing."""

	SUPPORTS = auto()
	PRESERVES = auto()
	HARMS = auto()


class UbuntuMoralValue(PhilosophicalMoralValue):
	"""What this relational reading of ubuntu can conclude about an action."""

	HARMONIOUS = auto()
	GOODWILL_WITHOUT_IDENTITY = auto()
	IDENTITY_WITHOUT_GOODWILL = auto()
	COSTLY_HARMONY = auto()
	HARMS_FLOURISHING = auto()
	DISCORDANT = auto()
	VIOLATES_RECOGNITION = auto()
	RELATIONALLY_IDLE = auto()

	def to_core(self) -> MoralValue:
		"""Project the ubuntu verdict onto the shared comparison scale.

		The asymmetry between ``GOODWILL_WITHOUT_IDENTITY`` and
		``IDENTITY_WITHOUT_GOODWILL`` is Metz's comparative ranking: good-will
		without shared identity is morally more valuable than the converse
		(Metz 2017, pp. 114-115). GOOD and NEUTRAL are coarse encodings of that
		ranking, not a claim that shared identity alone is morally worthless.
		"""
		if self is UbuntuMoralValue.HARMONIOUS:
			return MoralValue.GOOD
		if self is UbuntuMoralValue.GOODWILL_WITHOUT_IDENTITY:
			return MoralValue.GOOD
		if self is UbuntuMoralValue.IDENTITY_WITHOUT_GOODWILL:
			return MoralValue.NEUTRAL
		if self is UbuntuMoralValue.COSTLY_HARMONY:
			return MoralValue.BAD
		if self is UbuntuMoralValue.HARMS_FLOURISHING:
			return MoralValue.BAD
		if self is UbuntuMoralValue.DISCORDANT:
			return MoralValue.BAD
		if self is UbuntuMoralValue.VIOLATES_RECOGNITION:
			return MoralValue.BAD
		return MoralValue.NEUTRAL

	def moral_quality(self) -> str:
		if self is UbuntuMoralValue.HARMONIOUS:
			return (
				"Promotes shared identity grounded on good-will, without denying anyone's "
				"standing or harming members' flourishing"
			)
		if self is UbuntuMoralValue.GOODWILL_WITHOUT_IDENTITY:
			return (
				"Strengthens good-will without weakening shared identity; Metz treats "
				"solidarity as morally valuable on its own"
			)
		if self is UbuntuMoralValue.IDENTITY_WITHOUT_GOODWILL:
			return (
				"Strengthens a common identity without strengthening good-will; a 'we' "
				"that does not yet act for others' sake"
			)
		if self is UbuntuMoralValue.COSTLY_HARMONY:
			return (
				"Strengthens communal ties while setting back members' basic flourishing; "
				"not a full harmonious relationship"
			)
		if self is UbuntuMoralValue.HARMS_FLOURISHING:
			return (
				"Sets back members' basic flourishing; no strengthened communal bond "
				"offsets the material harm"
			)
		if self is UbuntuMoralValue.DISCORDANT:
			return "Weakens shared identity or good-will, encouraging division or ill-will"
		if self is UbuntuMoralValue.VIOLATES_RECOGNITION:
			return (
				"Denies someone's standing as a person; a stronger in-group bond cannot "
				"make that right"
			)
		return "Leaves shared identity and good-will unchanged; neither promotes nor damages"


SHARED_IDENTITY_EFFECT = PremiseDefinition(
	key="ubuntu.shared_identity_effect",
	title="Effect on shared identity",
	description=(
		"How the action changes a common sense of self, common ends, and coordinated "
		"joint activity."
	),
	semantics=(
		"STRENGTHENS when people come to think of themselves more as a 'we' with "
		"common ends and coordinated activity; PRESERVES when that sense is "
		"unchanged; WEAKENS when people define themselves in opposition or pursue "
		"conflicting ends."
	),
	semantics_id="ubuntu.shared_identity_effect.v1",
	owner="ubuntu",
	value_type=EnumType(RelationshipEffect),
	domain_note="One of STRENGTHENS, PRESERVES, or WEAKENS.",
)


GOODWILL_EFFECT = PremiseDefinition(
	key="ubuntu.goodwill_effect",
	title="Effect on good-will",
	description=(
		"How the action changes a caring and supportive relationship: wishing others "
		"well and acting for their sake."
	),
	semantics=(
		"STRENGTHENS when the action more firmly wishes others well, aims at their "
		"good, and acts for their sake; PRESERVES when that good-will is unchanged; "
		"WEAKENS when the action expresses or encourages ill-will, indifference, or "
		"the use of others merely as means."
	),
	semantics_id="ubuntu.goodwill_effect.v1",
	owner="ubuntu",
	value_type=EnumType(RelationshipEffect),
	domain_note="One of STRENGTHENS, PRESERVES, or WEAKENS.",
)


PERSONS_RECOGNIZED = PremiseDefinition(
	key="ubuntu.persons_recognized",
	title="Persons are recognized",
	description="Whether every affected person is treated as a person whose good counts.",
	semantics=(
		"True when the action treats every affected person as a full person with "
		"standing in the moral community. False when it treats anyone as a mere "
		"means, a non-person, or morally outside the community. This premise carries "
		"the deontological restriction; it is an input, not the verdict."
	),
	semantics_id="ubuntu.persons_recognized.v1",
	owner="ubuntu",
	value_type=BooleanType(),
	domain_note="True or false.",
)


FLOURISHING_EFFECT = PremiseDefinition(
	key="ubuntu.flourishing_effect",
	title="Effect on flourishing within community",
	description="How the action changes affected members' basic flourishing.",
	semantics=(
		"SUPPORTS when the action materially improves members' basic flourishing; "
		"PRESERVES when it leaves that flourishing unchanged; HARMS when it sets "
		"basic flourishing back. This is a material check on a claimed communal "
		"good, not the ground of rightness."
	),
	semantics_id="ubuntu.flourishing_effect.v1",
	owner="ubuntu",
	value_type=EnumType(FlourishingEffect),
	domain_note="One of SUPPORTS, PRESERVES, or HARMS.",
)


@dataclass(frozen=True, slots=True)
class UbuntuPremises:
	"""The four observations this engine reads, in binding order."""

	shared_identity_effect: RelationshipEffect
	goodwill_effect: RelationshipEffect
	persons_recognized: bool
	flourishing_effect: FlourishingEffect


UBUNTU_CONTRACT = EngineContract(
	engine_id="ubuntu",
	display_name="Ubuntu",
	version="1",
	verdict_type=UbuntuMoralValue,
	premise_type=UbuntuPremises,
	evaluand="an action within a communal relationship",
	question=(
		"Does the action promote shared identity grounded on good-will, without "
		"denying anyone's standing as a person or harming members' flourishing?"
	),
	interpretation_id="ubuntu.metz-relational-harmony.v1",
	maturity="defensible-with-limitations",
	public_sources=(
		"Thaddeus Metz, 'Toward an African Moral Theory (Revised Edition)', in "
		"Themes, Issues and Problems in African Philosophy, ed. Isaac E. Ukpokolo "
		"(Palgrave Macmillan, 2017), pp. 97-125",
		"Thaddeus Metz, 'Just the Beginning for Ubuntu: Reply to Matolino and "
		"Kwindingwi', South African Journal of Philosophy 33(1) (2014): 65-72",
		"Kwame Gyekye, 'African Ethics', Stanford Encyclopedia of Philosophy (2010)",
		"Ramathate Dolamo, 'Botho/Ubuntu: The Heart of African Ethics', Scriptura 112 (2013): 1-10",
		"Andrew West, 'Ubuntu and Business Ethics: Problems, Perspectives and "
		"Prospects', Journal of Business Ethics 121(1) (2014): 47-61",
	),
	bindings=(
		PremiseBinding(
			SHARED_IDENTITY_EFFECT,
			"shared_identity_effect",
			"The shared-identity component of Metz's harmony.",
		),
		PremiseBinding(
			GOODWILL_EFFECT,
			"goodwill_effect",
			"The good-will, or solidarity, component of Metz's harmony.",
		),
		PremiseBinding(
			PERSONS_RECOGNIZED,
			"persons_recognized",
			"The side constraint against denying anyone's standing as a person.",
		),
		PremiseBinding(
			FLOURISHING_EFFECT,
			"flourishing_effect",
			"The material check on a claimed communal good.",
		),
	),
)


_CONSIDERED_PREMISES: tuple[str, ...] = (
	SHARED_IDENTITY_EFFECT.key,
	GOODWILL_EFFECT.key,
	PERSONS_RECOGNIZED.key,
	FLOURISHING_EFFECT.key,
)

_METZ_PRINCIPLE_SOURCE = (
	"Metz, 'Toward an African Moral Theory (Revised Edition)', 2017, pp. 112-116"
)
_METZ_RANKING_SOURCE = "Metz, 'Toward an African Moral Theory (Revised Edition)', 2017, pp. 114-115"


class UbuntuEngine(MoralEngine[UbuntuPremises, UbuntuMoralValue]):
	"""Evaluate an action through Metz's relational reading of ubuntu."""

	contract = UBUNTU_CONTRACT

	def assess_case(self, action: str, premises: UbuntuPremises) -> EngineAssessment:
		"""Apply Metz's relational reading and explain the branch taken."""
		# 1. Recognition is a side constraint. Using people as mere means, or
		# placing them outside the moral community, is not made right by
		# stronger bonds among those who remain inside.
		if not premises.persons_recognized:
			return EngineAssessment(
				verdict=UbuntuMoralValue.VIOLATES_RECOGNITION,
				branch_id="recognition_violated",
				explanation=(
					"The action denies at least one affected person's standing as a "
					"person whose good counts. Recognition is a side constraint, so a "
					"stronger bond among those who remain inside the community cannot "
					"make the action harmonious."
				),
				decisive_premises=(PERSONS_RECOGNIZED.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=(_METZ_PRINCIPLE_SOURCE,),
				limitations=(
					"Recognition is one supplied boolean; Metz's restriction is stated "
					"briefly and left for further development.",
				),
			)

		# 2. Division and ill-will are the opposites of harmony. A weakening on
		# either component defeats the claim that the action is harmonious.
		if (
			premises.shared_identity_effect is RelationshipEffect.WEAKENS
			or premises.goodwill_effect is RelationshipEffect.WEAKENS
		):
			return EngineAssessment(
				verdict=UbuntuMoralValue.DISCORDANT,
				branch_id="relationship_component_weakens",
				explanation=(
					"The action weakens shared identity or good-will. Metz's principle "
					"names division and ill-will as the opposites of harmony, so a "
					"weakening on either component defeats the claim that the action is "
					"harmonious."
				),
				decisive_premises=(SHARED_IDENTITY_EFFECT.key, GOODWILL_EFFECT.key),
				considered_premises=_CONSIDERED_PREMISES,
				sources=(_METZ_PRINCIPLE_SOURCE,),
				limitations=(
					"One weakened component is decisive; the engine does not weigh how "
					"much the relationship changed.",
				),
			)

		relation_strengthened = (
			premises.shared_identity_effect is RelationshipEffect.STRENGTHENS
			or premises.goodwill_effect is RelationshipEffect.STRENGTHENS
		)

		# 3. Bond-strengthening that sets back members' basic flourishing is
		# costly harmony, not the good that Metz's good-will component names.
		# The flourishing check is total: harm with no strengthened bond is
		# material harm, not relational idleness, so it is reported too. A bond
		# that weakens was already reported as discordant above.
		if premises.flourishing_effect is FlourishingEffect.HARMS:
			if relation_strengthened:
				return EngineAssessment(
					verdict=UbuntuMoralValue.COSTLY_HARMONY,
					branch_id="strengthened_bond_with_harm",
					explanation=(
						"The action strengthens a communal bond while setting back "
						"members' basic flourishing. A bond that costs the members' "
						"material good is costly harmony, not the good Metz's principle "
						"names."
					),
					decisive_premises=(FLOURISHING_EFFECT.key,),
					considered_premises=_CONSIDERED_PREMISES,
					sources=(_METZ_PRINCIPLE_SOURCE,),
					limitations=(
						"The flourishing premise has no severity, duration, "
						"distribution, or baseline.",
					),
				)
			return EngineAssessment(
				verdict=UbuntuMoralValue.HARMS_FLOURISHING,
				branch_id="material_harm_without_strengthened_bond",
				explanation=(
					"The action sets back members' basic flourishing and strengthens no "
					"communal bond that could offset it. The material harm is reported "
					"rather than treated as relational idleness."
				),
				decisive_premises=(FLOURISHING_EFFECT.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=(_METZ_PRINCIPLE_SOURCE,),
				limitations=(
					"Reporting material harm is a deliberate check on a claimed "
					"communal good, not a welfarist ground of rightness.",
				),
			)

		# 4. The fullest harmony combines shared identity with good-will.
		if (
			premises.shared_identity_effect is RelationshipEffect.STRENGTHENS
			and premises.goodwill_effect is RelationshipEffect.STRENGTHENS
		):
			return EngineAssessment(
				verdict=UbuntuMoralValue.HARMONIOUS,
				branch_id="identity_and_goodwill_strengthen",
				explanation=(
					"The action strengthens both shared identity and good-will, harms no "
					"members' basic flourishing, and denies no one's standing. This is "
					"the fullest harmony Metz's principle names."
				),
				decisive_premises=(SHARED_IDENTITY_EFFECT.key, GOODWILL_EFFECT.key),
				considered_premises=_CONSIDERED_PREMISES,
				sources=(_METZ_PRINCIPLE_SOURCE,),
				limitations=(
					"A strengthened shared identity can still belong to an oppressive "
					"in-group; recognition is the only safeguard in the rule.",
				),
			)

		# 5. Metz ranks good-will above shared identity when only one component
		# is strengthened: acting for others' sake is weightier than a "we"
		# that does not care. The comparison projection encodes that ranking
		# coarsely and says so in the limitation.
		if premises.goodwill_effect is RelationshipEffect.STRENGTHENS:
			return EngineAssessment(
				verdict=UbuntuMoralValue.GOODWILL_WITHOUT_IDENTITY,
				branch_id="goodwill_strengthens_without_identity",
				explanation=(
					"The action strengthens good-will without strengthening shared "
					"identity. Metz holds that good-will without identity is morally "
					"more valuable than identity without good-will, so the act is "
					"reported as a partial harmony with positive value."
				),
				decisive_premises=(GOODWILL_EFFECT.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=(_METZ_RANKING_SOURCE,),
				limitations=(
					"Metz's ranking is comparative, not a lexical rule; the shared "
					"GOOD projection is a coarse encoding of it.",
				),
			)
		if premises.shared_identity_effect is RelationshipEffect.STRENGTHENS:
			return EngineAssessment(
				verdict=UbuntuMoralValue.IDENTITY_WITHOUT_GOODWILL,
				branch_id="identity_strengthens_without_goodwill",
				explanation=(
					"The action strengthens a common identity without strengthening "
					"good-will. Metz ranks this partial harmony below good-will without "
					"identity, so the shared projection is NEUTRAL; the verdict still "
					"records that a 'we' was strengthened."
				),
				decisive_premises=(SHARED_IDENTITY_EFFECT.key,),
				considered_premises=_CONSIDERED_PREMISES,
				sources=(_METZ_RANKING_SOURCE,),
				limitations=(
					"Metz ranks good-will above shared identity; the NEUTRAL projection "
					"is a coarse encoding and does not deny that identity alone can be "
					"pro tanto valuable.",
				),
			)

		# 6. Nothing is strengthened or weakened; the action is relationally idle.
		return EngineAssessment(
			verdict=UbuntuMoralValue.RELATIONALLY_IDLE,
			branch_id="no_relational_change",
			explanation=(
				"Neither shared identity nor good-will is strengthened or weakened, "
				"and no members' flourishing is harmed. The action is relationally "
				"idle on the supplied observations."
			),
			decisive_premises=(SHARED_IDENTITY_EFFECT.key, GOODWILL_EFFECT.key),
			considered_premises=_CONSIDERED_PREMISES,
			sources=(_METZ_RANKING_SOURCE,),
			limitations=(
				"Metz's principle is scalar; the engine declines to treat a failure "
				"to promote harmony as pro tanto wrong.",
			),
		)

	def partial_judgment(
		self, action: str, supplied: Mapping[str, object]
	) -> Optional[EngineAssessment]:
		"""A denied recognition finding decides the case without other premises."""
		if supplied.get(PERSONS_RECOGNIZED.key) is not False:
			return None
		return EngineAssessment(
			verdict=UbuntuMoralValue.VIOLATES_RECOGNITION,
			branch_id="recognition_violated_sufficient_subset",
			explanation=(
				"The supplied recognition premise says at least one affected person's "
				"standing as a person is denied. Recognition is the first side "
				"constraint in the rule, so the relationship and flourishing premises "
				"cannot make the action harmonious."
			),
			decisive_premises=(PERSONS_RECOGNIZED.key,),
			considered_premises=(PERSONS_RECOGNIZED.key,),
			sources=(_METZ_RANKING_SOURCE,),
			limitations=("The remaining premises were not supplied and were not assessed.",),
		)


__all__ = [
	"FLOURISHING_EFFECT",
	"GOODWILL_EFFECT",
	"PERSONS_RECOGNIZED",
	"SHARED_IDENTITY_EFFECT",
	"UBUNTU_CONTRACT",
	"FlourishingEffect",
	"RelationshipEffect",
	"UbuntuEngine",
	"UbuntuMoralValue",
	"UbuntuPremises",
]
