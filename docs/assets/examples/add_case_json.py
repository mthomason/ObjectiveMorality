# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Load a complete case from JSON and run it without constructing it in Python."""

from pathlib import Path

from morals import MoralEngineRunner, context_from_json

ROOT = Path(__file__).resolve().parent


def main() -> None:
	"""Load ``full_case.json`` and print the Rossian verdict."""
	case = context_from_json(ROOT / "full_case.json")
	results = MoralEngineRunner().run_engines("full_case_json", case)
	print("Rossian:", results["Rossian"]["value_str"], f"({results['Rossian']['core'].name})")


if __name__ == "__main__":
	main()
