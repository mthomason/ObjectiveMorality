# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""The current canonical verdict gate over every public keyed case."""

import json
from pathlib import Path

from morals import (
	BUNDLED_DOCUMENT_CASES,
	DecisionStatus,
	MoralEngineRunner,
	load_bundled_document_case,
)

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "canonical_keyed_profile.json"


def test_every_public_keyed_case_matches_the_canonical_profile_fixture() -> None:
	"""A deliberate rule change must update this fixture and explain why."""
	fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
	assert tuple(fixture) == BUNDLED_DOCUMENT_CASES
	runner = MoralEngineRunner()
	for name, expected in fixture.items():
		loaded = load_bundled_document_case(name)
		result = runner.run_case(loaded.action, loaded.case)
		determined = {}
		undetermined = []
		statuses = {}
		for decision in result.decisions:
			assert decision.judgment_status is not None
			statuses[decision.engine_id] = decision.judgment_status.value
			if decision.status is DecisionStatus.DETERMINED:
				assert decision.value is not None
				determined[decision.engine_id] = decision.value.name
			else:
				undetermined.append(decision.engine_id)
		assert determined == expected["determined"], name
		assert undetermined == expected["undetermined"], name
		assert statuses == expected["judgment_statuses"], name
