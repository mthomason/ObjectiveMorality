# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Replay a saved audit record and report every required comparison."""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from morals import AuditRecord, replay_audit
from morals.application.guardrail import (
	AUDIT_KEYED_SCHEMA_VERSION,
	KeyedAuditRecord,
	KeyedReplayReport,
	replay_keyed_audit,
)


def _print_keyed_report(report: KeyedReplayReport) -> None:
	"""Print the keyed replay comparison fields."""
	print(f"Statuses match: {report.status_match}")
	print(f"Verdicts match: {report.verdicts_match}")
	print(f"Case matches: {report.case_matches}")
	print(f"Profile matches: {report.profile_match}")
	print(f"Contract identities match: {report.contract_identities_match}")
	print(f"Revision metadata matches: {report.revision_metadata_matches}")
	print(f"Premise contract version matches: {report.premise_contract_version_matches}")
	print(f"Explanation identity matches: {report.explanation_identity_matches}")
	print(f"Package version matches: {report.package_version_matches}")
	print(f"Engine revision matches: {report.engine_revision_matches}")
	print(f"Metadata match: {report.metadata_match}")
	print(f"Semantic match: {report.semantic_match}")
	print(f"Exact match: {report.exact_match}")
	print(f"Rules changed: {report.rules_changed}")
	if report.differences:
		print("Differences:")
		for difference in report.differences:
			print(f"  - {difference}")
	else:
		print("Differences: none")


def main(argv: Optional[list[str]] = None) -> int:
	"""Replay one audit file; exit 0 only on an exact or opted-in match."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("path", type=Path, help="Path to a saved audit JSON file.")
	parser.add_argument(
		"--allow-semantic-match",
		action="store_true",
		help="Accept a semantic match with metadata drift and print a warning.",
	)
	args = parser.parse_args(argv)

	try:
		data = json.loads(args.path.read_text(encoding="utf-8"))
	except (OSError, ValueError) as error:
		sys.stderr.write(f"error: could not read {args.path}: {error}\n")
		return 1

	try:
		if (
			isinstance(data, dict)
			and data.get("schema_version") == AUDIT_KEYED_SCHEMA_VERSION
			and data.get("document") == "keyed-audit"
		):
			keyed_report = replay_keyed_audit(KeyedAuditRecord.from_dict(data))
			_print_keyed_report(keyed_report)
			if keyed_report.exact_match:
				return 0
			if args.allow_semantic_match and keyed_report.semantic_match:
				sys.stderr.write(
					"warning: semantic match only; the rules or metadata drifted "
					"from the record. This is not an exact reproduction.\n"
				)
				return 0
			return 1
		report = replay_audit(AuditRecord.from_dict(data))
	except (
		OSError,
		ValueError,
		KeyError,
		TypeError,
		ArithmeticError,
		RecursionError,
	) as error:
		sys.stderr.write(f"error: could not replay {args.path}: {error}\n")
		return 1

	print(f"Evaluation era: {report.evaluation_era}")
	print(f"Verdicts match: {report.verdicts_match}")
	print(f"Decision match: {report.decision_match}")
	print(f"Profile match: {report.profile_match}")
	print(f"Contract identities match: {report.contract_identities_match}")
	print(f"Revision metadata matches: {report.revision_metadata_matches}")
	print(f"Premise contract version matches: {report.premise_contract_version_matches}")
	print(f"Package version matches: {report.package_version_matches}")
	print(f"Engine revision matches: {report.engine_revision_matches}")
	print(f"Policy version matches: {report.policy_version_matches}")
	print(f"Metadata match: {report.metadata_match}")
	print(f"Semantic match: {report.semantic_match}")
	print(f"Strict match: {report.strict_match}")
	if report.differences:
		print("Differences:")
		for difference in report.differences:
			print(f"  - {difference}")
	else:
		print("Differences: none")
	if report.all_match:
		return 0
	if args.allow_semantic_match and report.semantic_match:
		sys.stderr.write(
			"warning: semantic match only; package version, source revision, or "
			"contract metadata has drifted from the record.\n"
		)
		return 0
	return 1


if __name__ == "__main__":
	raise SystemExit(main())
