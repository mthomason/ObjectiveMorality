#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Centralized validation for classifiers, domains, and constraints.

This module is the single authority for structural validity. Type-specific value
validity is delegated to a :class:`~morals.computation.values.ValueValidator`
supplied by the caller; the engine adapter in a later milestone supplies one backed
by the premise contract. Validation charges the cumulative ledger before examining
each value, so a validation cap is enforceable and no work happens after it is
reached.
"""

from __future__ import annotations

from collections.abc import Hashable
from typing import Dict

from .budget import BudgetLedger, BudgetPool
from .classifier import Classifier
from .domain import Constraint, DeclaredDomain
from .values import ValueValidator, value_key


class InvalidDomain(ValueError):
	"""A declared domain is malformed."""


class InconsistentDomain(InvalidDomain):
	"""A declared domain has no completion (a leaf domain is empty)."""


class InvalidConstraint(ValueError):
	"""A constraint is malformed or names values outside its domain."""


class InconsistentConstraint(InvalidConstraint):
	"""A constraint has an empty allowed set."""


def validate_classifier(classifier: Classifier) -> None:
	"""Check that the classifier declares a stable tuple of unique leaves."""
	leaves = classifier.leaves
	if not isinstance(leaves, tuple):
		raise InvalidDomain("classifier.leaves must be a tuple")
	seen: set[str] = set()
	for leaf in leaves:
		if not isinstance(leaf, str) or not leaf:
			raise InvalidDomain("every classifier leaf must be a non-empty string")
		if leaf in seen:
			raise InvalidDomain(f"duplicate classifier leaf: {leaf!r}")
		seen.add(leaf)


def validate_domain(
	domain: DeclaredDomain,
	classifier: Classifier,
	validator: ValueValidator,
	ledger: BudgetLedger,
) -> None:
	"""Validate a declared domain against a classifier and a validator."""
	validate_classifier(classifier)
	if set(domain.leaves) != set(classifier.leaves):
		missing = sorted(set(classifier.leaves) - set(domain.leaves))
		extra = sorted(set(domain.leaves) - set(classifier.leaves))
		raise InvalidDomain(
			"the declared domain must cover exactly the classifier leaves; "
			f"missing={missing!r}, extra={extra!r}"
		)
	unknown_sensitive = set(domain.order_sensitive) - set(domain.leaves)
	if unknown_sensitive:
		raise InvalidDomain(f"order_sensitive names unknown leaves: {sorted(unknown_sensitive)!r}")
	for leaf in classifier.leaves:
		values = domain.values[leaf]
		if len(values) == 0:
			raise InconsistentDomain(f"{leaf}: the declared domain has no values")
		seen: Dict[Hashable, object] = {}
		for value in values:
			key = value_key(value)
			if key in seen:
				raise InvalidDomain(f"{leaf}: duplicate domain value {seen[key]!r}")
			seen[key] = value
			ledger.charge(BudgetPool.VALIDATIONS)
			validator.validate_value(leaf, value)


def validate_constraint(
	constraint: Constraint,
	domain: DeclaredDomain,
	classifier: Classifier,
	validator: ValueValidator,
	ledger: BudgetLedger,
) -> None:
	"""Validate a constraint against its declared domain."""
	validate_classifier(classifier)
	unknown = set(constraint.leaves) - set(classifier.leaves)
	if unknown:
		raise InvalidConstraint(f"the constraint names unknown leaves: {sorted(unknown)!r}")
	for leaf in constraint.leaves:
		allowed = constraint.allowed[leaf]
		if len(allowed) == 0:
			raise InconsistentConstraint(f"{leaf}: the allowed value-set is empty")
		domain_keys = {value_key(value): value for value in domain.values[leaf]}
		seen: Dict[Hashable, object] = {}
		for value in allowed:
			key = value_key(value)
			if key in seen:
				raise InvalidConstraint(f"{leaf}: duplicate allowed value {seen[key]!r}")
			seen[key] = value
			ledger.charge(BudgetPool.VALIDATIONS)
			if key not in domain_keys:
				raise InvalidConstraint(
					f"{leaf}: allowed value {value!r} is outside the declared domain"
				)
			validator.validate_value(leaf, value)


__all__ = [
	"InconsistentConstraint",
	"InconsistentDomain",
	"InvalidConstraint",
	"InvalidDomain",
	"validate_classifier",
	"validate_constraint",
	"validate_domain",
]
