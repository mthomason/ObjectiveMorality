# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Replay a saved audit record and report every required comparison."""

import argparse
from pathlib import Path
from typing import Optional

from morals.guardrail import replay_audit_file


def main(argv: Optional[list[str]] = None) -> int:
	"""Replay one audit file; exit 0 only when every comparison matches."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("path", type=Path, help="Path to a saved audit JSON file.")
	args = parser.parse_args(argv)

	report = replay_audit_file(str(args.path))
	print(f"Verdicts match: {report.verdicts_match}")
	print(f"Decision match: {report.decision_match}")
	print(f"Package version matches: {report.package_version_matches}")
	print(f"Engine revision matches: {report.engine_revision_matches}")
	print(f"Policy version matches: {report.policy_version_matches}")
	if report.differences:
		print("Differences:")
		for difference in report.differences:
			print(f"  - {difference}")
	else:
		print("Differences: none")
	return 0 if report.all_match else 1


if __name__ == "__main__":
	raise SystemExit(main())
