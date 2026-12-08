# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Records, enums, and the classifier contract."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
from typing import Any, Mapping, cast

import pytest

from morals.computation import (
	Classifier,
	Determination,
	EvaluationStatus,
	FunctionClassifier,
	SufficiencyKind,
	Verdict,
	constant_classifier,
	function_classifier,
)


def _raise_overflow(_assignment: Mapping[str, object]) -> object:
	raise OverflowError("boom")


def _raise_value_error(_assignment: Mapping[str, object]) -> object:
	raise ValueError("bad")


def test_verdict_constructors() -> None:
	verdict = Verdict.verdict("PERMISSIBLE")
	assert verdict.status is EvaluationStatus.VERDICT
	assert verdict.value == "PERMISSIBLE"
	assert verdict.failure_kind is None
	assert verdict.ok is True

	failure = Verdict.failure("overflow", "too large")
	assert failure.status is EvaluationStatus.FAILURE
	assert failure.value is None
	assert failure.failure_kind == "overflow"
	assert failure.detail == "too large"
	assert failure.ok is False


def test_verdict_rejects_inconsistent_fields() -> None:
	with pytest.raises(ValueError):
		Verdict(EvaluationStatus.VERDICT, value=None)
	with pytest.raises(ValueError):
		Verdict(EvaluationStatus.VERDICT, value="A", failure_kind="error")
	with pytest.raises(ValueError):
		Verdict(EvaluationStatus.FAILURE, failure_kind=None)
	with pytest.raises(ValueError):
		Verdict(EvaluationStatus.FAILURE, value="A", failure_kind="error")
	with pytest.raises(TypeError):
		Verdict(EvaluationStatus.VERDICT, value="A", detail=cast(str, object()))


def test_verdict_is_frozen() -> None:
	verdict = Verdict.verdict("A")
	with pytest.raises(FrozenInstanceError):
		setattr(verdict, "value", "B")


def test_enums_have_stable_string_values() -> None:
	assert Determination.UNCONDITIONAL.value == "unconditional"
	assert Determination.CONDITIONAL_ON_SUCCESS.value == "conditional_on_success"
	assert Determination.INCONSISTENT.value == "inconsistent"
	assert SufficiencyKind.CONDITIONAL_ONLY.value == "conditional_only"
	assert EvaluationStatus.VERDICT.value == "verdict"
	assert EvaluationStatus.FAILURE.value == "failure"


def test_function_classifier_records_partiality() -> None:
	overflow = function_classifier("overflow", ("x",), _raise_overflow)
	result = overflow.evaluate({"x": 1})
	assert result.status is EvaluationStatus.FAILURE
	assert result.failure_kind == "overflow"
	assert result.detail == "boom"

	error = function_classifier("error", ("x",), _raise_value_error)
	result = error.evaluate({"x": 1})
	assert result.status is EvaluationStatus.FAILURE
	assert result.failure_kind == "error"
	assert "ValueError: bad" in (result.detail or "")


def test_function_classifier_accepts_strings_and_verdicts() -> None:
	string_classifier = function_classifier("string", ("x",), lambda _values: "A")
	assert string_classifier.evaluate({"x": 1}) == Verdict.verdict("A")

	verdict_classifier = function_classifier(
		"verdict", ("x",), lambda _values: Verdict.verdict("B")
	)
	assert verdict_classifier.evaluate({"x": 1}) == Verdict.verdict("B")


def test_function_classifier_rejects_invalid_returns_and_definitions() -> None:
	bad = function_classifier("bad", ("x",), lambda _values: 3)
	with pytest.raises(TypeError):
		bad.evaluate({"x": 1})
	with pytest.raises(ValueError):
		FunctionClassifier("duplicate", ("x", "x"), lambda _values: "A")
	with pytest.raises(TypeError):
		FunctionClassifier("callable", ("x",), cast(Any, None))


def test_constant_classifier() -> None:
	classifier = constant_classifier(("a", "b"), "V")
	assert classifier.evaluate({"a": True, "b": False}) == Verdict.verdict("V")


def test_function_classifier_satisfies_the_protocol() -> None:
	classifier = function_classifier("protocol", ("x",), lambda _values: "A")
	assert isinstance(classifier, Classifier)


def test_classifier_leaves_are_ordered_and_unique() -> None:
	classifier = function_classifier("ordered", ("b", "a"), lambda _values: "A")
	assert classifier.leaves == ("b", "a")
	with pytest.raises(ValueError):
		function_classifier("duplicate", ("a", "a"), lambda _values: "A")
