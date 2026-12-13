# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Push-safety checks: historical tags must not trigger release or publishing."""

import fnmatch
from pathlib import Path
from typing import Any, cast

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"


def _triggers(name: str) -> dict[str, Any]:
	workflow = cast(
		dict[str, Any],
		yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8")),
	)
	if "on" in workflow:
		return cast(dict[str, Any], workflow["on"])
	untyped = cast(dict[Any, Any], workflow)
	return cast(dict[str, Any], untyped[True])


def test_only_release_workflow_reacts_to_version_tags() -> None:
	release_push = cast(dict[str, Any], _triggers("release.yml")["push"])
	assert release_push["tags"] == ["v*"]


def test_publishing_is_never_triggered_by_a_tag_push() -> None:
	assert set(_triggers("publish.yml")) == {"workflow_dispatch"}


def test_pages_deployment_is_branch_and_dispatch_only() -> None:
	triggers = _triggers("pages.yml")
	assert set(triggers) == {"push", "workflow_dispatch"}
	assert "tags" not in cast(dict[str, Any], triggers["push"])


def test_docs_validation_does_not_run_on_tag_pushes() -> None:
	assert "push" not in _triggers("docs-build.yml")


def test_only_the_test_workflow_may_run_on_any_push() -> None:
	# tests.yml intentionally has a bare push trigger. That means a milestone
	# tag push runs the tagged revision's tests; it never publishes anything.
	triggers = _triggers("tests.yml")
	assert "push" in triggers
	assert triggers["push"] is None


def test_the_mcp_server_workflow_is_pr_and_dispatch_only() -> None:
	triggers = _triggers("mcp.yml")
	assert set(triggers) == {"pull_request", "workflow_dispatch"}
	assert "tags" not in triggers["pull_request"]


def test_the_mcp_release_reacts_only_to_its_own_tag_prefix() -> None:
	push = cast(dict[str, Any], _triggers("mcp-release.yml")["push"])
	assert push["tags"] == ["mcp-v*"]
	for tag in ("v0.10.0", "v0.9.1", "milestone-0.1.0"):
		assert not any(fnmatch.fnmatch(tag, pattern) for pattern in push["tags"]), tag
	assert fnmatch.fnmatch("mcp-v0.1.0", push["tags"][0])


def test_the_mcp_publish_workflow_is_dispatch_only() -> None:
	assert set(_triggers("mcp-publish.yml")) == {"workflow_dispatch"}


def test_the_mcp_publish_workflow_is_disabled_by_default_and_extracts_versions() -> None:
	text = (WORKFLOWS / "mcp-publish.yml").read_text(encoding="utf-8")
	assert text.count('version="${TAG#mcp-v}"') == 2
	assert "vars.MCP_PYPI_PUBLISH_ENABLED == 'true'" in text
	assert "vars.MCP_TESTPYPI_PUBLISH_ENABLED == 'true'" in text
	assert '--signer-workflow "$GITHUB_REPOSITORY/.github/workflows/mcp-release.yml"' in text


def test_only_the_core_release_can_be_marked_as_latest() -> None:
	core = cast(
		dict[str, Any],
		yaml.safe_load((WORKFLOWS / "release.yml").read_text(encoding="utf-8")),
	)
	core_steps = cast(list[dict[str, Any]], core["jobs"]["github-release"]["steps"])
	core_action = next(
		step for step in core_steps if str(step.get("uses", "")).startswith("softprops/")
	)
	# A draft cannot be the latest release. The latest flag is set when the
	# draft is published, not while it is created. The action must create a
	# draft first; otherwise it would finalize and publish with the API default
	# before the explicit publish step can set the designation.
	assert core_action["with"]["draft"] is True
	assert "make_latest" not in core_action["with"]
	core_publish = next(
		step for step in core_steps if "gh release edit" in str(step.get("run", ""))
	)
	assert "--draft=false" in core_publish["run"]
	assert "--latest=true" in core_publish["run"]

	server = cast(
		dict[str, Any],
		yaml.safe_load((WORKFLOWS / "mcp-release.yml").read_text(encoding="utf-8")),
	)
	server_steps = cast(list[dict[str, Any]], server["jobs"]["github-release"]["steps"])
	server_action = next(
		step for step in server_steps if str(step.get("uses", "")).startswith("softprops/")
	)
	assert server_action["with"]["draft"] is True
	assert "make_latest" not in server_action["with"]
	server_publish = next(
		step for step in server_steps if "gh release edit" in str(step.get("run", ""))
	)
	assert "--draft=false" in server_publish["run"]
	assert "--latest=false" in server_publish["run"]
	assert "--latest=true" not in server_publish["run"]

	publish_text = (WORKFLOWS / "mcp-publish.yml").read_text(encoding="utf-8")
	assert "--latest" not in publish_text
	assert "make_latest" not in publish_text


def test_the_mcp_workflows_have_scoped_permissions() -> None:
	mcp = cast(
		dict[str, Any],
		yaml.safe_load((WORKFLOWS / "mcp.yml").read_text(encoding="utf-8")),
	)
	assert mcp["permissions"] == {"contents": "read"}
	release = cast(
		dict[str, Any],
		yaml.safe_load((WORKFLOWS / "mcp-release.yml").read_text(encoding="utf-8")),
	)
	assert "pull_request" not in _triggers("mcp-release.yml")
	assert release["permissions"] == {"contents": "read"}
	publish = cast(
		dict[str, Any],
		yaml.safe_load((WORKFLOWS / "mcp-publish.yml").read_text(encoding="utf-8")),
	)
	assert publish["permissions"] == {"contents": "read"}
	for name in ("publish-testpypi", "publish-pypi"):
		job = cast(dict[str, Any], publish["jobs"][name])
		assert job["permissions"]["id-token"] == "write"
		assert "contents" not in job["permissions"]
