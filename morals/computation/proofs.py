#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Narrow, fail-closed symbolic proofs for threshold rules.

This module proves statements about an implemented rule over all integers. It
does not translate the rule into a second representation and it is not a general
Python abstract interpreter. A :class:`SymbolicRunner` supplied by the engine
adapter runs the real rule with :class:`SymInt` values; comparisons with integer
constants return :class:`Atom` objects. When Python asks for the truth value of
an unforced atom, the executor forks the path. Path predicates are conjunctions
of integer ordering literals, so exact satisfiability over ``Z`` is decided by
per-leaf interval/finite regions. Finite leaves are enumerated over the declared
finite domain supplied by the caller.

The symbolic fragment is deliberately narrow: ordering comparisons with an exact
integer constant, with the symbolic value on either side. Equality, arithmetic,
conversions, truthiness of the integer, hashing, indexing, iteration, attributes,
formatting, and symbolic-vs-symbolic comparisons are refused. Identity and type
checks cannot be intercepted by a value type; the engine adapter's manifest and
source audit must exclude them. A proof therefore carries a claim about the
audited implemented rule, not philosophical truth and not arbitrary Python.

Witnesses are concrete assignments. A target candidate is stored as a concrete
assignment and path condition as soon as its terminal path is found, not as a
retained set of narrowed finite regions; it is replayed through the same runner
after exploration. A counterexample is replayed before it is reported. An
unsupported operation or resource stop yields an honest
``UNSUPPORTED``/``INCOMPLETE`` result; a verified counterexample is preserved if
later exploration is interrupted. An empty effective domain yields
``INCONSISTENT``, never a vacuous proof.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from enum import Enum
from types import MappingProxyType
from typing import (
	Callable,
	Dict,
	FrozenSet,
	Iterable,
	List,
	Mapping,
	Optional,
	Protocol,
	Set,
	Tuple,
	Union,
	runtime_checkable,
)

from .budget import BudgetExhausted, BudgetLedger, BudgetPool, BudgetUsage, ResourceBudget
from .classifier import Verdict
from .types import ClaimStrength
from .values import freeze_assignment, freeze_value, value_key


class InvalidProofInput(ValueError):
	"""A proof input record is malformed or inconsistent with the eligibility."""


class UnsupportedSymbolicOperation(RuntimeError):
	"""An operation outside the audited symbolic fragment was requested."""


class SymbolicRelation(str, Enum):
	"""The integer comparisons admitted by the M6 symbolic fragment."""

	LESS_THAN = "lt"
	LESS_THAN_OR_EQUAL = "le"
	GREATER_THAN = "gt"
	GREATER_THAN_OR_EQUAL = "ge"


class IntegerRegionKind(str, Enum):
	"""The canonical forms of an exactly satisfiable integer set."""

	INTERVAL = "interval"
	FINITE = "finite"
	EMPTY = "empty"


class ProofStatus(str, Enum):
	"""The outcome of one symbolic sufficiency proof."""

	PROVEN = "proven"
	COUNTEREXAMPLE = "counterexample"
	FAILURE = "failure"
	INCONSISTENT = "inconsistent"
	UNSUPPORTED = "unsupported"
	INCOMPLETE = "incomplete"


def _require_exact_int(value: object, name: str) -> int:
	"""Return ``value`` as an exact int, rejecting booleans and subclasses."""
	if type(value) is not int:
		raise InvalidProofInput(f"{name} must be an exact integer, not {type(value).__name__}")
	return value


def _require_nonempty_string(value: object, name: str) -> str:
	if not isinstance(value, str) or not value.strip():
		raise InvalidProofInput(f"{name} must be a non-empty string")
	return value


def _require_hex_digest(value: object, name: str) -> str:
	text = _require_nonempty_string(value, name)
	if len(text) != 64 or any(character not in "0123456789abcdef" for character in text):
		raise InvalidProofInput(f"{name} must be a 64-character lowercase hexadecimal digest")
	return text


def _freeze_finite_values(values: object, name: str) -> Tuple[object, ...]:
	"""Freeze one finite value tuple and reject duplicate canonical values."""
	if not isinstance(values, tuple):
		raise InvalidProofInput(f"{name} must be a tuple of values")
	frozen: List[object] = []
	seen: Set[object] = set()
	for value in values:
		try:
			snapshot = freeze_value(value)
		except ValueError as error:
			raise InvalidProofInput(f"{name}: {error}") from None
		key = value_key(snapshot)
		if key in seen:
			raise InvalidProofInput(f"{name} contains the duplicate value {snapshot!r}")
		seen.add(key)
		frozen.append(snapshot)
	return tuple(frozen)


@dataclass(frozen=True)
class IntegerRegion:
	"""An exact set of integers in a normal form closed under intersection.

	``INTERVAL`` is an inclusive integer interval; ``FINITE`` is an explicit
	finite set; ``EMPTY`` is the canonical empty set. Ordering path literals are
	intervals, so a path that starts with a finite assessment intersected with
	intervals stays finite, and a path over an unbounded leaf stays an interval.
	This avoids gap-enumeration for sparse assessments.
	"""

	kind: IntegerRegionKind
	minimum: Optional[int] = None
	maximum: Optional[int] = None
	values: FrozenSet[int] = frozenset()

	def __post_init__(self) -> None:
		if not isinstance(self.kind, IntegerRegionKind):
			raise InvalidProofInput("kind must be an IntegerRegionKind")
		if self.kind is IntegerRegionKind.INTERVAL:
			if self.minimum is not None:
				_require_exact_int(self.minimum, "minimum")
			if self.maximum is not None:
				_require_exact_int(self.maximum, "maximum")
			if self.values:
				raise InvalidProofInput("an interval region cannot carry finite values")
			if self.minimum is not None and self.maximum is not None:
				if self.minimum > self.maximum:
					object.__setattr__(self, "kind", IntegerRegionKind.EMPTY)
					object.__setattr__(self, "minimum", None)
					object.__setattr__(self, "maximum", None)
		elif self.kind is IntegerRegionKind.FINITE:
			if self.minimum is not None or self.maximum is not None:
				raise InvalidProofInput("a finite region cannot carry interval bounds")
			if not isinstance(self.values, frozenset):
				object.__setattr__(self, "values", frozenset(self.values))
			for value in self.values:
				_require_exact_int(value, "a finite region value")
			if not self.values:
				object.__setattr__(self, "kind", IntegerRegionKind.EMPTY)
		else:
			if self.minimum is not None or self.maximum is not None or self.values:
				raise InvalidProofInput("an empty region cannot carry values or bounds")

	@classmethod
	def unbounded(cls) -> "IntegerRegion":
		return cls(IntegerRegionKind.INTERVAL)

	@classmethod
	def singleton(cls, value: int) -> "IntegerRegion":
		exact = _require_exact_int(value, "value")
		return cls(IntegerRegionKind.INTERVAL, exact, exact)

	@classmethod
	def at_most(cls, value: int) -> "IntegerRegion":
		return cls(IntegerRegionKind.INTERVAL, None, _require_exact_int(value, "value"))

	@classmethod
	def at_least(cls, value: int) -> "IntegerRegion":
		return cls(IntegerRegionKind.INTERVAL, _require_exact_int(value, "value"), None)

	@classmethod
	def between(cls, minimum: Optional[int], maximum: Optional[int]) -> "IntegerRegion":
		if minimum is not None:
			_require_exact_int(minimum, "minimum")
		if maximum is not None:
			_require_exact_int(maximum, "maximum")
		return cls(IntegerRegionKind.INTERVAL, minimum, maximum)

	@classmethod
	def from_finite(cls, values: Iterable[int]) -> "IntegerRegion":
		snapshot: Set[int] = set()
		for value in values:
			snapshot.add(_require_exact_int(value, "a finite region value"))
		if not snapshot:
			return cls(IntegerRegionKind.EMPTY)
		return cls(IntegerRegionKind.FINITE, values=frozenset(snapshot))

	@classmethod
	def from_literal(
		cls,
		relation: SymbolicRelation,
		constant: int,
		truth: bool,
	) -> "IntegerRegion":
		"""Return the exact integers satisfying one signed ordering atom."""
		if not isinstance(relation, SymbolicRelation):
			raise InvalidProofInput("relation must be a SymbolicRelation")
		value = _require_exact_int(constant, "constant")
		if not isinstance(truth, bool):
			raise InvalidProofInput("truth must be a boolean")
		if relation is SymbolicRelation.LESS_THAN:
			return cls.at_most(value - 1) if truth else cls.at_least(value)
		if relation is SymbolicRelation.LESS_THAN_OR_EQUAL:
			return cls.at_most(value) if truth else cls.at_least(value + 1)
		if relation is SymbolicRelation.GREATER_THAN:
			return cls.at_least(value + 1) if truth else cls.at_most(value)
		if relation is SymbolicRelation.GREATER_THAN_OR_EQUAL:
			return cls.at_least(value) if truth else cls.at_most(value - 1)
		raise InvalidProofInput(f"unrecognized symbolic relation {relation!r}")

	@property
	def is_empty(self) -> bool:
		return self.kind is IntegerRegionKind.EMPTY

	def contains(self, value: object) -> bool:
		if type(value) is not int:
			return False
		if self.kind is IntegerRegionKind.EMPTY:
			return False
		if self.kind is IntegerRegionKind.FINITE:
			return value in self.values
		if self.minimum is not None and value < self.minimum:
			return False
		if self.maximum is not None and value > self.maximum:
			return False
		return True

	def witness(self) -> Optional[int]:
		"""Return a deterministic member, or ``None`` when the region is empty."""
		if self.kind is IntegerRegionKind.EMPTY:
			return None
		if self.kind is IntegerRegionKind.FINITE:
			return min(self.values)
		if self.minimum is not None:
			return self.minimum
		if self.maximum is not None:
			return self.maximum
		return 0

	def intersect(self, other: "IntegerRegion") -> "IntegerRegion":
		if not isinstance(other, IntegerRegion):
			raise InvalidProofInput("other must be an IntegerRegion")
		if self.is_empty or other.is_empty:
			return IntegerRegion(IntegerRegionKind.EMPTY)
		if self.kind is IntegerRegionKind.FINITE and other.kind is IntegerRegionKind.FINITE:
			return IntegerRegion.from_finite(self.values & other.values)
		if self.kind is IntegerRegionKind.FINITE:
			return IntegerRegion.from_finite(
				value for value in self.values if other.contains(value)
			)
		if other.kind is IntegerRegionKind.FINITE:
			return IntegerRegion.from_finite(
				value for value in other.values if self.contains(value)
			)
		minimum = self.minimum
		if other.minimum is not None:
			minimum = other.minimum if minimum is None else max(minimum, other.minimum)
		maximum = self.maximum
		if other.maximum is not None:
			maximum = other.maximum if maximum is None else min(maximum, other.maximum)
		return IntegerRegion(IntegerRegionKind.INTERVAL, minimum, maximum)


def _regions_equal(left: IntegerRegion, right: IntegerRegion) -> bool:
	"""Compare two regions by the integer set they denote, not their spelling."""
	if left.is_empty or right.is_empty:
		return left.is_empty and right.is_empty
	if left.kind is IntegerRegionKind.FINITE and right.kind is IntegerRegionKind.FINITE:
		return left.values == right.values
	if left.kind is IntegerRegionKind.INTERVAL and right.kind is IntegerRegionKind.INTERVAL:
		return left.minimum == right.minimum and left.maximum == right.maximum
	finite = left if left.kind is IntegerRegionKind.FINITE else right
	interval = right if left.kind is IntegerRegionKind.FINITE else left
	if interval.minimum is None or interval.maximum is None:
		return False
	width = interval.maximum - interval.minimum + 1
	if width != len(finite.values):
		return False
	for value in finite.values:
		if not interval.contains(value):
			return False
	return True


def _finite_value_sets_equal(left: Tuple[object, ...], right: Tuple[object, ...]) -> bool:
	"""Compare finite domains as sets with canonical bool/int identity."""
	if len(left) != len(right):
		return False
	return {value_key(value) for value in left} == {value_key(value) for value in right}


@dataclass(frozen=True)
class SymbolicConstraint:
	"""A per-leaf restriction over symbolic integers and finite leaves."""

	regions: Mapping[str, IntegerRegion] = field(default_factory=dict)
	finite_values: Mapping[str, Tuple[object, ...]] = field(default_factory=dict)

	def __post_init__(self) -> None:
		if not isinstance(self.regions, Mapping):
			raise InvalidProofInput("regions must be a mapping")
		if not isinstance(self.finite_values, Mapping):
			raise InvalidProofInput("finite_values must be a mapping")
		regions: Dict[str, IntegerRegion] = {}
		for leaf, region in self.regions.items():
			leaf_name = _require_nonempty_string(leaf, "a region leaf")
			if not isinstance(region, IntegerRegion):
				raise InvalidProofInput(f"{leaf_name}: region must be an IntegerRegion")
			regions[leaf_name] = region
		finite: Dict[str, Tuple[object, ...]] = {}
		for leaf, values in self.finite_values.items():
			leaf_name = _require_nonempty_string(leaf, "a finite-value leaf")
			if leaf_name in regions:
				raise InvalidProofInput(f"{leaf_name} cannot be both a region and a finite leaf")
			finite[leaf_name] = _freeze_finite_values(values, f"{leaf_name} finite values")
		object.__setattr__(self, "regions", MappingProxyType(regions))
		object.__setattr__(self, "finite_values", MappingProxyType(finite))

	@property
	def is_empty(self) -> bool:
		for region in self.regions.values():
			if region.is_empty:
				return True
		for values in self.finite_values.values():
			if not values:
				return True
		return False

	@property
	def leaves(self) -> Tuple[str, ...]:
		return tuple(sorted(set(self.regions) | set(self.finite_values)))

	def intersect(self, other: "SymbolicConstraint") -> "SymbolicConstraint":
		if not isinstance(other, SymbolicConstraint):
			raise InvalidProofInput("other must be a SymbolicConstraint")
		regions: Dict[str, IntegerRegion] = dict(self.regions)
		for leaf, region in other.regions.items():
			if leaf in self.finite_values or (leaf in self.regions and leaf in other.finite_values):
				raise InvalidProofInput(f"{leaf}: conflicting region and finite restriction")
			if leaf in regions:
				regions[leaf] = regions[leaf].intersect(region)
			else:
				regions[leaf] = region
		finite: Dict[str, Tuple[object, ...]] = dict(self.finite_values)
		for leaf, values in other.finite_values.items():
			if leaf in self.regions:
				raise InvalidProofInput(f"{leaf}: conflicting region and finite restriction")
			if leaf in finite:
				allowed = {value_key(value) for value in values}
				finite[leaf] = tuple(value for value in finite[leaf] if value_key(value) in allowed)
			else:
				finite[leaf] = values
		return SymbolicConstraint(regions=regions, finite_values=finite)


@dataclass(frozen=True)
class SymbolicLiteral:
	"""One signed ordering atom recorded in a path condition."""

	leaf: str
	relation: SymbolicRelation
	constant: int
	truth: bool

	def __post_init__(self) -> None:
		_require_nonempty_string(self.leaf, "literal leaf")
		if not isinstance(self.relation, SymbolicRelation):
			raise InvalidProofInput("literal relation must be a SymbolicRelation")
		_require_exact_int(self.constant, "literal constant")
		if not isinstance(self.truth, bool):
			raise InvalidProofInput("literal truth must be a boolean")

	@property
	def sort_key(self) -> Tuple[str, str, int, bool]:
		return (self.leaf, self.relation.value, self.constant, self.truth)

	def holds(self, value: object) -> bool:
		exact = _require_exact_int(value, f"{self.leaf} witness")
		if self.relation is SymbolicRelation.LESS_THAN:
			result = exact < self.constant
		elif self.relation is SymbolicRelation.LESS_THAN_OR_EQUAL:
			result = exact <= self.constant
		elif self.relation is SymbolicRelation.GREATER_THAN:
			result = exact > self.constant
		elif self.relation is SymbolicRelation.GREATER_THAN_OR_EQUAL:
			result = exact >= self.constant
		else:  # Defensive; the enum is exhaustive.
			raise InvalidProofInput(f"unrecognized relation {self.relation!r}")
		return result is self.truth


@dataclass(frozen=True)
class SymbolicWitness:
	"""A concrete assignment used as proof evidence."""

	assignment: Mapping[str, object]
	verdict: Optional[str]
	failure_kind: Optional[str]
	path_condition: Tuple[SymbolicLiteral, ...]
	replay_verified: bool

	def __post_init__(self) -> None:
		if not isinstance(self.assignment, Mapping):
			raise InvalidProofInput("assignment must be a mapping")
		try:
			frozen = freeze_assignment(self.assignment)
		except ValueError as error:
			raise InvalidProofInput(f"assignment: {error}") from None
		object.__setattr__(self, "assignment", frozen)
		if self.verdict is not None and self.failure_kind is not None:
			raise InvalidProofInput("a witness cannot be both a verdict and a failure")
		if self.verdict is None and self.failure_kind is None:
			raise InvalidProofInput("a witness must carry a verdict or a failure kind")
		if self.verdict is not None:
			_require_nonempty_string(self.verdict, "witness verdict")
		if self.failure_kind is not None:
			_require_nonempty_string(self.failure_kind, "witness failure kind")
		if not isinstance(self.path_condition, tuple):
			raise InvalidProofInput("path_condition must be a tuple")
		for literal in self.path_condition:
			if not isinstance(literal, SymbolicLiteral):
				raise InvalidProofInput("path_condition must contain SymbolicLiteral values")
		if not isinstance(self.replay_verified, bool):
			raise InvalidProofInput("replay_verified must be a boolean")
		ordered = tuple(sorted(self.path_condition, key=lambda literal: literal.sort_key))
		object.__setattr__(self, "path_condition", ordered)
		for literal in ordered:
			if literal.leaf not in frozen:
				raise InvalidProofInput(f"witness is missing leaf {literal.leaf!r}")
			if not literal.holds(frozen[literal.leaf]):
				raise InvalidProofInput(
					f"witness assignment does not satisfy the path literal on {literal.leaf!r}"
				)


@dataclass(frozen=True)
class Eligibility:
	"""The positive identity of one audited symbolic fragment."""

	engine_id: str
	engine_revision: str
	analysis_revision: str
	fragment_id: str
	fragment_version: str
	manifest_version: str
	manifest_digest: str
	symbolic_leaves: Tuple[str, ...]
	finite_leaves: Tuple[str, ...]
	finite_domains: Mapping[str, Tuple[object, ...]]

	def __post_init__(self) -> None:
		_require_nonempty_string(self.engine_id, "engine_id")
		_require_hex_digest(self.engine_revision, "engine_revision")
		_require_hex_digest(self.analysis_revision, "analysis_revision")
		_require_nonempty_string(self.fragment_id, "fragment_id")
		_require_nonempty_string(self.fragment_version, "fragment_version")
		_require_nonempty_string(self.manifest_version, "manifest_version")
		_require_hex_digest(self.manifest_digest, "manifest_digest")
		if not isinstance(self.symbolic_leaves, tuple) or not self.symbolic_leaves:
			raise InvalidProofInput("symbolic_leaves must be a non-empty tuple")
		if not isinstance(self.finite_leaves, tuple):
			raise InvalidProofInput("finite_leaves must be a tuple")
		symbolic: Set[str] = set()
		for leaf in self.symbolic_leaves:
			name = _require_nonempty_string(leaf, "a symbolic leaf")
			if name in symbolic:
				raise InvalidProofInput(f"duplicate symbolic leaf {name!r}")
			symbolic.add(name)
		finite: Set[str] = set()
		for leaf in self.finite_leaves:
			name = _require_nonempty_string(leaf, "a finite leaf")
			if name in finite:
				raise InvalidProofInput(f"duplicate finite leaf {name!r}")
			if name in symbolic:
				raise InvalidProofInput(f"leaf {name!r} is both symbolic and finite")
			finite.add(name)
		if not isinstance(self.finite_domains, Mapping):
			raise InvalidProofInput("finite_domains must be a mapping")
		domains: Dict[str, Tuple[object, ...]] = {}
		for leaf, values in self.finite_domains.items():
			name = _require_nonempty_string(leaf, "a finite-domain leaf")
			if name not in finite:
				raise InvalidProofInput(f"{name!r} has a finite domain but is not a finite leaf")
			domains[name] = _freeze_finite_values(values, f"{name} finite domain")
			if not domains[name]:
				raise InvalidProofInput(f"{name} has an empty finite domain")
		if set(domains) != finite:
			missing = sorted(finite - set(domains))
			raise InvalidProofInput(f"finite leaves without a declared domain: {missing}")
		object.__setattr__(self, "finite_domains", MappingProxyType(domains))

	@property
	def leaves(self) -> Tuple[str, ...]:
		return self.symbolic_leaves + self.finite_leaves


@runtime_checkable
class SymbolicRunner(Protocol):
	"""The trusted conformance interface supplied by an engine adapter."""

	@property
	def engine_id(self) -> str: ...

	@property
	def action(self) -> str: ...

	@property
	def leaves(self) -> Tuple[str, ...]: ...

	def evaluate(self, assignment: Mapping[str, object]) -> Verdict: ...


@dataclass(frozen=True)
class FunctionSymbolicRunner:
	"""A generic runner for synthetic conformance tests and examples."""

	engine_id: str
	action: str
	leaves: Tuple[str, ...]
	fn: Callable[[Mapping[str, object]], object]

	def __post_init__(self) -> None:
		_require_nonempty_string(self.engine_id, "engine_id")
		if not isinstance(self.action, str):
			raise InvalidProofInput("action must be a string")
		if not isinstance(self.leaves, tuple) or not self.leaves:
			raise InvalidProofInput("leaves must be a non-empty tuple")
		seen: Set[str] = set()
		for leaf in self.leaves:
			name = _require_nonempty_string(leaf, "a runner leaf")
			if name in seen:
				raise InvalidProofInput(f"duplicate runner leaf {name!r}")
			seen.add(name)
		if not callable(self.fn):
			raise InvalidProofInput("fn must be callable")

	def evaluate(self, assignment: Mapping[str, object]) -> Verdict:
		try:
			outcome = self.fn(assignment)
		except BudgetExhausted:
			raise
		except (SymbolicFork, UnsupportedSymbolicOperation):
			raise
		except Exception as error:  # noqa: BLE001 - fail closed on an unknown operation
			raise UnsupportedSymbolicOperation(
				f"{self.engine_id}: symbolic execution raised {type(error).__name__}: {error}"
			) from None
		if isinstance(outcome, Verdict):
			return outcome
		if isinstance(outcome, str) and outcome:
			return Verdict.verdict(outcome)
		raise UnsupportedSymbolicOperation(
			f"{self.engine_id}: a symbolic runner must return a verdict string or Verdict"
		)


class SymbolicFork(Exception):
	"""Internal control flow: an unforced comparison atom was truth-tested."""

	def __init__(self, atom: "Atom") -> None:
		super().__init__(f"fork on {atom.leaf} {atom.relation.value} {atom.constant}")
		self.atom = atom


@dataclass(frozen=True, eq=False, repr=False)
class Atom:
	"""One symbolic comparison ``leaf <relation> constant``."""

	leaf: str
	relation: SymbolicRelation
	constant: int
	_executor: "_SymbolicExecutor" = field(compare=False, hash=False, repr=False)

	def __post_init__(self) -> None:
		_require_nonempty_string(self.leaf, "atom leaf")
		if not isinstance(self.relation, SymbolicRelation):
			raise InvalidProofInput("atom relation must be a SymbolicRelation")
		_require_exact_int(self.constant, "atom constant")

	@property
	def key(self) -> Tuple[str, str, int]:
		return (self.leaf, self.relation.value, self.constant)

	def literal(self, truth: bool) -> SymbolicLiteral:
		return SymbolicLiteral(self.leaf, self.relation, self.constant, truth)

	def __bool__(self) -> bool:
		return self._executor.truth(self)

	def __eq__(self, other: object) -> bool:
		raise UnsupportedSymbolicOperation(
			"equality on a symbolic comparison result is not supported"
		)

	def __ne__(self, other: object) -> bool:
		raise UnsupportedSymbolicOperation(
			"equality on a symbolic comparison result is not supported"
		)

	def __hash__(self) -> int:
		raise UnsupportedSymbolicOperation("hashing a symbolic comparison result is not supported")

	def __int__(self) -> int:
		raise UnsupportedSymbolicOperation("int() on a symbolic comparison result is not supported")

	def __float__(self) -> float:
		raise UnsupportedSymbolicOperation(
			"float() on a symbolic comparison result is not supported"
		)

	def __index__(self) -> int:
		raise UnsupportedSymbolicOperation("__index__ on a symbolic comparison is not supported")

	def __len__(self) -> int:
		raise UnsupportedSymbolicOperation("len() on a symbolic comparison is not supported")

	def __iter__(self) -> object:
		raise UnsupportedSymbolicOperation("iterating a symbolic comparison is not supported")

	def __getitem__(self, index: object) -> object:
		raise UnsupportedSymbolicOperation("indexing a symbolic comparison is not supported")

	def __str__(self) -> str:
		raise UnsupportedSymbolicOperation("formatting a symbolic comparison is not supported")

	def __repr__(self) -> str:
		raise UnsupportedSymbolicOperation("formatting a symbolic comparison is not supported")

	def __format__(self, format_spec: str) -> str:
		raise UnsupportedSymbolicOperation("formatting a symbolic comparison is not supported")


class SymInt:
	"""A symbolic integer leaf; only ordering comparisons with constants are admitted."""

	__slots__ = ("_executor", "leaf")

	def __init__(self, executor: "_SymbolicExecutor", leaf: str) -> None:
		self._executor = executor
		self.leaf = _require_nonempty_string(leaf, "symbolic leaf")

	def _atom(self, relation: SymbolicRelation, other: object) -> Atom:
		if isinstance(other, SymInt):
			raise UnsupportedSymbolicOperation(
				f"{self.leaf}: symbolic-vs-symbolic comparisons are not supported"
			)
		if isinstance(other, bool):
			raise UnsupportedSymbolicOperation(
				f"{self.leaf}: comparison with a boolean constant is not supported"
			)
		if type(other) is not int:
			raise UnsupportedSymbolicOperation(
				f"{self.leaf}: only comparison with an exact integer constant is supported; "
				f"got {type(other).__name__}"
			)
		return Atom(self.leaf, relation, other, self._executor)

	def __lt__(self, other: object) -> Atom:
		return self._atom(SymbolicRelation.LESS_THAN, other)

	def __le__(self, other: object) -> Atom:
		return self._atom(SymbolicRelation.LESS_THAN_OR_EQUAL, other)

	def __gt__(self, other: object) -> Atom:
		return self._atom(SymbolicRelation.GREATER_THAN, other)

	def __ge__(self, other: object) -> Atom:
		return self._atom(SymbolicRelation.GREATER_THAN_OR_EQUAL, other)

	def __eq__(self, other: object) -> bool:
		raise UnsupportedSymbolicOperation(
			f"{self.leaf}: equality/disequality comparisons are not supported"
		)

	def __ne__(self, other: object) -> bool:
		raise UnsupportedSymbolicOperation(
			f"{self.leaf}: equality/disequality comparisons are not supported"
		)

	def __hash__(self) -> int:
		raise UnsupportedSymbolicOperation(
			f"{self.leaf}: hashing a symbolic integer is not supported"
		)

	def __bool__(self) -> bool:
		raise UnsupportedSymbolicOperation(
			f"{self.leaf}: truth conversion of a symbolic integer is not supported; compare it "
			"with an integer constant first"
		)

	def __len__(self) -> int:
		raise UnsupportedSymbolicOperation(f"{self.leaf}: len() is not supported")

	def __index__(self) -> int:
		raise UnsupportedSymbolicOperation(f"{self.leaf}: __index__ is not supported")

	def __int__(self) -> int:
		raise UnsupportedSymbolicOperation(f"{self.leaf}: int() is not supported")

	def __float__(self) -> float:
		raise UnsupportedSymbolicOperation(f"{self.leaf}: float() is not supported")

	def __complex__(self) -> complex:
		raise UnsupportedSymbolicOperation(f"{self.leaf}: complex() is not supported")

	def __round__(self, digits: Optional[int] = None) -> int:
		raise UnsupportedSymbolicOperation(f"{self.leaf}: round() is not supported")

	def __trunc__(self) -> int:
		raise UnsupportedSymbolicOperation(f"{self.leaf}: trunc() is not supported")

	def __floor__(self) -> int:
		raise UnsupportedSymbolicOperation(f"{self.leaf}: floor() is not supported")

	def __ceil__(self) -> int:
		raise UnsupportedSymbolicOperation(f"{self.leaf}: ceil() is not supported")

	def __iter__(self) -> object:
		raise UnsupportedSymbolicOperation(f"{self.leaf}: iteration is not supported")

	def __getitem__(self, index: object) -> object:
		raise UnsupportedSymbolicOperation(f"{self.leaf}: indexing is not supported")

	def __setitem__(self, index: object, value: object) -> None:
		raise UnsupportedSymbolicOperation(f"{self.leaf}: item assignment is not supported")

	def __contains__(self, item: object) -> bool:
		raise UnsupportedSymbolicOperation(f"{self.leaf}: membership is not supported")

	def __getattr__(self, name: str) -> object:
		raise UnsupportedSymbolicOperation(
			f"{self.leaf}: attribute access {name!r} on a symbolic integer is not supported"
		)

	def __call__(self, *args: object, **kwargs: object) -> object:
		raise UnsupportedSymbolicOperation(
			f"{self.leaf}: calling a symbolic integer is not supported"
		)

	def __str__(self) -> str:
		raise UnsupportedSymbolicOperation(
			f"{self.leaf}: formatting a symbolic integer is not supported"
		)

	def __repr__(self) -> str:
		raise UnsupportedSymbolicOperation(
			f"{self.leaf}: formatting a symbolic integer is not supported"
		)

	def __format__(self, format_spec: str) -> str:
		raise UnsupportedSymbolicOperation(
			f"{self.leaf}: formatting a symbolic integer is not supported"
		)

	def _unsupported_arithmetic(self, other: object) -> object:
		raise UnsupportedSymbolicOperation(f"{self.leaf}: symbolic arithmetic is not supported")

	def __add__(self, other: object) -> object:
		return self._unsupported_arithmetic(other)

	def __radd__(self, other: object) -> object:
		return self._unsupported_arithmetic(other)

	def __sub__(self, other: object) -> object:
		return self._unsupported_arithmetic(other)

	def __rsub__(self, other: object) -> object:
		return self._unsupported_arithmetic(other)

	def __mul__(self, other: object) -> object:
		return self._unsupported_arithmetic(other)

	def __rmul__(self, other: object) -> object:
		return self._unsupported_arithmetic(other)

	def __truediv__(self, other: object) -> object:
		return self._unsupported_arithmetic(other)

	def __rtruediv__(self, other: object) -> object:
		return self._unsupported_arithmetic(other)

	def __floordiv__(self, other: object) -> object:
		return self._unsupported_arithmetic(other)

	def __rfloordiv__(self, other: object) -> object:
		return self._unsupported_arithmetic(other)

	def __mod__(self, other: object) -> object:
		return self._unsupported_arithmetic(other)

	def __rmod__(self, other: object) -> object:
		return self._unsupported_arithmetic(other)

	def __pow__(self, other: object, modulo: Optional[object] = None) -> object:
		return self._unsupported_arithmetic(other)

	def __rpow__(self, other: object) -> object:
		return self._unsupported_arithmetic(other)

	def __neg__(self) -> object:
		return self._unsupported_arithmetic(None)

	def __pos__(self) -> object:
		return self._unsupported_arithmetic(None)

	def __abs__(self) -> object:
		return self._unsupported_arithmetic(None)


@dataclass(frozen=True)
class ThresholdProof:
	"""The immutable result of one symbolic sufficiency proof."""

	status: ProofStatus
	engine_id: str
	action: str
	target: str
	budget_usage: BudgetUsage
	note: str
	eligibility: Optional[Eligibility] = None
	assessment: Optional[SymbolicConstraint] = None
	constraint: Optional[SymbolicConstraint] = None
	effective_domain: Optional[SymbolicConstraint] = None
	observed_verdicts: Tuple[str, ...] = ()
	failure_kinds: Mapping[str, int] = field(default_factory=dict)
	counterexample: Optional[SymbolicWitness] = None
	failure_witness: Optional[SymbolicWitness] = None
	target_witness: Optional[SymbolicWitness] = None
	forks: int = 0
	attempted_forks: int = 0
	satisfiable_paths: int = 0
	pruned_paths: int = 0
	finite_contexts: int = 0
	contexts_started: int = 0
	contexts_completed: int = 0
	finite_region_peak: int = 0
	complete: bool = False
	exhausted: bool = False
	exhausted_reason: Optional[str] = None
	unsupported: Optional[str] = None
	remedy: Optional[str] = None
	claim_strength: Optional[ClaimStrength] = None

	def __post_init__(self) -> None:
		if not isinstance(self.status, ProofStatus):
			raise InvalidProofInput("status must be a ProofStatus")
		_require_nonempty_string(self.engine_id, "engine_id")
		if not isinstance(self.action, str):
			raise InvalidProofInput("action must be a string")
		_require_nonempty_string(self.target, "target")
		if not isinstance(self.budget_usage, BudgetUsage):
			raise InvalidProofInput("budget_usage must be a BudgetUsage")
		if not isinstance(self.note, str):
			raise InvalidProofInput("note must be a string")
		if self.eligibility is not None and not isinstance(self.eligibility, Eligibility):
			raise InvalidProofInput("eligibility must be an Eligibility or None")
		for name in ("assessment", "constraint", "effective_domain"):
			value = getattr(self, name)
			if value is not None and not isinstance(value, SymbolicConstraint):
				raise InvalidProofInput(f"{name} must be a SymbolicConstraint or None")
		if not isinstance(self.observed_verdicts, tuple):
			raise InvalidProofInput("observed_verdicts must be a tuple")
		seen: Set[str] = set()
		for verdict in self.observed_verdicts:
			name = _require_nonempty_string(verdict, "an observed verdict")
			if name in seen:
				raise InvalidProofInput(f"duplicate observed verdict {name!r}")
			seen.add(name)
		if not isinstance(self.failure_kinds, Mapping):
			raise InvalidProofInput("failure_kinds must be a mapping")
		failures: Dict[str, int] = {}
		for kind, count in self.failure_kinds.items():
			name = _require_nonempty_string(kind, "a failure kind")
			if isinstance(count, bool) or not isinstance(count, int) or count <= 0:
				raise InvalidProofInput(f"{name}: failure count must be a positive integer")
			failures[name] = count
		object.__setattr__(self, "failure_kinds", MappingProxyType(failures))
		for name in ("counterexample", "failure_witness", "target_witness"):
			value = getattr(self, name)
			if value is not None and not isinstance(value, SymbolicWitness):
				raise InvalidProofInput(f"{name} must be a SymbolicWitness or None")
		for name in (
			"forks",
			"attempted_forks",
			"satisfiable_paths",
			"pruned_paths",
			"finite_contexts",
			"contexts_started",
			"contexts_completed",
			"finite_region_peak",
		):
			value = getattr(self, name)
			if isinstance(value, bool) or not isinstance(value, int) or value < 0:
				raise InvalidProofInput(f"{name} must be a non-negative integer")
		if not isinstance(self.complete, bool) or not isinstance(self.exhausted, bool):
			raise InvalidProofInput("complete and exhausted must be booleans")
		for name in ("exhausted_reason", "unsupported", "remedy"):
			value = getattr(self, name)
			if value is not None and (not isinstance(value, str) or not value.strip()):
				raise InvalidProofInput(f"{name} must be a non-empty string or None")
		if self.exhausted and self.exhausted_reason is None:
			raise InvalidProofInput("an exhausted proof needs an exhausted_reason")
		if not self.exhausted and self.exhausted_reason is not None:
			raise InvalidProofInput("a non-exhausted proof cannot carry an exhausted_reason")
		if self.claim_strength is not None and not isinstance(self.claim_strength, ClaimStrength):
			raise InvalidProofInput("claim_strength must be a ClaimStrength or None")
		self._validate_status()

	def _validate_scope(self) -> None:
		if self.eligibility is None:
			if self.status is not ProofStatus.UNSUPPORTED:
				raise InvalidProofInput("only an unsupported result may omit eligibility")
			if (
				self.assessment is not None
				or self.constraint is not None
				or self.effective_domain is not None
			):
				raise InvalidProofInput(
					"an unsupported result without eligibility cannot carry domains"
				)
			if (
				self.observed_verdicts
				or self.failure_kinds
				or self.forks
				or self.attempted_forks
				or self.satisfiable_paths
				or self.pruned_paths
				or self.finite_contexts
				or self.contexts_started
				or self.contexts_completed
				or self.finite_region_peak
			):
				raise InvalidProofInput(
					"an unsupported result without eligibility cannot carry exploration evidence"
				)
			return
		if self.engine_id != self.eligibility.engine_id:
			raise InvalidProofInput("engine_id does not match the eligibility")
		for name in ("assessment", "constraint"):
			supplied = getattr(self, name)
			if supplied is None:
				continue
			for leaf in supplied.regions:
				if leaf not in self.eligibility.symbolic_leaves:
					raise InvalidProofInput(f"{name} names non-symbolic leaf {leaf!r}")
			for leaf in supplied.finite_values:
				if leaf not in self.eligibility.finite_leaves:
					raise InvalidProofInput(f"{name} names non-finite leaf {leaf!r}")
		if self.effective_domain is not None:
			if set(self.effective_domain.regions) != set(self.eligibility.symbolic_leaves):
				raise InvalidProofInput("effective domain regions do not cover the symbolic leaves")
			if set(self.effective_domain.finite_values) != set(self.eligibility.finite_leaves):
				raise InvalidProofInput(
					"effective domain finite values do not cover the finite leaves"
				)
			for leaf in self.eligibility.symbolic_leaves:
				expected = IntegerRegion.unbounded()
				for supplied in (self.assessment, self.constraint):
					if supplied is not None and leaf in supplied.regions:
						expected = expected.intersect(supplied.regions[leaf])
				if not _regions_equal(self.effective_domain.regions[leaf], expected):
					raise InvalidProofInput(
						f"effective domain region for {leaf!r} is not the eligible assessment/claim "
						"intersection"
					)
			for leaf in self.eligibility.finite_leaves:
				background = self.eligibility.finite_domains[leaf]
				background_keys = {value_key(value) for value in background}
				expected_finite = background
				for name, supplied in (
					("assessment", self.assessment),
					("constraint", self.constraint),
				):
					if supplied is None or leaf not in supplied.finite_values:
						continue
					for value in supplied.finite_values[leaf]:
						if value_key(value) not in background_keys:
							raise InvalidProofInput(
								f"{name} value {value!r} for {leaf!r} is outside the eligible "
								"background domain"
							)
					allowed = {value_key(value) for value in supplied.finite_values[leaf]}
					expected_finite = tuple(
						value for value in expected_finite if value_key(value) in allowed
					)
				if not _finite_value_sets_equal(
					self.effective_domain.finite_values[leaf], expected_finite
				):
					raise InvalidProofInput(
						f"effective domain finite values for {leaf!r} are not the eligible "
						"assessment/claim intersection"
					)
			if self.effective_domain.is_empty:
				if self.finite_contexts != 0:
					raise InvalidProofInput(
						"an empty effective domain cannot report a finite-context product"
					)
			else:
				product = 1
				for leaf in self.eligibility.finite_leaves:
					product *= len(self.effective_domain.finite_values[leaf])
				if self.finite_contexts != product:
					raise InvalidProofInput(
						"finite_contexts does not match the effective finite-context product"
					)
		else:
			if (
				self.finite_contexts
				or self.observed_verdicts
				or self.failure_kinds
				or self.forks
				or self.attempted_forks
				or self.satisfiable_paths
				or self.pruned_paths
				or self.contexts_started
				or self.contexts_completed
				or self.finite_region_peak
			):
				raise InvalidProofInput(
					"a record without an effective domain cannot carry exploration evidence"
				)

	def _validate_witness(self, witness: SymbolicWitness, name: str) -> None:
		if self.eligibility is None or self.effective_domain is None:
			raise InvalidProofInput(f"{name} needs eligibility and an effective domain")
		if not witness.replay_verified:
			raise InvalidProofInput(f"{name} must be replay-verified")
		if set(witness.assignment) != set(self.eligibility.leaves):
			raise InvalidProofInput(f"{name} assignment does not cover the eligible leaves")
		for leaf in self.eligibility.symbolic_leaves:
			value = _require_exact_int(witness.assignment[leaf], f"{name} {leaf}")
			if not self.effective_domain.regions[leaf].contains(value):
				raise InvalidProofInput(
					f"{name} value for {leaf!r} is outside the effective domain"
				)
		for leaf in self.eligibility.finite_leaves:
			allowed = {value_key(value) for value in self.effective_domain.finite_values[leaf]}
			if value_key(witness.assignment[leaf]) not in allowed:
				raise InvalidProofInput(
					f"{name} value for {leaf!r} is outside the effective domain"
				)
		for literal in witness.path_condition:
			if literal.leaf not in self.eligibility.symbolic_leaves:
				raise InvalidProofInput(f"{name} path condition names a non-symbolic leaf")

	def _validate_status(self) -> None:
		status = self.status
		self._validate_scope()
		if self.remedy is not None and status is not ProofStatus.UNSUPPORTED:
			raise InvalidProofInput("only an unsupported result may carry a remedy")
		if (
			self.effective_domain is not None
			and self.effective_domain.is_empty
			and status is not ProofStatus.INCONSISTENT
		):
			raise InvalidProofInput(
				"only an inconsistent result may have an empty effective domain"
			)
		if self.attempted_forks < self.forks:
			raise InvalidProofInput("attempted_forks cannot be smaller than authorized forks")
		if self.attempted_forks - self.forks > 1:
			raise InvalidProofInput("at most one fork attempt may be refused")
		if self.contexts_completed > self.contexts_started:
			raise InvalidProofInput("completed contexts cannot exceed started contexts")
		if self.contexts_started > self.finite_contexts:
			raise InvalidProofInput("started contexts cannot exceed the finite context product")
		if self.complete:
			if (
				self.exhausted
				or self.exhausted_reason is not None
				or self.unsupported is not None
				or self.remedy is not None
			):
				raise InvalidProofInput("a complete result cannot carry interruption metadata")
			if (
				self.contexts_started != self.finite_contexts
				or self.contexts_completed != self.finite_contexts
			):
				raise InvalidProofInput("a complete result must start and complete every context")
			if self.attempted_forks != self.forks:
				raise InvalidProofInput("a complete result cannot contain a refused fork")
		if status is ProofStatus.PROVEN:
			if self.eligibility is None or self.effective_domain is None:
				raise InvalidProofInput("a proven result needs eligibility and an effective domain")
			if self.effective_domain.is_empty:
				raise InvalidProofInput("a proven result cannot have an empty effective domain")
			if not self.complete:
				raise InvalidProofInput("a proven result must be complete")
			if self.finite_contexts < 1:
				raise InvalidProofInput("a proven result needs at least one finite context")
			if self.satisfiable_paths < 1:
				raise InvalidProofInput("a proven result needs a satisfiable target path")
			if self.observed_verdicts != (self.target,):
				raise InvalidProofInput("a proven result must observe exactly the target")
			if self.failure_kinds:
				raise InvalidProofInput("a proven result cannot carry evaluation failures")
			if self.target_witness is None:
				raise InvalidProofInput("a proven result needs a target witness")
			self._validate_witness(self.target_witness, "target_witness")
			if self.target_witness.verdict != self.target:
				raise InvalidProofInput("the target witness verdict must match the target")
			if self.counterexample is not None or self.failure_witness is not None:
				raise InvalidProofInput("a proven result cannot carry a refutation")
			if self.claim_strength is not ClaimStrength.MATHEMATICAL:
				raise InvalidProofInput("a proven result is MATHEMATICAL")
		elif status is ProofStatus.COUNTEREXAMPLE:
			if self.eligibility is None or self.effective_domain is None:
				raise InvalidProofInput("a counterexample result needs eligibility and a domain")
			if self.effective_domain.is_empty:
				raise InvalidProofInput("a counterexample result cannot have an empty domain")
			if self.counterexample is None:
				raise InvalidProofInput("a counterexample result needs a counterexample")
			self._validate_witness(self.counterexample, "counterexample")
			if self.counterexample.verdict is None or self.counterexample.verdict == self.target:
				raise InvalidProofInput("the counterexample verdict must differ from the target")
			if self.counterexample.verdict not in self.observed_verdicts:
				raise InvalidProofInput("the counterexample verdict must be observed")
			if self.target_witness is not None:
				raise InvalidProofInput("a counterexample result cannot carry a target witness")
			if self.failure_witness is not None:
				self._validate_witness(self.failure_witness, "failure_witness")
				if (
					self.failure_witness.verdict is not None
					or self.failure_witness.failure_kind is None
				):
					raise InvalidProofInput(
						"a failure witness must carry a failure kind, not a verdict"
					)
				if self.failure_witness.failure_kind not in self.failure_kinds:
					raise InvalidProofInput("the failure witness kind must be recorded")
			if self.complete:
				if self.finite_contexts < 1 or self.satisfiable_paths < 1:
					raise InvalidProofInput("a complete counterexample needs an inspected context")
				if self.claim_strength is not ClaimStrength.MATHEMATICAL:
					raise InvalidProofInput("a complete counterexample is MATHEMATICAL")
			else:
				if not self.exhausted and self.unsupported is None:
					raise InvalidProofInput("an incomplete counterexample needs an interruption")
				if self.claim_strength is not ClaimStrength.CONSERVATIVE:
					raise InvalidProofInput("an incomplete counterexample is CONSERVATIVE")
		elif status is ProofStatus.FAILURE:
			if self.eligibility is None or self.effective_domain is None:
				raise InvalidProofInput("a failure result needs eligibility and a domain")
			if self.effective_domain.is_empty:
				raise InvalidProofInput("a failure result cannot have an empty domain")
			if self.failure_witness is None:
				raise InvalidProofInput("a failure result needs a failure witness")
			self._validate_witness(self.failure_witness, "failure_witness")
			if (
				self.failure_witness.verdict is not None
				or self.failure_witness.failure_kind is None
			):
				raise InvalidProofInput(
					"a failure witness must carry a failure kind, not a verdict"
				)
			if self.failure_witness.failure_kind not in self.failure_kinds:
				raise InvalidProofInput("the failure witness kind must be recorded")
			if self.counterexample is not None or self.target_witness is not None:
				raise InvalidProofInput("a failure result cannot carry a counterexample or target")
			if self.satisfiable_paths < 1:
				raise InvalidProofInput("a failure result needs a satisfiable failure path")
			if self.complete:
				if self.finite_contexts < 1:
					raise InvalidProofInput("a complete failure needs a finite context")
				if self.claim_strength is not ClaimStrength.MATHEMATICAL:
					raise InvalidProofInput("a complete failure is MATHEMATICAL")
			else:
				if not self.exhausted and self.unsupported is None:
					raise InvalidProofInput("an incomplete failure needs an interruption")
				if self.claim_strength is not ClaimStrength.CONSERVATIVE:
					raise InvalidProofInput("an incomplete failure is CONSERVATIVE")
		elif status is ProofStatus.INCONSISTENT:
			if self.eligibility is None:
				raise InvalidProofInput("an inconsistent result needs eligibility")
			if self.effective_domain is None or not self.effective_domain.is_empty:
				raise InvalidProofInput("an inconsistent result needs an empty effective domain")
			if self.observed_verdicts or self.failure_kinds:
				raise InvalidProofInput("an inconsistent result cannot carry path evidence")
			if self.counterexample is not None or self.failure_witness is not None:
				raise InvalidProofInput("an inconsistent result cannot carry witnesses")
			if self.target_witness is not None:
				raise InvalidProofInput("an inconsistent result cannot carry a target witness")
			if (
				self.forks
				or self.attempted_forks
				or self.satisfiable_paths
				or self.pruned_paths
				or self.finite_contexts
				or self.contexts_started
				or self.contexts_completed
				or self.finite_region_peak
			):
				raise InvalidProofInput("an inconsistent result cannot carry exploration counters")
			if not self.complete:
				raise InvalidProofInput("an empty input domain is decided exactly")
			if self.claim_strength is not None:
				raise InvalidProofInput("an inconsistent result makes no claim")
		elif status is ProofStatus.UNSUPPORTED:
			if self.complete:
				raise InvalidProofInput("an unsupported result cannot be complete")
			if self.unsupported is None or self.remedy is None:
				raise InvalidProofInput("an unsupported result needs a reason and remedy")
			if self.claim_strength is not None:
				raise InvalidProofInput("an unsupported result makes no claim")
			if (
				self.counterexample is not None
				or self.failure_witness is not None
				or self.target_witness is not None
			):
				raise InvalidProofInput("an unsupported result cannot carry witnesses")
			if self.exhausted:
				raise InvalidProofInput("an unsupported result is not a budget stop")
		elif status is ProofStatus.INCOMPLETE:
			if self.complete:
				raise InvalidProofInput("an incomplete result cannot be complete")
			if not self.exhausted:
				raise InvalidProofInput("an incomplete result records the budget stop")
			if self.unsupported is not None or self.remedy is not None:
				raise InvalidProofInput("an incomplete result cannot carry unsupported metadata")
			if self.claim_strength is not None:
				raise InvalidProofInput("an incomplete result makes no claim")
			if self.counterexample is not None or self.failure_witness is not None:
				raise InvalidProofInput("an incomplete result cannot carry a verified refutation")
			if self.target_witness is not None:
				raise InvalidProofInput("an incomplete result cannot carry a target witness")

	@property
	def proved(self) -> bool:
		return self.status is ProofStatus.PROVEN

	@property
	def possible_verdicts(self) -> Optional[Tuple[str, ...]]:
		"""The exhaustive possible-verdict set, available only when complete."""
		return self.observed_verdicts if self.complete else None

	@classmethod
	def unsupported_result(
		cls,
		*,
		engine_id: str,
		action: str,
		target: str,
		reason: str,
		remedy: str,
		budget_usage: BudgetUsage,
	) -> "ThresholdProof":
		return cls(
			status=ProofStatus.UNSUPPORTED,
			engine_id=engine_id,
			action=action,
			target=target,
			budget_usage=budget_usage,
			note=(
				"No symbolic claim is made. The engine has no current audited fragment for "
				"this proof; the reason and remedy are recorded."
			),
			unsupported=reason,
			remedy=remedy,
			complete=False,
		)


@dataclass(frozen=True)
class _EnterFrame:
	atom: Optional[Atom]
	truth: bool
	literal: Optional[SymbolicLiteral]


@dataclass(frozen=True)
class _ExitFrame:
	atom_key: Tuple[str, str, int]
	index: int
	old_region: IntegerRegion
	new_region: IntegerRegion


class _SymbolicExecutor:
	"""Iterative DFS over the audited rule with executor-local forced state."""

	def __init__(
		self,
		runner: SymbolicRunner,
		eligibility: Eligibility,
		effective: SymbolicConstraint,
		ledger: BudgetLedger,
		target: str,
	) -> None:
		self._runner = runner
		self._eligibility = eligibility
		self._effective = effective
		self._ledger = ledger
		self._target = target
		self._symbolic_index = {
			leaf: index for index, leaf in enumerate(eligibility.symbolic_leaves)
		}
		self._base_regions = [effective.regions[leaf] for leaf in eligibility.symbolic_leaves]
		self._symints = {leaf: SymInt(self, leaf) for leaf in eligibility.symbolic_leaves}
		self._forced: Dict[Tuple[str, str, int], bool] = {}
		self._forced_active = False
		self._regions: List[IntegerRegion] = list(self._base_regions)
		self._path: List[SymbolicLiteral] = []
		self._observed: Set[str] = set()
		self._failure_counts: Dict[str, int] = {}
		self._counterexample: Optional[SymbolicWitness] = None
		self._failure_witness: Optional[SymbolicWitness] = None
		self._target_witness: Optional[SymbolicWitness] = None
		self._target_assignment: Optional[Mapping[str, object]] = None
		self._target_path: Optional[Tuple[SymbolicLiteral, ...]] = None
		self._forks = 0
		self._attempted_forks = 0
		self._satisfiable_paths = 0
		self._pruned_paths = 0
		self._contexts_started = 0
		self._contexts_completed = 0
		self._finite_region_peak = 0
		self._retained_finite_values = 0

	def truth(self, atom: Atom) -> bool:
		if not self._forced_active:
			raise UnsupportedSymbolicOperation(
				f"{atom.leaf}: comparison truth requested outside an active symbolic run"
			)
		key = atom.key
		if key not in self._forced:
			raise SymbolicFork(atom)
		return self._forced[key]

	def run(self) -> None:
		per_leaf = [self._effective.finite_values[leaf] for leaf in self._eligibility.finite_leaves]
		for combination in itertools.product(*per_leaf):
			self._contexts_started += 1
			context = dict(zip(self._eligibility.finite_leaves, combination))
			self._explore_context(context)
			self._contexts_completed += 1

	def _explore_context(self, context: Mapping[str, object]) -> None:
		frozen_context = MappingProxyType(dict(context))
		assignment = dict(frozen_context)
		for leaf in self._eligibility.symbolic_leaves:
			assignment[leaf] = self._symints[leaf]
		read_only_assignment = MappingProxyType(assignment)
		self._regions = list(self._base_regions)
		self._path = []
		self._forced = {}
		self._retained_finite_values = sum(
			len(region.values)
			for region in self._regions
			if region.kind is IntegerRegionKind.FINITE
		)
		self._finite_region_peak = max(self._finite_region_peak, self._retained_finite_values)
		stack: List[Union[_EnterFrame, _ExitFrame]] = [_EnterFrame(None, False, None)]
		while stack:
			frame = stack.pop()
			if isinstance(frame, _ExitFrame):
				self._exit(frame)
				continue
			if frame.atom is not None:
				if frame.literal is None:
					raise UnsupportedSymbolicOperation("internal symbolic frame has no literal")
				key = frame.atom.key
				if key in self._forced:
					raise UnsupportedSymbolicOperation(
						f"{frame.atom.leaf}: the executor attempted to fork an already-forced atom"
					)
				index = self._symbolic_index.get(frame.atom.leaf)
				if index is None:
					raise UnsupportedSymbolicOperation(
						f"{frame.atom.leaf}: comparison on a leaf that is not symbolic"
					)
				old_region = self._regions[index]
				if old_region.kind is IntegerRegionKind.FINITE:
					self._charge_validation(len(old_region.values))
				new_region = old_region.intersect(
					IntegerRegion.from_literal(
						frame.atom.relation, frame.atom.constant, frame.truth
					)
				)
				if new_region.is_empty:
					self._pruned_paths += 1
					continue
				self._forced[key] = frame.truth
				self._regions[index] = new_region
				self._path.append(frame.literal)
				if new_region.kind is IntegerRegionKind.FINITE:
					self._retained_finite_values += len(new_region.values)
					self._finite_region_peak = max(
						self._finite_region_peak, self._retained_finite_values
					)
				stack.append(_ExitFrame(key, index, old_region, new_region))
			try:
				outcome = self._invoke(read_only_assignment)
			except SymbolicFork as fork:
				self._handle_fork(fork, stack)
				continue
			except BudgetExhausted:
				raise
			except UnsupportedSymbolicOperation:
				raise
			except Exception as error:  # noqa: BLE001 - fail closed on an unknown operation
				raise UnsupportedSymbolicOperation(
					f"{self._runner.engine_id}: symbolic execution raised "
					f"{type(error).__name__}: {error}"
				) from None
			if not isinstance(outcome, Verdict):
				raise UnsupportedSymbolicOperation(
					f"{self._runner.engine_id}: a symbolic runner returned a non-Verdict"
				)
			self._record_terminal(frozen_context, outcome)
		if self._regions != self._base_regions or self._path or self._forced:
			raise UnsupportedSymbolicOperation(
				"internal symbolic exploration did not restore the context state"
			)

	def _handle_fork(
		self,
		fork: SymbolicFork,
		stack: List[Union[_EnterFrame, _ExitFrame]],
	) -> None:
		atom = fork.atom
		if atom._executor is not self:
			raise UnsupportedSymbolicOperation("a comparison belongs to another symbolic executor")
		if atom.key in self._forced:
			raise UnsupportedSymbolicOperation(
				f"{atom.leaf}: a forced comparison unexpectedly requested a fork"
			)
		self._attempted_forks += 1
		self._ledger.charge(BudgetPool.FORKS)
		self._forks += 1
		stack.append(_EnterFrame(atom, False, atom.literal(False)))
		stack.append(_EnterFrame(atom, True, atom.literal(True)))

	def _invoke(self, assignment: Mapping[str, object]) -> Verdict:
		self._ledger.charge(BudgetPool.EVALUATIONS)
		self._forced_active = True
		try:
			return self._runner.evaluate(assignment)
		finally:
			self._forced_active = False

	def _replay(self, assignment: Mapping[str, object]) -> Verdict:
		self._ledger.charge(BudgetPool.EVALUATIONS)
		try:
			outcome = self._runner.evaluate(assignment)
		except BudgetExhausted:
			raise
		except UnsupportedSymbolicOperation:
			raise
		except Exception as error:  # noqa: BLE001 - fail closed on an unknown operation
			raise UnsupportedSymbolicOperation(
				f"{self._runner.engine_id}: witness replay raised {type(error).__name__}: {error}"
			) from None
		if not isinstance(outcome, Verdict):
			raise UnsupportedSymbolicOperation(
				f"{self._runner.engine_id}: witness replay returned a non-Verdict"
			)
		return outcome

	def _charge_validation(self, count: int) -> None:
		if count > 0:
			self._ledger.charge(BudgetPool.VALIDATIONS, count)

	def _record_terminal(self, context: Mapping[str, object], outcome: Verdict) -> None:
		self._satisfiable_paths += 1
		if outcome.ok:
			assert outcome.value is not None
			self._observed.add(outcome.value)
			if outcome.value != self._target:
				self._verify_verdict_refutation(context, outcome.value)
			elif self._target_assignment is None:
				self._target_assignment = MappingProxyType(
					self._assignment_for(context, tuple(self._regions))
				)
				self._target_path = tuple(self._path)
		else:
			assert outcome.failure_kind is not None
			self._failure_counts[outcome.failure_kind] = (
				self._failure_counts.get(outcome.failure_kind, 0) + 1
			)
			self._verify_failure_refutation(context, outcome.failure_kind)

	def _assignment_for(
		self,
		context: Mapping[str, object],
		regions: Tuple[IntegerRegion, ...],
	) -> Dict[str, object]:
		assignment: Dict[str, object] = {}
		for leaf in self._eligibility.finite_leaves:
			assignment[leaf] = context[leaf]
		for index, leaf in enumerate(self._eligibility.symbolic_leaves):
			region = regions[index]
			if region.kind is IntegerRegionKind.FINITE:
				self._charge_validation(len(region.values))
			value = region.witness()
			if value is None:
				raise UnsupportedSymbolicOperation(
					f"{leaf}: a satisfiable path has no integer witness"
				)
			assignment[leaf] = value
		return assignment

	def _verify_verdict_refutation(self, context: Mapping[str, object], verdict: str) -> None:
		if self._counterexample is not None:
			return
		assignment = self._assignment_for(context, tuple(self._regions))
		replay = self._replay(assignment)
		if not replay.ok or replay.value != verdict:
			actual = replay.value if replay.ok else replay.failure_kind
			raise UnsupportedSymbolicOperation(
				f"{self._runner.engine_id}: counterexample replay disagreed with the symbolic "
				f"outcome {verdict!r} (got {actual!r})"
			)
		self._counterexample = SymbolicWitness(
			assignment=assignment,
			verdict=verdict,
			failure_kind=None,
			path_condition=tuple(self._path),
			replay_verified=True,
		)

	def _verify_failure_refutation(self, context: Mapping[str, object], failure_kind: str) -> None:
		if self._failure_witness is not None:
			return
		assignment = self._assignment_for(context, tuple(self._regions))
		replay = self._replay(assignment)
		if replay.ok or replay.failure_kind != failure_kind:
			actual = replay.value if replay.ok else replay.failure_kind
			raise UnsupportedSymbolicOperation(
				f"{self._runner.engine_id}: failure replay disagreed with the symbolic outcome "
				f"{failure_kind!r} (got {actual!r})"
			)
		self._failure_witness = SymbolicWitness(
			assignment=assignment,
			verdict=None,
			failure_kind=failure_kind,
			path_condition=tuple(self._path),
			replay_verified=True,
		)

	def verify_target_witness(self) -> None:
		if self._target_assignment is None or self._target_path is None:
			return
		replay = self._replay(self._target_assignment)
		if not replay.ok or replay.value != self._target:
			actual = replay.value if replay.ok else replay.failure_kind
			raise UnsupportedSymbolicOperation(
				f"{self._runner.engine_id}: target witness replay disagreed with the symbolic "
				f"outcome {self._target!r} (got {actual!r})"
			)
		self._target_witness = SymbolicWitness(
			assignment=self._target_assignment,
			verdict=self._target,
			failure_kind=None,
			path_condition=self._target_path,
			replay_verified=True,
		)

	def _exit(self, frame: _ExitFrame) -> None:
		self._forced.pop(frame.atom_key, None)
		self._regions[frame.index] = frame.old_region
		self._path.pop()
		if frame.new_region.kind is IntegerRegionKind.FINITE:
			self._retained_finite_values -= len(frame.new_region.values)

	@property
	def observed_verdicts(self) -> Tuple[str, ...]:
		return tuple(sorted(self._observed))

	@property
	def failure_kinds(self) -> Mapping[str, int]:
		return MappingProxyType(dict(sorted(self._failure_counts.items())))

	@property
	def counterexample(self) -> Optional[SymbolicWitness]:
		return self._counterexample

	@property
	def failure_witness(self) -> Optional[SymbolicWitness]:
		return self._failure_witness

	@property
	def target_witness(self) -> Optional[SymbolicWitness]:
		return self._target_witness

	@property
	def forks(self) -> int:
		return self._forks

	@property
	def attempted_forks(self) -> int:
		return self._attempted_forks

	@property
	def satisfiable_paths(self) -> int:
		return self._satisfiable_paths

	@property
	def pruned_paths(self) -> int:
		return self._pruned_paths

	@property
	def contexts_started(self) -> int:
		return self._contexts_started

	@property
	def contexts_completed(self) -> int:
		return self._contexts_completed

	@property
	def finite_region_peak(self) -> int:
		return self._finite_region_peak


def _validate_runner_agreement(
	runner: SymbolicRunner,
	eligibility: Eligibility,
	target: str,
) -> None:
	if not isinstance(eligibility, Eligibility):
		raise InvalidProofInput("eligibility must be an Eligibility")
	if not isinstance(target, str) or not target:
		raise InvalidProofInput("target must be a non-empty string")
	engine_id = getattr(runner, "engine_id", None)
	action = getattr(runner, "action", None)
	leaves = getattr(runner, "leaves", None)
	evaluate = getattr(runner, "evaluate", None)
	if not isinstance(engine_id, str) or not engine_id:
		raise InvalidProofInput("runner.engine_id must be a non-empty string")
	if engine_id != eligibility.engine_id:
		raise InvalidProofInput(
			f"runner engine {engine_id!r} does not match eligibility {eligibility.engine_id!r}"
		)
	if not isinstance(action, str):
		raise InvalidProofInput("runner.action must be a string")
	if not isinstance(leaves, tuple) or not leaves:
		raise InvalidProofInput("runner.leaves must be a non-empty tuple")
	if not callable(evaluate):
		raise InvalidProofInput("runner.evaluate must be callable")
	seen: Set[str] = set()
	for leaf in leaves:
		if not isinstance(leaf, str) or not leaf:
			raise InvalidProofInput("runner leaves must be non-empty strings")
		if leaf in seen:
			raise InvalidProofInput(f"duplicate runner leaf {leaf!r}")
		seen.add(leaf)
	expected = set(eligibility.symbolic_leaves) | set(eligibility.finite_leaves)
	if seen != expected:
		raise InvalidProofInput(
			"runner leaves do not match the eligibility's symbolic and finite leaves"
		)


def _validate_constraint(
	constraint: Optional[SymbolicConstraint],
	name: str,
	eligibility: Eligibility,
	ledger: BudgetLedger,
) -> None:
	if constraint is None:
		return
	if not isinstance(constraint, SymbolicConstraint):
		raise InvalidProofInput(f"{name} must be a SymbolicConstraint or None")
	for leaf, region in constraint.regions.items():
		if leaf not in eligibility.symbolic_leaves:
			raise InvalidProofInput(f"{name} names non-symbolic leaf {leaf!r} as a region")
		if region.kind is IntegerRegionKind.FINITE:
			ledger.charge(BudgetPool.VALIDATIONS, len(region.values))
	for leaf, values in constraint.finite_values.items():
		if leaf not in eligibility.finite_leaves:
			raise InvalidProofInput(f"{name} names non-finite leaf {leaf!r} as finite values")
		allowed = {value_key(value) for value in eligibility.finite_domains[leaf]}
		for value in values:
			ledger.charge(BudgetPool.VALIDATIONS)
			if value_key(value) not in allowed:
				raise InvalidProofInput(
					f"{name}: value {value!r} for {leaf!r} is outside the declared finite domain"
				)


def _build_effective_domain(
	eligibility: Eligibility,
	assessment: Optional[SymbolicConstraint],
	constraint: Optional[SymbolicConstraint],
) -> SymbolicConstraint:
	regions = {leaf: IntegerRegion.unbounded() for leaf in eligibility.symbolic_leaves}
	finite = {leaf: eligibility.finite_domains[leaf] for leaf in eligibility.finite_leaves}
	effective = SymbolicConstraint(regions=regions, finite_values=finite)
	if assessment is not None:
		effective = effective.intersect(assessment)
	if constraint is not None:
		effective = effective.intersect(constraint)
	return effective


def _validated_budget(
	ledger: Optional[BudgetLedger],
	budget: Optional[ResourceBudget],
) -> BudgetLedger:
	if ledger is not None and budget is not None:
		raise InvalidProofInput("pass a ledger or a budget, not both")
	if ledger is not None:
		if not isinstance(ledger, BudgetLedger):
			raise InvalidProofInput("ledger must be a BudgetLedger or None")
		return ledger
	if budget is not None and not isinstance(budget, ResourceBudget):
		raise InvalidProofInput("budget must be a ResourceBudget or None")
	return BudgetLedger(budget)


def _progress_note(status: ProofStatus, target: str, eligibility: Eligibility) -> str:
	base = (
		f"Fragment {eligibility.fragment_id} ({eligibility.fragment_version}) over "
		f"{eligibility.symbolic_leaves!r} and finite leaves {eligibility.finite_leaves!r}; "
		"this is a claim about the implemented rule over the effective domain, not "
		"philosophical truth."
	)
	if status is ProofStatus.PROVEN:
		return (
			f"Proved {target!r} over the effective domain. Every satisfiable path reached the "
			f"target and a concrete target witness replayed. {base}"
		)
	if status is ProofStatus.COUNTEREXAMPLE:
		return (
			f"Did not prove {target!r}: a replay-verified completion reaches another verdict. "
			f"{base}"
		)
	if status is ProofStatus.FAILURE:
		return (
			f"Did not prove {target!r}: a replay-verified completion fails to return a verdict. "
			f"{base}"
		)
	if status is ProofStatus.INCONSISTENT:
		return f"The effective domain is empty; no sufficiency claim is made. {base}"
	if status is ProofStatus.INCOMPLETE:
		return (
			"Exploration stopped before complete coverage; observed verdicts are not an "
			f"exhaustive possible-verdict set. {base}"
		)
	return f"No symbolic claim is made. {base}"


def prove_threshold(
	runner: SymbolicRunner,
	eligibility: Eligibility,
	target: str,
	*,
	assessment: Optional[SymbolicConstraint] = None,
	constraint: Optional[SymbolicConstraint] = None,
	ledger: Optional[BudgetLedger] = None,
	budget: Optional[ResourceBudget] = None,
) -> ThresholdProof:
	"""Prove ``target`` over the effective symbolic/finite domain, or report why not.

	The result is a proof about the implemented rule that ``runner`` executes. It
	is not a claim about philosophical truth and not a general Python verifier.
	"""
	operation_ledger = _validated_budget(ledger, budget)
	operation_ledger.ensure_active()
	executor: Optional[_SymbolicExecutor] = None
	effective_domain: Optional[SymbolicConstraint] = None
	context_product = 0
	try:
		operation_ledger.charge(BudgetPool.VALIDATIONS)
		_validate_runner_agreement(runner, eligibility, target)
		for leaf in eligibility.finite_leaves:
			operation_ledger.charge(BudgetPool.VALIDATIONS, len(eligibility.finite_domains[leaf]))
		_validate_constraint(assessment, "assessment", eligibility, operation_ledger)
		_validate_constraint(constraint, "constraint", eligibility, operation_ledger)
		effective_domain = _build_effective_domain(eligibility, assessment, constraint)
		if effective_domain.is_empty:
			return ThresholdProof(
				status=ProofStatus.INCONSISTENT,
				engine_id=eligibility.engine_id,
				action=runner.action,
				target=target,
				budget_usage=operation_ledger.usage(),
				note=_progress_note(ProofStatus.INCONSISTENT, target, eligibility),
				eligibility=eligibility,
				assessment=assessment,
				constraint=constraint,
				effective_domain=effective_domain,
				complete=True,
			)
		context_product = 1
		for leaf in eligibility.finite_leaves:
			context_product *= len(effective_domain.finite_values[leaf])
		operation_ledger.charge(BudgetPool.COMPLETIONS, context_product)
		executor = _SymbolicExecutor(
			runner, eligibility, effective_domain, operation_ledger, target
		)
		executor.run()
		if executor.counterexample is None and executor.failure_witness is None:
			executor.verify_target_witness()
		status = _normal_status(executor, target)
		unsupported_reason: Optional[str] = None
		if status is ProofStatus.UNSUPPORTED:
			unsupported_reason = (
				"no satisfiable terminal path was found over a nonempty effective domain; "
				"coverage is not established"
			)
		return _proof_from_executor(
			executor,
			status=status,
			eligibility=eligibility,
			action=runner.action,
			target=target,
			assessment=assessment,
			constraint=constraint,
			effective=effective_domain,
			context_product=context_product,
			ledger=operation_ledger,
			complete=status is not ProofStatus.UNSUPPORTED,
			exhausted=False,
			exhausted_reason=None,
			unsupported=unsupported_reason,
		)
	except BudgetExhausted as error:
		status = _preserved_refutation_status(executor) or ProofStatus.INCOMPLETE
		return _proof_from_executor(
			executor,
			status=status,
			eligibility=eligibility,
			action=runner.action,
			target=target,
			assessment=assessment,
			constraint=constraint,
			effective=executor._effective if executor is not None else effective_domain,
			context_product=context_product,
			ledger=operation_ledger,
			complete=False,
			exhausted=True,
			exhausted_reason=str(error),
			unsupported=None,
		)
	except UnsupportedSymbolicOperation as error:
		status = _preserved_refutation_status(executor) or ProofStatus.UNSUPPORTED
		return _proof_from_executor(
			executor,
			status=status,
			eligibility=eligibility,
			action=runner.action,
			target=target,
			assessment=assessment,
			constraint=constraint,
			effective=executor._effective if executor is not None else effective_domain,
			context_product=context_product,
			ledger=operation_ledger,
			complete=False,
			exhausted=False,
			exhausted_reason=None,
			unsupported=str(error),
		)


def _preserved_refutation_status(executor: Optional[_SymbolicExecutor]) -> Optional[ProofStatus]:
	if executor is not None and executor.counterexample is not None:
		return ProofStatus.COUNTEREXAMPLE
	if executor is not None and executor.failure_witness is not None:
		return ProofStatus.FAILURE
	return None


def _normal_status(executor: _SymbolicExecutor, target: str) -> ProofStatus:
	if executor.counterexample is not None:
		return ProofStatus.COUNTEREXAMPLE
	if executor.failure_witness is not None:
		return ProofStatus.FAILURE
	if executor.observed_verdicts == (target,) and executor.target_witness is not None:
		return ProofStatus.PROVEN
	return ProofStatus.UNSUPPORTED


def _proof_from_executor(
	executor: Optional[_SymbolicExecutor],
	*,
	status: ProofStatus,
	eligibility: Eligibility,
	action: str,
	target: str,
	assessment: Optional[SymbolicConstraint],
	constraint: Optional[SymbolicConstraint],
	effective: Optional[SymbolicConstraint],
	context_product: int,
	ledger: BudgetLedger,
	complete: bool,
	exhausted: bool,
	exhausted_reason: Optional[str],
	unsupported: Optional[str],
) -> ThresholdProof:
	# A preserved refutation is decisive even if later exploration stopped.
	if status is ProofStatus.UNSUPPORTED and executor is not None:
		if executor.counterexample is not None:
			status = ProofStatus.COUNTEREXAMPLE
			complete = False
		elif executor.failure_witness is not None:
			status = ProofStatus.FAILURE
			complete = False
	if status is ProofStatus.PROVEN:
		claim: Optional[ClaimStrength] = ClaimStrength.MATHEMATICAL
	elif status in (ProofStatus.COUNTEREXAMPLE, ProofStatus.FAILURE):
		claim = ClaimStrength.MATHEMATICAL if complete else ClaimStrength.CONSERVATIVE
	else:
		claim = None
	note = _progress_note(status, target, eligibility)
	if not complete:
		note += " This report is not a complete coverage claim."
	if unsupported is not None:
		note += f" Unsupported: {unsupported}."
	return ThresholdProof(
		status=status,
		engine_id=eligibility.engine_id,
		action=action,
		target=target,
		budget_usage=ledger.usage(),
		note=note,
		eligibility=eligibility,
		assessment=assessment,
		constraint=constraint,
		effective_domain=effective,
		observed_verdicts=executor.observed_verdicts if executor is not None else (),
		failure_kinds=executor.failure_kinds if executor is not None else {},
		counterexample=executor.counterexample if executor is not None else None,
		failure_witness=executor.failure_witness if executor is not None else None,
		target_witness=executor.target_witness if executor is not None else None,
		forks=executor.forks if executor is not None else 0,
		attempted_forks=executor.attempted_forks if executor is not None else 0,
		satisfiable_paths=executor.satisfiable_paths if executor is not None else 0,
		pruned_paths=executor.pruned_paths if executor is not None else 0,
		finite_contexts=context_product,
		contexts_started=executor.contexts_started if executor is not None else 0,
		contexts_completed=executor.contexts_completed if executor is not None else 0,
		finite_region_peak=executor.finite_region_peak if executor is not None else 0,
		complete=complete,
		exhausted=exhausted,
		exhausted_reason=exhausted_reason,
		unsupported=unsupported,
		remedy=(
			"Use a finite analysis, extend the audited symbolic fragment, or remove the "
			"unsupported operation."
			if status is ProofStatus.UNSUPPORTED
			else None
		),
		claim_strength=claim,
	)


__all__ = [
	"Atom",
	"Eligibility",
	"FunctionSymbolicRunner",
	"IntegerRegion",
	"IntegerRegionKind",
	"InvalidProofInput",
	"ProofStatus",
	"SymbolicConstraint",
	"SymbolicFork",
	"SymbolicLiteral",
	"SymbolicRelation",
	"SymbolicRunner",
	"SymbolicWitness",
	"SymInt",
	"ThresholdProof",
	"UnsupportedSymbolicOperation",
	"prove_threshold",
]
