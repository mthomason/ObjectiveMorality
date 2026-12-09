#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Enumerated statuses shared by the computation layer.

The enums are JSON-facing: their values are stable strings. They are deliberately
generic; nothing here refers to a philosophical tradition, premise, or verdict
type.
"""

from __future__ import annotations

from enum import Enum


class ClaimStrength(str, Enum):
	"""How strong a computational claim is.

	- ``EXHAUSTIVE_DECLARED_DOMAIN``: every completion in the declared finite
	  product was evaluated; exact for that domain only.
	- ``MATHEMATICAL``: a proof over a broader domain, with the fragment stated.
	- ``CONSERVATIVE``: a sound but possibly weaker answer.
	- ``EMPIRICAL``: agreement on a sample; never a proof.
	"""

	EXHAUSTIVE_DECLARED_DOMAIN = "exhaustive_declared_domain"
	MATHEMATICAL = "mathematical"
	CONSERVATIVE = "conservative"
	EMPIRICAL = "empirical"


class Determination(str, Enum):
	"""How a finite enumeration determines a verdict.

	``UNCONDITIONAL`` requires an exhaustive, nonempty scan with no evaluation
	failures and exactly one verdict. A singleton verdict accompanied by failures
	is only ``CONDITIONAL_ON_SUCCESS``; it is never presented as unconditional.
	"""

	UNCONDITIONAL = "unconditional"
	CONDITIONAL_ON_SUCCESS = "conditional_on_success"
	NOT_DETERMINED = "not_determined"
	INCONSISTENT = "inconsistent"
	UNKNOWN = "unknown"


class SufficiencyKind(str, Enum):
	"""Whether a constraint is sufficient for a target verdict."""

	UNCONDITIONAL = "unconditional"
	CONDITIONAL_ONLY = "conditional_only"
	NOT_SUFFICIENT = "not_sufficient"
	INCONSISTENT = "inconsistent"
	UNKNOWN = "unknown"


class ScanStatus(str, Enum):
	"""Whether an enumeration finished or stopped at a resource cap."""

	EXHAUSTIVE = "exhaustive"
	EXHAUSTED = "exhausted"


class EvaluationStatus(str, Enum):
	"""The outcome of one classifier call."""

	VERDICT = "verdict"
	FAILURE = "failure"


class DomainStrategy(str, Enum):
	"""How a declared domain was obtained.

	``CONTRACT_DOMAIN`` uses the premise contract domain (resolved by the adapter
	in a later milestone). ``EXPLICIT_FINITE`` is a caller declaration and is
	always required for a finite analysis of an otherwise infinite domain.
	``EXPERIMENTAL_PRESET`` is a clearly labelled research slice; it is never an
	implicit default.
	"""

	CONTRACT_DOMAIN = "contract_domain"
	EXPLICIT_FINITE = "explicit_finite"
	EXPERIMENTAL_PRESET = "experimental_preset"


class RelevanceStatus(str, Enum):
	"""Whether a leaf can change the successful verdict in the current context.

	``RELEVANT`` has an admissible witness pair that agrees on every other leaf,
	differs at this leaf, and yields two distinct successful verdicts.
	``IRRELEVANT_PROVEN`` means the applicable declared finite domain was examined
	exhaustively and no such pair exists. ``UNKNOWN`` means the examination could
	not finish under the budget.

	These statuses concern successful verdicts only. A failure is not a verdict;
	an ``IRRELEVANT_PROVEN`` leaf may still affect evaluation success or
	unconditional determination. Leaf-level irrelevance is axis-parallel: when
	evaluation failures make the successful completions disconnected, every leaf
	can be proven irrelevant while the classifier still has more than one
	successful verdict. Individual irrelevance therefore does not imply joint
	determination.
	"""

	RELEVANT = "relevant"
	IRRELEVANT_PROVEN = "irrelevant_proven"
	UNKNOWN = "unknown"


__all__ = [
	"ClaimStrength",
	"Determination",
	"DomainStrategy",
	"EvaluationStatus",
	"RelevanceStatus",
	"ScanStatus",
	"SufficiencyKind",
]
