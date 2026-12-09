#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Narrow symbolic proofs must be exact, fail closed, and replay-verified."""

from __future__ import annotations

from dataclasses import replace
from typing import Callable, Mapping, Optional, Tuple

import pytest

from morals.computation import (
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	ClaimStrength,
	Eligibility,
	FunctionSymbolicRunner,
	IntegerRegion,
	IntegerRegionKind,
	InvalidProofInput,
	ProofStatus,
	ResourceBudget,
	SymbolicConstraint,
	SymbolicLiteral,
	SymbolicRelation,
	SymbolicWitness,
	ThresholdProof,
	Verdict,
	prove_threshold,
)


def _eligibility(
	*,
	engine_id: str = "synthetic",
	symbolic: Tuple[str, ...] = ("t",),
	finite: Tuple[str, ...] = (),
	domains: Optional[Mapping[str, Tuple[object, ...]]] = None,
) -> Eligibility:
	return Eligibility(
		engine_id=engine_id,
		engine_revision="0" * 64,
		analysis_revision="1" * 64,
		fragment_id="synthetic.fragment",
		fragment_version="1",
		manifest_version="1",
		manifest_digest="2" * 64,
		symbolic_leaves=symbolic,
		finite_leaves=finite,
		finite_domains={} if domains is None else domains,
	)


def _runner(
	leaves: Tuple[str, ...],
	fn: Callable[[Mapping[str, object]], object],
	*,
	engine_id: str = "synthetic",
) -> FunctionSymbolicRunner:
	return FunctionSymbolicRunner(engine_id, "probe", leaves, fn)


def _region(leaf: str, region: IntegerRegion) -> SymbolicConstraint:
	return SymbolicConstraint(regions={leaf: region})


def _proven_negative_rule(assignment: Mapping[str, object]) -> str:
	t = assignment["t"]
	if t < 0:  # type: ignore[operator]
		return "NEG"
	return "NONNEG"


def _negative_rule_runner() -> FunctionSymbolicRunner:
	return _runner(("t",), _proven_negative_rule)


def test_integer_region_literal_normalization_and_boundaries() -> None:
	less_true = IntegerRegion.from_literal(SymbolicRelation.LESS_THAN, 0, True)
	assert less_true.contains(-1)
	assert not less_true.contains(0)
	assert less_true.witness() == -1
	less_false = IntegerRegion.from_literal(SymbolicRelation.LESS_THAN, 0, False)
	assert less_false.contains(0)
	assert less_false.witness() == 0
	assert IntegerRegion.from_literal(SymbolicRelation.LESS_THAN_OR_EQUAL, 0, True).contains(0)
	assert not IntegerRegion.from_literal(SymbolicRelation.LESS_THAN_OR_EQUAL, 0, False).contains(0)
	assert IntegerRegion.from_literal(SymbolicRelation.GREATER_THAN, 0, True).witness() == 1
	assert (
		IntegerRegion.from_literal(SymbolicRelation.GREATER_THAN_OR_EQUAL, 0, False).witness() == -1
	)


def test_integer_region_large_constants_are_exact() -> None:
	large = 10**400
	assert IntegerRegion.from_literal(SymbolicRelation.LESS_THAN, large, True).contains(large - 1)
	assert not IntegerRegion.from_literal(SymbolicRelation.LESS_THAN, large, True).contains(large)
	assert (
		IntegerRegion.from_literal(SymbolicRelation.GREATER_THAN_OR_EQUAL, large, True).witness()
		== large
	)
	sparse = IntegerRegion.from_finite((-(10**400), 10**400))
	narrowed = sparse.intersect(IntegerRegion.at_least(0))
	assert narrowed.kind is IntegerRegionKind.FINITE
	assert narrowed.values == frozenset({10**400})
	assert narrowed.witness() == 10**400


def test_integer_region_intersection_matches_a_finite_window_oracle() -> None:
	values = (-3, -1, 0, 2, 7)
	regions = [
		IntegerRegion.unbounded(),
		IntegerRegion.between(-2, 3),
		IntegerRegion.at_most(0),
		IntegerRegion.at_least(2),
		IntegerRegion.from_finite(values),
		IntegerRegion.from_finite((0, 2, 9)),
	]
	for left in regions:
		for right in regions:
			intersection = left.intersect(right)
			for value in range(-6, 11):
				assert intersection.contains(value) == (
					left.contains(value) and right.contains(value)
				), (left, right, value)
	for relation in SymbolicRelation:
		for constant in (-2, 0, 5):
			for truth in (False, True):
				literal = IntegerRegion.from_literal(relation, constant, truth)
				for value in range(-6, 11):
					expected = {
						SymbolicRelation.LESS_THAN: value < constant,
						SymbolicRelation.LESS_THAN_OR_EQUAL: value <= constant,
						SymbolicRelation.GREATER_THAN: value > constant,
						SymbolicRelation.GREATER_THAN_OR_EQUAL: value >= constant,
					}[relation]
					assert literal.contains(value) is (expected is truth)


def test_integer_region_empty_and_witness() -> None:
	empty = IntegerRegion.between(5, 4)
	assert empty.kind is IntegerRegionKind.EMPTY
	assert empty.is_empty
	assert empty.witness() is None
	assert empty.intersect(IntegerRegion.unbounded()).is_empty
	assert IntegerRegion.from_finite(()).is_empty


def test_symbolic_constraint_intersection_and_validation() -> None:
	left = SymbolicConstraint(
		regions={"t": IntegerRegion.between(0, 10)},
		finite_values={"flag": (False, True)},
	)
	right = SymbolicConstraint(
		regions={"t": IntegerRegion.at_least(5)},
		finite_values={"flag": (True,)},
	)
	merged = left.intersect(right)
	assert merged.regions["t"].minimum == 5
	assert merged.regions["t"].maximum == 10
	assert merged.finite_values["flag"] == (True,)
	with pytest.raises(InvalidProofInput):
		SymbolicConstraint(finite_values={"flag": (1, 1)})
	with pytest.raises(InvalidProofInput):
		SymbolicConstraint(
			regions={"t": IntegerRegion.unbounded()},
			finite_values={"t": (0,)},
		)
	with pytest.raises(InvalidProofInput):
		SymbolicConstraint(regions={"t": IntegerRegion.from_finite((True,))})
	with pytest.raises(TypeError):
		merged.regions["t"] = IntegerRegion.unbounded()  # type: ignore[index]


def test_plain_rule_proves_negative_region_and_refutes_unbounded() -> None:
	eligibility = _eligibility()
	runner = _negative_rule_runner()
	proven = prove_threshold(
		runner,
		eligibility,
		"NEG",
		constraint=_region("t", IntegerRegion.at_most(-1)),
	)
	assert proven.status is ProofStatus.PROVEN
	assert proven.proved
	assert proven.observed_verdicts == ("NEG",)
	assert proven.possible_verdicts == ("NEG",)
	assert proven.target_witness is not None
	assert proven.target_witness.replay_verified
	assert proven.claim_strength is ClaimStrength.MATHEMATICAL
	assert proven.forks == 1
	assert proven.satisfiable_paths == 1

	refuted = prove_threshold(runner, eligibility, "NEG")
	assert refuted.status is ProofStatus.COUNTEREXAMPLE
	assert refuted.proved is False
	assert refuted.observed_verdicts == ("NEG", "NONNEG")
	assert refuted.possible_verdicts == ("NEG", "NONNEG")
	assert refuted.counterexample is not None
	assert refuted.counterexample.verdict == "NONNEG"
	assert refuted.counterexample.assignment["t"] == 0
	assert refuted.counterexample.replay_verified
	assert refuted.claim_strength is ClaimStrength.MATHEMATICAL


def test_reversed_comparisons_work() -> None:
	eligibility = _eligibility()

	def rule(assignment: Mapping[str, object]) -> str:
		t = assignment["t"]
		if 0 > t:  # type: ignore[operator]
			return "NEG"
		return "NONNEG"

	runner = _runner(("t",), rule)
	proof = prove_threshold(
		runner,
		eligibility,
		"NEG",
		constraint=_region("t", IntegerRegion.at_most(-1)),
	)
	assert proof.status is ProofStatus.PROVEN
	assert proof.target_witness is not None


def test_repeated_and_contradictory_comparisons() -> None:
	eligibility = _eligibility()

	def rule(assignment: Mapping[str, object]) -> str:
		t = assignment["t"]
		if t < 5 and t < 3:  # type: ignore[operator]
			return "LOW"
		return "HIGH"

	runner = _runner(("t",), rule)
	assert (
		prove_threshold(
			runner, eligibility, "LOW", constraint=_region("t", IntegerRegion.at_most(2))
		).status
		is ProofStatus.PROVEN
	)
	assert (
		prove_threshold(
			runner, eligibility, "HIGH", constraint=_region("t", IntegerRegion.at_least(3))
		).status
		is ProofStatus.PROVEN
	)

	def contradictory(assignment: Mapping[str, object]) -> str:
		t = assignment["t"]
		if t < 3 and t >= 3:  # type: ignore[operator]
			return "IMPOSSIBLE"
		return "OK"

	contradictory_runner = _runner(("t",), contradictory)
	impossible = prove_threshold(contradictory_runner, eligibility, "IMPOSSIBLE")
	assert impossible.status is ProofStatus.COUNTEREXAMPLE
	assert impossible.observed_verdicts == ("OK",)
	assert impossible.pruned_paths == 1
	assert impossible.counterexample is not None
	assert impossible.counterexample.verdict == "OK"
	assert prove_threshold(contradictory_runner, eligibility, "OK").status is ProofStatus.PROVEN


def test_finite_contexts_and_short_circuit() -> None:
	eligibility = _eligibility(finite=("flag",), domains={"flag": (False, True)})

	def rule(assignment: Mapping[str, object]) -> str:
		flag = assignment["flag"]
		if flag:
			return "FLAG"
		t = assignment["t"]
		if t < 0:  # type: ignore[operator]
			return "NEG"
		return "POS"

	runner = _runner(("t", "flag"), rule)
	flag_true = SymbolicConstraint(finite_values={"flag": (True,)})
	proof = prove_threshold(runner, eligibility, "FLAG", constraint=flag_true)
	assert proof.status is ProofStatus.PROVEN
	assert proof.finite_contexts == 1
	assert proof.satisfiable_paths == 1
	assert proof.forks == 0

	flag_false = SymbolicConstraint(
		finite_values={"flag": (False,)}, regions={"t": IntegerRegion.at_least(0)}
	)
	pos = prove_threshold(runner, eligibility, "POS", constraint=flag_false)
	assert pos.status is ProofStatus.PROVEN
	assert pos.finite_contexts == 1
	assert pos.forks == 1

	all_contexts = prove_threshold(runner, eligibility, "FLAG")
	assert all_contexts.status is ProofStatus.COUNTEREXAMPLE
	assert all_contexts.finite_contexts == 2
	assert all_contexts.contexts_started == 2 and all_contexts.contexts_completed == 2


def test_inconsistent_effective_domain_is_not_vacuously_proven() -> None:
	eligibility = _eligibility()
	runner = _negative_rule_runner()
	proof = prove_threshold(
		runner,
		eligibility,
		"NEG",
		constraint=SymbolicConstraint(
			regions={
				"t": IntegerRegion.between(0, 0),
			}
		),
		assessment=_region("t", IntegerRegion.at_most(-1)),
	)
	assert proof.status is ProofStatus.INCONSISTENT
	assert proof.proved is False
	assert proof.complete
	assert proof.claim_strength is None
	assert proof.effective_domain is not None
	assert proof.effective_domain.is_empty
	assert proof.possible_verdicts == ()


def test_empty_finite_domain_is_inconsistent() -> None:
	eligibility = _eligibility(finite=("flag",), domains={"flag": (False, True)})

	def rule(assignment: Mapping[str, object]) -> str:
		return "FLAG" if assignment["flag"] else "OTHER"

	runner = _runner(("t", "flag"), rule)
	proof = prove_threshold(
		runner,
		eligibility,
		"FLAG",
		constraint=SymbolicConstraint(finite_values={"flag": ()}),
	)
	assert proof.status is ProofStatus.INCONSISTENT
	assert proof.claim_strength is None


def test_failure_path_is_verified_and_never_a_verdict() -> None:
	eligibility = _eligibility()

	def rule(assignment: Mapping[str, object]) -> Verdict:
		t = assignment["t"]
		if t < 0:  # type: ignore[operator]
			return Verdict.failure("boom")
		return Verdict.verdict("OK")

	runner = _runner(("t",), rule)
	proof = prove_threshold(runner, eligibility, "OK")
	assert proof.status is ProofStatus.FAILURE
	assert proof.failure_witness is not None
	assert proof.failure_witness.failure_kind == "boom"
	assert proof.failure_witness.replay_verified
	assert proof.counterexample is None
	assert proof.claim_strength is ClaimStrength.MATHEMATICAL


def test_replay_mismatch_refuses_a_claim() -> None:
	eligibility = _eligibility()

	def rule(assignment: Mapping[str, object]) -> str:
		t = assignment["t"]
		if isinstance(t, int):
			return "NONNEG"
		if t < 0:  # type: ignore[operator]
			return "NEG"
		return "NONNEG"

	runner = _runner(("t",), rule)
	proof = prove_threshold(
		runner, eligibility, "NEG", constraint=_region("t", IntegerRegion.at_most(-1))
	)
	assert proof.status is ProofStatus.UNSUPPORTED
	assert proof.proved is False
	assert proof.target_witness is None
	assert proof.unsupported is not None
	assert "replay" in proof.unsupported

	def counterexample_rule(assignment: Mapping[str, object]) -> str:
		t = assignment["t"]
		if isinstance(t, int):
			return "NEG"
		if t < 0:  # type: ignore[operator]
			return "NEG"
		return "NONNEG"

	counterexample_runner = _runner(("t",), counterexample_rule)
	refuted = prove_threshold(counterexample_runner, eligibility, "NEG")
	assert refuted.status is ProofStatus.UNSUPPORTED
	assert refuted.counterexample is None


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"operation",
	[
		"bool",
		"int",
		"float",
		"str",
		"format",
		"hash",
		"len",
		"index",
		"index_dunder",
		"iterate",
		"contains",
		"round",
		"attribute",
		"arithmetic",
		"subtract",
		"multiply",
		"divide",
		"floor_divide",
		"modulo",
		"power",
		"negate",
		"absolute",
		"equality",
		"bool_constant",
		"float_constant",
	],
)
def test_out_of_fragment_operations_are_unsupported(operation: str) -> None:
	eligibility = _eligibility()

	def rule(assignment: Mapping[str, object]) -> str:
		t = assignment["t"]
		if operation == "bool":
			if t:
				return "BAD"
		elif operation == "int":
			int(t)  # type: ignore[call-overload]
		elif operation == "float":
			float(t)  # type: ignore[arg-type]
		elif operation == "str":
			str(t)
		elif operation == "format":
			f"{t}"
		elif operation == "hash":
			hash(t)
		elif operation == "len":
			len(t)  # type: ignore[arg-type]
		elif operation == "index":
			t[0]  # type: ignore[index]
		elif operation == "index_dunder":
			t.__index__()  # type: ignore[attr-defined]
		elif operation == "iterate":
			list(t)  # type: ignore[call-overload]
		elif operation == "contains":
			0 in t  # type: ignore[operator]
		elif operation == "round":
			round(t)  # type: ignore[call-overload]
		elif operation == "attribute":
			t.bit_length()  # type: ignore[attr-defined]
		elif operation == "arithmetic":
			if t + 1 < 0:  # type: ignore[operator]
				return "BAD"
		elif operation == "subtract":
			t - 1  # type: ignore[operator]
		elif operation == "multiply":
			t * 2  # type: ignore[operator]
		elif operation == "divide":
			t / 2  # type: ignore[operator]
		elif operation == "floor_divide":
			t // 2  # type: ignore[operator]
		elif operation == "modulo":
			t % 2  # type: ignore[operator]
		elif operation == "power":
			t**2  # type: ignore[operator]
		elif operation == "negate":
			-t  # type: ignore[operator]
		elif operation == "absolute":
			abs(t)  # type: ignore[arg-type]
		elif operation == "equality":
			if t == 0:
				return "BAD"
		elif operation == "bool_constant":
			if t < True:  # type: ignore[operator]
				return "BAD"
		elif operation == "float_constant":
			if t < 1.5:  # type: ignore[operator]
				return "BAD"
		return "TARGET"

	runner = _runner(("t",), rule)
	proof = prove_threshold(
		runner, eligibility, "TARGET", constraint=_region("t", IntegerRegion.at_most(-1))
	)
	assert proof.status is ProofStatus.UNSUPPORTED
	assert proof.proved is False
	assert proof.claim_strength is None
	assert proof.unsupported is not None


def test_an_unsupported_run_leaves_the_runner_clean() -> None:
	eligibility = _eligibility()
	state = {"fail": True}

	def rule(assignment: Mapping[str, object]) -> str:
		t = assignment["t"]
		if state["fail"]:
			return str(int(t))  # type: ignore[call-overload]
		if t < 0:  # type: ignore[operator]
			return "NEG"
		return "NONNEG"

	runner = _runner(("t",), rule)
	unsupported = prove_threshold(
		runner, eligibility, "NEG", constraint=_region("t", IntegerRegion.at_most(-1))
	)
	assert unsupported.status is ProofStatus.UNSUPPORTED
	state["fail"] = False
	proven = prove_threshold(
		runner, eligibility, "NEG", constraint=_region("t", IntegerRegion.at_most(-1))
	)
	assert proven.status is ProofStatus.PROVEN
	assert proven.target_witness is not None


def test_symbolic_vs_symbolic_comparison_is_unsupported() -> None:
	eligibility = _eligibility(symbolic=("a", "b"))

	def rule(assignment: Mapping[str, object]) -> str:
		a = assignment["a"]
		b = assignment["b"]
		if a < b:  # type: ignore[operator]
			return "LESS"
		return "NOT_LESS"

	runner = _runner(("a", "b"), rule)
	proof = prove_threshold(
		runner,
		eligibility,
		"LESS",
		constraint=SymbolicConstraint(
			regions={
				"a": IntegerRegion.at_most(-1),
				"b": IntegerRegion.at_least(0),
			}
		),
	)
	assert proof.status is ProofStatus.UNSUPPORTED
	assert proof.unsupported is not None


def test_budget_boundaries_and_cumulative_ledger() -> None:
	eligibility = _eligibility()
	runner = _negative_rule_runner()
	negative = _region("t", IntegerRegion.at_most(-1))

	exhausted = prove_threshold(
		runner,
		eligibility,
		"NEG",
		constraint=negative,
		budget=ResourceBudget(max_forks=0),
	)
	assert exhausted.status is ProofStatus.INCOMPLETE
	assert exhausted.exhausted
	assert exhausted.proved is False
	assert exhausted.claim_strength is None
	assert exhausted.possible_verdicts is None

	exact_forks = prove_threshold(
		runner,
		eligibility,
		"NEG",
		constraint=negative,
		budget=ResourceBudget(max_forks=1),
	)
	assert exact_forks.status is ProofStatus.PROVEN
	assert exact_forks.forks == 1

	incomplete = prove_threshold(
		runner,
		eligibility,
		"NEG",
		constraint=negative,
		budget=ResourceBudget(max_evaluations=2),
	)
	assert incomplete.status is ProofStatus.INCOMPLETE
	assert incomplete.target_witness is None
	assert incomplete.observed_verdicts == ("NEG",)
	assert incomplete.possible_verdicts is None

	exact_evaluations = prove_threshold(
		runner,
		eligibility,
		"NEG",
		constraint=negative,
		budget=ResourceBudget(max_evaluations=3),
	)
	assert exact_evaluations.status is ProofStatus.PROVEN
	assert exact_evaluations.budget_usage.evaluations == 3

	no_completions = prove_threshold(
		runner,
		eligibility,
		"NEG",
		constraint=negative,
		budget=ResourceBudget(max_completions=0),
	)
	assert no_completions.status is ProofStatus.INCOMPLETE
	assert no_completions.exhausted
	assert no_completions.finite_contexts == 1
	assert no_completions.contexts_started == 0
	assert no_completions.contexts_completed == 0

	ledger = BudgetLedger(ResourceBudget(max_evaluations=10))
	ledger.charge(BudgetPool.EVALUATIONS)
	cumulative = prove_threshold(
		runner,
		eligibility,
		"NEG",
		constraint=negative,
		ledger=ledger,
	)
	assert cumulative.status is ProofStatus.PROVEN
	assert cumulative.budget_usage.evaluations == 4

	terminated = BudgetLedger(ResourceBudget(max_forks=0))
	with pytest.raises(BudgetExhausted):
		terminated.charge(BudgetPool.FORKS)
	with pytest.raises(BudgetExhausted):
		prove_threshold(
			runner,
			eligibility,
			"NEG",
			constraint=negative,
			ledger=terminated,
		)


def test_primitive_executor_raises_on_the_fork_guard() -> None:
	from morals.computation.proofs import _SymbolicExecutor

	eligibility = _eligibility()
	runner = _negative_rule_runner()
	effective = _region("t", IntegerRegion.at_most(-1))
	ledger = BudgetLedger(ResourceBudget(max_forks=0))
	executor = _SymbolicExecutor(runner, eligibility, effective, ledger, "NEG")
	with pytest.raises(BudgetExhausted) as raised:
		executor.run()
	assert raised.value.pool is BudgetPool.FORKS


def test_counterexample_is_preserved_after_a_later_unsupported_operation() -> None:
	eligibility = _eligibility()

	def rule(assignment: Mapping[str, object]) -> object:
		t = assignment["t"]
		if t < 0:  # type: ignore[operator]
			return "TARGET"
		if t < 10:  # type: ignore[operator]
			return "MID"
		return t + 1  # type: ignore[operator]

	runner = _runner(("t",), rule)
	proof = prove_threshold(runner, eligibility, "TARGET")
	assert proof.status is ProofStatus.COUNTEREXAMPLE
	assert proof.complete is False
	assert proof.exhausted is False
	assert proof.claim_strength is ClaimStrength.CONSERVATIVE
	assert proof.counterexample is not None
	assert proof.counterexample.verdict == "MID"
	assert proof.counterexample.replay_verified
	assert proof.unsupported is not None
	assert proof.possible_verdicts is None


def test_counterexample_is_preserved_after_a_later_budget_stop() -> None:
	eligibility = _eligibility()

	def rule(assignment: Mapping[str, object]) -> str:
		t = assignment["t"]
		if t < 0:  # type: ignore[operator]
			return "NEG"
		if t < 10:  # type: ignore[operator]
			return "MID"
		return "POS"

	runner = _runner(("t",), rule)
	proof = prove_threshold(
		runner,
		eligibility,
		"NEG",
		budget=ResourceBudget(max_evaluations=5),
	)
	assert proof.status is ProofStatus.COUNTEREXAMPLE
	assert proof.complete is False
	assert proof.exhausted
	assert proof.claim_strength is ClaimStrength.CONSERVATIVE
	assert proof.counterexample is not None
	assert proof.counterexample.replay_verified
	assert proof.counterexample.verdict in ("MID", "POS")
	assert proof.possible_verdicts is None


def test_sparse_finite_region_narrowing_reports_peak_storage() -> None:
	eligibility = _eligibility()
	assessment = _region("t", IntegerRegion.from_finite(tuple(range(100))))

	def rule(assignment: Mapping[str, object]) -> str:
		t = assignment["t"]
		if t < 25:  # type: ignore[operator]
			if t < 10:  # type: ignore[operator]
				return "LOW"
			return "MID"
		return "HIGH"

	runner = _runner(("t",), rule)
	proof = prove_threshold(runner, eligibility, "LOW", assessment=assessment)
	assert proof.status is ProofStatus.COUNTEREXAMPLE
	assert proof.complete
	assert proof.possible_verdicts is not None
	expected = {rule({"t": value}) for value in range(100)}
	assert set(proof.possible_verdicts) == expected
	assert proof.finite_region_peak >= 100
	assert proof.finite_region_peak > 0
	assert proof.budget_usage.validations >= 100


def test_finite_region_target_candidate_accounting() -> None:
	eligibility = _eligibility()
	assessment = _region("t", IntegerRegion.from_finite(tuple(range(100))))

	def rule(assignment: Mapping[str, object]) -> str:
		t = assignment["t"]
		if t < 10:  # type: ignore[operator]
			return "TARGET"
		return "OTHER"

	proof = prove_threshold(_runner(("t",), rule), eligibility, "TARGET", assessment=assessment)
	# Base 100 + true branch 10 + false branch 90. A retained target region
	# would add the 10 narrowed values after the true branch exits.
	assert proof.status is ProofStatus.COUNTEREXAMPLE
	assert proof.complete
	assert proof.finite_region_peak == 190
	assert proof.budget_usage.validations == 401
	assert proof.counterexample is not None
	assert proof.counterexample.assignment["t"] == 10
	assert proof.target_witness is None


def test_proven_finite_region_target_candidate_accounting() -> None:
	eligibility = _eligibility()
	assessment = _region("t", IntegerRegion.from_finite(tuple(range(100))))

	def rule(assignment: Mapping[str, object]) -> str:
		t = assignment["t"]
		if t < 10:  # type: ignore[operator]
			return "TARGET"
		return "TARGET"

	proof = prove_threshold(_runner(("t",), rule), eligibility, "TARGET", assessment=assessment)
	assert proof.status is ProofStatus.PROVEN
	# The target candidate is concrete; its 10-value region is not retained.
	assert proof.finite_region_peak == 190
	assert proof.budget_usage.validations == 311
	assert proof.target_witness is not None
	assert proof.target_witness.assignment["t"] == 0


def test_initial_effective_intersection_and_witness_selection_charges() -> None:
	eligibility = _eligibility()
	assessment = _region("t", IntegerRegion.from_finite(tuple(range(100))))

	def rule(assignment: Mapping[str, object]) -> str:
		return "TARGET"

	proof = prove_threshold(
		_runner(("t",), rule),
		eligibility,
		"TARGET",
		assessment=assessment,
		constraint=_region("t", IntegerRegion.at_most(49)),
	)
	assert proof.status is ProofStatus.PROVEN
	assert proof.finite_region_peak == 50
	assert proof.budget_usage.validations == 151
	assert proof.target_witness is not None
	assert proof.target_witness.assignment["t"] == 0


def test_attempted_forks_are_distinct_from_authorized_forks() -> None:
	eligibility = _eligibility()
	runner = _negative_rule_runner()
	negative = _region("t", IntegerRegion.at_most(-1))
	no_forks = prove_threshold(
		runner,
		eligibility,
		"NEG",
		constraint=negative,
		budget=ResourceBudget(max_forks=0),
	)
	assert no_forks.status is ProofStatus.INCOMPLETE
	assert no_forks.forks == 0
	assert no_forks.attempted_forks == 1
	assert no_forks.budget_usage.forks == 0
	assert no_forks.contexts_started == 1
	assert no_forks.contexts_completed == 0

	one_fork = prove_threshold(
		runner,
		eligibility,
		"NEG",
		constraint=negative,
		budget=ResourceBudget(max_forks=1),
	)
	assert one_fork.status is ProofStatus.PROVEN
	assert one_fork.forks == 1
	assert one_fork.attempted_forks == 1
	assert one_fork.budget_usage.forks == 1
	assert one_fork.contexts_started == 1
	assert one_fork.contexts_completed == 1


def test_two_fork_attempts_with_one_authorized_fork() -> None:
	eligibility = _eligibility()

	def rule(assignment: Mapping[str, object]) -> str:
		t = assignment["t"]
		if t < 0:  # type: ignore[operator]
			return "NEG"
		if t < 10:  # type: ignore[operator]
			return "MID"
		return "POS"

	proof = prove_threshold(
		_runner(("t",), rule),
		eligibility,
		"NEG",
		budget=ResourceBudget(max_forks=1),
	)
	assert proof.status is ProofStatus.INCOMPLETE
	assert proof.forks == 1
	assert proof.attempted_forks == 2
	assert proof.budget_usage.forks == 1
	assert proof.contexts_started == 1
	assert proof.contexts_completed == 0
	assert proof.target_witness is None


def test_reused_ledger_fork_accounting() -> None:
	eligibility = _eligibility()
	runner = _negative_rule_runner()
	negative = _region("t", IntegerRegion.at_most(-1))
	ledger = BudgetLedger(ResourceBudget(max_forks=2))
	ledger.charge(BudgetPool.FORKS)
	proof = prove_threshold(
		runner,
		eligibility,
		"NEG",
		constraint=negative,
		ledger=ledger,
	)
	assert proof.status is ProofStatus.PROVEN
	assert proof.forks == 1
	assert proof.attempted_forks == 1
	assert proof.budget_usage.forks == 2


def test_context_started_versus_completed_on_first_context_interruption() -> None:
	eligibility = _eligibility(finite=("flag",), domains={"flag": (False, True)})

	def rule(assignment: Mapping[str, object]) -> str:
		if assignment["flag"]:
			return "FLAG"
		return "OTHER"

	proof = prove_threshold(
		_runner(("t", "flag"), rule),
		eligibility,
		"FLAG",
		budget=ResourceBudget(max_evaluations=1),
	)
	assert proof.status is ProofStatus.INCOMPLETE
	assert proof.finite_contexts == 2
	assert proof.contexts_started == 1
	assert proof.contexts_completed == 0
	assert proof.complete is False
	assert proof.possible_verdicts is None


def test_large_sparse_assessment_does_not_enumerate_gaps() -> None:
	eligibility = _eligibility()
	large = 10**400
	assessment = _region("t", IntegerRegion.from_finite((-(large), large)))
	proof = prove_threshold(
		_negative_rule_runner(),
		eligibility,
		"NONNEG",
		assessment=assessment,
		constraint=_region("t", IntegerRegion.at_least(0)),
	)
	assert proof.status is ProofStatus.PROVEN
	assert proof.target_witness is not None
	assert proof.target_witness.assignment["t"] == large


def test_multi_leaf_independent_oracle() -> None:
	eligibility = _eligibility(symbolic=("a", "b"))

	def rule(assignment: Mapping[str, object]) -> str:
		a = assignment["a"]
		b = assignment["b"]
		if a < 0:  # type: ignore[operator]
			if b < 0:  # type: ignore[operator]
				return "BOTH_NEG"
			return "A_NEG"
		if b < 0:  # type: ignore[operator]
			return "B_NEG"
		return "NONE"

	runner = _runner(("a", "b"), rule)
	box = SymbolicConstraint(
		regions={
			"a": IntegerRegion.between(-3, 3),
			"b": IntegerRegion.between(-3, 3),
		}
	)
	proof = prove_threshold(runner, eligibility, "BOTH_NEG", constraint=box)
	expected: set[str] = set()
	for a in range(-3, 4):
		for b in range(-3, 4):
			expected.add(rule({"a": a, "b": b}))
	assert proof.complete
	assert proof.possible_verdicts is not None
	assert set(proof.possible_verdicts) == expected
	assert proof.status is ProofStatus.COUNTEREXAMPLE


def test_nested_executor_has_no_shared_forced_state() -> None:
	eligibility = _eligibility()

	inner_eligibility = _eligibility(engine_id="inner")
	inner_runner = _runner(("t",), _proven_negative_rule, engine_id="inner")
	inner_results: list[ProofStatus] = []

	def outer_rule(assignment: Mapping[str, object]) -> str:
		t = assignment["t"]
		if t < 0:  # type: ignore[operator]
			inner = prove_threshold(
				inner_runner,
				inner_eligibility,
				"NEG",
				constraint=_region("t", IntegerRegion.at_most(-1)),
			)
			inner_results.append(inner.status)
			return "NEG"
		return "NONNEG"

	outer_runner = _runner(("t",), outer_rule)
	proof = prove_threshold(
		outer_runner,
		eligibility,
		"NEG",
		constraint=_region("t", IntegerRegion.at_most(-1)),
	)
	assert proof.status is ProofStatus.PROVEN
	assert inner_results
	assert all(status is ProofStatus.PROVEN for status in inner_results)


def test_proof_is_deterministic_and_frozen() -> None:
	eligibility = _eligibility()
	runner = _negative_rule_runner()
	first = prove_threshold(
		runner, eligibility, "NEG", constraint=_region("t", IntegerRegion.at_most(-1))
	)
	second = prove_threshold(
		runner, eligibility, "NEG", constraint=_region("t", IntegerRegion.at_most(-1))
	)
	assert first == second
	assert first.target_witness is not None
	with pytest.raises(TypeError):
		first.target_witness.assignment["t"] = 4  # type: ignore[index]
	with pytest.raises(InvalidProofInput):
		replace(first, complete=False)
	with pytest.raises(InvalidProofInput):
		replace(first, observed_verdicts=("NONNEG",))
	with pytest.raises(InvalidProofInput):
		Eligibility(
			engine_id="synthetic",
			engine_revision="0" * 64,
			analysis_revision="1" * 64,
			fragment_id="x",
			fragment_version="1",
			manifest_version="1",
			manifest_digest="2" * 64,
			symbolic_leaves=("t", "t"),
			finite_leaves=(),
			finite_domains={},
		)


def _record_fixtures() -> Tuple[
	ThresholdProof,
	ThresholdProof,
	ThresholdProof,
	ThresholdProof,
	ThresholdProof,
	ThresholdProof,
	ThresholdProof,
]:
	eligibility = _eligibility()
	negative = _negative_rule_runner()
	negative_region = _region("t", IntegerRegion.at_most(-1))
	proven = prove_threshold(negative, eligibility, "NEG", constraint=negative_region)
	counter = prove_threshold(
		negative, eligibility, "NEG", constraint=_region("t", IntegerRegion.at_most(0))
	)
	inconsistent = prove_threshold(
		negative,
		eligibility,
		"NEG",
		constraint=_region("t", IntegerRegion.from_finite(())),
	)
	incomplete = prove_threshold(
		negative,
		eligibility,
		"NEG",
		constraint=negative_region,
		budget=ResourceBudget(max_evaluations=1),
	)

	def failing_rule(assignment: Mapping[str, object]) -> Verdict:
		t = assignment["t"]
		if t < 0:  # type: ignore[operator]
			return Verdict.failure("boom")
		return Verdict.verdict("OK")

	failure = prove_threshold(_runner(("t",), failing_rule), eligibility, "OK")

	def unsupported_rule(assignment: Mapping[str, object]) -> str:
		return str(int(assignment["t"]))  # type: ignore[call-overload]

	unsupported = prove_threshold(
		_runner(("t",), unsupported_rule),
		eligibility,
		"TARGET",
		constraint=negative_region,
	)

	def preserved_rule(assignment: Mapping[str, object]) -> str:
		t = assignment["t"]
		if t < 0:  # type: ignore[operator]
			return "TARGET"
		if t < 10:  # type: ignore[operator]
			return "MID"
		return "POS"

	preserved = prove_threshold(
		_runner(("t",), preserved_rule),
		eligibility,
		"TARGET",
		budget=ResourceBudget(max_evaluations=5),
	)
	return proven, counter, inconsistent, incomplete, failure, unsupported, preserved


def test_proven_record_rejects_contradictory_replacement() -> None:
	proven, counter, _, _, _, _, _ = _record_fixtures()
	assert proven.eligibility is not None
	assert proven.target_witness is not None
	assert counter.counterexample is not None
	with pytest.raises(InvalidProofInput):
		replace(proven, engine_id="another_engine")
	with pytest.raises(InvalidProofInput):
		replace(proven, effective_domain=_region("t", IntegerRegion.from_finite(())))
	with pytest.raises(InvalidProofInput):
		replace(proven, target_witness=replace(proven.target_witness, verdict="JUST"))
	with pytest.raises(InvalidProofInput):
		replace(
			proven,
			target_witness=SymbolicWitness(
				assignment={"t": 0},
				verdict="NEG",
				failure_kind=None,
				path_condition=(),
				replay_verified=True,
			),
		)
	with pytest.raises(InvalidProofInput):
		replace(proven, failure_kinds={"boom": 1})
	in_domain_counter = SymbolicWitness(
		assignment={"t": -1},
		verdict="JUST",
		failure_kind=None,
		path_condition=(),
		replay_verified=True,
	)
	with pytest.raises(InvalidProofInput):
		replace(proven, counterexample=in_domain_counter)
	with pytest.raises(InvalidProofInput):
		replace(proven, exhausted=True, exhausted_reason="late stop")
	with pytest.raises(InvalidProofInput):
		replace(proven, unsupported="late unsupported", remedy="fix it")
	with pytest.raises(InvalidProofInput):
		replace(proven, contexts_completed=0)
	with pytest.raises(InvalidProofInput):
		replace(proven, attempted_forks=proven.forks + 2)


def test_counterexample_record_rejects_contradictory_replacement() -> None:
	proven, counter, _, _, _, _, preserved = _record_fixtures()
	assert counter.counterexample is not None
	assert proven.target_witness is not None
	assert preserved.counterexample is not None
	with pytest.raises(InvalidProofInput):
		replace(counter, claim_strength=ClaimStrength.CONSERVATIVE)
	with pytest.raises(InvalidProofInput):
		replace(counter, observed_verdicts=("NEG",))
	with pytest.raises(InvalidProofInput):
		replace(counter, target_witness=proven.target_witness)
	with pytest.raises(InvalidProofInput):
		replace(counter, complete=True, exhausted=True, exhausted_reason="late stop")
	with pytest.raises(InvalidProofInput):
		replace(preserved, claim_strength=ClaimStrength.MATHEMATICAL)
	with pytest.raises(InvalidProofInput):
		replace(preserved, complete=True)
	with pytest.raises(InvalidProofInput):
		replace(preserved, exhausted=False, exhausted_reason=None)
	with pytest.raises(InvalidProofInput):
		replace(preserved, remedy="unrelated remedy")
	assert preserved.possible_verdicts is None


def test_failure_record_rejects_a_successful_failure_witness() -> None:
	_, _, _, _, failure, _, _ = _record_fixtures()
	assert failure.failure_witness is not None
	with pytest.raises(InvalidProofInput):
		replace(
			failure,
			failure_witness=replace(failure.failure_witness, verdict="OK", failure_kind=None),
		)
	with pytest.raises(InvalidProofInput):
		replace(failure, failure_kinds={})
	with pytest.raises(InvalidProofInput):
		replace(failure, claim_strength=ClaimStrength.CONSERVATIVE)


def test_inconsistent_record_rejects_evidence_or_incomplete_claim() -> None:
	_, _, inconsistent, _, _, _, _ = _record_fixtures()
	assert inconsistent.possible_verdicts == ()
	with pytest.raises(InvalidProofInput):
		replace(inconsistent, complete=False)
	with pytest.raises(InvalidProofInput):
		replace(inconsistent, observed_verdicts=("NEG",))
	with pytest.raises(InvalidProofInput):
		replace(inconsistent, attempted_forks=1)
	with pytest.raises(InvalidProofInput):
		replace(inconsistent, claim_strength=ClaimStrength.MATHEMATICAL)
	proven, _, _, _, _, _, _ = _record_fixtures()
	assert proven.target_witness is not None
	with pytest.raises(InvalidProofInput):
		replace(inconsistent, target_witness=proven.target_witness)
	with pytest.raises(InvalidProofInput):
		replace(inconsistent, finite_contexts=1)


def test_unsupported_and_incomplete_records_reject_exhaustive_claims() -> None:
	proven, counter, _, incomplete, _, unsupported, _ = _record_fixtures()
	assert counter.counterexample is not None
	assert proven.target_witness is not None
	assert unsupported.possible_verdicts is None
	assert incomplete.possible_verdicts is None
	with pytest.raises(InvalidProofInput):
		replace(unsupported, complete=True)
	with pytest.raises(InvalidProofInput):
		replace(unsupported, claim_strength=ClaimStrength.MATHEMATICAL)
	in_domain_counter = SymbolicWitness(
		assignment={"t": -1},
		verdict="JUST",
		failure_kind=None,
		path_condition=(),
		replay_verified=True,
	)
	with pytest.raises(InvalidProofInput):
		replace(unsupported, counterexample=in_domain_counter)
	with pytest.raises(InvalidProofInput):
		replace(incomplete, complete=True)
	with pytest.raises(InvalidProofInput):
		replace(incomplete, claim_strength=ClaimStrength.MATHEMATICAL)
	with pytest.raises(InvalidProofInput):
		replace(incomplete, unsupported="late unsupported", remedy="fix it")
	with pytest.raises(InvalidProofInput):
		replace(incomplete, target_witness=proven.target_witness)


def test_witness_assignments_must_cover_leaves_and_effective_domain() -> None:
	multi_eligibility = _eligibility(symbolic=("a", "b"))

	def constant(assignment: Mapping[str, object]) -> str:
		return "TARGET"

	multi = prove_threshold(_runner(("a", "b"), constant), multi_eligibility, "TARGET")
	assert multi.target_witness is not None
	with pytest.raises(InvalidProofInput):
		replace(
			multi,
			target_witness=replace(multi.target_witness, assignment={"a": 0}),
		)
	bounded = prove_threshold(
		_runner(("a", "b"), constant),
		multi_eligibility,
		"TARGET",
		constraint=_region("a", IntegerRegion.at_most(-1)),
	)
	assert bounded.target_witness is not None
	with pytest.raises(InvalidProofInput):
		replace(
			bounded,
			target_witness=replace(bounded.target_witness, assignment={"a": 0, "b": 0}),
		)

	finite_eligibility = _eligibility(finite=("flag",), domains={"flag": (False, True)})
	finite = prove_threshold(
		_runner(("t", "flag"), constant),
		finite_eligibility,
		"TARGET",
		constraint=SymbolicConstraint(finite_values={"flag": (True,)}),
	)
	assert finite.target_witness is not None
	with pytest.raises(InvalidProofInput):
		replace(
			finite,
			target_witness=replace(finite.target_witness, assignment={"t": 0}),
		)
	with pytest.raises(InvalidProofInput):
		replace(
			finite,
			target_witness=replace(finite.target_witness, assignment={"t": 0, "flag": False}),
		)


def test_witness_rejects_a_false_path_literal() -> None:
	with pytest.raises(InvalidProofInput):
		SymbolicWitness(
			assignment={"t": 0},
			verdict="NEG",
			failure_kind=None,
			path_condition=(SymbolicLiteral("t", SymbolicRelation.LESS_THAN, 0, True),),
			replay_verified=True,
		)
	with pytest.raises(InvalidProofInput):
		SymbolicWitness(
			assignment={"t": -1},
			verdict="NEG",
			failure_kind="boom",
			path_condition=(),
			replay_verified=True,
		)


def test_threshold_proof_unsupported_factory() -> None:
	from morals.computation import BudgetUsage

	proof = ThresholdProof.unsupported_result(
		engine_id="utilitarian",
		action="probe",
		target="GOOD",
		reason="no audited fragment",
		remedy="use a finite analysis",
		budget_usage=BudgetUsage(),
	)
	assert proof.status is ProofStatus.UNSUPPORTED
	assert proof.proved is False
	assert proof.claim_strength is None
	assert proof.unsupported == "no audited fragment"
	assert proof.remedy == "use a finite analysis"
