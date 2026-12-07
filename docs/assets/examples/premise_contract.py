# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Build a partial assessment and compose engine contracts."""

from morals import (
	AssessedCase,
	Assessment,
	assessment_document_from_case,
	builtin_engine_contract,
	compose_engine_contracts,
)

case = AssessedCase.from_entries(
	"trust_loss",
	{
		"cooperative_outcome.societal_trust_change": Assessment.exact(-2),
		"trust_impact.breach": Assessment.inapplicable("The scenario has no relationship context."),
	},
)

profile = compose_engine_contracts(
	[
		builtin_engine_contract("contractualist"),
		builtin_engine_contract("rawlsian"),
	]
)

print("Assessed:", ", ".join(case.assessed_keys()))
print("Profile:", ", ".join(profile.engine_ids))
for premise in profile.premises:
	print(
		"Premise:",
		premise.definition.key,
		"| required by:",
		", ".join(premise.required_by),
	)
document = assessment_document_from_case(case)
print("Document:", document["format"], "version", document["version"])
print("Premises in document:", len(document["premises"]))
