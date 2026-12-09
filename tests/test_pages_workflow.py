# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Contract checks for the versioned documentation deployment workflow."""

import re
from pathlib import Path
from typing import Any, cast

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_PATH = ROOT / ".github" / "workflows" / "pages.yml"


def _workflow() -> dict[str, Any]:
	return cast(dict[str, Any], yaml.safe_load(WORKFLOW_PATH.read_text(encoding="utf-8")))


def _triggers(workflow: dict[str, Any]) -> dict[str, Any]:
	if "on" in workflow:
		return cast(dict[str, Any], workflow["on"])
	untyped = cast(dict[Any, Any], workflow)
	return cast(dict[str, Any], untyped[True])


def test_the_workflow_deploys_on_main_and_manual_dispatch_only() -> None:
	triggers = _triggers(_workflow())
	assert set(triggers) == {"push", "workflow_dispatch"}
	push = cast(dict[str, Any], triggers["push"])
	assert push["branches"] == ["main"]
	assert "tags" not in push
	assert "docs/**" in push["paths"]
	assert "scripts/**" in push["paths"]


def test_top_level_permissions_are_read_only() -> None:
	assert _workflow()["permissions"] == {"contents": "read"}


def test_deployments_are_serialized_and_never_cancelled() -> None:
	concurrency = _workflow()["concurrency"]
	assert concurrency == {"group": "pages", "cancel-in-progress": False}


def test_the_deploy_job_is_inert_until_the_cutover_variable_is_set() -> None:
	job = _workflow()["jobs"]["deploy"]
	assert job["if"] == ("vars.PAGES_DEPLOY_ENABLED == 'true' && github.ref == 'refs/heads/main'")


def test_the_deploy_job_has_pages_write_and_artifact_read_permissions() -> None:
	job = _workflow()["jobs"]["deploy"]
	assert job["permissions"] == {
		"contents": "read",
		"actions": "read",
		"pages": "write",
		"id-token": "write",
	}
	assert job["environment"]["name"] == "github-pages"


def test_every_action_is_pinned_to_a_commit() -> None:
	references = re.findall(r"uses:\s*([^\s#]+)", WORKFLOW_PATH.read_text(encoding="utf-8"))
	assert references
	for reference in references:
		assert re.fullmatch(r"[^@]+@[0-9a-f]{40}", reference), reference


def test_the_build_step_runs_the_versioned_checks() -> None:
	job = _workflow()["jobs"]["deploy"]
	commands = "\n".join(str(step.get("run", "")) for step in job["steps"] if "run" in step)
	assert "scripts.build_versioned_docs" in commands
	assert "--check" in commands
	uses = [str(step.get("uses", "")) for step in job["steps"]]
	assert any(reference.startswith("actions/upload-pages-artifact@") for reference in uses)
	assert any(reference.startswith("actions/deploy-pages@") for reference in uses)


def _steps() -> list[dict[str, Any]]:
	return cast(list[dict[str, Any]], _workflow()["jobs"]["deploy"]["steps"])


def _step(name: str) -> dict[str, Any]:
	return next(step for step in _steps() if step.get("name") == name)


def test_pages_artifact_name_is_run_and_attempt_scoped() -> None:
	artifact_name = "github-pages-${{ github.run_id }}-${{ github.run_attempt }}"
	upload = _step("Upload the assembled site")
	deploy = _step("Deploy to GitHub Pages")
	assert upload["with"]["name"] == artifact_name
	assert deploy["with"]["artifact_name"] == artifact_name


def test_the_artifact_wait_is_bounded_and_precedes_deploy() -> None:
	names = [str(step.get("name", "")) for step in _steps()]
	assert names.index("Wait for the Pages artifact") < names.index("Deploy to GitHub Pages")
	wait = _step("Wait for the Pages artifact")
	assert wait["env"]["GH_TOKEN"] == "${{ github.token }}"
	assert wait["env"]["ARTIFACT_NAME"] == (
		"github-pages-${{ github.run_id }}-${{ github.run_attempt }}"
	)
	script = str(wait["run"])
	assert wait["shell"] == "bash"
	assert "deadline=$((SECONDS + 120))" in script
	assert "actions/runs/${RUN_ID}/artifacts?name=${ARTIFACT_NAME}" in script
	assert ".total_count" in script
	assert '"${consecutive_visible}" -ge 2' in script
	assert "sleep 3" in script
	assert 'if [ "${SECONDS}" -ge "${deadline}" ]' in script
	assert "exit 1" in script
	assert "continue-on-error" not in wait


def test_pages_actions_use_the_supported_major_versions() -> None:
	text = WORKFLOW_PATH.read_text(encoding="utf-8")
	assert "actions/upload-pages-artifact@" in text
	assert "# v5.0.0" in text
	assert "actions/deploy-pages@" in text
	assert "# v5.0.1" in text
