# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Non-philosophical examples with independent exhaustive reference oracles.

The examples exercise the generic classifier, domain, constraint, enumeration,
determination, and sufficiency contracts. They are not moral philosophy: they are
a Boolean circuit, majority-of-three, and a small integer threshold. Each test
compares every singleton completion's scan with a direct Python oracle, so the
enumeration is checked against an independent computation of the same function.
"""

from __future__ import annotations

import itertools
from collections.abc import Callable, Mapping
from typing import cast

from morals.computation import (
	Constraint,
	DeclaredDomain,
	Determination,
	FunctionClassifier,
	SufficiencyKind,
	function_classifier,
	scan,
)

_BOOLS = (False, True)


def _circuit(values: Mapping[str, object]) -> str:
	return "1" if (values["a"] or (values["b"] and values["c"])) else "0"


def _majority(values: Mapping[str, object]) -> str:
	count = sum(1 for leaf in ("a", "b", "c") if values[leaf])
	return "1" if count >= 2 else "0"


def _threshold(values: Mapping[str, object]) -> str:
	total = cast(int, values["x"]) + cast(int, values["y"]) + cast(int, values["z"])
	return "1" if total >= 2 else "0"


def _assert_each_completion_matches(
	classifier: FunctionClassifier,
	domain: DeclaredDomain,
	oracle: Callable[[Mapping[str, object]], str],
) -> None:
	leaves = classifier.leaves
	for combo in itertools.product(*(domain.values[leaf] for leaf in leaves)):
		assignment = dict(zip(leaves, combo))
		point = scan(classifier, Constraint.point(assignment), domain)
		assert point.determination is Determination.UNCONDITIONAL
		assert point.witnessed == frozenset({oracle(assignment)})
		assert point.sufficient_for(oracle(assignment)) is True


def test_boolean_circuit_matches_its_truth_table() -> None:
	classifier = function_classifier("a_or_b_and_c", ("a", "b", "c"), _circuit)
	domain = DeclaredDomain({"a": _BOOLS, "b": _BOOLS, "c": _BOOLS})
	full = scan(classifier, Constraint({}), domain)
	assert full.total_completions == 8
	assert full.successful == 8
	assert full.witnessed == frozenset({"0", "1"})
	assert full.determination is Determination.NOT_DETERMINED
	_assert_each_completion_matches(classifier, domain, _circuit)

	# a true is sufficient for "1"; b true alone is not.
	assert scan(classifier, Constraint({"a": (True,)}), domain).sufficient_for("1") is True
	assert scan(classifier, Constraint({"b": (True,)}), domain).sufficient_for("1") is False


def test_majority_matches_its_truth_table() -> None:
	classifier = function_classifier("majority3", ("a", "b", "c"), _majority)
	domain = DeclaredDomain({"a": _BOOLS, "b": _BOOLS, "c": _BOOLS})
	full = scan(classifier, Constraint({}), domain)
	assert full.total_completions == 8
	assert full.witnessed == frozenset({"0", "1"})
	_assert_each_completion_matches(classifier, domain, _majority)

	# Any two true values are sufficient for "1"; one is not.
	pair = scan(classifier, Constraint({"a": (True,), "b": (True,)}), domain)
	assert pair.determination is Determination.UNCONDITIONAL
	assert pair.sufficiency("1") is SufficiencyKind.UNCONDITIONAL
	single = scan(classifier, Constraint({"a": (True,)}), domain)
	assert single.sufficient_for("1") is False


def test_weighted_threshold_matches_a_grid_oracle() -> None:
	classifier = function_classifier("sum_at_least_two", ("x", "y", "z"), _threshold)
	domain = DeclaredDomain({"x": (0, 1, 2), "y": (0, 1, 2), "z": (0, 1, 2)})
	full = scan(classifier, Constraint({}), domain)
	assert full.total_completions == 27
	assert full.successful == 27
	assert full.witnessed == frozenset({"0", "1"})
	_assert_each_completion_matches(classifier, domain, _threshold)

	# x = 2 and y = 0 leaves z free; the sum is at least 2 for every z.
	sufficient = scan(classifier, Constraint({"x": (2,), "y": (0,)}), domain)
	assert sufficient.determination is Determination.UNCONDITIONAL
	assert sufficient.sufficient_for("1") is True
	# x = 1 alone leaves open a sum of 1.
	assert scan(classifier, Constraint({"x": (1,)}), domain).sufficient_for("1") is False
