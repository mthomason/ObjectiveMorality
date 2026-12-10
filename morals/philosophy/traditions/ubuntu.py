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


class UbuntuEngine(MoralEngine[UbuntuPremises, UbuntuMoralValue]):
	"""Evaluate an action through Metz's relational reading of ubuntu."""

	contract = UBUNTU_CONTRACT

	def evaluate_case(self, action: str, premises: UbuntuPremises) -> UbuntuMoralValue:
		# 1. Recognition is a side constraint. Using people as mere means, or
		# placing them outside the moral community, is not made right by
		# stronger bonds among those who remain inside.
		if not premises.persons_recognized:
			return UbuntuMoralValue.VIOLATES_RECOGNITION

		# 2. Division and ill-will are the opposites of harmony. A weakening on
		# either component defeats the claim that the action is harmonious.
		if (
			premises.shared_identity_effect is RelationshipEffect.WEAKENS
			or premises.goodwill_effect is RelationshipEffect.WEAKENS
		):
			return UbuntuMoralValue.DISCORDANT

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
				return UbuntuMoralValue.COSTLY_HARMONY
			return UbuntuMoralValue.HARMS_FLOURISHING

		# 4. The fullest harmony combines shared identity with good-will.
		if (
			premises.shared_identity_effect is RelationshipEffect.STRENGTHENS
			and premises.goodwill_effect is RelationshipEffect.STRENGTHENS
		):
			return UbuntuMoralValue.HARMONIOUS

		# 5. Metz ranks good-will above shared identity when only one component
		# is strengthened: acting for others' sake is weightier than a "we"
		# that does not care.
		if premises.goodwill_effect is RelationshipEffect.STRENGTHENS:
			return UbuntuMoralValue.GOODWILL_WITHOUT_IDENTITY
		if premises.shared_identity_effect is RelationshipEffect.STRENGTHENS:
			return UbuntuMoralValue.IDENTITY_WITHOUT_GOODWILL

		# 6. Nothing is strengthened or weakened; the action is relationally idle.
		return UbuntuMoralValue.RELATIONALLY_IDLE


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
