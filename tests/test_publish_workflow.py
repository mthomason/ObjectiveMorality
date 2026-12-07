# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Contract checks for the deferred publication workflow."""

import re
from pathlib import Path
from typing import Any, cast

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_PATH = ROOT / ".github" / "workflows" / "publish.yml"


def _workflow() -> dict[str, Any]:
	return cast(dict[str, Any], yaml.safe_load(WORKFLOW_PATH.read_text(encoding="utf-8")))


def _triggers(workflow: dict[str, Any]) -> dict[str, Any]:
	if "on" in workflow:
		return cast(dict[str, Any], workflow["on"])
	untyped = cast(dict[Any, Any], workflow)
	return cast(dict[str, Any], untyped[True])


def _job(workflow: dict[str, Any], name: str) -> dict[str, Any]:
	return cast(dict[str, Any], workflow["jobs"][name])


def _step(job: dict[str, Any], name: str) -> dict[str, Any]:
	return cast(dict[str, Any], next(step for step in job["steps"] if step.get("name") == name))


def _step_names(job: dict[str, Any]) -> list[str]:
	return [str(step.get("name")) for step in job["steps"]]


def test_the_workflow_is_manual_only_and_has_the_expected_jobs() -> None:
	workflow = _workflow()
	triggers = _triggers(workflow)
	assert list(triggers) == ["workflow_dispatch"]
	assert set(workflow["jobs"]) == {"verify", "publish-testpypi", "publish-pypi"}


def test_the_inputs_require_a_tag_and_default_to_testpypi() -> None:
	inputs = _triggers(_workflow())["workflow_dispatch"]["inputs"]
	assert inputs["tag"]["required"] is True
	assert inputs["tag"]["type"] == "string"
	assert inputs["index"]["type"] == "choice"
	assert inputs["index"]["options"] == ["testpypi", "pypi"]
	assert inputs["index"]["default"] == "testpypi"


def test_the_workflow_defaults_to_read_only_contents() -> None:
	assert _workflow()["permissions"] == {"contents": "read"}


def test_the_verify_job_is_unprivileged() -> None:
	job = _job(_workflow(), "verify")
	assert job["permissions"] == {"actions": "read", "contents": "read"}
	assert "id-token" not in job["permissions"]


def test_the_verify_job_requires_an_approved_release_or_recovery_tag() -> None:
	job = _job(_workflow(), "verify")
	script = _step(job, "Validate the tag and dispatch ref")["run"]
	assert "refs/tags/${TAG}" in script
	assert "publish-workflow-${TAG#v}" in script
	assert "GITHUB_REF" in script
	checkout = _step(job, "Checkout the tagged source")
	assert checkout["with"]["ref"] == "${{ inputs.tag }}"
	assert checkout["with"]["fetch-depth"] == 0
	confirm = _step(job, "Confirm the release tag is on main")["run"]
	assert "release_commit" in confirm
	assert "merge-base --is-ancestor" in confirm
	assert "GITHUB_STEP_SUMMARY" in confirm


def test_the_publishing_workflow_revision_is_distinct_from_the_release_source() -> None:
	job = _job(_workflow(), "verify")
	provenance = _step(job, "Verify build provenance")["run"]
	assert 'source_digest="$(git rev-parse HEAD)"' in provenance
	assert "refs/tags/$TAG" in provenance
	summary = _step(job, "Confirm the release tag is on main")["run"]
	assert "Publishing workflow revision" in summary
	assert "Distribution source revision" in summary


def test_the_publishing_action_is_pinned_to_its_commit() -> None:
	text = WORKFLOW_PATH.read_text(encoding="utf-8")
	assert "pypa/gh-action-pypi-publish@7245906fb61fa33a13554f9d5fb856fe61758086" in text
	# The annotated tag object has no container image and must not be used.
	assert "aef6c9b6e301dc803e1bc9133e9ce67ae9b0906b" not in text


def test_assets_are_downloaded_from_the_existing_release() -> None:
	script = _step(_job(_workflow(), "verify"), "Download the release assets")["run"]
	assert "gh release download" in script
	assert "--pattern '*.whl'" in script
	assert "--pattern '*.tar.gz'" in script
	assert "--pattern 'SHA256SUMS'" in script


def test_provenance_is_verified_against_the_release_workflow_and_tag() -> None:
	script = _step(_job(_workflow(), "verify"), "Verify build provenance")["run"]
	assert "gh attestation verify" in script
	assert "release.yml" in script
	assert "--source-ref" in script
	assert "--source-digest" in script
	assert "--signer-workflow" in script


def test_immutable_release_attestations_are_checked_when_enabled() -> None:
	script = _step(
		_job(_workflow(), "verify"), "Verify immutable-release attestations when enabled"
	)["run"]
	assert "isImmutable" in script
	assert "gh release verify" in script
	assert "gh release verify-asset" in script


def test_the_release_is_validated_before_selection() -> None:
	job = _job(_workflow(), "verify")
	assert "sha256sum --check --strict" in _step(job, "Verify the release checksums")["run"]
	identity = _step(job, "Validate the distribution identity")["run"]
	assert "scripts.check_release --version" in identity
	assert "scripts.check_release --check-dist" in identity


def test_only_missing_distributions_are_selected_and_checksummed() -> None:
	job = _job(_workflow(), "verify")
	select = _step(job, "Select only the missing distributions")
	assert select["id"] == "select"
	script = select["run"]
	assert "scripts.select_unpublished" in script
	assert "SELECTED-SHA256SUMS" in script
	assert "has_files=true" in script
	assert "has_files=false" in script
	assert job["outputs"]["has_files"] == "${{ steps.select.outputs.has_files }}"


def test_the_selected_assets_and_checksums_are_uploaded() -> None:
	job = _job(_workflow(), "verify")
	names = _step_names(job)
	assert "Upload the selected distributions" in names
	assert "Upload the selected checksums" in names
	for name in ("Upload the selected distributions", "Upload the selected checksums"):
		assert _step(job, name)["if"] == "steps.select.outputs.has_files == 'true'"


def test_testpypi_publication_is_separately_authorized() -> None:
	job = _job(_workflow(), "publish-testpypi")
	condition = job["if"]
	assert "inputs.index == 'testpypi'" in condition
	assert "vars.TESTPYPI_PUBLISH_ENABLED == 'true'" in condition
	assert "needs.verify.outputs.has_files == 'true'" in condition
	assert job["environment"]["name"] == "testpypi"
	assert job["permissions"]["id-token"] == "write"
	publish = _step(job, "Publish the verified distributions to TestPyPI")
	assert publish["with"]["packages-dir"] == "to-publish/"
	assert publish["with"]["repository-url"] == "https://test.pypi.org/legacy/"


def test_pypi_publication_is_separately_authorized() -> None:
	job = _job(_workflow(), "publish-pypi")
	condition = job["if"]
	assert "inputs.index == 'pypi'" in condition
	assert "vars.PYPI_PUBLISH_ENABLED == 'true'" in condition
	assert "needs.verify.outputs.has_files == 'true'" in condition
	assert job["environment"]["name"] == "pypi"
	assert job["permissions"]["id-token"] == "write"
	publish = _step(job, "Publish the verified distributions to PyPI")
	assert publish["with"]["packages-dir"] == "to-publish/"
	assert "repository-url" not in publish["with"]


def test_the_publish_jobs_run_no_repository_code_and_create_no_release() -> None:
	for name in ("publish-testpypi", "publish-pypi"):
		job = _job(_workflow(), name)
		for step in job["steps"]:
			assert not str(step.get("uses", "")).startswith("softprops/action-gh-release@")
			assert "scripts." not in str(step.get("run", ""))
		assert not any(
			str(step.get("uses", "")).startswith("actions/checkout@") for step in job["steps"]
		)


def test_every_action_is_pinned_to_an_immutable_commit_sha() -> None:
	references: list[str] = []
	for line in WORKFLOW_PATH.read_text(encoding="utf-8").splitlines():
		match = re.search(r"uses:\s*([^\s#]+)", line)
		if match is not None and not match.group(1).startswith("./"):
			references.append(match.group(1))
	assert references
	for reference in references:
		assert re.search(r"@[0-9a-f]{40}$", reference), reference
		line = next(
			line
			for line in WORKFLOW_PATH.read_text(encoding="utf-8").splitlines()
			if reference in line
		)
		assert "#" in line, f"missing version comment for {reference}"
