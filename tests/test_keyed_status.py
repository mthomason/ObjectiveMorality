# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Status identity must distinguish missing, constrained, and inapplicable."""

from morals.adapters.keyed import case_status, status_signature


def _undetermined(outcome: str, **keys: list[str]) -> dict[str, object]:
	return {
		"status": "undetermined",
		"outcome": outcome,
		"missing": keys.get("missing", []),
		"constrained": keys.get("constrained", []),
		"inapplicable": keys.get("inapplicable", []),
	}


def test_case_status_keeps_inapplicable_separate_from_missing() -> None:
	inapplicable = {"Rawlsian": _undetermined("inapplicable", inapplicable=["rawlsian.scope"])}
	missing = {"Rawlsian": _undetermined("missing", missing=["rawlsian.scope"])}
	constrained = {"Rawlsian": _undetermined("constrained", constrained=["rawlsian.scope"])}
	assert case_status(inapplicable) == "inapplicable"
	assert case_status(missing) == "undetermined"
	assert case_status(constrained) == "constrained"


def test_case_status_keeps_mixed_reasons_undetermined() -> None:
	verdicts = {
		"Kantian": _undetermined("missing", missing=["kantian.motive"]),
		"Rawlsian": _undetermined("inapplicable", inapplicable=["rawlsian.scope"]),
	}
	assert case_status(verdicts) == "undetermined"


def test_status_signature_changes_when_only_the_reason_changes() -> None:
	left = _undetermined("inapplicable", inapplicable=["rawlsian.scope"])
	right = _undetermined("missing", missing=["rawlsian.scope"])
	assert status_signature(left) != status_signature(right)


def test_status_signature_changes_when_a_constraint_becomes_missing() -> None:
	left = _undetermined("constrained", constrained=["kantian.motive"])
	right = _undetermined("missing", missing=["kantian.motive"])
	assert status_signature(left) != status_signature(right)
