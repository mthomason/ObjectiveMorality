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


class ProfileStatus(str, Enum):
	"""How a selected profile is determined over a common admissible domain.

	``DETERMINED`` requires every selected component to succeed with one constant
	vector and no evaluation failures. ``DETERMINED_CONDITIONAL`` requires at least
	one jointly successful completion and a unique vector among joint successes.
	``NOT_DETERMINED`` requires two jointly successful completions with different
	vectors. ``NO_JOINT_SUCCESS`` requires proof that no jointly successful
	completion exists. ``INCONSISTENT`` means the effective common domain is empty.
	``UNKNOWN`` is an inconclusive or unsupported examination, never an exhaustive
	negative result.
	"""

	DETERMINED = "determined"
	DETERMINED_CONDITIONAL = "determined_conditional"
	NOT_DETERMINED = "not_determined"
	NO_JOINT_SUCCESS = "no_joint_success"
	INCONSISTENT = "inconsistent"
	UNKNOWN = "unknown"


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


class MinimalityStatus(str, Enum):
	"""Whether a sufficient reason is inclusion-minimal.

	``PROVEN_MINIMAL`` requires every immediate weakening to be known not
	sufficient; an undecided weakening yields ``MINIMALITY_UNKNOWN``. Inclusion
	minimality is distinct from minimum cardinality.
	"""

	PROVEN_MINIMAL = "proven_minimal"
	MINIMALITY_UNKNOWN = "minimality_unknown"
	NOT_MINIMAL = "not_minimal"


class ReasonScope(str, Enum):
	"""Whether a reason explains a complete case or a supplied assessment."""

	CASE = "case"
	ASSESSMENT = "assessment"


class ReasonEstablishment(str, Enum):
	"""Whether a reason uses established constraints or hypothetical values."""

	ESTABLISHED_CONSTRAINT = "established_constraint"
	COMPATIBLE_COMPLETION = "compatible_completion"


class SuccessSemantics(str, Enum):
	"""Which sufficiency question a reason set answers."""

	UNCONDITIONAL = "unconditional"
	CONDITIONAL_ON_SUCCESS = "conditional_on_success"


class ReasonMode(str, Enum):
	"""Whether one reason or a bounded minimal family was requested."""

	GREEDY = "greedy"
	EXHAUSTIVE = "exhaustive"


class FoilExclusionStatus(str, Enum):
	"""How strongly a cube excludes a declared foil."""

	FOIL_EXCLUDED_UNCONDITIONALLY = "foil_excluded_unconditionally"
	FOIL_EXCLUDED_CONDITIONALLY = "foil_excluded_conditionally"
	FOIL_EXCLUDED_VACUOUSLY = "foil_excluded_vacuously"
	FOIL_POSSIBLE = "foil_possible"
	UNKNOWN = "unknown"


class FoilReachabilityStatus(str, Enum):
	"""Whether a declared foil is reachable in the examined domain."""

	REACHABLE = "reachable"
	UNREACHABLE_PROVEN = "unreachable_proven"
	UNKNOWN = "unknown"


class PermissiveValueStatus(str, Enum):
	"""How one leaf value contributes to permissive single-leaf sets."""

	SINGLE_VERDICT = "single_verdict"
	FAILURE_ONLY = "failure_only"
	MULTIPLE_VERDICTS = "multiple_verdicts"
	UNKNOWN = "unknown"


class AcquisitionStatus(str, Enum):
	"""The acquisition outcome for one finite state.

	``DETERMINED`` has a finite unconditional acquisition depth and no
	admissible evaluation failure. ``DETERMINED_CONDITIONAL`` has a finite
	depth only among successful outcomes. ``UNDETERMINED`` has no finite query
	policy for the requested question. ``ALL_FAILURE`` has no successful
	completion. ``INCONSISTENT`` has no completion. ``NO_MODEL_MASS`` means the
	supplied prior places no mass on the examined constraint. ``UNKNOWN`` means
	the examination stopped before a conclusion.
	"""

	DETERMINED = "determined"
	DETERMINED_CONDITIONAL = "determined_conditional"
	UNDETERMINED = "undetermined"
	ALL_FAILURE = "all_failure"
	INCONSISTENT = "inconsistent"
	NO_MODEL_MASS = "no_model_mass"
	UNKNOWN = "unknown"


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
	"AcquisitionStatus",
	"ClaimStrength",
	"Determination",
	"DomainStrategy",
	"EvaluationStatus",
	"FoilExclusionStatus",
	"FoilReachabilityStatus",
	"MinimalityStatus",
	"PermissiveValueStatus",
	"ProfileStatus",
	"ReasonEstablishment",
	"ReasonMode",
	"ReasonScope",
	"RelevanceStatus",
	"ScanStatus",
	"SuccessSemantics",
	"SufficiencyKind",
]
