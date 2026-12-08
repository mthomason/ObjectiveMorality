#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The generic classifier contract and a partial-function adapter.

A classifier is a deterministic function from a total assignment over a finite
leaf domain to a :class:`Verdict`. A verdict is either a named value or a recorded
failure. Failures are not verdicts; the scan keeps them separate.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Mapping, Optional, Protocol, Tuple, runtime_checkable

from .budget import BudgetExhausted
from .types import EvaluationStatus


@dataclass(frozen=True)
class Verdict:
	"""One classifier outcome: a named verdict or a recorded failure."""

	status: EvaluationStatus
	value: Optional[str] = None
	failure_kind: Optional[str] = None
	detail: Optional[str] = None

	def __post_init__(self) -> None:
		if not isinstance(self.status, EvaluationStatus):
			raise TypeError("status must be an EvaluationStatus")
		if self.detail is not None and not isinstance(self.detail, str):
			raise TypeError("detail must be a string or None")
		if self.status is EvaluationStatus.VERDICT:
			if not isinstance(self.value, str) or not self.value:
				raise ValueError("a verdict needs a non-empty string value")
			if self.failure_kind is not None:
				raise ValueError("a verdict cannot carry a failure kind")
		else:
			if self.value is not None:
				raise ValueError("a failure cannot carry a verdict value")
			if not isinstance(self.failure_kind, str) or not self.failure_kind:
				raise ValueError("a failure needs a non-empty failure kind")

	@property
	def ok(self) -> bool:
		return self.status is EvaluationStatus.VERDICT

	@classmethod
	def verdict(cls, value: str) -> "Verdict":
		return cls(EvaluationStatus.VERDICT, value=value)

	@classmethod
	def failure(cls, kind: str, detail: Optional[str] = None) -> "Verdict":
		return cls(EvaluationStatus.FAILURE, failure_kind=kind, detail=detail)


@runtime_checkable
class Classifier(Protocol):
	"""A named function over a finite set of leaves."""

	@property
	def leaves(self) -> Tuple[str, ...]:
		"""The leaves the classifier reads, in a stable order."""
		...

	def evaluate(self, assignment: Mapping[str, object]) -> Verdict:
		"""Evaluate one total assignment. It must not mutate the assignment."""
		...


@dataclass(frozen=True)
class FunctionClassifier:
	"""Adapt a Python function into a classifier, recording partiality.

	The function may return a verdict string or a :class:`Verdict`. An
	``OverflowError`` is recorded as the failure kind ``"overflow"`` and any other
	exception as ``"error"``; the scan counts failures separately from verdicts. A
	:class:`~morals.computation.budget.BudgetExhausted` is a resource-control
	signal, not a classifier failure: it is re-raised so the operation stops rather
	than being recorded as an ordinary error. This adapter is for generic examples
	and tests. The engine adapter in a later milestone records engine failures with
	its own vocabulary.
	"""

	name: str
	leaves: Tuple[str, ...]
	fn: Callable[[Mapping[str, object]], object]

	def __post_init__(self) -> None:
		if not isinstance(self.name, str) or not self.name:
			raise ValueError("name must be a non-empty string")
		if not isinstance(self.leaves, tuple):
			raise TypeError("leaves must be a tuple")
		seen: set[str] = set()
		for leaf in self.leaves:
			if not isinstance(leaf, str) or not leaf:
				raise ValueError("every leaf must be a non-empty string")
			if leaf in seen:
				raise ValueError(f"duplicate leaf: {leaf!r}")
			seen.add(leaf)
		if not callable(self.fn):
			raise TypeError("fn must be callable")

	def evaluate(self, assignment: Mapping[str, object]) -> Verdict:
		try:
			outcome = self.fn(assignment)
		except BudgetExhausted:
			raise
		except OverflowError as error:
			return Verdict.failure("overflow", str(error))
		except Exception as error:  # noqa: BLE001 - a generic partial function
			return Verdict.failure("error", f"{type(error).__name__}: {error}")
		if isinstance(outcome, Verdict):
			return outcome
		if isinstance(outcome, str):
			return Verdict.verdict(outcome)
		raise TypeError(
			f"{self.name}: the classifier function must return a verdict string or "
			f"Verdict; got {type(outcome).__name__}"
		)


def function_classifier(
	name: str, leaves: Tuple[str, ...], fn: Callable[[Mapping[str, object]], object]
) -> FunctionClassifier:
	"""Return a classifier over ``leaves`` that delegates to ``fn``."""
	return FunctionClassifier(name, leaves, fn)


def constant_classifier(
	leaves: Tuple[str, ...], verdict: str, name: str = "constant"
) -> FunctionClassifier:
	"""Return a classifier that ignores its assignment and returns ``verdict``."""
	return FunctionClassifier(name, leaves, lambda _assignment: verdict)


__all__ = [
	"Classifier",
	"FunctionClassifier",
	"Verdict",
	"constant_classifier",
	"function_classifier",
]
