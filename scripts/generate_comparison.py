# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Refresh the Jekyll data used in the homepage trolley comparison.

The homepage comparison now runs on the bundled keyed 0.8 case documents, not
on the retired complete-context cases. The two documents supply the same
premise keys for the same traditions, so a row is a difference between the
cases rather than a difference in what was assessed.
"""

import json
from pathlib import Path

from morals import DecisionStatus, MoralEngineRunner, load_bundled_document_case

# The traditions shown on the homepage. They are all determined for both
# documents except the Rawlsian engine, which correctly reports scope
# inapplicability for an individual act. Keeping it visible teaches that
# "not applicable" is not a neutral verdict.
TROLLEY_ENGINE_IDS = (
	"kantian",
	"utilitarian",
	"aristotelian",
	"contractualist",
	"rossian",
	"ethics_of_care",
	"rawlsian",
	"buddhist",
	"confucian",
	"mohist",
	"natural_law",
	"stoic",
	"ubuntu",
)

TROLLEY_DOCUMENTS = {
	"lever": "trolley_multitradition",
	"bridge": "trolley_bridge_multitradition",
}


def _homepage_label(decision: object) -> str:
	"""Return the reader-facing cell for one decision.

	A determined verdict keeps the tradition's wording. An engine whose
	premises are inapplicable says so, and an engine whose premises are merely
	absent says undetermined; neither is turned into a neutral verdict.
	"""
	status = getattr(decision, "status")
	if status is DecisionStatus.DETERMINED:
		value = getattr(decision, "value")
		return str(value).replace("_", " ")
	if getattr(decision, "inapplicable"):
		return "Not applicable"
	return "Undetermined"


def build_trolley_rows() -> dict[str, dict[str, str]]:
	"""Return each homepage engine's judgment for the lever and bridge cases."""
	runner = MoralEngineRunner(select=list(TROLLEY_ENGINE_IDS))
	rows: dict[str, dict[str, str]] = {}
	for column, document_name in TROLLEY_DOCUMENTS.items():
		loaded = load_bundled_document_case(document_name)
		result = runner.run_case(loaded.action, loaded.case)
		for decision in result.decisions:
			rows.setdefault(decision.display_name, {})[column] = _homepage_label(decision)
	return rows


def write_trolley_rows(root: Path, rows: dict[str, dict[str, str]]) -> None:
	"""Write the homepage comparison data as stable JSON."""
	output = root / "docs/_data/trolley.json"
	output.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")


def main() -> None:
	root = Path(__file__).resolve().parents[1]
	write_trolley_rows(root, build_trolley_rows())


if __name__ == "__main__":
	main()
