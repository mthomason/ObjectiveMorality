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
from typing import Any

from .._version import __version__
from ..adapters.revision import engine_revision
from ..philosophy.engine import EngineResult
from ..philosophy.premises import MoralContext
from ..philosophy.runner import MoralEngineRunner

POLICY_VERSION = "1"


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
		return cls(
			status=AuthorizationStatus(data["status"]),
			source=str(data["source"]),
			reference=str(data["reference"]),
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
			outcome=str(data["outcome"]),
			allowed=bool(data["allowed"]),
			reason=str(data["reason"]),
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

	def to_dict(self) -> dict[str, Any]:
		return {
			"request_id": self.request_id,
			"timestamp": self.timestamp,
			"engine": {
				"version": self.engine_version,
				"revision": self.engine_revision,
			},
			"policy": {
				"version": self.policy_version,
				"decision": self.decision.to_dict(),
			},
			"authorization": self.authorization.to_dict(),
			"premises": self.premises,
			"verdicts": self.verdicts,
		}

	@classmethod
	def from_dict(cls, data: dict[str, Any]) -> "AuditRecord":
		engine = data["engine"]
		policy = data["policy"]
		return cls(
			request_id=str(data["request_id"]),
			timestamp=str(data["timestamp"]),
			engine_version=str(engine["version"]),
			engine_revision=str(engine["revision"]),
			policy_version=str(policy["version"]),
			authorization=AuthorizationEvidence.from_dict(data["authorization"]),
			premises=dict(data["premises"]),
			verdicts=dict(data["verdicts"]),
			decision=ReleaseDecision.from_dict(policy["decision"]),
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


def _verdict_summary(results: dict[str, EngineResult]) -> dict[str, dict[str, str]]:
	return {
		name: {
			"value": result["value_str"],
			"core": result["core"].name,
			"quality": result["quality"],
		}
		for name, result in results.items()
	}


def build_audit_record(
	request_id: str,
	timestamp: str,
	context: MoralContext,
	results: dict[str, EngineResult],
	evidence: AuthorizationEvidence,
	decision: ReleaseDecision,
) -> AuditRecord:
	"""Build a record from the premises, verdicts, evidence, and decision."""
	return AuditRecord(
		request_id=request_id,
		timestamp=timestamp,
		engine_version=__version__,
		engine_revision=engine_revision(),
		policy_version=POLICY_VERSION,
		authorization=evidence,
		premises=context.to_dict(),
		verdicts=_verdict_summary(results),
		decision=decision,
	)


@dataclass(frozen=True)
class ReplayReport:
	"""Whether a saved audit record still reproduces its own results."""

	verdicts_match: bool
	decision_match: bool
	package_version_matches: bool
	engine_revision_matches: bool
	policy_version_matches: bool
	differences: list[str]

	@property
	def all_match(self) -> bool:
		"""True only when every required comparison matches."""
		return (
			self.verdicts_match
			and self.decision_match
			and self.package_version_matches
			and self.engine_revision_matches
			and self.policy_version_matches
		)

	def to_dict(self) -> dict[str, Any]:
		return {
			"verdicts_match": self.verdicts_match,
			"decision_match": self.decision_match,
			"package_version_matches": self.package_version_matches,
			"engine_revision_matches": self.engine_revision_matches,
			"policy_version_matches": self.policy_version_matches,
			"all_match": self.all_match,
			"differences": self.differences,
		}


def replay_audit(record: AuditRecord) -> ReplayReport:
	"""Re-run a saved record and compare verdicts, decision, and versions."""
	context = MoralContext.from_dict(record.premises)
	results = MoralEngineRunner().run_engines(record.request_id, context)
	actual_verdicts = _verdict_summary(results)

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

	differences = list(verdict_differences)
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
