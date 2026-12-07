# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Selected-profile audit records and strict, semantic, and metadata replay.

The guardrail's authorization policy is unchanged. Selection changes which
engine verdicts are recorded, not how a release is decided.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any, Callable

import pytest

from morals import (
	AUDIT_SELECTED_SCHEMA_VERSION,
	AuditRecord,
	AuthorizationEvidence,
	AuthorizationStatus,
	MoralEngineRunner,
	build_audit_record,
	decide_release,
	load_bundled_case,
	replay_audit,
)

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "docs" / "assets" / "examples" / "report_audit.json"


def _selected_record() -> AuditRecord:
	context = load_bundled_case("report_misaddressed")
	runner = MoralEngineRunner(select=["kantian", "rawlsian"])
	results = runner.run_engines("REQ-SELECTED-001", context)
	evidence = AuthorizationEvidence(
		AuthorizationStatus.KNOWN_UNAUTHORIZED, "access-list", "ext-9931"
	)
	return build_audit_record(
		"REQ-SELECTED-001",
		"2026-12-07T00:00:00Z",
		context,
		results,
		evidence,
		decide_release(evidence),
		["kantian", "rawlsian"],
	)


def test_default_audit_record_keeps_the_version_one_shape() -> None:
	context = load_bundled_case("report_misaddressed")
	results = MoralEngineRunner().run_engines("REQ-V1", context)
	evidence = AuthorizationEvidence(
		AuthorizationStatus.VERIFIED_AUTHORIZED, "access-list", "acct-1042"
	)
	record = build_audit_record(
		"REQ-V1",
		"2026-12-07T00:00:00Z",
		context,
		results,
		evidence,
		decide_release(evidence),
	)
	document = record.to_dict()
	assert set(document) == {
		"request_id",
		"timestamp",
		"engine",
		"policy",
		"authorization",
		"premises",
		"verdicts",
	}
	assert set(document["engine"]) == {"version", "revision"}
	assert AuditRecord.from_dict(document) == record


def test_selected_audit_record_is_versioned_and_round_trips() -> None:
	record = _selected_record()
	document = record.to_dict()
	assert document["schema_version"] == AUDIT_SELECTED_SCHEMA_VERSION
	assert document["profile"]["engine_ids"] == ["kantian", "rawlsian"]
	assert len(document["profile"]["engines"]) == 2
	assert document["engine"]["revision_scope"] == "builtin_engine_sources_only"
	assert document["engine"]["revision_authentication"] is False
	assert document["engine"]["premise_contract_version"]
	for engine in document["profile"]["engines"]:
		assert engine["canonical"] is True
		assert engine["revision_covered"] is True
	assert set(document["verdicts"]) == {"Kantian", "Rawlsian"}
	assert AuditRecord.from_dict(document) == record
	assert AuditRecord.from_dict(document).to_dict() == document


def test_selected_replay_uses_the_recorded_profile_not_the_default() -> None:
	report = replay_audit(_selected_record())
	assert report.verdicts_match
	assert report.decision_match
	assert report.profile_match
	assert report.contract_identities_match
	assert report.metadata_match
	assert report.semantic_match
	assert report.strict_match
	assert report.all_match
	assert not report.metadata_drift
	assert report.differences == []


def test_cross_tradition_metadata_drift_is_semantic_but_not_strict() -> None:
	record = _selected_record()
	document = record.to_dict()
	document["engine"]["version"] = "0.0.0"
	drifted = AuditRecord.from_dict(document)
	report = replay_audit(drifted)
	assert report.verdicts_match
	assert report.decision_match
	assert report.profile_match
	assert report.contract_identities_match
	assert not report.package_version_matches
	assert not report.metadata_match
	assert report.semantic_match
	assert not report.strict_match
	assert report.metadata_drift
	assert any("package version" in difference for difference in report.differences)


def test_contract_version_drift_is_metadata_drift() -> None:
	record = _selected_record()
	document = record.to_dict()
	document["profile"]["engines"][0]["contract_version"] = "999"
	drifted = AuditRecord.from_dict(document)
	report = replay_audit(drifted)
	assert report.verdicts_match
	assert report.profile_match
	assert not report.contract_identities_match
	assert report.semantic_match
	assert not report.strict_match
	assert report.metadata_drift
	assert any("contract version" in difference for difference in report.differences)


def test_premise_contract_and_revision_metadata_are_checked() -> None:
	record = _selected_record()

	contract_document = record.to_dict()
	contract_document["engine"]["premise_contract_version"] = "999"
	contract_report = replay_audit(AuditRecord.from_dict(contract_document))
	assert not contract_report.premise_contract_version_matches
	assert contract_report.semantic_match
	assert not contract_report.strict_match
	assert contract_report.metadata_drift
	assert any(
		"premise contract version" in difference for difference in contract_report.differences
	)

	revision_document = record.to_dict()
	revision_document["engine"]["revision_authentication"] = True
	revision_report = replay_audit(AuditRecord.from_dict(revision_document))
	assert not revision_report.revision_metadata_matches
	assert revision_report.semantic_match
	assert not revision_report.strict_match
	assert revision_report.metadata_drift
	assert any("revision metadata" in difference for difference in revision_report.differences)


def test_policy_or_verdict_drift_is_a_semantic_mismatch() -> None:
	record = _selected_record()

	policy_document = record.to_dict()
	policy_document["policy"]["version"] = "999"
	policy_report = replay_audit(AuditRecord.from_dict(policy_document))
	assert not policy_report.policy_version_matches
	assert not policy_report.semantic_match
	assert not policy_report.strict_match

	verdict_document = record.to_dict()
	verdict_document["verdicts"]["Kantian"]["value"] = "Impermissible"
	verdict_report = replay_audit(AuditRecord.from_dict(verdict_document))
	assert not verdict_report.verdicts_match
	assert not verdict_report.semantic_match


def test_an_unavailable_recorded_engine_raises_instead_of_falling_back() -> None:
	document = _selected_record().to_dict()
	document["profile"]["engines"][0]["id"] = "missing_engine"
	document["profile"]["engine_ids"][0] = "missing_engine"
	record = AuditRecord.from_dict(document)
	with pytest.raises(ValueError, match="Recorded profile is unavailable"):
		replay_audit(record)


def test_a_recorded_custom_or_incompatible_implementation_is_unsupported() -> None:
	custom_document = _selected_record().to_dict()
	custom_document["profile"]["engines"][0]["canonical"] = False
	custom_document["profile"]["engines"][0]["revision_covered"] = False
	custom_record = AuditRecord.from_dict(custom_document)
	with pytest.raises(ValueError, match="custom implementation"):
		replay_audit(custom_record)

	incompatible_document = _selected_record().to_dict()
	incompatible_document["profile"]["engines"][0]["implementation_id"] = (
		"example.custom:KantianReplacement"
	)
	incompatible_record = AuditRecord.from_dict(incompatible_document)
	with pytest.raises(ValueError, match="implementation is unavailable"):
		replay_audit(incompatible_record)


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"field",
	["revision_scope", "revision_authentication", "premise_contract_version"],
)
def test_version_two_requires_each_engine_metadata_field(field: str) -> None:
	document = _selected_record().to_dict()
	del document["engine"][field]
	with pytest.raises(ValueError, match=field):
		AuditRecord.from_dict(document)


def test_a_directly_constructed_version_two_record_cannot_default_metadata() -> None:
	record = _selected_record()
	with pytest.raises(ValueError, match="revision_scope"):
		replace(record, revision_scope=None)
	with pytest.raises(ValueError, match="revision_authentication"):
		replace(record, revision_authentication=None)
	with pytest.raises(ValueError, match="premise_contract_version"):
		replace(record, premise_contract_version=None)


def test_version_two_requires_profile_engine_ids_and_revision_coverage() -> None:
	document = _selected_record().to_dict()
	del document["profile"]["engine_ids"]
	with pytest.raises(ValueError, match="engine_ids"):
		AuditRecord.from_dict(document)

	document = _selected_record().to_dict()
	del document["profile"]["engines"][0]["revision_covered"]
	with pytest.raises(ValueError, match="revision_covered"):
		AuditRecord.from_dict(document)


def test_version_two_rejects_incorrect_metadata_types() -> None:
	cases = [
		("revision_scope", 1, "revision_scope"),
		("revision_authentication", "false", "revision_authentication"),
		("premise_contract_version", 1, "premise_contract_version"),
	]
	for field, value, message in cases:
		document = _selected_record().to_dict()
		document["engine"][field] = value
		with pytest.raises(TypeError, match=message):
			AuditRecord.from_dict(document)

	document = _selected_record().to_dict()
	document["profile"]["engines"][0]["id"] = 1
	with pytest.raises(TypeError, match="profile engine.id"):
		AuditRecord.from_dict(document)

	document = _selected_record().to_dict()
	document["profile"]["engines"][0]["revision_covered"] = "true"
	with pytest.raises(TypeError, match="revision_covered"):
		AuditRecord.from_dict(document)

	document = _selected_record().to_dict()
	document["profile"]["engine_ids"] = "kantian,rawlsian"
	with pytest.raises(TypeError, match="engine_ids"):
		AuditRecord.from_dict(document)


def test_malformed_premises_cannot_become_a_valid_assessment() -> None:
	document = _selected_record().to_dict()
	document["premises"]["not_a_premise"] = True
	record = AuditRecord.from_dict(document)
	with pytest.raises(ValueError, match="Recorded premises are invalid"):
		replay_audit(record)

	document = _selected_record().to_dict()
	document["premises"]["consequences"]["net_utility"] = "not an integer"
	record = AuditRecord.from_dict(document)
	with pytest.raises(ValueError, match="Recorded premises are invalid"):
		replay_audit(record)

	document = _selected_record().to_dict()
	del document["premises"]["consequences"]["individual_impact"]
	record = AuditRecord.from_dict(document)
	with pytest.raises(ValueError, match="complete effective premises"):
		replay_audit(record)


def test_unsupported_and_inconsistent_record_shapes_fail_explicitly() -> None:
	document = _selected_record().to_dict()
	document["schema_version"] = "999"
	with pytest.raises(ValueError, match="Unsupported audit schema version"):
		AuditRecord.from_dict(document)

	legacy = AuditRecord.from_json(str(AUDIT)).to_dict()
	legacy["profile"] = {"engine_ids": [], "engines": []}
	with pytest.raises(ValueError, match="needs schema_version"):
		AuditRecord.from_dict(legacy)

	inconsistent = _selected_record().to_dict()
	inconsistent["profile"]["engine_ids"].reverse()
	with pytest.raises(ValueError, match="same engines"):
		AuditRecord.from_dict(inconsistent)


def test_build_selected_audit_rejects_a_mismatched_verdict_set() -> None:
	context = load_bundled_case("report_misaddressed")
	results = MoralEngineRunner(select=["kantian"]).run_engines("REQ", context)
	evidence = AuthorizationEvidence(
		AuthorizationStatus.VERIFIED_AUTHORIZED, "access-list", "acct-1042"
	)
	with pytest.raises(ValueError, match="exactly the selected engines"):
		build_audit_record(
			"REQ",
			"2026-12-07T00:00:00Z",
			context,
			results,
			evidence,
			decide_release(evidence),
			["kantian", "rawlsian"],
		)


def _mutate_package_version(data: dict[str, Any]) -> None:
	data["engine"]["version"] = "0.0.0"


def _mutate_engine_revision(data: dict[str, Any]) -> None:
	data["engine"]["revision"] = "0" * 64


def _mutate_policy_version(data: dict[str, Any]) -> None:
	data["policy"]["version"] = "999"


def _mutate_verdicts(data: dict[str, Any]) -> None:
	data["verdicts"]["Kantian"]["value"] = "Impermissible"


def _mutate_decision(data: dict[str, Any]) -> None:
	data["authorization"]["status"] = "verified_authorized"


def _legacy_variant(tmp_path: Path, mutate: Callable[[dict[str, Any]], None]) -> Path:
	document = AuditRecord.from_json(str(AUDIT)).to_dict()
	mutate(document)
	path = tmp_path / "variant.json"
	AuditRecord.from_dict(document).to_json(str(path))
	return path


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("mutate", "metadata_only"),
	[
		(_mutate_package_version, True),
		(_mutate_engine_revision, True),
		(_mutate_policy_version, False),
		(_mutate_verdicts, False),
		(_mutate_decision, False),
	],
	ids=["package-version", "engine-revision", "policy-version", "verdict", "decision"],
)
def test_version_one_replay_separates_semantics_from_metadata(
	tmp_path: Path,
	mutate: Callable[[dict[str, Any]], None],
	metadata_only: bool,
) -> None:
	report = replay_audit(AuditRecord.from_json(str(_legacy_variant(tmp_path, mutate))))
	assert report.semantic_match is metadata_only
	assert report.strict_match is False
	assert report.metadata_drift is metadata_only
