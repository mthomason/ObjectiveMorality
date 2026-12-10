#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Assessed cases: what a caller knows, what it does not, and why.

An :class:`AssessedCase` stores only the premises a caller supplied. Absence
means unknown; an explicit ``Assessment`` is exact, constrained, or
inapplicable. Neutrality is a property of an exact value, never a generic
assessment status. No default is substituted for a missing premise.
"""

from dataclasses import dataclass, replace
from enum import Enum
from types import MappingProxyType
from typing import Any, Mapping, Optional, Protocol, Sequence

from .contracts import (
	PREMISE_DEFINITIONS,
	EngineContract,
	PremiseConstraint,
	PremiseContractConflict,
	PremiseDefinition,
	builtin_engine_contracts,
	definition_mapping,
)
from .premises import MoralContext

ASSESSMENT_FORMAT = "objective-morality-assessment"
ASSESSMENT_SCHEMA_VERSION = "1"


class AssessmentKind(Enum):
	"""How a supplied premise is assessed."""

	EXACT = "exact"
	CONSTRAINED = "constrained"
	INAPPLICABLE = "inapplicable"


class AssessmentSource(Enum):
	"""Where an assessment came from; evaluation does not consult it."""

	SUPPLIED = "supplied"
	CONVERTED = "converted"


def _freeze(value: Any) -> Any:
	"""Recursively protect common mutable containers without reordering."""
	if isinstance(value, Mapping):
		return MappingProxyType({key: _freeze(item) for key, item in value.items()})
	if isinstance(value, (list, tuple)):
		return tuple(_freeze(item) for item in value)
	if isinstance(value, (set, frozenset)):
		return frozenset(_freeze(item) for item in value)
	return value


@dataclass(frozen=True)
class Assessment:
	"""One premise entry: exact, constrained, or inapplicable."""

	kind: AssessmentKind
	value: Optional[Any] = None
	constraint: Optional[PremiseConstraint] = None
	reason: Optional[str] = None
	source: AssessmentSource = AssessmentSource.SUPPLIED

	def __post_init__(self) -> None:
		if not isinstance(self.kind, AssessmentKind):
			raise TypeError("kind must be an AssessmentKind")
		if not isinstance(self.source, AssessmentSource):
			raise TypeError("source must be an AssessmentSource")
		if self.kind is AssessmentKind.EXACT:
			if self.value is None:
				raise ValueError("An exact assessment needs a value")
			if self.constraint is not None or self.reason is not None:
				raise ValueError("An exact assessment cannot carry a constraint or reason")
			object.__setattr__(self, "value", _freeze(self.value))
		elif self.kind is AssessmentKind.CONSTRAINED:
			if self.constraint is None:
				raise ValueError("A constrained assessment needs a constraint")
			if not isinstance(self.constraint, PremiseConstraint):
				raise TypeError("constraint must be a PremiseConstraint")
			if self.value is not None or self.reason is not None:
				raise ValueError("A constrained assessment cannot carry a value or reason")
		else:
			if not isinstance(self.reason, str) or not self.reason.strip():
				raise ValueError("An inapplicable assessment needs a non-empty reason")
			if self.value is not None or self.constraint is not None:
				raise ValueError("An inapplicable assessment cannot carry a value or constraint")

	@classmethod
	def exact(
		cls, value: Any, source: AssessmentSource = AssessmentSource.SUPPLIED
	) -> "Assessment":
		"""Build an exact assessment."""
		return cls(AssessmentKind.EXACT, value=value, source=source)

	@classmethod
	def constrained(
		cls,
		constraint: PremiseConstraint,
		source: AssessmentSource = AssessmentSource.SUPPLIED,
	) -> "Assessment":
		"""Build a constrained assessment."""
		return cls(AssessmentKind.CONSTRAINED, constraint=constraint, source=source)

	@classmethod
	def inapplicable(
		cls, reason: str, source: AssessmentSource = AssessmentSource.SUPPLIED
	) -> "Assessment":
		"""Build an inapplicable assessment."""
		return cls(AssessmentKind.INAPPLICABLE, reason=reason, source=source)


def _trusted_exact(value: Any, source: AssessmentSource) -> Assessment:
	"""Build an already-frozen exact assessment on a validated path.

	The value must already be validated and frozen by the caller. This avoids
	freezing and validating it twice when converting a complete context, whose
	dataclasses have already validated their fields.
	"""
	assessment = object.__new__(Assessment)
	object.__setattr__(assessment, "kind", AssessmentKind.EXACT)
	object.__setattr__(assessment, "value", value)
	object.__setattr__(assessment, "constraint", None)
	object.__setattr__(assessment, "reason", None)
	object.__setattr__(assessment, "source", source)
	return assessment


@dataclass(frozen=True)
class Readiness:
	"""Whether one engine's required premises are all exact."""

	ready: bool
	missing: tuple[str, ...] = ()
	constrained: tuple[str, ...] = ()
	inapplicable: tuple[str, ...] = ()

	def __post_init__(self) -> None:
		if not isinstance(self.ready, bool):
			raise TypeError("ready must be a boolean")
		for name in ("missing", "constrained", "inapplicable"):
			value = getattr(self, name)
			if not isinstance(value, tuple) or not all(isinstance(key, str) for key in value):
				raise TypeError(f"{name} must be a tuple of premise keys")
		if self.ready != (not self.missing and not self.constrained and not self.inapplicable):
			raise ValueError("ready must be true exactly when no premise is missing or non-exact")


class PremisesNotReady(ValueError):
	"""An engine's required premises are not all exact."""

	def __init__(self, readiness: Readiness) -> None:
		self.readiness = readiness
		parts: list[str] = []
		if readiness.missing:
			parts.append(f"missing: {list(readiness.missing)}")
		if readiness.constrained:
			parts.append(f"constrained: {list(readiness.constrained)}")
		if readiness.inapplicable:
			parts.append(f"inapplicable: {list(readiness.inapplicable)}")
		super().__init__("Premises are not ready; " + "; ".join(parts))


class PremiseCase(Protocol):
	"""A case source the evaluation core can read."""

	@property
	def label(self) -> str:
		"""The case label used in consistency messages."""

	@property
	def definitions(self) -> Mapping[str, PremiseDefinition]:
		"""The definitions this source can supply."""

	def validate_contract(self, contract: EngineContract) -> None:
		"""Raise if the contract's definitions disagree with this case."""

	def readiness(self, contract: EngineContract) -> Readiness:
		"""Return whether the contract's required premises are exact."""

	def premise_values(
		self, contract: EngineContract
	) -> tuple[Optional[tuple[Any, ...]], Readiness]:
		"""Return the contract's exact values in binding order, or readiness."""

	def exact_value(self, key: str) -> Any:
		"""Return an exact premise value, or raise if it is not exact."""

	def has_exact(self, key: str) -> bool:
		"""Return whether the premise is present and exact."""

	def to_context(self) -> MoralContext:
		"""Build a complete context, or raise if any leaf is not exact."""


def _definition_conflict_fields(
	left: PremiseDefinition, right: PremiseDefinition
) -> tuple[str, ...]:
	"""Return machine fields whose values disagree between two definitions."""
	return left.compatibility_differences(right)


@dataclass(frozen=True)
class AssessedCase:
	"""A partial premise assignment with no defaults.

	``entries`` contains only what the caller assessed. A key absent from
	``entries`` is unknown; it is not a zero, false, or neutral value. The
	``definitions`` mapping supplies the authoritative value types and
	domains. Use :meth:`from_entries` or :meth:`from_context` rather than
	constructing the dataclass directly, although direct construction is
	validated too.
	"""

	label: str
	entries: Mapping[str, Assessment]
	definitions: Mapping[str, PremiseDefinition]

	def __post_init__(self) -> None:
		if not isinstance(self.label, str):
			raise TypeError("label must be a string")
		if not isinstance(self.entries, Mapping):
			raise TypeError("entries must be a mapping")
		if not isinstance(self.definitions, Mapping):
			raise TypeError("definitions must be a mapping")
		definition_map = definition_mapping(self.definitions)

		normalized: dict[str, Assessment] = {}
		for key, assessment in self.entries.items():
			if not isinstance(key, str):
				raise TypeError("assessment keys must be strings")
			if key not in definition_map:
				raise ValueError(f"Unknown premise key {key!r}")
			if not isinstance(assessment, Assessment):
				raise TypeError(f"Assessment for {key!r} must be an Assessment")
			definition = definition_map[key]
			if assessment.kind is AssessmentKind.EXACT:
				errors = definition.validate_value(assessment.value, key)
				if errors:
					raise ValueError("; ".join(errors))
				frozen = definition.value_type.freeze(assessment.value)
				normalized[key] = replace(assessment, value=frozen)
			elif assessment.kind is AssessmentKind.CONSTRAINED:
				constraint = assessment.constraint
				if constraint is None:  # Defensive; Assessment already checks.
					raise ValueError(f"Constrained assessment for {key!r} has no constraint")
				errors = definition.validate_constraint(constraint, key)
				if errors:
					raise ValueError("; ".join(errors))
				normalized[key] = assessment
			else:
				normalized[key] = assessment

		object.__setattr__(self, "entries", MappingProxyType(normalized))
		object.__setattr__(self, "definitions", definition_map)

	@classmethod
	def _from_validated(
		cls,
		label: str,
		entries: Mapping[str, Assessment],
		definitions: Mapping[str, PremiseDefinition],
	) -> "AssessedCase":
		"""Build a case whose entries and definitions are already validated.

		This is a private fast path for complete-context conversion. The
		caller must have validated each value against its definition and
		frozen it. No public caller can use it to skip validation.
		"""
		case = object.__new__(cls)
		object.__setattr__(case, "label", label)
		object.__setattr__(case, "entries", MappingProxyType(dict(entries)))
		object.__setattr__(case, "definitions", definitions)
		return case

	@classmethod
	def from_entries(
		cls,
		label: str,
		entries: Mapping[str, Assessment],
		definitions: Optional[Sequence[PremiseDefinition] | Mapping[str, PremiseDefinition]] = None,
	) -> "AssessedCase":
		"""Build a case from explicit entries and a definition set.

		With no definition source, accept every built-in canonical definition
		plus the legacy complete-context definitions. This makes a direct
		canonical case callable without restating the contract list; an unknown
		key is still rejected.
		"""
		if definitions is None:
			by_key: dict[str, PremiseDefinition] = dict(PREMISE_DEFINITIONS)
			for contract in builtin_engine_contracts():
				for binding in contract.bindings:
					by_key.setdefault(binding.definition.key, binding.definition)
			definition_source: Sequence[PremiseDefinition] | Mapping[str, PremiseDefinition] = (
				tuple(by_key.values())
			)
		else:
			definition_source = definitions
		return cls(
			label=label,
			entries=entries,
			definitions=definition_mapping(definition_source),
		)

	@classmethod
	def from_context(
		cls,
		context: MoralContext,
		label: str = "complete_case",
		definitions: Optional[Sequence[PremiseDefinition] | Mapping[str, PremiseDefinition]] = None,
	) -> "AssessedCase":
		"""Convert a complete ``MoralContext`` to an all-exact assessment.

		This is the compatibility path for the engines in milestone 1. Every
		leaf becomes an exact assessment with source ``CONVERTED``; the values
		are the context's documented values, including its defaults.
		"""
		if not isinstance(context, MoralContext):
			raise TypeError("context must be a MoralContext")
		if not isinstance(label, str):
			raise TypeError("label must be a string")
		definition_map = definition_mapping(definitions)
		custom_definitions = definitions is not None
		document = context.to_dict()
		entries: dict[str, Assessment] = {}
		for key, definition in definition_map.items():
			try:
				raw_value = _lookup(document, key)
			except KeyError as error:
				raise ValueError(
					f"Complete-case conversion cannot supply custom premise {key!r}; "
					"use AssessedCase.from_entries for custom premises."
				) from error
			value = definition.value_type.from_json_value(raw_value)
			if custom_definitions:
				errors = definition.validate_value(value, key)
				if errors:
					raise ValueError("; ".join(errors))
			frozen = definition.value_type.freeze(value)
			entries[key] = _trusted_exact(frozen, AssessmentSource.CONVERTED)
		return cls._from_validated(label, entries, definition_map)

	def entry(self, key: str) -> Optional[Assessment]:
		"""Return the assessment for a key, or None when it is unknown."""
		return self.entries.get(key)

	def assessed_keys(self) -> tuple[str, ...]:
		"""Return the supplied keys in the case's insertion order."""
		return tuple(self.entries)

	def validate_contract(self, contract: EngineContract) -> None:
		"""Raise if this case's definitions disagree with the contract.

		Matching premise keys alone are not enough: a custom definition with
		the same key but a different version, value type, domain, owner, or
		semantics is a different premise.
		"""
		if not isinstance(contract, EngineContract):
			raise TypeError("contract must be an EngineContract")
		_validate_contract_definitions(self.definitions, contract)

	def readiness(self, contract: EngineContract) -> Readiness:
		"""Return whether the contract's required premises are all exact.

		Call :meth:`validate_contract` separately when the contract may not
		share this case's definitions; the evaluation core does so once per
		selected engine.
		"""
		missing: list[str] = []
		constrained: list[str] = []
		inapplicable: list[str] = []
		for binding in contract.bindings:
			key = binding.definition.key
			assessment = self.entries.get(key)
			if assessment is None:
				missing.append(key)
			elif assessment.kind is AssessmentKind.CONSTRAINED:
				constrained.append(key)
			elif assessment.kind is AssessmentKind.INAPPLICABLE:
				inapplicable.append(key)
		return Readiness(
			not missing and not constrained and not inapplicable,
			tuple(missing),
			tuple(constrained),
			tuple(inapplicable),
		)

	def premise_values(
		self, contract: EngineContract
	) -> tuple[Optional[tuple[Any, ...]], Readiness]:
		"""Return the contract's exact values in binding order, or readiness."""
		missing: list[str] = []
		constrained: list[str] = []
		inapplicable: list[str] = []
		values: list[Any] = []
		for binding in contract.bindings:
			key = binding.definition.key
			assessment = self.entries.get(key)
			if assessment is None:
				missing.append(key)
			elif assessment.kind is AssessmentKind.CONSTRAINED:
				constrained.append(key)
			elif assessment.kind is AssessmentKind.INAPPLICABLE:
				inapplicable.append(key)
			else:
				values.append(assessment.value)
		readiness = Readiness(
			not missing and not constrained and not inapplicable,
			tuple(missing),
			tuple(constrained),
			tuple(inapplicable),
		)
		return (tuple(values) if readiness.ready else None), readiness

	def exact_value(self, key: str) -> Any:
		"""Return an exact premise value, or raise if it is not exact."""
		assessment = self.entries.get(key)
		if assessment is None:
			raise KeyError(f"Premise {key!r} is unknown")
		if assessment.kind is not AssessmentKind.EXACT:
			raise ValueError(f"Premise {key!r} is {assessment.kind.value}, not exact")
		return assessment.value

	def has_exact(self, key: str) -> bool:
		"""Return whether the premise is present and exact."""
		assessment = self.entries.get(key)
		return assessment is not None and assessment.kind is AssessmentKind.EXACT

	def to_context(self) -> MoralContext:
		"""Build a complete context, refusing if any v1 leaf is not exact."""
		missing: list[str] = []
		constrained: list[str] = []
		inapplicable: list[str] = []
		values: dict[str, Any] = {}
		for key in PREMISE_DEFINITIONS:
			assessment = self.entries.get(key)
			if assessment is None:
				missing.append(key)
			elif assessment.kind is AssessmentKind.CONSTRAINED:
				constrained.append(key)
			elif assessment.kind is AssessmentKind.INAPPLICABLE:
				inapplicable.append(key)
			else:
				values[key] = assessment.value
		if missing or constrained or inapplicable:
			raise PremisesNotReady(
				Readiness(False, tuple(missing), tuple(constrained), tuple(inapplicable))
			)
		return MoralContext.from_dict(_context_document(values))

	def to_document(self) -> dict[str, Any]:
		"""Return the versioned assessment document."""
		premises: dict[str, Any] = {}
		for key, assessment in self.entries.items():
			definition = self.definitions[key]
			if assessment.kind is AssessmentKind.EXACT:
				entry: dict[str, Any] = {
					"value": definition.value_type.to_json_value(assessment.value)
				}
				if assessment.source is not AssessmentSource.SUPPLIED:
					entry["source"] = assessment.source.value
			elif assessment.kind is AssessmentKind.CONSTRAINED:
				constraint = assessment.constraint
				if constraint is None:  # Defensive.
					raise ValueError(f"Constrained assessment for {key!r} has no constraint")
				entry = {"constraint": constraint.to_document(definition.value_type)}
				if assessment.source is not AssessmentSource.SUPPLIED:
					entry["source"] = assessment.source.value
			else:
				entry = {"inapplicable": assessment.reason}
				if assessment.source is not AssessmentSource.SUPPLIED:
					entry["source"] = assessment.source.value
			premises[key] = entry
		return {
			"format": ASSESSMENT_FORMAT,
			"version": ASSESSMENT_SCHEMA_VERSION,
			"label": self.label,
			"premises": premises,
		}


def _set_path(document: dict[str, Any], key: str, value: Any) -> None:
	"""Set one dotted path in a nested document."""
	current = document
	segments = key.split(".")
	for segment in segments[:-1]:
		next_level = current.get(segment)
		if not isinstance(next_level, dict):
			next_level = {}
			current[segment] = next_level
		current = next_level
	current[segments[-1]] = value


def _context_document(values: Mapping[str, Any]) -> dict[str, Any]:
	"""Convert exact v1 premise values to a complete-case document."""
	document: dict[str, Any] = {}
	for key, definition in PREMISE_DEFINITIONS.items():
		_set_path(document, key, definition.value_type.to_json_value(values[key]))
	return document


def _validate_contract_definitions(
	definitions: Mapping[str, PremiseDefinition], contract: EngineContract
) -> None:
	"""Raise when a case's definitions disagree with a contract's bindings."""
	if definitions is PREMISE_DEFINITIONS and contract.uses_builtin_definitions:
		return
	for binding in contract.bindings:
		key = binding.definition.key
		case_definition = definitions.get(key)
		if case_definition is None or case_definition is binding.definition:
			continue
		fields = _definition_conflict_fields(case_definition, binding.definition)
		if fields:
			raise PremiseContractConflict(key, (contract.engine_id,), fields)


_PREMISE_READERS = {
	key: (tuple(key.split(".")), definition.value_type.freeze)
	for key, definition in PREMISE_DEFINITIONS.items()
}


class CompleteContextCase:
	"""A lightweight, validated snapshot of a complete ``MoralContext``.

	The snapshot is lazy per premise, not a coherent snapshot of the whole
	context. A premise is read, validated, and frozen the first time it is
	asked for; later accesses in the same evaluation reuse that frozen value.
	A premise that has not been read yet can observe a context mutation that
	happens during the evaluation. The runner does not mutate the context, but
	this class does not promise isolation from concurrent or engine-initiated
	mutation. A new source is built for each run, so a later legitimate change
	to the original context is observed by the next evaluation.
	"""

	def __init__(self, context: MoralContext, label: str) -> None:
		if not isinstance(context, MoralContext):
			raise TypeError("context must be a MoralContext")
		if not isinstance(label, str):
			raise TypeError("label must be a string")
		self.label = label
		self.definitions: Mapping[str, PremiseDefinition] = PREMISE_DEFINITIONS
		self._context = context
		self._values: dict[str, Any] = {}

	def _read(self, key: str) -> Any:
		"""Read, validate, and cache one premise; assume a cache miss."""
		segments, freeze = _PREMISE_READERS[key]
		raw: Any = self._context
		try:
			for segment in segments:
				raw = getattr(raw, segment)
		except AttributeError:
			raise KeyError(f"Complete context has no premise {key!r}") from None
		try:
			frozen = freeze(raw)
		except TypeError as error:
			raise ValueError(f"{key}: {error}") from None
		self._values[key] = frozen
		return frozen

	def validate_contract(self, contract: EngineContract) -> None:
		"""Raise if a contract's definitions disagree with the built-ins."""
		if not isinstance(contract, EngineContract):
			raise TypeError("contract must be an EngineContract")
		_validate_contract_definitions(self.definitions, contract)

	def readiness(self, contract: EngineContract) -> Readiness:
		"""Return which required premise keys this context cannot supply.

		Call :meth:`validate_contract` separately when a custom contract may
		redefine a built-in key; the evaluation core does so once per engine.
		Values already in the per-evaluation cache are not read again.
		"""
		missing: list[str] = []
		for binding in contract.bindings:
			key = binding.definition.key
			if key not in PREMISE_DEFINITIONS:
				missing.append(key)
			else:
				self.exact_value(key)
		return Readiness(not missing, tuple(missing))

	def premise_values(
		self, contract: EngineContract
	) -> tuple[Optional[tuple[Any, ...]], Readiness]:
		"""Return the contract's exact values in binding order, or readiness."""
		cached = self._values
		values: list[Any] = []
		if contract.uses_builtin_definitions:
			for segments, definition in contract._projection_steps:
				key = definition.key
				if key in cached:
					values.append(cached[key])
					continue
				raw: Any = self._context
				try:
					for segment in segments:
						raw = getattr(raw, segment)
				except AttributeError:
					raise KeyError(f"Complete context has no premise {key!r}") from None
				try:
					frozen = definition.value_type.freeze(raw)
				except TypeError as error:
					raise ValueError(f"{key}: {error}") from None
				constraint = definition.domain_constraint
				if constraint is not None and not constraint.allows(frozen):
					raise ValueError(f"{key}: value is outside the premise's admissible domain")
				cached[key] = frozen
				values.append(frozen)
			return tuple(values), Readiness(True)

		missing: list[str] = []
		for binding in contract.bindings:
			key = binding.definition.key
			if key not in PREMISE_DEFINITIONS:
				missing.append(key)
			elif key in cached:
				values.append(cached[key])
			else:
				values.append(self._read(key))
		readiness = Readiness(not missing, tuple(missing))
		return (tuple(values) if readiness.ready else None), readiness

	def exact_value(self, key: str) -> Any:
		"""Return a validated, frozen value from the snapshot."""
		cached = self._values
		try:
			return cached[key]
		except KeyError:
			return self._read(key)

	def has_exact(self, key: str) -> bool:
		"""Return whether the complete context supplies this premise."""
		return key in PREMISE_DEFINITIONS

	def to_context(self) -> MoralContext:
		"""Build a complete context, reusing every value already snapshotted."""
		values = {key: self.exact_value(key) for key in PREMISE_DEFINITIONS}
		return MoralContext.from_dict(_context_document(values))


def build_premise_view(contract: EngineContract, source: PremiseCase) -> Any:
	"""Build a contract's typed premise view from an exact case source."""
	if not isinstance(contract, EngineContract):
		raise TypeError("contract must be an EngineContract")
	if contract.premise_type is None:
		raise TypeError(f"Engine contract {contract.engine_id!r} does not declare a premise view")
	values, readiness = source.premise_values(contract)
	if values is None:
		raise PremisesNotReady(readiness)
	return contract.premise_type(*values)


def _lookup(document: Mapping[str, Any], key: str) -> Any:
	"""Read a dotted premise path from a complete-case document."""
	current: Any = document
	for segment in key.split("."):
		if not isinstance(current, Mapping) or segment not in current:
			raise KeyError(f"Complete case has no premise {key!r}")
		current = current[segment]
	return current


__all__ = [
	"ASSESSMENT_FORMAT",
	"ASSESSMENT_SCHEMA_VERSION",
	"AssessedCase",
	"Assessment",
	"AssessmentKind",
	"AssessmentSource",
	"CompleteContextCase",
	"PremiseCase",
	"PremisesNotReady",
	"Readiness",
	"build_premise_view",
]
