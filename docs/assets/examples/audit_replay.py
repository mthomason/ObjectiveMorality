# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Build a keyed audit record, replay it, and detect an edited case.

Replay re-evaluates the stored keyed case under the recorded profile. A fresh
record reproduces exactly; editing one premise changes the recorded and
re-evaluated verdicts, so the replay reports a semantic mismatch.
"""

import json
import tempfile
from pathlib import Path

from morals import (
	MoralEngineRunner,
	build_keyed_audit_record,
	load_bundled_document_case,
	replay_keyed_audit_file,
)

CASE_NAME = "rossian_judgment_required"


def main() -> None:
	"""Record one evaluation, replay it, then replay an edited copy."""
	loaded = load_bundled_document_case(CASE_NAME)
	runner = MoralEngineRunner(select=["rossian"])
	result = runner.run_case(loaded.action, loaded.case)
	record = build_keyed_audit_record(
		"AUDIT-001",
		"2026-12-06T00:00:00Z",
		loaded,
		result,
	)

	with tempfile.TemporaryDirectory() as temporary_directory:
		directory = Path(temporary_directory)
		original = directory / "report_audit.json"
		record.to_json(str(original))

		fresh = replay_keyed_audit_file(str(original))
		print("Recorded engine version:", record.engine_version)
		print("Recorded profile:", ", ".join(record.profile.engine_ids))
		print("Fresh status match:", fresh.status_match)
		print("Fresh verdicts match:", fresh.verdicts_match)
		print("Fresh strict match:", fresh.strict_match)

		edited_document = json.loads(original.read_text(encoding="utf-8"))
		premises = edited_document["case"]["premises"]
		premises["duty_assessment.duties_violated"] = {"value": []}
		premises["rossian.violated_degrees"] = {"value": {}}
		edited = directory / "edited_audit.json"
		edited.write_text(json.dumps(edited_document), encoding="utf-8")

		tampered = replay_keyed_audit_file(str(edited))
		print("Edited status match:", tampered.status_match)
		print("Edited verdicts match:", tampered.verdicts_match)
		print("Edited semantic match:", tampered.semantic_match)
		print("Differences:", len(tampered.differences))
		print("Scope: replay is reproducibility, not authentication.")


if __name__ == "__main__":
	main()
