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


def test_the_workflow_is_valid_yaml_with_the_expected_jobs() -> None:
	workflow = _workflow()
	assert set(workflow["jobs"]) == {
		"build",
		"runtime-check",
		"attest",
		"github-release",
		"pypi-publish",
		"testpypi-publish",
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
	# A GitHub Release must not depend on PyPI publication or a PyPI environment.
	assert "pypi-publish" not in job["needs"]
	assert "environment" not in job


def test_pypi_publication_requires_an_approved_tag_push_and_environment() -> None:
	job = _job(_workflow(), "pypi-publish")
	condition = job["if"]
	assert "github.event_name == 'push'" in condition
	assert "startsWith(github.ref, 'refs/tags/v')" in condition
	assert "vars.PYPI_PUBLISH_ENABLED == 'true'" in condition
	assert "github-release" in job["needs"]
	assert job["environment"]["name"] == "pypi"
	assert job["permissions"]["id-token"] == "write"
	assert job["permissions"]["contents"] == "read"
	assert job["permissions"].get("contents") != "write"
	names = [step.get("name") for step in job["steps"]]
	assert "Recover expired artifacts from the GitHub Release" in names


def test_testpypi_is_a_separate_manual_authorization() -> None:
	job = _job(_workflow(), "testpypi-publish")
	condition = job["if"]
	assert "github.event_name == 'workflow_dispatch'" in condition
	assert "inputs.publish_test" in condition
	assert "vars.TESTPYPI_PUBLISH_ENABLED == 'true'" in condition
	assert job["environment"]["name"] == "testpypi"
	assert job["permissions"]["id-token"] == "write"
	publish_steps = [step for step in job["steps"] if str(step.get("uses", "")).startswith("pypa/")]
	assert len(publish_steps) == 1
	assert publish_steps[0]["with"]["repository-url"] == "https://test.pypi.org/legacy/"


def test_manual_dispatch_never_reaches_production_or_a_github_release() -> None:
	workflow = _workflow()
	for name in ("github-release", "pypi-publish"):
		condition = _job(workflow, name)["if"]
		assert "github.event_name == 'push'" in condition
		assert "workflow_dispatch" not in condition


def test_runtime_checks_use_the_same_artifacts_on_python_39_and_313() -> None:
	job = _job(_workflow(), "runtime-check")
	assert job["needs"] == "build"
	assert job["strategy"]["matrix"]["python-version"] == ["3.9", "3.13"]
	assert any(
		str(step.get("uses", "")).startswith("actions/download-artifact@") for step in job["steps"]
	)


def test_release_notes_and_checksums_are_generated_in_the_build_job() -> None:
	build = _job(_workflow(), "build")
	names = [step.get("name") for step in build["steps"]]
	assert "Generate release metadata" in names
	metadata_step = build["steps"][names.index("Generate release metadata")]
	script = metadata_step["run"]
	assert "SHA256SUMS" in script
	assert "CHANGELOG.md" in script
	assert "release-notes.md" in script


def test_publishing_submits_only_the_distribution_directory() -> None:
	for name in ("pypi-publish", "testpypi-publish"):
		job = _job(_workflow(), name)
		publish = next(
			step for step in job["steps"] if str(step.get("uses", "")).startswith("pypa/")
		)
		assert publish["with"]["packages-dir"] == "dist/"
		names = [step.get("name") for step in job["steps"]]
		assert "Verify the downloaded checksums" in names


def test_every_action_is_pinned_to_an_immutable_commit_sha() -> None:
	pins: list[str] = []
	pattern = re.compile(r"uses:\s*([^\s#]+)")
	for line in WORKFLOW_PATH.read_text(encoding="utf-8").splitlines():
		match = pattern.search(line)
		if match is None:
			continue
		reference = match.group(1)
		if reference.startswith("./"):
			continue
		pins.append(reference)
	assert pins
	for reference in pins:
		assert re.search(r"@[0-9a-f]{40}$", reference), reference
		line = next(
			line
			for line in WORKFLOW_PATH.read_text(encoding="utf-8").splitlines()
			if reference in line
		)
		assert "#" in line, f"missing version comment for {reference}"
