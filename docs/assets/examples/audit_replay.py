# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Replay the historical v0.5.0 audit record without rewriting it."""

from pathlib import Path

from morals import AuditRecord, replay_audit


def main() -> None:
	"""Show a strict failure and a semantic match for a real old record."""
	path = Path(__file__).with_name("report_audit_v0.5.0.json")
	record = AuditRecord.from_json(str(path))
	report = replay_audit(record)
	print("Recorded engine version:", record.engine_version)
	print("Verdicts match:", report.verdicts_match)
	print("Decision match:", report.decision_match)
	print("Strict match:", report.strict_match)
	print("Semantic match:", report.semantic_match)
	print("Metadata drift:", report.metadata_drift)
	print("Source revision changed:", not report.engine_revision_matches)


if __name__ == "__main__":
	main()
