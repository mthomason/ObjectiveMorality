# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Precomputed execution plans must match the generic evaluation core."""

from __future__ import annotations

import gc
import weakref
from dataclasses import dataclass, replace
from enum import auto
from typing import Any

import pytest

from morals import (
	DEFAULT_ENGINE_IDS,
	PREMISE_DEFINITIONS,
	PREMISE_SOCIETAL_TRUST_CHANGE,
	AssessedCase,
	Assessment,
	DecisionStatus,
	EngineContract,
	EngineDecision,
	IntegerType,
	KantianMoralValue,
	MoralContext,
	MoralEngine,
	MoralEngineRunner,
	MoralValue,
	PhilosophicalMoralValue,
	PremiseBinding,
	PremiseContractConflict,
	PremiseDefinition,
	bundled_case_names,
	compose_engine_contracts,
	load_bundled_case,
)
from morals.philosophy.assessment import CompleteContextCase
from morals.philosophy.engine import _RESULT_FIELDS
from morals.philosophy.execution import _getter_for, _static_checks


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


def test_the_complete_plan_matches_the_generic_core_on_every_bundled_case() -> None:
	for case_name in bundled_case_names():
		context = load_bundled_case(case_name)
		for mask in range(1, 1 << len(DEFAULT_ENGINE_IDS)):
			selected = [
				engine_id
				for index, engine_id in enumerate(DEFAULT_ENGINE_IDS)
				if mask & (1 << index)
			]
			runner = MoralEngineRunner(select=selected)
			plan = runner._ensure_complete_plan()
			assert plan is not None
			planned_results, planned_notes, planned_scope = plan.evaluate(case_name, context)
			generic = runner._evaluate_source(case_name, CompleteContextCase(context, case_name))
			generic_results = {
				decision.display_name: decision.to_result() for decision in generic.decisions
			}
			assert planned_results == generic_results, (case_name, selected)
			assert planned_notes == generic.notes, (case_name, selected)
			assert planned_scope == generic.scope, (case_name, selected)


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


def test_plan_readers_accept_valid_integer_subclasses() -> None:
	class IntegerSubclass(int):
		pass

	runner = MoralEngineRunner(select=["utilitarian"])
	context = load_bundled_case("trolley_switch")
	object.__setattr__(context.consequences, "net_utility", IntegerSubclass(7))
	results = runner.run_engines("subclass", context)
	assert results["Utilitarian"]["value_obj"] is not None


def test_plan_readers_accept_valid_string_subclasses() -> None:
	class TextSubclass(str):
		pass

	runner = MoralEngineRunner(select=["ethics_of_care"])
	context = load_bundled_case("tell_a_lie")
	object.__setattr__(context, "action_description", TextSubclass("A caring act"))
	results = runner.run_engines("subclass", context)
	assert results["Ethics of Care"]["value_obj"] is not None


def test_plan_readers_keep_invalid_scalars_and_booleans_invalid() -> None:
	runner = MoralEngineRunner(select=["utilitarian"])
	scalar_context = load_bundled_case("trolley_switch")
	object.__setattr__(scalar_context.consequences, "net_utility", "not an integer")
	with pytest.raises(ValueError, match="net_utility"):
		runner.run_engines("invalid", scalar_context)

	boolean_context = load_bundled_case("trolley_switch")
	object.__setattr__(boolean_context.consequences, "net_utility", True)
	with pytest.raises(ValueError, match="net_utility"):
		runner.run_engines("invalid", boolean_context)


def test_plan_caches_are_bounded() -> None:
	assert _static_checks.cache_info().maxsize is not None
	assert _getter_for.cache_info().maxsize is not None


def test_the_complete_plan_clears_the_consistency_log_before_a_failure() -> None:
	runner = MoralEngineRunner()
	runner.run_engines("tell_a_lie", load_bundled_case("tell_a_lie"))
	assert runner.consistency_log
	broken = load_bundled_case("trolley_switch")
	object.__setattr__(broken.consequences, "net_utility", "not an integer")
	with pytest.raises(ValueError, match="net_utility"):
		runner.run_engines("broken", broken)
	assert runner.consistency_log == []


def test_the_assessed_plan_clears_the_consistency_log_before_a_failure(
	monkeypatch: pytest.MonkeyPatch,
) -> None:
	runner = MoralEngineRunner(select=["kantian", "contractualist"])
	first = runner.run_case(
		"report_misaddressed",
		AssessedCase.from_context(
			load_bundled_case("report_misaddressed"), label="report_misaddressed"
		),
	)
	assert first.consistency_notes
	assert runner.consistency_log

	engine = runner.engines["Kantian"]

	def fail(action: str, premises: Any) -> Any:
		raise RuntimeError("engine failed after the log was cleared")

	monkeypatch.setattr(engine, "evaluate_case", fail)
	with pytest.raises(RuntimeError, match="engine failed"):
		runner.run_case(
			"failure",
			AssessedCase.from_context(load_bundled_case("trolley_switch"), label="failure"),
		)
	assert runner.consistency_log == []


def test_the_assessed_plan_validates_every_contract_before_any_engine(
	monkeypatch: pytest.MonkeyPatch,
) -> None:
	runner = MoralEngineRunner(select=["kantian", "rawlsian"])
	calls: list[str] = []
	engine = runner.engines["Kantian"]
	original = engine.evaluate_case

	def probe(action: str, premises: Any) -> Any:
		calls.append(action)
		return original(action, premises)

	monkeypatch.setattr(engine, "evaluate_case", probe)
	definitions = dict(PREMISE_DEFINITIONS)
	definitions[PREMISE_SOCIETAL_TRUST_CHANGE.key] = replace(
		PREMISE_SOCIETAL_TRUST_CHANGE, version="2"
	)
	case = AssessedCase.from_entries(
		"conflict",
		{"cooperative_outcome.societal_trust_change": Assessment.exact(0)},
		definitions,
	)
	with pytest.raises(PremiseContractConflict):
		runner.run_case("conflict", case)
	assert calls == []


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


def test_custom_verdicts_are_not_retained_or_cached() -> None:
	calls = 0

	class TransientMoralValue(PhilosophicalMoralValue):
		CUSTOM = auto()

		def to_core(self) -> MoralValue:
			return MoralValue.GOOD

		def moral_quality(self) -> str:
			nonlocal calls
			calls += 1
			return f"custom quality {calls}"

	value = TransientMoralValue.CUSTOM
	decision = EngineDecision("transient", "Transient", DecisionStatus.DETERMINED, value)
	assert decision.to_result()["quality"] == "custom quality 1"
	assert decision.to_result()["quality"] == "custom quality 2"
	assert value not in _RESULT_FIELDS

	reference = weakref.ref(TransientMoralValue)
	del decision, value, TransientMoralValue
	gc.collect()
	assert reference() is None


def test_custom_engines_are_collectible_after_runner_use() -> None:
	class TransientEngine(MoralEngine[MoralContext, Any]):
		def evaluate(self, action: str, context: MoralContext) -> Any:
			return KantianMoralValue.PERMISSIBLE

	engine = TransientEngine()
	runner = MoralEngineRunner(engines={"Transient": engine})
	runner.run_engines("transient", load_bundled_case("trolley_switch"))
	reference = weakref.ref(engine)
	del engine, runner
	gc.collect()
	assert reference() is None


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
