# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The default registry, custom registration, and identity isolation."""

from dataclasses import replace
from typing import Any

import pytest

from morals import (
	DEFAULT_ENGINE_REGISTRY,
	KANTIAN_CONTRACT,
	PREMISE_SOCIETAL_TRUST_CHANGE,
	CorrectedKantianEngine,
	EngineContract,
	EngineRegistrationError,
	KantianMoralValue,
	MoralContext,
	MoralEngine,
	MoralEngineRunner,
	PremiseBinding,
	PremiseContractConflict,
	RawlsianMoralValue,
	default_engine_registrations,
)

# The canonical 0.8 profile: one implementation per tradition, in profile order.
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
CANONICAL_NAMES = (
	"Kantian",
	"Utilitarian",
	"Aristotelian",
	"Contractualist",
	"Rossian",
	"Nietzschean",
	"Ethics of Care",
	"Rawlsian",
	"Buddhist",
	"Confucian",
	"Mohist",
	"Natural Law",
	"Stoic",
	"Ubuntu",
	"Divine Command (Adams)",
	"Existentialist (Beauvoir/Sartre)",
	"Islamic (Ashʿarī)",
	"Jewish (Maimonidean)",
	"Bhagavad Gītā (Nishkama Karma)",
	"Jain (Ahimsa)",
	"Daoist (Wuwei/Ziran)",
	"Pragmatist (Dewey)",
	"Capabilities (Nussbaum)",
	"Rights (Hohfeldian)",
	"Discourse Ethics (Habermas)",
	"Sentimentalism (Humean)",
	"Environmental (Leopold)",
	"Epicurean",
)


class LegacyPermissibleEngine(MoralEngine[MoralContext, Any]):
	"""A legacy engine that implements only evaluate()."""

	def evaluate(self, action: str, context: MoralContext) -> Any:
		return KantianMoralValue.PERMISSIBLE


def _canonical_definition(engine_id: str) -> Any:
	for registration in DEFAULT_ENGINE_REGISTRY:
		if registration.contract.engine_id == engine_id:
			return registration.contract.bindings[0].definition
	raise KeyError(engine_id)


def _typed_engine(
	engine_id: str, display_name: str, version: str = "1"
) -> type[MoralEngine[Any, Any]]:
	definition = replace(PREMISE_SOCIETAL_TRUST_CHANGE, version=version)
	typed_contract = EngineContract(
		engine_id=engine_id,
		display_name=display_name,
		version="1",
		verdict_type=RawlsianMoralValue,
		premise_type=_trust_view(),
		bindings=(
			PremiseBinding(
				definition,
				"societal_trust_change",
				"A trust probe.",
			),
		),
	)

	class TypedProbeEngine(MoralEngine[Any, RawlsianMoralValue]):
		contract = typed_contract

		def evaluate_case(self, action: str, premises: Any) -> RawlsianMoralValue:
			if premises.societal_trust_change < 0:
				return RawlsianMoralValue.UNJUST
			return RawlsianMoralValue.JUST

	return TypedProbeEngine


def _trust_view() -> type:
	from dataclasses import dataclass

	@dataclass(frozen=True)
	class TrustView:
		societal_trust_change: int

	return TrustView


def test_default_registry_is_ordered_immutable_and_descriptive() -> None:
	assert default_engine_registrations() is DEFAULT_ENGINE_REGISTRY
	assert tuple(item.contract.engine_id for item in DEFAULT_ENGINE_REGISTRY) == CANONICAL_IDS
	assert tuple(item.contract.display_name for item in DEFAULT_ENGINE_REGISTRY) == CANONICAL_NAMES
	assert all(item.canonical for item in DEFAULT_ENGINE_REGISTRY)
	assert isinstance(DEFAULT_ENGINE_REGISTRY, tuple)


def test_canonical_registry_has_one_engine_per_tradition() -> None:
	assert len(DEFAULT_ENGINE_REGISTRY) == 28
	ids = tuple(item.contract.engine_id for item in DEFAULT_ENGINE_REGISTRY)
	names = tuple(item.contract.display_name for item in DEFAULT_ENGINE_REGISTRY)
	assert len(set(ids)) == len(ids)
	assert len(set(names)) == len(names)
	# No first-pass implementation is registered twice under a second identity.
	implementations = tuple(item.implementation_id for item in DEFAULT_ENGINE_REGISTRY)
	assert len(set(implementations)) == len(implementations)
	for item in DEFAULT_ENGINE_REGISTRY:
		assert item.contract.premise_type is not None, item.contract.engine_id


def test_each_runner_owns_its_canonical_instances() -> None:
	first = MoralEngineRunner()
	second = MoralEngineRunner()
	for name in CANONICAL_NAMES:
		assert first.engines[name] is not second.engines[name]
	assert list(first.engines) == list(CANONICAL_NAMES)


def test_registry_mappings_are_read_only() -> None:
	with pytest.raises(TypeError):
		MoralEngineRunner.engines["Kantian"] = LegacyPermissibleEngine()  # type: ignore[index]
	runner = MoralEngineRunner()
	with pytest.raises(TypeError):
		runner.engines["Kantian"] = LegacyPermissibleEngine()  # type: ignore[index]


def test_legacy_engine_registration_describes_all_v1_leaves() -> None:
	runner = MoralEngineRunner()
	runner.register_engine("Custom", LegacyPermissibleEngine())
	assert "Custom" in runner.engines
	assert "custom" in runner.selected_engine_ids
	registration = runner.registrations[-1]
	assert not registration.canonical
	assert registration.contract.premise_type is None
	assert len(registration.contract.bindings) == 18
	assert registration.implementation_id.endswith("LegacyPermissibleEngine")


def test_a_custom_registry_can_supply_a_canonical_instance() -> None:
	runner = MoralEngineRunner({"Kantian": CorrectedKantianEngine()})
	assert runner.selected_engine_ids == ("kantian",)
	assert runner.registrations[0].canonical

	class KantianSubclass(CorrectedKantianEngine):
		pass

	with pytest.raises(EngineRegistrationError, match="canonical identity"):
		MoralEngineRunner({"Kantian": KantianSubclass()})


def test_registration_does_not_mutate_the_default_registry() -> None:
	runner = MoralEngineRunner()
	runner.register_engine("Custom", LegacyPermissibleEngine())
	other = MoralEngineRunner()
	assert "Custom" not in other.engines
	assert "Custom" not in MoralEngineRunner.engines


def test_custom_engine_cannot_reuse_a_canonical_display_name() -> None:
	runner = MoralEngineRunner()
	with pytest.raises(EngineRegistrationError, match="already registered"):
		runner.register_engine("Kantian", LegacyPermissibleEngine())


def test_custom_engine_cannot_reuse_a_canonical_id() -> None:
	fake_contract = EngineContract(
		engine_id="kantian",
		display_name="Fake Kantian",
		version="1",
		verdict_type=KantianMoralValue,
		premise_type=KANTIAN_CONTRACT.premise_type,
		bindings=KANTIAN_CONTRACT.bindings,
	)

	class FakeKantianEngine(MoralEngine[Any, KantianMoralValue]):
		contract = fake_contract

		def evaluate_case(self, action: str, premises: Any) -> KantianMoralValue:
			return KantianMoralValue.PERMISSIBLE

	runner = MoralEngineRunner()
	with pytest.raises(EngineRegistrationError, match="canonical identity"):
		runner.register_engine("Fake Kantian", FakeKantianEngine())


def test_a_legacy_engine_cannot_take_a_canonical_identity() -> None:
	runner = MoralEngineRunner()
	with pytest.raises(EngineRegistrationError, match="canonical identity"):
		runner.register_engine("rawlsian", LegacyPermissibleEngine())
	with pytest.raises(EngineRegistrationError, match="canonical identity"):
		MoralEngineRunner(engines={"rawlsian": LegacyPermissibleEngine()})
	with pytest.raises(EngineRegistrationError, match="reserved canonical identity"):
		runner.register_engine("Rawlsian!", LegacyPermissibleEngine())


def test_duplicate_custom_ids_and_names_are_rejected() -> None:
	first = MoralEngineRunner()
	first.register_engine("Twin One", _typed_engine("twin", "Twin One")())
	second = _typed_engine("twin", "Twin Two")()
	with pytest.raises(EngineRegistrationError, match="already registered"):
		first.register_engine("Twin Two", second)

	duplicate_name = MoralEngineRunner()
	engine = _typed_engine("other", "Repeated")()
	duplicate_name.register_engine("Repeated", engine)
	with pytest.raises(EngineRegistrationError, match="already registered"):
		duplicate_name.register_engine("Repeated", engine)


def test_a_contract_without_evaluate_case_is_rejected() -> None:
	class DeclaredButNotImplemented(MoralEngine[Any, RawlsianMoralValue]):
		contract = EngineContract(
			engine_id="declared_only",
			display_name="Declared Only",
			version="1",
			verdict_type=RawlsianMoralValue,
			premise_type=_trust_view(),
			bindings=(
				PremiseBinding(
					PREMISE_SOCIETAL_TRUST_CHANGE,
					"societal_trust_change",
					"A trust probe.",
				),
			),
		)

	runner = MoralEngineRunner()
	with pytest.raises(EngineRegistrationError, match="evaluate_case"):
		runner.register_engine("Declared Only", DeclaredButNotImplemented())


def test_an_engine_with_no_rule_is_rejected() -> None:
	class NoRuleEngine(MoralEngine[Any, Any]):
		pass

	runner = MoralEngineRunner()
	with pytest.raises(EngineRegistrationError, match="evaluate"):
		runner.register_engine("No Rule", NoRuleEngine())


def test_contract_display_name_must_match_the_registered_name() -> None:
	runner = MoralEngineRunner()
	with pytest.raises(EngineRegistrationError, match="display name"):
		runner.register_engine("Different Name", _typed_engine("probe", "Probe")())


def _conflicting_engine() -> tuple[type[MoralEngine[Any, Any]], Any]:
	"""Build an engine that redefines a canonical premise with version 2."""
	from dataclasses import dataclass

	canonical = _canonical_definition("kantian")
	definition = replace(canonical, version="2")

	@dataclass(frozen=True)
	class ConflictPremises:
		maxim_fails_conception: bool

	conflict_contract = EngineContract(
		engine_id="conflict",
		display_name="Conflict",
		version="1",
		verdict_type=KantianMoralValue,
		premise_type=ConflictPremises,
		bindings=(
			PremiseBinding(
				definition,
				"maxim_fails_conception",
				"A deliberately incompatible reading.",
			),
		),
	)

	class ConflictEngine(MoralEngine[Any, KantianMoralValue]):
		contract = conflict_contract

		def evaluate_case(self, action: str, premises: Any) -> KantianMoralValue:
			return KantianMoralValue.PERMISSIBLE

	return ConflictEngine, conflict_contract


def test_conflicting_registration_is_atomic() -> None:
	runner = MoralEngineRunner()
	before_engines = dict(runner.engines)
	before_ids = runner.selected_engine_ids
	engine_type, _contract = _conflicting_engine()
	with pytest.raises(PremiseContractConflict):
		runner.register_engine("Conflict", engine_type())
	assert dict(runner.engines) == before_engines
	assert runner.selected_engine_ids == before_ids
	assert "Conflict" not in runner.engines


def test_unselected_conflicting_engine_can_register_but_cannot_be_selected() -> None:
	runner = MoralEngineRunner(select=["kantian"])
	engine_type, _contract = _conflicting_engine()
	runner.register_engine("Conflict", engine_type())
	assert runner.selected_engine_ids == ("kantian",)
	with pytest.raises(PremiseContractConflict):
		runner.select(["kantian", "conflict"])
	assert runner.selected_engine_ids == ("kantian",)
	assert runner.profile.engine_ids == ("kantian",)
