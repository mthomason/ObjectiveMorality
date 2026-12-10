#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The positive, per-engine symbolic-fragment manifest.

Eligibility is a hand-verified declaration about the current engine source, not
an inference from "the executor did not raise". Each entry names the exact
``engine_revision()`` it was audited against, the symbolic and finite leaves, the
finite domains, the audited operations, and the evidence that justifies the
entry. A revision or manifest mismatch is a refusal. Adding an engine or changing
its rule requires a new audit and a manifest update.

**The audited set is empty after the 0.8 philosophical corrections.** The two
former entries audited the 0.7 trust-based Contractualist rule and the legacy
``RawlsianEngine`` trust-sign proxy. Neither is the canonical 0.8 rule. The
canonical ``ContractualistEngine`` reads principle text, standing enums, and two
per-person burden lists, and the canonical ``RawlsianJusticeAsFairnessEngine``
compares two symbolic primary-goods indices. The fragment grammar below admits
only a direct integer-versus-constant order comparison, finite boolean tests, and
returns, so no canonical engine currently matches it. Updating the old revision
digests, or adding the new engine revisions to those entries, would assert a
fragment that was never audited. An empty set makes every symbolic request
return ``UNSUPPORTED_ENGINE`` honestly. The dataclasses and resolver are
retained, and the positive-audit grammar remains tested, so a future rule can
be audited and added deliberately.

This module is deliberately data-only. It imports the standard library and the
engine revision helper, and it does not import philosophy or computation. The
adapter verifies the literal leaf partition against the real contracts. A
computed manifest digest identifies the manifest contents; it is not a signature
and does not independently authenticate or approve modified contents.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from enum import Enum
from types import MappingProxyType
from typing import Dict, Mapping, Optional, Set, Tuple

from .revision import engine_revision

SYMBOLIC_MANIFEST_VERSION = "0.7-m6-1"


def _value_key(value: object) -> Tuple[type, object]:
	"""Preserve the boolean/integer distinction in a literal finite domain."""
	return (type(value), value)


@dataclass(frozen=True)
class SymbolicManifest:
	"""One hand-verified engine fragment and its audit record."""

	engine_id: str
	engine_revision: str
	fragment_id: str
	fragment_version: str
	manifest_version: str
	symbolic_leaves: Tuple[str, ...]
	finite_leaves: Tuple[str, ...]
	finite_domains: Mapping[str, Tuple[object, ...]]
	audited_modules: Tuple[str, ...]
	audited_functions: Tuple[str, ...]
	helper_dependencies: Tuple[str, ...]
	allowed_operations: Tuple[str, ...]
	forbidden_operations: Tuple[str, ...]
	audit_method: str
	evidence: Tuple[str, ...]
	manifest_digest: str = field(init=False)

	def __post_init__(self) -> None:
		for name in ("engine_id", "fragment_id", "fragment_version", "manifest_version"):
			value = getattr(self, name)
			if not isinstance(value, str) or not value.strip():
				raise ValueError(f"{name} must be a non-empty string")
		if len(self.engine_revision) != 64 or any(
			character not in "0123456789abcdef" for character in self.engine_revision
		):
			raise ValueError("engine_revision must be a 64-character lowercase hex digest")
		if not isinstance(self.symbolic_leaves, tuple) or not self.symbolic_leaves:
			raise ValueError("symbolic_leaves must be a non-empty tuple")
		if not isinstance(self.finite_leaves, tuple):
			raise ValueError("finite_leaves must be a tuple")
		symbolic: Set[str] = set()
		for leaf in self.symbolic_leaves:
			if not isinstance(leaf, str) or not leaf:
				raise ValueError("symbolic leaves must be non-empty strings")
			if leaf in symbolic:
				raise ValueError(f"duplicate symbolic leaf {leaf!r}")
			symbolic.add(leaf)
		finite: Set[str] = set()
		for leaf in self.finite_leaves:
			if not isinstance(leaf, str) or not leaf:
				raise ValueError("finite leaves must be non-empty strings")
			if leaf in finite:
				raise ValueError(f"duplicate finite leaf {leaf!r}")
			if leaf in symbolic:
				raise ValueError(f"leaf {leaf!r} is both symbolic and finite")
			finite.add(leaf)
		if not isinstance(self.finite_domains, Mapping):
			raise ValueError("finite_domains must be a mapping")
		domains: Dict[str, Tuple[object, ...]] = {}
		for leaf, values in self.finite_domains.items():
			if leaf not in finite:
				raise ValueError(f"{leaf!r} has a finite domain but is not a finite leaf")
			if not isinstance(values, tuple) or not values:
				raise ValueError(f"{leaf}: a declared finite domain must be a non-empty tuple")
			seen: Set[Tuple[type, object]] = set()
			for value in values:
				key = _value_key(value)
				if key in seen:
					raise ValueError(f"{leaf}: duplicate finite value {value!r}")
				seen.add(key)
			domains[leaf] = values
		if set(domains) != finite:
			raise ValueError("finite_domains must cover exactly the finite leaves")
		object.__setattr__(self, "finite_domains", MappingProxyType(domains))
		for name in (
			"audited_modules",
			"audited_functions",
			"helper_dependencies",
			"allowed_operations",
			"forbidden_operations",
			"evidence",
		):
			values = getattr(self, name)
			if not isinstance(values, tuple):
				raise ValueError(f"{name} must be a tuple")
			if name != "helper_dependencies" and not values:
				raise ValueError(f"{name} must be a non-empty tuple")
			for value in values:
				if not isinstance(value, str) or not value:
					raise ValueError(f"{name} must contain non-empty strings")
		if not isinstance(self.audit_method, str) or not self.audit_method.strip():
			raise ValueError("audit_method must be a non-empty string")
		object.__setattr__(self, "manifest_digest", self._compute_digest())

	def _canonical_fields(self) -> Tuple[object, ...]:
		return (
			self.engine_id,
			self.engine_revision,
			self.fragment_id,
			self.fragment_version,
			self.manifest_version,
			self.symbolic_leaves,
			self.finite_leaves,
			tuple((leaf, self.finite_domains[leaf]) for leaf in sorted(self.finite_domains)),
			self.audited_modules,
			self.audited_functions,
			self.helper_dependencies,
			self.allowed_operations,
			self.forbidden_operations,
			self.audit_method,
			self.evidence,
		)

	def _compute_digest(self) -> str:
		return hashlib.sha256(repr(self._canonical_fields()).encode("utf-8")).hexdigest()


class ManifestStatus(str, Enum):
	"""Whether a manifest may be used for a symbolic proof."""

	ELIGIBLE = "eligible"
	UNSUPPORTED_ENGINE = "unsupported_engine"
	REVISION_MISMATCH = "revision_mismatch"
	MANIFEST_MISMATCH = "manifest_mismatch"


@dataclass(frozen=True)
class ManifestResolution:
	"""The result of checking one engine's manifest against current source."""

	status: ManifestStatus
	engine_id: str
	current_engine_revision: str
	audited_engine_revision: Optional[str]
	manifest: Optional[SymbolicManifest]
	reason: Optional[str]
	remedy: Optional[str]

	def __post_init__(self) -> None:
		if not isinstance(self.status, ManifestStatus):
			raise ValueError("status must be a ManifestStatus")
		if not isinstance(self.engine_id, str) or not self.engine_id:
			raise ValueError("engine_id must be a non-empty string")
		for name in ("current_engine_revision", "audited_engine_revision"):
			value = getattr(self, name)
			if value is not None:
				if (
					not isinstance(value, str)
					or len(value) != 64
					or any(character not in "0123456789abcdef" for character in value)
				):
					raise ValueError(f"{name} must be a 64-character lowercase hex digest or None")
		if self.manifest is not None and not isinstance(self.manifest, SymbolicManifest):
			raise ValueError("manifest must be a SymbolicManifest or None")
		if self.status is ManifestStatus.ELIGIBLE:
			if self.manifest is None:
				raise ValueError("an eligible resolution needs a manifest")
			if self.reason is not None or self.remedy is not None:
				raise ValueError("an eligible resolution carries no refusal")
		else:
			if not isinstance(self.reason, str) or not self.reason.strip():
				raise ValueError("a refusal needs a reason")
			if not isinstance(self.remedy, str) or not self.remedy.strip():
				raise ValueError("a refusal needs a remedy")

	@property
	def eligible(self) -> bool:
		return self.status is ManifestStatus.ELIGIBLE


# No canonical engine currently has an audited symbolic fragment. The entries
# that audited the 0.7 trust-based Contractualist rule and the legacy Rawlsian
# trust-sign proxy were removed with the 0.8 philosophical corrections: the
# canonical rules read different premises and operations, and a revision bump
# would not have audited them. See the module docstring.
SYMBOLIC_MANIFESTS: Tuple[SymbolicManifest, ...] = ()

_MANIFESTS_BY_ID: Mapping[str, SymbolicManifest] = MappingProxyType(
	{manifest.engine_id: manifest for manifest in SYMBOLIC_MANIFESTS}
)


def manifest_for(engine_id: str) -> Optional[SymbolicManifest]:
	"""Return the audited manifest for an engine, or ``None``."""
	if not isinstance(engine_id, str) or not engine_id:
		raise ValueError("engine_id must be a non-empty string")
	return _MANIFESTS_BY_ID.get(engine_id)


def resolve_manifest(
	engine_id: str,
	*,
	current_engine_revision: Optional[str] = None,
) -> ManifestResolution:
	"""Check one engine's manifest against the current engine source revision."""
	if not isinstance(engine_id, str) or not engine_id:
		raise ValueError("engine_id must be a non-empty string")
	current = engine_revision() if current_engine_revision is None else current_engine_revision
	if (
		not isinstance(current, str)
		or len(current) != 64
		or any(character not in "0123456789abcdef" for character in current)
	):
		raise ValueError("current_engine_revision must be a 64-character lowercase hex digest")
	manifest = manifest_for(engine_id)
	if manifest is None:
		return ManifestResolution(
			status=ManifestStatus.UNSUPPORTED_ENGINE,
			engine_id=engine_id,
			current_engine_revision=current,
			audited_engine_revision=None,
			manifest=None,
			reason=f"engine {engine_id!r} has no audited symbolic fragment",
			remedy=(
				"use a finite analysis, or audit the engine's symbolic fragment and add a "
				"manifest entry"
			),
		)
	if manifest.manifest_version != SYMBOLIC_MANIFEST_VERSION:
		return ManifestResolution(
			status=ManifestStatus.MANIFEST_MISMATCH,
			engine_id=engine_id,
			current_engine_revision=current,
			audited_engine_revision=manifest.engine_revision,
			manifest=manifest,
			reason=(
				f"manifest version {manifest.manifest_version!r} is not the supported "
				f"{SYMBOLIC_MANIFEST_VERSION!r}"
			),
			remedy="re-audit the fragment and update the manifest version",
		)
	if manifest.engine_revision != current:
		return ManifestResolution(
			status=ManifestStatus.REVISION_MISMATCH,
			engine_id=engine_id,
			current_engine_revision=current,
			audited_engine_revision=manifest.engine_revision,
			manifest=manifest,
			reason=(
				f"engine source revision {current} does not match the audited revision "
				f"{manifest.engine_revision}"
			),
			remedy="re-audit the fragment against the current source and update the manifest",
		)
	if manifest.manifest_digest != manifest._compute_digest():
		return ManifestResolution(
			status=ManifestStatus.MANIFEST_MISMATCH,
			engine_id=engine_id,
			current_engine_revision=current,
			audited_engine_revision=manifest.engine_revision,
			manifest=manifest,
			reason="the manifest digest does not match its audit fields",
			remedy="re-audit the fragment and update the manifest",
		)
	return ManifestResolution(
		status=ManifestStatus.ELIGIBLE,
		engine_id=engine_id,
		current_engine_revision=current,
		audited_engine_revision=manifest.engine_revision,
		manifest=manifest,
		reason=None,
		remedy=None,
	)


__all__ = [
	"SYMBOLIC_MANIFESTS",
	"SYMBOLIC_MANIFEST_VERSION",
	"ManifestResolution",
	"ManifestStatus",
	"SymbolicManifest",
	"manifest_for",
	"resolve_manifest",
]
