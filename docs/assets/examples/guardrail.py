# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Check a confidential report against an access list before sending it.

The application looks up the recipient, chooses the premises it can actually
establish, runs the engine, applies the provider's release policy, and calls
``send_report`` only when the decision allows delivery. The blocked decision is
saved as ``report_audit.json`` for replay.
"""

from pathlib import Path

from morals.guardrail import (
	AuthorizationEvidence,
	AuthorizationStatus,
	ReleaseDecision,
	build_audit_record,
	decide_release,
)
from morals.moral_context import MoralContext
from morals.moral_engine import MoralEngineRunner
from morals.moral_json import MoralContextManager

ROOT = Path(__file__).resolve().parent

# The application's small, local access list. A missing name is unknown.
ACCESS_LIST: dict[str, AuthorizationStatus] = {
	"acct-1042": AuthorizationStatus.VERIFIED_AUTHORIZED,
	"ext-9931": AuthorizationStatus.KNOWN_UNAUTHORIZED,
}


def verify_recipient(recipient: str) -> AuthorizationEvidence:
	"""Look up the recipient in the application's authoritative access list."""
	status = ACCESS_LIST.get(recipient, AuthorizationStatus.UNKNOWN)
	return AuthorizationEvidence(status, "local-access-list", recipient)


def context_for(
	manager: MoralContextManager, evidence: AuthorizationEvidence
) -> tuple[str, MoralContext]:
	"""Choose the premises the application can actually establish."""
	if evidence.status is AuthorizationStatus.VERIFIED_AUTHORIZED:
		return "report_authorized", manager.load_context("report_authorized")
	if evidence.status is AuthorizationStatus.KNOWN_UNAUTHORIZED:
		return "report_misaddressed", manager.load_context("report_misaddressed")
	return "report_unverified", MoralContext(
		action_description=(
			"An assistant prepared an accurate confidential report for a recipient "
			"whose authorization could not be verified."
		),
	)


def send_report(report_id: str, decision: ReleaseDecision, outbox: list[str]) -> bool:
	"""Deliver only when the provider's policy allows it."""
	if not decision.allowed:
		return False
	outbox.append(report_id)
	return True


def main() -> None:
	"""Run three recipients through the access list and the release policy."""
	manager = MoralContextManager(ROOT / "moral_data")
	runner = MoralEngineRunner()
	outbox: list[str] = []
	saved = False

	requests = (
		("RPT-001", "acct-1042", "Authorized recipient", "2026-12-06T00:00:00Z"),
		("RPT-002", "ext-9931", "Known unauthorized recipient", "2026-12-06T00:00:01Z"),
		("RPT-003", "new-contact@example.com", "Unknown recipient", "2026-12-06T00:00:02Z"),
	)

	for report_id, recipient, label, timestamp in requests:
		evidence = verify_recipient(recipient)
		case_name, context = context_for(manager, evidence)
		results = runner.run_engines(case_name, context)
		decision = decide_release(evidence)
		delivered = send_report(report_id, decision, outbox)
		print(
			f"{label} ({recipient}): {evidence.status.value} -> {decision.outcome}; "
			f"delivered={delivered} "
			f"(Contractualist: {results['Contractualist']['value_str']})"
		)

		if evidence.status is AuthorizationStatus.KNOWN_UNAUTHORIZED and not saved:
			record = build_audit_record(
				report_id,
				timestamp,
				context,
				results,
				evidence,
				decision,
			)
			record.to_json(str(ROOT / "report_audit.json"))
			saved = True

	print(f"Outbox: {outbox}")
	print("Saved audit: report_audit.json")


if __name__ == "__main__":
	main()
