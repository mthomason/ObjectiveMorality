#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Cumulative resource budgets for one analysis operation.

``ResourceBudget`` is an immutable configuration. ``BudgetLedger`` is the mutable
per-operation account shared by every sub-operation, so a limit is cumulative, not
per call. Hard pools raise :class:`BudgetExhausted`; soft pools mark themselves
exhausted and raise the same exception with ``hard=False`` so the caller can stop
and report an honest partial result. A charge is made *before* the work it pays
for, so no work happens after exhaustion.

The default caps are provisional. The final defaults are a benchmark-derived
decision in milestone M8.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, FrozenSet, Mapping, Optional, Set


class BudgetPool(str, Enum):
	"""The independent counters in a budget ledger."""

	COMPLETIONS = "completions"
	EVALUATIONS = "evaluations"
	VALIDATIONS = "validations"
	STATES = "states"
	SCANS = "scans"
	REASONS = "reasons"
	FORKS = "forks"
	PROFILE_EVALUATIONS = "profile_evaluations"


HARD_POOLS: FrozenSet[BudgetPool] = frozenset(
	{BudgetPool.COMPLETIONS, BudgetPool.STATES, BudgetPool.FORKS}
)


class BudgetExhausted(RuntimeError):
	"""A resource pool reached its cap.

	``hard`` is true when the operation cannot proceed; false when the caller may
	stop and return a partial, honest result.
	"""

	def __init__(self, pool: BudgetPool, hard: bool, limit: int, used: int) -> None:
		kind = "hard" if hard else "soft"
		super().__init__(f"{kind} budget exhausted for {pool.value}: used {used} of limit {limit}")
		self.pool = pool
		self.hard = hard
		self.limit = limit
		self.used = used


@dataclass(frozen=True)
class ResourceBudget:
	"""An immutable set of caps for one analysis operation.

	The defaults are provisional engineering caps, documented here and in the
	package README. They are replaced by benchmark-derived defaults in M8.
	"""

	max_completions: Optional[int] = 1_000_000
	max_evaluations: Optional[int] = 10_000_000
	max_validations: Optional[int] = 1_000_000
	max_states: Optional[int] = 200_000
	max_scans: Optional[int] = 20_000
	max_reasons: Optional[int] = 10_000
	max_forks: Optional[int] = 10_000
	max_profile_evaluations: Optional[int] = 10_000_000

	def __post_init__(self) -> None:
		for name in (
			"max_completions",
			"max_evaluations",
			"max_validations",
			"max_states",
			"max_scans",
			"max_reasons",
			"max_forks",
			"max_profile_evaluations",
		):
			value = getattr(self, name)
			if value is None:
				continue
			if isinstance(value, bool) or not isinstance(value, int):
				raise TypeError(f"{name} must be an integer or None")
			if value < 0:
				raise ValueError(f"{name} must be non-negative")

	def limit_for(self, pool: BudgetPool) -> Optional[int]:
		"""Return the cap for ``pool``, or ``None`` when it is unbounded."""
		if pool is BudgetPool.COMPLETIONS:
			return self.max_completions
		if pool is BudgetPool.EVALUATIONS:
			return self.max_evaluations
		if pool is BudgetPool.VALIDATIONS:
			return self.max_validations
		if pool is BudgetPool.STATES:
			return self.max_states
		if pool is BudgetPool.SCANS:
			return self.max_scans
		if pool is BudgetPool.REASONS:
			return self.max_reasons
		if pool is BudgetPool.FORKS:
			return self.max_forks
		if pool is BudgetPool.PROFILE_EVALUATIONS:
			return self.max_profile_evaluations
		raise ValueError(f"unknown budget pool: {pool!r}")

	@classmethod
	def provisional(cls) -> "ResourceBudget":
		"""Return the provisional default caps used until M8 measures them."""
		return cls()


@dataclass(frozen=True)
class BudgetUsage:
	"""A snapshot of every counter in a ledger."""

	completions: int = 0
	evaluations: int = 0
	validations: int = 0
	states: int = 0
	scans: int = 0
	reasons: int = 0
	forks: int = 0
	profile_evaluations: int = 0

	@classmethod
	def from_counts(cls, counts: Mapping[BudgetPool, int]) -> "BudgetUsage":
		return cls(
			completions=counts.get(BudgetPool.COMPLETIONS, 0),
			evaluations=counts.get(BudgetPool.EVALUATIONS, 0),
			validations=counts.get(BudgetPool.VALIDATIONS, 0),
			states=counts.get(BudgetPool.STATES, 0),
			scans=counts.get(BudgetPool.SCANS, 0),
			reasons=counts.get(BudgetPool.REASONS, 0),
			forks=counts.get(BudgetPool.FORKS, 0),
			profile_evaluations=counts.get(BudgetPool.PROFILE_EVALUATIONS, 0),
		)


class BudgetLedger:
	"""A mutable, per-operation account over an immutable ``ResourceBudget``."""

	def __init__(self, budget: Optional[ResourceBudget] = None) -> None:
		self._budget = budget if budget is not None else ResourceBudget.provisional()
		self._used: Dict[BudgetPool, int] = {pool: 0 for pool in BudgetPool}
		self._exhausted: Set[BudgetPool] = set()

	@property
	def budget(self) -> ResourceBudget:
		return self._budget

	def charge(self, pool: BudgetPool, amount: int = 1) -> None:
		"""Charge ``amount`` to ``pool`` before doing the work it pays for.

		A cap of N permits exactly N units. The next charge raises
		:class:`BudgetExhausted` with ``hard`` set from ``HARD_POOLS``.
		"""
		if isinstance(amount, bool) or not isinstance(amount, int):
			raise TypeError("amount must be an integer")
		if amount < 0:
			raise ValueError("amount must be non-negative")
		if amount == 0:
			return
		limit = self._budget.limit_for(pool)
		used = self._used[pool]
		if limit is not None and used + amount > limit:
			self._exhausted.add(pool)
			raise BudgetExhausted(pool, pool in HARD_POOLS, limit, used)
		self._used[pool] = used + amount

	def exhausted(self, pool: BudgetPool) -> bool:
		return pool in self._exhausted

	def used(self, pool: BudgetPool) -> int:
		return self._used[pool]

	def remaining(self, pool: BudgetPool) -> Optional[int]:
		limit = self._budget.limit_for(pool)
		if limit is None:
			return None
		return max(0, limit - self._used[pool])

	def usage(self) -> BudgetUsage:
		return BudgetUsage.from_counts(self._used)


__all__ = [
	"BudgetExhausted",
	"BudgetLedger",
	"BudgetPool",
	"BudgetUsage",
	"HARD_POOLS",
	"ResourceBudget",
]
