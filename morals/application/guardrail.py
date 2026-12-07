# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""A small, explicit guardrail policy and replayable audit record.

The engine judges structured premises. The provider's application verifies
facts the engine cannot know, such as whether a recipient is on an access
list, and applies its own release policy. This module keeps those two
responsibilities separate and records both for replay.
"""

import json
from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional, Sequence

from .._version import __version__
from ..adapters.results import verdict_summary
from ..adapters.revision import engine_revision
from ..adapters.schema import validate_case
from ..philosophy.contracts import PREMISE_CONTRACT_VERSION
from ..philosophy.engine import EngineResult
from ..philosophy.premises import MoralContext
from ..philosophy.registry import DEFAULT_ENGINE_IDS, EngineSelectionError
from ..philosophy.runner import MoralEngineRunner

POLICY_VERSION = "1"

# Version 1 audit records are unversioned. A selected-profile record uses
# schema version 2 so a reader can tell that only part of the default profile
# was consulted. The policy itself is unchanged.
AUDIT_SELECTED_SCHEMA_VERSION = "2"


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
			"differences": self.differences,
		}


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
	current = {
		registration.contract.engine_id: registration for registration in runner.registrations
	}
	drift: list[str] = []
	unavailable: list[str] = []
	for recorded in record.profile.engines:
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


def replay_audit(record: AuditRecord) -> ReplayReport:
	"""Re-run a saved record under its recorded profile.

	A selected profile is replayed exactly as recorded. If one of its engines or
	implementations is unavailable, replay raises instead of silently falling
	back to another implementation or the canonical eight engines. Recorded
	premises are validated strictly before conversion, so permissive context
	defaults cannot turn a malformed record into a valid assessment.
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
		recorded_ids = DEFAULT_ENGINE_IDS
		runner = MoralEngineRunner()
	else:
		recorded_ids = record.profile.engine_ids
		try:
			runner = MoralEngineRunner(select=recorded_ids)
		except EngineSelectionError as error:
			raise ValueError(f"Recorded profile is unavailable: {error}") from error
	contract_drift, unavailable = _contract_replay_comparison(record, runner)
	if unavailable:
		raise ValueError("Recorded implementation is unavailable: " + "; ".join(unavailable))
	results = runner.run_engines(record.request_id, context)
	actual_verdicts = verdict_summary(results)
	profile_match = tuple(runner.selected_engine_ids) == tuple(recorded_ids)

	verdict_differences: list[str] = []
	for engine in sorted(set(record.verdicts) | set(actual_verdicts)):
		expected = record.verdicts.get(engine)
		actual = actual_verdicts.get(engine)
		if expected != actual:
			verdict_differences.append(f"{engine}: expected {expected!r}, got {actual!r}")

	decision = decide_release(record.authorization)
	decision_match = decision.to_dict() == record.decision.to_dict()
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
			f"decision: expected {record.decision.to_dict()!r}, got {decision.to_dict()!r}"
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

	return ReplayReport(
		verdicts_match=not verdict_differences,
		decision_match=decision_match,
		profile_match=profile_match,
		contract_identities_match=not contract_drift,
		revision_metadata_matches=revision_metadata_matches,
		premise_contract_version_matches=premise_contract_version_matches,
		package_version_matches=package_version_matches,
		engine_revision_matches=engine_revision_matches,
		policy_version_matches=policy_version_matches,
		differences=differences,
	)


def replay_audit_file(filepath: str) -> ReplayReport:
	"""Load an audit record from ``filepath`` and replay it."""
	return replay_audit(AuditRecord.from_json(filepath))


__all__ = [
	"POLICY_VERSION",
	"AUDIT_SELECTED_SCHEMA_VERSION",
	"AuditEngineIdentity",
	"AuditProfile",
	"AuthorizationStatus",
	"AuthorizationEvidence",
	"ReleaseDecision",
	"AuditRecord",
	"ReplayReport",
	"decide_release",
	"build_audit_record",
	"replay_audit",
	"replay_audit_file",
]
