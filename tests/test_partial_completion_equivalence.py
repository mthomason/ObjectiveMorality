# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Differential completion checks for the partial-judgment hooks.

The four original completion-equivalence tests live beside their traditions:
Buddhist, Capabilities, Rawlsian, and Utilitarian. This module covers the other
eighteen canonical hooks. Each scenario supplies the decisive subset the hook
documents, then evaluates the full rule over every typed completion of the
remaining premises in a finite representative domain.

For boolean and enum premises the sweep is exhaustive. Integer premises use a
small boundary set. Text, list, and mapping premises are structural rather than
enumerable; a few representative values are used, stated in ``DOMAIN_OVERRIDES``.
A completion that leaves the full rule undetermined, or that returns a different
verdict, fails the test: either outcome means the partial verdict was not
established by the supplied subset.
"""

import itertools
from typing import Any

import pytest

from morals.philosophy.assessment import AssessedCase, Assessment
from morals.philosophy.contracts import (
	BooleanType,
	EnumType,
	IntegerType,
	ListType,
	MappingType,
	TextType,
)
from morals.philosophy.engine import DecisionStatus
from morals.philosophy.premises import RelationshipImpact, RelationshipType
from morals.philosophy.registry import DEFAULT_ENGINE_REGISTRY
from morals.philosophy.runner import MoralEngineRunner
from morals.philosophy.traditions.bhagavad_gita import SvadharmaStatus
from morals.philosophy.traditions.confucian import (
	PUBLIC_DUTY,
	RIGHTNESS_OVER_ADVANTAGE,
	PublicDuty,
)
from morals.philosophy.traditions.contractualist import (
	CONTRACTUALIST_GENERAL,
	CONTRACTUALIST_INFORMED,
	CONTRACTUALIST_UNFORCED,
)
from morals.philosophy.traditions.daoist import DaoistPerspective
from morals.philosophy.traditions.divine_command import (
	CommandSource,
	CommandStatus,
	DivineWill,
	PriorStatus,
)
from morals.philosophy.traditions.environmental_ethics import BIOTIC_COMMUNITY_AFFECTED
from morals.philosophy.traditions.existentialist import (
	FacticityConstraint,
	ModeReported,
	OthersFreedom,
)
from morals.philosophy.traditions.islamic_ethics import EpistemicStrength, RevealedRuling
from morals.philosophy.traditions.jain import HarmMode, Intentionality
from morals.philosophy.traditions.jewish_ethics import CommandmentStatus, PerfectionEffect
from morals.philosophy.traditions.kantian import (
	HUMANITY_USED_MERELY_AS_MEANS,
	MAXIM_FAILS_CONCEPTION,
)
from morals.philosophy.traditions.mohist import MOHIST_AGGRESSIVE_WAR
from morals.philosophy.traditions.moral_sentimentalism import FeatureQuality
from morals.philosophy.traditions.natural_law import (
	NATURAL_LAW_INTENDED_END,
	NATURAL_LAW_OBJECT,
	ActObject,
	IntendedEnd,
)
from morals.philosophy.traditions.pragmatist import (
	PRAGMATIST_INQUIRY_CONDUCTED,
	PRAGMATIST_PROBLEMATIC_SITUATION,
)
from morals.philosophy.traditions.stoic import (
	ACTION_WITHIN_CONTROL,
	CONCERN,
	SELECTION,
	VALUE_JUDGMENT,
	StoicConcern,
	StoicSelection,
	StoicValueJudgment,
)
from morals.philosophy.traditions.ubuntu import PERSONS_RECOGNIZED

SCENARIOS: tuple[tuple[str, dict[str, Any]], ...] = (
	("kantian", {MAXIM_FAILS_CONCEPTION.key: True}),
	("kantian", {HUMANITY_USED_MERELY_AS_MEANS.key: True}),
	("contractualist", {CONTRACTUALIST_INFORMED.key: False}),
	("contractualist", {CONTRACTUALIST_UNFORCED.key: False}),
	("contractualist", {CONTRACTUALIST_GENERAL.key: False}),
	("confucian", {RIGHTNESS_OVER_ADVANTAGE.key: False}),
	(
		"confucian",
		{RIGHTNESS_OVER_ADVANTAGE.key: True, PUBLIC_DUTY.key: PublicDuty.VIOLATED},
	),
	("mohist", {MOHIST_AGGRESSIVE_WAR.key: True}),
	("natural_law", {NATURAL_LAW_OBJECT.key: ActObject.PRIVATION_OF_BASIC_GOOD}),
	(
		"natural_law",
		{
			NATURAL_LAW_OBJECT.key: ActObject.BASIC_GOOD_ORIENTED,
			NATURAL_LAW_INTENDED_END.key: IntendedEnd.PRIVATION_OF_BASIC_GOOD,
		},
	),
	("stoic", {ACTION_WITHIN_CONTROL.key: False}),
	(
		"stoic",
		{ACTION_WITHIN_CONTROL.key: True, VALUE_JUDGMENT.key: StoicValueJudgment.FALSE},
	),
	(
		"stoic",
		{
			ACTION_WITHIN_CONTROL.key: True,
			CONCERN.key: StoicConcern.EXCLUDES_SOME_AFFECTED,
		},
	),
	(
		"stoic",
		{
			ACTION_WITHIN_CONTROL.key: True,
			SELECTION.key: StoicSelection.DISPREFERRED_WITHOUT_VIRTUE,
		},
	),
	("ubuntu", {PERSONS_RECOGNIZED.key: False}),
	(
		"divine_command",
		{
			"divine_command.command_status": CommandStatus.NEITHER,
			"divine_command.prior_status": PriorStatus.REQUIRED,
		},
	),
	(
		"divine_command",
		{
			"divine_command.command_status": CommandStatus.NEITHER,
			"divine_command.prior_status": PriorStatus.PERMITTED,
			"divine_command.divine_will": DivineWill.NOT_WILLED,
		},
	),
	(
		"divine_command",
		{
			"divine_command.command_status": CommandStatus.COMMANDED,
			"divine_command.source": CommandSource.HUMAN_AUTHORITY,
			"divine_command.prior_status": PriorStatus.FORBIDDEN,
		},
	),
	(
		"existentialist",
		{
			"existentialist.mode_reported": ModeReported.CRITICAL,
			"existentialist.affects_others_freedom": OthersFreedom.DENIES,
			"existentialist.facticity_constraint": FacticityConstraint.MODERATE,
		},
	),
	(
		"existentialist",
		{
			"existentialist.mode_reported": ModeReported.CRITICAL,
			"existentialist.affects_others_freedom": OthersFreedom.AFFIRMS,
			"existentialist.facticity_constraint": FacticityConstraint.LOW,
			"existentialist.claims_no_choice": True,
		},
	),
	("islamic_ethics", {"islamic.ruling_category": RevealedRuling.SILENT}),
	("islamic_ethics", {"islamic.ruling_category": RevealedRuling.PERMITTED}),
	(
		"islamic_ethics",
		{
			"islamic.ruling_category": RevealedRuling.FORBIDDEN,
			"islamic.epistemic_strength": EpistemicStrength.DEFINITIVE,
		},
	),
	("jewish_ethics", {"maimonides.commandment": CommandmentStatus.FORBIDDEN}),
	(
		"jewish_ethics",
		{
			"maimonides.commandment": CommandmentStatus.COMMANDED,
			"maimonides.social_welfare": PerfectionEffect.HARMS,
			"maimonides.intellectual_perfection": PerfectionEffect.NEUTRAL,
		},
	),
	(
		"bhagavad_gita",
		{
			"gita.svadharma_status": SvadharmaStatus.OWN_DUTY,
			"gita.universal_dharma_conflict": True,
		},
	),
	(
		"bhagavad_gita",
		{
			"gita.svadharma_status": SvadharmaStatus.OTHER_DUTY,
			"gita.universal_dharma_conflict": False,
		},
	),
	("jain", {"jain.intentionality": Intentionality.INTENDED}),
	("jain", {"jain.mode": HarmMode.APPROVED}),
	("daoist", {"daoist.coercive_imposition": True}),
	(
		"daoist",
		{
			"daoist.perspective": DaoistPerspective.CONTESTED,
			"daoist.coercive_imposition": False,
		},
	),
	("pragmatist", {PRAGMATIST_PROBLEMATIC_SITUATION.key: False}),
	(
		"pragmatist",
		{
			PRAGMATIST_PROBLEMATIC_SITUATION.key: True,
			PRAGMATIST_INQUIRY_CONDUCTED.key: False,
		},
	),
	("moral_sentimentalism", {"moral_sentimentalism.common_point_of_view": False}),
	(
		"moral_sentimentalism",
		{
			"moral_sentimentalism.common_point_of_view": True,
			"moral_sentimentalism.artificial_virtue": True,
			"moral_sentimentalism.useful_to_others": FeatureQuality.POSITIVE,
		},
	),
	("environmental_ethics", {BIOTIC_COMMUNITY_AFFECTED.key: False}),
	("ethics_of_care", {"trust_impact.impact_type": (RelationshipImpact.EXPLOITS,)}),
)

# The Care contract's relationship list and impact mapping are structural. The
# explicit EXPLOITS label decides regardless of which valid relation is listed,
# so the test uses an empty list and two representative relations, with an
# empty impact mapping. Other list and mapping leaves use the generic values.
DOMAIN_OVERRIDES: dict[str, dict[str, list[Any]]] = {
	"ethics_of_care": {
		"trust_impact.relationships_affected": [
			(),
			(RelationshipType.STRANGER_STRANGER,),
			(RelationshipType.PARENT_CHILD,),
		],
	},
}


def _domain(definition: Any) -> list[Any]:
	"""Return representative finite values for one premise definition."""
	value_type = definition.value_type
	if isinstance(value_type, BooleanType):
		return [False, True]
	if isinstance(value_type, EnumType):
		return list(value_type.enum_type)
	if isinstance(value_type, IntegerType):
		return [-1, 0, 1, 2]
	if isinstance(value_type, TextType):
		return ["assessed text"]
	if isinstance(value_type, ListType):
		if isinstance(value_type.item_type, EnumType):
			members = list(value_type.item_type.enum_type)
			return [(), (members[0],), (members[-1],)]
		return [(), (0,), (1,), (-1,)]
	if isinstance(value_type, MappingType):
		return [{}]
	raise TypeError(f"no test domain for {type(value_type).__name__}")


def _scenario_id(engine_id: str, supplied: dict[str, Any], index: int) -> str:
	return f"{index}-{engine_id}-{len(supplied)}"


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("engine_id", "supplied"),
	[(engine_id, supplied) for engine_id, supplied in SCENARIOS],
	ids=[
		_scenario_id(engine_id, supplied, index)
		for index, (engine_id, supplied) in enumerate(SCENARIOS)
	],
)
def test_partial_result_matches_every_representative_completion(
	engine_id: str,
	supplied: dict[str, Any],
) -> None:
	"""A partial verdict must survive every completion of its missing premises."""
	registration = next(
		entry for entry in DEFAULT_ENGINE_REGISTRY if entry.contract.engine_id == engine_id
	)
	contract = registration.contract
	definitions = {definition.key: definition for definition in contract.may_read}
	runner = MoralEngineRunner(select=[engine_id])
	partial_entries = {key: Assessment.exact(value) for key, value in supplied.items()}
	partial_case = AssessedCase.from_entries(
		"partial",
		partial_entries,
		tuple(definitions.values()),
	)
	partial = runner.run_case("action", partial_case).decision(engine_id)
	assert partial.status is DecisionStatus.DETERMINED, (engine_id, supplied, partial)
	assert partial.partial_basis is True, (engine_id, supplied, partial)

	missing = [key for key in definitions if key not in supplied]
	domains = {
		key: [
			value
			for value in DOMAIN_OVERRIDES.get(engine_id, {}).get(key, _domain(definitions[key]))
			if not definitions[key].validate_value(value, key)
		]
		for key in missing
	}
	for key, values in domains.items():
		assert values, (engine_id, key)

	for combination in itertools.product(*(domains[key] for key in missing)):
		entries = dict(partial_entries)
		entries.update({key: Assessment.exact(value) for key, value in zip(missing, combination)})
		full_case = AssessedCase.from_entries(
			"full",
			entries,
			tuple(definitions.values()),
		)
		full = runner.run_case("action", full_case).decision(engine_id)
		assert full.status is DecisionStatus.DETERMINED, (
			engine_id,
			supplied,
			combination,
			full,
		)
		assert full.value is partial.value, (
			engine_id,
			supplied,
			combination,
			full.value,
			partial.value,
		)
