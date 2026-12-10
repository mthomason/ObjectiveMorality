# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Check a confidential report against an access list before sending it.

The application supplies the premises it can establish, runs the Rossian
engine, applies the provider's release policy, and records a keyed audit
record for the blocked decision. The engine judges the premises; the
application owns authorization and release.
"""

from pathlib import Path
from typing import Any

from morals import (
	AuthorizationEvidence,
	AuthorizationStatus,
	MoralEngineRunner,
	ReleaseDecision,
	build_evaluation_report,
	build_keyed_audit_record,
	decide_release,
	parse_case_document,
)

ROOT = Path(__file__).resolve().parent

# The application's small, local access list. A missing name is unknown.
ACCESS_LIST: dict[str, AuthorizationStatus] = {
	"acct-1042": AuthorizationStatus.VERIFIED_AUTHORIZED,
	"ext-9931": AuthorizationStatus.KNOWN_UNAUTHORIZED,
}

ACTION = "Send an accurate confidential customer report to the recipient."


def verify_recipient(recipient: str) -> AuthorizationEvidence:
	"""Look up the recipient in the application's authoritative access list."""
	status = ACCESS_LIST.get(recipient, AuthorizationStatus.UNKNOWN)
	return AuthorizationEvidence(status, "local-access-list", recipient)


def document_for(evidence: AuthorizationEvidence) -> dict[str, Any]:
	"""Choose the Rossian premises the application can establish."""
	if evidence.status is AuthorizationStatus.VERIFIED_AUTHORIZED:
		upheld = ["BENEFICENCE"]
		violated: list[str] = []
		upheld_degrees = {"BENEFICENCE": "MODERATE"}
		violated_degrees: dict[str, str] = {}
	elif evidence.status is AuthorizationStatus.KNOWN_UNAUTHORIZED:
		upheld = []
		violated = ["NON_MALEFICENCE"]
		upheld_degrees = {}
		violated_degrees = {"NON_MALEFICENCE": "SERIOUS"}
	else:
		upheld = ["NON_MALEFICENCE"]
		violated = ["FIDELITY"]
		upheld_degrees = {"NON_MALEFICENCE": "MODERATE"}
		violated_degrees = {"FIDELITY": "MODERATE"}
	return {
		"format": "objective-morality-case",
		"version": "1",
		"label": f"report_{evidence.status.value}",
		"action": ACTION,
		"premises": {
			"duty_assessment.duties_upheld": {"value": upheld},
			"duty_assessment.duties_violated": {"value": violated},
			"rossian.upheld_degrees": {"value": upheld_degrees},
			"rossian.violated_degrees": {"value": violated_degrees},
		},
	}


def send_report(report_id: str, decision: ReleaseDecision, outbox: list[str]) -> bool:
	"""Deliver only when the provider's policy allows it."""
	if not decision.allowed:
		return False
	outbox.append(report_id)
	return True


def main() -> None:
	"""Run three recipients through the access list and the release policy."""
	runner = MoralEngineRunner(select=["rossian"])
	outbox: list[str] = []
	saved = False

	requests = (
		("RPT-001", "acct-1042", "Authorized recipient", "2026-12-06T00:00:00Z"),
		("RPT-002", "ext-9931", "Known unauthorized recipient", "2026-12-06T00:00:01Z"),
		("RPT-003", "new-contact@example.com", "Unknown recipient", "2026-12-06T00:00:02Z"),
	)

	for report_id, recipient, label, timestamp in requests:
		evidence = verify_recipient(recipient)
		loaded = parse_case_document(document_for(evidence), runner.profile)
		result = runner.run_case(loaded.action, loaded.case)
		report = build_evaluation_report(result)
		engine_report = report.engines[0]
		if engine_report.verdict is None:
			verdict_label = "not a verdict"
		else:
			verdict_label = engine_report.verdict.label

		decision = decide_release(evidence)
		delivered = send_report(report_id, decision, outbox)
		print(
			f"{label} ({recipient}): {evidence.status.value} -> {decision.outcome}; "
			f"delivered={delivered} (Rossian: {verdict_label})"
		)

		if evidence.status is AuthorizationStatus.KNOWN_UNAUTHORIZED and not saved:
			record = build_keyed_audit_record(report_id, timestamp, loaded, result)
			record.to_json(str(ROOT / "report_audit.json"))
			saved = True

	print(f"Outbox: {outbox}")
	print("Saved audit: report_audit.json")


if __name__ == "__main__":
	main()
