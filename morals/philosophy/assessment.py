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
from typing import Any, Mapping, Optional, Sequence

from .contracts import (
	PremiseConstraint,
	PremiseDefinition,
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
		"""Build a case from explicit entries and a definition set."""
		return cls(
			label=label,
			entries=entries,
			definitions=definition_mapping(definitions),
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
]
