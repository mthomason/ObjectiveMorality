# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Selection invariance over representative subsets of the canonical profile.

The first-pass test enumerated all 2^8 - 1 subsets. That is not viable for the
28-engine canonical profile, and the exhaustive product adds no guarantee the
components do not already provide: every engine's decision is computed from the
same assessed case, independently of which other engines are selected. This
module checks the property directly:

* every engine, selected alone, produces the same decision it produces inside a
  representative sample of larger profiles;
* a subset's decisions follow canonical registry order and contain exactly the
  selected engines; and
* a partial case leaves the same engines undetermined whether they run alone or
  together.
"""

from legacy_cases import load_legacy_case

from morals import (
	DEFAULT_ENGINE_REGISTRY,
	AssessedCase,
	Assessment,
	BooleanType,
	DecisionStatus,
	EngineDecision,
	EnumType,
	IntegerType,
	ListType,
	MappingType,
	MoralEngineRunner,
	PremiseDefinition,
	TextType,
)

ENGINE_IDS = tuple(item.contract.engine_id for item in DEFAULT_ENGINE_REGISTRY)

# A deterministic, non-exhaustive sample: every singleton, adjacent pairs, the
# historical eight-engine prefix, a broad cross-section, and the full profile.
REPRESENTATIVE_SUBSETS: tuple[tuple[str, ...], ...] = (
	tuple((engine_id,) for engine_id in ENGINE_IDS)
	+ tuple(ENGINE_IDS[index : index + 2] for index in range(len(ENGINE_IDS) - 1))
	+ (ENGINE_IDS[:8], ENGINE_IDS[::2], ENGINE_IDS[1::2], ENGINE_IDS[-8:], ENGINE_IDS)
)


def _value_for(definition: object) -> object:
	value_type = getattr(definition, "value_type")
	if isinstance(value_type, BooleanType):
		return False
	if isinstance(value_type, IntegerType):
		return 0
	if isinstance(value_type, TextType):
		return "a stated fact"
	if isinstance(value_type, EnumType):
		return next(iter(value_type.enum_type))
	if isinstance(value_type, ListType):
		return ()
	if isinstance(value_type, MappingType):
		return {}
	raise AssertionError(f"Unhandled value type {value_type!r}")


def _rich_case() -> AssessedCase:
	"""Build one assessed case that supplies every canonical binding."""
	entries: dict[str, Assessment] = {}
	definitions: list[PremiseDefinition] = []
	seen: set[str] = set()
	for registration in DEFAULT_ENGINE_REGISTRY:
		for binding in registration.contract.bindings:
			definition = binding.definition
			if definition.key in seen:
				continue
			seen.add(definition.key)
			definitions.append(definition)
			entries[definition.key] = Assessment.exact(_value_for(definition))
	return AssessedCase.from_entries("rich", entries, definitions)


def _cases() -> tuple[tuple[str, str, AssessedCase], ...]:
	rich = _rich_case()
	return (
		(rich.label, rich.label, rich),
		(
			"trolley_switch",
			"trolley_switch",
			AssessedCase.from_context(load_legacy_case("trolley_switch"), label="trolley_switch"),
		),
	)


def _signature(decision: EngineDecision) -> tuple[str, str, str]:
	value_name = "" if decision.value is None else decision.value.name
	return (decision.engine_id, decision.status.name, value_name)


def test_representative_subsets_are_nonempty_and_cover_every_engine() -> None:
	assert len(ENGINE_IDS) == 28
	assert len(REPRESENTATIVE_SUBSETS) < 2 ** len(ENGINE_IDS) - 1
	assert len(set(REPRESENTATIVE_SUBSETS)) == len(REPRESENTATIVE_SUBSETS)
	covered = {engine_id for subset in REPRESENTATIVE_SUBSETS for engine_id in subset}
	assert covered == set(ENGINE_IDS)
	for subset in REPRESENTATIVE_SUBSETS:
		assert subset
		assert tuple(engine_id for engine_id in ENGINE_IDS if engine_id in subset) == subset


def test_each_engine_decision_is_invariant_across_representative_profiles() -> None:
	singletons: dict[str, dict[str, tuple[str, str, str]]] = {}
	for engine_id in ENGINE_IDS:
		singletons[engine_id] = {}
		runner = MoralEngineRunner(select=[engine_id])
		for label, action, case in _cases():
			result = runner.run_case(action, case)
			singletons[engine_id][label] = _signature(result.decision(engine_id))

	for subset in REPRESENTATIVE_SUBSETS:
		runner = MoralEngineRunner(select=list(subset))
		assert runner.selected_engine_ids == subset
		for label, action, case in _cases():
			result = runner.run_case(action, case)
			assert tuple(decision.engine_id for decision in result.decisions) == subset
			for decision in result.decisions:
				assert _signature(decision) == singletons[decision.engine_id][label], (
					subset,
					label,
					decision.engine_id,
				)


def test_partial_case_undetermined_sets_are_invariant_across_profiles() -> None:
	label, action, case = _cases()[1]
	full = MoralEngineRunner().run_case(action, case)
	undetermined = {
		decision.engine_id
		for decision in full.decisions
		if decision.status is DecisionStatus.UNDETERMINED
	}
	# The version-1 complete context only supplies the care engine's premises.
	assert undetermined == set(ENGINE_IDS) - {"ethics_of_care"}

	for subset in REPRESENTATIVE_SUBSETS:
		runner = MoralEngineRunner(select=list(subset))
		result = runner.run_case(action, case)
		actual = {
			decision.engine_id
			for decision in result.decisions
			if decision.status is DecisionStatus.UNDETERMINED
		}
		assert actual == undetermined & set(subset)
