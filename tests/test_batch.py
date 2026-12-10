# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Batch evaluation: keyed cases, grouping, distributions, and failures."""

from __future__ import annotations

import json
from dataclasses import replace

from morals import (
	BATCH_KEYED_SCHEMA_VERSION,
	AssessedCase,
	Assessment,
	BooleanType,
	ComplaintReasonableness,
	ComplaintStanding,
	EnumType,
	IntegerType,
	KantianMotive,
	ListType,
	MappingType,
	MoralEngineRunner,
	PremiseDefinition,
	TextType,
	build_keyed_batch_document,
	builtin_engine_contract,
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


def _rich_case(label: str) -> AssessedCase:
	"""Build one assessed case that supplies every canonical binding."""
	entries: dict[str, Assessment] = {}
	definitions: list[PremiseDefinition] = []
	seen: set[str] = set()
	for registration in __import__(
		"morals.philosophy.registry", fromlist=["DEFAULT_ENGINE_REGISTRY"]
	).DEFAULT_ENGINE_REGISTRY:
		for binding in registration.contract.bindings:
			definition = binding.definition
			if definition.key in seen:
				continue
			seen.add(definition.key)
			definitions.append(definition)
			entries[definition.key] = Assessment.exact(_value_for(definition))
	return AssessedCase.from_entries(label, entries, definitions)


def _diverging_case(label: str) -> AssessedCase:
	definitions = (
		builtin_engine_contract("kantian").may_read
		+ builtin_engine_contract("contractualist").may_read
	)
	return AssessedCase.from_entries(
		label,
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


def test_batch_document_shape_and_input_order() -> None:
	document = build_keyed_batch_document(
		[_rich_case("first"), _rich_case("second")],
		MoralEngineRunner(),
		sources=["a.json", "b.json"],
	)
	assert document["schema_version"] == BATCH_KEYED_SCHEMA_VERSION
	assert document["document"] == "keyed-batch"
	assert [case["index"] for case in document["cases"]] == [0, 1]
	assert [case["name"] for case in document["cases"]] == ["first", "second"]
	assert [case["source"] for case in document["cases"]] == ["a.json", "b.json"]
	assert all(case["status"] == "determined" for case in document["cases"])
	assert document["summary"]["total_cases"] == 2
	assert document["summary"]["evaluated"] == 2
	assert document["summary"]["errors"] == 0


def test_mixed_ok_and_error_items_keep_every_failure() -> None:
	document = build_keyed_batch_document(
		[
			_rich_case("good"),
			{"label": "bad", "source": "bad.json", "errors": ["missing field"]},
		],
		MoralEngineRunner(),
		sources=["good.json", "bad.json"],
	)
	assert [case["status"] for case in document["cases"]] == ["determined", "error"]
	assert document["summary"]["evaluated"] == 1
	assert document["summary"]["errors"] == 1
	assert "case" not in document["cases"][1]
	assert document["cases"][1]["errors"] == ["missing field"]


def test_evaluation_failure_is_recorded_and_others_continue() -> None:
	kantian = builtin_engine_contract("kantian")
	conflicting = replace(kantian.may_read[0], version="999")
	broken = AssessedCase.from_entries(
		"broken",
		{"kantian.maxim_fails_conception": Assessment.exact(False)},
		[conflicting],
	)
	document = build_keyed_batch_document(
		[broken, _rich_case("ok")],
		MoralEngineRunner(select=["kantian"]),
	)
	assert document["cases"][0]["status"] == "error"
	assert "could not evaluate" in document["cases"][0]["errors"][0]
	assert "case" in document["cases"][0]
	assert document["cases"][1]["status"] == "determined"
	assert document["summary"]["evaluated"] == 1
	assert document["summary"]["errors"] == 1


def test_distribution_invariants_are_group_scoped() -> None:
	document = build_keyed_batch_document(
		[_rich_case("same"), _rich_case("same")],
		MoralEngineRunner(select=["kantian", "ethics_of_care"]),
	)
	group = document["groups"][0]
	assert group["evaluated"] == 2
	for counts in group["verdict_distributions"].values():
		assert sum(counts.values()) == group["evaluated"]
	for counts in group["core_distributions"].values():
		assert list(counts) == ["GOOD", "BAD", "NEUTRAL"]
		assert sum(counts.values()) == group["evaluated"]
	assert group["aggregation_scope"] == "same_declared_profile_and_evaluand_only"
	assert document["summary"]["verdict_distributions_scope"] == "grouped_not_pooled"


def test_cases_group_by_declared_profile_and_evaluand() -> None:
	document = build_keyed_batch_document(
		[_rich_case("first"), _rich_case("first"), _rich_case("second")],
		MoralEngineRunner(select=["kantian"]),
	)
	assert len(document["groups"]) == 2
	assert document["groups"][0]["case_indices"] == [0, 1]
	assert document["groups"][1]["case_indices"] == [2]
	assert document["summary"]["groups"] == 2


def test_duplicate_labels_stay_unambiguous() -> None:
	document = build_keyed_batch_document(
		[_rich_case("same"), _rich_case("same")],
		MoralEngineRunner(select=["kantian"]),
		sources=["a.json", "b.json"],
	)
	assert [case["index"] for case in document["cases"]] == [0, 1]
	assert [case["source"] for case in document["cases"]] == ["a.json", "b.json"]
	assert document["groups"][0]["case_indices"] == [0, 1]


def test_consistency_is_deduplicated_in_first_seen_order() -> None:
	document = build_keyed_batch_document(
		[_diverging_case("same"), _diverging_case("same")],
		MoralEngineRunner(select=["kantian", "contractualist"]),
	)
	assert len(document["consistency"]) == 1
	assert "Kantian-Contractualist divergence" in document["consistency"][0]


def test_batch_is_deterministic() -> None:
	items = [_rich_case("first"), _rich_case("second")]
	runner = MoralEngineRunner(select=["kantian"])
	first = json.dumps(build_keyed_batch_document(items, runner))
	second = json.dumps(build_keyed_batch_document(items, runner))
	assert first == second


def test_empty_batch_is_rejected() -> None:
	import pytest

	with pytest.raises(ValueError):
		build_keyed_batch_document([], MoralEngineRunner())


def test_zero_evaluated_cases_gives_empty_distributions() -> None:
	document = build_keyed_batch_document(
		[{"label": "bad", "source": "bad", "errors": ["x"]}],
		MoralEngineRunner(),
	)
	summary = document["summary"]
	assert summary["evaluated"] == 0
	assert summary["errors"] == 1
	assert summary["groups"] == 0
	assert document["groups"] == []
	assert document["consistency"] == []
