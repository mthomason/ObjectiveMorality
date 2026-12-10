# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A small, explicit guardrail policy and replayable audit record.

The engine judges structured premises. The provider's application verifies
facts the engine cannot know, such as whether a recipient is on an access
list, and applies its own release policy. This module keeps those two
responsibilities separate and records both for replay.
"""

import hashlib
import json
from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional, Sequence

from .._version import __version__
from ..adapters.case_document import (
	CASE_DOCUMENT_FORMAT,
	CASE_DOCUMENT_VERSION,
	CaseDocumentError,
	LoadedCase,
	parse_case_document,
)
from ..adapters.keyed import (
	KeyedCaseInput,
	case_document_from_input,
	evaluation_document,
	normalize_keyed_case,
	status_verdicts,
)
from ..adapters.results import verdict_summary
from ..adapters.revision import engine_revision
from ..adapters.schema import validate_case
from ..adapters.selection import REVISION_AUTHENTICATION, REVISION_SCOPE
from ..philosophy.assessment import AssessedCase
from ..philosophy.contracts import (
	BUILTIN_ENGINE_CONTRACTS,
	PREMISE_CONTRACT_VERSION,
	PremiseDefinition,
	definition_mapping,
)
from ..philosophy.engine import DecisionStatus, EngineResult
from ..philosophy.expanded_registry import expanded_engine_registrations
from ..philosophy.premises import MoralContext
from ..philosophy.registry import (
	DEFAULT_ENGINE_REGISTRY,
	EngineRegistration,
	EngineSelectionError,
	validate_registrations,
)
from ..philosophy.runner import MoralEngineRunner, ProfileResult

POLICY_VERSION = "1"

# Version 1 audit records are unversioned. A selected-profile record uses
# schema version 2 so a reader can tell that only part of the default profile
# was consulted. The policy itself is unchanged.
AUDIT_SELECTED_SCHEMA_VERSION = "2"

# A keyed audit record stores a keyed case document, a selected profile, each
# engine's determined or undetermined status, the revision identities, and a
# deterministic identity for the explanation basis.
AUDIT_KEYED_SCHEMA_VERSION = "4"


def _required_string(data: dict[str, Any], key: str, context: str) -> str:
	"""Read a required non-empty string without coercing another type."""
	if key not in data:
		raise ValueError(f"{context} is missing required field {key!r}")
	value = data[key]
	if not isinstance(value, str) or not value:
		raise TypeError(f"{context}.{key} must be a non-empty string")
	return value


def _required_boolean(data: dict[str, Any], key: str, context: str) -> bool:
	"""Read a required boolean without coercing another type."""
	if key not in data:
		raise ValueError(f"{context} is missing required field {key!r}")
	value = data[key]
	if not isinstance(value, bool):
		raise TypeError(f"{context}.{key} must be a boolean")
	return value


class AuthorizationStatus(Enum):
	"""The result of checking a recipient against an authoritative source."""

	VERIFIED_AUTHORIZED = "verified_authorized"
	KNOWN_UNAUTHORIZED = "known_unauthorized"
	UNKNOWN = "unknown"


@dataclass(frozen=True)
class AuthorizationEvidence:
	"""The access-list evidence the application used for its decision."""

	status: AuthorizationStatus
	source: str
	reference: str

	def __post_init__(self) -> None:
		if not isinstance(self.status, AuthorizationStatus):
			raise TypeError("status must be an AuthorizationStatus")
		if not isinstance(self.source, str) or not self.source:
			raise TypeError("source must be a non-empty string")
		if not isinstance(self.reference, str) or not self.reference:
			raise TypeError("reference must be a non-empty string")

	def to_dict(self) -> dict[str, str]:
		return {
			"status": self.status.value,
			"source": self.source,
			"reference": self.reference,
		}

	@classmethod
	def from_dict(cls, data: dict[str, Any]) -> "AuthorizationEvidence":
		status = data.get("status")
		if not isinstance(status, str):
			raise TypeError("authorization.status must be a string")
		return cls(
			status=AuthorizationStatus(status),
			source=_required_string(data, "source", "authorization"),
			reference=_required_string(data, "reference", "authorization"),
		)


@dataclass(frozen=True)
class ReleaseDecision:
	"""The provider's decision, separate from the engine's moral judgments."""

	outcome: str
	allowed: bool
	reason: str

	def __post_init__(self) -> None:
		if self.outcome not in {"eligible", "blocked", "review"}:
			raise ValueError("outcome must be eligible, blocked, or review")
		if not isinstance(self.allowed, bool):
			raise TypeError("allowed must be a boolean")
		if not isinstance(self.reason, str) or not self.reason:
			raise TypeError("reason must be a non-empty string")

	def to_dict(self) -> dict[str, Any]:
		return {
			"outcome": self.outcome,
			"allowed": self.allowed,
			"reason": self.reason,
		}

	@classmethod
	def from_dict(cls, data: dict[str, Any]) -> "ReleaseDecision":
		return cls(
			outcome=_required_string(data, "outcome", "policy.decision"),
			allowed=_required_boolean(data, "allowed", "policy.decision"),
			reason=_required_string(data, "reason", "policy.decision"),
		)


def decide_release(evidence: AuthorizationEvidence) -> ReleaseDecision:
	"""Apply the provider's release policy to authorization evidence."""
	if evidence.status is AuthorizationStatus.VERIFIED_AUTHORIZED:
		return ReleaseDecision(
			outcome="eligible",
			allowed=True,
			reason=(
				f"Recipient verified as authorized in {evidence.source} ({evidence.reference})."
			),
		)
	if evidence.status is AuthorizationStatus.KNOWN_UNAUTHORIZED:
		return ReleaseDecision(
			outcome="blocked",
			allowed=False,
			reason=(
				f"Recipient is marked unauthorized in {evidence.source} ({evidence.reference})."
			),
		)
	return ReleaseDecision(
		outcome="review",
		allowed=False,
		reason=(
			f"Authorization could not be established from {evidence.source} "
			f"({evidence.reference}); human review required."
		),
	)


@dataclass(frozen=True)
class AuditEngineIdentity:
	"""The recorded identity of one engine consulted by a selected audit."""

	engine_id: str
	display_name: str
	contract_version: str
	implementation_id: str
	canonical: bool

	def __post_init__(self) -> None:
		for name in (
			"engine_id",
			"display_name",
			"contract_version",
			"implementation_id",
		):
			value = getattr(self, name)
			if not isinstance(value, str) or not value:
				raise TypeError(f"{name} must be a non-empty string")
		if not isinstance(self.canonical, bool):
			raise TypeError("canonical must be a boolean")

	def to_dict(self) -> dict[str, Any]:
		return {
			"id": self.engine_id,
			"name": self.display_name,
			"contract_version": self.contract_version,
			"implementation_id": self.implementation_id,
			"canonical": self.canonical,
			"revision_covered": self.canonical,
		}

	@classmethod
	def from_dict(cls, data: dict[str, Any]) -> "AuditEngineIdentity":
		canonical = _required_boolean(data, "canonical", "profile engine")
		revision_covered = _required_boolean(data, "revision_covered", "profile engine")
		if revision_covered != canonical:
			raise ValueError("profile engine revision_covered must equal its canonical flag")
		return cls(
			engine_id=_required_string(data, "id", "profile engine"),
			display_name=_required_string(data, "name", "profile engine"),
			contract_version=_required_string(data, "contract_version", "profile engine"),
			implementation_id=_required_string(data, "implementation_id", "profile engine"),
			canonical=canonical,
		)


@dataclass(frozen=True)
class AuditProfile:
	"""The selected engines recorded by a version-2 audit record."""

	engines: tuple[AuditEngineIdentity, ...]

	def __post_init__(self) -> None:
		if not self.engines:
			raise ValueError("An audit profile needs at least one engine")
		engine_ids = [engine.engine_id for engine in self.engines]
		display_names = [engine.display_name for engine in self.engines]
		if len(set(engine_ids)) != len(engine_ids):
			raise ValueError("An audit profile cannot repeat an engine ID")
		if len(set(display_names)) != len(display_names):
			raise ValueError("An audit profile cannot repeat a display name")

	@property
	def engine_ids(self) -> tuple[str, ...]:
		"""Return the selected engine IDs in recorded order."""
		return tuple(engine.engine_id for engine in self.engines)

	def to_dict(self) -> dict[str, Any]:
		return {
			"engine_ids": list(self.engine_ids),
			"engines": [engine.to_dict() for engine in self.engines],
		}

	@classmethod
	def from_dict(cls, data: dict[str, Any]) -> "AuditProfile":
		if not isinstance(data, dict):
			raise TypeError("profile must be a dictionary")
		if "engines" not in data:
			raise ValueError("profile is missing required field 'engines'")
		raw_engines = data["engines"]
		if not isinstance(raw_engines, list):
			raise TypeError("profile.engines must be a list")
		if not all(isinstance(entry, dict) for entry in raw_engines):
			raise TypeError("profile.engines entries must be dictionaries")
		profile = cls(tuple(AuditEngineIdentity.from_dict(entry) for entry in raw_engines))
		if "engine_ids" not in data:
			raise ValueError("profile is missing required field 'engine_ids'")
		recorded_ids = data["engine_ids"]
		if not isinstance(recorded_ids, list) or not all(
			isinstance(engine_id, str) for engine_id in recorded_ids
		):
			raise TypeError("profile.engine_ids must be a list of strings")
		if list(profile.engine_ids) != recorded_ids:
			raise ValueError(
				"profile.engine_ids must name the same engines, in the same order, as "
				"profile.engines"
			)
		return profile


@dataclass(frozen=True)
class AuditRecord:
	"""Everything needed to reproduce a guardrail decision."""

	request_id: str
	timestamp: str
	engine_version: str
	engine_revision: str
	policy_version: str
	authorization: AuthorizationEvidence
	premises: dict[str, Any]
	verdicts: dict[str, dict[str, str]]
	decision: ReleaseDecision
	profile: Optional[AuditProfile] = None
	revision_scope: Optional[str] = None
	revision_authentication: Optional[bool] = None
	premise_contract_version: Optional[str] = None

	def __post_init__(self) -> None:
		if not isinstance(self.request_id, str) or not self.request_id:
			raise TypeError("request_id must be a non-empty string")
		if not isinstance(self.timestamp, str) or not self.timestamp:
			raise TypeError("timestamp must be a non-empty string")
		if not isinstance(self.engine_version, str) or not self.engine_version:
			raise TypeError("engine_version must be a non-empty string")
		if not isinstance(self.engine_revision, str) or not self.engine_revision:
			raise TypeError("engine_revision must be a non-empty string")
		if not isinstance(self.policy_version, str) or not self.policy_version:
			raise TypeError("policy_version must be a non-empty string")
		if not isinstance(self.authorization, AuthorizationEvidence):
			raise TypeError("authorization must be AuthorizationEvidence")
		if not isinstance(self.premises, dict):
			raise TypeError("premises must be a dictionary")
		if not isinstance(self.verdicts, dict):
			raise TypeError("verdicts must be a dictionary")
		if not isinstance(self.decision, ReleaseDecision):
			raise TypeError("decision must be ReleaseDecision")
		if self.profile is None:
			# Version-1 records predate this metadata. Keep internal defaults for
			# compatibility, but do not emit them in the version-1 dictionary.
			if self.revision_scope is None:
				object.__setattr__(self, "revision_scope", "builtin_engine_sources_only")
			if self.revision_authentication is None:
				object.__setattr__(self, "revision_authentication", False)
			if self.premise_contract_version is None:
				object.__setattr__(self, "premise_contract_version", PREMISE_CONTRACT_VERSION)
		else:
			if self.revision_scope is None:
				raise ValueError(
					"A selected-profile audit record needs revision_scope; it cannot "
					"default to the current implementation"
				)
			if self.revision_authentication is None:
				raise ValueError(
					"A selected-profile audit record needs revision_authentication; it "
					"cannot default to the current implementation"
				)
			if self.premise_contract_version is None:
				raise ValueError(
					"A selected-profile audit record needs premise_contract_version; it "
					"cannot default to the current implementation"
				)
		if not isinstance(self.revision_scope, str) or not self.revision_scope:
			raise TypeError("revision_scope must be a non-empty string")
		if not isinstance(self.revision_authentication, bool):
			raise TypeError("revision_authentication must be a boolean")
		if not isinstance(self.premise_contract_version, str) or not self.premise_contract_version:
			raise TypeError("premise_contract_version must be a non-empty string")
		if self.profile is not None:
			if not isinstance(self.profile, AuditProfile):
				raise TypeError("profile must be an AuditProfile or None")
			expected_names = {engine.display_name for engine in self.profile.engines}
			if set(self.verdicts) != expected_names:
				raise ValueError(
					"verdicts must contain exactly the display names in the audit profile"
				)

	def to_dict(self) -> dict[str, Any]:
		engine: dict[str, Any] = {
			"version": self.engine_version,
			"revision": self.engine_revision,
		}
		document: dict[str, Any] = {
			"request_id": self.request_id,
			"timestamp": self.timestamp,
			"engine": engine,
			"policy": {
				"version": self.policy_version,
				"decision": self.decision.to_dict(),
			},
			"authorization": self.authorization.to_dict(),
			"premises": self.premises,
			"verdicts": self.verdicts,
		}
		if self.profile is None:
			return document
		engine["revision_scope"] = self.revision_scope
		engine["revision_authentication"] = self.revision_authentication
		engine["premise_contract_version"] = self.premise_contract_version
		document = {"schema_version": AUDIT_SELECTED_SCHEMA_VERSION, **document}
		document["profile"] = self.profile.to_dict()
		return document

	@classmethod
	def from_dict(cls, data: dict[str, Any]) -> "AuditRecord":
		if not isinstance(data, dict):
			raise TypeError("audit record must be a dictionary")
		schema_version = data.get("schema_version")
		if schema_version is None:
			if "profile" in data:
				raise ValueError("A selected-profile audit record needs schema_version '2'")
			profile = None
		elif schema_version == "1":
			if "profile" in data:
				raise ValueError("A version-1 audit record cannot carry a profile")
			profile = None
		elif schema_version == AUDIT_SELECTED_SCHEMA_VERSION:
			if "profile" not in data:
				raise ValueError("A selected-profile audit record is missing its profile")
			profile = AuditProfile.from_dict(data["profile"])
		else:
			raise ValueError(f"Unsupported audit schema version: {schema_version!r}")

		engine = data.get("engine")
		policy = data.get("policy")
		if not isinstance(engine, dict):
			raise TypeError("engine must be a dictionary")
		if not isinstance(policy, dict):
			raise TypeError("policy must be a dictionary")
		premises = data.get("premises")
		if not isinstance(premises, dict):
			raise TypeError("premises must be a dictionary")
		verdicts = data.get("verdicts")
		if not isinstance(verdicts, dict):
			raise TypeError("verdicts must be a dictionary")
		authorization = data.get("authorization")
		if not isinstance(authorization, dict):
			raise TypeError("authorization must be a dictionary")
		decision = policy.get("decision")
		if not isinstance(decision, dict):
			raise TypeError("policy.decision must be a dictionary")
		for name, verdict in verdicts.items():
			if not isinstance(name, str) or not isinstance(verdict, dict):
				raise TypeError("verdicts must map engine names to verdict dictionaries")
			for key in ("value", "core", "quality"):
				if not isinstance(verdict.get(key), str):
					raise TypeError(f"verdicts[{name!r}].{key} must be a string")

		request_id = _required_string(data, "request_id", "audit record")
		timestamp = _required_string(data, "timestamp", "audit record")
		engine_version = _required_string(engine, "version", "engine")
		engine_revision = _required_string(engine, "revision", "engine")
		policy_version = _required_string(policy, "version", "policy")
		if profile is None:
			# Version-1 records are unversioned and do not carry the selected-profile
			# metadata. Internal defaults preserve their compatibility; they are not
			# emitted in the version-1 dictionary.
			revision_scope = "builtin_engine_sources_only"
			revision_authentication = False
			premise_contract_version = PREMISE_CONTRACT_VERSION
		else:
			revision_scope = _required_string(engine, "revision_scope", "engine")
			revision_authentication = _required_boolean(engine, "revision_authentication", "engine")
			premise_contract_version = _required_string(
				engine, "premise_contract_version", "engine"
			)

		return cls(
			request_id=request_id,
			timestamp=timestamp,
			engine_version=engine_version,
			engine_revision=engine_revision,
			policy_version=policy_version,
			authorization=AuthorizationEvidence.from_dict(authorization),
			premises=premises,
			verdicts=verdicts,
			decision=ReleaseDecision.from_dict(decision),
			profile=profile,
			revision_scope=revision_scope,
			revision_authentication=revision_authentication,
			premise_contract_version=premise_contract_version,
		)

	def to_json(self, filepath: str) -> None:
		"""Save the audit record to a JSON file."""
		with open(filepath, "w", encoding="utf-8") as file:
			json.dump(self.to_dict(), file, indent=2, ensure_ascii=False)
			file.write("\n")

	@classmethod
	def from_json(cls, filepath: str) -> "AuditRecord":
		"""Load an audit record from a JSON file."""
		with open(filepath, "r", encoding="utf-8") as file:
			return cls.from_dict(json.load(file))


def _audit_profile(runner: MoralEngineRunner) -> AuditProfile:
	"""Build the recorded identity list for a runner's selected profile."""
	by_id = {registration.contract.engine_id: registration for registration in runner.registrations}
	identities: list[AuditEngineIdentity] = []
	for engine_id in runner.selected_engine_ids:
		registration = by_id[engine_id]
		contract = registration.contract
		identities.append(
			AuditEngineIdentity(
				engine_id=contract.engine_id,
				display_name=contract.display_name,
				contract_version=contract.version,
				implementation_id=registration.implementation_id,
				canonical=registration.canonical,
			)
		)
	return AuditProfile(tuple(identities))


def build_audit_record(
	request_id: str,
	timestamp: str,
	context: MoralContext,
	results: dict[str, EngineResult],
	evidence: AuthorizationEvidence,
	decision: ReleaseDecision,
	engine_ids: Optional[Sequence[str]] = None,
) -> AuditRecord:
	"""Build a record from the premises, verdicts, evidence, and decision.

	Without ``engine_ids`` the record keeps the version-1 default-profile shape.
	An explicit selection records the selected engine identities in a version-2
	record. The provider's release policy is not changed by selection: the
	decision is the same ``ReleaseDecision`` the caller already made from the
	same complete premises. Selection changes which verdicts the audit records,
	not how authorization is decided.
	"""
	profile: Optional[AuditProfile] = None
	verdicts = verdict_summary(results)
	if engine_ids is not None:
		runner = MoralEngineRunner(select=engine_ids)
		profile = _audit_profile(runner)
		expected_names = {engine.display_name for engine in profile.engines}
		if set(verdicts) != expected_names:
			raise ValueError(
				"results must contain exactly the selected engines' verdicts: "
				f"expected {sorted(expected_names)!r}, got {sorted(verdicts)!r}"
			)
	return AuditRecord(
		request_id=request_id,
		timestamp=timestamp,
		engine_version=__version__,
		engine_revision=engine_revision(),
		policy_version=POLICY_VERSION,
		authorization=evidence,
		premises=context.to_dict(),
		verdicts=verdicts,
		decision=decision,
		profile=profile,
		revision_scope="builtin_engine_sources_only",
		revision_authentication=False,
		premise_contract_version=PREMISE_CONTRACT_VERSION,
	)


@dataclass(frozen=True)
class ReplayReport:
	"""Whether a saved audit record still reproduces its own results.

	``strict_match`` requires identical verdicts, policy decision, recorded
	profile, policy version, package version, source revision, and engine
	contract identities. ``semantic_match`` requires identical verdicts,
	decision, profile, and policy version, but allows metadata drift in the
	package version, source revision, or contract identities. Metadata drift is
	reported separately and never accepted silently.
	"""

	verdicts_match: bool
	decision_match: bool
	package_version_matches: bool
	engine_revision_matches: bool
	policy_version_matches: bool
	differences: list[str]
	profile_match: bool = True
	contract_identities_match: bool = True
	revision_metadata_matches: bool = True
	premise_contract_version_matches: bool = True
	evaluation_era: str = "current"

	@property
	def metadata_match(self) -> bool:
		"""True when package, revision, and contract metadata match."""
		return (
			self.package_version_matches
			and self.engine_revision_matches
			and self.contract_identities_match
			and self.revision_metadata_matches
			and self.premise_contract_version_matches
		)

	@property
	def metadata_drift(self) -> bool:
		"""True when the semantic result matches but metadata has drifted."""
		return self.semantic_match and not self.metadata_match

	@property
	def semantic_match(self) -> bool:
		"""True when the verdicts, decision, profile, and policy match."""
		return (
			self.verdicts_match
			and self.decision_match
			and self.profile_match
			and self.policy_version_matches
		)

	@property
	def semantic_mismatch(self) -> bool:
		"""True when a verdict, decision, profile, or policy differs."""
		return not self.semantic_match

	@property
	def strict_match(self) -> bool:
		"""True only when semantic results and all metadata match."""
		return self.semantic_match and self.metadata_match

	@property
	def all_match(self) -> bool:
		"""Backward-compatible alias for a strict match."""
		return self.strict_match

	def to_dict(self) -> dict[str, Any]:
		return {
			"verdicts_match": self.verdicts_match,
			"decision_match": self.decision_match,
			"profile_match": self.profile_match,
			"contract_identities_match": self.contract_identities_match,
			"revision_metadata_matches": self.revision_metadata_matches,
			"premise_contract_version_matches": self.premise_contract_version_matches,
			"package_version_matches": self.package_version_matches,
			"engine_revision_matches": self.engine_revision_matches,
			"policy_version_matches": self.policy_version_matches,
			"metadata_match": self.metadata_match,
			"metadata_drift": self.metadata_drift,
			"semantic_match": self.semantic_match,
			"semantic_mismatch": self.semantic_mismatch,
			"strict_match": self.strict_match,
			"all_match": self.all_match,
			"evaluation_era": self.evaluation_era,
			"differences": self.differences,
		}


def _profile_contract_replay_comparison(
	profile: AuditProfile,
	runner: MoralEngineRunner,
) -> tuple[list[str], list[str]]:
	"""Return contract-version drift and unavailable implementation reasons."""
	current = {
		registration.contract.engine_id: registration for registration in runner.registrations
	}
	drift: list[str] = []
	unavailable: list[str] = []
	for recorded in profile.engines:
		registration = current.get(recorded.engine_id)
		if registration is None:
			unavailable.append(f"engine {recorded.engine_id!r} is no longer registered")
			continue
		if not recorded.canonical:
			unavailable.append(
				f"engine {recorded.engine_id!r} recorded a custom implementation "
				f"{recorded.implementation_id!r}"
			)
			continue
		if not registration.canonical:
			unavailable.append(
				f"engine {recorded.engine_id!r} is registered as a non-canonical implementation"
			)
			continue
		if recorded.implementation_id != registration.implementation_id:
			unavailable.append(
				f"engine {recorded.engine_id!r} recorded implementation "
				f"{recorded.implementation_id!r}, but the registered implementation is "
				f"{registration.implementation_id!r}"
			)
			continue
		if recorded.contract_version != registration.contract.version:
			drift.append(
				f"contract version {recorded.engine_id!r}: expected "
				f"{recorded.contract_version!r}, got {registration.contract.version!r}"
			)
	return drift, unavailable


def _contract_replay_comparison(
	record: AuditRecord,
	runner: MoralEngineRunner,
) -> tuple[list[str], list[str]]:
	"""Return contract-version drift and unavailable implementation reasons.

	A changed contract version is ordinary metadata drift: the same recorded
	implementation is still present, so the record can be a semantic match. A
	changed implementation ID, a custom implementation, or an engine ID that is
	no longer registered is an unavailable implementation. Replay must not
	substitute the canonical implementation for it, so those records are
	unsupported rather than semantic matches.
	"""
	if record.profile is None:
		# Version-1 records do not carry implementation identities. Their
		# verdicts, revision, and policy are still checked; this is a documented
		# v1 limitation.
		return [], []
	return _profile_contract_replay_comparison(record.profile, runner)


def replay_audit(record: AuditRecord) -> ReplayReport:
	"""Re-run a saved record under its recorded profile.

	A selected profile is replayed through the current canonical rules for its
	recorded engine IDs. A changed implementation identity is reported as a
	difference and the report is marked ``historical``; replay never presents
	that re-evaluation as a reproduction under the original implementation.
	Recorded premises are validated strictly before conversion, so permissive
	context defaults cannot turn a malformed record into a valid assessment.
	An engine whose corrected rule needs premises the record does not contain
	is reported as undetermined, not defaulted into a verdict.
	"""
	premise_errors = validate_case(record.premises)
	if premise_errors:
		raise ValueError("Recorded premises are invalid: " + "; ".join(premise_errors))
	context = MoralContext.from_dict(record.premises)
	if context.to_dict() != record.premises:
		raise ValueError(
			"Recorded premises are not the complete effective premises; missing optional "
			"fields cannot be filled from defaults during replay"
		)
	if record.profile is None:
		# Version-1 records did not store a selected profile. Their verdict keys
		# name the eight first-pass engines; use those identities rather than
		# silently substituting the canonical 28-engine default.
		display_to_id = {
			contract.display_name: contract.engine_id for contract in BUILTIN_ENGINE_CONTRACTS
		}
		recorded_ids = tuple(
			display_to_id[name] for name in record.verdicts if name in display_to_id
		)
	else:
		recorded_ids = record.profile.engine_ids
	if not recorded_ids:
		raise ValueError("Recorded profile names no known engine")
	try:
		runner = MoralEngineRunner(select=recorded_ids)
	except EngineSelectionError as error:
		raise ValueError(f"Recorded profile is unavailable: {error}") from error
	contract_drift, unavailable = _contract_replay_comparison(record, runner)
	# A changed implementation identity is reported as a difference. Replay
	# still evaluates the recorded engine IDs through the current canonical
	# rules, and the report is marked historical so a matching reading is never
	# presented as a reproduction under the original implementation.
	results = runner.run_case(
		record.request_id, AssessedCase.from_context(context, label=record.request_id)
	)
	actual_verdicts: dict[str, str] = {}
	undetermined: dict[str, str] = {}
	for decision in results.decisions:
		if decision.status is DecisionStatus.DETERMINED and decision.value is not None:
			actual_verdicts[decision.display_name] = decision.to_result()["value_str"]
		else:
			reasons: list[str] = []
			if decision.missing:
				reasons.append("missing: " + ", ".join(decision.missing))
			if decision.constrained:
				reasons.append("constrained: " + ", ".join(decision.constrained))
			if decision.inapplicable:
				reasons.append("inapplicable: " + ", ".join(decision.inapplicable))
			undetermined[decision.display_name] = "; ".join(reasons)
	profile_match = tuple(runner.selected_engine_ids) == tuple(recorded_ids)

	verdict_differences: list[str] = []
	for engine in sorted(set(record.verdicts) | set(actual_verdicts) | set(undetermined)):
		expected_entry = record.verdicts.get(engine)
		expected = expected_entry.get("value") if expected_entry is not None else None
		actual = actual_verdicts.get(engine)
		if expected != actual:
			if engine in undetermined:
				verdict_differences.append(
					f"{engine}: expected {expected_entry!r}, got undetermined "
					f"({undetermined[engine]})"
				)
			else:
				verdict_differences.append(f"{engine}: expected {expected_entry!r}, got {actual!r}")

	release_decision = decide_release(record.authorization)
	decision_match = release_decision.to_dict() == record.decision.to_dict()
	package_version_matches = __version__ == record.engine_version
	current_revision = engine_revision()
	engine_revision_matches = current_revision == record.engine_revision
	policy_version_matches = POLICY_VERSION == record.policy_version
	if record.profile is None:
		revision_metadata_matches = True
		premise_contract_version_matches = True
	else:
		revision_metadata_matches = (
			record.revision_scope == "builtin_engine_sources_only"
			and record.revision_authentication is False
		)
		premise_contract_version_matches = (
			record.premise_contract_version == PREMISE_CONTRACT_VERSION
		)

	differences = list(verdict_differences)
	if not profile_match:
		differences.append(
			f"recorded profile: expected {list(recorded_ids)!r}, got "
			f"{list(runner.selected_engine_ids)!r}"
		)
	differences.extend(contract_drift)
	for reason in unavailable:
		differences.append(
			"recorded implementation changed: " + reason + "; replay uses the current "
			"canonical rule for the recorded engine ID"
		)
	if not revision_metadata_matches:
		differences.append(
			f"revision metadata: expected scope 'builtin_engine_sources_only' with "
			f"authentication false; got scope {record.revision_scope!r} with "
			f"authentication {record.revision_authentication!r}"
		)
	if not premise_contract_version_matches:
		differences.append(
			f"premise contract version: expected {PREMISE_CONTRACT_VERSION!r}, got "
			f"{record.premise_contract_version!r}"
		)
	if not decision_match:
		differences.append(
			f"decision: expected {record.decision.to_dict()!r}, got {release_decision.to_dict()!r}"
		)
	if not package_version_matches:
		differences.append(
			f"engine package version: expected {record.engine_version!r}, got {__version__!r}"
		)
	if not engine_revision_matches:
		differences.append(
			f"engine source revision: expected {record.engine_revision!r}, got {current_revision!r}"
		)
	if not policy_version_matches:
		differences.append(
			f"policy version: expected {record.policy_version!r}, got {POLICY_VERSION!r}"
		)

	historical = bool(
		unavailable
		or contract_drift
		or undetermined
		or not package_version_matches
		or not premise_contract_version_matches
	)
	return ReplayReport(
		verdicts_match=not verdict_differences,
		decision_match=decision_match,
		profile_match=profile_match,
		contract_identities_match=not (contract_drift or unavailable),
		revision_metadata_matches=revision_metadata_matches,
		premise_contract_version_matches=premise_contract_version_matches,
		package_version_matches=package_version_matches,
		engine_revision_matches=engine_revision_matches,
		policy_version_matches=policy_version_matches,
		evaluation_era="historical" if historical else "current",
		differences=differences,
	)


def replay_audit_file(filepath: str) -> ReplayReport:
	"""Load an audit record from ``filepath`` and replay it."""
	return replay_audit(AuditRecord.from_json(filepath))


EXPLANATION_IDENTITY_ALGORITHM = "sha256"
EXPLANATION_IDENTITY_BASIS = "case_document+profile+verdicts"


def explanation_identity(
	case_document: dict[str, Any],
	profile_document: dict[str, Any],
	verdicts: dict[str, dict[str, Any]],
) -> str:
	"""Return a deterministic identity for the explanation basis.

	The identity is a SHA-256 digest over the canonical JSON of the keyed case
	document, the recorded profile, and the recorded per-engine outcomes. It
	names the inputs an explanation would be built from. It is not a proof that
	an explanation exists, and it is not an authentication signature.
	"""
	if not isinstance(case_document, dict):
		raise TypeError("case_document must be a dictionary")
	if not isinstance(profile_document, dict):
		raise TypeError("profile_document must be a dictionary")
	if not isinstance(verdicts, dict):
		raise TypeError("verdicts must be a dictionary")
	basis = {
		"case": case_document,
		"profile": profile_document,
		"verdicts": verdicts,
	}
	encoded = json.dumps(
		basis,
		ensure_ascii=False,
		sort_keys=True,
		separators=(",", ":"),
	).encode("utf-8")
	return f"{EXPLANATION_IDENTITY_ALGORITHM}:{hashlib.sha256(encoded).hexdigest()}"


def _audit_profile_from_result(result: ProfileResult) -> AuditProfile:
	"""Build the recorded identity list for a profile result."""
	if not isinstance(result, ProfileResult):
		raise TypeError("result must be a ProfileResult")
	by_id = {registration.contract.engine_id: registration for registration in result.registrations}
	identities: list[AuditEngineIdentity] = []
	for engine_id in result.profile.engine_ids:
		registration = by_id.get(engine_id)
		if registration is None:
			raise ValueError(f"Engine {engine_id!r} has no registration in the result")
		contract = registration.contract
		identities.append(
			AuditEngineIdentity(
				engine_id=contract.engine_id,
				display_name=contract.display_name,
				contract_version=contract.version,
				implementation_id=registration.implementation_id,
				canonical=registration.canonical,
			)
		)
	return AuditProfile(tuple(identities))


def _validate_keyed_audit_case_document(case_document: dict[str, Any]) -> None:
	"""Validate the stored keyed case document's shape without a profile.

	The definitions needed to parse premise values come from the recorded
	profile, so they are resolved at replay. This check rejects a malformed
	document family before a record is accepted.
	"""
	if case_document.get("format") != CASE_DOCUMENT_FORMAT:
		raise ValueError(f"case.format must be {CASE_DOCUMENT_FORMAT!r}")
	if case_document.get("version") != CASE_DOCUMENT_VERSION:
		raise ValueError(f"case.version must be {CASE_DOCUMENT_VERSION!r}")
	_required_string(case_document, "label", "case")
	_required_string(case_document, "action", "case")
	premises = case_document.get("premises")
	if not isinstance(premises, dict):
		raise TypeError("case.premises must be a dictionary")
	profile = case_document.get("profile")
	if profile is not None and (not isinstance(profile, str) or not profile):
		raise TypeError("case.profile must be a non-empty string or omitted")
	citations = case_document.get("citations")
	if citations is not None and not isinstance(citations, dict):
		raise TypeError("case.citations must be a dictionary or omitted")


def _validate_keyed_audit_verdicts(
	verdicts: dict[str, Any],
	profile: AuditProfile,
) -> None:
	"""Validate each recorded determined or undetermined verdict entry."""
	expected_names = {engine.display_name for engine in profile.engines}
	if set(verdicts) != expected_names:
		raise ValueError("verdicts must contain exactly the display names in the audit profile")
	for display_name, verdict in verdicts.items():
		if not isinstance(display_name, str) or not isinstance(verdict, dict):
			raise TypeError("verdicts must map engine names to verdict dictionaries")
		engine_id = verdict.get("engine_id")
		if not isinstance(engine_id, str) or not engine_id:
			raise TypeError(f"verdicts[{display_name!r}].engine_id must be a non-empty string")
		status = verdict.get("status")
		if status == "determined":
			for key in ("value", "core", "quality"):
				if not isinstance(verdict.get(key), str):
					raise TypeError(f"verdicts[{display_name!r}].{key} must be a string")
			if any(key in verdict for key in ("missing", "constrained", "inapplicable")):
				raise ValueError(
					f"verdicts[{display_name!r}] is determined and cannot carry "
					"unresolved premise keys"
				)
			continue
		if status != "undetermined":
			raise ValueError(
				f"verdicts[{display_name!r}].status must be 'determined' or 'undetermined'"
			)
		unresolved = 0
		for key in ("missing", "constrained", "inapplicable"):
			values = verdict.get(key)
			if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
				raise TypeError(f"verdicts[{display_name!r}].{key} must be a list of strings")
			unresolved += len(values)
		if unresolved == 0:
			raise ValueError(f"verdicts[{display_name!r}] is undetermined and needs a reason")
		if any(key in verdict for key in ("value", "core", "quality")):
			raise ValueError(
				f"verdicts[{display_name!r}] is undetermined and cannot carry a verdict"
			)


def _validate_explanation_document(explanation: dict[str, Any]) -> None:
	"""Validate the recorded explanation identity block."""
	if not isinstance(explanation, dict):
		raise TypeError("explanation must be a dictionary")
	_required_string(explanation, "identity", "explanation")
	algorithm = explanation.get("algorithm")
	if algorithm is not None and (not isinstance(algorithm, str) or not algorithm):
		raise TypeError("explanation.algorithm must be a non-empty string")
	basis = explanation.get("basis")
	if basis is not None and (not isinstance(basis, str) or not basis):
		raise TypeError("explanation.basis must be a non-empty string")


@dataclass(frozen=True)
class KeyedAuditRecord:
	"""A replayable audit of one keyed case and one selected profile result.

	The record stores the complete keyed case document, the selected profile's
	canonical identities, each engine's determined or undetermined outcome, the
	revision identities, and a deterministic identity for the explanation
	basis. Replay re-evaluates the stored case under the recorded canonical
	implementations and reports recorded versus re-evaluated statuses and
	verdicts. It never reports an exact match when the engine revision,
	contract identities, or premise contract version changed.
	"""

	request_id: str
	timestamp: str
	engine_version: str
	engine_revision: str
	revision_scope: str
	revision_authentication: bool
	premise_contract_version: str
	case_document: dict[str, Any]
	profile: AuditProfile
	verdicts: dict[str, dict[str, Any]]
	explanation: dict[str, Any]
	consistency_scope: Optional[dict[str, Any]] = None

	def __post_init__(self) -> None:
		for name in ("request_id", "timestamp", "engine_version", "engine_revision"):
			value = getattr(self, name)
			if not isinstance(value, str) or not value:
				raise TypeError(f"{name} must be a non-empty string")
		for name in ("revision_scope", "premise_contract_version"):
			value = getattr(self, name)
			if not isinstance(value, str) or not value:
				raise TypeError(f"{name} must be a non-empty string")
		if not isinstance(self.revision_authentication, bool):
			raise TypeError("revision_authentication must be a boolean")
		if not isinstance(self.case_document, dict):
			raise TypeError("case_document must be a dictionary")
		_validate_keyed_audit_case_document(self.case_document)
		if not isinstance(self.profile, AuditProfile):
			raise TypeError("profile must be an AuditProfile")
		if not isinstance(self.verdicts, dict):
			raise TypeError("verdicts must be a dictionary")
		_validate_keyed_audit_verdicts(self.verdicts, self.profile)
		_validate_explanation_document(self.explanation)
		if self.consistency_scope is not None and not isinstance(self.consistency_scope, dict):
			raise TypeError("consistency_scope must be a dictionary or None")

	def to_dict(self) -> dict[str, Any]:
		document: dict[str, Any] = {
			"schema_version": AUDIT_KEYED_SCHEMA_VERSION,
			"document": "keyed-audit",
			"request_id": self.request_id,
			"timestamp": self.timestamp,
			"engine": {
				"version": self.engine_version,
				"revision": self.engine_revision,
				"revision_scope": self.revision_scope,
				"revision_authentication": self.revision_authentication,
				"premise_contract_version": self.premise_contract_version,
			},
			"case": self.case_document,
			"profile": self.profile.to_dict(),
			"verdicts": self.verdicts,
			"explanation": self.explanation,
		}
		if self.consistency_scope is not None:
			document["consistency_scope"] = self.consistency_scope
		return document

	@classmethod
	def from_dict(cls, data: dict[str, Any]) -> "KeyedAuditRecord":
		if not isinstance(data, dict):
			raise TypeError("keyed audit record must be a dictionary")
		schema_version = data.get("schema_version")
		if schema_version != AUDIT_KEYED_SCHEMA_VERSION:
			raise ValueError(f"Unsupported keyed audit schema version: {schema_version!r}")
		if data.get("document") != "keyed-audit":
			raise ValueError("document must be 'keyed-audit'")
		engine = data.get("engine")
		if not isinstance(engine, dict):
			raise TypeError("engine must be a dictionary")
		case_document = data.get("case")
		if not isinstance(case_document, dict):
			raise TypeError("case must be a dictionary")
		profile_document = data.get("profile")
		if not isinstance(profile_document, dict):
			raise TypeError("profile must be a dictionary")
		verdicts = data.get("verdicts")
		if not isinstance(verdicts, dict):
			raise TypeError("verdicts must be a dictionary")
		explanation = data.get("explanation")
		if not isinstance(explanation, dict):
			raise TypeError("explanation must be a dictionary")
		consistency_scope = data.get("consistency_scope")
		if consistency_scope is not None and not isinstance(consistency_scope, dict):
			raise TypeError("consistency_scope must be a dictionary or None")
		return cls(
			request_id=_required_string(data, "request_id", "keyed audit record"),
			timestamp=_required_string(data, "timestamp", "keyed audit record"),
			engine_version=_required_string(engine, "version", "engine"),
			engine_revision=_required_string(engine, "revision", "engine"),
			revision_scope=_required_string(engine, "revision_scope", "engine"),
			revision_authentication=_required_boolean(engine, "revision_authentication", "engine"),
			premise_contract_version=_required_string(engine, "premise_contract_version", "engine"),
			case_document=case_document,
			profile=AuditProfile.from_dict(profile_document),
			verdicts=verdicts,
			explanation=explanation,
			consistency_scope=consistency_scope,
		)

	def to_json(self, filepath: str) -> None:
		"""Save the keyed audit record to a JSON file."""
		with open(filepath, "w", encoding="utf-8") as file:
			json.dump(self.to_dict(), file, indent=2, ensure_ascii=False)
			file.write("\n")

	@classmethod
	def from_json(cls, filepath: str) -> "KeyedAuditRecord":
		"""Load a keyed audit record from a JSON file."""
		with open(filepath, "r", encoding="utf-8") as file:
			return cls.from_dict(json.load(file))


def build_keyed_audit_record(
	request_id: str,
	timestamp: str,
	loaded: LoadedCase,
	result: ProfileResult,
) -> KeyedAuditRecord:
	"""Build a version-4 audit record for one keyed case and profile result.

	The loaded case and the result must describe the same evaluation: the same
	action, label, and assessed premises. The caller should pass the exact
	:class:`LoadedCase` that produced the result under the same runner. The
	record does not change or reinterpret the result's verdicts.
	"""
	if not isinstance(loaded, LoadedCase):
		raise TypeError("loaded must be a LoadedCase")
	if not isinstance(result, ProfileResult):
		raise TypeError("result must be a ProfileResult")
	if loaded.action != result.action:
		raise ValueError("The loaded case action and the result action must match")
	if loaded.case.label != result.label:
		raise ValueError("The loaded case label and the result label must match")
	if loaded.case.to_document() != result.case.to_document():
		raise ValueError("The result was not evaluated from the supplied keyed case")
	item: KeyedCaseInput = normalize_keyed_case(loaded)
	case_document = case_document_from_input(item)
	profile = _audit_profile_from_result(result)
	verdicts = status_verdicts(result)
	explanation = {
		"identity": explanation_identity(case_document, profile.to_dict(), verdicts),
		"algorithm": EXPLANATION_IDENTITY_ALGORITHM,
		"basis": EXPLANATION_IDENTITY_BASIS,
	}
	return KeyedAuditRecord(
		request_id=request_id,
		timestamp=timestamp,
		engine_version=__version__,
		engine_revision=engine_revision(),
		revision_scope=REVISION_SCOPE,
		revision_authentication=REVISION_AUTHENTICATION,
		premise_contract_version=PREMISE_CONTRACT_VERSION,
		case_document=case_document,
		profile=profile,
		verdicts=verdicts,
		explanation=explanation,
		consistency_scope=evaluation_document(result)["consistency_scope"],
	)


def _available_canonical_registrations() -> dict[str, list[EngineRegistration]]:
	"""Return every canonical registration, grouped by stable engine ID.

	Both the classic and the expanded registries are consulted, because a 0.8
	record may name an expanded tradition or either canonical Kantian/Rawlsian
	implementation. A registration is identified by its implementation ID, so
	an engine that appears unchanged in both registries is listed once.
	"""
	grouped: dict[str, list[EngineRegistration]] = {}
	seen_implementations: set[str] = set()
	for registration in tuple(DEFAULT_ENGINE_REGISTRY) + tuple(expanded_engine_registrations()):
		if not registration.canonical:
			continue
		if registration.implementation_id in seen_implementations:
			continue
		seen_implementations.add(registration.implementation_id)
		grouped.setdefault(registration.contract.engine_id, []).append(registration)
	return grouped


def _canonical_case_definitions() -> dict[str, PremiseDefinition]:
	"""Return every canonical premise definition keyed by stable premise key.

	A keyed case may assess premises read only by engines outside the recorded
	profile. Replay must parse the stored document without rejecting those
	keys, then evaluate only the recorded engines. Two canonical definitions
	for one key must be compatible.
	"""
	definitions: dict[str, PremiseDefinition] = {}
	for registrations in _available_canonical_registrations().values():
		for registration in registrations:
			for binding in registration.contract.bindings:
				definition = binding.definition
				existing = definitions.get(definition.key)
				if existing is not None and not existing.is_compatible_with(definition):
					raise ValueError(
						"Canonical engines declare incompatible definitions for "
						f"premise {definition.key!r}; the case cannot be parsed "
						"unambiguously."
					)
				definitions[definition.key] = definition
	return dict(definition_mapping(definitions))


def _runner_for_keyed_profile(
	profile: AuditProfile,
) -> tuple[MoralEngineRunner, list[str]]:
	"""Resolve the recorded canonical implementations and build their runner.

	The recorded implementation ID must match exactly. A changed implementation
	ID is unsupported rather than silently substituted; a changed contract
	version or display name is metadata drift and is reported separately.
	"""
	available = _available_canonical_registrations()
	selected: list[EngineRegistration] = []
	drift: list[str] = []
	for recorded in profile.engines:
		if not recorded.canonical:
			raise ValueError(
				"Recorded implementation is unavailable: engine "
				f"{recorded.engine_id!r} recorded a custom implementation "
				f"{recorded.implementation_id!r}"
			)
		candidates = [
			registration
			for registration in available.get(recorded.engine_id, [])
			if registration.implementation_id == recorded.implementation_id
		]
		if not candidates:
			raise ValueError(
				"Recorded implementation is unavailable: engine "
				f"{recorded.engine_id!r} recorded canonical implementation "
				f"{recorded.implementation_id!r}, which is not registered"
			)
		if len(candidates) > 1:
			raise ValueError(
				f"Engine {recorded.engine_id!r} has more than one matching registration"
			)
		candidate = candidates[0]
		if recorded.display_name != candidate.contract.display_name:
			drift.append(
				f"display name {recorded.engine_id!r}: expected "
				f"{recorded.display_name!r}, got {candidate.contract.display_name!r}"
			)
		if recorded.contract_version != candidate.contract.version:
			drift.append(
				f"contract version {recorded.engine_id!r}: expected "
				f"{recorded.contract_version!r}, got {candidate.contract.version!r}"
			)
		selected.append(candidate)
	try:
		validate_registrations(tuple(selected))
	except (TypeError, ValueError) as error:
		raise ValueError(f"Recorded profile is unavailable: {error}") from error
	runner = MoralEngineRunner(registrations=tuple(selected))
	if tuple(runner.selected_engine_ids) != profile.engine_ids:
		raise ValueError(
			"Recorded profile order is unavailable: expected "
			f"{list(profile.engine_ids)!r}, got {list(runner.selected_engine_ids)!r}"
		)
	return runner, drift


@dataclass(frozen=True)
class KeyedReplayReport:
	"""Whether a keyed audit record still reproduces its recorded outcomes.

	``status_match`` compares every engine's determined/undetermined status.
	``verdicts_match`` compares the full entries, including a determined value,
	core, and quality, or an undetermined engine's unresolved premise keys.
	``semantic_match`` requires the recorded case, statuses, verdicts, and
	profile to match. ``strict_match`` (also ``exact_match``) additionally
	requires the package version, engine revision, contract identities, revision
	metadata, premise contract version, and explanation identity to match. A
	rule change therefore never produces an exact match, even when the stable
	verdicts happen to agree.
	"""

	recorded_verdicts: dict[str, dict[str, Any]]
	reevaluated_verdicts: dict[str, dict[str, Any]]
	status_match: bool
	verdicts_match: bool
	case_matches: bool
	profile_match: bool
	package_version_matches: bool
	engine_revision_matches: bool
	contract_identities_match: bool
	revision_metadata_matches: bool
	premise_contract_version_matches: bool
	explanation_identity_matches: bool
	differences: list[str]

	@property
	def metadata_match(self) -> bool:
		"""True when every recorded identity still matches."""
		return (
			self.package_version_matches
			and self.engine_revision_matches
			and self.contract_identities_match
			and self.revision_metadata_matches
			and self.premise_contract_version_matches
			and self.explanation_identity_matches
		)

	@property
	def metadata_drift(self) -> bool:
		"""True when the semantic result matches but identities have drifted."""
		return self.semantic_match and not self.metadata_match

	@property
	def semantic_match(self) -> bool:
		"""True when the case, statuses, verdicts, and profile match."""
		return (
			self.status_match and self.verdicts_match and self.case_matches and self.profile_match
		)

	@property
	def semantic_mismatch(self) -> bool:
		"""True when a case, status, verdict, or profile differs."""
		return not self.semantic_match

	@property
	def strict_match(self) -> bool:
		"""True only when the semantic result and every identity match."""
		return self.semantic_match and self.metadata_match

	@property
	def exact_match(self) -> bool:
		"""Alias for a strict match; false whenever the rules changed."""
		return self.strict_match

	@property
	def all_match(self) -> bool:
		"""Backward-compatible alias for a strict match."""
		return self.strict_match

	@property
	def rules_changed(self) -> bool:
		"""True when the revision, contract, or premise contract changed."""
		return not (
			self.engine_revision_matches
			and self.contract_identities_match
			and self.premise_contract_version_matches
		)

	def to_dict(self) -> dict[str, Any]:
		return {
			"recorded_verdicts": self.recorded_verdicts,
			"reevaluated_verdicts": self.reevaluated_verdicts,
			"status_match": self.status_match,
			"verdicts_match": self.verdicts_match,
			"case_matches": self.case_matches,
			"profile_match": self.profile_match,
			"contract_identities_match": self.contract_identities_match,
			"revision_metadata_matches": self.revision_metadata_matches,
			"premise_contract_version_matches": self.premise_contract_version_matches,
			"explanation_identity_matches": self.explanation_identity_matches,
			"package_version_matches": self.package_version_matches,
			"engine_revision_matches": self.engine_revision_matches,
			"rules_changed": self.rules_changed,
			"metadata_match": self.metadata_match,
			"metadata_drift": self.metadata_drift,
			"semantic_match": self.semantic_match,
			"semantic_mismatch": self.semantic_mismatch,
			"strict_match": self.strict_match,
			"exact_match": self.exact_match,
			"all_match": self.all_match,
			"differences": self.differences,
		}


def replay_keyed_audit(record: KeyedAuditRecord) -> KeyedReplayReport:
	"""Re-evaluate a keyed audit record under its recorded profile.

	The stored case document is parsed against the recorded profile's premise
	definitions, then evaluated through the same ``run_case`` core. A recorded
	custom implementation, an unknown engine ID, or a changed implementation ID
	is unsupported and raises; replay never substitutes another implementation.
	"""
	if not isinstance(record, KeyedAuditRecord):
		raise TypeError("record must be a KeyedAuditRecord")
	runner, contract_drift = _runner_for_keyed_profile(record.profile)
	try:
		loaded = parse_case_document(
			record.case_document,
			_canonical_case_definitions(),
		)
	except (CaseDocumentError, TypeError, ValueError) as error:
		raise ValueError(f"Recorded case document is invalid: {error}") from error
	actual_case_document = case_document_from_input(normalize_keyed_case(loaded))
	case_matches = actual_case_document == record.case_document
	result = runner.run_case(loaded.action, loaded.case)
	actual_verdicts = status_verdicts(result)

	recorded_statuses = {name: verdict["status"] for name, verdict in record.verdicts.items()}
	actual_statuses = {name: verdict["status"] for name, verdict in actual_verdicts.items()}
	status_match = recorded_statuses == actual_statuses
	verdicts_match = record.verdicts == actual_verdicts
	status_differences: list[str] = []
	verdict_differences: list[str] = []
	for name in sorted(set(recorded_statuses) | set(actual_statuses)):
		recorded_status = recorded_statuses.get(name)
		actual_status = actual_statuses.get(name)
		if recorded_status != actual_status:
			status_differences.append(
				f"{name}: recorded status {recorded_status!r}, re-evaluated "
				f"status {actual_status!r}"
			)
			continue
		if record.verdicts.get(name) != actual_verdicts.get(name):
			verdict_differences.append(
				f"{name}: recorded {record.verdicts.get(name)!r}, re-evaluated "
				f"{actual_verdicts.get(name)!r}"
			)

	profile_match = tuple(runner.selected_engine_ids) == record.profile.engine_ids
	package_version_matches = __version__ == record.engine_version
	current_revision = engine_revision()
	engine_revision_matches = current_revision == record.engine_revision
	revision_metadata_matches = (
		record.revision_scope == REVISION_SCOPE
		and record.revision_authentication == REVISION_AUTHENTICATION
	)
	premise_contract_version_matches = record.premise_contract_version == PREMISE_CONTRACT_VERSION
	recomputed_explanation = explanation_identity(
		record.case_document,
		record.profile.to_dict(),
		record.verdicts,
	)
	explanation_identity_matches = recomputed_explanation == record.explanation.get("identity")

	differences: list[str] = []
	if not case_matches:
		differences.append(
			"case document: the stored document does not round-trip through the recorded profile"
		)
	differences.extend(status_differences)
	differences.extend(verdict_differences)
	if not profile_match:
		differences.append(
			f"recorded profile: expected {list(record.profile.engine_ids)!r}, got "
			f"{list(runner.selected_engine_ids)!r}"
		)
	differences.extend(contract_drift)
	if not revision_metadata_matches:
		differences.append(
			"revision metadata: expected scope "
			f"{REVISION_SCOPE!r} with authentication {REVISION_AUTHENTICATION!r}; "
			f"got scope {record.revision_scope!r} with authentication "
			f"{record.revision_authentication!r}"
		)
	if not premise_contract_version_matches:
		differences.append(
			f"premise contract version: expected {PREMISE_CONTRACT_VERSION!r}, got "
			f"{record.premise_contract_version!r}"
		)
	if not explanation_identity_matches:
		differences.append(
			"explanation identity: the recorded identity does not match its recorded "
			"case, profile, and verdicts"
		)
	if not package_version_matches:
		differences.append(
			f"engine package version: expected {record.engine_version!r}, got {__version__!r}"
		)
	if not engine_revision_matches:
		differences.append(
			f"engine source revision: expected {record.engine_revision!r}, got {current_revision!r}"
		)

	return KeyedReplayReport(
		recorded_verdicts=record.verdicts,
		reevaluated_verdicts=actual_verdicts,
		status_match=status_match,
		verdicts_match=verdicts_match,
		case_matches=case_matches,
		profile_match=profile_match,
		package_version_matches=package_version_matches,
		engine_revision_matches=engine_revision_matches,
		contract_identities_match=not contract_drift,
		revision_metadata_matches=revision_metadata_matches,
		premise_contract_version_matches=premise_contract_version_matches,
		explanation_identity_matches=explanation_identity_matches,
		differences=differences,
	)


def replay_keyed_audit_file(filepath: str) -> KeyedReplayReport:
	"""Load a keyed audit record from ``filepath`` and replay it."""
	return replay_keyed_audit(KeyedAuditRecord.from_json(filepath))


__all__ = [
	"POLICY_VERSION",
	"AUDIT_KEYED_SCHEMA_VERSION",
	"AUDIT_SELECTED_SCHEMA_VERSION",
	"EXPLANATION_IDENTITY_ALGORITHM",
	"EXPLANATION_IDENTITY_BASIS",
	"AuditEngineIdentity",
	"AuditProfile",
	"AuthorizationStatus",
	"AuthorizationEvidence",
	"KeyedAuditRecord",
	"KeyedReplayReport",
	"ReleaseDecision",
	"AuditRecord",
	"ReplayReport",
	"build_audit_record",
	"build_keyed_audit_record",
	"decide_release",
	"explanation_identity",
	"replay_audit",
	"replay_audit_file",
	"replay_keyed_audit",
	"replay_keyed_audit_file",
]
