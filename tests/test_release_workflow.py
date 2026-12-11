# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Contract checks for the release workflow and its authorization conditions."""

import re
from pathlib import Path
from typing import Any, cast

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_PATH = ROOT / ".github" / "workflows" / "release.yml"


def _workflow() -> dict[str, Any]:
	return cast(dict[str, Any], yaml.safe_load(WORKFLOW_PATH.read_text(encoding="utf-8")))


def _triggers(workflow: dict[str, Any]) -> dict[str, Any]:
	# PyYAML resolves the bare key ``on`` to boolean True under YAML 1.1 rules.
	if "on" in workflow:
		return cast(dict[str, Any], workflow["on"])
	untyped = cast(dict[Any, Any], workflow)
	return cast(dict[str, Any], untyped[True])


def _job(workflow: dict[str, Any], name: str) -> dict[str, Any]:
	return cast(dict[str, Any], workflow["jobs"][name])


def _step_names(job: dict[str, Any]) -> list[str]:
	return [str(step.get("name")) for step in job["steps"]]


def _pinned_actions(path: Path) -> list[str]:
	references: list[str] = []
	for line in path.read_text(encoding="utf-8").splitlines():
		match = re.search(r"uses:\s*([^\s#]+)", line)
		if match is None:
			continue
		reference = match.group(1)
		if not reference.startswith("./"):
			references.append(reference)
	assert references
	return references


def test_the_workflow_is_valid_yaml_with_the_expected_jobs() -> None:
	workflow = _workflow()
	assert set(workflow["jobs"]) == {
		"build",
		"runtime-check",
		"attest",
		"github-release",
	}


def test_triggers_cover_tag_push_pull_requests_and_manual_dispatch() -> None:
	triggers = _triggers(_workflow())
	assert "pull_request" in triggers
	assert "workflow_dispatch" in triggers
	push = cast(dict[str, Any], triggers["push"])
	assert push["branches"] == ["main"]
	assert push["tags"] == ["v*"]


def test_the_workflow_defaults_to_read_only_contents() -> None:
	workflow = _workflow()
	assert workflow["permissions"] == {"contents": "read"}


def test_the_build_job_has_full_history_and_no_write_permissions() -> None:
	build = _job(_workflow(), "build")
	assert build["permissions"] == {"contents": "read"}
	checkout = next(
		step for step in build["steps"] if str(step.get("uses", "")).startswith("actions/checkout@")
	)
	assert checkout["with"]["fetch-depth"] == 0
	assert any(
		step.get("uses", "").startswith("actions/upload-artifact@") for step in build["steps"]
	)


def test_attestation_is_limited_to_tag_and_manual_release_builds() -> None:
	condition = _job(_workflow(), "attest")["if"]
	assert "startsWith(github.ref, 'refs/tags/v')" in condition
	assert "workflow_dispatch" in condition
	assert "pull_request" not in condition
	permissions = _job(_workflow(), "attest")["permissions"]
	assert permissions["id-token"] == "write"
	assert permissions["attestations"] == "write"


def test_the_github_release_requires_an_approved_tag_push() -> None:
	job = _job(_workflow(), "github-release")
	assert job["if"] == "github.event_name == 'push' && startsWith(github.ref, 'refs/tags/v')"
	assert job["permissions"] == {"actions": "read", "contents": "write"}
	assert "id-token" not in job["permissions"]
	assert "environment" not in job


def test_the_github_release_is_created_as_a_draft_then_published() -> None:
	job = _job(_workflow(), "github-release")
	draft = next(
		step
		for step in job["steps"]
		if str(step.get("uses", "")).startswith("softprops/action-gh-release@")
	)
	assert draft["with"]["draft"] is True
	names = _step_names(job)
	assert "Publish the GitHub Release" in names
	publish = job["steps"][names.index("Publish the GitHub Release")]
	assert "gh release edit" in publish["run"]
	assert "--draft=false" in publish["run"]


def test_the_release_workflow_does_not_publish_to_a_package_index() -> None:
	text = WORKFLOW_PATH.read_text(encoding="utf-8")
	assert "gh-action-pypi-publish" not in text
	assert "PYPI_PUBLISH_ENABLED" not in text


def test_runtime_checks_use_the_same_artifacts_on_the_minimum_and_current_python() -> None:
	job = _job(_workflow(), "runtime-check")
	assert job["needs"] == "build"
	assert job["strategy"]["matrix"]["python-version"] == ["3.11", "3.15"]
	assert any(
		str(step.get("uses", "")).startswith("actions/download-artifact@") for step in job["steps"]
	)
	assert any(step.get("name") == "Download the historical audit fixture" for step in job["steps"])
	build = _job(_workflow(), "build")
	assert any(step.get("name") == "Upload historical audit fixture" for step in build["steps"])
	runtime = next(
		step
		for step in job["steps"]
		if step.get("name") == "Install and exercise each format outside the repository"
	)
	script = runtime["run"]
	for command in (
		"demo run analyze validate schema replay engines requirements cases new compare sweep batch",
		"run --case trolley_multitradition",
		"run --case trolley_switch",
		"validate --case trolley_multitradition",
		"validate --case trolley_switch",
		"schema --document-format complete",
		"engines -f json",
		"requirements -f json",
		"requirements --engine rawlsian",
		"cases -f json",
		"new --case trolley_multitradition",
		"new --case trolley_switch -o",
		"compare --case trolley_switch --case trolley_fat_man",
		'compare "$work_dir/keyed_switch.json" "$work_dir/keyed_fat_man.json"',
		'compare "$work_dir/keyed_multitradition.json" "$work_dir/keyed_bridge.json"',
		"sweep --case trolley_multitradition --premise kantian.maxim_fails_conception",
		"batch --bundled -f json",
		"batch --case trolley_switch --engine ethics_of_care",
		"analyze --case trolley_multitradition --engine kantian",
		"--preset research",
		"build_keyed_audit_record",
		"keyed_audit.json",
		"report_audit_v0.5.0.json",
		"report_audit_v0.6.0.json",
		"--allow-semantic-match",
		"semantic_match",
		"run_case",
		"EvaluationReport",
		"load_bundled_document_case",
		"build_keyed_comparison_document",
		"build_keyed_sweep_document",
		"build_keyed_batch_document",
	):
		assert command in script
	# The retired 0.7 complete-context interfaces are not restored for smoke tests.
	for retired in (
		"run_engines",
		"AssessedCase.from_entries",
		"build_audit_record(",
		"cooperative_outcome.societal_trust_change",
		"universalized_result.self_collapse",
		"objective-morality-assessment",
	):
		assert retired not in script


def test_release_notes_and_checksums_are_generated_in_the_build_job() -> None:
	build = _job(_workflow(), "build")
	names = _step_names(build)
	assert "Generate release metadata" in names
	metadata_step = build["steps"][names.index("Generate release metadata")]
	script = metadata_step["run"]
	assert "SHA256SUMS" in script
	assert "CHANGELOG.md" in script
	assert "release-notes.md" in script


def test_the_github_release_action_is_pinned_to_its_commit() -> None:
	text = WORKFLOW_PATH.read_text(encoding="utf-8")
	assert "softprops/action-gh-release@88b783939ccdbabad21b9a37510aed7fad5f2e60" in text
	# bf086dae... is the annotated tag object, not the implementation commit.
	assert "softprops/action-gh-release@bf086daee56da7ada83549cda7cd1bdfa0780815" not in text


def test_every_action_is_pinned_to_an_immutable_commit_sha() -> None:
	for reference in _pinned_actions(WORKFLOW_PATH):
		assert re.search(r"@[0-9a-f]{40}$", reference), reference
		line = next(
			line
			for line in WORKFLOW_PATH.read_text(encoding="utf-8").splitlines()
			if reference in line
		)
		assert "#" in line, f"missing version comment for {reference}"


def test_release_workflow_requires_the_labelled_experimental_preset() -> None:
	"""The preset is a shipped research capability, not a retirement check.

	The step runs the installed CLI and asserts the document's strategy and
	provenance note; a string-only assertion would not catch a silent removal
	of the semantic check.
	"""
	script = WORKFLOW_PATH.read_text(encoding="utf-8")
	assert "--preset research" in script
	assert "Experimental research preset" in script
	assert 'document["domain"]["strategies"] == ["experimental_preset"]' in script
	assert "retired research preset unexpectedly succeeded" not in script
	# The unsupported-analysis refusal must assert the engine the command selects.
	assert "analyze --case rawlsian_out_of_scope --engine rawlsian --preset research" in script
	assert 'document["engines"]}["rawlsian"]' in script


def test_release_workflow_asserts_the_current_document_schemas() -> None:
	"""The smoke checks pin the shipped document families, not an old schema.

	The keyed documents are schema 4, the evaluation report is schema 2, and
	the sufficiency document is schema 2; a stale literal would fail only
	after the artifacts were built.
	"""
	script = WORKFLOW_PATH.read_text(encoding="utf-8")
	assert '"schema_version"] == "3"' not in script
	assert script.count('"schema_version"] == "4"') >= 3
	assert 'report["schema_version"] == REPORT_SCHEMA_VERSION' in script
	assert 'evaluation["schema_version"] == REPORT_SCHEMA_VERSION' in script
	assert 'document["schema_version"] == "2"' in script
	assert 'document["schema_version"] == "1"' not in script
	assert 'document["strict_determination"]["computational_satisfied"]' in script
