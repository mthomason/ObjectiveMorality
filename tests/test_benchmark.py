# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The benchmark harness measures; it does not assert timing or memory goals."""

from __future__ import annotations

import inspect
from dataclasses import asdict, fields
from pathlib import Path

from morals import ProofStatus
from morals.adapters.engine_adapter import EngineAnalysisStatus
from morals.computation import BudgetUsage
from scripts import benchmark


def _source() -> str:
	return Path(benchmark.__file__).read_text(encoding="utf-8")


def test_the_future_workload_placeholder_and_its_string_are_gone() -> None:
	source = _source()
	assert "_future_workloads" not in source
	assert "future_workloads" not in source
	assert "not_available" not in source
	assert "sufficiency_analysis" not in source
	assert "0.6 readiness report" not in source


def test_benchmark_document_schema_is_two() -> None:
	assert benchmark.BENCHMARK_SCHEMA_VERSION == "2"


def test_required_analysis_workloads_exist_in_order() -> None:
	expected = (
		benchmark.SCAN_WORKLOAD_NAMES
		+ benchmark.RELEVANCE_WORKLOAD_NAMES
		+ benchmark.REASON_WORKLOAD_NAMES
		+ benchmark.PERMISSIVE_WORKLOAD_NAMES
		+ benchmark.MINIMAX_WORKLOAD_NAMES
		+ (benchmark.EXPECTED_COST_WORKLOAD_NAME,)
		+ benchmark.PROFILE_WORKLOAD_NAMES
		+ benchmark.SYMBOLIC_WORKLOAD_NAMES
		+ benchmark.UNSUPPORTED_WORKLOAD_NAMES
		+ benchmark.END_TO_END_WORKLOAD_NAMES
	)
	actual = tuple(workload.name for workload in benchmark._analysis_workloads())
	assert actual == expected


def test_document_import_and_prior_workload_names_are_declared() -> None:
	assert benchmark.DOCUMENT_WORKLOAD_NAMES == (
		"document:sufficiency_canonical_five",
		"document:sufficiency_unsupported_rawlsian",
	)
	assert benchmark.COLD_IMPORT_WORKLOAD_NAME == "import:cold_morals_analysis"
	assert benchmark.PRIOR_MEMORY_WORKLOAD_NAMES == (
		"memory:correlated_prior_4096_construction_and_snapshot",
		"memory:factorized_prior_4096_construction_and_snapshot",
	)
	assert benchmark.PRIOR_BUDGET_WORKLOAD_NAMES == (
		"prior:correlated_4096_construction_and_snapshot",
		"prior:factorized_4096_construction_and_snapshot",
	)


def test_every_analysis_workload_has_a_budget_record() -> None:
	analysis_names = tuple(workload.name for workload in benchmark._analysis_workloads())
	budget_names = tuple(workload.name for workload in benchmark._budget_workloads())
	assert budget_names == analysis_names + benchmark.PRIOR_BUDGET_WORKLOAD_NAMES


def test_budget_record_shape_carries_every_pool_and_outcome() -> None:
	measurement = benchmark.BudgetMeasurement(
		name="tiny",
		usage=BudgetUsage(completions=3),
		terminated=False,
		termination_reason=None,
	)
	record = asdict(measurement)
	assert record["name"] == "tiny"
	assert record["usage"]["completions"] == 3
	assert set(record["usage"]) == {item.name for item in fields(BudgetUsage)}
	assert record["terminated"] is False
	assert record["termination_reason"] is None
	assert record["outcome"] == "completed"
	assert record["detail"] == ""


def test_build_document_has_no_threshold_or_baseline_parameter() -> None:
	parameters = inspect.signature(benchmark.build_document).parameters
	assert tuple(parameters) == ("repetitions",)


def test_schema_one_timing_names_still_compare() -> None:
	baseline = {
		"schema_version": "1",
		"timings": [
			{"name": "engine:Kantian", "median_ns": 100.0},
			{"name": "profile:fresh_runner:trolley_switch", "median_ns": 200.0},
		],
	}
	assert benchmark._baseline_medians(baseline) == {
		"engine:Kantian": 100.0,
		"profile:fresh_runner:trolley_switch": 200.0,
	}


def test_the_harness_makes_no_timing_or_memory_assertion() -> None:
	source = _source()
	assert "timing_threshold" not in source
	assert "memory_threshold" not in source
	# The harness records measurements; it contains no measurement assertion
	# statement and imports no test framework.
	assert "assert " not in source
	assert "import pytest" not in source


def test_the_canonical_workloads_do_not_use_the_retired_context_path() -> None:
	source = _source()
	# The restored presets are explicitly selected; the retired contexts are not.
	assert "research_preset" in source
	assert "MoralContext" not in source
	assert "consequences.net_utility" not in source
	assert "action_description" not in source
	assert "net_flourishing" not in source
	assert "cooperative_outcome.societal_trust_change" not in source
	assert "trust_impact.breach" not in source
	assert "AssessedCase.from_entries" in source


def test_benchmark_presets_are_explicit_labelled_and_sized() -> None:
	declarations = benchmark._declarations_for(benchmark.CANONICAL_FINITE_ENGINE_IDS)
	assert set(declarations) == set(benchmark.CANONICAL_FINITE_ENGINE_IDS)
	expected_sizes = {
		"kantian": 96,
		"aristotelian": 240,
		"buddhist": 576,
		"nietzschean": 2916,
		"rawlsian": 36,
	}
	for engine_id, preset in declarations.items():
		assert preset.engine_id == engine_id
		assert preset.strategy.value == "experimental_preset"
		assert "Experimental research preset" in preset.note
		assert preset.total_size() == expected_sizes[engine_id]


def test_analysis_workloads_run_and_record_an_outcome() -> None:
	for workload in benchmark._analysis_workloads():
		result = workload.run()
		assert isinstance(result.usage, BudgetUsage)
		assert result.outcome in {"completed", "terminated", "unsupported"}
		if result.terminated:
			assert result.termination_reason is not None
		else:
			assert result.termination_reason is None


def test_symbolic_workloads_record_an_unsupported_refusal() -> None:
	workloads = {workload.name: workload for workload in benchmark._analysis_workloads()}
	for name in benchmark.SYMBOLIC_WORKLOAD_NAMES:
		result = workloads[name].run()
		assert result.outcome == ProofStatus.UNSUPPORTED.value
		assert "audited symbolic fragment" in result.detail
		assert result.terminated is False


def test_unsupported_workloads_name_the_non_finite_leaf() -> None:
	expected_leaves = {
		benchmark.UNSUPPORTED_WORKLOAD_NAMES[0]: benchmark.RAWLSIAN_LEAST_ADVANTAGED_POSITION,
		benchmark.UNSUPPORTED_WORKLOAD_NAMES[1]: benchmark.CONTRACTUALIST_PRINCIPLE,
	}
	workloads = {workload.name: workload for workload in benchmark._analysis_workloads()}
	for name, leaf in expected_leaves.items():
		result = workloads[name].run()
		assert result.outcome == EngineAnalysisStatus.UNSUPPORTED.value
		assert result.detail == leaf
		assert result.terminated is False


def test_the_heaviest_engine_is_a_constructible_canonical_engine() -> None:
	heaviest = benchmark._heaviest_engine_id()
	assert heaviest in benchmark.CANONICAL_FINITE_ENGINE_IDS
	heaviest_product = benchmark._constructible_engine_product(heaviest)
	assert heaviest_product > 0
	for engine_id in benchmark.CANONICAL_FINITE_ENGINE_IDS:
		assert heaviest_product >= benchmark._constructible_engine_product(engine_id)
