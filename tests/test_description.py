# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Pin the one model that reads the action description."""

from morals.moral_context import Consequences, MoralContext
from morals.moral_engine import MoralEngineRunner


def _care_verdict(action_description: str) -> str:
	context = MoralContext(
		action_description=action_description,
		consequences=Consequences(net_flourishing=2),
	)
	return MoralEngineRunner().run_engines("description_probe", context)["Ethics of Care"][
		"value_str"
	]


def test_ethics_of_care_reads_care_keywords_in_the_description() -> None:
	assert _care_verdict("I carried the boxes.") == "Neutral"
	assert _care_verdict("I helped carry the boxes.") == "Caring"
