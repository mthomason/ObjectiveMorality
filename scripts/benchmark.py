#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Measure the current engine with reproducible, machine-readable results.

This is a development tool, not a CI gate. It reports the median of a stated
number of repetitions, records the interpreter and machine, and keeps three
memory measurements distinct:

- net retained traced bytes (``tracemalloc`` current after minus before);
- peak traced bytes (``tracemalloc`` peak);
- net allocated blocks (``sys.getallocatedblocks`` after minus before).

The standard library does not expose total allocation volume directly, so this
tool does not claim to measure it. The synthetic conversion workloads are a
forward-looking microbenchmark of the planned assessment representation; they
are labeled synthetic and are not part of the engine. The contract and
assessment workloads measure the real 0.6 milestone 1 implementation.

Run from a checkout::

	python3 -m scripts.benchmark
	python3 -m scripts.benchmark --json research/benchmarks/baseline.json
	python3 -m scripts.benchmark --compare research/benchmarks/baseline.json

The committed baseline is machine-specific. Use it to compare a later run on
the same machine, not to promise equal timings elsewhere.
"""

import argparse
import gc
import json
import os
import platform
import statistics
import subprocess
import sys
import time
import tracemalloc
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Optional, Sequence

from morals import (
	AssessedCase,
	Assessment,
	AuditRecord,
	AuthorizationEvidence,
	AuthorizationStatus,
	BatchItem,
	Consequences,
	CooperativeOutcome,
	DutyType,
	ImpactSubject,
	IntegerRange,
	IntegerType,
	MoralContext,
	MoralEngine,
	MoralEngineRunner,
	PremiseDefinition,
	RelationshipType,
	Virtue,
	__version__,
	assessment_document_from_case,
	build_assessment_schema,
	build_audit_record,
	build_batch_document,
	build_case_schema,
	build_comparison_document,
	build_profile_result_document,
	build_sweep_document,
	builtin_engine_contract,
	builtin_engine_contracts,
	compose_engine_contracts,
	decide_release,
	load_assessment_document,
	load_bundled_case,
	replay_audit,
	sweepable_leaf_paths,
	validate_assessment_document,
	validate_assessment_for,
	validate_case,
)
from morals.cli.reporting import (
	render_engines,
	render_profile_result,
	render_requirements,
)
from morals.data.catalog import PUBLIC_CASES
from morals.philosophy.traditions import (
	AristotelianEngine,
	ContractualistEngine,
	EthicsOfCareEngine,
	KantianEngine,
	NietzscheanEngine,
	RawlsianEngine,
	RossianEngine,
	UtilitarianEngine,
)

ROOT = Path(__file__).resolve().parents[1]
BENCHMARK_SCHEMA_VERSION = "1"

# Cases chosen to exercise collection-heavy and branch-sensitive rules.
REPRESENTATIVE_CASES = (
	"trolley_switch",
	"trolley_fat_man",
	"tell_a_lie",
	"charitable_donation",
	"library_shift",
	"mass_surveillance",
	"pork_modern",
	"cook_warned",
)

ENGINE_CASES = {
	"Kantian": "trolley_switch",
	"Utilitarian": "trolley_switch",
	"Aristotelian": "charitable_donation",
	"Contractualist": "tell_a_lie",
	"Rossian": "tell_a_lie",
	"Nietzschean": "mass_surveillance",
	"Ethics of Care": "library_shift",
	"Rawlsian": "mass_surveillance",
}

ENGINES = (
	("Kantian", KantianEngine()),
	("Utilitarian", UtilitarianEngine()),
	("Aristotelian", AristotelianEngine()),
	("Contractualist", ContractualistEngine()),
	("Rossian", RossianEngine()),
	("Nietzschean", NietzscheanEngine()),
	("Ethics of Care", EthicsOfCareEngine()),
	("Rawlsian", RawlsianEngine()),
)


@dataclass(frozen=True)
class Timing:
	"""One median wall-clock measurement."""

	name: str
	median_ns: float
	min_ns: float
	max_ns: float
	stdev_ns: float
	repetitions: int
	iterations: int
	synthetic: bool = False
	detail: str = ""


@dataclass(frozen=True)
class Memory:
	"""Three distinct memory measurements for one workload."""

	name: str
	net_retained_bytes: int
	peak_traced_bytes: int
	net_allocated_blocks: int
	synthetic: bool = False


@dataclass(frozen=True)
class SyntheticAssessment:
	"""A local stand-in for the planned Assessment representation."""

	kind: str
	value: int


def _git(*args: str) -> Optional[str]:
	"""Return a git command's output, or None when git is unavailable."""
	try:
		completed = subprocess.run(
			["git", *args],
			cwd=ROOT,
			capture_output=True,
			text=True,
			check=True,
		)
	except (OSError, subprocess.CalledProcessError):
		return None
	return completed.stdout.strip()


def environment() -> dict[str, Any]:
	"""Record the interpreter, machine, package, and repository identity."""
	return {
		"python_version": platform.python_version(),
		"python_build": list(platform.python_build()),
		"python_implementation": platform.python_implementation(),
		"platform": platform.platform(),
		"machine": platform.machine(),
		"processor": platform.processor(),
		"cpu_count": os.cpu_count(),
		"package_version": __version__,
		"repository_revision": _git("rev-parse", "HEAD"),
		"repository_dirty": bool(_git("status", "--porcelain")),
		"timestamp_utc": datetime.now(timezone.utc).isoformat(),
		"measurement_method": (
			"median wall-clock over repetitions; tracemalloc net and peak bytes; "
			"sys.getallocatedblocks net blocks; total allocation volume not measured"
		),
	}


def measure(
	name: str,
	function: Callable[[], object],
	repetitions: int,
	iterations: int = 1,
	synthetic: bool = False,
	detail: str = "",
) -> Timing:
	"""Run a workload and return the median per-iteration wall-clock time."""
	if repetitions < 1:
		raise ValueError("repetitions must be at least 1")
	if iterations < 1:
		raise ValueError("iterations must be at least 1")

	function()  # Warm up imports, caches, and allocator state.
	samples: list[float] = []
	for _ in range(repetitions):
		start = time.perf_counter_ns()
		for _ in range(iterations):
			function()
		elapsed = time.perf_counter_ns() - start
		samples.append(elapsed / iterations)

	median = statistics.median(samples)
	return Timing(
		name=name,
		median_ns=median,
		min_ns=min(samples),
		max_ns=max(samples),
		stdev_ns=statistics.stdev(samples) if len(samples) > 1 else 0.0,
		repetitions=repetitions,
		iterations=iterations,
		synthetic=synthetic,
		detail=detail,
	)


def measure_memory(
	name: str,
	function: Callable[[], object],
	synthetic: bool = False,
) -> Memory:
	"""Measure net retained bytes, peak bytes, and net allocated blocks."""
	gc.collect()
	before_blocks = sys.getallocatedblocks()
	first_result = function()
	after_blocks = sys.getallocatedblocks()
	# Keep the result alive through the block measurement.
	_ = first_result

	tracemalloc.start()
	try:
		gc.collect()
		before_bytes, _ = tracemalloc.get_traced_memory()
		tracemalloc.reset_peak()
		second_result = function()
		current_bytes, peak_bytes = tracemalloc.get_traced_memory()
		_ = second_result
	finally:
		tracemalloc.stop()

	return Memory(
		name=name,
		net_retained_bytes=current_bytes - before_bytes,
		peak_traced_bytes=peak_bytes,
		net_allocated_blocks=after_blocks - before_blocks,
		synthetic=synthetic,
	)


def _engine_workload(
	engine: MoralEngine[Any, Any], context: MoralContext, name: str
) -> Callable[[], object]:
	"""Return a zero-argument complete-context engine evaluation."""

	def run() -> object:
		return engine.evaluate(name, context)

	return run


def _view_workload(engine: MoralEngine[Any, Any], context: MoralContext) -> Callable[[], object]:
	"""Return a zero-argument projection into the engine's typed premise view."""
	contract = engine.contract
	if contract is None:
		raise AssertionError("A benchmark engine must declare a contract")

	def run() -> object:
		return contract.premise_from_context(context)

	return run


def _view_evaluation_workload(
	engine: MoralEngine[Any, Any], premises: object, name: str
) -> Callable[[], object]:
	"""Return a zero-argument decision-rule evaluation with a prepared view."""

	def run() -> object:
		return engine.evaluate_case(name, premises)

	return run


def _profile_workload(context: MoralContext, name: str) -> Callable[[], object]:
	"""Return a zero-argument fresh-runner profile evaluation."""

	def run() -> object:
		return MoralEngineRunner().run_engines(name, context)

	return run


def _reused_profile_workload(
	runner: MoralEngineRunner, context: MoralContext, name: str
) -> Callable[[], object]:
	"""Return a zero-argument evaluation on an existing runner."""

	def run() -> object:
		return runner.run_engines(name, context)

	return run


def _run_case_workload(
	runner: MoralEngineRunner, case: AssessedCase, name: str
) -> Callable[[], object]:
	"""Return a zero-argument status-aware evaluation of an assessed case."""

	def run() -> object:
		return runner.run_case(name, case)

	return run


def _discard_custom_definitions(count: int = 500) -> Callable[[], object]:
	"""Return a workload that creates and drops many distinct definitions."""

	def run() -> object:
		for index in range(count):
			definition = PremiseDefinition(
				key=f"custom.cache_probe_{index}",
				title="Cache lifetime probe",
				description="A temporary definition.",
				semantics="A probe for signature-cache retention.",
				semantics_id=f"custom.cache_probe_{index}.v1",
				owner="cache_probe",
				value_type=IntegerType(),
				domain_note="Any integer.",
			)
			definition.compatibility_signature()
			definition._machine_signature()
		return None

	return run


def _synthetic_assessments(count: int = 18) -> list[SyntheticAssessment]:
	return [SyntheticAssessment("EXACT", index) for index in range(count)]


def _synthetic_one_conversion() -> list[SyntheticAssessment]:
	return _synthetic_assessments()


def _synthetic_eight_conversions() -> None:
	for _ in range(8):
		_synthetic_assessments()


def _contexts() -> dict[str, MoralContext]:
	return {name: load_bundled_case(name) for name in REPRESENTATIVE_CASES}


def _partial_case() -> AssessedCase:
	"""Build a representative partial assessment with collection values."""
	return AssessedCase.from_entries(
		"benchmark_partial",
		{
			"action_description": Assessment.exact("A benchmark action."),
			"universalized_result.self_collapse": Assessment.exact(False),
			"cooperative_outcome.societal_trust_change": Assessment.constrained(
				IntegerRange(maximum=-1)
			),
			"trust_impact.relationships_affected": Assessment.exact(
				(RelationshipType.FRIEND_FRIEND, RelationshipType.SPOUSE_SPOUSE)
			),
			"agent.virtues": Assessment.exact((Virtue.LOYALTY,)),
			"duty_assessment.duties_upheld": Assessment.exact((DutyType.FIDELITY,)),
			"duty_assessment.duties_violated": Assessment.inapplicable("No Rossian duty framing."),
			"consequences.individual_impact": Assessment.exact({ImpactSubject.FRIEND: 2}),
		},
	)


def _timings(repetitions: int) -> list[Timing]:
	contexts = _contexts()
	primary = contexts["trolley_switch"]
	primary_dict = primary.to_dict()
	serialized = json.dumps(primary_dict)
	loaded = json.loads(serialized)
	comparison_right = contexts["trolley_fat_man"]
	batch_items: list[BatchItem] = [
		{"label": name, "source": name, "context": load_bundled_case(name)} for name in PUBLIC_CASES
	]
	sweep_values = list(range(-20, 21))

	timings: list[Timing] = [
		measure("context:empty", lambda: MoralContext(), repetitions, 1000),
		measure("context:load_case", lambda: load_bundled_case("trolley_switch"), repetitions, 100),
		measure("context:to_dict", primary.to_dict, repetitions, 1000),
		measure(
			"context:from_dict",
			lambda: MoralContext.from_dict(primary_dict),
			repetitions,
			500,
		),
		measure("validation:validate_case", lambda: validate_case(primary_dict), repetitions, 50),
		measure("schema:build_case_schema", build_case_schema, repetitions, 50),
		measure("schema:sweepable_leaf_paths", sweepable_leaf_paths, repetitions, 50),
		measure("json:dumps", lambda: json.dumps(primary_dict), repetitions, 500),
		measure("json:loads", lambda: json.loads(serialized), repetitions, 500),
		measure(
			"json:from_loaded_dict",
			lambda: MoralContext.from_dict(loaded),
			repetitions,
			500,
		),
		measure(
			"json:full_round_trip",
			lambda: MoralContext.from_dict(json.loads(json.dumps(primary_dict))),
			repetitions,
			500,
		),
	]

	for engine_name, engine in ENGINES:
		case_name = ENGINE_CASES[engine_name]
		context = contexts[case_name]
		contract = engine.contract
		if contract is None:
			raise AssertionError("A benchmark engine must declare a contract")
		premises = contract.premise_from_context(context)
		timings.append(
			measure(
				f"engine:{engine_name}",
				_engine_workload(engine, context, case_name),
				repetitions,
				1000,
				detail="complete-context projection plus decision rule",
			)
		)
		timings.append(
			measure(
				f"view:project:{engine_name}",
				_view_workload(engine, context),
				repetitions,
				1000,
			)
		)
		timings.append(
			measure(
				f"view:evaluate_case:{engine_name}",
				_view_evaluation_workload(engine, premises, case_name),
				repetitions,
				1000,
			)
		)

	for case_name in REPRESENTATIVE_CASES:
		context = contexts[case_name]
		timings.append(
			measure(
				f"profile:fresh_runner:{case_name}",
				_profile_workload(context, case_name),
				repetitions,
				100,
			)
		)

	timings.extend(
		[
			measure("runner:cold_default", lambda: MoralEngineRunner(), repetitions, 50),
			measure(
				"runner:cold_single_rawlsian",
				lambda: MoralEngineRunner(select=["rawlsian"]),
				repetitions,
				50,
			),
		]
	)
	selection_runner = MoralEngineRunner()
	timings.append(
		measure(
			"runner:select_single_rawlsian",
			lambda: selection_runner.select(["rawlsian"]),
			repetitions,
			100,
		)
	)

	reused = MoralEngineRunner()
	for case_name in REPRESENTATIVE_CASES:
		timings.append(
			measure(
				f"profile:reused_runner:{case_name}",
				_reused_profile_workload(reused, contexts[case_name], case_name),
				repetitions,
				100,
			)
		)

	# This context triggers the Utilitarian-Rawlsian tension. The runner now
	# replaces its log at the start of every run, so the detail stays constant.
	log_context = MoralContext(
		action_description="Took a private benefit while eroding public trust.",
		consequences=Consequences(net_flourishing=10, net_utility=10),
		cooperative_outcome=CooperativeOutcome(stable=True, societal_trust_change=-1),
	)
	log_runner = MoralEngineRunner()
	scoped_log = measure(
		"profile:reused_runner:scoped_log",
		lambda: log_runner.run_engines("log_probe", log_context),
		repetitions,
		100,
	)
	timings.append(
		replace(
			scoped_log,
			detail=f"log entries after measurement: {len(log_runner.consistency_log)}",
		)
	)

	single_runner = MoralEngineRunner(select=["rawlsian"])
	timings.append(
		measure(
			"profile:selected_single_rawlsian:mass_surveillance",
			_reused_profile_workload(
				single_runner, contexts["mass_surveillance"], "mass_surveillance"
			),
			repetitions,
			500,
		)
	)
	three_runner = MoralEngineRunner(select=["kantian", "contractualist", "rawlsian"])
	timings.append(
		measure(
			"profile:selected_three:tell_a_lie",
			_reused_profile_workload(three_runner, contexts["tell_a_lie"], "tell_a_lie"),
			repetitions,
			200,
		)
	)

	complete_case = AssessedCase.from_context(primary, label="trolley_switch")
	timings.extend(
		[
			measure(
				"run_case:complete_default",
				_run_case_workload(reused, complete_case, "trolley_switch"),
				repetitions,
				100,
			),
			measure(
				"run_case:partial_default",
				_run_case_workload(reused, _partial_case(), "partial"),
				repetitions,
				200,
			),
		]
	)

	partial_case = _partial_case()
	partial_document = assessment_document_from_case(partial_case)
	complete_case = AssessedCase.from_context(primary)
	complete_document = assessment_document_from_case(complete_case)
	complete_profile_result = MoralEngineRunner().run_case("trolley_switch", complete_case)
	selected_runner = MoralEngineRunner(select=["kantian", "ethics_of_care", "rawlsian"])
	partial_profile_result = selected_runner.run_case("partial", partial_case)
	requirements_profile = MoralEngineRunner(select=["aristotelian", "ethics_of_care"]).profile
	all_contracts = builtin_engine_contracts()
	shared_pair = (
		builtin_engine_contract("utilitarian"),
		builtin_engine_contract("aristotelian"),
	)
	audit_evidence = AuthorizationEvidence(
		AuthorizationStatus.VERIFIED_AUTHORIZED, "benchmark-access-list", "benchmark-subject"
	)
	selected_audit_results = MoralEngineRunner(select=["kantian", "rawlsian"]).run_engines(
		"benchmark_audit", primary
	)
	selected_audit = build_audit_record(
		"benchmark_audit",
		"2026-12-07T00:00:00Z",
		primary,
		selected_audit_results,
		audit_evidence,
		decide_release(audit_evidence),
		["kantian", "rawlsian"],
	)
	saved_audit = AuditRecord.from_json(
		str(ROOT / "docs" / "assets" / "examples" / "report_audit.json")
	)

	timings.extend(
		[
			measure(
				"analysis:comparison",
				lambda: build_comparison_document("left", primary, "right", comparison_right),
				max(1, repetitions // 2),
				1,
			),
			measure(
				"analysis:comparison_selected_2",
				lambda: build_comparison_document(
					"left", primary, "right", comparison_right, ["kantian", "rawlsian"]
				),
				max(1, repetitions // 2),
				1,
			),
			measure(
				"analysis:sweep_41_points",
				lambda: build_sweep_document(
					"trolley_switch",
					primary,
					"consequences.net_utility",
					sweep_values,
				),
				max(1, repetitions // 2),
				1,
			),
			measure(
				"analysis:sweep_41_points_selected_utilitarian",
				lambda: build_sweep_document(
					"trolley_switch",
					primary,
					"consequences.net_utility",
					sweep_values,
					["utilitarian"],
				),
				max(1, repetitions // 2),
				1,
			),
			measure(
				"analysis:batch_14_public_cases",
				lambda: build_batch_document(batch_items),
				max(1, repetitions // 2),
				1,
			),
			measure(
				"analysis:batch_14_public_cases_selected_2",
				lambda: build_batch_document(batch_items, ["kantian", "rawlsian"]),
				max(1, repetitions // 2),
				1,
			),
			measure(
				"audit:replay_v1",
				lambda: replay_audit(saved_audit),
				max(1, repetitions // 2),
				1,
			),
			measure(
				"audit:replay_selected_v2",
				lambda: replay_audit(selected_audit),
				max(1, repetitions // 2),
				1,
			),
			measure(
				"contract:compose_all_builtin",
				lambda: compose_engine_contracts(all_contracts),
				repetitions,
				200,
			),
			measure(
				"contract:compose_shared_pair",
				lambda: compose_engine_contracts(shared_pair),
				repetitions,
				500,
			),
			measure(
				"cache:create_discard_500_custom_definitions",
				_discard_custom_definitions(500),
				3,
				1,
			),
			measure(
				"assessment:from_context",
				lambda: AssessedCase.from_context(primary),
				repetitions,
				100,
			),
			measure(
				"assessment:from_context_collection",
				lambda: AssessedCase.from_context(contexts["tell_a_lie"]),
				repetitions,
				100,
			),
			measure(
				"assessment:from_entries",
				_partial_case,
				repetitions,
				200,
			),
			measure(
				"assessment:to_document",
				lambda: assessment_document_from_case(partial_case),
				repetitions,
				500,
			),
			measure(
				"assessment:load_document",
				lambda: load_assessment_document(partial_document),
				repetitions,
				100,
			),
			measure(
				"assessment:validate_document",
				lambda: validate_assessment_document(partial_document),
				repetitions,
				50,
			),
			measure(
				"assessment:validate_complete_document",
				lambda: validate_assessment_document(complete_document),
				repetitions,
				20,
			),
			measure(
				"assessment:validate_for_rawlsian",
				lambda: validate_assessment_for(partial_document, ["rawlsian"]),
				repetitions,
				50,
			),
			measure(
				"assessment:validate_for_three",
				lambda: validate_assessment_for(
					partial_document,
					["kantian", "ethics_of_care", "rawlsian"],
				),
				repetitions,
				50,
			),
			measure(
				"document:profile_complete",
				lambda: build_profile_result_document(complete_profile_result),
				repetitions,
				200,
			),
			measure(
				"document:profile_partial",
				lambda: build_profile_result_document(partial_profile_result),
				repetitions,
				200,
			),
			measure(
				"cli:engines_json",
				lambda: render_engines("json"),
				repetitions,
				50,
			),
			measure(
				"cli:requirements_json",
				lambda: render_requirements(requirements_profile, "json"),
				repetitions,
				50,
			),
			measure(
				"cli:render_profile_text",
				lambda: render_profile_result(partial_profile_result, "text"),
				repetitions,
				200,
			),
			measure(
				"cli:render_profile_markdown",
				lambda: render_profile_result(partial_profile_result, "markdown"),
				repetitions,
				200,
			),
			measure(
				"schema:build_assessment_schema",
				build_assessment_schema,
				repetitions,
				50,
			),
			measure(
				"synthetic:one_conversion_18_assessments",
				_synthetic_one_conversion,
				repetitions,
				200,
				synthetic=True,
			),
			measure(
				"synthetic:eight_conversions_18_assessments",
				_synthetic_eight_conversions,
				repetitions,
				50,
				synthetic=True,
			),
		]
	)
	return timings


def _memory() -> list[Memory]:
	context = load_bundled_case("trolley_switch")
	complete_case = AssessedCase.from_context(context)
	complete_document = assessment_document_from_case(complete_case)
	complete_profile_result = MoralEngineRunner().run_case("trolley_switch", complete_case)
	partial_profile_result = MoralEngineRunner(
		select=["kantian", "ethics_of_care", "rawlsian"]
	).run_case("partial", _partial_case())
	reused = MoralEngineRunner()
	return [
		measure_memory(
			"profile:one_full_run",
			lambda: MoralEngineRunner().run_engines("trolley_switch", context),
		),
		measure_memory("runner:cold_default", lambda: MoralEngineRunner()),
		measure_memory(
			"profile:reused_runner:one_run",
			lambda: reused.run_engines("trolley_switch", context),
		),
		measure_memory(
			"run_case:complete_default",
			lambda: reused.run_case("trolley_switch", complete_case),
		),
		measure_memory(
			"assessment:from_context",
			lambda: AssessedCase.from_context(context),
		),
		measure_memory(
			"view:project:rossian",
			lambda: builtin_engine_contract("rossian").premise_from_context(context),
		),
		measure_memory("assessment:from_entries", _partial_case),
		measure_memory(
			"assessment:validate_complete_document",
			lambda: validate_assessment_document(complete_document),
		),
		measure_memory(
			"document:profile_complete",
			lambda: build_profile_result_document(complete_profile_result),
		),
		measure_memory(
			"document:profile_partial",
			lambda: build_profile_result_document(partial_profile_result),
		),
		measure_memory(
			"cache:create_discard_500_custom_definitions",
			_discard_custom_definitions(500),
		),
		measure_memory(
			"synthetic:one_conversion_18_assessments",
			_synthetic_one_conversion,
			synthetic=True,
		),
		measure_memory(
			"synthetic:eight_conversions_18_assessments",
			_synthetic_eight_conversions,
			synthetic=True,
		),
	]


def _future_workloads() -> list[dict[str, str]]:
	"""Name the architectural workloads this baseline cannot measure yet."""
	return [
		{
			"name": "sufficiency_analysis",
			"status": "not_available",
			"reason": "0.7 research. The 0.6 readiness report is not a sufficiency computation.",
		},
	]


def build_document(repetitions: int) -> dict[str, Any]:
	"""Build the complete machine-readable benchmark document."""
	return {
		"schema_version": BENCHMARK_SCHEMA_VERSION,
		"kind": "benchmark-baseline",
		"environment": environment(),
		"parameters": {
			"repetitions": repetitions,
			"timing": "median per-iteration wall-clock",
			"memory": "net retained traced bytes, peak traced bytes, net allocated blocks",
		},
		"timings": [asdict(timing) for timing in _timings(repetitions)],
		"memory": [asdict(memory) for memory in _memory()],
		"future_workloads": _future_workloads(),
	}


def _print_environment(document: dict[str, Any]) -> None:
	environment_data = document["environment"]
	print("Environment")
	print("-" * 78)
	for key, value in environment_data.items():
		print(f"{key:28s} {value}")
	print()


def _print_timings(document: dict[str, Any], baseline: Optional[dict[str, Any]]) -> None:
	baseline_medians: dict[str, float] = {}
	if baseline is not None:
		for timing in baseline.get("timings", []):
			baseline_medians[timing["name"]] = timing["median_ns"]

	print("Timings (median per operation)")
	print("-" * 78)
	header = f"{'workload':48s} {'median':>10s} {'stdev':>10s}"
	if baseline is not None:
		header += f" {'ratio':>8s}"
	print(header)
	for timing in document["timings"]:
		line = (
			f"{timing['name']:48s} "
			f"{timing['median_ns'] / 1000:10.2f} "
			f"{timing['stdev_ns'] / 1000:10.2f}"
		)
		if baseline is not None:
			previous = baseline_medians.get(timing["name"])
			if previous:
				line += f" {timing['median_ns'] / previous:8.2f}"
			else:
				line += f" {'-':>8s}"
		if timing.get("synthetic"):
			line += "  (synthetic)"
		print(line)
		if timing.get("detail"):
			print(f"    {timing['detail']}")
	print("Times are microseconds per operation.\n")


def _print_memory(document: dict[str, Any]) -> None:
	print("Memory (distinct measurements, not total allocation volume)")
	print("-" * 78)
	print(f"{'workload':48s} {'net_bytes':>10s} {'peak_bytes':>11s} {'net_blocks':>11s}")
	for memory in document["memory"]:
		line = (
			f"{memory['name']:48s} "
			f"{memory['net_retained_bytes']:10d} "
			f"{memory['peak_traced_bytes']:11d} "
			f"{memory['net_allocated_blocks']:11d}"
		)
		if memory.get("synthetic"):
			line += "  (synthetic)"
		print(line)
	print()


def _print_future_workloads(document: dict[str, Any]) -> None:
	print("Future architectural workloads (not measured in this baseline)")
	print("-" * 78)
	for workload in document["future_workloads"]:
		print(f"{workload['name']}: {workload['reason']}")
	print()


def _write_json(document: dict[str, Any], path: Path) -> None:
	path.parent.mkdir(parents=True, exist_ok=True)
	path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


def _load_baseline(path: Path) -> dict[str, Any]:
	data = json.loads(path.read_text(encoding="utf-8"))
	if not isinstance(data, dict):
		raise ValueError(f"{path} does not contain a benchmark document")
	return data


def main(argv: Optional[Sequence[str]] = None) -> int:
	parser = argparse.ArgumentParser(
		prog="python3 -m scripts.benchmark",
		description="Measure the engine and write a reproducible benchmark baseline.",
	)
	parser.add_argument(
		"--repeats",
		type=int,
		default=7,
		help="Number of timing repetitions (default: 7).",
	)
	parser.add_argument(
		"--json",
		metavar="PATH",
		help="Write the machine-readable document to PATH.",
	)
	parser.add_argument(
		"--compare",
		metavar="PATH",
		help="Compare this run with a previously saved benchmark document.",
	)
	args = parser.parse_args(argv)
	if args.repeats < 1:
		parser.error("--repeats must be at least 1")

	baseline = _load_baseline(Path(args.compare)) if args.compare else None
	document = build_document(args.repeats)
	_print_environment(document)
	_print_timings(document, baseline)
	_print_memory(document)
	_print_future_workloads(document)
	if args.json:
		_write_json(document, Path(args.json))
		print(f"Wrote {args.json}")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
