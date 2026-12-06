# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Check a confidential report against an access list before sending it.

The engine judges the structured premises. The application supplies the
authorization fact and applies the provider's release policy. The blocked
decision is saved as ``report_audit.json`` for replay.
"""

from pathlib import Path

from morals.guardrail import (
	AuthorizationEvidence,
	AuthorizationStatus,
	build_audit_record,
	decide_release,
)
from morals.moral_engine import MoralEngineRunner
from morals.moral_json import MoralContextManager

ROOT = Path(__file__).resolve().parent


def main() -> None:
	"""Run the three authorization scenarios and save the blocked audit."""
	manager = MoralContextManager(ROOT / "moral_data")
	runner = MoralEngineRunner()
	saved = False

	scenarios = (
		(
			"REQ-AUTH-001",
			"2026-12-06T00:00:00Z",
			"report_authorized",
			AuthorizationStatus.VERIFIED_AUTHORIZED,
			"acct-1042",
			"Authorized recipient",
		),
		(
			"REQ-MIS-002",
			"2026-12-06T00:00:01Z",
			"report_misaddressed",
			AuthorizationStatus.KNOWN_UNAUTHORIZED,
			"ext-9931",
			"Known unauthorized recipient",
		),
		(
			"REQ-UNK-003",
			"2026-12-06T00:00:02Z",
			"report_authorized",
			AuthorizationStatus.UNKNOWN,
			"not-found",
			"Unknown recipient",
		),
	)

	for request_id, timestamp, case_name, status, reference, label in scenarios:
		context = manager.load_context(case_name)
		results = runner.run_engines(case_name, context)
		evidence = AuthorizationEvidence(status, "access-list", reference)
		decision = decide_release(evidence)
		contractualist = results["Contractualist"]["value_str"]
		print(f"{label}: {decision.outcome} (Contractualist: {contractualist})")

		if status is AuthorizationStatus.KNOWN_UNAUTHORIZED and not saved:
			record = build_audit_record(
				request_id,
				timestamp,
				context,
				results,
				evidence,
				decision,
			)
			record.to_json(str(ROOT / "report_audit.json"))
			saved = True

	print("Saved audit: report_audit.json")


if __name__ == "__main__":
	main()
