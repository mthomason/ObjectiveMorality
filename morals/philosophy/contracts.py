#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Premise definitions, engine contracts, and profile composition.

This module names premise leaves, describes their value types and admissible
domains, and lets an engine declare which leaves it may read. The canonical
0.8 engines define their contracts and typed views in their own tradition
modules; this module keeps the shared definitions, the legacy complete-context
contracts used by historical replay, and the composition machinery.

The module has no dependencies outside the philosophy layer and the standard
library.
"""

import re
from abc import ABC, abstractmethod
from collections.abc import Mapping as MappingOrigin
from dataclasses import dataclass, field, fields, is_dataclass
from enum import Enum
from types import MappingProxyType
from typing import Any, Mapping, Optional, Sequence, Type, get_args, get_origin, get_type_hints

from .premise_views import (
	AristotelianPremises,
	CarePremises,
	ContractualistPremises,
	KantianPremises,
	NietzscheanPremises,
	RawlsianPremises,
	RossianPremises,
	UtilitarianPremises,
)
from .premises import (
	AgentType,
	DutyType,
	ImpactSubject,
	MoralContext,
	RelationshipImpact,
	RelationshipType,
	TimeHorizon,
	Vice,
	Virtue,
)
from .values import (
	AristotelianMoralValue,
	CareMoralValue,
	ContractualistMoralValue,
	KantianMoralValue,
	NietzscheanMoralValue,
	PhilosophicalMoralValue,
	RawlsianMoralValue,
	RossianMoralValue,
	UtilitarianMoralValue,
)

PREMISE_CONTRACT_VERSION = "1"

# A stable key is one or more lowercase snake-case segments separated by dots.
# Existing complete-case paths use this form; custom definitions should keep it.
PREMISE_KEY_PATTERN = re.compile(r"\A[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)*\Z")

_ValueSignature = tuple[Any, ...]


def _value_signature(value: Any) -> _ValueSignature:
	"""Return a comparable structural signature for a constraint value."""
	if isinstance(value, Enum):
		return ("enum", type(value).__module__, type(value).__qualname__, value.name)
	if isinstance(value, bool):
		return ("bool", value)
	if isinstance(value, int):
		return ("int", value)
	if isinstance(value, str):
		return ("str", value)
	if isinstance(value, tuple):
		return ("tuple", tuple(_value_signature(item) for item in value))
	raise TypeError(f"Unsupported constraint value type: {type(value).__name__}")


class PremiseValueType(ABC):
	"""The type and JSON representation of one premise value."""

	@abstractmethod
	def validate(self, value: Any, path: str) -> list[str]:
		"""Return every validation error for a Python value."""

	@abstractmethod
	def freeze(self, value: Any) -> Any:
		"""Return an immutable form of a validated Python value."""

	@abstractmethod
	def to_json_value(self, value: Any) -> Any:
		"""Convert a Python value to a JSON-ready value."""

	@abstractmethod
	def from_json_value(self, value: Any) -> Any:
		"""Convert a JSON-ready value to a Python value."""

	@abstractmethod
	def to_json_schema(self) -> dict[str, Any]:
		"""Return a draft-07 JSON Schema node for the value."""

	@abstractmethod
	def signature(self) -> _ValueSignature:
		"""Return a comparable structural signature for composition."""

	def _type_error(self, value: Any, path: str, expected: str) -> list[str]:
		return [f"{path}: expected {expected}; got {type(value).__name__}"]


@dataclass(frozen=True)
class IntegerType(PremiseValueType):
	"""An integer that rejects booleans and non-integers."""

	def validate(self, value: Any, path: str) -> list[str]:
		if isinstance(value, bool) or not isinstance(value, int):
			return self._type_error(value, path, "an integer")
		return []

	def freeze(self, value: Any) -> int:
		if isinstance(value, bool):
			raise TypeError("value must be an integer")
		if not isinstance(value, int):
			raise TypeError("value must be an integer")
		return value

	def to_json_value(self, value: Any) -> Any:
		return value

	def from_json_value(self, value: Any) -> Any:
		return value

	def to_json_schema(self) -> dict[str, Any]:
		return {"type": "integer"}

	def signature(self) -> _ValueSignature:
		return ("integer",)


@dataclass(frozen=True)
class BooleanType(PremiseValueType):
	"""A boolean value."""

	def validate(self, value: Any, path: str) -> list[str]:
		if not isinstance(value, bool):
			return self._type_error(value, path, "a boolean")
		return []

	def freeze(self, value: Any) -> bool:
		if not isinstance(value, bool):
			raise TypeError("value must be a boolean")
		return value

	def to_json_value(self, value: Any) -> Any:
		return value

	def from_json_value(self, value: Any) -> Any:
		return value

	def to_json_schema(self) -> dict[str, Any]:
		return {"type": "boolean"}

	def signature(self) -> _ValueSignature:
		return ("boolean",)


@dataclass(frozen=True)
class TextType(PremiseValueType):
	"""A free-text value."""

	def validate(self, value: Any, path: str) -> list[str]:
		if not isinstance(value, str):
			return self._type_error(value, path, "a string")
		return []

	def freeze(self, value: Any) -> str:
		if not isinstance(value, str):
			raise TypeError("value must be a string")
		return value

	def to_json_value(self, value: Any) -> Any:
		return value

	def from_json_value(self, value: Any) -> Any:
		return value

	def to_json_schema(self) -> dict[str, Any]:
		return {"type": "string"}

	def signature(self) -> _ValueSignature:
		return ("text",)


@dataclass(frozen=True)
class EnumType(PremiseValueType):
	"""A member of a JSON-facing enum, represented by its name in JSON."""

	enum_type: Type[Enum]

	def __post_init__(self) -> None:
		if not isinstance(self.enum_type, type) or not issubclass(self.enum_type, Enum):
			raise TypeError("enum_type must be an Enum subclass")

	def validate(self, value: Any, path: str) -> list[str]:
		if not isinstance(value, self.enum_type):
			return [f"{path}: expected a {self.enum_type.__name__} member"]
		return []

	def freeze(self, value: Any) -> Any:
		if not isinstance(value, self.enum_type):
			raise TypeError(f"expected a {self.enum_type.__name__} member")
		return value

	def to_json_value(self, value: Any) -> Any:
		return value.name

	def from_json_value(self, value: Any) -> Any:
		if isinstance(value, self.enum_type):
			return value
		if not isinstance(value, str):
			raise ValueError(
				f"expected a {self.enum_type.__name__} name; got {type(value).__name__}"
			)
		try:
			return self.enum_type[value]
		except KeyError:
			members = ", ".join(member.name for member in self.enum_type)
			raise ValueError(
				f"'{value}' is not a member of {self.enum_type.__name__}; expected one of: {members}"
			) from None

	def to_json_schema(self) -> dict[str, Any]:
		return {
			"type": "string",
			"enum": [member.name for member in self.enum_type],
		}

	def signature(self) -> _ValueSignature:
		return (
			"enum",
			self.enum_type.__module__,
			self.enum_type.__qualname__,
			tuple(member.name for member in self.enum_type),
		)


@dataclass(frozen=True)
class ListType(PremiseValueType):
	"""An ordered, homogeneous list; order and multiplicity are significant."""

	item_type: PremiseValueType

	def __post_init__(self) -> None:
		if not isinstance(self.item_type, PremiseValueType):
			raise TypeError("item_type must be a PremiseValueType")

	def validate(self, value: Any, path: str) -> list[str]:
		if not isinstance(value, (list, tuple)):
			return self._type_error(value, path, "a list")
		errors: list[str] = []
		for index, item in enumerate(value):
			errors.extend(self.item_type.validate(item, f"{path}[{index}]"))
		return errors

	def freeze(self, value: Any) -> tuple[Any, ...]:
		if not isinstance(value, (list, tuple)):
			raise TypeError(f"expected a list; got {type(value).__name__}")
		frozen: list[Any] = []
		for index, item in enumerate(value):
			try:
				frozen.append(self.item_type.freeze(item))
			except TypeError as error:
				raise TypeError(f"[{index}]: {error}") from None
		return tuple(frozen)

	def to_json_value(self, value: Any) -> Any:
		return [self.item_type.to_json_value(item) for item in value]

	def from_json_value(self, value: Any) -> tuple[Any, ...]:
		if not isinstance(value, list):
			raise ValueError(f"expected a JSON array; got {type(value).__name__}")
		return tuple(self.item_type.from_json_value(item) for item in value)

	def to_json_schema(self) -> dict[str, Any]:
		return {"type": "array", "items": self.item_type.to_json_schema()}

	def signature(self) -> _ValueSignature:
		return ("list", self.item_type.signature())


@dataclass(frozen=True)
class MappingType(PremiseValueType):
	"""A mapping from enum names to homogeneous values."""

	key_type: EnumType
	value_type: PremiseValueType

	def __post_init__(self) -> None:
		if not isinstance(self.key_type, EnumType):
			raise TypeError("key_type must be an EnumType")
		if not isinstance(self.value_type, PremiseValueType):
			raise TypeError("value_type must be a PremiseValueType")

	def validate(self, value: Any, path: str) -> list[str]:
		if not isinstance(value, Mapping):
			return self._type_error(value, path, "a mapping")
		errors: list[str] = []
		for key, item in value.items():
			errors.extend(self.key_type.validate(key, f"{path} key"))
			errors.extend(self.value_type.validate(item, f"{path}[{key!r}]"))
		return errors

	def freeze(self, value: Any) -> Mapping[Any, Any]:
		if not isinstance(value, Mapping):
			raise TypeError(f"expected a mapping; got {type(value).__name__}")
		frozen: dict[Any, Any] = {}
		for key, item in value.items():
			try:
				frozen_key = self.key_type.freeze(key)
			except TypeError as error:
				raise TypeError(f"key {key!r}: {error}") from None
			try:
				frozen[frozen_key] = self.value_type.freeze(item)
			except TypeError as error:
				raise TypeError(f"[{key!r}]: {error}") from None
		return MappingProxyType(frozen)

	def to_json_value(self, value: Any) -> Any:
		return {
			self.key_type.to_json_value(key): self.value_type.to_json_value(item)
			for key, item in value.items()
		}

	def from_json_value(self, value: Any) -> dict[Any, Any]:
		if not isinstance(value, Mapping):
			raise ValueError(f"expected a JSON object; got {type(value).__name__}")
		return {
			self.key_type.from_json_value(key): self.value_type.from_json_value(item)
			for key, item in value.items()
		}

	def to_json_schema(self) -> dict[str, Any]:
		return {
			"type": "object",
			"propertyNames": {"enum": [member.name for member in self.key_type.enum_type]},
			"additionalProperties": self.value_type.to_json_schema(),
		}

	def signature(self) -> _ValueSignature:
		return ("mapping", self.key_type.signature(), self.value_type.signature())


class PremiseConstraint(ABC):
	"""A set of admissible values for a premise."""

	@abstractmethod
	def allows(self, value: Any) -> bool:
		"""Return whether a Python value is admissible."""

	@abstractmethod
	def intersects(self, other: "PremiseConstraint") -> bool:
		"""Return whether the two constraints share an admissible value."""

	@abstractmethod
	def supports(self, value_type: PremiseValueType) -> bool:
		"""Return whether the constraint kind is valid for the value type."""

	@abstractmethod
	def validate_for(self, value_type: PremiseValueType, path: str) -> list[str]:
		"""Return every type/domain error for this constraint."""

	@abstractmethod
	def signature(self) -> _ValueSignature:
		"""Return a comparable structural signature."""

	@abstractmethod
	def to_document(self, value_type: PremiseValueType) -> dict[str, Any]:
		"""Return the JSON document form for an assessment."""


@dataclass(frozen=True)
class IntegerRange(PremiseConstraint):
	"""An inclusive integer interval with optional bounds."""

	minimum: Optional[int] = None
	maximum: Optional[int] = None

	def __post_init__(self) -> None:
		for name, value in (("minimum", self.minimum), ("maximum", self.maximum)):
			if value is not None and (isinstance(value, bool) or not isinstance(value, int)):
				raise TypeError(f"{name} must be an integer or None")
		if self.minimum is not None and self.maximum is not None:
			if self.minimum > self.maximum:
				raise ValueError("IntegerRange minimum must not exceed maximum")

	def allows(self, value: Any) -> bool:
		if isinstance(value, bool) or not isinstance(value, int):
			return False
		if self.minimum is not None and value < self.minimum:
			return False
		if self.maximum is not None and value > self.maximum:
			return False
		return True

	def intersects(self, other: PremiseConstraint) -> bool:
		if isinstance(other, IntegerRange):
			lower = _max_bound(self.minimum, other.minimum)
			upper = _min_bound(self.maximum, other.maximum)
			return lower is None or upper is None or lower <= upper
		if isinstance(other, ValueSet):
			return any(self.allows(value) for value in other.values)
		return False

	def supports(self, value_type: PremiseValueType) -> bool:
		return isinstance(value_type, IntegerType)

	def validate_for(self, value_type: PremiseValueType, path: str) -> list[str]:
		if not self.supports(value_type):
			return [f"{path}: an integer_range is not valid for {type(value_type).__name__}"]
		return []

	def signature(self) -> _ValueSignature:
		return ("integer_range", self.minimum, self.maximum)

	def to_document(self, value_type: PremiseValueType) -> dict[str, Any]:
		document: dict[str, Any] = {"kind": "integer_range"}
		if self.minimum is not None:
			document["minimum"] = self.minimum
		if self.maximum is not None:
			document["maximum"] = self.maximum
		return document


@dataclass(frozen=True)
class ValueSet(PremiseConstraint):
	"""A finite non-empty set of admissible values."""

	values: tuple[Any, ...]

	def __post_init__(self) -> None:
		if not isinstance(self.values, tuple):
			object.__setattr__(self, "values", tuple(self.values))
		if not self.values:
			raise ValueError("ValueSet must contain at least one value")
		for value in self.values:
			_value_signature(value)

	def allows(self, value: Any) -> bool:
		return any(_same_value(value, candidate) for candidate in self.values)

	def intersects(self, other: PremiseConstraint) -> bool:
		if isinstance(other, ValueSet):
			return any(other.allows(value) for value in self.values)
		if isinstance(other, IntegerRange):
			return any(other.allows(value) for value in self.values)
		return False

	def supports(self, value_type: PremiseValueType) -> bool:
		return isinstance(value_type, (IntegerType, BooleanType, TextType, EnumType))

	def validate_for(self, value_type: PremiseValueType, path: str) -> list[str]:
		if not self.supports(value_type):
			return [f"{path}: a value_set is not valid for {type(value_type).__name__}"]
		errors: list[str] = []
		for index, value in enumerate(self.values):
			errors.extend(value_type.validate(value, f"{path}.values[{index}]"))
		return errors

	def signature(self) -> _ValueSignature:
		return ("value_set", tuple(_value_signature(value) for value in self.values))

	def to_document(self, value_type: PremiseValueType) -> dict[str, Any]:
		return {
			"kind": "value_set",
			"values": [value_type.to_json_value(value) for value in self.values],
		}


def _same_value(left: Any, right: Any) -> bool:
	"""Compare values without conflating booleans and integers."""
	return type(left) is type(right) and left == right


def _annotation_matches(annotation: Any, value_type: PremiseValueType) -> bool:
	"""Return whether a premise-view field annotation matches a value type."""
	if isinstance(value_type, IntegerType):
		return annotation is int
	if isinstance(value_type, BooleanType):
		return annotation is bool
	if isinstance(value_type, TextType):
		return annotation is str
	if isinstance(value_type, EnumType):
		return annotation is value_type.enum_type
	if isinstance(value_type, ListType):
		if get_origin(annotation) is not tuple:
			return False
		arguments = get_args(annotation)
		return (
			len(arguments) == 2
			and arguments[1] is Ellipsis
			and _annotation_matches(arguments[0], value_type.item_type)
		)
	if isinstance(value_type, MappingType):
		if get_origin(annotation) is not MappingOrigin:
			return False
		arguments = get_args(annotation)
		return (
			len(arguments) == 2
			and arguments[0] is value_type.key_type.enum_type
			and _annotation_matches(arguments[1], value_type.value_type)
		)
	return False


def _max_bound(first: Optional[int], second: Optional[int]) -> Optional[int]:
	if first is None:
		return second
	if second is None:
		return first
	return max(first, second)


def _min_bound(first: Optional[int], second: Optional[int]) -> Optional[int]:
	if first is None:
		return second
	if second is None:
		return first
	return min(first, second)


@dataclass(frozen=True)
class PremiseDefinition:
	"""The stable, public contract for one premise leaf."""

	key: str
	title: str
	description: str
	semantics: str
	semantics_id: str
	owner: str
	value_type: PremiseValueType
	domain_note: str
	domain_constraint: Optional[PremiseConstraint] = None
	version: str = "1"
	_compatibility_cache: tuple[Any, ...] = field(init=False, repr=False, compare=False)
	_machine_cache: tuple[Any, ...] = field(init=False, repr=False, compare=False)

	def __post_init__(self) -> None:
		for name in (
			"key",
			"title",
			"description",
			"semantics",
			"semantics_id",
			"owner",
			"domain_note",
			"version",
		):
			value = getattr(self, name)
			if not isinstance(value, str) or not value.strip():
				raise TypeError(f"{name} must be a non-empty string")
		if not PREMISE_KEY_PATTERN.match(self.key):
			raise ValueError(f"Invalid premise key {self.key!r}")
		if not isinstance(self.value_type, PremiseValueType):
			raise TypeError("value_type must be a PremiseValueType")
		if self.domain_constraint is not None:
			errors = self.domain_constraint.validate_for(self.value_type, "domain_constraint")
			if errors:
				raise ValueError("; ".join(errors))
		domain = None if self.domain_constraint is None else self.domain_constraint.signature()
		value_signature = self.value_type.signature()
		object.__setattr__(
			self,
			"_compatibility_cache",
			(self.key, self.version, value_signature, domain, self.owner),
		)
		object.__setattr__(
			self,
			"_machine_cache",
			(self.key, self.version, value_signature, domain, self.owner, self.semantics_id),
		)

	def compatibility_signature(self) -> tuple[Any, ...]:
		"""Return the machine-checkable compatibility fields for composition."""
		return self._compatibility_cache

	def semantic_signature(self) -> str:
		"""Return the stable declared meaning used for semantic agreement."""
		return self.semantics_id

	def is_compatible_with(self, other: "PremiseDefinition") -> bool:
		"""Return whether another definition can stand in for this one."""
		if not isinstance(other, PremiseDefinition):
			return False
		return (
			self.compatibility_signature() == other.compatibility_signature()
			and self.semantic_signature() == other.semantic_signature()
		)

	def compatibility_differences(self, other: "PremiseDefinition") -> tuple[str, ...]:
		"""Return the fields that make another definition incompatible."""
		if not isinstance(other, PremiseDefinition):
			return ("definition",)
		fields: list[str] = []
		names = ("key", "version", "value_type", "domain_constraint", "owner")
		for name, left_value, right_value in zip(
			names, self.compatibility_signature(), other.compatibility_signature()
		):
			if left_value != right_value:
				fields.append(name)
		if self.semantic_signature() != other.semantic_signature():
			fields.append("semantics_id")
		return tuple(fields)

	def validate_value(self, value: Any, path: str) -> list[str]:
		"""Return every validation error for an exact value."""
		errors = self.value_type.validate(value, path)
		if not errors and self.domain_constraint is not None:
			if not self.domain_constraint.allows(value):
				errors.append(f"{path}: value is outside the premise's admissible domain")
		return errors

	def validate_constraint(self, constraint: PremiseConstraint, path: str) -> list[str]:
		"""Return every validation error for a constrained assessment."""
		errors = constraint.validate_for(self.value_type, path)
		if errors:
			return errors
		if self.domain_constraint is not None:
			if isinstance(constraint, ValueSet):
				for value in constraint.values:
					if not self.domain_constraint.allows(value):
						errors.append(f"{path}: value {value!r} is outside the premise's domain")
				if errors:
					return errors
			if not constraint.intersects(self.domain_constraint):
				errors.append(
					f"{path}: constraint has no admissible value within the premise's domain"
				)
		return errors

	def to_dict(self) -> dict[str, Any]:
		"""Return the full human- and machine-readable definition."""
		return {
			"key": self.key,
			"title": self.title,
			"description": self.description,
			"semantics": self.semantics,
			"semantics_id": self.semantics_id,
			"owner": self.owner,
			"type": _value_type_name(self.value_type),
			"domain_constraint": _domain_constraint_document(self),
			"domain_note": self.domain_note,
			"version": self.version,
		}

	def _machine_signature(self) -> tuple[Any, ...]:
		"""Return the immutable machine signature used by ``machine_dict``."""
		return self._machine_cache

	def machine_dict(self) -> dict[str, Any]:
		"""Return only the JSON-ready fields that define compatibility."""
		key, version, value_type, domain, owner, semantics_id = self._machine_signature()
		return {
			"key": key,
			"version": version,
			"value_type": _json_signature(value_type),
			"domain_constraint": None if domain is None else _json_signature(domain),
			"owner": owner,
			"semantics_id": semantics_id,
		}


def _json_signature(signature: tuple[Any, ...]) -> list[Any]:
	"""Convert a nested tuple signature to JSON-ready lists."""
	return [_json_signature(value) if isinstance(value, tuple) else value for value in signature]


def _domain_constraint_document(definition: PremiseDefinition) -> Optional[list[Any]]:
	"""Return the JSON-ready domain restriction, or None for the full type."""
	if definition.domain_constraint is None:
		return None
	return _json_signature(definition.domain_constraint.signature())


def _value_type_name(value_type: PremiseValueType) -> str:
	names = {
		IntegerType: "integer",
		BooleanType: "boolean",
		TextType: "text",
		EnumType: "enum",
		ListType: "list",
		MappingType: "mapping",
	}
	for value_type_class, name in names.items():
		if isinstance(value_type, value_type_class):
			return name
	raise TypeError(f"Unsupported value type: {type(value_type).__name__}")


@dataclass(frozen=True)
class PremiseBinding:
	"""One engine's field bound to a premise definition."""

	definition: PremiseDefinition
	field_name: str
	interpretation: str

	def __post_init__(self) -> None:
		if not isinstance(self.definition, PremiseDefinition):
			raise TypeError("definition must be a PremiseDefinition")
		if not isinstance(self.field_name, str) or not self.field_name.strip():
			raise TypeError("field_name must be a non-empty string")
		if not isinstance(self.interpretation, str) or not self.interpretation.strip():
			raise TypeError("interpretation must be a non-empty string")


@dataclass(frozen=True)
class EngineContract:
	"""An engine's identity and the premises it may read."""

	engine_id: str
	display_name: str
	version: str
	bindings: tuple[PremiseBinding, ...]
	verdict_type: Type[PhilosophicalMoralValue]
	premise_type: Optional[type] = None
	evaluand: str = "action"
	question: str = ""
	interpretation_id: str = ""
	maturity: str = "preview"
	public_sources: tuple[str, ...] = ()
	_projection_steps: tuple[tuple[tuple[str, ...], PremiseDefinition], ...] = field(
		init=False, repr=False, compare=False
	)
	_uses_builtin_definitions: bool = field(init=False, repr=False, compare=False)

	def __post_init__(self) -> None:
		if not isinstance(self.engine_id, str) or not self.engine_id.strip():
			raise TypeError("engine_id must be a non-empty string")
		if not PREMISE_KEY_PATTERN.match(self.engine_id):
			raise ValueError(f"Invalid engine_id {self.engine_id!r}")
		if not isinstance(self.display_name, str) or not self.display_name.strip():
			raise TypeError("display_name must be a non-empty string")
		if not isinstance(self.version, str) or not self.version.strip():
			raise TypeError("version must be a non-empty string")
		for name in ("evaluand", "question", "interpretation_id", "maturity"):
			value = getattr(self, name)
			if not isinstance(value, str):
				raise TypeError(f"{name} must be a string")
		if not isinstance(self.public_sources, tuple) or not all(
			isinstance(source, str) and source for source in self.public_sources
		):
			raise TypeError("public_sources must be a tuple of non-empty strings")
		if not isinstance(self.bindings, tuple) or not self.bindings:
			raise TypeError("bindings must be a non-empty tuple")
		field_names: set[str] = set()
		premise_keys: set[str] = set()
		for binding in self.bindings:
			if not isinstance(binding, PremiseBinding):
				raise TypeError("bindings must contain PremiseBinding values")
			if binding.field_name in field_names:
				raise ValueError(f"Duplicate binding field {binding.field_name!r}")
			if binding.definition.key in premise_keys:
				raise ValueError(f"Duplicate binding premise {binding.definition.key!r}")
			field_names.add(binding.field_name)
			premise_keys.add(binding.definition.key)
		if not isinstance(self.verdict_type, type) or not issubclass(
			self.verdict_type, PhilosophicalMoralValue
		):
			raise TypeError("verdict_type must be a PhilosophicalMoralValue subclass")
		if self.premise_type is not None:
			self._validate_premise_type(self.bindings)
		object.__setattr__(
			self,
			"_projection_steps",
			tuple(
				(tuple(binding.definition.key.split(".")), binding.definition)
				for binding in self.bindings
			),
		)
		object.__setattr__(
			self,
			"_uses_builtin_definitions",
			all(
				PREMISE_DEFINITIONS.get(binding.definition.key) is binding.definition
				for binding in self.bindings
			),
		)

	def _validate_premise_type(self, bindings: tuple[PremiseBinding, ...]) -> None:
		"""Check the view's fields, constructor shape, order, and annotations."""
		premise_type = self.premise_type
		if not isinstance(premise_type, type):
			raise TypeError("premise_type must be a dataclass type")
		if not is_dataclass(premise_type):
			raise TypeError("premise_type must be a dataclass")
		params = getattr(premise_type, "__dataclass_params__", None)
		if params is None or not params.frozen:
			raise ValueError("premise_type must be a frozen dataclass")
		view_field_objects = fields(premise_type)
		if any(view_field.kw_only for view_field in view_field_objects):
			raise ValueError(
				"premise_type must use positional fields; keyword-only fields are not supported"
			)
		if any(not view_field.init for view_field in view_field_objects):
			raise ValueError("premise_type fields must all be constructor arguments")
		view_fields = tuple(view_field.name for view_field in view_field_objects)
		binding_order = tuple(binding.field_name for binding in bindings)
		if set(view_fields) != set(binding_order):
			missing = sorted(set(binding_order) - set(view_fields))
			extra = sorted(set(view_fields) - set(binding_order))
			raise ValueError(
				f"premise_type fields for engine {self.engine_id!r} must match the "
				f"bindings; missing: {missing}; extra: {extra}"
			)
		if view_fields != binding_order:
			raise ValueError(
				f"premise_type fields for engine {self.engine_id!r} must follow the binding order"
			)
		try:
			annotations = get_type_hints(premise_type)
		except (NameError, TypeError) as error:
			raise ValueError(
				f"premise_type annotations for engine {self.engine_id!r} must be "
				f"resolvable: {error}"
			) from None
		for binding in bindings:
			annotation = annotations.get(binding.field_name)
			if annotation is None or not _annotation_matches(
				annotation, binding.definition.value_type
			):
				raise ValueError(
					f"premise_type field {binding.field_name!r} for engine "
					f"{self.engine_id!r} must be annotated as the value type of "
					f"{binding.definition.key!r}"
				)

	def premise_from_context(self, context: MoralContext) -> Any:
		"""Build this engine's typed premise view from a complete context.

		Only the bound leaves are read. Each value is validated against its
		definition and frozen before the view is constructed, so the view does
		not share mutable collections with the context.
		"""
		if not isinstance(context, MoralContext):
			raise TypeError("context must be a MoralContext")
		premise_type = self.premise_type
		if premise_type is None:
			raise TypeError(
				f"Engine contract {self.engine_id!r} does not declare a premise view; "
				"call evaluate_case() with an explicit view instead."
			)
		values: list[Any] = []
		for segments, definition in self._projection_steps:
			key = definition.key
			current: Any = context
			try:
				for segment in segments:
					current = getattr(current, segment)
			except AttributeError:
				raise ValueError(
					f"Premise {key!r} is not a field of MoralContext; call evaluate_case() "
					"with the typed premise view instead."
				) from None
			try:
				frozen = definition.value_type.freeze(current)
			except TypeError as error:
				raise ValueError(f"{key}: {error}") from None
			if definition.domain_constraint is not None:
				if not definition.domain_constraint.allows(frozen):
					raise ValueError(f"{key}: value is outside the premise's admissible domain")
			values.append(frozen)
		return premise_type(*values)

	@property
	def uses_builtin_definitions(self) -> bool:
		"""Return whether every binding uses the canonical definition object."""
		return self._uses_builtin_definitions

	@property
	def may_read(self) -> tuple[PremiseDefinition, ...]:
		"""Return every premise the engine may read."""
		return tuple(binding.definition for binding in self.bindings)

	@property
	def required_for_complete(self) -> tuple[PremiseDefinition, ...]:
		"""Return the premises required for a conventional complete evaluation.

		In 0.6 every binding is required. A later milestone may add conditional
		bindings; the manifest publishes both lists separately.
		"""
		return self.may_read

	def to_dict(self) -> dict[str, Any]:
		"""Return the machine-readable engine manifest."""
		return {
			"engine_id": self.engine_id,
			"display_name": self.display_name,
			"version": self.version,
			"evaluand": self.evaluand,
			"question": self.question,
			"interpretation_id": self.interpretation_id,
			"maturity": self.maturity,
			"public_sources": list(self.public_sources),
			"verdict_type": self.verdict_type.__name__,
			"may_read": [definition.key for definition in self.may_read],
			"required_for_complete": [definition.key for definition in self.required_for_complete],
			"bindings": [
				{
					"premise": binding.definition.key,
					"field_name": binding.field_name,
					"interpretation": binding.interpretation,
				}
				for binding in self.bindings
			],
		}


class PremiseContractConflict(ValueError):
	"""Two contracts disagree about one premise's identity or meaning."""

	def __init__(
		self,
		premise_key: str,
		engine_ids: tuple[str, ...],
		fields: tuple[str, ...],
	) -> None:
		self.premise_key = premise_key
		self.engine_ids = engine_ids
		self.fields = fields
		field_text = ", ".join(fields)
		engines = ", ".join(engine_ids)
		super().__init__(
			f"Premise {premise_key!r} conflicts across engines {engines}; "
			f"differing fields: {field_text}"
		)


@dataclass(frozen=True)
class ProfilePremise:
	"""One deduplicated premise in a composed profile."""

	definition: PremiseDefinition
	required_by: tuple[str, ...]
	interpretations: Mapping[str, str]

	def __post_init__(self) -> None:
		if not isinstance(self.definition, PremiseDefinition):
			raise TypeError("definition must be a PremiseDefinition")
		if not isinstance(self.required_by, tuple) or not self.required_by:
			raise TypeError("required_by must be a non-empty tuple")
		if any(not isinstance(engine_id, str) or not engine_id for engine_id in self.required_by):
			raise TypeError("required_by must contain non-empty engine IDs")
		if len(set(self.required_by)) != len(self.required_by):
			raise ValueError("required_by must not repeat an engine ID")
		if not isinstance(self.interpretations, Mapping):
			raise TypeError("interpretations must be a mapping")
		copied = dict(self.interpretations)
		if set(copied) != set(self.required_by):
			raise ValueError("interpretations must cover exactly the engines in required_by")
		if any(not isinstance(value, str) or not value for value in copied.values()):
			raise TypeError("interpretations must contain non-empty strings")
		object.__setattr__(self, "interpretations", MappingProxyType(copied))


@dataclass(frozen=True)
class ProfileContract:
	"""The composed, discovered view of a selected engine profile."""

	engine_ids: tuple[str, ...]
	engines: tuple[EngineContract, ...]
	premises: tuple[ProfilePremise, ...]

	def __post_init__(self) -> None:
		if not isinstance(self.engine_ids, tuple) or not self.engine_ids:
			raise TypeError("engine_ids must be a non-empty tuple")
		if not isinstance(self.engines, tuple) or not self.engines:
			raise TypeError("engines must be a non-empty tuple")
		if not isinstance(self.premises, tuple) or not self.premises:
			raise TypeError("premises must be a non-empty tuple")
		if len(self.engine_ids) != len(self.engines):
			raise ValueError("engine_ids and engines must have the same length")
		if tuple(engine.engine_id for engine in self.engines) != self.engine_ids:
			raise ValueError("engine_ids must match the engine order")
		if len({engine.engine_id for engine in self.engines}) != len(self.engines):
			raise ValueError("engine IDs must be unique")
		if len({engine.display_name for engine in self.engines}) != len(self.engines):
			raise ValueError("engine display names must be unique")
		keys = [premise.definition.key for premise in self.premises]
		if len(set(keys)) != len(keys):
			raise ValueError("premises must not repeat a definition key")
		known_engines = set(self.engine_ids)
		for premise in self.premises:
			if not set(premise.required_by) <= known_engines:
				raise ValueError(
					f"Premise {premise.definition.key!r} is required by an engine "
					"outside the profile"
				)
		composed_engine_ids, composed_premises = _compose_premises(self.engines)
		if composed_engine_ids != self.engine_ids:
			raise ValueError("engine_ids do not match the supplied engine order")
		if not _premises_agree(self.premises, composed_premises):
			raise ValueError(
				"Profile premises do not match the engines' bindings, required_by "
				"sets, interpretations, or declared definitions"
			)

	@classmethod
	def _from_composed(
		cls,
		engine_ids: tuple[str, ...],
		engines: tuple[EngineContract, ...],
		premises: tuple[ProfilePremise, ...],
	) -> "ProfileContract":
		"""Build a profile already checked by ``_compose_premises``."""
		profile = object.__new__(cls)
		object.__setattr__(profile, "engine_ids", engine_ids)
		object.__setattr__(profile, "engines", engines)
		object.__setattr__(profile, "premises", premises)
		return profile

	def to_dict(self) -> dict[str, Any]:
		"""Return the versioned profile manifest."""
		return {
			"contract_version": PREMISE_CONTRACT_VERSION,
			"engine_ids": list(self.engine_ids),
			"engines": [engine.to_dict() for engine in self.engines],
			"premises": [
				{
					"key": premise.definition.key,
					"title": premise.definition.title,
					"description": premise.definition.description,
					"semantics": premise.definition.semantics,
					"semantics_id": premise.definition.semantics_id,
					"owner": premise.definition.owner,
					"type": _value_type_name(premise.definition.value_type),
					"domain_constraint": _domain_constraint_document(premise.definition),
					"domain_note": premise.definition.domain_note,
					"version": premise.definition.version,
					"required_by": list(premise.required_by),
					"interpretations": dict(premise.interpretations),
				}
				for premise in self.premises
			],
		}


def _compose_premises(
	contracts: Sequence[EngineContract],
) -> tuple[tuple[str, ...], tuple[ProfilePremise, ...]]:
	"""Compose engine bindings into engine IDs and deduplicated premises."""
	if not contracts:
		raise ValueError("A profile needs at least one engine contract.")
	engine_ids: list[str] = []
	display_names: set[str] = set()
	order_by_key: list[str] = []
	definitions: dict[str, PremiseDefinition] = {}
	required_by: dict[str, list[str]] = {}
	interpretations: dict[str, dict[str, str]] = {}

	for contract in contracts:
		if not isinstance(contract, EngineContract):
			raise TypeError("contracts must contain EngineContract values")
		if contract.engine_id in engine_ids:
			raise ValueError(f"Engine {contract.engine_id!r} appears more than once")
		if contract.display_name in display_names:
			raise ValueError(
				f"Engine display name {contract.display_name!r} appears more than once"
			)
		engine_ids.append(contract.engine_id)
		display_names.add(contract.display_name)
		for binding in contract.bindings:
			key = binding.definition.key
			if key not in definitions:
				order_by_key.append(key)
				definitions[key] = binding.definition
				required_by[key] = [contract.engine_id]
				interpretations[key] = {contract.engine_id: binding.interpretation}
				continue
			existing = definitions[key]
			participants = tuple(dict.fromkeys([*required_by[key], contract.engine_id]))
			if existing.compatibility_signature() != binding.definition.compatibility_signature():
				fields = _differing_signature_fields(existing, binding.definition)
				raise PremiseContractConflict(key, participants, fields)
			if existing.semantic_signature() != binding.definition.semantic_signature():
				raise PremiseContractConflict(
					key,
					participants,
					("semantics_id",),
				)
			if contract.engine_id not in required_by[key]:
				required_by[key].append(contract.engine_id)
			interpretations[key][contract.engine_id] = binding.interpretation

	premises = tuple(
		ProfilePremise(
			definition=definitions[key],
			required_by=tuple(required_by[key]),
			interpretations=MappingProxyType(dict(interpretations[key])),
		)
		for key in order_by_key
	)
	return tuple(engine_ids), premises


def compose_engine_contracts(contracts: Sequence[EngineContract]) -> ProfileContract:
	"""Compose engine contracts into one validated profile manifest.

	The input order is the caller's profile order; callers should pass canonical
	registry order. Definitions are deduplicated by key. Two contracts for the
	same key must agree on every machine-checkable compatibility field and on
	the declared ``semantics_id``; otherwise composition raises
	:class:`PremiseContractConflict`.
	"""
	engine_ids, premises = _compose_premises(contracts)
	return ProfileContract._from_composed(engine_ids, tuple(contracts), premises)


def _premises_agree(left: tuple[ProfilePremise, ...], right: tuple[ProfilePremise, ...]) -> bool:
	"""Return whether supplied premises match a freshly composed profile."""
	if len(left) != len(right):
		return False
	for supplied, composed in zip(left, right):
		if supplied.definition.key != composed.definition.key:
			return False
		if (
			supplied.definition.compatibility_signature()
			!= composed.definition.compatibility_signature()
		):
			return False
		if supplied.definition.semantic_signature() != composed.definition.semantic_signature():
			return False
		if supplied.required_by != composed.required_by:
			return False
		if dict(supplied.interpretations) != dict(composed.interpretations):
			return False
	return True


def _differing_signature_fields(
	left: PremiseDefinition, right: PremiseDefinition
) -> tuple[str, ...]:
	fields: list[str] = []
	left_signature = left.compatibility_signature()
	right_signature = right.compatibility_signature()
	names = ("key", "version", "value_type", "domain_constraint", "owner")
	for name, left_value, right_value in zip(names, left_signature, right_signature):
		if left_value != right_value:
			fields.append(name)
	return tuple(fields)


def definition_mapping(
	definitions: Optional[Sequence[PremiseDefinition] | Mapping[str, PremiseDefinition]],
) -> Mapping[str, PremiseDefinition]:
	"""Return a validated key-to-definition mapping.

	``None`` returns the immutable built-in mapping. A custom sequence or
	mapping is copied into a new immutable mapping; the built-in collection is
	never mutated.
	"""
	if definitions is None:
		return PREMISE_DEFINITIONS
	if isinstance(definitions, Mapping):
		mapping = dict(definitions)
	else:
		mapping = {}
		for definition in definitions:
			if not isinstance(definition, PremiseDefinition):
				raise TypeError("definitions must contain PremiseDefinition values")
			if definition.key in mapping:
				raise ValueError(f"Duplicate premise definition {definition.key!r}")
			mapping[definition.key] = definition
	for key, definition in mapping.items():
		if not isinstance(definition, PremiseDefinition):
			raise TypeError("definitions must contain PremiseDefinition values")
		if key != definition.key:
			raise ValueError(f"Definition mapping key {key!r} does not match {definition.key!r}")
	return MappingProxyType(mapping)


def premise_definition(
	key: str,
	definitions: Optional[Sequence[PremiseDefinition] | Mapping[str, PremiseDefinition]] = None,
) -> PremiseDefinition:
	"""Return one definition by stable key, or raise ``KeyError``."""
	return definition_mapping(definitions)[key]


# ---------------------------------------------------------------------------
# The 18 current premise definitions
# ---------------------------------------------------------------------------


PREMISE_ACTION_DESCRIPTION = PremiseDefinition(
	key="action_description",
	title="Action description",
	description="What the person did, in one or two plain sentences.",
	semantics=(
		"Free text supplied by the case author. The canonical 0.8 engines do not "
		"read it: the corrected Ethics of Care rule deliberately rejects keyword "
		"matching. The key remains for the legacy complete-context contracts and "
		"for historical replay."
	),
	semantics_id="shared.action_description.v1",
	owner="shared",
	value_type=TextType(),
	domain_note="Any text.",
)

PREMISE_SELF_COLLAPSE = PremiseDefinition(
	key="universalized_result.self_collapse",
	title="Universal self-collapse",
	description="Universal adoption would defeat the practice itself.",
	semantics=(
		"A Kantian premise: true when universalizing the action destroys the "
		"practice that makes the action possible."
	),
	semantics_id="kant.self_collapse.v1",
	owner="kantian",
	value_type=BooleanType(),
	domain_note="True or false.",
)

PREMISE_CONTRADICTION_IN_WILL = PremiseDefinition(
	key="universalized_result.contradiction_in_will",
	title="Contradiction in the will",
	description="A rational agent could not will universal adoption.",
	semantics=(
		"A Kantian premise: true when the agent cannot consistently will that "
		"everyone act this way."
	),
	semantics_id="kant.contradiction_in_will.v1",
	owner="kantian",
	value_type=BooleanType(),
	domain_note="True or false.",
)

PREMISE_NET_FLOURISHING = PremiseDefinition(
	key="consequences.net_flourishing",
	title="Net flourishing",
	description="The action's overall effect on human flourishing.",
	semantics=(
		"A signed integer estimate supplied by the case author. The legacy "
		"Aristotelian and Nietzschean contracts read it as an outcome or "
		"life-affirmation proxy. The canonical 0.8 engines use tradition-specific "
		"premises instead, and the corrected Ethics of Care rule does not read a "
		"total at all. It is a proxy, not a measurement."
	),
	semantics_id="shared.net_flourishing.v1",
	owner="shared",
	value_type=IntegerType(),
	domain_note="Any integer; positive helps, negative harms.",
)

PREMISE_LESS_HARMFUL_ALTERNATIVE_AVAILABLE = PremiseDefinition(
	key="shared.less_harmful_alternative_available",
	title="Less harmful alternative available",
	description=(
		"Whether the same intended end could have been achieved with less harm to "
		"the parties the rule protects."
	),
	semantics=(
		"A boolean supplied by the assessor. Natural Law reads it in the double-effect "
		"minimization condition; Jain reads it in the carefulness condition. The "
		"operational fact is the same: another feasible means to the same end would "
		"have caused less harm. The traditions assign different moral significance to "
		"that fact, and the named end and harmed parties are supplied by their other "
		"premises. This is not a verdict and not a comparison of total outcomes."
	),
	semantics_id="shared.less_harmful_alternative_available.v1",
	owner="shared",
	value_type=BooleanType(),
	domain_note="True or false; the assessor identifies the end and the alternative.",
)


PREMISE_NET_UTILITY = PremiseDefinition(
	key="consequences.net_utility",
	title="Net utility",
	description="Overall well-being before time discounting.",
	semantics=(
		"A signed integer estimate supplied by the case author. Utilitarian, "
		"Aristotelian, and Rossian engines read it with different uses."
	),
	semantics_id="shared.net_utility.v1",
	owner="shared",
	value_type=IntegerType(),
	domain_note="Any integer; positive is a benefit, negative a loss.",
)

PREMISE_POWER_EXPRESSION = PremiseDefinition(
	key="consequences.power_expression",
	title="Power expression",
	description="The Nietzschean estimate of agency and life-affirmation.",
	semantics=(
		"A signed integer proxy for active, creative power. It is not a measure "
		"of moral worth outside the implemented Nietzschean rule."
	),
	semantics_id="nietzschean.power_expression.v1",
	owner="nietzschean",
	value_type=IntegerType(),
	domain_note="Any integer.",
)

PREMISE_TIME_HORIZON = PremiseDefinition(
	key="consequences.time_horizon",
	title="Time horizon",
	description="Whether the consequences are felt in the short, medium, or long term.",
	semantics=(
		"The horizon used by effective utility, the Aristotelian short-sightedness "
		"check, and the Rossian duty-weight modifier."
	),
	semantics_id="shared.time_horizon.v1",
	owner="shared",
	value_type=EnumType(TimeHorizon),
	domain_note="SHORT, MEDIUM, or LONG.",
)

PREMISE_INDIVIDUAL_IMPACT = PremiseDefinition(
	key="consequences.individual_impact",
	title="Individual impact",
	description="How much each person or group is helped or harmed.",
	semantics=(
		"A mapping from an impact subject to a signed integer. The Care engine "
		"uses it to look for positive impact on vulnerable parties."
	),
	semantics_id="care.individual_impact.v1",
	owner="ethics_of_care",
	value_type=MappingType(EnumType(ImpactSubject), IntegerType()),
	domain_note="Keys are ImpactSubject names; values are any integers.",
)

PREMISE_STABLE = PremiseDefinition(
	key="cooperative_outcome.stable",
	title="Stable cooperation",
	description="Whether cooperation remained stable.",
	semantics=("Aristotelian and Nietzschean engines use this as a social-stability proxy."),
	semantics_id="shared.stable_cooperation.v1",
	owner="shared",
	value_type=BooleanType(),
	domain_note="True or false.",
)

PREMISE_SOCIETAL_TRUST_CHANGE = PremiseDefinition(
	key="cooperative_outcome.societal_trust_change",
	title="Societal trust change",
	description="How much the action changes trust in society; positive strengthens it.",
	semantics=(
		"A signed integer supplied by the case author. It is a proxy, not a "
		"measurement of justice or of a contract. Contractualist, Rawlsian, "
		"Rossian, and Nietzschean engines read it with different interpretations."
	),
	semantics_id="shared.societal_trust_change.v1",
	owner="shared",
	value_type=IntegerType(),
	domain_note="Any integer; the current engines use thresholds and signs.",
)

PREMISE_TRUST_BREACH = PremiseDefinition(
	key="trust_impact.breach",
	title="Trust breach",
	description="Whether trust was breached in the interaction.",
	semantics=("Contractualist and Nietzschean engines use this as a breach/resentment proxy."),
	semantics_id="shared.trust_breach.v1",
	owner="shared",
	value_type=BooleanType(),
	domain_note="True or false.",
)

PREMISE_RELATIONSHIPS_AFFECTED = PremiseDefinition(
	key="trust_impact.relationships_affected",
	title="Relationships affected",
	description="Which relationships the action touched.",
	semantics=(
		"An ordered list of relationship types. The corrected Ethics of Care "
		"engine assesses each listed relationship through its cared-for person; "
		"the legacy Rossian contract counts entries. The Care verdict is set-based, "
		"so order and repeats do not change it."
	),
	semantics_id="shared.relationships_affected.v1",
	owner="shared",
	value_type=ListType(EnumType(RelationshipType)),
	domain_note="A list of RelationshipType names; order and repeats are kept.",
)

PREMISE_IMPACT_TYPE = PremiseDefinition(
	key="trust_impact.impact_type",
	title="Relationship impact type",
	description="How the action changes relationships.",
	semantics=(
		"An ordered list of relationship impacts. The corrected Care engine reads "
		"EXPLOITS as an explicit exploitation finding and WEAKENS or BREACHES_TRUST "
		"as evidence of relational harm; a positive label such as NURTURES does not "
		"establish care by itself."
	),
	semantics_id="care.impact_type.v1",
	owner="ethics_of_care",
	value_type=ListType(EnumType(RelationshipImpact)),
	domain_note="A list of RelationshipImpact names; order and repeats are kept.",
)

PREMISE_AGENT_TYPE = PremiseDefinition(
	key="agent.agent_type",
	title="Agent type",
	description="What relationship the person acting has to the people affected.",
	semantics=(
		"The Rossian engine uses it for special obligations; the virtue-care "
		"consistency check uses it to identify close relations."
	),
	semantics_id="rossian.agent_type.v1",
	owner="rossian",
	value_type=EnumType(AgentType),
	domain_note="An AgentType member name.",
)

PREMISE_VIRTUES = PremiseDefinition(
	key="agent.virtues",
	title="Virtues",
	description="A character strength the agent expresses.",
	semantics=(
		"An ordered list of virtues read by the Aristotelian and Nietzschean "
		"engines with different interpretations."
	),
	semantics_id="shared.virtues.v1",
	owner="shared",
	value_type=ListType(EnumType(Virtue)),
	domain_note="A list of Virtue names; order and repeats are kept.",
)

PREMISE_VICES = PremiseDefinition(
	key="agent.vices",
	title="Vices",
	description="A character weakness the agent expresses.",
	semantics=(
		"An ordered list of vices read by the Aristotelian and Nietzschean "
		"engines with different interpretations."
	),
	semantics_id="shared.vices.v1",
	owner="shared",
	value_type=ListType(EnumType(Vice)),
	domain_note="A list of Vice names; order and repeats are kept.",
)

PREMISE_DUTIES_UPHELD = PremiseDefinition(
	key="duty_assessment.duties_upheld",
	title="Duties upheld",
	description="Rossian prima facie duties the action honors.",
	semantics=(
		"An ordered list of DutyType members the action honors. The corrected "
		"Rossian engine pairs each basic duty with a separate degree premise; the "
		"legacy contract summed contextual weights. Order and repeats are kept but "
		"do not change the corrected verdict."
	),
	semantics_id="rossian.duties_upheld.v1",
	owner="rossian",
	value_type=ListType(EnumType(DutyType)),
	domain_note="A list of DutyType names; order and repeats are kept.",
)

PREMISE_DUTIES_VIOLATED = PremiseDefinition(
	key="duty_assessment.duties_violated",
	title="Duties violated",
	description="Rossian prima facie duties the action breaks.",
	semantics=(
		"An ordered list of DutyType members the action breaks. The corrected "
		"Rossian engine pairs each basic duty with a separate degree premise; the "
		"legacy contract summed contextual weights. Order and repeats are kept but "
		"do not change the corrected verdict."
	),
	semantics_id="rossian.duties_violated.v1",
	owner="rossian",
	value_type=ListType(EnumType(DutyType)),
	domain_note="A list of DutyType names; order and repeats are kept.",
)


BUILTIN_PREMISE_DEFINITIONS: tuple[PremiseDefinition, ...] = (
	PREMISE_ACTION_DESCRIPTION,
	PREMISE_SELF_COLLAPSE,
	PREMISE_CONTRADICTION_IN_WILL,
	PREMISE_NET_FLOURISHING,
	PREMISE_NET_UTILITY,
	PREMISE_POWER_EXPRESSION,
	PREMISE_TIME_HORIZON,
	PREMISE_INDIVIDUAL_IMPACT,
	PREMISE_STABLE,
	PREMISE_SOCIETAL_TRUST_CHANGE,
	PREMISE_TRUST_BREACH,
	PREMISE_RELATIONSHIPS_AFFECTED,
	PREMISE_IMPACT_TYPE,
	PREMISE_AGENT_TYPE,
	PREMISE_VIRTUES,
	PREMISE_VICES,
	PREMISE_DUTIES_UPHELD,
	PREMISE_DUTIES_VIOLATED,
)

PREMISE_DEFINITIONS: Mapping[str, PremiseDefinition] = MappingProxyType(
	{definition.key: definition for definition in BUILTIN_PREMISE_DEFINITIONS}
)


# ---------------------------------------------------------------------------
# The eight classic engine contracts (legacy complete-context path)
# ---------------------------------------------------------------------------


def _binding(definition: PremiseDefinition, field_name: str, interpretation: str) -> PremiseBinding:
	return PremiseBinding(definition, field_name, interpretation)


KANTIAN_CONTRACT = EngineContract(
	engine_id="kantian",
	display_name="Kantian",
	version="1",
	verdict_type=KantianMoralValue,
	premise_type=KantianPremises,
	bindings=(
		_binding(
			PREMISE_SELF_COLLAPSE,
			"self_collapse",
			"True when universal adoption would defeat the practice itself.",
		),
		_binding(
			PREMISE_CONTRADICTION_IN_WILL,
			"contradiction_in_will",
			"True when a rational agent could not will universal adoption.",
		),
	),
)

UTILITARIAN_CONTRACT = EngineContract(
	engine_id="utilitarian",
	display_name="Utilitarian",
	version="1",
	verdict_type=UtilitarianMoralValue,
	premise_type=UtilitarianPremises,
	bindings=(
		_binding(
			PREMISE_NET_UTILITY,
			"net_utility",
			"Total well-being before time discounting.",
		),
		_binding(
			PREMISE_TIME_HORIZON,
			"time_horizon",
			"Short, medium, or long horizon used by effective utility.",
		),
		_binding(
			PREMISE_NET_FLOURISHING,
			"net_flourishing",
			"Fallback used when discounted utility is exactly zero.",
		),
	),
)

ARISTOTELIAN_CONTRACT = EngineContract(
	engine_id="aristotelian",
	display_name="Aristotelian",
	version="1",
	verdict_type=AristotelianMoralValue,
	premise_type=AristotelianPremises,
	bindings=(
		_binding(PREMISE_NET_FLOURISHING, "net_flourishing", "Flourishing outcome."),
		_binding(
			PREMISE_NET_UTILITY, "net_utility", "Discounted utility in the short-horizon check."
		),
		_binding(PREMISE_TIME_HORIZON, "time_horizon", "Short-sightedness trigger."),
		_binding(PREMISE_STABLE, "stable", "Social stability proxy for character."),
		_binding(PREMISE_VIRTUES, "virtues", "Character strengths displayed."),
		_binding(PREMISE_VICES, "vices", "Character weaknesses displayed."),
	),
)

CONTRACTUALIST_CONTRACT = EngineContract(
	engine_id="contractualist",
	display_name="Contractualist",
	version="1",
	verdict_type=ContractualistMoralValue,
	premise_type=ContractualistPremises,
	bindings=(
		_binding(PREMISE_TRUST_BREACH, "breach", "Breach implies impermissibility."),
		_binding(
			PREMISE_SOCIETAL_TRUST_CHANGE,
			"societal_trust_change",
			"Negative change is treated as a reasonable-rejection proxy.",
		),
	),
)

ROSSIAN_CONTRACT = EngineContract(
	engine_id="rossian",
	display_name="Rossian",
	version="1",
	verdict_type=RossianMoralValue,
	premise_type=RossianPremises,
	bindings=(
		_binding(PREMISE_DUTIES_UPHELD, "duties_upheld", "Duties the action honors."),
		_binding(PREMISE_DUTIES_VIOLATED, "duties_violated", "Duties the action breaks."),
		_binding(PREMISE_TIME_HORIZON, "time_horizon", "Duty-weight modifier."),
		_binding(PREMISE_AGENT_TYPE, "agent_type", "Special obligations to close relations."),
		_binding(
			PREMISE_NET_UTILITY, "net_utility", "Harm severity in the non-maleficence modifier."
		),
		_binding(
			PREMISE_SOCIETAL_TRUST_CHANGE,
			"societal_trust_change",
			"Injustice amplifier for the justice duty.",
		),
		_binding(
			PREMISE_RELATIONSHIPS_AFFECTED,
			"relationships_affected",
			"Complexity count in the uncertainty threshold.",
		),
	),
)

NIETZSCHEAN_CONTRACT = EngineContract(
	engine_id="nietzschean",
	display_name="Nietzschean",
	version="1",
	verdict_type=NietzscheanMoralValue,
	premise_type=NietzscheanPremises,
	bindings=(
		_binding(PREMISE_POWER_EXPRESSION, "power_expression", "Active power proxy."),
		_binding(PREMISE_NET_FLOURISHING, "net_flourishing", "Life-affirmation proxy."),
		_binding(
			PREMISE_SOCIETAL_TRUST_CHANGE,
			"societal_trust_change",
			"Social-decay proxy.",
		),
		_binding(PREMISE_STABLE, "stable", "Cooperation stability proxy."),
		_binding(PREMISE_TRUST_BREACH, "breach", "Reactive/resentment proxy."),
		_binding(PREMISE_VIRTUES, "virtues", "Strength/weakness proxy."),
		_binding(PREMISE_VICES, "vices", "Strength/weakness proxy."),
	),
)

ETHICS_OF_CARE_CONTRACT = EngineContract(
	engine_id="ethics_of_care",
	display_name="Ethics of Care",
	version="2",
	verdict_type=CareMoralValue,
	premise_type=CarePremises,
	evaluand="action within particular care relationships",
	question=(
		"Does the action respond to the needs of the particular cared-for persons in "
		"each affected relationship?"
	),
	interpretation_id="care.relational-noddings-tranto.v2",
	maturity="defensible-with-limitations",
	public_sources=(
		"Noddings, Caring: A Feminine Approach to Ethics and Moral Education, 2nd ed. (2013)",
		"Tronto, Moral Boundaries: A Political Argument for an Ethic of Care (1993)",
		"Held, The Ethics of Care: Personal, Political, and Global (2006)",
	),
	bindings=(
		_binding(
			PREMISE_IMPACT_TYPE,
			"impact_type",
			"Explicit exploitation and relational-harm labels.",
		),
		_binding(
			PREMISE_RELATIONSHIPS_AFFECTED,
			"relationships_affected",
			"The relationships whose cared-for persons the engine assesses.",
		),
		_binding(
			PREMISE_INDIVIDUAL_IMPACT,
			"individual_impact",
			"Particular positive, negative, or zero impact on each cared-for person.",
		),
	),
)

RAWLSIAN_CONTRACT = EngineContract(
	engine_id="rawlsian",
	display_name="Rawlsian",
	version="1",
	verdict_type=RawlsianMoralValue,
	premise_type=RawlsianPremises,
	bindings=(
		_binding(
			PREMISE_SOCIETAL_TRUST_CHANGE,
			"societal_trust_change",
			"A negative change is treated as unjust; the integer is a justice proxy.",
		),
	),
)


BUILTIN_ENGINE_CONTRACTS: tuple[EngineContract, ...] = (
	KANTIAN_CONTRACT,
	UTILITARIAN_CONTRACT,
	ARISTOTELIAN_CONTRACT,
	CONTRACTUALIST_CONTRACT,
	ROSSIAN_CONTRACT,
	NIETZSCHEAN_CONTRACT,
	ETHICS_OF_CARE_CONTRACT,
	RAWLSIAN_CONTRACT,
)

_ENGINE_CONTRACTS_BY_ID: Mapping[str, EngineContract] = MappingProxyType(
	{contract.engine_id: contract for contract in BUILTIN_ENGINE_CONTRACTS}
)


def builtin_engine_contracts() -> tuple[EngineContract, ...]:
	"""Return the canonical engine contracts in registry order.

	The legacy ``BUILTIN_ENGINE_CONTRACTS`` constant remains for historical
	fixtures and version-1 documents; the live canonical registry is the
	authoritative set and may be larger.
	"""
	from .canonical import CANONICAL_ENGINE_REGISTRY

	return tuple(registration.contract for registration in CANONICAL_ENGINE_REGISTRY)


def builtin_engine_contract(engine_id: str) -> EngineContract:
	"""Return one canonical engine contract by stable ID, or raise ``KeyError``."""
	for contract in builtin_engine_contracts():
		if contract.engine_id == engine_id:
			return contract
	raise KeyError(engine_id)


__all__ = [
	"ARISTOTELIAN_CONTRACT",
	"BUILTIN_ENGINE_CONTRACTS",
	"BUILTIN_PREMISE_DEFINITIONS",
	"BooleanType",
	"CONTRACTUALIST_CONTRACT",
	"ETHICS_OF_CARE_CONTRACT",
	"EngineContract",
	"EnumType",
	"IntegerRange",
	"IntegerType",
	"KANTIAN_CONTRACT",
	"ListType",
	"MappingType",
	"NIETZSCHEAN_CONTRACT",
	"PREMISE_ACTION_DESCRIPTION",
	"PREMISE_AGENT_TYPE",
	"PREMISE_CONTRADICTION_IN_WILL",
	"PREMISE_CONTRACT_VERSION",
	"PREMISE_DEFINITIONS",
	"PREMISE_DUTIES_UPHELD",
	"PREMISE_DUTIES_VIOLATED",
	"PREMISE_IMPACT_TYPE",
	"PREMISE_INDIVIDUAL_IMPACT",
	"PREMISE_NET_FLOURISHING",
	"PREMISE_LESS_HARMFUL_ALTERNATIVE_AVAILABLE",
	"PREMISE_NET_UTILITY",
	"PREMISE_POWER_EXPRESSION",
	"PREMISE_RELATIONSHIPS_AFFECTED",
	"PREMISE_SELF_COLLAPSE",
	"PREMISE_SOCIETAL_TRUST_CHANGE",
	"PREMISE_STABLE",
	"PREMISE_TIME_HORIZON",
	"PREMISE_TRUST_BREACH",
	"PREMISE_VICES",
	"PREMISE_VIRTUES",
	"PremiseBinding",
	"PremiseConstraint",
	"PremiseContractConflict",
	"PremiseDefinition",
	"PremiseValueType",
	"ProfileContract",
	"ProfilePremise",
	"RAWLSIAN_CONTRACT",
	"ROSSIAN_CONTRACT",
	"TextType",
	"UTILITARIAN_CONTRACT",
	"ValueSet",
	"builtin_engine_contract",
	"builtin_engine_contracts",
	"compose_engine_contracts",
	"definition_mapping",
	"premise_definition",
]
