# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Build the versioned documentation site from tagged Git revisions.

The site at https://om.everydayapps.com is assembled from four independent
Jekyll builds, each derived from a Git ref and written under a URL prefix:

    root (latest stable)  v0.6.0   baseurl ""     -> /
    development          main     baseurl /dev   -> /dev/
    archived 0.6          v0.6.0   baseurl /0.6   -> /0.6/
    archived 0.5          v0.5.0   baseurl /0.5   -> /0.5/

Jekyll writes each build to its own directory; the orchestrator then copies
the four outputs into one staging tree. Because every internal link already
flows through ``relative_url``/``absolute_url``, setting ``baseurl`` per
build makes navigation, assets, canonical URLs, and language switching
version-aware without editing the source pages or their permalinks.

The single invariant is that a build's URL prefix equals the directory it is
assembled into under the staging tree.

This script never publishes anything and never modifies a Git tag. It reads
the repository, writes only under the staging and work directories, and
optionally runs the rendered-site and link checks.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Optional, Sequence
from xml.etree import ElementTree
from xml.sax.saxutils import escape as xml_escape

ROOT: Final = Path(__file__).resolve().parents[1]
DEFAULT_STAGING: Final = ROOT / "build" / "pages"
DEFAULT_WORK: Final = ROOT / "build" / "version-work"
RESEARCH_LINK: Final = re.compile(r"\]\((/research/[^)\s]*)\)")

# A marker written into the work directory lets a rerun tell a directory this
# builder created from an arbitrary existing user directory. Staging is never
# marked because its contents are deployed.
BUILD_DIRECTORY_MARKER: Final = ".om-build-directory"


@dataclass(frozen=True)
class Version:
	"""One documentation build: a Git ref, a URL prefix, and its policy."""

	key: str
	label: str
	path: str
	ref: str
	release: str = ""
	unreleased: bool = False
	archived: bool = False
	noindex: bool = False
	disable_analytics: bool = False
	canonical_root: bool = False
	exclude_extra: tuple[str, ...] = ()

	@property
	def status(self) -> str:
		"""The stable status word the localized selector displays."""
		if self.unreleased:
			return "unreleased"
		if self.archived:
			return "archived"
		return "latest"


# The explicit allowlist is the single source of truth for the selector, the
# builds, the checks, and the release procedure. Publish-workflow and milestone
# tags are never selected because they are not listed here. Entries are newest
# first. When a new stable release is promoted, move the former latest archive
# to canonical_root=False so it keeps self-canonical URLs.
VERSIONS: Final[tuple[Version, ...]] = (
	Version(
		key="latest",
		label="0.6",
		path="",
		ref="v0.6.0",
		release="0.6.0",
	),
	Version(
		key="dev",
		label="dev",
		path="/dev",
		ref="main",
		unreleased=True,
		noindex=True,
		disable_analytics=True,
		exclude_extra=("404.html", "CNAME", "robots.txt"),
	),
	Version(
		key="v0.6",
		label="0.6",
		path="/0.6",
		ref="v0.6.0",
		release="0.6.0",
		archived=True,
		canonical_root=True,
		exclude_extra=("404.html", "CNAME", "robots.txt"),
	),
	Version(
		key="v0.5",
		label="0.5",
		path="/0.5",
		ref="v0.5.0",
		release="0.5.0",
		archived=True,
		exclude_extra=("404.html", "CNAME", "robots.txt"),
	),
)


def canonical_policy_problems(versions: Sequence[Version]) -> list[str]:
	"""Check that the latest root and its duplicate archive agree.

	Exactly one version serves the stable root (path ""), and exactly one
	archived version may point canonical URLs at it. That archive must build
	the same ref. Promoting a new stable release therefore means adding the new
	archive as canonical_root=True and changing the former latest archive to
	canonical_root=False.
	"""
	problems: list[str] = []
	roots = [version for version in versions if version.path == ""]
	if len(roots) != 1:
		problems.append(f"expected exactly one stable root, found {len(roots)}")
		return problems
	latest = roots[0]
	duplicates = [version for version in versions if version.canonical_root]
	if len(duplicates) != 1:
		problems.append(f"expected exactly one canonical_root archive, found {len(duplicates)}")
	elif duplicates[0].ref != latest.ref:
		problems.append(
			f"canonical_root archive {duplicates[0].path} builds {duplicates[0].ref}, "
			f"not the latest root's {latest.ref}"
		)
	paths = [version.path for version in versions]
	if len(paths) != len(set(paths)):
		problems.append("version paths must be unique")
	return problems


# Narrow, reproducible publication-status corrections applied while a frozen
# tag is materialized. They change only statements about whether 0.6.0 had
# been published; they never alter historical functionality or findings. The
# same two pages are corrected directly on main, so the development build
# needs no overlay.
PUBLICATION_OVERLAYS: Final[dict[str, tuple[tuple[str, str, str], ...]]] = {
	"v0.6.0": (
		(
			"0.6-acceptance.md",
			"At the time this\nchecklist was prepared, 0.6.0 was not yet tagged or "
			"published; do not describe it as a published\nrelease until the release "
			"workflow completes.",
			"0.6.0 was tagged and published on 2026-12-08, and its release workflow "
			"completed successfully.",
		),
		(
			"0.6-acceptance.md",
			"- **Release authorization:** release preparation is authorized. Tagging, "
			"publication, and any\n  statement that 0.6.0 has been released remain "
			"separate maintainer decisions.",
			"- **Release authorization:** tagging and publication were authorized by the "
			"maintainer and\n  completed on 2026-12-08.",
		),
		(
			"design/premise-architecture.md",
			"0.6.0 is release-prepared but not tagged or published; tagging and "
			"publication require separate\nmaintainer authorization.",
			"0.6.0 was released and published on 2026-12-08.",
		),
	),
}


def read_front_matter(path: Path) -> dict[str, str]:
	"""Read the simple scalar front matter used by the docs pages."""
	text = path.read_text(encoding="utf-8")
	if not text.startswith("---\n"):
		raise ValueError(f"Missing front matter: {path}")
	end = text.find("\n---\n", 4)
	if end == -1:
		raise ValueError(f"Unterminated front matter: {path}")
	data: dict[str, str] = {}
	for line in text[4:end].splitlines():
		if not line or line.startswith((" ", "#")) or ":" not in line:
			continue
		key, _, value = line.partition(":")
		value = value.strip()
		if value.startswith('"') and value.endswith('"'):
			parsed = json.loads(value)
			value = parsed if isinstance(parsed, str) else value
		data[key.strip()] = value
	return data


def discover_page_urls(docs: Path) -> list[str]:
	"""Return every public permalink in a docs tree, sorted and unique."""
	urls: set[str] = set()
	for path in docs.rglob("*.md"):
		parts = path.relative_to(docs).parts
		if any(part in {"superpowers", "_includes", "_site", "vendor"} for part in parts):
			continue
		meta = read_front_matter(path)
		permalink = meta.get("permalink")
		if permalink:
			urls.add(permalink)
	return sorted(urls)


def read_site_url(docs: Path) -> str:
	"""Read the absolute site URL from the docs config."""
	text = (docs / "_config.yml").read_text(encoding="utf-8")
	match = re.search(r'^url:\s*"([^"]+)"', text, re.MULTILINE)
	if not match:
		raise ValueError(f"No url found in {docs / '_config.yml'}")
	return match.group(1).rstrip("/")


def rewrite_research_links(docs: Path) -> int:
	"""Make root-relative research links respect the version baseurl.

	The research pages use literal Markdown links such as ``](/research/x/)``
	that Liquid cannot see. Rewriting them to ``relative_url`` calls at build
	time fixes every version, including frozen tags, without editing 100+
	source lines. The rewrite is idempotent because the converted form no
	longer matches the pattern.
	"""
	changed = 0
	for path in docs.rglob("*.md"):
		if "vendor" in path.relative_to(docs).parts:
			continue
		text = path.read_text(encoding="utf-8")
		updated, count = RESEARCH_LINK.subn(
			lambda match: ']({{ "' + match.group(1) + '" | relative_url }})',
			text,
		)
		if count:
			path.write_text(updated, encoding="utf-8")
			changed += count
	return changed


def apply_publication_overlay(docs: Path, ref: str) -> None:
	"""Apply the narrow publication-status corrections for a frozen tag."""
	entries = PUBLICATION_OVERLAYS.get(ref, ())
	for relative_path, old, new in entries:
		path = docs / relative_path
		text = path.read_text(encoding="utf-8")
		if old not in text:
			raise RuntimeError(
				f"Publication overlay no longer matches {relative_path} at {ref}; "
				"update scripts/build_versioned_docs.py."
			)
		path.write_text(text.replace(old, new, 1), encoding="utf-8")


def write_version_pages(docs: Path, mapping: dict[str, list[str]]) -> None:
	"""Write the page-existence map the selector uses for safe fallbacks."""
	data_dir = docs / "_data"
	data_dir.mkdir(parents=True, exist_ok=True)
	(data_dir / "version_pages.json").write_text(
		json.dumps(mapping, indent="\t", ensure_ascii=False) + "\n",
		encoding="utf-8",
	)


def overlay_yaml(version: Version, versions: Sequence[Version]) -> str:
	"""Render the per-build Jekyll config overlay."""
	lines = [
		"# Generated by scripts.build_versioned_docs; do not edit.",
		f"baseurl: {json.dumps(version.path)}",
		f"version_label: {json.dumps(version.label)}",
		f"version_status: {json.dumps(version.status)}",
		f"version_release: {json.dumps(version.release)}",
		f"version_path: {json.dumps(version.path)}",
		f"version_unreleased: {'true' if version.unreleased else 'false'}",
		f"version_archived: {'true' if version.archived else 'false'}",
	]
	if version.noindex:
		lines.append("noindex: true")
	if version.disable_analytics:
		# Liquid treats an empty string as truthy, so disable analytics with a
		# boolean false rather than "".
		lines.append("google_analytics: false")
	if version.canonical_root:
		lines.append(f"canonical_version_path: {json.dumps(version.path)}")
	if version.exclude_extra:
		excluded = ("superpowers",) + version.exclude_extra
		lines.append("exclude:")
		lines.extend(f"  - {json.dumps(item)}" for item in excluded)
	lines.append("versions_menu:")
	for entry in versions:
		lines.append(f"  - label: {json.dumps(entry.label)}")
		lines.append(f"    status: {json.dumps(entry.status)}")
		lines.append(f"    path: {json.dumps(entry.path)}")
	return "\n".join(lines) + "\n"


def write_overlay(docs: Path, version: Version, versions: Sequence[Version]) -> None:
	"""Write the generated overlay config into a materialized docs tree."""
	(docs / "_config_version.yml").write_text(overlay_yaml(version, versions), encoding="utf-8")


def _archive_ref(repo: Path, ref: str, destination: Path) -> Path:
	"""Extract ``docs/`` for a ref without checking it out or touching a tag."""
	destination.mkdir(parents=True, exist_ok=True)
	with tempfile.TemporaryFile() as archive:
		subprocess.run(
			["git", "-C", str(repo), "archive", "--format=tar", ref, "docs"],
			stdout=archive,
			check=True,
		)
		archive.seek(0)
		with tarfile.open(fileobj=archive, mode="r:") as tar:
			tar.extractall(destination)
	return destination / "docs"


def _copy_worktree(repo: Path, destination: Path) -> Path:
	"""Copy the live docs tree so local and pull-request edits are built."""
	shutil.copytree(
		repo / "docs",
		destination / "docs",
		ignore=shutil.ignore_patterns(
			"_site",
			".jekyll-cache",
			".sass-cache",
			".jekyll-metadata",
			".DS_Store",
			"vendor",
		),
	)
	return destination / "docs"


def materialize(repo: Path, ref: str, work: Path, dev_source: str) -> Path:
	"""Materialize one ref's docs tree under the work directory."""
	slug = re.sub(r"[^A-Za-z0-9_.-]", "-", ref)
	destination = work / slug
	if destination.exists():
		shutil.rmtree(destination)
	if ref == "main" and dev_source == "worktree":
		docs = _copy_worktree(repo, destination)
	else:
		docs = _archive_ref(repo, ref, destination)
	overlay_shared_files(repo, docs)
	return docs


def overlay_shared_files(repo: Path, docs: Path) -> None:
	"""Copy version-independent chrome that frozen tags predate.

	The selector plugin, its localized strings, and the Liquid-driven web
	manifest are overlaid onto every materialized tree so old tags gain the
	same chrome without being modified. The version UI file is separate from
	ui.yml so a tag keeps its historical interface labels. Build-time
	exclusions keep the custom 404/CNAME out of non-root subtrees.
	"""
	plugins = docs / "_plugins"
	plugins.mkdir(parents=True, exist_ok=True)
	shutil.copyfile(
		repo / "docs" / "_plugins" / "version_chrome.rb",
		plugins / "version_chrome.rb",
	)
	data = docs / "_data"
	data.mkdir(parents=True, exist_ok=True)
	shutil.copyfile(
		repo / "docs" / "_data" / "version_ui.yml",
		data / "version_ui.yml",
	)
	source = repo / "docs" / "site.webmanifest"
	if source.is_file():
		shutil.copyfile(source, docs / "site.webmanifest")


def build_version(repo: Path, docs: Path, version: Version, build_root: Path) -> Path:
	"""Run one Jekyll build and return its output directory."""
	destination = build_root / version.key
	if destination.exists():
		shutil.rmtree(destination)
	env = dict(os.environ)
	env["BUNDLE_GEMFILE"] = str(repo / "docs" / "Gemfile")
	env["JEKYLL_ENV"] = "production"
	command = [
		"bundle",
		"exec",
		"jekyll",
		"build",
		"--source",
		str(docs),
		"--destination",
		str(destination),
		"--config",
		f"{docs / '_config.yml'},{docs / '_config_version.yml'}",
	]
	subprocess.run(command, cwd=repo / "docs", env=env, check=True)
	return destination


def _is_within(path: Path, parent: Path) -> bool:
	"""Return True when path is parent or lives below it."""
	return path == parent or parent in path.parents


def _within_any(path: Path, roots: Sequence[Path]) -> bool:
	"""Return True when path lives below any of the given roots."""
	return any(_is_within(path, root) for root in roots)


def _replace_permitted(path: Path, build_root: Path, allow_marker: bool) -> bool:
	"""Return True when an existing directory may be replaced safely.

	Directories inside the repository's dedicated build area are the builder's
	own output. Anywhere else, only an empty directory or one carrying the work
	marker may be removed; an arbitrary populated user directory is never
	deleted.
	"""
	if not path.exists():
		return True
	if _is_within(path, build_root):
		return True
	if not any(path.iterdir()):
		return True
	return allow_marker and (path / BUILD_DIRECTORY_MARKER).is_file()


def validate_output_directories(repo: Path, staging: Path, work: Path) -> tuple[Path, Path]:
	"""Validate staging and work paths before any filesystem mutation.

	Only the repository's ``build/`` tree and the system temporary directories
	are allowed, and only in subdirectories dedicated to this builder. The
	repository, its ancestors, the home directory, the filesystem root, the
	temporary roots, and repository source trees are rejected. Symlinks are
	resolved first, so a link into a source tree is rejected too.
	"""
	repo = repo.resolve()
	build_root = (repo / "build").resolve()
	temp_roots = tuple({Path(tempfile.gettempdir()).resolve(), Path("/tmp").resolve()})
	home = Path.home().resolve()
	filesystem_root = Path("/").resolve()

	def one(label: str, raw: Path) -> Path:
		path = Path(raw).expanduser().resolve()
		if path == filesystem_root:
			raise SystemExit(f"Refusing to use the filesystem root as the {label}")
		if path == home:
			raise SystemExit(f"Refusing to use the home directory as the {label}")
		if path == repo or _is_within(repo, path):
			raise SystemExit(
				f"Refusing to use the repository or one of its ancestors as the {label}: {path}"
			)
		if path == build_root:
			raise SystemExit(f"Refusing to use the shared build root as the {label}: {path}")
		if _is_within(path, repo) and not _is_within(path, build_root):
			raise SystemExit(
				f"Refusing to use a repository source directory as the {label}: {path}"
			)
		if any(path == root for root in temp_roots):
			raise SystemExit(f"Refusing to use a temporary root as the {label}: {path}")
		if not (_is_within(path, build_root) or _within_any(path, temp_roots)):
			roots = ", ".join(str(root) for root in (build_root, *temp_roots))
			raise SystemExit(f"The {label} must be under one of {roots}, not {path}")
		if path.exists() and not path.is_dir():
			raise SystemExit(f"The {label} exists but is not a directory: {path}")
		return path

	staging_path = one("staging directory", staging)
	work_path = one("work directory", work)
	if _is_within(staging_path, work_path) or _is_within(work_path, staging_path):
		raise SystemExit("The staging and work directories must not overlap")
	if not _replace_permitted(staging_path, build_root, allow_marker=False):
		raise SystemExit(
			f"Refusing to replace a populated staging directory not created by this builder: "
			f"{staging_path}"
		)
	if not _replace_permitted(work_path, build_root, allow_marker=True):
		raise SystemExit(
			f"Refusing to replace a populated work directory not created by this builder: "
			f"{work_path}"
		)
	return staging_path, work_path


def prepare_work_directory(work: Path, build_root: Path) -> None:
	"""Create a clean work directory this builder owns."""
	if not _replace_permitted(work, build_root, allow_marker=True):
		raise SystemExit(
			f"Refusing to delete a populated work directory not created by this builder: {work}"
		)
	if work.exists():
		shutil.rmtree(work)
	work.mkdir(parents=True)
	(work / BUILD_DIRECTORY_MARKER).write_text(
		"Objective Morality documentation build directory\n", encoding="utf-8"
	)


def prepare_staging_directory(staging: Path, build_root: Path) -> None:
	"""Create a clean staging directory without deleting user content."""
	if not _replace_permitted(staging, build_root, allow_marker=False):
		raise SystemExit(
			f"Refusing to delete a populated staging directory not created by this builder: {staging}"
		)
	if staging.exists():
		shutil.rmtree(staging)
	staging.mkdir(parents=True)


def assemble(staging: Path, build_root: Path, versions: Sequence[Version]) -> None:
	"""Copy the independent builds into an already prepared staging tree."""
	root_build = build_root / versions[0].key
	shutil.copytree(root_build, staging, dirs_exist_ok=True)
	for version in versions[1:]:
		destination = staging / version.path.lstrip("/")
		shutil.copytree(build_root / version.key, destination, dirs_exist_ok=True)
	if not (staging / "index.html").is_file():
		raise RuntimeError("The assembled site has no root index.html")


def write_sitemap(
	staging: Path, site_url: str, versions: Sequence[Version], pages: dict[str, list[str]]
) -> None:
	"""Write a sitemap for indexable versions, excluding dev and duplicates."""
	locations: set[str] = set()
	for version in versions:
		if version.noindex or version.canonical_root:
			continue
		for page_url in pages.get(version.path, []):
			locations.add(f"{site_url}{version.path}{page_url}")
	lines = [
		'<?xml version="1.0" encoding="UTF-8"?>',
		'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
	]
	lines.extend(
		f"  <url><loc>{xml_escape(location)}</loc></url>" for location in sorted(locations)
	)
	lines.append("</urlset>")
	text = "\n".join(lines) + "\n"
	ElementTree.fromstring(text)
	(staging / "sitemap.xml").write_text(text, encoding="utf-8")


def write_robots(staging: Path, site_url: str) -> None:
	"""Allow crawlers everywhere so they can read the /dev/ noindex directive."""
	content = f"User-agent: *\nAllow: /\n\nSitemap: {site_url}/sitemap.xml\n"
	(staging / "robots.txt").write_text(content, encoding="utf-8")


def _run_check(command: list[str], repo: Path) -> None:
	"""Run one verification command and fail the build on a problem."""
	subprocess.run(command, cwd=repo, check=True)


def run_checks(
	staging: Path,
	repo: Path,
	versions: Sequence[Version],
	docs_by_ref: dict[str, Path],
) -> None:
	"""Check localized rendering per version and every internal link."""
	for version in versions:
		slot = staging if version.path == "" else staging / version.path.lstrip("/")
		canonical_baseurl = "" if version.canonical_root else version.path
		command = [
			sys.executable,
			"-m",
			"scripts.check_localized_site",
			str(slot),
			"--docs",
			str(docs_by_ref[version.ref]),
			"--baseurl",
			version.path,
			"--canonical-baseurl",
			canonical_baseurl,
			"--expect-version-menu",
		]
		if version.noindex:
			command.append("--expect-noindex")
		if version.disable_analytics:
			command.append("--expect-no-analytics")
		_run_check(command, repo)
	_run_check(
		[sys.executable, "-m", "scripts.check_site_links", str(staging)],
		repo,
	)


def main(argv: Optional[Sequence[str]] = None) -> int:
	"""Build, assemble, and optionally check the versioned documentation."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument(
		"--staging",
		type=Path,
		default=DEFAULT_STAGING,
		help="Assembled site directory (default: build/pages)",
	)
	parser.add_argument(
		"--work-dir",
		type=Path,
		default=DEFAULT_WORK,
		help="Materialization and per-build directory (default: build/version-work)",
	)
	parser.add_argument(
		"--dev-source",
		choices=("worktree", "git"),
		default="worktree",
		help="Build /dev from the checked-out docs (worktree) or git archive main",
	)
	parser.add_argument(
		"--check",
		action="store_true",
		help="Run the rendered localization and internal-link checks",
	)
	args = parser.parse_args(list(argv) if argv is not None else None)
	versions = VERSIONS
	policy_problems = canonical_policy_problems(versions)
	if policy_problems:
		raise SystemExit("Invalid version manifest:\n" + "\n".join(policy_problems))
	dedicated_root = (ROOT / "build").resolve()
	staging, work = validate_output_directories(ROOT, args.staging, args.work_dir)
	prepare_work_directory(work, dedicated_root)

	docs_by_ref: dict[str, Path] = {}
	for ref in sorted({version.ref for version in versions}):
		docs_by_ref[ref] = materialize(ROOT, ref, work, args.dev_source)
		rewrite_research_links(docs_by_ref[ref])
		apply_publication_overlay(docs_by_ref[ref], ref)

	pages = {version.path: discover_page_urls(docs_by_ref[version.ref]) for version in VERSIONS}
	for docs in docs_by_ref.values():
		write_version_pages(docs, pages)

	build_root = work / "build"
	build_root.mkdir(parents=True)
	for version in versions:
		write_overlay(docs_by_ref[version.ref], version, VERSIONS)
		print(f"Building {version.key} from {version.ref} at {version.path or '/'}")
		build_version(ROOT, docs_by_ref[version.ref], version, build_root)

	prepare_staging_directory(staging, dedicated_root)
	assemble(staging, build_root, versions)
	site_url = read_site_url(docs_by_ref[versions[0].ref])
	write_sitemap(staging, site_url, versions, pages)
	write_robots(staging, site_url)
	print(f"Assembled {len(versions)} documentation versions in {staging}")

	if args.check:
		run_checks(staging, ROOT, versions, docs_by_ref)
		print("Versioned documentation checks passed.")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
