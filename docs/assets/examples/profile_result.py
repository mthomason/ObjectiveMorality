# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Evaluate a keyed case and build its status-aware profile-result document.

The document keeps each selected engine's readiness, determined verdict, or
undetermined status. An absent premise makes an engine undetermined; it is
never counted as a neutral verdict.
"""

from morals import (
	MoralEngineRunner,
	build_profile_result_document,
	load_bundled_document_case,
)

CASE_NAME = "trolley_incomplete"


def main() -> None:
	"""Evaluate one bundled document under a three-engine profile."""
	loaded = load_bundled_document_case(CASE_NAME)
	runner = MoralEngineRunner(select=["kantian", "ethics_of_care", "rawlsian"])
	result = runner.run_case(loaded.action, loaded.case)
	document = build_profile_result_document(result)

	print("Family:", document["document"], document["schema_version"])
	print("Case label:", document["case"]["name"])
	print("Action:", document["action"])
	for engine_id, readiness in document["case"]["readiness"].items():
		print(f"Ready ({engine_id}):", readiness["ready"])
	for engine_name, verdict in document["verdicts"].items():
		if verdict["status"] == "determined":
			print(f"{engine_name}: determined ({verdict['value']})")
		else:
			print(f"{engine_name}: undetermined (not a neutral verdict)")
	print("Checks run:", ", ".join(document["consistency_scope"]["checks_run"]) or "(none)")
	print("Checks skipped:", len(document["consistency_scope"]["checks_skipped"]))


if __name__ == "__main__":
	main()
