# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Selection by stable IDs and display names, with deterministic ordering."""

from typing import Any

import pytest

from morals import (
	PREMISE_SOCIETAL_TRUST_CHANGE,
	AmbiguousEngineError,
	EngineContract,
	EngineRegistration,
	EngineSelectionError,
	KantianMoralValue,
	MoralContext,
	MoralEngine,
	MoralEngineRunner,
	PremiseBinding,
	RawlsianMoralValue,
	UnknownEngineError,
)
from morals.philosophy.registry import resolve_selection

CANONICAL_IDS = (
	"kantian",
	"utilitarian",
	"aristotelian",
	"contractualist",
	"rossian",
	"nietzschean",
	"ethics_of_care",
	"rawlsian",
	"buddhist",
	"confucian",
	"mohist",
	"natural_law",
	"stoic",
	"ubuntu",
	"divine_command",
	"existentialist",
	"islamic_ethics",
	"jewish_ethics",
	"bhagavad_gita",
	"jain",
	"daoist",
	"pragmatist",
	"capabilities",
	"rights_based",
	"discourse_ethics",
	"moral_sentimentalism",
	"environmental_ethics",
	"epicurean",
)


class LegacyPermissibleEngine(MoralEngine[MoralContext, Any]):
	def evaluate(self, action: str, context: MoralContext) -> Any:
		return KantianMoralValue.PERMISSIBLE


def test_default_selection_is_the_canonical_engines() -> None:
	runner = MoralEngineRunner()
	assert runner.selected_engine_ids == CANONICAL_IDS
	assert runner.profile.engine_ids == CANONICAL_IDS


def test_selection_accepts_ids_and_exact_display_names() -> None:
	runner = MoralEngineRunner(select=["kantian", "Rawlsian"])
	assert runner.selected_engine_ids == ("kantian", "rawlsian")


def test_repeated_tokens_are_deduplicated_and_registry_ordered() -> None:
	runner = MoralEngineRunner(select=["rawlsian", "Kantian", "kantian", "Rawlsian"])
	assert runner.selected_engine_ids == ("kantian", "rawlsian")


def test_selection_does_not_take_caller_order() -> None:
	runner = MoralEngineRunner(select=["rawlsian", "contractualist", "kantian"])
	assert runner.selected_engine_ids == ("kantian", "contractualist", "rawlsian")


def test_select_replaces_the_profile_atomically() -> None:
	runner = MoralEngineRunner()
	runner.select(["rawlsian"])
	assert runner.selected_engine_ids == ("rawlsian",)
	with pytest.raises(UnknownEngineError):
		runner.select(["rawlsian", "missing"])
	assert runner.selected_engine_ids == ("rawlsian",)
	assert runner.profile.engine_ids == ("rawlsian",)


def test_empty_and_unknown_selections_are_rejected() -> None:
	with pytest.raises(EngineSelectionError, match="at least one"):
		MoralEngineRunner(select=[])
	with pytest.raises(UnknownEngineError, match="available IDs"):
		MoralEngineRunner(select=["missing"])
	runner = MoralEngineRunner()
	with pytest.raises(EngineSelectionError, match="at least one"):
		runner.select([])


def test_a_string_is_not_a_selection_sequence() -> None:
	runner = MoralEngineRunner()
	with pytest.raises(TypeError, match="sequence"):
		runner.select("kantian")


def test_ambiguous_identity_is_reported_by_resolution() -> None:
	def descriptor(engine_id: str, display_name: str) -> EngineRegistration:
		contract = EngineContract(
			engine_id=engine_id,
			display_name=display_name,
			version="1",
			verdict_type=RawlsianMoralValue,
			bindings=(
				PremiseBinding(
					PREMISE_SOCIETAL_TRUST_CHANGE,
					"societal_trust_change",
					"A trust probe.",
				),
			),
		)
		return EngineRegistration(
			contract,
			"test:engine",
			lambda: MoralEngineRunner().engines["Rawlsian"],
			canonical=False,
		)

	# The registration path rejects this cross-identity earlier; the resolver
	# still has a distinct, explicit ambiguity error for hand-built inputs.
	first = descriptor("alpha", "shared")
	second = descriptor("shared", "beta")
	with pytest.raises(AmbiguousEngineError, match="ambiguous"):
		resolve_selection(["shared"], [first, second])


def test_registration_with_default_selection_includes_the_new_engine() -> None:
	runner = MoralEngineRunner()
	runner.register_engine("Custom", LegacyPermissibleEngine())
	assert runner.selected_engine_ids == CANONICAL_IDS + ("custom",)


def test_registration_with_explicit_selection_does_not_change_it() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	runner.register_engine("Custom", LegacyPermissibleEngine())
	assert runner.selected_engine_ids == ("kantian",)
	runner.select(["custom", "kantian"])
	expected: tuple[str, ...] = ("kantian", "custom")
	assert runner.selected_engine_ids == expected


def test_a_custom_registry_can_select_only_its_own_engine() -> None:
	runner = MoralEngineRunner(
		engines={"Custom": LegacyPermissibleEngine()},
		select=["custom"],
	)
	assert runner.selected_engine_ids == ("custom",)
	with pytest.raises(UnknownEngineError):
		runner.select(["kantian"])
