# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Cumulative resource budgets and exact boundary behavior."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
from typing import cast

import pytest

from morals.computation import (
	HARD_POOLS,
	BudgetExhausted,
	BudgetLedger,
	BudgetPool,
	BudgetUsage,
	ResourceBudget,
)


def test_resource_budget_rejects_invalid_caps() -> None:
	with pytest.raises(ValueError):
		ResourceBudget(max_evaluations=-1)
	with pytest.raises(TypeError):
		ResourceBudget(max_completions=cast(int, True))
	with pytest.raises(TypeError):
		ResourceBudget(max_states=cast(int, "10"))
	assert ResourceBudget(max_evaluations=None).max_evaluations is None


def test_limit_for_every_pool() -> None:
	budget = ResourceBudget(
		max_completions=1,
		max_evaluations=2,
		max_validations=3,
		max_states=4,
		max_scans=5,
		max_candidates=9,
		max_reasons=6,
		max_forks=7,
		max_profile_evaluations=8,
	)
	assert budget.limit_for(BudgetPool.COMPLETIONS) == 1
	assert budget.limit_for(BudgetPool.EVALUATIONS) == 2
	assert budget.limit_for(BudgetPool.VALIDATIONS) == 3
	assert budget.limit_for(BudgetPool.STATES) == 4
	assert budget.limit_for(BudgetPool.SCANS) == 5
	assert budget.limit_for(BudgetPool.CANDIDATES) == 9
	assert budget.limit_for(BudgetPool.REASONS) == 6
	assert budget.limit_for(BudgetPool.FORKS) == 7
	assert budget.limit_for(BudgetPool.PROFILE_EVALUATIONS) == 8


def test_hard_pools() -> None:
	assert HARD_POOLS == frozenset({BudgetPool.COMPLETIONS, BudgetPool.STATES, BudgetPool.FORKS})


def test_hard_cap_raises_and_marks_exhausted() -> None:
	ledger = BudgetLedger(ResourceBudget(max_states=1))
	ledger.charge(BudgetPool.STATES)
	with pytest.raises(BudgetExhausted) as info:
		ledger.charge(BudgetPool.STATES)
	assert info.value.hard is True
	assert info.value.pool is BudgetPool.STATES
	assert info.value.limit == 1
	assert info.value.used == 1
	assert ledger.used(BudgetPool.STATES) == 1
	assert ledger.exhausted(BudgetPool.STATES)


def test_soft_cap_raises_with_hard_false() -> None:
	ledger = BudgetLedger(ResourceBudget(max_evaluations=1))
	ledger.charge(BudgetPool.EVALUATIONS)
	with pytest.raises(BudgetExhausted) as info:
		ledger.charge(BudgetPool.EVALUATIONS)
	assert info.value.hard is False
	assert ledger.exhausted(BudgetPool.EVALUATIONS)
	assert ledger.used(BudgetPool.EVALUATIONS) == 1


def test_cap_boundary_is_exact() -> None:
	ledger = BudgetLedger(ResourceBudget(max_evaluations=3))
	ledger.charge(BudgetPool.EVALUATIONS, 3)
	assert ledger.used(BudgetPool.EVALUATIONS) == 3
	assert ledger.remaining(BudgetPool.EVALUATIONS) == 0
	with pytest.raises(BudgetExhausted):
		ledger.charge(BudgetPool.EVALUATIONS)
	assert ledger.used(BudgetPool.EVALUATIONS) == 3


def test_charge_amounts_and_validation() -> None:
	# An over-limit charge terminates the operation and adds nothing.
	ledger = BudgetLedger(ResourceBudget(max_completions=4))
	with pytest.raises(BudgetExhausted) as info:
		ledger.charge(BudgetPool.COMPLETIONS, 5)
	assert info.value.terminated is False
	assert ledger.used(BudgetPool.COMPLETIONS) == 0
	assert ledger.terminated is True

	# A charge within the cap succeeds on a fresh ledger.
	ok = BudgetLedger(ResourceBudget(max_completions=4))
	ok.charge(BudgetPool.COMPLETIONS, 4)
	assert ok.used(BudgetPool.COMPLETIONS) == 4
	assert ok.terminated is False

	# Invalid amounts are rejected without terminating.
	valid = BudgetLedger(ResourceBudget(max_completions=4))
	with pytest.raises(ValueError):
		valid.charge(BudgetPool.COMPLETIONS, -1)
	with pytest.raises(TypeError):
		valid.charge(BudgetPool.COMPLETIONS, cast(int, True))
	valid.charge(BudgetPool.COMPLETIONS, 0)
	assert valid.used(BudgetPool.COMPLETIONS) == 0
	assert valid.terminated is False


def test_exhaustion_terminates_the_operation() -> None:
	ledger = BudgetLedger(ResourceBudget(max_evaluations=1, max_states=1))
	ledger.charge(BudgetPool.EVALUATIONS)
	with pytest.raises(BudgetExhausted) as first:
		ledger.charge(BudgetPool.EVALUATIONS)
	assert first.value.terminated is False
	assert ledger.exhausted(BudgetPool.EVALUATIONS)
	assert ledger.terminated is True
	# A different pool can no longer be charged: the operation is terminated.
	with pytest.raises(BudgetExhausted) as second:
		ledger.charge(BudgetPool.STATES)
	assert second.value.terminated is True
	assert ledger.used(BudgetPool.STATES) == 0
	assert not ledger.exhausted(BudgetPool.STATES)


def test_inspection_remains_available_after_termination() -> None:
	ledger = BudgetLedger(ResourceBudget(max_evaluations=2))
	ledger.charge(BudgetPool.EVALUATIONS, 2)
	with pytest.raises(BudgetExhausted):
		ledger.charge(BudgetPool.EVALUATIONS)
	assert ledger.terminated is True
	assert ledger.used(BudgetPool.EVALUATIONS) == 2
	assert ledger.remaining(BudgetPool.EVALUATIONS) == 0
	assert ledger.usage().evaluations == 2


def test_unbounded_pool() -> None:
	ledger = BudgetLedger(ResourceBudget(max_evaluations=None))
	ledger.charge(BudgetPool.EVALUATIONS, 10_000)
	assert ledger.used(BudgetPool.EVALUATIONS) == 10_000
	assert ledger.remaining(BudgetPool.EVALUATIONS) is None


def test_usage_snapshot_is_frozen_and_complete() -> None:
	ledger = BudgetLedger(ResourceBudget())
	ledger.charge(BudgetPool.COMPLETIONS, 2)
	ledger.charge(BudgetPool.EVALUATIONS, 3)
	ledger.charge(BudgetPool.VALIDATIONS, 4)
	usage = ledger.usage()
	assert usage.completions == 2
	assert usage.evaluations == 3
	assert usage.validations == 4
	assert usage.states == 0
	with pytest.raises(FrozenInstanceError):
		setattr(usage, "evaluations", 10)
	assert BudgetUsage.from_counts({BudgetPool.FORKS: 5}).forks == 5


def test_measured_defaults_are_finite_and_documented() -> None:
	budget = ResourceBudget.provisional()
	assert budget == ResourceBudget()
	assert budget.max_completions == 4_000_000
	assert budget.max_evaluations == 4_000_000
	assert budget.max_validations == 20_000
	assert budget.max_states == 200_000
	assert budget.max_scans == 200
	assert budget.max_candidates == 200
	assert budget.max_reasons == 10
	assert budget.max_forks == 10
	assert budget.max_profile_evaluations == 100_000


def test_ensure_active_is_a_no_op_until_termination() -> None:
	ledger = BudgetLedger(ResourceBudget(max_states=1))
	ledger.ensure_active()
	ledger.charge(BudgetPool.STATES)
	ledger.ensure_active()
	with pytest.raises(BudgetExhausted):
		ledger.charge(BudgetPool.STATES)
	assert ledger.terminated
	with pytest.raises(BudgetExhausted) as info:
		ledger.ensure_active()
	assert info.value.terminated is True
	assert info.value.pool is BudgetPool.STATES


def test_refuse_terminates_without_charging() -> None:
	ledger = BudgetLedger(ResourceBudget(max_completions=5))
	ledger.charge(BudgetPool.COMPLETIONS, 3)
	with pytest.raises(BudgetExhausted) as info:
		ledger.refuse(BudgetPool.COMPLETIONS, 3)
	assert info.value.hard is True
	assert info.value.pool is BudgetPool.COMPLETIONS
	assert info.value.limit == 5
	assert info.value.used == 3
	assert info.value.terminated is False
	assert ledger.used(BudgetPool.COMPLETIONS) == 3
	assert ledger.exhausted(BudgetPool.COMPLETIONS)
	assert ledger.terminated


def test_refuse_rejects_an_affordable_amount() -> None:
	ledger = BudgetLedger(ResourceBudget(max_completions=5))
	ledger.charge(BudgetPool.COMPLETIONS, 3)
	with pytest.raises(ValueError):
		ledger.refuse(BudgetPool.COMPLETIONS, 2)
	assert ledger.used(BudgetPool.COMPLETIONS) == 3
	assert not ledger.terminated


def test_refuse_rejects_invalid_amounts_and_unbounded_pools() -> None:
	ledger = BudgetLedger(ResourceBudget(max_completions=5, max_evaluations=None))
	with pytest.raises(TypeError):
		ledger.refuse(BudgetPool.COMPLETIONS, cast(int, True))
	with pytest.raises(ValueError):
		ledger.refuse(BudgetPool.COMPLETIONS, -1)
	with pytest.raises(ValueError):
		ledger.refuse(BudgetPool.EVALUATIONS, 10_000)
	assert not ledger.terminated


def test_refuse_after_termination_fails_fast() -> None:
	ledger = BudgetLedger(ResourceBudget(max_completions=1))
	with pytest.raises(BudgetExhausted):
		ledger.charge(BudgetPool.COMPLETIONS, 2)
	with pytest.raises(BudgetExhausted) as info:
		ledger.refuse(BudgetPool.COMPLETIONS, 2)
	assert info.value.terminated is True
	assert ledger.used(BudgetPool.COMPLETIONS) == 0
