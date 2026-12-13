# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Unit checks for the versioned documentation builder."""

import json
from pathlib import Path

import pytest

from scripts import build_versioned_docs as builder


def test_manifest_is_an_explicit_release_allowlist() -> None:
	refs = {version.ref for version in builder.VERSIONS}
	assert refs == {
		"main",
		"v0.5.0",
		"v0.6.0",
		"v0.7.0",
		"v0.8.0",
		"v0.8.1",
		"v0.9.0",
		"v0.9.1",
		"v0.10.0",
	}
	for version in builder.VERSIONS:
		assert not version.ref.startswith(("publish-workflow", "milestone", "mcp-"))
		assert version.ref == "main" or version.ref.startswith("v")
	keys = [version.key for version in builder.VERSIONS]
	assert len(keys) == len(set(keys))
	root = builder.VERSIONS[0]
	assert root.path == ""
	assert root.ref == "v0.10.0"


def test_the_documentation_manifest_never_selects_a_server_release() -> None:
	# The MCP server uses its own `mcp-v*` tag space. Documentation versions
	# come only from the core `v*` releases and the development branch.
	for version in builder.VERSIONS:
		assert not version.ref.startswith("mcp-"), version.key
		assert not version.key.startswith("mcp-"), version.key
		assert version.release == "" or not version.release.startswith("mcp-"), version.key


def test_0_8_publication_overlay_is_registered() -> None:
	entries = builder.PUBLICATION_OVERLAYS["v0.8.0"]
	assert entries
	assert any(path == "0.8-acceptance.md" for path, _, _ in entries)
	assert any(path == "index.md" for path, _, _ in entries)


def test_0_9_publication_overlay_is_registered() -> None:
	entries = builder.PUBLICATION_OVERLAYS["v0.9.0"]
	assert entries
	for name in (
		"index.md",
		"getting-started.md",
		"roadmap.md",
		"reference.md",
		"write-a-case.md",
		"zh/index.md",
		"zh/getting-started.md",
		"zh/roadmap.md",
		"zh/reference.md",
		"zh/write-a-case.md",
		"es/index.md",
		"es/getting-started.md",
		"es/roadmap.md",
		"es/reference.md",
		"es/write-a-case.md",
	):
		assert any(path == name for path, _, _ in entries), name


def test_0_10_0_publication_overlay_is_registered() -> None:
	entries = builder.PUBLICATION_OVERLAYS["v0.10.0"]
	assert entries
	paths = {path for path, _, _ in entries}
	for name in (
		"index.md",
		"getting-started.md",
		"agents.md",
		"roadmap.md",
		"reference.md",
		"es/index.md",
		"zh/index.md",
	):
		assert name in paths, name


def test_stable_agent_guide_check_rejects_an_obsolete_plugin_layout(tmp_path: Path) -> None:
	root = Path(__file__).resolve().parents[1]
	repo = tmp_path / "repo"
	(repo / "integrations").mkdir(parents=True)
	launch_text = (root / "integrations" / "launch.json").read_text(encoding="utf-8")
	(repo / "integrations" / "launch.json").write_text(launch_text, encoding="utf-8")
	plugin_version = str(json.loads(launch_text)["plugin"]["version"])
	docs = tmp_path / "docs"
	(docs / "es").mkdir(parents=True)
	(docs / "zh").mkdir(parents=True)
	(docs / "agents.md").write_text(
		"| Plugin | " + plugin_version + " (current) |\n`mcp/objective-morality.mcpb`\n",
		encoding="utf-8",
	)
	(docs / "es" / "agents.md").write_text(
		"| Plugin | " + plugin_version + " (actual) |\n`mcp/objective-morality.mcpb`\n",
		encoding="utf-8",
	)
	(docs / "zh" / "agents.md").write_text(
		"| 插件 | " + plugin_version + "（当前） |\n`mcp/objective-morality.mcpb`\n",
		encoding="utf-8",
	)
	builder.check_stable_agent_guide(docs, builder.VERSIONS[0], repo)
	(docs / "agents.md").write_text(
		"| Plugin | " + plugin_version + " (current) |\n"
		"The plugin contains `.claude-plugin/plugin.json`, `.mcp.json`, and "
		"`mcp/objective-morality.mcpb`.\n",
		encoding="utf-8",
	)
	with pytest.raises(SystemExit):
		builder.check_stable_agent_guide(docs, builder.VERSIONS[0], repo)


def test_0_9_1_publication_overlay_is_registered() -> None:
	entries = builder.PUBLICATION_OVERLAYS["v0.9.1"]
	assert entries
	for name in (
		"index.md",
		"getting-started.md",
		"roadmap.md",
		"reference.md",
		"write-a-case.md",
		"zh/index.md",
		"zh/getting-started.md",
		"zh/roadmap.md",
		"zh/reference.md",
		"zh/write-a-case.md",
		"es/index.md",
		"es/getting-started.md",
		"es/roadmap.md",
		"es/reference.md",
		"es/write-a-case.md",
	):
		assert any(path == name for path, _, _ in entries), name


def test_0_8_1_publication_overlay_is_registered() -> None:
	entries = builder.PUBLICATION_OVERLAYS["v0.8.1"]
	assert entries
	assert any(path == "getting-started.md" for path, _, _ in entries)
	assert any(path == "roadmap.md" for path, _, _ in entries)
	assert any(path == "index.md" for path, _, _ in entries)
	assert any(path == "reference.md" for path, _, _ in entries)
	assert any(path == "write-a-case.md" for path, _, _ in entries)
	assert any(path == "zh/getting-started.md" for path, _, _ in entries)
	assert any(path == "zh/reference.md" for path, _, _ in entries)
	assert any(path == "es/roadmap.md" for path, _, _ in entries)
	assert any(path == "es/write-a-case.md" for path, _, _ in entries)


def test_duplicate_archive_is_noindexed_by_canonical_policy() -> None:
	archived = {version.path: version for version in builder.VERSIONS if version.archived}
	assert archived["/0.10.0"].canonical_root is True
	assert archived["/0.9.1"].canonical_root is False
	assert archived["/0.9"].canonical_root is False
	assert archived["/0.8.1"].canonical_root is False
	assert archived["/0.8"].canonical_root is False
	assert archived["/0.7"].canonical_root is False
	assert archived["/0.6"].canonical_root is False
	assert archived["/0.5"].canonical_root is False


def test_development_build_is_noindex_and_analytics_free() -> None:
	development = next(version for version in builder.VERSIONS if version.unreleased)
	assert development.noindex is True
	assert development.disable_analytics is True
	assert development.path == "/dev"
	text = builder.overlay_yaml(development, builder.VERSIONS)
	assert "google_analytics: false" in text
	assert 'google_analytics: ""' not in text


def test_manifest_statuses_are_stable_localization_keys() -> None:
	statuses = {version.path: version.status for version in builder.VERSIONS}
	assert statuses == {
		"": "latest",
		"/dev": "unreleased",
		"/0.10.0": "archived",
		"/0.9.1": "archived",
		"/0.9": "archived",
		"/0.8.1": "archived",
		"/0.8": "archived",
		"/0.7": "archived",
		"/0.6": "archived",
		"/0.5": "archived",
	}


def test_archived_overlay_sets_baseurl_menu_and_exclusions() -> None:
	version = next(version for version in builder.VERSIONS if version.path == "/0.10.0")
	text = builder.overlay_yaml(version, builder.VERSIONS)
	assert 'baseurl: "/0.10.0"' in text
	assert 'canonical_version_path: "/0.10.0"' in text
	assert 'version_status: "archived"' in text
	assert 'version_release: "0.10.0"' in text
	assert '  - "superpowers"' in text
	assert '  - "404.html"' in text
	assert "versions_menu:" in text
	assert text.count("  - label:") == len(builder.VERSIONS)
	assert text.count("    status:") == len(builder.VERSIONS)
	assert text.count("    path:") == len(builder.VERSIONS)

	former = next(version for version in builder.VERSIONS if version.path == "/0.9.1")
	former_text = builder.overlay_yaml(former, builder.VERSIONS)
	assert 'baseurl: "/0.9.1"' in former_text
	assert "canonical_version_path" not in former_text
	assert 'version_release: "0.9.1"' in former_text

	former = next(version for version in builder.VERSIONS if version.path == "/0.9")
	former_text = builder.overlay_yaml(former, builder.VERSIONS)
	assert 'baseurl: "/0.9"' in former_text
	assert "canonical_version_path" not in former_text
	assert 'version_release: "0.9.0"' in former_text

	former = next(version for version in builder.VERSIONS if version.path == "/0.8.1")
	former_text = builder.overlay_yaml(former, builder.VERSIONS)
	assert 'baseurl: "/0.8.1"' in former_text
	assert "canonical_version_path" not in former_text
	assert 'version_release: "0.8.1"' in former_text


def test_root_overlay_keeps_the_base_config_exclusions() -> None:
	text = builder.overlay_yaml(builder.VERSIONS[0], builder.VERSIONS)
	assert "exclude:" not in text
	assert "noindex" not in text
	assert "canonical_version_path" not in text


def test_research_link_rewrite_is_idempotent(tmp_path: Path) -> None:
	page = tmp_path / "research" / "page.md"
	page.parent.mkdir()
	page.write_text("[b](/research/bibliography/)\n", encoding="utf-8")
	assert builder.rewrite_research_links(tmp_path) == 1
	assert page.read_text(encoding="utf-8") == (
		'[b]({{ "/research/bibliography/" | relative_url }})\n'
	)
	assert builder.rewrite_research_links(tmp_path) == 0


def test_page_urls_are_read_from_front_matter(tmp_path: Path) -> None:
	(tmp_path / "a.md").write_text("---\npermalink: /a/\n---\n", encoding="utf-8")
	zh = tmp_path / "zh"
	zh.mkdir()
	(zh / "a.md").write_text("---\npermalink: /zh/a/\n---\n", encoding="utf-8")
	assert builder.discover_page_urls(tmp_path) == ["/a/", "/zh/a/"]


def test_vendored_markdown_is_ignored(tmp_path: Path) -> None:
	(tmp_path / "a.md").write_text("---\npermalink: /a/\n---\n", encoding="utf-8")
	vendor = tmp_path / "vendor" / "bundle" / "gem"
	vendor.mkdir(parents=True)
	(vendor / "README.md").write_text("no front matter\n", encoding="utf-8")
	assert builder.discover_page_urls(tmp_path) == ["/a/"]


def test_version_page_map_is_written_for_the_selector(tmp_path: Path) -> None:
	builder.write_version_pages(tmp_path, {"/0.5": ["/"], "": ["/", "/cases/"]})
	data = json.loads((tmp_path / "_data" / "version_pages.json").read_text(encoding="utf-8"))
	assert data == {"/0.5": ["/"], "": ["/", "/cases/"]}


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	"ref", ["v0.6.0", "v0.7.0", "v0.8.1", "v0.9.0", "v0.9.1", "v0.10.0"]
)
def test_publication_overlay_replaces_status_prose(tmp_path: Path, ref: str) -> None:
	root = tmp_path / ref
	root.mkdir()
	entries = builder.PUBLICATION_OVERLAYS[ref]
	by_file: dict[str, list[tuple[str, str]]] = {}
	for relative_path, old, new in entries:
		by_file.setdefault(relative_path, []).append((old, new))
	for relative_path, pairs in by_file.items():
		path = root / relative_path
		path.parent.mkdir(parents=True, exist_ok=True)
		path.write_text("\n\n".join(old for old, _ in pairs), encoding="utf-8")
	builder.apply_publication_overlay(root, ref)
	for relative_path, pairs in by_file.items():
		text = (root / relative_path).read_text(encoding="utf-8")
		for old, new in pairs:
			if old in new:
				# An insertion keeps its anchor heading after the new section.
				assert text.count(old) == 1
			else:
				assert old not in text
			assert new in text


@pytest.mark.parametrize(  # type: ignore[untyped-decorator]
	("ref", "filename"), [("v0.6.0", "0.6-acceptance.md"), ("v0.7.0", "0.7-acceptance.md")]
)
def test_publication_overlay_fails_loudly_when_the_tag_changes(
	tmp_path: Path, ref: str, filename: str
) -> None:
	(tmp_path / filename).write_text("changed text", encoding="utf-8")
	with pytest.raises(RuntimeError):
		builder.apply_publication_overlay(tmp_path, ref)


def test_sitemap_excludes_development_and_duplicate_archive(tmp_path: Path) -> None:
	pages = {
		"": ["/", "/cases/"],
		"/dev": ["/"],
		"/0.10.0": ["/"],
		"/0.9.1": ["/"],
		"/0.9": ["/"],
		"/0.8.1": ["/"],
		"/0.8": ["/"],
		"/0.7": ["/"],
		"/0.6": ["/"],
		"/0.5": ["/", "/cases/"],
	}
	builder.write_sitemap(tmp_path, "https://example.test", builder.VERSIONS, pages)
	text = (tmp_path / "sitemap.xml").read_text(encoding="utf-8")
	assert "https://example.test/" in text
	assert "https://example.test/0.5/cases/" in text
	assert "https://example.test/0.6/" in text
	assert "/dev/" not in text
	assert "/0.10.0/" not in text
	assert "https://example.test/0.9.1/" in text
	assert "https://example.test/0.9/" in text
	assert "https://example.test/0.8.1/" in text
	assert "https://example.test/0.8/" in text
	assert "https://example.test/0.7/" in text


def test_robots_allows_crawlers_and_points_at_the_sitemap(tmp_path: Path) -> None:
	builder.write_robots(tmp_path, "https://example.test")
	text = (tmp_path / "robots.txt").read_text(encoding="utf-8")
	assert "Disallow" not in text
	assert "Allow: /" in text
	assert "Sitemap: https://example.test/sitemap.xml" in text


def test_promoting_a_release_moves_the_former_archive_to_self_canonical() -> None:
	promoted = (
		builder.Version(key="latest", label="0.7", path="", ref="v0.7.0", release="0.7.0"),
		builder.Version(key="dev", label="dev", path="/dev", ref="main", unreleased=True),
		builder.Version(
			key="v0.7",
			label="0.7",
			path="/0.7",
			ref="v0.7.0",
			release="0.7.0",
			archived=True,
			canonical_root=True,
		),
		builder.Version(
			key="v0.6",
			label="0.6",
			path="/0.6",
			ref="v0.6.0",
			release="0.6.0",
			archived=True,
		),
	)
	assert builder.canonical_policy_problems(promoted) == []
	broken = (
		promoted[0],
		promoted[1],
		promoted[2],
		builder.Version(
			key="v0.6",
			label="0.6",
			path="/0.6",
			ref="v0.6.0",
			release="0.6.0",
			archived=True,
			canonical_root=True,
		),
	)
	assert builder.canonical_policy_problems(broken)
	assert builder.canonical_policy_problems(builder.VERSIONS) == []


def test_sitemap_accommodates_a_synthetic_future_version(tmp_path: Path) -> None:
	versions = (
		builder.Version(key="latest", label="0.7", path="", ref="v0.7.0", release="0.7.0"),
		builder.Version(
			key="v0.7",
			label="0.7",
			path="/0.7",
			ref="v0.7.0",
			release="0.7.0",
			archived=True,
			canonical_root=True,
		),
		builder.Version(
			key="v0.6",
			label="0.6",
			path="/0.6",
			ref="v0.6.0",
			release="0.6.0",
			archived=True,
		),
	)
	pages = {"": ["/"], "/0.7": ["/"], "/0.6": ["/"]}
	builder.write_sitemap(tmp_path, "https://example.test", versions, pages)
	text = (tmp_path / "sitemap.xml").read_text(encoding="utf-8")
	assert "https://example.test/" in text
	assert "https://example.test/0.6/" in text
	assert "https://example.test/0.7/" not in text


def test_unsafe_output_directories_are_rejected_before_mutation(tmp_path: Path) -> None:
	sentinel = tmp_path / "sentinel.txt"
	sentinel.write_text("keep me", encoding="utf-8")
	with pytest.raises(SystemExit):
		builder.validate_output_directories(builder.ROOT, tmp_path, tmp_path / "work")
	assert sentinel.read_text(encoding="utf-8") == "keep me"
	with pytest.raises(SystemExit):
		builder.validate_output_directories(builder.ROOT, tmp_path / "site", tmp_path)
	assert sentinel.read_text(encoding="utf-8") == "keep me"
	with pytest.raises(SystemExit):
		builder.prepare_work_directory(tmp_path, (builder.ROOT / "build").resolve())
	assert sentinel.read_text(encoding="utf-8") == "keep me"


def test_repository_ancestors_source_and_home_are_rejected() -> None:
	for unsafe in (
		builder.ROOT,
		builder.ROOT.parent,
		builder.ROOT / "docs",
		Path.home(),
		Path("/"),
	):
		with pytest.raises(SystemExit):
			builder.validate_output_directories(
				builder.ROOT, unsafe, builder.ROOT / "build" / "version-work"
			)


def test_overlapping_output_directories_are_rejected() -> None:
	safe_staging = builder.ROOT / "build" / "pages"
	with pytest.raises(SystemExit):
		builder.validate_output_directories(builder.ROOT, safe_staging, safe_staging / "nested")


def test_a_symlink_into_a_source_tree_is_rejected(tmp_path: Path) -> None:
	link = tmp_path / "link"
	link.symlink_to(builder.ROOT / "docs")
	with pytest.raises(SystemExit):
		builder.validate_output_directories(
			builder.ROOT, link, builder.ROOT / "build" / "version-work"
		)


def test_safe_temporary_directories_are_accepted(tmp_path: Path) -> None:
	staging, work = builder.validate_output_directories(
		builder.ROOT, tmp_path / "site", tmp_path / "work"
	)
	build_root = (builder.ROOT / "build").resolve()
	builder.prepare_work_directory(work, build_root)
	builder.prepare_staging_directory(staging, build_root)
	assert staging.is_dir()
	assert builder.marker_path(work).is_file()
	assert builder.marker_path(staging).is_file()
	assert builder.marker_path(work).read_text(encoding="utf-8").strip() == str(work)


def _fake_repo(tmp_path: Path) -> Path:
	"""Create a minimal repository-shaped tree with a real build root."""
	repo = tmp_path / "repo"
	(repo / "build").mkdir(parents=True)
	return repo


def test_prepare_refuses_a_populated_foreign_work_directory(tmp_path: Path) -> None:
	sentinel = tmp_path / "keep.txt"
	sentinel.write_text("keep me", encoding="utf-8")
	with pytest.raises(SystemExit):
		builder.prepare_work_directory(tmp_path, (builder.ROOT / "build").resolve())
	assert sentinel.read_text(encoding="utf-8") == "keep me"


def test_prepare_refuses_a_populated_foreign_staging_directory(tmp_path: Path) -> None:
	sentinel = tmp_path / "keep.txt"
	sentinel.write_text("keep me", encoding="utf-8")
	with pytest.raises(SystemExit):
		builder.prepare_staging_directory(tmp_path, (builder.ROOT / "build").resolve())
	assert sentinel.read_text(encoding="utf-8") == "keep me"


def test_write_marker_refuses_an_unrelated_file(tmp_path: Path) -> None:
	work = tmp_path / "work"
	work.mkdir()
	marker = builder.marker_path(work)
	marker.write_text("unrelated sentinel\n", encoding="utf-8")
	with pytest.raises(SystemExit):
		builder.write_marker(work)
	assert marker.read_text(encoding="utf-8") == "unrelated sentinel\n"
	assert work.is_dir()


def test_write_marker_refuses_to_follow_a_symlink(tmp_path: Path) -> None:
	work = tmp_path / "work"
	work.mkdir()
	target = tmp_path / "unrelated.txt"
	target.write_text("sentinel\n", encoding="utf-8")
	marker = builder.marker_path(work)
	marker.symlink_to(target)
	with pytest.raises(SystemExit):
		builder.write_marker(work)
	assert target.read_text(encoding="utf-8") == "sentinel\n"
	assert marker.is_symlink()


def test_write_marker_reuses_a_valid_marker_without_rewriting(tmp_path: Path) -> None:
	work = tmp_path / "work"
	work.mkdir()
	marker = builder.marker_path(work)
	marker.write_text(str(work) + "\n\n", encoding="utf-8")
	before = marker.read_bytes()
	builder.write_marker(work)
	assert marker.read_bytes() == before


def test_prepare_reuses_a_marked_work_directory(tmp_path: Path) -> None:
	work = tmp_path / "work"
	build_root = (builder.ROOT / "build").resolve()
	builder.prepare_work_directory(work, build_root)
	(work / "stale.txt").write_text("old", encoding="utf-8")
	builder.prepare_work_directory(work, build_root)
	assert not (work / "stale.txt").exists()
	assert builder.marker_path(work).is_file()


def test_unrelated_populated_build_subdirectory_is_rejected(tmp_path: Path) -> None:
	repo = _fake_repo(tmp_path)
	unrelated = repo / "build" / "unrelated"
	unrelated.mkdir()
	sentinel = unrelated / "keep.txt"
	sentinel.write_text("keep me", encoding="utf-8")
	with pytest.raises(SystemExit):
		builder.validate_output_directories(repo, repo / "build" / "pages", unrelated)
	assert sentinel.read_text(encoding="utf-8") == "keep me"
	with pytest.raises(SystemExit):
		builder.prepare_work_directory(unrelated, (repo / "build").resolve())
	assert sentinel.read_text(encoding="utf-8") == "keep me"


def test_migration_preserves_unmarked_output(tmp_path: Path) -> None:
	repo = _fake_repo(tmp_path)
	unrelated = repo / "build" / "unrelated"
	unrelated.mkdir()
	sentinel = unrelated / "keep.txt"
	sentinel.write_text("keep me", encoding="utf-8")
	staging, work = builder.validate_output_directories(
		repo, repo / "build" / "pages", unrelated, migrate_unmarked=True
	)
	builder.prepare_work_directory(work, (repo / "build").resolve(), migrate_unmarked=True)
	backups = sorted((repo / "build").glob("unrelated.pre-ownership-*"))
	assert len(backups) == 1
	assert (backups[0] / "keep.txt").read_text(encoding="utf-8") == "keep me"
	assert work.is_dir()
	assert builder.marker_path(work).is_file()
	assert not (staging).exists()


def test_symlinked_build_root_is_rejected(tmp_path: Path) -> None:
	repo = tmp_path / "repo"
	repo.mkdir()
	real_build = tmp_path / "real-build"
	real_build.mkdir()
	sentinel = real_build / "keep.txt"
	sentinel.write_text("keep me", encoding="utf-8")
	(repo / "build").symlink_to(real_build)
	with pytest.raises(SystemExit):
		builder.validate_output_directories(repo, repo / "build" / "pages", repo / "build" / "work")
	assert sentinel.read_text(encoding="utf-8") == "keep me"


def test_symlinked_output_directory_is_rejected(tmp_path: Path) -> None:
	repo = _fake_repo(tmp_path)
	target = tmp_path / "unrelated" / "pages"
	target.mkdir(parents=True)
	sentinel = target / "keep.txt"
	sentinel.write_text("keep me", encoding="utf-8")
	(repo / "build" / "pages").symlink_to(target)
	with pytest.raises(SystemExit):
		builder.validate_output_directories(repo, repo / "build" / "pages", repo / "build" / "work")
	assert sentinel.read_text(encoding="utf-8") == "keep me"
