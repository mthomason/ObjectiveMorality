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

**Operation-wide termination.** Once any charge exhausts a pool, the ledger is
terminated: every later ``charge`` raises immediately, so a sub-operation cannot
continue expensive analysis work through a different pool after an earlier pool
exhausted. Inspection and reporting of accumulated evidence (``used``,
``remaining``, ``exhausted``, ``usage``) remains available after termination.

**Operation counts, not memory or time.** A cap bounds the number of charged
operations in each pool. It is not an absolute guarantee on memory bytes or
wall-clock: those are measured separately by the benchmark harness, not by this
ledger.

**Measured defaults.** Most caps are the benchmark-derived 0.7 defaults: twice
the largest cumulative ``BudgetUsage`` observed across the required
shared-ledger analysis workloads, including profile composition, rounded up to
one significant figure, with a floor of ten for the small pools. The 0.8.1
walkthrough showed that the original 40-scan and 40-candidate caps were too
small for an elementary single-engine research-preset foil analysis, which used
73 candidates and 48 scans. Those two caps are therefore 200 in 0.9.0: large
enough for the documented elementary example with headroom, and still a bounded
operation count rather than an unbounded search. The required workloads
themselves complete under these caps; the full public analysis over the 0.7
eight-engine profile with minimax acquisition is diagnostic and may honestly
preflight-skip or hard-stop. The measured maxima and per-interpreter baselines
are recorded in ``research/benchmarks/``. These remain operation counts, not
time or memory guarantees.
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
	CANDIDATES = "candidates"
	REASONS = "reasons"
	FORKS = "forks"
	PROFILE_EVALUATIONS = "profile_evaluations"


HARD_POOLS: FrozenSet[BudgetPool] = frozenset(
	{BudgetPool.COMPLETIONS, BudgetPool.STATES, BudgetPool.FORKS}
)


class BudgetExhausted(RuntimeError):
	"""A resource pool reached its cap, or the operation was already terminated.

	``hard`` is true when the operation cannot proceed; false when the caller may
	stop and return a partial, honest result. ``terminated`` is true when this
	exception is a fast-fail on a ledger that an earlier pool already exhausted.
	"""

	def __init__(
		self,
		pool: BudgetPool,
		hard: bool,
		limit: int,
		used: int,
		terminated: bool = False,
	) -> None:
		if terminated:
			kind = "operation already terminated"
		else:
			kind = "hard" if hard else "soft"
		super().__init__(f"{kind} budget exhausted for {pool.value}: used {used} of limit {limit}")
		self.pool = pool
		self.hard = hard
		self.limit = limit
		self.used = used
		self.terminated = terminated


@dataclass(frozen=True)
class ResourceBudget:
	"""An immutable set of caps for one analysis operation.

	The defaults are the benchmark-derived 0.7 caps, documented here and in the
	package README. Each is twice the maximum cumulative usage measured across the
	required shared-ledger analysis workloads, including profile composition,
	rounded up to one significant figure, with a floor of ten for the small pools.
	"""

	max_completions: Optional[int] = 4_000_000
	max_evaluations: Optional[int] = 4_000_000
	max_validations: Optional[int] = 20_000
	max_states: Optional[int] = 200_000
	max_scans: Optional[int] = 200
	max_candidates: Optional[int] = 200
	max_reasons: Optional[int] = 10
	max_forks: Optional[int] = 10
	max_profile_evaluations: Optional[int] = 100_000

	def __post_init__(self) -> None:
		for name in (
			"max_completions",
			"max_evaluations",
			"max_validations",
			"max_states",
			"max_scans",
			"max_candidates",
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
		if pool is BudgetPool.CANDIDATES:
			return self.max_candidates
		if pool is BudgetPool.REASONS:
			return self.max_reasons
		if pool is BudgetPool.FORKS:
			return self.max_forks
		if pool is BudgetPool.PROFILE_EVALUATIONS:
			return self.max_profile_evaluations
		raise ValueError(f"unknown budget pool: {pool!r}")

	@classmethod
	def provisional(cls) -> "ResourceBudget":
		"""Return the benchmark-derived default caps.

		The historical method name is retained for compatibility. The caps are no
		longer provisional: they were measured in M8 from the required shared-ledger
		analysis workloads and frozen with documented headroom.
		"""
		return cls()


@dataclass(frozen=True)
class BudgetUsage:
	"""A snapshot of every counter in a ledger."""

	completions: int = 0
	evaluations: int = 0
	validations: int = 0
	states: int = 0
	scans: int = 0
	candidates: int = 0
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
			candidates=counts.get(BudgetPool.CANDIDATES, 0),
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
		self._terminated_by: Optional[BudgetExhausted] = None

	@property
	def budget(self) -> ResourceBudget:
		return self._budget

	@property
	def terminated(self) -> bool:
		"""True once any pool has exhausted and the operation must stop."""
		return self._terminated_by is not None

	@property
	def termination(self) -> Optional[BudgetExhausted]:
		"""The charge that terminated the operation, or None while active."""
		return self._terminated_by

	def charge(self, pool: BudgetPool, amount: int = 1) -> None:
		"""Charge ``amount`` to ``pool`` before doing the work it pays for.

		A cap of N permits exactly N units. The next charge raises
		:class:`BudgetExhausted` with ``hard`` set from ``HARD_POOLS``. After any
		exhaustion the ledger is terminated and every later charge raises with
		``terminated=True``.
		"""
		if isinstance(amount, bool) or not isinstance(amount, int):
			raise TypeError("amount must be an integer")
		if amount < 0:
			raise ValueError("amount must be non-negative")
		if amount == 0:
			return
		if self._terminated_by is not None:
			previous = self._terminated_by
			raise BudgetExhausted(
				previous.pool, True, previous.limit, previous.used, terminated=True
			)
		limit = self._budget.limit_for(pool)
		used = self._used[pool]
		if limit is not None and used + amount > limit:
			error = BudgetExhausted(pool, pool in HARD_POOLS, limit, used)
			self._exhausted.add(pool)
			self._terminated_by = error
			raise error
		self._used[pool] = used + amount

	def ensure_active(self) -> None:
		"""Raise the operation-wide termination error if the ledger is terminated.

		This performs no work and charges nothing. It lets a caller refuse to
		invoke potentially expensive work, such as a caller-supplied source
		iterator, after an earlier pool already exhausted.
		"""
		if self._terminated_by is not None:
			previous = self._terminated_by
			raise BudgetExhausted(
				previous.pool,
				True,
				previous.limit,
				previous.used,
				terminated=True,
			)

	def refuse(self, pool: BudgetPool, amount: int) -> None:
		"""Terminate because a known planned ``amount`` cannot fit in ``pool``.

		Unlike :meth:`charge`, this records no usage. It preserves the
		distinction between checking the affordability of a planned operation and
		actually charging it: the caller may prove that a product cannot fit
		without pretending that it was paid for. A price of exactly the remaining
		budget is affordable; only a strictly larger amount is refused.
		"""
		if isinstance(amount, bool) or not isinstance(amount, int):
			raise TypeError("amount must be an integer")
		if amount < 0:
			raise ValueError("amount must be non-negative")
		if self._terminated_by is not None:
			previous = self._terminated_by
			raise BudgetExhausted(
				previous.pool,
				True,
				previous.limit,
				previous.used,
				terminated=True,
			)
		limit = self._budget.limit_for(pool)
		if limit is None:
			raise ValueError(f"cannot refuse work from the unbounded {pool.value} pool")
		used = self._used[pool]
		remaining = max(0, limit - used)
		if amount <= remaining:
			raise ValueError(
				f"{amount} units fit in the remaining {remaining} of {pool.value}; "
				"use charge() to pay for affordable work"
			)
		error = BudgetExhausted(pool, pool in HARD_POOLS, limit, used)
		self._exhausted.add(pool)
		self._terminated_by = error
		raise error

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
