# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Precomputed execution plans must match the generic evaluation core."""

from __future__ import annotations

import gc
import weakref
from dataclasses import dataclass
from typing import Any

import pytest

from morals import (
	DEFAULT_ENGINE_IDS,
	AssessedCase,
	Assessment,
	EngineContract,
	IntegerType,
	KantianMoralValue,
	MoralContext,
	MoralEngine,
	MoralEngineRunner,
	PremiseBinding,
	PremiseDefinition,
	compose_engine_contracts,
	load_bundled_case,
)
from morals.philosophy.assessment import CompleteContextCase


class ExtraLegacyEngine(MoralEngine[MoralContext, Any]):
	def evaluate(self, action: str, context: MoralContext) -> Any:
		return KantianMoralValue.PERMISSIBLE


def _generic_results(
	runner: MoralEngineRunner, label: str, context: MoralContext
) -> dict[str, object]:
	outcome = runner._evaluate_source(label, CompleteContextCase(context, label))
	return {decision.display_name: decision.to_result() for decision in outcome.decisions}


def test_the_complete_plan_matches_the_generic_core_for_every_subset() -> None:
	context = load_bundled_case("trolley_switch")
	runner = MoralEngineRunner()
	for mask in range(1, 1 << len(DEFAULT_ENGINE_IDS)):
		selected = [
			engine_id for index, engine_id in enumerate(DEFAULT_ENGINE_IDS) if mask & (1 << index)
		]
		runner.select(selected)
		planned = runner.run_engines("trolley_switch", context)
		generic = _generic_results(runner, "trolley_switch", context)
		assert planned == generic


def test_the_assessed_plan_matches_the_generic_core_for_a_partial_case() -> None:
	runner = MoralEngineRunner(select=["kantian", "rawlsian"])
	case = AssessedCase.from_entries(
		"partial",
		{"universalized_result.self_collapse": Assessment.exact(False)},
	)
	planned = runner.run_case("partial", case)
	generic_outcome = runner._evaluate_source("partial", case)
	assert planned.decisions == generic_outcome.decisions
	assert planned.consistency_notes == generic_outcome.notes
	assert planned.consistency_scope == generic_outcome.scope


def test_plan_reads_changed_context_values_on_the_next_run() -> None:
	runner = MoralEngineRunner(select=["rawlsian"])
	context = load_bundled_case("trolley_switch")
	first = runner.run_engines("changed", context)
	object.__setattr__(context.cooperative_outcome, "societal_trust_change", -3)
	second = runner.run_engines("changed", context)
	assert first["Rawlsian"]["value_str"] != second["Rawlsian"]["value_str"]


def test_plan_validates_a_mutated_scalar_before_evaluation() -> None:
	runner = MoralEngineRunner()
	context = load_bundled_case("trolley_switch")
	object.__setattr__(context.consequences, "net_utility", "not an integer")
	with pytest.raises(ValueError, match="net_utility"):
		runner.run_engines("mutated", context)


def test_plan_reads_changed_collections_and_freezes_them() -> None:
	runner = MoralEngineRunner(select=["ethics_of_care"])
	context = load_bundled_case("tell_a_lie")
	first = runner.run_engines("changed", context)
	context.trust_impact.relationships_affected.append("not-a-relationship")  # type: ignore[arg-type]
	with pytest.raises(ValueError, match="relationships_affected"):
		runner.run_engines("changed", context)
	assert first["Ethics of Care"]["value_obj"] is not None


def test_changing_selection_or_registration_invalidates_the_plan() -> None:
	runner = MoralEngineRunner(select=["rawlsian"])
	assert set(runner.run_engines("x", load_bundled_case("trolley_switch"))) == {"Rawlsian"}
	runner.select(["kantian"])
	assert set(runner.run_engines("x", load_bundled_case("trolley_switch"))) == {"Kantian"}
	runner.register_engine("Extra", ExtraLegacyEngine())
	assert set(runner.run_engines("x", load_bundled_case("trolley_switch"))) == {"Kantian"}


def test_custom_definitions_and_profiles_are_collectible() -> None:
	@dataclass(frozen=True)
	class ProbeView:
		value: int

	definition = PremiseDefinition(
		key="custom.collectible",
		title="Collectible",
		description="A collectible probe.",
		semantics="A probe for profile retention.",
		semantics_id="custom.collectible.v1",
		owner="collectible",
		value_type=IntegerType(),
		domain_note="Any integer.",
	)
	contract = EngineContract(
		engine_id="collectible",
		display_name="Collectible",
		version="1",
		verdict_type=KantianMoralValue,
		premise_type=ProbeView,
		bindings=(PremiseBinding(definition, "value", "A probe."),),
	)
	profile = compose_engine_contracts((contract,))
	profile.to_dict()
	references = (weakref.ref(definition), weakref.ref(contract), weakref.ref(profile))
	del definition, contract, profile
	gc.collect()
	assert all(reference() is None for reference in references)


def test_custom_definitions_are_not_retained_by_signature_caches() -> None:
	def make(index: int) -> PremiseDefinition:
		return PremiseDefinition(
			key=f"custom.cache_{index}",
			title="Cache probe",
			description="A probe definition.",
			semantics="A probe used to check cache lifetime.",
			semantics_id=f"custom.cache_{index}.v1",
			owner="cache_probe",
			value_type=IntegerType(),
			domain_note="Any integer.",
		)

	definition = make(1)
	definition.compatibility_signature()
	definition._machine_signature()
	reference = weakref.ref(definition)
	del definition
	gc.collect()
	assert reference() is None
