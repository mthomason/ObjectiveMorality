# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Exact enumeration, determination, failure accounting, and exhaustion."""

from __future__ import annotations

import itertools
from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import cast

import pytest

from morals.computation import (
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	ClaimStrength,
	Constraint,
	DeclaredDomain,
	Determination,
	FunctionClassifier,
	InconsistentConstraint,
	InconsistentDomain,
	ResourceBudget,
	Scan,
	ScanStatus,
	SufficiencyKind,
	constant_classifier,
	function_classifier,
	scan,
)

_BOOLS = (False, True)


def _domain(**values: tuple[object, ...]) -> DeclaredDomain:
	return DeclaredDomain(dict(values))


def _circuit(values: Mapping[str, object]) -> str:
	return "1" if (values["a"] or (values["b"] and values["c"])) else "0"


def _majority(values: Mapping[str, object]) -> str:
	return "1" if sum(1 for value in values.values() if value) >= 2 else "0"


def _threshold(values: Mapping[str, object]) -> str:
	total = cast(int, values["x"]) + cast(int, values["y"]) + cast(int, values["z"])
	return "1" if total >= 2 else "0"


def _partial(values: Mapping[str, object]) -> str:
	if values["x"] == 0:
		return "V"
	raise OverflowError("boom")


def _always_overflow(_values: Mapping[str, object]) -> str:
	raise OverflowError("always")


def _two(values: Mapping[str, object]) -> str:
	return "A" if values["x"] == 0 else "B"


def _point_scans_match_oracle(
	classifier: FunctionClassifier,
	domain: DeclaredDomain,
	oracle: Callable[[Mapping[str, object]], str],
) -> None:
	"""Compare every singleton completion's scan with an independent oracle."""
	leaves = classifier.leaves
	per_leaf = [domain.values[leaf] for leaf in leaves]
	for combo in itertools.product(*per_leaf):
		assignment = dict(zip(leaves, combo))
		point = scan(classifier, Constraint.point(assignment), domain)
		assert point.determination is Determination.UNCONDITIONAL
		assert point.witnessed == frozenset({oracle(assignment)})


def test_s1_partial_success_plus_failure_is_conditional() -> None:
	classifier = function_classifier("partial", ("x",), _partial)
	result = scan(classifier, Constraint({}), _domain(x=(0, 1)))
	assert result.status is ScanStatus.EXHAUSTIVE
	assert result.total_completions == 2
	assert result.evaluations == 2
	assert result.successful == 1
	assert result.failures == {"overflow": 1}
	assert result.witnessed == frozenset({"V"})
	assert result.upper_bound == frozenset({"V"})
	assert result.determination is Determination.CONDITIONAL_ON_SUCCESS
	assert result.sufficiency("V") is SufficiencyKind.CONDITIONAL_ONLY
	assert result.sufficient_for("V") is False
	assert result.sufficient_for("V", require_unconditional=False) is True
	assert result.determined is False
	assert result.determined_conditional is True
	assert result.claim_strength is ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN


def test_s2_empty_domain_is_rejected() -> None:
	classifier = constant_classifier(("x",), "V")
	with pytest.raises(InconsistentDomain):
		scan(classifier, Constraint({}), _domain(x=()))


def test_s2b_empty_constraint_is_inconsistent() -> None:
	classifier = constant_classifier(("x",), "V")
	with pytest.raises(InconsistentConstraint):
		scan(classifier, Constraint({"x": ()}), _domain(x=(0, 1)))


def test_s8_all_failures_is_not_determined() -> None:
	classifier = function_classifier("fail", ("x",), _always_overflow)
	result = scan(classifier, Constraint({}), _domain(x=(0, 1)))
	assert result.determination is Determination.NOT_DETERMINED
	assert result.successful == 0
	assert result.evaluations == 2
	assert result.failures == {"overflow": 2}
	assert result.witnessed == frozenset()
	assert result.upper_bound == frozenset()
	assert result.sufficiency("V") is SufficiencyKind.NOT_SUFFICIENT
	assert result.sufficient_for("V") is False


def test_constant_classifier_is_unconditional() -> None:
	classifier = constant_classifier(("a", "b"), "V")
	domain = DeclaredDomain({"a": _BOOLS, "b": _BOOLS})
	result = scan(classifier, Constraint({}), domain)
	assert result.total_completions == 4
	assert result.successful == 4
	assert result.failures == {}
	assert result.witnessed == frozenset({"V"})
	assert result.determination is Determination.UNCONDITIONAL
	assert result.sufficient_for("V") is True
	assert result.sufficient_for("V", require_unconditional=False) is True


def test_two_verdicts_are_not_determined() -> None:
	classifier = function_classifier("two", ("x",), _two)
	result = scan(classifier, Constraint({}), _domain(x=(0, 1)))
	assert result.determination is Determination.NOT_DETERMINED
	assert result.witnessed == frozenset({"A", "B"})
	assert result.sufficient_for("A") is False
	assert result.sufficiency("A") is SufficiencyKind.NOT_SUFFICIENT


def test_circuit_full_scan_and_point_constraints() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = DeclaredDomain({"a": _BOOLS, "b": _BOOLS, "c": _BOOLS})
	full = scan(classifier, Constraint({}), domain)
	assert full.total_completions == 8
	assert full.successful == 8
	assert full.witnessed == frozenset({"0", "1"})
	assert full.determination is Determination.NOT_DETERMINED
	_point_scans_match_oracle(classifier, domain, _circuit)

	a_true = scan(classifier, Constraint({"a": (True,)}), domain)
	assert a_true.determination is Determination.UNCONDITIONAL
	assert a_true.sufficient_for("1") is True

	b_true = scan(classifier, Constraint({"b": (True,)}), domain)
	assert b_true.determination is Determination.NOT_DETERMINED
	assert b_true.sufficient_for("1") is False

	one = scan(classifier, Constraint.point({"a": False, "b": True, "c": True}), domain)
	assert one.total_completions == 1
	assert one.witnessed == frozenset({"1"})
	assert one.determination is Determination.UNCONDITIONAL


def test_majority_full_scan_and_sufficient_pair() -> None:
	classifier = function_classifier("majority", ("a", "b", "c"), _majority)
	domain = DeclaredDomain({"a": _BOOLS, "b": _BOOLS, "c": _BOOLS})
	full = scan(classifier, Constraint({}), domain)
	assert full.total_completions == 8
	assert full.witnessed == frozenset({"0", "1"})
	assert full.determination is Determination.NOT_DETERMINED
	_point_scans_match_oracle(classifier, domain, _majority)

	pair = scan(classifier, Constraint({"a": (True,), "b": (True,)}), domain)
	assert pair.determination is Determination.UNCONDITIONAL
	assert pair.sufficient_for("1") is True


def test_weighted_threshold_matches_oracle() -> None:
	classifier = function_classifier("threshold", ("x", "y", "z"), _threshold)
	domain = DeclaredDomain({"x": (0, 1, 2), "y": (0, 1, 2), "z": (0, 1, 2)})
	full = scan(classifier, Constraint({}), domain)
	assert full.total_completions == 27
	assert full.successful == 27
	assert full.witnessed == frozenset({"0", "1"})
	assert full.determination is Determination.NOT_DETERMINED
	_point_scans_match_oracle(classifier, domain, _threshold)

	sufficient = scan(classifier, Constraint({"x": (2,), "y": (0,)}), domain)
	assert sufficient.determination is Determination.UNCONDITIONAL
	assert sufficient.sufficient_for("1") is True


def test_scan_is_deterministic() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = DeclaredDomain({"a": _BOOLS, "b": _BOOLS, "c": _BOOLS})
	first = scan(classifier, Constraint({}), domain)
	second = scan(classifier, Constraint({}), domain)
	assert first == second


def test_witness_assignment_is_read_only() -> None:
	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = DeclaredDomain({"a": _BOOLS, "b": _BOOLS, "c": _BOOLS})
	result = scan(classifier, Constraint({}), domain)
	witness = result.witnesses["1"]
	with pytest.raises(TypeError):
		cast(dict[str, object], witness)["a"] = True


def test_incomplete_scan_never_claims_sufficiency() -> None:
	classifier = constant_classifier(("a", "b"), "V")
	domain = DeclaredDomain({"a": _BOOLS, "b": _BOOLS})
	result = scan(classifier, Constraint({}), domain, budget=ResourceBudget(max_evaluations=3))
	assert result.status is ScanStatus.EXHAUSTED
	assert result.total_completions == 4
	assert result.evaluations == 3
	assert result.successful == 3
	assert result.witnessed == frozenset({"V"})
	assert result.upper_bound is None
	assert result.determination is Determination.UNKNOWN
	assert result.sufficiency("V") is SufficiencyKind.UNKNOWN
	assert result.sufficient_for("V") is None
	assert result.claim_strength is ClaimStrength.EMPIRICAL
	assert result.exhausted_reason == "max_evaluations"


def test_exhaustion_stops_calling_the_classifier() -> None:
	calls: list[Mapping[str, object]] = []

	def counting(values: Mapping[str, object]) -> str:
		calls.append(values)
		return "V"

	classifier = function_classifier("counting", ("a", "b"), counting)
	domain = DeclaredDomain({"a": _BOOLS, "b": _BOOLS})
	result = scan(classifier, Constraint({}), domain, budget=ResourceBudget(max_evaluations=3))
	assert result.evaluations == 3
	assert len(calls) == 3


def test_cumulative_ledger_across_scans() -> None:
	classifier = constant_classifier(("x",), "V")
	domain = _domain(x=(0, 1))
	ledger = BudgetLedger(ResourceBudget(max_evaluations=3))
	first = scan(classifier, Constraint({}), domain, ledger=ledger)
	assert first.status is ScanStatus.EXHAUSTIVE
	assert first.evaluations == 2
	second = scan(classifier, Constraint({}), domain, ledger=ledger)
	assert second.status is ScanStatus.EXHAUSTED
	assert second.evaluations == 1
	assert ledger.usage().evaluations == 3


def test_completions_cap_is_hard_and_before_evaluation() -> None:
	calls: list[Mapping[str, object]] = []

	def counting(values: Mapping[str, object]) -> str:
		calls.append(values)
		return "V"

	classifier = function_classifier("counting", ("a", "b"), counting)
	domain = DeclaredDomain({"a": _BOOLS, "b": _BOOLS})
	with pytest.raises(BudgetExhausted) as info:
		scan(classifier, Constraint({}), domain, budget=ResourceBudget(max_completions=3))
	assert info.value.hard is True
	assert info.value.pool.value == "completions"
	assert calls == []


def test_validation_exhaustion_happens_before_evaluation() -> None:
	calls: list[Mapping[str, object]] = []

	def counting(values: Mapping[str, object]) -> str:
		calls.append(values)
		return "V"

	classifier = function_classifier("counting", ("x",), counting)
	domain = _domain(x=(0, 1))
	with pytest.raises(BudgetExhausted) as info:
		scan(classifier, Constraint({}), domain, budget=ResourceBudget(max_validations=1))
	assert info.value.hard is False
	assert calls == []


def test_empty_classifier_is_a_constant() -> None:
	classifier = function_classifier("constant0", (), lambda _values: "V")
	result = scan(classifier, Constraint({}), DeclaredDomain({}))
	assert result.total_completions == 1
	assert result.evaluations == 1
	assert result.successful == 1
	assert result.witnessed == frozenset({"V"})
	assert result.determination is Determination.UNCONDITIONAL
	assert result.sufficient_for("V") is True


def test_scan_rejects_ledger_and_budget_together() -> None:
	classifier = constant_classifier(("x",), "V")
	with pytest.raises(ValueError):
		scan(
			classifier,
			Constraint({}),
			_domain(x=(0, 1)),
			ledger=BudgetLedger(),
			budget=ResourceBudget(),
		)


def test_scan_record_rejects_inconsistent_counts() -> None:
	with pytest.raises(ValueError):
		Scan(
			status=ScanStatus.EXHAUSTIVE,
			total_completions=1,
			evaluations=1,
			successful=0,
			failures={},
			witnessed=frozenset(),
			witnesses={},
			upper_bound=frozenset(),
			claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
			budget_usage=BudgetLedger().usage(),
		)


def _two_verdicts(values: Mapping[str, object]) -> str:
	return "A" if values["x"] == 0 else "B"


def test_incomplete_scan_with_counterexample_refutes_sufficiency() -> None:
	classifier = function_classifier("two", ("x",), _two_verdicts)
	domain = DeclaredDomain({"x": (0, 1, 2, 3)})
	result = scan(classifier, Constraint({}), domain, budget=ResourceBudget(max_evaluations=2))
	# 2 of 4 completions evaluated: x=0 ("A") and x=1 ("B").
	assert result.status is ScanStatus.EXHAUSTED
	assert result.evaluations == 2
	assert result.witnessed == frozenset({"A", "B"})
	assert result.upper_bound is None
	assert result.determination is Determination.UNKNOWN
	# A counterexample is known for any target: witnessed verdicts differ from it.
	assert result.sufficiency("A") is SufficiencyKind.NOT_SUFFICIENT
	assert result.sufficiency("B") is SufficiencyKind.NOT_SUFFICIENT
	assert result.sufficiency("C") is SufficiencyKind.NOT_SUFFICIENT
	assert result.sufficient_for("A") is False
	assert result.sufficient_for("B") is False


def test_incomplete_scan_with_only_target_is_unknown() -> None:
	classifier = constant_classifier(("a", "b"), "V")
	domain = DeclaredDomain({"a": _BOOLS, "b": _BOOLS})
	result = scan(classifier, Constraint({}), domain, budget=ResourceBudget(max_evaluations=3))
	assert result.status is ScanStatus.EXHAUSTED
	assert result.witnessed == frozenset({"V"})
	# Only "V" witnessed, but the scan is incomplete: unknown, not refuted.
	assert result.sufficiency("V") is SufficiencyKind.UNKNOWN
	assert result.sufficient_for("V") is None
	# A different target is refuted by the witnessed "V".
	assert result.sufficiency("W") is SufficiencyKind.NOT_SUFFICIENT
	assert result.sufficient_for("W") is False


def test_exhaustive_requires_evaluations_equal_total() -> None:
	with pytest.raises(ValueError):
		Scan(
			status=ScanStatus.EXHAUSTIVE,
			total_completions=4,
			evaluations=3,
			successful=3,
			failures={},
			witnessed=frozenset({"V"}),
			witnesses={"V": {"a": True, "b": True}},
			upper_bound=frozenset({"V"}),
			claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
			budget_usage=BudgetLedger().usage(),
		)


def test_exhausted_requires_evaluations_less_than_total() -> None:
	with pytest.raises(ValueError):
		Scan(
			status=ScanStatus.EXHAUSTED,
			total_completions=2,
			evaluations=2,
			successful=2,
			failures={},
			witnessed=frozenset({"V"}),
			witnesses={"V": {"x": 0}},
			upper_bound=None,
			claim_strength=ClaimStrength.EMPIRICAL,
			budget_usage=BudgetLedger().usage(),
		)


def test_contradictory_records_are_rejected() -> None:
	# evaluations != successful + failures
	with pytest.raises(ValueError):
		Scan(
			status=ScanStatus.EXHAUSTIVE,
			total_completions=1,
			evaluations=1,
			successful=0,
			failures={},
			witnessed=frozenset({"V"}),
			witnesses={"V": {"x": 0}},
			upper_bound=frozenset({"V"}),
			claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
			budget_usage=BudgetLedger().usage(),
		)
	# successful < number of witnessed verdicts
	with pytest.raises(ValueError):
		Scan(
			status=ScanStatus.EXHAUSTIVE,
			total_completions=2,
			evaluations=2,
			successful=1,
			failures={},
			witnessed=frozenset({"A", "B"}),
			witnesses={"A": {"x": 0}, "B": {"x": 1}},
			upper_bound=frozenset({"A", "B"}),
			claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
			budget_usage=BudgetLedger().usage(),
		)
	# witnesses disagree with witnessed
	with pytest.raises(ValueError):
		Scan(
			status=ScanStatus.EXHAUSTIVE,
			total_completions=1,
			evaluations=1,
			successful=1,
			failures={},
			witnessed=frozenset({"V"}),
			witnesses={"W": {"x": 0}},
			upper_bound=frozenset({"V"}),
			claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
			budget_usage=BudgetLedger().usage(),
		)


def test_witnesses_are_deeply_immutable_even_when_constructed_directly() -> None:
	source_list = [1, 2]
	scan_record = Scan(
		status=ScanStatus.EXHAUSTIVE,
		total_completions=1,
		evaluations=1,
		successful=1,
		failures={},
		witnessed=frozenset({"V"}),
		witnesses={"V": {"a": source_list, "b": {"k": 3}}},
		upper_bound=frozenset({"V"}),
		claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
		budget_usage=BudgetLedger().usage(),
	)
	witness = scan_record.witnesses["V"]
	# The witness value is a frozen tuple, not the caller's list.
	assert witness["a"] == (1, 2)
	with pytest.raises(TypeError):
		cast(dict[str, object], witness)["a"] = (9,)
	# Mutating the source after construction does not change the stored witness.
	source_list.append(3)
	assert witness["a"] == (1, 2)
	# The nested mapping is also read-only.
	assert witness["b"] == {"k": 3}
	with pytest.raises(TypeError):
		cast(dict[str, object], witness["b"])["k"] = 9


def test_witnesses_snapshot_mapping_proxies_after_construction() -> None:
	backing: dict[str, object] = {"a": 1}
	scan_record = Scan(
		status=ScanStatus.EXHAUSTIVE,
		total_completions=1,
		evaluations=1,
		successful=1,
		failures={},
		witnessed=frozenset({"V"}),
		witnesses={"V": {"x": MappingProxyType(backing)}},
		upper_bound=frozenset({"V"}),
		claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
		budget_usage=BudgetLedger().usage(),
	)
	backing["a"] = 2
	assert scan_record.witnesses["V"]["x"] == {"a": 1}


def test_inconsistent_scan_is_not_vacuous_sufficiency() -> None:
	result = Scan.inconsistent()
	assert result.status is ScanStatus.EXHAUSTIVE
	assert result.total_completions == 0
	assert result.evaluations == 0
	assert result.determination is Determination.INCONSISTENT
	assert result.sufficiency("V") is SufficiencyKind.INCONSISTENT
	assert result.sufficient_for("V") is False
	assert result.sufficient_for("V", require_unconditional=False) is False


def test_function_classifier_reraises_budget_exhaustion() -> None:
	def raising(_values: Mapping[str, object]) -> str:
		ledger = BudgetLedger(ResourceBudget(max_states=0))
		ledger.charge(BudgetPool.STATES)
		return "unreachable"

	classifier = function_classifier("raising", ("x",), raising)
	with pytest.raises(BudgetExhausted) as info:
		classifier.evaluate({"x": 0})
	assert info.value.hard is True
	assert info.value.pool is BudgetPool.STATES


def _fails_at_two(values: Mapping[str, object]) -> str:
	if values["x"] == 2:
		raise OverflowError("boom")
	return "V"


def test_incomplete_failure_refutes_unconditional_but_not_conditional() -> None:
	classifier = function_classifier("partial", ("x",), _fails_at_two)
	domain = DeclaredDomain({"x": (0, 1, 2, 3)})
	result = scan(classifier, Constraint({}), domain, budget=ResourceBudget(max_evaluations=3))
	# Evaluates x=0 (V), x=1 (V), x=2 (overflow), then the cap stops before x=3.
	assert result.status is ScanStatus.EXHAUSTED
	assert result.evaluations == 3
	assert result.witnessed == frozenset({"V"})
	assert result.failures == {"overflow": 1}
	assert result.determination is Determination.UNKNOWN
	# A witnessed failure refutes unconditional sufficiency.
	assert result.sufficiency("V", conditional=False) is SufficiencyKind.NOT_SUFFICIENT
	assert result.sufficient_for("V") is False
	# Conditional sufficiency remains unknown: only "V" has been witnessed.
	assert result.sufficiency("V", conditional=True) is SufficiencyKind.UNKNOWN
	assert result.sufficient_for("V", require_unconditional=False) is None


def test_successful_without_witness_is_rejected() -> None:
	with pytest.raises(ValueError):
		Scan(
			status=ScanStatus.EXHAUSTIVE,
			total_completions=1,
			evaluations=1,
			successful=1,
			failures={},
			witnessed=frozenset(),
			witnesses={},
			upper_bound=frozenset(),
			claim_strength=ClaimStrength.EXHAUSTIVE_DECLARED_DOMAIN,
			budget_usage=BudgetLedger().usage(),
		)


def test_zero_failure_count_is_rejected() -> None:
	with pytest.raises(ValueError):
		Scan(
			status=ScanStatus.EXHAUSTED,
			total_completions=2,
			evaluations=1,
			successful=1,
			failures={"overflow": 0},
			witnessed=frozenset({"V"}),
			witnesses={"V": {"x": 0}},
			upper_bound=None,
			claim_strength=ClaimStrength.EMPIRICAL,
			budget_usage=BudgetLedger().usage(),
		)


def test_product_guard_stops_before_enumeration() -> None:
	calls: list[Mapping[str, object]] = []

	def counting(values: Mapping[str, object]) -> str:
		calls.append(values)
		return "V"

	classifier = function_classifier("counting", ("a", "b"), counting)
	domain = DeclaredDomain({"a": tuple(range(500)), "b": tuple(range(500))})
	with pytest.raises(BudgetExhausted) as info:
		scan(classifier, Constraint({}), domain, budget=ResourceBudget(max_completions=100_000))
	assert info.value.hard is True
	assert info.value.pool is BudgetPool.COMPLETIONS
	assert calls == []


def _semantic_fields(result: Scan) -> tuple[object, ...]:
	return (
		result.status,
		result.total_completions,
		result.evaluations,
		result.successful,
		result.failures,
		result.witnessed,
		result.witnesses,
		result.upper_bound,
		result.claim_strength,
		result.exhausted_reason,
	)


def test_prevalidated_scan_core_matches_public_scan() -> None:
	from morals.computation.space import _scan_core

	classifier = function_classifier("circuit", ("a", "b", "c"), _circuit)
	domain = _domain(a=_BOOLS, b=_BOOLS, c=_BOOLS)
	constraint = Constraint({"a": (True,), "b": (False, True)})
	reference = scan(classifier, constraint, domain)
	core = _scan_core(classifier, constraint, domain, BudgetLedger(), charge_product=False)
	assert _semantic_fields(core) == _semantic_fields(reference)
	assert core.complete is True

	reference_partial = scan(
		classifier,
		constraint,
		domain,
		budget=ResourceBudget(max_evaluations=1),
	)
	core_partial = _scan_core(
		classifier,
		constraint,
		domain,
		BudgetLedger(ResourceBudget(max_evaluations=1)),
		charge_product=False,
	)
	assert _semantic_fields(core_partial) == _semantic_fields(reference_partial)
	assert core_partial.status is ScanStatus.EXHAUSTED


def test_prevalidated_scan_core_rejects_widened_or_malformed_candidates() -> None:
	from morals.computation.space import _scan_core

	classifier = constant_classifier(("a",), "V")
	domain = _domain(a=(True,))
	with pytest.raises(ValueError):
		_scan_core(
			classifier,
			Constraint._from_frozen({"a": (False,)}),
			domain,
			BudgetLedger(),
			charge_product=False,
		)
	with pytest.raises(ValueError):
		_scan_core(
			classifier,
			Constraint._from_frozen({"unknown": (True,)}),
			domain,
			BudgetLedger(),
			charge_product=False,
		)
	with pytest.raises(ValueError):
		# Equality membership would conflate True and 1; canonical keys do not.
		_scan_core(
			classifier,
			Constraint._from_frozen({"a": (1,)}),
			domain,
			BudgetLedger(),
			charge_product=False,
		)
	with pytest.raises(ValueError):
		Constraint._from_frozen({"a": ()})


def test_trusted_constraint_builder_snapshots_the_outer_mapping() -> None:
	source = {"a": (True,)}
	constraint = Constraint._from_frozen(source)
	source["a"] = (False,)
	assert constraint.allowed == {"a": (True,)}
	assert constraint.allowed is not source
