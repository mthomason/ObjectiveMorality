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
from legacy_cases import legacy_case_names, load_legacy_case

from morals import (
	AssessedCase,
	Assessment,
	ComplaintReasonableness,
	ComplaintStanding,
	DecisionStatus,
	EngineContract,
	EngineDecision,
	EngineRegistration,
	IntegerType,
	KantianMoralValue,
	KantianMotive,
	MoralContext,
	MoralEngine,
	MoralEngineRunner,
	MoralValue,
	PhilosophicalMoralValue,
	PremiseBinding,
	PremiseContractConflict,
	PremiseDefinition,
	builtin_engine_contract,
	compose_engine_contracts,
	premise_definition,
)
from morals.philosophy.assessment import CompleteContextCase
from morals.philosophy.engine import _RESULT_FIELDS
from morals.philosophy.execution import _getter_for, _static_checks


class ExtraLegacyEngine(MoralEngine[MoralContext, Any]):
	def evaluate(self, action: str, context: MoralContext) -> Any:
		return KantianMoralValue.PERMISSIBLE


class UtilityProbeEngine(MoralEngine[MoralContext, Any]):
	"""A legacy probe that reads net utility through the complete context."""

	def evaluate(self, action: str, context: MoralContext) -> Any:
		if context.consequences.net_utility > 0:
			return KantianMoralValue.PERMISSIBLE
		return KantianMoralValue.IMPERMISSIBLE


class TextProbeEngine(MoralEngine[MoralContext, Any]):
	"""A legacy probe that reads the action description."""

	def evaluate(self, action: str, context: MoralContext) -> Any:
		if context.action_description.strip():
			return KantianMoralValue.PERMISSIBLE
		return KantianMoralValue.IMPERMISSIBLE


class RelationshipProbeEngine(MoralEngine[MoralContext, Any]):
	"""A legacy probe that reads the affected relationship list."""

	def evaluate(self, action: str, context: MoralContext) -> Any:
		if context.trust_impact.relationships_affected:
			return KantianMoralValue.PERMISSIBLE
		return KantianMoralValue.IMPERMISSIBLE


class TrustProbeEngine(MoralEngine[MoralContext, Any]):
	"""A legacy probe that reads societal trust."""

	def evaluate(self, action: str, context: MoralContext) -> Any:
		if context.cooperative_outcome.societal_trust_change >= 0:
			return KantianMoralValue.PERMISSIBLE
		return KantianMoralValue.IMPERMISSIBLE


LEGACY_PROBES = {
	"Probe One": UtilityProbeEngine(),
	"Probe Two": TextProbeEngine(),
	"Probe Three": RelationshipProbeEngine(),
	"Probe Four": TrustProbeEngine(),
}


# Complete plans require canonical registrations with a typed premise view over
# the shared built-in definitions. These probes satisfy that contract while
# exercising several built-in premise types.
@dataclass(frozen=True)
class UtilityPremises:
	net_utility: int


@dataclass(frozen=True)
class TextPremises:
	action_description: str


@dataclass(frozen=True)
class BooleanPremises:
	self_collapse: bool


def _probe_contract(
	engine_id: str,
	display_name: str,
	premise_type: Any,
	definition: Any,
	field_name: str,
) -> EngineContract:
	return EngineContract(
		engine_id=engine_id,
		display_name=display_name,
		version="1",
		verdict_type=KantianMoralValue,
		premise_type=premise_type,
		bindings=(PremiseBinding(definition, field_name, "A complete-plan probe."),),
	)


UTILITY_PROBE_CONTRACT = _probe_contract(
	"utility_probe",
	"Utility Probe",
	UtilityPremises,
	premise_definition("consequences.net_utility"),
	"net_utility",
)
TEXT_PROBE_CONTRACT = _probe_contract(
	"text_probe",
	"Text Probe",
	TextPremises,
	premise_definition("action_description"),
	"action_description",
)
BOOLEAN_PROBE_CONTRACT = _probe_contract(
	"boolean_probe",
	"Boolean Probe",
	BooleanPremises,
	premise_definition("universalized_result.self_collapse"),
	"self_collapse",
)


class CanonicalUtilityProbe(MoralEngine[UtilityPremises, KantianMoralValue]):
	contract = UTILITY_PROBE_CONTRACT

	def evaluate_case(self, action: str, premises: UtilityPremises) -> KantianMoralValue:
		if premises.net_utility > 0:
			return KantianMoralValue.PERMISSIBLE
		return KantianMoralValue.IMPERMISSIBLE


class CanonicalTextProbe(MoralEngine[TextPremises, KantianMoralValue]):
	contract = TEXT_PROBE_CONTRACT

	def evaluate_case(self, action: str, premises: TextPremises) -> KantianMoralValue:
		if premises.action_description.strip():
			return KantianMoralValue.PERMISSIBLE
		return KantianMoralValue.IMPERMISSIBLE


class CanonicalBooleanProbe(MoralEngine[BooleanPremises, KantianMoralValue]):
	contract = BOOLEAN_PROBE_CONTRACT

	def evaluate_case(self, action: str, premises: BooleanPremises) -> KantianMoralValue:
		if premises.self_collapse:
			return KantianMoralValue.IMPERMISSIBLE
		return KantianMoralValue.PERMISSIBLE


CANONICAL_PROBES = (
	EngineRegistration(
		UTILITY_PROBE_CONTRACT, "tests:CanonicalUtilityProbe", CanonicalUtilityProbe
	),
	EngineRegistration(TEXT_PROBE_CONTRACT, "tests:CanonicalTextProbe", CanonicalTextProbe),
	EngineRegistration(
		BOOLEAN_PROBE_CONTRACT, "tests:CanonicalBooleanProbe", CanonicalBooleanProbe
	),
)


def _generic_results(
	runner: MoralEngineRunner, label: str, context: MoralContext
) -> dict[str, object]:
	outcome = runner._evaluate_source(label, CompleteContextCase(context, label))
	return {decision.display_name: decision.to_result() for decision in outcome.decisions}


def test_the_complete_plan_matches_the_generic_core_for_every_subset() -> None:
	# A complete plan is built only for canonical registrations with a typed
	# view over the shared built-in definitions. The canonical registry has one
	# such engine today (Ethics of Care); the probes exercise every subset of a
	# multi-engine plan without depending on that count.
	context = load_legacy_case("trolley_switch")
	engine_ids = tuple(registration.contract.engine_id for registration in CANONICAL_PROBES)
	runner = MoralEngineRunner(registrations=CANONICAL_PROBES)
	for mask in range(1, 1 << len(engine_ids)):
		selected = [engine_ids[index] for index in range(len(engine_ids)) if mask & (1 << index)]
		runner.select(selected)
		assert runner._ensure_complete_plan() is not None
		planned = runner.run_engines("trolley_switch", context)
		generic = _generic_results(runner, "trolley_switch", context)
		assert planned == generic


def test_the_complete_plan_matches_the_generic_core_on_every_bundled_case() -> None:
	engine_ids = tuple(registration.contract.engine_id for registration in CANONICAL_PROBES)
	for case_name in legacy_case_names():
		context = load_legacy_case(case_name)
		for mask in range(1, 1 << len(engine_ids)):
			selected = [
				engine_ids[index] for index in range(len(engine_ids)) if mask & (1 << index)
			]
			runner = MoralEngineRunner(registrations=CANONICAL_PROBES)
			runner.select(selected)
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
	runner = MoralEngineRunner(select=["kantian", "contractualist"])
	definitions = (
		builtin_engine_contract("kantian").may_read
		+ builtin_engine_contract("contractualist").may_read
	)
	case = AssessedCase.from_entries(
		"partial",
		{"kantian.maxim_fails_conception": Assessment.exact(False)},
		definitions,
	)
	planned = runner.run_case("partial", case)
	generic_outcome = runner._evaluate_source("partial", case)
	assert planned.decisions == generic_outcome.decisions
	assert planned.consistency_notes == generic_outcome.notes
	assert planned.consistency_scope == generic_outcome.scope


def test_plan_reads_changed_context_values_on_the_next_run() -> None:
	runner = MoralEngineRunner(engines={"Trust Probe": TrustProbeEngine()})
	context = load_legacy_case("trolley_switch")
	first = runner.run_engines("changed", context)
	object.__setattr__(context.cooperative_outcome, "societal_trust_change", -3)
	second = runner.run_engines("changed", context)
	assert first["Trust Probe"]["value_str"] != second["Trust Probe"]["value_str"]


def test_plan_validates_a_mutated_scalar_before_evaluation() -> None:
	runner = MoralEngineRunner(engines={"Utility Probe": UtilityProbeEngine()})
	context = load_legacy_case("trolley_switch")
	object.__setattr__(context.consequences, "net_utility", "not an integer")
	with pytest.raises(ValueError, match="net_utility"):
		runner.run_engines("mutated", context)


def test_plan_readers_accept_valid_integer_subclasses() -> None:
	class IntegerSubclass(int):
		pass

	runner = MoralEngineRunner(engines={"Utility Probe": UtilityProbeEngine()})
	context = load_legacy_case("trolley_switch")
	object.__setattr__(context.consequences, "net_utility", IntegerSubclass(7))
	results = runner.run_engines("subclass", context)
	assert results["Utility Probe"]["value_obj"] is not None


def test_plan_readers_accept_valid_string_subclasses() -> None:
	class TextSubclass(str):
		pass

	runner = MoralEngineRunner(engines={"Text Probe": TextProbeEngine()})
	context = load_legacy_case("tell_a_lie")
	object.__setattr__(context, "action_description", TextSubclass("A caring act"))
	results = runner.run_engines("subclass", context)
	assert results["Text Probe"]["value_obj"] is not None


def test_plan_readers_keep_invalid_scalars_and_booleans_invalid() -> None:
	runner = MoralEngineRunner(engines={"Utility Probe": UtilityProbeEngine()})
	scalar_context = load_legacy_case("trolley_switch")
	object.__setattr__(scalar_context.consequences, "net_utility", "not an integer")
	with pytest.raises(ValueError, match="net_utility"):
		runner.run_engines("invalid", scalar_context)

	boolean_context = load_legacy_case("trolley_switch")
	object.__setattr__(boolean_context.consequences, "net_utility", True)
	with pytest.raises(ValueError, match="net_utility"):
		runner.run_engines("invalid", boolean_context)


def test_plan_caches_are_bounded() -> None:
	assert _static_checks.cache_info().maxsize is not None
	assert _getter_for.cache_info().maxsize is not None


def test_the_complete_plan_clears_the_consistency_log_before_a_failure() -> None:
	runner = MoralEngineRunner(registrations=CANONICAL_PROBES)
	runner.run_engines("tell_a_lie", load_legacy_case("tell_a_lie"))
	# The probes cannot run a canonical cross-engine check, so seed the log to
	# prove the plan clears stale entries before a failing run.
	runner.consistency_log.append("stale note from an earlier run")
	broken = load_legacy_case("trolley_switch")
	object.__setattr__(broken.consequences, "net_utility", "not an integer")
	with pytest.raises(ValueError, match="net_utility"):
		runner.run_engines("broken", broken)
	assert runner.consistency_log == []


def _kantian_contractualist_case() -> AssessedCase:
	"""A case where the two engines disagree, so the divergence check fires."""
	definitions = (
		builtin_engine_contract("kantian").may_read
		+ builtin_engine_contract("contractualist").may_read
	)
	return AssessedCase.from_entries(
		"promise",
		{
			"kantian.maxim_fails_conception": Assessment.exact(True),
			"kantian.maxim_fails_will": Assessment.exact(False),
			"kantian.omission_fails_conception": Assessment.exact(False),
			"kantian.humanity_used_merely_as_means": Assessment.exact(False),
			"kantian.humanity_end_adopted": Assessment.exact(True),
			"kantian.motive": Assessment.exact(KantianMotive.DUTY),
			"contractualist.principle": Assessment.exact("keep the promise"),
			"contractualist.alternative_principle": Assessment.exact("break the promise"),
			"contractualist.objection_burdens": Assessment.exact((0,)),
			"contractualist.alternative_burdens": Assessment.exact((0,)),
			"contractualist.standing": Assessment.exact((ComplaintStanding.PERSONAL_COMPLAINT,)),
			"contractualist.objection_reasonableness": Assessment.exact(
				(ComplaintReasonableness.REASONABLE_BASIS,)
			),
			"contractualist.informed": Assessment.exact(True),
			"contractualist.unforced": Assessment.exact(True),
			"contractualist.general": Assessment.exact(True),
		},
		definitions,
	)


def test_the_assessed_plan_clears_the_consistency_log_before_a_failure(
	monkeypatch: pytest.MonkeyPatch,
) -> None:
	runner = MoralEngineRunner(select=["kantian", "contractualist"])
	first = runner.run_case("promise", _kantian_contractualist_case())
	assert first.consistency_notes
	assert runner.consistency_log

	engine = runner.engines["Kantian"]

	def fail(action: str, premises: Any) -> Any:
		raise RuntimeError("engine failed after the log was cleared")

	monkeypatch.setattr(engine, "assess_case", fail)
	with pytest.raises(RuntimeError, match="engine failed"):
		runner.run_case("failure", _kantian_contractualist_case())
	assert runner.consistency_log == []


def test_the_assessed_plan_validates_every_contract_before_any_engine(
	monkeypatch: pytest.MonkeyPatch,
) -> None:
	runner = MoralEngineRunner(select=["kantian", "contractualist"])
	calls: list[str] = []
	engine = runner.engines["Kantian"]
	original = engine.evaluate_case

	def probe(action: str, premises: Any) -> Any:
		calls.append(action)
		return original(action, premises)

	monkeypatch.setattr(engine, "evaluate_case", probe)
	contractualist_definitions = list(builtin_engine_contract("contractualist").may_read)
	contractualist_definitions[0] = replace(contractualist_definitions[0], version="2")
	definitions = builtin_engine_contract("kantian").may_read + tuple(contractualist_definitions)
	case = AssessedCase.from_entries("conflict", {}, definitions)
	with pytest.raises(PremiseContractConflict):
		runner.run_case("conflict", case)
	assert calls == []


def test_plan_reads_changed_collections_and_freezes_them() -> None:
	runner = MoralEngineRunner(engines={"Relationship Probe": RelationshipProbeEngine()})
	context = load_legacy_case("tell_a_lie")
	first = runner.run_engines("changed", context)
	context.trust_impact.relationships_affected.append("not-a-relationship")  # type: ignore[arg-type]
	with pytest.raises(ValueError, match="relationships_affected"):
		runner.run_engines("changed", context)
	assert first["Relationship Probe"]["value_obj"] is not None


def test_changing_selection_or_registration_invalidates_the_plan() -> None:
	runner = MoralEngineRunner(
		engines={"Utility Probe": UtilityProbeEngine(), "Trust Probe": TrustProbeEngine()}
	)
	runner.select(["Utility Probe"])
	assert set(runner.run_engines("x", load_legacy_case("trolley_switch"))) == {"Utility Probe"}
	runner.select(["Trust Probe"])
	assert set(runner.run_engines("x", load_legacy_case("trolley_switch"))) == {"Trust Probe"}
	runner.register_engine("Extra", ExtraLegacyEngine())
	assert set(runner.run_engines("x", load_legacy_case("trolley_switch"))) == {"Trust Probe"}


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
	runner.run_engines("transient", load_legacy_case("trolley_switch"))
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
