# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Evaluate a partial assessment and build its profile-result document."""

from morals import (
	AssessedCase,
	Assessment,
	MoralEngineRunner,
	build_profile_result_document,
)

case = AssessedCase.from_entries(
	"mixed",
	{
		"universalized_result.self_collapse": Assessment.exact(False),
		"universalized_result.contradiction_in_will": Assessment.exact(True),
		"cooperative_outcome.societal_trust_change": Assessment.exact(-2),
	},
)
runner = MoralEngineRunner(select=["kantian", "ethics_of_care", "rawlsian"])
result = runner.run_case("withdraw support", case)
document = build_profile_result_document(result)

print("Family:", document["document"], document["schema_version"])
print("Case label:", document["case"]["name"])
print("Action:", document["action"])
for engine_name, entry in document["verdicts"].items():
	print(f"{engine_name}: {entry['status']}")
print(
	"Ethics of Care still needs:",
	", ".join(document["case"]["readiness"]["ethics_of_care"]["missing"]),
)
print("Checks run:", ", ".join(document["consistency_scope"]["checks_run"]) or "(none)")
print("Checks skipped:", len(document["consistency_scope"]["checks_skipped"]))
