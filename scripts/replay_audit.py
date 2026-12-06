# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Replay a saved audit record and report whether it reproduces itself."""

import argparse
from pathlib import Path
from typing import Optional

from morals.guardrail import replay_audit_file


def main(argv: Optional[list[str]] = None) -> int:
	"""Replay one audit file; exit 0 only when verdicts and decision match."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("path", type=Path, help="Path to a saved audit JSON file.")
	args = parser.parse_args(argv)

	report = replay_audit_file(str(args.path))
	print(f"Verdicts match: {report.verdicts_match}")
	print(f"Decision match: {report.decision_match}")
	print(f"Engine revision matches: {report.revision_matches}")
	for difference in report.differences:
		print(f"  - {difference}")
	return 0 if report.verdicts_match and report.decision_match else 1


if __name__ == "__main__":
	raise SystemExit(main())
