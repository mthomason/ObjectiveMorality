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
are labeled synthetic and are not part of the engine. The canonical-case,
profile, and sufficiency workloads measure the real 0.8 implementation.

The sufficiency workloads use the corrected canonical engines and explicit
finite domains. The Kantian, Aristotelian, Buddhist, and Nietzschean contracts
are finite without a declaration; the Rawlsian integer leaves use an explicit
``FiniteDomainDeclaration``. Cases are built with ``AssessedCase.from_entries``
and typed premise values, never through the retired complete-context path.
Symbolic workloads request the audited fragment and record its honest refusal;
the symbolic manifest is empty after the 0.8 corrections. Unsupported workloads
record non-finite leaves that remain UNSUPPORTED without a declaration.

The ``budgets`` section records each workload's deterministic cumulative
``BudgetUsage``, completion count, and honest outcome from one fresh
default-budget ledger. These are operation counts and measurements, never CI
assertions.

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
	ActionMean,
	AssessedCase,
	Assessment,
	BooleanType,
	BuddhistIntention,
	BuddhistMentalRoot,
	BuddhistPreceptRelation,
	DesireAlignment,
	EnumType,
	FiniteDomainDeclaration,
	IndicatorAssessment,
	IntegerType,
	KantianMotive,
	MoralEngine,
	MoralEngineRunner,
	PremiseDefinition,
	ProofStatus,
	RankOrder,
	__version__,
	assessment_document_from_case,
	build_assessment_schema,
	build_profile_result_document,
	builtin_engine_contract,
	builtin_engine_contracts,
	compose_engine_contracts,
	load_assessment_document,
	validate_assessment_document,
	validate_assessment_for,
)
from morals.adapters.declared_domains import FiniteDomainSource
from morals.adapters.engine_adapter import (
	EngineAnalysisStatus,
	build_engine_analysis,
	prove_engine_threshold,
)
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
from morals.philosophy.registry import EngineRegistration, default_engine_registrations

ROOT = Path(__file__).resolve().parents[1]
BENCHMARK_SCHEMA_VERSION = "2"

# The canonical engines whose full contract domains are finite. Rawlsian's two
# integer leaves need an explicit declaration; the rest need no declaration.
CANONICAL_FINITE_ENGINE_IDS = (
	"kantian",
	"aristotelian",
	"buddhist",
	"nietzschean",
	"rawlsian",
)

KANTIAN_MAXIM_FAILS_CONCEPTION = "kantian.maxim_fails_conception"
KANTIAN_MAXIM_FAILS_WILL = "kantian.maxim_fails_will"
KANTIAN_OMISSION_FAILS_CONCEPTION = "kantian.omission_fails_conception"
KANTIAN_HUMANITY_USED_MERELY_AS_MEANS = "kantian.humanity_used_merely_as_means"
KANTIAN_HUMANITY_END_ADOPTED = "kantian.humanity_end_adopted"
KANTIAN_MOTIVE = "kantian.motive"

ARISTOTELIAN_ACTION_MEAN = "aristotelian.action_mean"
ARISTOTELIAN_KNOWLEDGE = "aristotelian.knowledge"
ARISTOTELIAN_COERCION = "aristotelian.coercion"
ARISTOTELIAN_FOR_ITS_OWN_SAKE = "aristotelian.for_its_own_sake"
ARISTOTELIAN_STABLE_DISPOSITION = "aristotelian.stable_disposition"
ARISTOTELIAN_DESIRE_ALIGNMENT = "aristotelian.desire_alignment"

BUDDHIST_INTENTION = "buddhist.intention"
BUDDHIST_MENTAL_ROOT = "buddhist.mental_root"
BUDDHIST_LIKELY_HARM = "buddhist.likely_harm"
BUDDHIST_PRECEPT_RELATION = "buddhist.precept_relation"

NIETZSCHEAN_SELF_REVERENCE = "nietzschean.self_reverence"
NIETZSCHEAN_CREATIVE_OVERFLOW = "nietzschean.creative_overflow"
NIETZSCHEAN_RESSENTIMENT = "nietzschean.ressentiment"
NIETZSCHEAN_HERD_CONFORMITY = "nietzschean.herd_conformity"
NIETZSCHEAN_LIFE_DENIAL = "nietzschean.life_denial"
NIETZSCHEAN_RANK_ORDER = "nietzschean.rank_order"
NIETZSCHEAN_APPROPRIATION = "nietzschean.appropriation"

RAWLSIAN_EQUAL_BASIC_LIBERTIES = "rawlsian.equal_basic_liberties"
RAWLSIAN_FAIR_EQUALITY_OF_OPPORTUNITY = "rawlsian.fair_equality_of_opportunity"
RAWLSIAN_LEAST_ADVANTAGED_POSITION = "rawlsian.least_advantaged_position"
RAWLSIAN_BEST_ALTERNATIVE = "rawlsian.best_alternative_least_advantaged_position"

CONTRACTUALIST_PRINCIPLE = "contractualist.principle"

# Workload names are stable because a --compare baseline is matched by name.
SCAN_WORKLOAD_NAMES = (
	"scan:kantian",
	"scan:aristotelian",
	"scan:buddhist",
	"scan:nietzschean",
	"scan:rawlsian_declared",
)
RELEVANCE_WORKLOAD_NAMES = (
	"relevance:aristotelian",
	"relevance:nietzschean",
)
REASON_WORKLOAD_NAMES = (
	"reasons:kantian",
	"reasons:buddhist",
	"reasons:rawlsian_declared",
)
PERMISSIVE_WORKLOAD_NAMES = (
	"permissive:kantian_motive",
	"permissive:rawlsian_least_advantaged",
)
MINIMAX_WORKLOAD_NAMES = (
	"minimax:kantian",
	"minimax:rawlsian_declared",
)
EXPECTED_COST_WORKLOAD_NAME = "expected_cost:rawlsian_declared"
PROFILE_WORKLOAD_NAMES = (
	"profile:kantian_rawlsian_declared",
	"profile:canonical_finite_five",
)
SYMBOLIC_WORKLOAD_NAMES = (
	"symbolic:rawlsian_fragment_refusal",
	"symbolic:contractualist_fragment_refusal",
)
UNSUPPORTED_WORKLOAD_NAMES = (
	"unsupported:rawlsian_absent_integer",
	"unsupported:contractualist_absent_text",
)
END_TO_END_WORKLOAD_NAMES = (
	"analysis:e2e_kantian_rawlsian",
	"analysis:e2e_heaviest_single_engine",
	"analysis:e2e_canonical_five_scan_relevance",
	"analysis:e2e_canonical_five_with_minimax",
)
DOCUMENT_WORKLOAD_NAMES = (
	"document:sufficiency_canonical_five",
	"document:sufficiency_unsupported_rawlsian",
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
	outcome: str = "completed"
	detail: str = ""


@dataclass(frozen=True)
class BudgetMeasurement:
	"""One workload's cumulative budget usage; measurements are never asserted."""

	name: str
	usage: BudgetUsage
	terminated: bool
	termination_reason: Optional[str]
	outcome: str = "completed"
	detail: str = ""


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


def _registration_for(engine_id: str) -> EngineRegistration:
	"""Return the canonical default registration for one engine ID."""
	for registration in default_engine_registrations():
		if registration.contract.engine_id == engine_id:
			return registration
	raise KeyError(engine_id)


def _definitions_for(engine_ids: Sequence[str]) -> Tuple[PremiseDefinition, ...]:
	"""Return every premise definition the selected engines bind, in order."""
	definitions: dict[str, PremiseDefinition] = {}
	for engine_id in engine_ids:
		for binding in _registration_for(engine_id).contract.bindings:
			definitions[binding.definition.key] = binding.definition
	return tuple(definitions.values())


def _case(
	engine_ids: Sequence[str],
	entries: Mapping[str, Assessment],
	label: str,
) -> AssessedCase:
	"""Build an assessed case from typed entries and the selected definitions."""
	return AssessedCase.from_entries(label, entries, _definitions_for(engine_ids))


def _empty_case(engine_id: str, label: str) -> AssessedCase:
	"""Build a case that supplies no exact value for the engine's premises."""
	return _case((engine_id,), {}, label)


def _kantian_values() -> dict[str, object]:
	"""Return one complete point of the corrected Kantian contract."""
	return {
		KANTIAN_MAXIM_FAILS_CONCEPTION: False,
		KANTIAN_MAXIM_FAILS_WILL: False,
		KANTIAN_OMISSION_FAILS_CONCEPTION: True,
		KANTIAN_HUMANITY_USED_MERELY_AS_MEANS: False,
		KANTIAN_HUMANITY_END_ADOPTED: True,
		KANTIAN_MOTIVE: KantianMotive.DUTY,
	}


def _aristotelian_values() -> dict[str, object]:
	"""Return one complete point of the corrected Aristotelian contract."""
	return {
		ARISTOTELIAN_ACTION_MEAN: ActionMean.MEAN,
		ARISTOTELIAN_KNOWLEDGE: True,
		ARISTOTELIAN_COERCION: False,
		ARISTOTELIAN_FOR_ITS_OWN_SAKE: True,
		ARISTOTELIAN_STABLE_DISPOSITION: True,
		ARISTOTELIAN_DESIRE_ALIGNMENT: DesireAlignment.ALIGNED,
	}


def _buddhist_values() -> dict[str, object]:
	"""Return one complete point of the corrected Buddhist contract."""
	return {
		BUDDHIST_INTENTION: BuddhistIntention.NON_HARMFUL,
		BUDDHIST_MENTAL_ROOT: BuddhistMentalRoot.NONE,
		BUDDHIST_LIKELY_HARM: False,
		BUDDHIST_PRECEPT_RELATION: BuddhistPreceptRelation.OBSERVED,
	}


def _nietzschean_values() -> dict[str, object]:
	"""Return one complete point of the corrected Nietzschean contract."""
	return {
		NIETZSCHEAN_SELF_REVERENCE: IndicatorAssessment.PRESENT,
		NIETZSCHEAN_CREATIVE_OVERFLOW: IndicatorAssessment.PRESENT,
		NIETZSCHEAN_RESSENTIMENT: IndicatorAssessment.ABSENT,
		NIETZSCHEAN_HERD_CONFORMITY: IndicatorAssessment.ABSENT,
		NIETZSCHEAN_LIFE_DENIAL: IndicatorAssessment.ABSENT,
		NIETZSCHEAN_RANK_ORDER: RankOrder.AFFIRMS_RANK,
		NIETZSCHEAN_APPROPRIATION: IndicatorAssessment.ABSENT,
	}


def _rawlsian_values() -> dict[str, object]:
	"""Return one complete point of the corrected Rawlsian contract."""
	return {
		RAWLSIAN_EQUAL_BASIC_LIBERTIES: True,
		RAWLSIAN_FAIR_EQUALITY_OF_OPPORTUNITY: True,
		RAWLSIAN_LEAST_ADVANTAGED_POSITION: 10,
		RAWLSIAN_BEST_ALTERNATIVE: 8,
	}


def _canonical_point_values() -> dict[str, object]:
	"""Return a complete typed assignment for all five finite canonical engines."""
	values: dict[str, object] = {}
	values.update(_kantian_values())
	values.update(_aristotelian_values())
	values.update(_buddhist_values())
	values.update(_nietzschean_values())
	values.update(_rawlsian_values())
	return values


def _exact_entries(values: Mapping[str, object]) -> dict[str, Assessment]:
	"""Wrap typed premise values as exact assessments."""
	return {leaf: Assessment.exact(value) for leaf, value in values.items()}


def _canonical_point_case() -> AssessedCase:
	"""Build one fully exact case for the five canonical finite engines."""
	return _case(
		CANONICAL_FINITE_ENGINE_IDS,
		_exact_entries(_canonical_point_values()),
		"benchmark_canonical_point",
	)


def _canonical_five_partial_values() -> dict[str, object]:
	"""Return a case with one genuine finite dimension per canonical engine.

	Every other leaf is exact. The absent Kantian boolean, Aristotelian enum,
	Buddhist enum, and Nietzschean enum use their full contract domain, and the
	absent Rawlsian integer uses the explicit declaration. The joint product is
	small enough for profile determination to complete under the default budget.
	"""
	values = _canonical_point_values()
	del values[KANTIAN_MAXIM_FAILS_CONCEPTION]
	del values[ARISTOTELIAN_ACTION_MEAN]
	del values[BUDDHIST_MENTAL_ROOT]
	del values[NIETZSCHEAN_RESSENTIMENT]
	del values[RAWLSIAN_LEAST_ADVANTAGED_POSITION]
	values[RAWLSIAN_BEST_ALTERNATIVE] = 2
	return values


def _canonical_five_partial_case() -> AssessedCase:
	"""Build the shared five-engine partial case for profile and document work."""
	return _case(
		CANONICAL_FINITE_ENGINE_IDS,
		_exact_entries(_canonical_five_partial_values()),
		"benchmark_canonical_five_partial",
	)


def _partial_case() -> AssessedCase:
	"""Build a small partial assessment with typed canonical values."""
	return _case(
		CANONICAL_FINITE_ENGINE_IDS,
		{
			KANTIAN_MAXIM_FAILS_CONCEPTION: Assessment.exact(True),
			ARISTOTELIAN_ACTION_MEAN: Assessment.exact(ActionMean.EXCESS),
			BUDDHIST_INTENTION: Assessment.exact(BuddhistIntention.HARMFUL),
			NIETZSCHEAN_SELF_REVERENCE: Assessment.exact(IndicatorAssessment.PRESENT),
			RAWLSIAN_EQUAL_BASIC_LIBERTIES: Assessment.exact(True),
		},
		"benchmark_canonical_partial",
	)


def _rawlsian_declaration() -> FiniteDomainDeclaration:
	"""Return the explicit finite integer slice for the Rawlsian contract."""
	return FiniteDomainDeclaration(
		{
			RAWLSIAN_LEAST_ADVANTAGED_POSITION: (0, 1, 2),
			RAWLSIAN_BEST_ALTERNATIVE: (0, 1, 2),
		},
		note=(
			"Explicit benchmark declaration: two ordinal primary-goods indices in "
			"[0, 2]. This is a declared finite slice, not a research preset."
		),
		engine_id="rawlsian",
	)


def _kantian_declaration() -> FiniteDomainDeclaration:
	"""Return the explicit boolean and motive slice for the Kantian contract."""
	values: dict[str, Tuple[object, ...]] = {}
	for binding in _registration_for("kantian").contract.bindings:
		leaf = binding.definition.key
		if leaf == KANTIAN_MOTIVE:
			values[leaf] = (
				KantianMotive.DUTY,
				KantianMotive.INCLINATION,
				KantianMotive.SELF_INTEREST,
			)
		else:
			values[leaf] = (False, True)
	return FiniteDomainDeclaration(
		values,
		note=(
			"Explicit benchmark declaration: the corrected Kantian booleans and "
			"three motive values. This is a declared finite slice, not a research preset."
		),
		engine_id="kantian",
	)


def _declarations_for(
	engine_ids: Sequence[str],
	*,
	explicit_kantian: bool = False,
) -> dict[str, FiniteDomainSource]:
	"""Return fresh explicit declarations for the selected engines that need one."""
	declarations: dict[str, FiniteDomainSource] = {}
	if "rawlsian" in engine_ids:
		declarations["rawlsian"] = _rawlsian_declaration()
	if explicit_kantian and "kantian" in engine_ids:
		declarations["kantian"] = _kantian_declaration()
	return declarations


def _typed_premise_view(engine_id: str, values: Mapping[str, object]) -> object:
	"""Build one engine's typed premise view from a typed assignment."""
	contract = _registration_for(engine_id).contract
	premise_type = contract.premise_type
	if premise_type is None:
		raise ValueError(f"{engine_id}: the contract does not declare a premise view")
	fields: dict[str, object] = {}
	for binding in contract.bindings:
		fields[binding.field_name] = values[binding.definition.key]
	return premise_type(**fields)


def _run_case_workload(
	runner: MoralEngineRunner, case: AssessedCase, action: str
) -> Callable[[], object]:
	"""Return a zero-argument status-aware evaluation of an assessed case."""

	def run() -> object:
		return runner.run_case(action, case)

	return run


def _fresh_selected_five_workload(
	case: AssessedCase,
) -> Callable[[], object]:
	"""Return a zero-argument fresh-runner evaluation of the five finite engines."""

	def run() -> object:
		return MoralEngineRunner(select=list(CANONICAL_FINITE_ENGINE_IDS)).run_case(
			case.label, case
		)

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


def _workload_from_analysis(result: SufficiencyAnalysis) -> WorkloadResult:
	"""Project one retained analysis onto its deterministic budget record."""
	return WorkloadResult(
		usage=result.budget_usage,
		terminated=result.terminated,
		termination_reason=result.termination_reason,
		outcome="terminated" if result.terminated else "completed",
		detail=result.termination_reason or "",
	)


def _workload_from_ledger(ledger: BudgetLedger) -> WorkloadResult:
	"""Project one cumulative ledger onto its deterministic budget record."""
	termination = ledger.termination
	return WorkloadResult(
		usage=ledger.usage(),
		terminated=ledger.terminated,
		termination_reason=None if termination is None else termination.pool.value,
		outcome="terminated" if ledger.terminated else "completed",
		detail="" if termination is None else termination.pool.value,
	)


def _engine_operation_workload(
	engine_id: str,
	*,
	include_relevance: bool,
	declaration: Optional[FiniteDomainSource] = None,
) -> Callable[[], WorkloadResult]:
	"""Return a fresh canonical-domain scan, optionally followed by relevance.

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
			_empty_case(engine_id, "benchmark_scan"),
			declaration=declaration,
			ledger=ledger,
		)
		analysis.run_scan()
		if include_relevance:
			analysis.run_relevance()
		return _workload_from_ledger(ledger)

	return run


def _all_canonical_scan_relevance_workload() -> WorkloadResult:
	"""Measure five-engine construction, scans, and relevance on one ledger.

	The public ``analyze_sufficiency`` orchestration always includes its
	acquisition step, so this workload calls the same profile construction, scan,
	and relevance operations directly to measure them without acquisition. The
	separate ``analysis:e2e_canonical_five_with_minimax`` workload measures the
	full public orchestration.
	"""
	ledger = BudgetLedger()
	registrations = tuple(_registration_for(engine_id) for engine_id in CANONICAL_FINITE_ENGINE_IDS)
	profile = build_profile_analysis(
		registrations,
		"benchmark canonical profile action",
		_canonical_five_partial_case(),
		declarations=_declarations_for(CANONICAL_FINITE_ENGINE_IDS),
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
			"benchmark canonical action",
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


def _symbolic_refusal_workload(engine_id: str, target: str) -> Callable[[], WorkloadResult]:
	"""Request an audited symbolic fragment and record its honest refusal.

	The audited symbolic manifest is empty after the 0.8 corrections. A request
	must therefore return ``UNSUPPORTED``; a different status would mean the
	benchmark silently measured a claim the repository has not audited.
	"""

	def run() -> WorkloadResult:
		ledger = BudgetLedger()
		proof = prove_engine_threshold(
			engine_id,
			"benchmark symbolic action",
			target,
			ledger=ledger,
		)
		if proof.status is not ProofStatus.UNSUPPORTED:
			raise RuntimeError(
				f"{engine_id}: expected an unsupported symbolic refusal, got {proof.status.value}"
			)
		return WorkloadResult(
			usage=ledger.usage(),
			outcome=proof.status.value,
			detail=proof.unsupported or proof.note,
		)

	return run


def _unsupported_workload(
	engine_id: str,
	expected_leaf: str,
) -> Callable[[], WorkloadResult]:
	"""Record an absent non-finite leaf that stays UNSUPPORTED without a declaration."""

	def run() -> WorkloadResult:
		result = analyze_sufficiency(
			"benchmark unsupported action",
			_empty_case(engine_id, "benchmark_unsupported"),
			(engine_id,),
		)
		record = result.engine_record(engine_id)
		analysis_status = record.finite_analysis.status
		if analysis_status is not EngineAnalysisStatus.UNSUPPORTED:
			raise RuntimeError(
				f"{engine_id}: expected an unsupported finite analysis, got {analysis_status.value}"
			)
		if record.finite_analysis.leaf != expected_leaf:
			raise RuntimeError(
				f"{engine_id}: expected unsupported leaf {expected_leaf!r}, got "
				f"{record.finite_analysis.leaf!r}"
			)
		return WorkloadResult(
			usage=result.budget_usage,
			outcome=analysis_status.value,
			detail=expected_leaf,
		)

	return run


def _contract_leaf_size(definition: PremiseDefinition) -> int:
	"""Return the contract-domain size of one Boolean or enum premise."""
	value_type = definition.value_type
	if isinstance(value_type, BooleanType):
		return 2
	if isinstance(value_type, EnumType):
		return len(tuple(value_type.enum_type))
	raise ValueError(f"{definition.key}: the contract domain is not finite without a declaration")


def _constructible_engine_product(engine_id: str) -> int:
	"""Return the completion product of one engine's constructible finite domain."""
	registration = _registration_for(engine_id)
	declaration = _declarations_for((engine_id,)).get(engine_id)
	product = 1
	for binding in registration.contract.bindings:
		leaf = binding.definition.key
		if declaration is not None and leaf in declaration.leaves:
			size = declaration.size_for(leaf)
			if size is None:
				raise ValueError(f"{engine_id}: declared leaf {leaf!r} has no size")
		else:
			size = _contract_leaf_size(binding.definition)
		product *= size
	return product


def _heaviest_engine_id() -> str:
	"""Return the canonical finite engine with the largest completion product."""
	return max(
		CANONICAL_FINITE_ENGINE_IDS,
		key=lambda engine_id: (_constructible_engine_product(engine_id), engine_id),
	)


def _kantian_reason_case() -> AssessedCase:
	return _case(
		("kantian",),
		{KANTIAN_MAXIM_FAILS_CONCEPTION: Assessment.exact(True)},
		"benchmark_kantian_reasons",
	)


def _buddhist_reason_case() -> AssessedCase:
	return _case(
		("buddhist",),
		{BUDDHIST_MENTAL_ROOT: Assessment.exact(BuddhistMentalRoot.GREED)},
		"benchmark_buddhist_reasons",
	)


def _rawlsian_reason_case() -> AssessedCase:
	return _case(
		("rawlsian",),
		{
			RAWLSIAN_EQUAL_BASIC_LIBERTIES: Assessment.exact(True),
			RAWLSIAN_FAIR_EQUALITY_OF_OPPORTUNITY: Assessment.exact(True),
			RAWLSIAN_BEST_ALTERNATIVE: Assessment.exact(0),
		},
		"benchmark_rawlsian_reasons",
	)


def _selected_pair_case() -> AssessedCase:
	return _case(
		("kantian", "rawlsian"),
		{
			KANTIAN_MAXIM_FAILS_CONCEPTION: Assessment.exact(True),
			RAWLSIAN_EQUAL_BASIC_LIBERTIES: Assessment.exact(True),
			RAWLSIAN_FAIR_EQUALITY_OF_OPPORTUNITY: Assessment.exact(True),
			RAWLSIAN_BEST_ALTERNATIVE: Assessment.exact(0),
		},
		"benchmark_kantian_rawlsian",
	)


def _analysis_workloads() -> tuple[MeasuredWorkload, ...]:
	"""Return every required sufficiency workload, in display order."""
	workloads: list[MeasuredWorkload] = []
	heaviest_engine_id = _heaviest_engine_id()

	for engine_id in CANONICAL_FINITE_ENGINE_IDS:
		declaration = None
		name = f"scan:{engine_id}"
		if engine_id == "rawlsian":
			declaration = _rawlsian_declaration()
			name = "scan:rawlsian_declared"
		workloads.append(
			MeasuredWorkload(
				name=name,
				run=_engine_operation_workload(
					engine_id,
					include_relevance=False,
					declaration=declaration,
				),
				detail=(
					"construction, validation, and exhaustive canonical-domain scan"
					if declaration is None
					else "construction, validation, and exhaustive explicit-declaration scan"
				),
				repetition_divisor=7 if engine_id == "nietzschean" else 2,
			)
		)
	for engine_id in ("aristotelian", "nietzschean"):
		workloads.append(
			MeasuredWorkload(
				name=f"relevance:{engine_id}",
				run=_engine_operation_workload(engine_id, include_relevance=True),
				detail="canonical-domain scan plus three-valued relevance",
				repetition_divisor=7 if engine_id == "nietzschean" else 2,
			)
		)

	workloads.extend(
		[
			MeasuredWorkload(
				name="reasons:kantian",
				run=_analysis_workload(
					("kantian",),
					_kantian_reason_case,
					declarations=lambda: _declarations_for(("kantian",), explicit_kantian=True),
					include_reasons=True,
				),
				detail="greedy point reasons over the corrected Kantian contract",
			),
			MeasuredWorkload(
				name="reasons:buddhist",
				run=_analysis_workload(
					("buddhist",),
					_buddhist_reason_case,
					include_reasons=True,
				),
				detail="greedy point reasons over the corrected Buddhist contract",
			),
			MeasuredWorkload(
				name="reasons:rawlsian_declared",
				run=_analysis_workload(
					("rawlsian",),
					_rawlsian_reason_case,
					declarations=lambda: _declarations_for(("rawlsian",)),
					include_reasons=True,
				),
				detail="greedy point reasons over the explicit Rawlsian integer slice",
			),
			MeasuredWorkload(
				name="permissive:kantian_motive",
				run=_analysis_workload(
					("kantian",),
					lambda: _empty_case("kantian", "benchmark_kantian_permissive"),
					permissive_leaves=(KANTIAN_MOTIVE,),
				),
				detail="permissive set for the Kantian motive leaf",
			),
			MeasuredWorkload(
				name="permissive:rawlsian_least_advantaged",
				run=_analysis_workload(
					("rawlsian",),
					lambda: _empty_case("rawlsian", "benchmark_rawlsian_permissive"),
					declarations=lambda: _declarations_for(("rawlsian",)),
					permissive_leaves=(RAWLSIAN_LEAST_ADVANTAGED_POSITION,),
				),
				detail="permissive set for the Rawlsian least-advantaged integer leaf",
			),
			MeasuredWorkload(
				name="minimax:kantian",
				run=_analysis_workload(
					("kantian",),
					lambda: _empty_case("kantian", "benchmark_kantian_minimax"),
				),
				detail="model-free minimax acquisition over the Kantian contract domain",
			),
			MeasuredWorkload(
				name="minimax:rawlsian_declared",
				run=_analysis_workload(
					("rawlsian",),
					lambda: _empty_case("rawlsian", "benchmark_rawlsian_minimax"),
					declarations=lambda: _declarations_for(("rawlsian",)),
				),
				detail="model-free minimax acquisition over the explicit Rawlsian slice",
			),
			MeasuredWorkload(
				name=EXPECTED_COST_WORKLOAD_NAME,
				run=_analysis_workload(
					("rawlsian",),
					lambda: _empty_case("rawlsian", "benchmark_rawlsian_expected_cost"),
					declarations=lambda: _declarations_for(("rawlsian",)),
					prior=UniformPrior(),
					cost_model=UnitCostModel(),
				),
				detail="explicit UniformPrior and UnitCostModel over the Rawlsian slice",
			),
			MeasuredWorkload(
				name="profile:kantian_rawlsian_declared",
				run=_analysis_workload(
					("kantian", "rawlsian"),
					_selected_pair_case,
					declarations=lambda: _declarations_for(
						("kantian", "rawlsian"), explicit_kantian=True
					),
				),
				detail="two-engine common-domain profile determination",
			),
			MeasuredWorkload(
				name="profile:canonical_finite_five",
				run=_analysis_workload(
					CANONICAL_FINITE_ENGINE_IDS,
					_canonical_five_partial_case,
					declarations=lambda: _declarations_for(CANONICAL_FINITE_ENGINE_IDS),
				),
				detail="five canonical engines with jointly constructible finite domains",
				repetition_divisor=7,
			),
			MeasuredWorkload(
				name=SYMBOLIC_WORKLOAD_NAMES[0],
				run=_symbolic_refusal_workload("rawlsian", "JUST_BASIC_STRUCTURE"),
				detail="requests the audited Rawlsian fragment and records the refusal",
			),
			MeasuredWorkload(
				name=SYMBOLIC_WORKLOAD_NAMES[1],
				run=_symbolic_refusal_workload("contractualist", "JUSTIFIABLE"),
				detail="requests the audited Contractualist fragment and records the refusal",
			),
			MeasuredWorkload(
				name=UNSUPPORTED_WORKLOAD_NAMES[0],
				run=_unsupported_workload("rawlsian", RAWLSIAN_LEAST_ADVANTAGED_POSITION),
				detail="absent Rawlsian integer without a declaration stays UNSUPPORTED",
			),
			MeasuredWorkload(
				name=UNSUPPORTED_WORKLOAD_NAMES[1],
				run=_unsupported_workload("contractualist", CONTRACTUALIST_PRINCIPLE),
				detail="absent Contractualist text without a declaration stays UNSUPPORTED",
			),
			MeasuredWorkload(
				name="analysis:e2e_kantian_rawlsian",
				run=_analysis_workload(
					("kantian", "rawlsian"),
					_selected_pair_case,
					declarations=lambda: _declarations_for(
						("kantian", "rawlsian"), explicit_kantian=True
					),
					include_reasons=True,
					permissive_leaves=(KANTIAN_MOTIVE, RAWLSIAN_LEAST_ADVANTAGED_POSITION),
				),
				detail="one shared ledger: two engines, reasons, permissive sets, profile",
			),
			MeasuredWorkload(
				name="analysis:e2e_heaviest_single_engine",
				run=_analysis_workload(
					(heaviest_engine_id,),
					lambda: _empty_case(heaviest_engine_id, "benchmark_heaviest_engine"),
					declarations=lambda: _declarations_for((heaviest_engine_id,)),
				),
				detail=(
					"one shared ledger: "
					f"{heaviest_engine_id}, the largest constructible finite domain"
				),
				repetition_divisor=7,
			),
			MeasuredWorkload(
				name="analysis:e2e_canonical_five_scan_relevance",
				run=_all_canonical_scan_relevance_workload,
				detail=(
					"one shared ledger for five-engine construction, scans, and "
					"relevance; the public acquisition step is excluded"
				),
				repetition_divisor=7,
			),
			MeasuredWorkload(
				name="analysis:e2e_canonical_five_with_minimax",
				run=_analysis_workload(
					CANONICAL_FINITE_ENGINE_IDS,
					_canonical_five_partial_case,
					declarations=lambda: _declarations_for(CANONICAL_FINITE_ENGINE_IDS),
				),
				detail=(
					"the full public analyze over five canonical engines, including "
					"profile determination and minimax acquisition"
				),
				repetition_divisor=7,
			),
		]
	)
	return tuple(workloads)


def _document_build_analyses() -> Tuple[SufficiencyAnalysis, SufficiencyAnalysis]:
	"""Build the two representative analyses the document workloads serialize."""
	canonical_five = analyze_sufficiency(
		"benchmark canonical document action",
		_canonical_five_partial_case(),
		CANONICAL_FINITE_ENGINE_IDS,
		declarations=_declarations_for(CANONICAL_FINITE_ENGINE_IDS),
	)
	unsupported_rawlsian = analyze_sufficiency(
		"benchmark unsupported document action",
		_empty_case("rawlsian", "benchmark_unsupported_document"),
		("rawlsian",),
	)
	return canonical_five, unsupported_rawlsian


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
	point_case = _canonical_point_case()
	point_values = _canonical_point_values()
	point_document = assessment_document_from_case(point_case)
	canonical_definitions = _definitions_for(CANONICAL_FINITE_ENGINE_IDS)
	serialized = json.dumps(point_document)
	loaded = json.loads(serialized)
	partial_case = _partial_case()
	partial_document = assessment_document_from_case(partial_case)
	selected_five = MoralEngineRunner(select=list(CANONICAL_FINITE_ENGINE_IDS))
	selected_five_profile = selected_five.run_case(point_case.label, point_case)
	partial_profile = selected_five.run_case(partial_case.label, partial_case)
	single_rawlsian = MoralEngineRunner(select=["rawlsian"])
	engine_instances: dict[str, MoralEngine[Any, Any]] = {
		engine_id: _registration_for(engine_id).engine_factory()
		for engine_id in CANONICAL_FINITE_ENGINE_IDS
	}
	engine_views: dict[str, object] = {
		engine_id: _typed_premise_view(engine_id, point_values)
		for engine_id in CANONICAL_FINITE_ENGINE_IDS
	}

	timings: list[Timing] = [
		measure(
			"case:from_entries:complete",
			_canonical_point_case,
			repetitions,
			100,
		),
		measure(
			"case:from_entries:partial",
			_partial_case,
			repetitions,
			200,
		),
		measure(
			"case:to_document",
			lambda: assessment_document_from_case(point_case),
			repetitions,
			500,
		),
		measure(
			"case:load_document",
			lambda: load_assessment_document(point_document, canonical_definitions),
			repetitions,
			100,
		),
		measure(
			"case:validate_document",
			lambda: validate_assessment_document(point_document, canonical_definitions),
			repetitions,
			50,
		),
		measure(
			"case:validate_for_canonical_five",
			lambda: validate_assessment_for(point_document, CANONICAL_FINITE_ENGINE_IDS),
			repetitions,
			50,
		),
		measure("schema:build_assessment_schema", build_assessment_schema, repetitions, 50),
		measure("json:dumps", lambda: json.dumps(point_document), repetitions, 500),
		measure("json:loads", lambda: json.loads(serialized), repetitions, 500),
		measure(
			"json:from_loaded_dict",
			lambda: load_assessment_document(loaded, canonical_definitions),
			repetitions,
			500,
		),
		measure(
			"json:full_round_trip",
			lambda: load_assessment_document(
				json.loads(json.dumps(point_document)), canonical_definitions
			),
			repetitions,
			500,
		),
	]

	for engine_id in CANONICAL_FINITE_ENGINE_IDS:
		engine = engine_instances[engine_id]
		view = engine_views[engine_id]

		def evaluate_engine() -> object:
			return engine.evaluate_case(point_case.label, view)

		def build_view() -> object:
			return _typed_premise_view(engine_id, point_values)

		timings.append(
			measure(
				f"engine:{engine_id}:evaluate_case",
				evaluate_engine,
				repetitions,
				1000,
				detail="typed premise view plus canonical decision rule",
			)
		)
		timings.append(
			measure(
				f"view:build:{engine_id}",
				build_view,
				repetitions,
				1000,
			)
		)

	timings.extend(
		[
			measure(
				"profile:selected_five:fresh_runner",
				_fresh_selected_five_workload(point_case),
				repetitions,
				100,
			),
			measure(
				"profile:selected_five:reused_runner",
				_run_case_workload(selected_five, point_case, point_case.label),
				repetitions,
				100,
			),
			measure(
				"profile:selected_five:partial_case",
				_run_case_workload(selected_five, partial_case, partial_case.label),
				repetitions,
				100,
			),
			measure(
				"run_case:selected_single_rawlsian",
				_run_case_workload(single_rawlsian, point_case, point_case.label),
				repetitions,
				500,
			),
		]
	)

	default_runner = MoralEngineRunner()
	scoped_default = measure(
		"profile:default_runner:canonical_point",
		_run_case_workload(default_runner, point_case, point_case.label),
		repetitions,
		50,
	)
	timings.append(
		replace(
			scoped_default,
			detail=(
				"default canonical profile over a five-engine point case; engines "
				"whose corrected premises the case does not supply are undetermined"
			),
		)
	)

	requirements_profile = MoralEngineRunner(select=list(CANONICAL_FINITE_ENGINE_IDS)).profile
	all_contracts = builtin_engine_contracts()
	shared_pair = (
		builtin_engine_contract("kantian"),
		builtin_engine_contract("rawlsian"),
	)

	timings.extend(
		[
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
				"assessment:validate_document",
				lambda: validate_assessment_document(partial_document, canonical_definitions),
				repetitions,
				50,
			),
			measure(
				"assessment:validate_complete_document",
				lambda: validate_assessment_document(point_document, canonical_definitions),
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
				"assessment:validate_for_canonical_five",
				lambda: validate_assessment_for(partial_document, CANONICAL_FINITE_ENGINE_IDS),
				repetitions,
				50,
			),
			measure(
				"document:profile_selected_five",
				lambda: build_profile_result_document(selected_five_profile),
				repetitions,
				200,
			),
			measure(
				"document:profile_partial",
				lambda: build_profile_result_document(partial_profile),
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
				lambda: render_profile_result(selected_five_profile, "text"),
				repetitions,
				200,
			),
			measure(
				"cli:render_profile_markdown",
				lambda: render_profile_result(selected_five_profile, "markdown"),
				repetitions,
				200,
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

	# The canonical sufficiency workloads. Each call builds fresh inputs and a
	# fresh default ledger; the budget section repeats each one once for
	# deterministic counts.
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

	canonical_five_analysis, unsupported_rawlsian_analysis = document_analyses
	timings.extend(
		[
			measure(
				DOCUMENT_WORKLOAD_NAMES[0],
				lambda: build_sufficiency_document(canonical_five_analysis),
				repetitions,
				20,
				detail="serialize the five-engine canonical sufficiency document",
			),
			measure(
				DOCUMENT_WORKLOAD_NAMES[1],
				lambda: build_sufficiency_document(unsupported_rawlsian_analysis),
				repetitions,
				50,
				detail="serialize the honestly unsupported Rawlsian document",
			),
		]
	)
	return timings


def _memory(
	document_analyses: Tuple[SufficiencyAnalysis, SufficiencyAnalysis],
) -> list[Memory]:
	point_case = _canonical_point_case()
	point_document = assessment_document_from_case(point_case)
	canonical_definitions = _definitions_for(CANONICAL_FINITE_ENGINE_IDS)
	partial_case = _partial_case()
	selected_five = MoralEngineRunner(select=list(CANONICAL_FINITE_ENGINE_IDS))
	selected_five_profile = selected_five.run_case(point_case.label, point_case)
	partial_profile = selected_five.run_case(partial_case.label, partial_case)
	canonical_five_analysis, unsupported_rawlsian_analysis = document_analyses
	return [
		measure_memory("case:from_entries", _canonical_point_case),
		measure_memory(
			"case:to_document",
			lambda: assessment_document_from_case(point_case),
		),
		measure_memory(
			"case:load_document",
			lambda: load_assessment_document(point_document, canonical_definitions),
		),
		measure_memory(
			"case:validate_document",
			lambda: validate_assessment_document(point_document, canonical_definitions),
		),
		measure_memory(
			"profile:selected_five:fresh_runner",
			_fresh_selected_five_workload(point_case),
		),
		measure_memory(
			"profile:selected_five:reused_runner",
			_run_case_workload(selected_five, point_case, point_case.label),
		),
		measure_memory(
			"run_case:partial_selected_five",
			_run_case_workload(selected_five, partial_case, partial_case.label),
		),
		measure_memory(
			"document:profile_selected_five",
			lambda: build_profile_result_document(selected_five_profile),
		),
		measure_memory(
			"document:profile_partial",
			lambda: build_profile_result_document(partial_profile),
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
			lambda: build_sufficiency_document(canonical_five_analysis),
		),
		measure_memory(
			DOCUMENT_WORKLOAD_NAMES[1],
			lambda: build_sufficiency_document(unsupported_rawlsian_analysis),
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
	measured cumulative demand that the frozen ``ResourceBudget`` defaults cover,
	together with each workload's honest outcome.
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
				outcome=result.outcome,
				detail=result.detail,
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
		if budget.get("outcome") and budget["outcome"] != "completed":
			line += f"  (outcome: {budget['outcome']})"
		print(line)
		if budget.get("detail"):
			print(f"    {budget['detail']}")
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
