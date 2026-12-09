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

The 0.7 sufficiency workloads measure preset-domain scans, relevance, greedy
reasons, permissive sets, minimax and expected-cost acquisition,
selected profiles, symbolic threshold proofs, document serialization, cold
import, the correlated-prior memory gate, and end-to-end analyses on one shared
ledger. The ``budgets`` section records each workload's deterministic cumulative
``BudgetUsage`` and completion count from one fresh default-budget ledger. These
are operation counts and measurements, never CI assertions.

Run from a checkout::

	python3 -m scripts.benchmark
	python3 -m scripts.benchmark --json research/benchmarks/baseline.json
	python3 -m scripts.benchmark --compare research/benchmarks/baseline.json

The committed baseline is machine-specific. Use it to compare a later run on
the same machine, not to promise equal timings elsewhere.
"""

import argparse
import gc
import itertools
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
from typing import Any, Callable, Mapping, Optional, Sequence, Tuple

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
	RelationshipImpact,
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
from morals.adapters.declared_domains import FiniteDomainSource, research_preset
from morals.adapters.engine_adapter import EngineAnalysisStatus, build_engine_analysis
from morals.adapters.profile import build_profile_analysis
from morals.adapters.sufficiency import SufficiencyAnalysis, analyze_sufficiency
from morals.adapters.sufficiency_document import build_sufficiency_document
from morals.cli.reporting import (
	render_engines,
	render_profile_result,
	render_requirements,
)
from morals.computation import (
	BudgetLedger,
	BudgetUsage,
	CorrelatedPrior,
	CostModel,
	DeclaredDomain,
	FactorizedPrior,
	Prior,
	UniformPrior,
	UnitCostModel,
	function_classifier,
)

# The exact prior snapshot is operation-local and has no public constructor. The
# benchmark measures that same code path; this development script is not part of
# the package's compatibility surface.
from morals.computation.acquisition import _snapshot_prior
from morals.data.catalog import PUBLIC_CASES
from morals.philosophy.registry import EngineRegistration, default_engine_registrations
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
BENCHMARK_SCHEMA_VERSION = "2"

SUFFICIENCY_ENGINE_IDS = (
	"kantian",
	"contractualist",
	"rawlsian",
	"utilitarian",
	"aristotelian",
	"rossian",
	"nietzschean",
	"ethics_of_care",
)

_SELF_COLLAPSE = "universalized_result.self_collapse"
_RAWLSIAN_TRUST = "cooperative_outcome.societal_trust_change"
_BREACH = "trust_impact.breach"

# Workload names are stable because a --compare baseline is matched by name.
SCAN_WORKLOAD_NAMES = (
	"scan:rawlsian",
	"scan:contractualist",
	"scan:utilitarian",
	"scan:rossian",
	"scan:care",
)
RELEVANCE_WORKLOAD_NAMES = (
	"relevance:rossian",
	"relevance:care",
)
REASON_WORKLOAD_NAMES = (
	"reasons:rawlsian",
	"reasons:contractualist",
	"reasons:care",
)
PERMISSIVE_WORKLOAD_NAMES = (
	"permissive:rawlsian_trust",
	"permissive:kantian_self_collapse",
)
MINIMAX_WORKLOAD_NAMES = (
	"minimax:kantian",
	"minimax:utilitarian",
)
EXPECTED_COST_WORKLOAD_NAME = "expected_cost:utilitarian"
PROFILE_WORKLOAD_NAMES = (
	"profile:rawlsian_contractualist",
	"profile:all8_presets",
)
SYMBOLIC_WORKLOAD_NAMES = (
	"symbolic:rawlsian_threshold",
	"symbolic:contractualist_breach",
)
END_TO_END_WORKLOAD_NAMES = (
	"analysis:e2e_selected_rawlsian_contractualist",
	"analysis:e2e_heaviest_single_engine",
	"analysis:e2e_all8_preset_scan_relevance",
	"analysis:e2e_all8_preset_with_minimax",
)
DOCUMENT_WORKLOAD_NAMES = (
	"document:sufficiency_all8",
	"document:sufficiency_symbolic_profile",
)
COLD_IMPORT_WORKLOAD_NAME = "import:cold_morals_analysis"
PRIOR_MEMORY_WORKLOAD_NAMES = (
	"memory:correlated_prior_4096_construction_and_snapshot",
	"memory:factorized_prior_4096_construction_and_snapshot",
)
PRIOR_BUDGET_WORKLOAD_NAMES = (
	"prior:correlated_4096_construction_and_snapshot",
	"prior:factorized_4096_construction_and_snapshot",
)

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


@dataclass(frozen=True)
class WorkloadResult:
	"""The deterministic outcome of one analysis workload on one fresh ledger."""

	usage: BudgetUsage
	terminated: bool = False
	termination_reason: Optional[str] = None


@dataclass(frozen=True)
class BudgetMeasurement:
	"""One workload's cumulative budget usage; measurements are never asserted."""

	name: str
	usage: BudgetUsage
	terminated: bool
	termination_reason: Optional[str]


@dataclass(frozen=True)
class MeasuredWorkload:
	"""A named analysis workload and its timing repetition policy."""

	name: str
	run: Callable[[], WorkloadResult]
	detail: str = ""
	repetition_divisor: int = 1


@dataclass(frozen=True)
class PriorSnapshotResult:
	"""A retained prior, exact snapshot, and the validation charges they cost."""

	prior: object
	snapshot: object
	usage: BudgetUsage
	terminated: bool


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


def _sufficiency_case(entries: Mapping[str, Assessment]) -> AssessedCase:
	"""Return a fresh assessed case for one sufficiency workload."""
	return AssessedCase.from_entries("benchmark_sufficiency", entries)


def _preset_declarations(engine_ids: Sequence[str]) -> dict[str, FiniteDomainSource]:
	"""Return fresh labelled research presets for the selected engines."""
	return {engine_id: research_preset(engine_id) for engine_id in engine_ids}


def _registration_for(engine_id: str) -> EngineRegistration:
	"""Return the canonical default registration for one engine ID."""
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise KeyError(engine_id)


def _workload_from_analysis(result: SufficiencyAnalysis) -> WorkloadResult:
	"""Project one retained analysis onto its deterministic budget record."""
	return WorkloadResult(
		usage=result.budget_usage,
		terminated=result.terminated,
		termination_reason=result.termination_reason,
	)


def _workload_from_ledger(ledger: BudgetLedger) -> WorkloadResult:
	"""Project one cumulative ledger onto its deterministic budget record."""
	termination = ledger.termination
	return WorkloadResult(
		usage=ledger.usage(),
		terminated=ledger.terminated,
		termination_reason=None if termination is None else termination.pool.value,
	)


def _engine_operation_workload(
	engine_id: str,
	*,
	include_relevance: bool,
) -> Callable[[], WorkloadResult]:
	"""Return a fresh preset-domain scan, optionally followed by relevance.

	The analysis is constructed on the same ledger as the scan and relevance
	operation, so the recorded usage includes construction, validation, scan, and
	relevance charges. Acquisition is deliberately not part of this section: the
	end-to-end workloads measure the full orchestration.
	"""

	def run() -> WorkloadResult:
		ledger = BudgetLedger()
		analysis = build_engine_analysis(
			_registration_for(engine_id),
			"benchmark_scan",
			_sufficiency_case({}),
			declaration=research_preset(engine_id),
			ledger=ledger,
		)
		analysis.run_scan()
		if include_relevance:
			analysis.run_relevance()
		return _workload_from_ledger(ledger)

	return run


def _all8_scan_relevance_workload() -> WorkloadResult:
	"""Measure all-eight construction, scans, and relevance on one ledger.

	The public ``analyze_sufficiency`` orchestration always includes its
	acquisition step, so this required workload calls the same profile
	construction, scan, and relevance operations directly to measure them
	without acquisition. The separate ``analysis:e2e_all8_preset_with_minimax``
	workload measures the full public orchestration, including the preflight and
	any honest acquisition skip or stop.
	"""
	ledger = BudgetLedger()
	registrations = tuple(_registration_for(engine_id) for engine_id in SUFFICIENCY_ENGINE_IDS)
	profile = build_profile_analysis(
		registrations,
		"benchmark sufficiency action",
		_sufficiency_case({}),
		declarations=_preset_declarations(SUFFICIENCY_ENGINE_IDS),
		ledger=ledger,
	)
	for analysis in profile.analyses:
		if analysis.status is not EngineAnalysisStatus.SUPPORTED:
			continue
		analysis.run_scan()
		if ledger.terminated:
			break
		analysis.run_relevance()
		if ledger.terminated:
			break
	return _workload_from_ledger(ledger)


def _analysis_workload(
	engine_ids: Sequence[str],
	case_factory: Callable[[], AssessedCase],
	*,
	declarations: Optional[Callable[[], Mapping[str, FiniteDomainSource]]] = None,
	include_reasons: bool = False,
	permissive_leaves: Sequence[str] = (),
	prior: Optional[Prior] = None,
	cost_model: Optional[CostModel] = None,
) -> Callable[[], WorkloadResult]:
	"""Return one fresh ``analyze_sufficiency`` operation on the default budget."""

	def run() -> WorkloadResult:
		declaration_map = declarations() if declarations is not None else None
		result = analyze_sufficiency(
			"benchmark sufficiency action",
			case_factory(),
			engine_ids,
			declarations=declaration_map,
			include_reasons=include_reasons,
			permissive_leaves=permissive_leaves,
			prior=prior,
			cost_model=cost_model,
		)
		return _workload_from_analysis(result)

	return run


def _preset_product(engine_id: str) -> int:
	"""Return the declared completion count of one research preset."""
	preset = research_preset(engine_id)
	product = 1
	for leaf in preset.leaves:
		size = preset.size_for(leaf)
		if size is None:
			raise ValueError(f"{engine_id}: preset leaf {leaf!r} has no declared size")
		product *= size
	return product


def _heaviest_engine_id() -> str:
	"""Return the engine with the largest research-preset completion product."""
	return max(
		SUFFICIENCY_ENGINE_IDS, key=lambda engine_id: (_preset_product(engine_id), engine_id)
	)


def _rawlsian_reason_case() -> AssessedCase:
	return _sufficiency_case({_RAWLSIAN_TRUST: Assessment.exact(-1)})


def _contractualist_reason_case() -> AssessedCase:
	return _sufficiency_case(
		{
			_BREACH: Assessment.exact(True),
			_RAWLSIAN_TRUST: Assessment.exact(-1),
		}
	)


def _care_reason_case() -> AssessedCase:
	return _sufficiency_case(
		{
			"action_description": Assessment.exact("an action that shows care"),
			"trust_impact.impact_type": Assessment.exact((RelationshipImpact.NURTURES,)),
			"trust_impact.relationships_affected": Assessment.exact(
				(RelationshipType.FRIEND_FRIEND,)
			),
			"consequences.individual_impact": Assessment.exact({ImpactSubject.CHILD: 1}),
			"consequences.net_flourishing": Assessment.exact(1),
		}
	)


def _rawlsian_symbolic_case() -> AssessedCase:
	return _sufficiency_case({_RAWLSIAN_TRUST: Assessment.constrained(IntegerRange(maximum=-1))})


def _contractualist_symbolic_case() -> AssessedCase:
	return _sufficiency_case({_BREACH: Assessment.exact(True)})


def _symbolic_profile_case() -> AssessedCase:
	return _sufficiency_case(
		{
			_RAWLSIAN_TRUST: Assessment.constrained(IntegerRange(maximum=-1)),
			_BREACH: Assessment.exact(True),
		}
	)


def _selected_pair_case() -> AssessedCase:
	return _sufficiency_case(
		{
			_BREACH: Assessment.exact(True),
			_RAWLSIAN_TRUST: Assessment.exact(-1),
		}
	)


def _analysis_workloads() -> tuple[MeasuredWorkload, ...]:
	"""Return every required sufficiency workload, in display order."""
	workloads: list[MeasuredWorkload] = []

	for engine_id in ("rawlsian", "contractualist", "utilitarian", "rossian", "ethics_of_care"):
		workloads.append(
			MeasuredWorkload(
				name=f"scan:{_short_engine_name(engine_id)}",
				run=_engine_operation_workload(engine_id, include_relevance=False),
				detail="construction, validation, and exhaustive preset-domain scan",
				repetition_divisor=7 if engine_id == "rossian" else 2,
			)
		)
	for engine_id in ("rossian", "ethics_of_care"):
		workloads.append(
			MeasuredWorkload(
				name=f"relevance:{_short_engine_name(engine_id)}",
				run=_engine_operation_workload(engine_id, include_relevance=True),
				detail="preset-domain scan plus three-valued relevance",
				repetition_divisor=7 if engine_id == "rossian" else 2,
			)
		)

	workloads.extend(
		[
			MeasuredWorkload(
				name="reasons:rawlsian",
				run=_analysis_workload(
					("rawlsian",),
					_rawlsian_reason_case,
					declarations=lambda: _preset_declarations(("rawlsian",)),
					include_reasons=True,
				),
				detail="greedy point reasons over the Rawlsian preset",
			),
			MeasuredWorkload(
				name="reasons:contractualist",
				run=_analysis_workload(
					("contractualist",),
					_contractualist_reason_case,
					declarations=lambda: _preset_declarations(("contractualist",)),
					include_reasons=True,
				),
				detail="greedy point reasons over the Contractualist preset",
			),
			MeasuredWorkload(
				name="reasons:care",
				run=_analysis_workload(
					("ethics_of_care",),
					_care_reason_case,
					declarations=lambda: _preset_declarations(("ethics_of_care",)),
					include_reasons=True,
				),
				detail="greedy established-constraint reasons over the Care preset",
			),
			MeasuredWorkload(
				name="permissive:rawlsian_trust",
				run=_analysis_workload(
					("rawlsian",),
					lambda: _sufficiency_case({}),
					declarations=lambda: _preset_declarations(("rawlsian",)),
					permissive_leaves=(_RAWLSIAN_TRUST,),
				),
				detail="permissive set for the Rawlsian trust leaf",
			),
			MeasuredWorkload(
				name="permissive:kantian_self_collapse",
				run=_analysis_workload(
					("kantian",),
					lambda: _sufficiency_case({}),
					declarations=lambda: _preset_declarations(("kantian",)),
					permissive_leaves=(_SELF_COLLAPSE,),
				),
				detail="permissive set for the Kantian self-collapse leaf",
			),
			MeasuredWorkload(
				name="minimax:kantian",
				run=_analysis_workload(
					("kantian",),
					lambda: _sufficiency_case({}),
					declarations=lambda: _preset_declarations(("kantian",)),
				),
				detail="model-free minimax acquisition over the Kantian preset",
			),
			MeasuredWorkload(
				name="minimax:utilitarian",
				run=_analysis_workload(
					("utilitarian",),
					lambda: _sufficiency_case({}),
					declarations=lambda: _preset_declarations(("utilitarian",)),
				),
				detail="model-free minimax acquisition over the Utilitarian preset",
			),
			MeasuredWorkload(
				name=EXPECTED_COST_WORKLOAD_NAME,
				run=_analysis_workload(
					("utilitarian",),
					lambda: _sufficiency_case({}),
					declarations=lambda: _preset_declarations(("utilitarian",)),
					prior=UniformPrior(),
					cost_model=UnitCostModel(),
				),
				detail="explicit UniformPrior and UnitCostModel, one engine",
			),
			MeasuredWorkload(
				name="profile:rawlsian_contractualist",
				run=_analysis_workload(
					("rawlsian", "contractualist"),
					lambda: _sufficiency_case({}),
					declarations=lambda: _preset_declarations(("rawlsian", "contractualist")),
				),
				detail="two-engine common-domain profile determination",
			),
			MeasuredWorkload(
				name="profile:all8_presets",
				run=_analysis_workload(
					SUFFICIENCY_ENGINE_IDS,
					lambda: _sufficiency_case({}),
					declarations=lambda: _preset_declarations(SUFFICIENCY_ENGINE_IDS),
				),
				detail="all-eight preset profile determination",
				repetition_divisor=7,
			),
			MeasuredWorkload(
				name="symbolic:rawlsian_threshold",
				run=_analysis_workload(
					("rawlsian",),
					_rawlsian_symbolic_case,
				),
				detail="symbolic threshold t <= -1 with no finite declaration",
			),
			MeasuredWorkload(
				name="symbolic:contractualist_breach",
				run=_analysis_workload(
					("contractualist",),
					_contractualist_symbolic_case,
				),
				detail="symbolic breach proof with no finite declaration",
			),
			MeasuredWorkload(
				name="analysis:e2e_selected_rawlsian_contractualist",
				run=_analysis_workload(
					("rawlsian", "contractualist"),
					_selected_pair_case,
					declarations=lambda: _preset_declarations(("rawlsian", "contractualist")),
					include_reasons=True,
					permissive_leaves=(_RAWLSIAN_TRUST,),
				),
				detail="one shared ledger: two engines, reasons, permissive sets, profile",
			),
			MeasuredWorkload(
				name="analysis:e2e_heaviest_single_engine",
				run=_analysis_workload(
					(_heaviest_engine_id(),),
					lambda: _sufficiency_case({}),
					declarations=lambda: _preset_declarations((_heaviest_engine_id(),)),
				),
				detail=(
					"one shared ledger: "
					f"{_heaviest_engine_id()} preset, the largest completion product"
				),
				repetition_divisor=7,
			),
			MeasuredWorkload(
				name="analysis:e2e_all8_preset_scan_relevance",
				run=_all8_scan_relevance_workload,
				detail=(
					"required: one shared ledger for all-eight construction, scans, and "
					"relevance; the public acquisition step is excluded"
				),
				repetition_divisor=7,
			),
			MeasuredWorkload(
				name="analysis:e2e_all8_preset_with_minimax",
				run=_analysis_workload(
					SUFFICIENCY_ENGINE_IDS,
					lambda: _sufficiency_case({}),
					declarations=lambda: _preset_declarations(SUFFICIENCY_ENGINE_IDS),
				),
				detail=(
					"diagnostic: the full public analyze includes minimax; it may "
					"preflight-skip or hard-stop under the frozen defaults and is not a "
					"completion promise"
				),
				repetition_divisor=7,
			),
		]
	)
	return tuple(workloads)


def _short_engine_name(engine_id: str) -> str:
	"""Return the workload-name spelling for one engine ID."""
	if engine_id == "ethics_of_care":
		return "care"
	return engine_id


def _document_build_analyses() -> Tuple[SufficiencyAnalysis, SufficiencyAnalysis]:
	"""Build the two representative analyses the document workloads serialize."""
	all_eight = analyze_sufficiency(
		"benchmark sufficiency action",
		_sufficiency_case({}),
		SUFFICIENCY_ENGINE_IDS,
		declarations=_preset_declarations(SUFFICIENCY_ENGINE_IDS),
	)
	symbolic_profile = analyze_sufficiency(
		"benchmark symbolic profile action",
		_symbolic_profile_case(),
		("rawlsian", "contractualist"),
	)
	return all_eight, symbolic_profile


def _cold_import() -> None:
	"""Import the public package and the analysis surface in a fresh subprocess."""
	environment = dict(os.environ)
	environment["PYTHONPATH"] = str(ROOT)
	subprocess.run(
		[
			sys.executable,
			"-c",
			"import morals; import morals.adapters.sufficiency; "
			"import morals.adapters.sufficiency_document",
		],
		cwd=ROOT,
		env=environment,
		capture_output=True,
		check=True,
	)


_CORRELATED_LEAF_COUNT = 12
_CORRELATED_LEAVES = tuple(
	f"benchmark.correlated_leaf_{index}" for index in range(_CORRELATED_LEAF_COUNT)
)
_CORRELATED_DOMAIN = DeclaredDomain({leaf: (False, True) for leaf in _CORRELATED_LEAVES})
_CORRELATED_CLASSIFIER = function_classifier(
	"benchmark_correlated_prior",
	_CORRELATED_LEAVES,
	lambda assignment: "YES",
)
_CORRELATED_ASSIGNMENTS = tuple(
	dict(zip(_CORRELATED_LEAVES, values))
	for values in itertools.product((False, True), repeat=_CORRELATED_LEAF_COUNT)
)


def _correlated_prior_workload() -> PriorSnapshotResult:
	"""Construct a 4096-entry correlated prior and its exact snapshot."""
	ledger = BudgetLedger()
	prior = CorrelatedPrior.from_assignments(
		((assignment, 1) for assignment in _CORRELATED_ASSIGNMENTS),
		_CORRELATED_LEAVES,
	)
	snapshot, _info = _snapshot_prior(prior, _CORRELATED_CLASSIFIER, _CORRELATED_DOMAIN, ledger)
	return PriorSnapshotResult(
		prior=prior,
		snapshot=snapshot,
		usage=ledger.usage(),
		terminated=ledger.terminated,
	)


def _factorized_prior_workload() -> PriorSnapshotResult:
	"""Construct the factorized counterpart over the same 4096 completions."""
	ledger = BudgetLedger()
	prior = FactorizedPrior.from_values({leaf: {False: 1, True: 1} for leaf in _CORRELATED_LEAVES})
	snapshot, _info = _snapshot_prior(prior, _CORRELATED_CLASSIFIER, _CORRELATED_DOMAIN, ledger)
	return PriorSnapshotResult(
		prior=prior,
		snapshot=snapshot,
		usage=ledger.usage(),
		terminated=ledger.terminated,
	)


def _prior_budget_workload(
	name: str,
	workload: Callable[[], PriorSnapshotResult],
) -> MeasuredWorkload:
	"""Wrap one prior-snapshot workload as a budget-only measurement."""

	def run() -> WorkloadResult:
		result = workload()
		return WorkloadResult(
			usage=result.usage,
			terminated=result.terminated,
			termination_reason=None,
		)

	return MeasuredWorkload(name=name, run=run, detail="exact prior construction and snapshot")


def _prior_budget_workloads() -> tuple[MeasuredWorkload, ...]:
	return (
		_prior_budget_workload(PRIOR_BUDGET_WORKLOAD_NAMES[0], _correlated_prior_workload),
		_prior_budget_workload(PRIOR_BUDGET_WORKLOAD_NAMES[1], _factorized_prior_workload),
	)


def _budget_workloads() -> tuple[MeasuredWorkload, ...]:
	"""Return every workload with a deterministic ledger measurement."""
	return _analysis_workloads() + _prior_budget_workloads()


def _baseline_medians(baseline: Optional[dict[str, Any]]) -> dict[str, float]:
	"""Return timing medians by name, including from a schema-1 baseline."""
	medians: dict[str, float] = {}
	if baseline is None:
		return medians
	for timing in baseline.get("timings", []):
		medians[timing["name"]] = timing["median_ns"]
	return medians


def _timings(
	repetitions: int,
	document_analyses: Tuple[SufficiencyAnalysis, SufficiencyAnalysis],
) -> list[Timing]:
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

	# 0.7 sufficiency workloads. Each call builds fresh inputs and a fresh default
	# ledger; the budget section repeats each one once for deterministic counts.
	for workload in _analysis_workloads():
		workload_repetitions = max(1, repetitions // workload.repetition_divisor)
		timings.append(
			measure(
				workload.name,
				workload.run,
				workload_repetitions,
				1,
				detail=workload.detail,
			)
		)

	timings.append(
		measure(
			COLD_IMPORT_WORKLOAD_NAME,
			_cold_import,
			max(1, repetitions // 2),
			1,
			detail="fresh interpreter importing the public package and analysis surface",
		)
	)

	all_eight_analysis, symbolic_profile_analysis = document_analyses
	timings.extend(
		[
			measure(
				DOCUMENT_WORKLOAD_NAMES[0],
				lambda: build_sufficiency_document(all_eight_analysis),
				repetitions,
				20,
				detail="serialize the all-eight sufficiency document",
			),
			measure(
				DOCUMENT_WORKLOAD_NAMES[1],
				lambda: build_sufficiency_document(symbolic_profile_analysis),
				repetitions,
				50,
				detail="serialize the symbolic profile sufficiency document",
			),
		]
	)
	return timings


def _memory(
	document_analyses: Tuple[SufficiencyAnalysis, SufficiencyAnalysis],
) -> list[Memory]:
	context = load_bundled_case("trolley_switch")
	complete_case = AssessedCase.from_context(context)
	complete_document = assessment_document_from_case(complete_case)
	complete_profile_result = MoralEngineRunner().run_case("trolley_switch", complete_case)
	partial_profile_result = MoralEngineRunner(
		select=["kantian", "ethics_of_care", "rawlsian"]
	).run_case("partial", _partial_case())
	reused = MoralEngineRunner()
	all_eight_analysis, symbolic_profile_analysis = document_analyses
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
		measure_memory(
			DOCUMENT_WORKLOAD_NAMES[0],
			lambda: build_sufficiency_document(all_eight_analysis),
		),
		measure_memory(
			DOCUMENT_WORKLOAD_NAMES[1],
			lambda: build_sufficiency_document(symbolic_profile_analysis),
		),
		measure_memory(
			PRIOR_MEMORY_WORKLOAD_NAMES[0],
			_correlated_prior_workload,
		),
		measure_memory(
			PRIOR_MEMORY_WORKLOAD_NAMES[1],
			_factorized_prior_workload,
		),
	]


def _budgets() -> list[BudgetMeasurement]:
	"""Run each workload once on a fresh default ledger and record its usage.

	The counts are deterministic operation counts, not elapsed time or memory
	bytes. No workload is compared with a threshold; the section documents the
	measured cumulative demand that the frozen ``ResourceBudget`` defaults cover.
	"""
	measurements: list[BudgetMeasurement] = []
	for workload in _budget_workloads():
		result = workload.run()
		measurements.append(
			BudgetMeasurement(
				name=workload.name,
				usage=result.usage,
				terminated=result.terminated,
				termination_reason=result.termination_reason,
			)
		)
	return measurements


def build_document(repetitions: int) -> dict[str, Any]:
	"""Build the complete machine-readable benchmark document."""
	document_analyses = _document_build_analyses()
	return {
		"schema_version": BENCHMARK_SCHEMA_VERSION,
		"kind": "benchmark-baseline",
		"environment": environment(),
		"parameters": {
			"repetitions": repetitions,
			"timing": "median per-iteration wall-clock",
			"memory": "net retained traced bytes, peak traced bytes, net allocated blocks",
			"budget": (
				"one fresh default-budget ledger per workload; deterministic operation "
				"counts, not a time or memory assertion"
			),
		},
		"timings": [asdict(timing) for timing in _timings(repetitions, document_analyses)],
		"memory": [asdict(memory) for memory in _memory(document_analyses)],
		"budgets": [asdict(budget) for budget in _budgets()],
	}


def _print_environment(document: dict[str, Any]) -> None:
	environment_data = document["environment"]
	print("Environment")
	print("-" * 78)
	for key, value in environment_data.items():
		print(f"{key:28s} {value}")
	print()


def _print_timings(document: dict[str, Any], baseline: Optional[dict[str, Any]]) -> None:
	# Timings are matched by workload name. A schema-1 baseline is accepted
	# unchanged because the existing names are stable across the schema bump.
	baseline_medians = _baseline_medians(baseline)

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


def _print_budgets(document: dict[str, Any]) -> None:
	print("Budgets (deterministic cumulative usage; not a CI gate)")
	print("-" * 78)
	header = (
		f"{'workload':52s} {'completions':>12s} {'evaluations':>12s} "
		f"{'validations':>11s} {'states':>9s} {'scans':>7s} {'candidates':>10s} "
		f"{'reasons':>8s} {'forks':>6s} {'profile':>9s}"
	)
	print(header)
	for budget in document["budgets"]:
		usage = budget["usage"]
		line = (
			f"{budget['name']:52s} "
			f"{usage['completions']:12d} "
			f"{usage['evaluations']:12d} "
			f"{usage['validations']:11d} "
			f"{usage['states']:9d} "
			f"{usage['scans']:7d} "
			f"{usage['candidates']:10d} "
			f"{usage['reasons']:8d} "
			f"{usage['forks']:6d} "
			f"{usage['profile_evaluations']:9d}"
		)
		if budget["terminated"]:
			line += f"  (terminated: {budget['termination_reason']})"
		print(line)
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
	_print_budgets(document)
	if args.json:
		_write_json(document, Path(args.json))
		print(f"Wrote {args.json}")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
