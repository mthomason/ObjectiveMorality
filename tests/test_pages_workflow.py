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


def test_the_deploy_job_has_only_the_pages_permissions() -> None:
	job = _workflow()["jobs"]["deploy"]
	assert job["permissions"] == {
		"contents": "read",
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
