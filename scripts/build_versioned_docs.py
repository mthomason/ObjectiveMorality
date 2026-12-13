# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Build the versioned documentation site from tagged Git revisions.

The site at https://om.everydayapps.com is assembled from ten independent
Jekyll builds, each derived from a Git ref and written under a URL prefix:

    root (latest stable)  v0.10.0 baseurl ""       -> /
    development           main    baseurl /dev     -> /dev/
    archived 0.10.0       v0.10.0 baseurl /0.10.0  -> /0.10.0/
    archived 0.9.1        v0.9.1  baseurl /0.9.1   -> /0.9.1/
    archived 0.9          v0.9.0  baseurl /0.9     -> /0.9/
    archived 0.8.1        v0.8.1  baseurl /0.8.1   -> /0.8.1/
    archived 0.8          v0.8.0  baseurl /0.8     -> /0.8/
    archived 0.7          v0.7.0  baseurl /0.7     -> /0.7/
    archived 0.6          v0.6.0  baseurl /0.6     -> /0.6/
    archived 0.5          v0.5.0  baseurl /0.5     -> /0.5/

Jekyll writes each build to its own directory; the orchestrator then copies
the builds into one staging tree. Because every internal link already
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
from datetime import datetime, timezone
from pathlib import Path
from typing import Final, Optional, Sequence
from xml.etree import ElementTree
from xml.sax.saxutils import escape as xml_escape

ROOT: Final = Path(__file__).resolve().parents[1]
DEFAULT_STAGING: Final = ROOT / "build" / "pages"
DEFAULT_WORK: Final = ROOT / "build" / "version-work"
RESEARCH_LINK: Final = re.compile(r"\]\((/research/[^)\s]*)\)")

# A sibling marker records that this builder owns a staging or work directory.
# It is written next to the directory, not inside it, so it is never deployed
# and so staging can be protected without shipping a marker file. A populated
# directory without a matching marker is never deleted.
OWNERSHIP_MARKER_SUFFIX: Final = ".om-build-directory"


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
		label="0.10.0",
		path="",
		ref="v0.10.0",
		release="0.10.0",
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
		key="v0.10.0",
		label="0.10.0",
		path="/0.10.0",
		ref="v0.10.0",
		release="0.10.0",
		archived=True,
		canonical_root=True,
		exclude_extra=("404.html", "CNAME", "robots.txt"),
	),
	Version(
		key="v0.9.1",
		label="0.9.1",
		path="/0.9.1",
		ref="v0.9.1",
		release="0.9.1",
		archived=True,
		exclude_extra=("404.html", "CNAME", "robots.txt"),
	),
	Version(
		key="v0.9",
		label="0.9",
		path="/0.9",
		ref="v0.9.0",
		release="0.9.0",
		archived=True,
		exclude_extra=("404.html", "CNAME", "robots.txt"),
	),
	Version(
		key="v0.8.1",
		label="0.8.1",
		path="/0.8.1",
		ref="v0.8.1",
		release="0.8.1",
		archived=True,
		exclude_extra=("404.html", "CNAME", "robots.txt"),
	),
	Version(
		key="v0.8",
		label="0.8",
		path="/0.8",
		ref="v0.8.0",
		release="0.8.0",
		archived=True,
		exclude_extra=("404.html", "CNAME", "robots.txt"),
	),
	Version(
		key="v0.7",
		label="0.7",
		path="/0.7",
		ref="v0.7.0",
		release="0.7.0",
		archived=True,
		exclude_extra=("404.html", "CNAME", "robots.txt"),
	),
	Version(
		key="v0.6",
		label="0.6",
		path="/0.6",
		ref="v0.6.0",
		release="0.6.0",
		archived=True,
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


def _overlay_text(*lines: str) -> str:
	"""Join source lines exactly for a publication overlay."""
	return "\n".join(lines)


# The 0.8.0, 0.8.1, 0.9.0, 0.9.1, and 0.10.0 publication-status corrections
# were generated from the exact documentation diff between each tag and its
# post-publication main tree. They replace only the sentences and sections that
# changed from "prepared" to "published"; the tag's philosophical and
# verification content is untouched.
_V080_OVERLAY: Final[tuple[tuple[str, str, str], ...]] = tuple(
	(entry[0], entry[1], entry[2])
	for entry in json.loads(
		(Path(__file__).with_name("publication_overlays_v080.json")).read_text(encoding="utf-8")
	)
)
_V081_OVERLAY: Final[tuple[tuple[str, str, str], ...]] = tuple(
	(entry[0], entry[1], entry[2])
	for entry in json.loads(
		(Path(__file__).with_name("publication_overlays_v081.json")).read_text(encoding="utf-8")
	)
)
_V090_OVERLAY: Final[tuple[tuple[str, str, str], ...]] = tuple(
	(entry[0], entry[1], entry[2])
	for entry in json.loads(
		(Path(__file__).with_name("publication_overlays_v090.json")).read_text(encoding="utf-8")
	)
)
_V091_OVERLAY: Final[tuple[tuple[str, str, str], ...]] = tuple(
	(entry[0], entry[1], entry[2])
	for entry in json.loads(
		(Path(__file__).with_name("publication_overlays_v091.json")).read_text(encoding="utf-8")
	)
)
_V0100_OVERLAY: Final[tuple[tuple[str, str, str], ...]] = tuple(
	(entry[0], entry[1], entry[2])
	for entry in json.loads(
		(Path(__file__).with_name("publication_overlays_v0100.json")).read_text(encoding="utf-8")
	)
)

# Narrow, reproducible publication-status corrections applied while a frozen
# tag is materialized. They change only statements about whether a release had
# been published; they never alter historical functionality or findings. The
# same pages are corrected directly on main, so the development build needs no
# overlay.
PUBLICATION_OVERLAYS: Final[dict[str, tuple[tuple[str, str, str], ...]]] = {
	"v0.10.0": _V0100_OVERLAY,
	"v0.9.1": _V091_OVERLAY,
	"v0.9.0": _V090_OVERLAY,
	"v0.8.1": _V081_OVERLAY,
	"v0.8.0": _V080_OVERLAY,
	"v0.7.0": (
		(
			"0.7-acceptance.md",
			'description: "Exact commands and expected outcomes for the prepared 0.7.0 '
			'sufficiency release."',
			'description: "Exact commands, results, and publication evidence for the released '
			'0.7.0 sufficiency release."',
		),
		(
			"0.7-acceptance.md",
			_overlay_text(
				"This is the release acceptance checklist for Objective Morality 0.7.0. It records the checks a",
				"reviewer runs against the prepared source tree and the release artifacts. The 0.6.0 release was the",
				"previous published release; check the project release page for the current publication status. This",
				"checklist records the prepared-release boundary; tagging, publication, and versioned-site promotion",
				"remain separate maintainer-authorized decisions.",
			),
			_overlay_text(
				"This is the release acceptance record for Objective Morality 0.7.0. It began as the checklist a",
				"reviewer runs against the release-preparation source tree and the built artifacts; 0.7.0 was then",
				"tagged and published on 2026-12-09. 0.6.0 is the previous published release. The commands below",
				"remain reproducible, and the publication record at the end records the actual release evidence.",
				"Tagging, publication, and versioned-site promotion were maintainer-authorized; the site promotion",
				"is part of the post-release maintenance change.",
			),
		),
		(
			"0.7-acceptance.md",
			_overlay_text(
				"guide, its Chinese and Spanish mirrors, and the untranslated analysis-semantics page render with the",
				"correct language and reciprocal language links. The analysis pages exist under `/dev/` until 0.7 is",
				"tagged; root analysis URLs are not advertised as stable before then.",
			),
			_overlay_text(
				"guide, its Chinese and Spanish mirrors, and the untranslated analysis-semantics page render with the",
				"correct language and reciprocal language links. After the 0.7.0 promotion, the analysis pages are",
				"stable at the root: `/guides/analyze/` and `/research/analysis-semantics/`.",
			),
		),
		(
			"0.7-acceptance.md",
			_overlay_text(
				"## 10. Prepared-release boundary",
				"",
				"At the prepared-release boundary, confirm:",
				"",
				"- [ ] No philosophical rule, premise contract, bundled case, or bundled verdict changed.",
				"- [ ] `engine_revision()` is unchanged from 0.6.0.",
				"- [ ] The package version is `0.7.0` in `pyproject.toml` and `morals/_version.py`; 0.6.0 was the",
				"  latest published release at this boundary.",
				"- [ ] No tag, GitHub Release, TestPyPI/PyPI upload, or versioned-site promotion had occurred at this",
				"  boundary.",
				"- [ ] No Homebrew tap, formula, badge, or install command was created.",
				"- [ ] The review records actual maintainer testing only when the maintainer reports it.",
				"- [ ] Tagging, GitHub Release creation, TestPyPI/PyPI publication, and versioned-site promotion",
				"  remain separate maintainer-authorized steps.",
				"",
				"Sign-off: commit __________  interpreter __________  date __________",
				"",
				"Recorded maintainer acceptance result: not yet recorded. Do not describe this prepared-release",
				"checklist as a completed acceptance session. See the agent-run verification record below.",
			),
			_overlay_text(
				"## 10. Release boundary and result",
				"",
				"At the published-release boundary:",
				"",
				"- [x] No philosophical rule, premise contract, bundled case, or bundled verdict changed.",
				"- [x] `engine_revision()` remains unchanged from 0.6.0.",
				"- [x] The package version is `0.7.0` in `pyproject.toml` and `morals/_version.py`.",
				"- [x] `v0.7.0` is an annotated tag on `main` at",
				"  `97f436295af17e1793eecd7fae08a4f61c447721`.",
				"- [x] The immutable GitHub Release was published on 2026-12-09; TestPyPI and PyPI serve the same",
				"  verified artifacts, and both publication enable variables are `false` again.",
				"- [x] No Homebrew tap, formula, badge, or install command was created.",
				"- [x] The maintainer reported verifying the merged `main` branch locally on 2026-12-09 with all",
				"  1,400 tests passing, generated documentation current, and release validation successful.",
				"- [x] The post-release maintenance change promotes the versioned-documentation root to 0.7.0 and",
				"  adds the `/0.7/` archive.",
				"",
				"Sign-off: release `v0.7.0`; maintainer verification reported 2026-12-09.",
				"",
				"Maintainer result: the maintainer authorized and completed the tag, GitHub Release, TestPyPI",
				"rehearsal, and PyPI publication. See the publication record below for the independently collected",
				"release and index evidence.",
			),
		),
		(
			"0.7-acceptance.md",
			_overlay_text(
				"## Prepared-release verification record (agent-run, 2026-12-09)",
				"",
				"This is agent-run release-preparation verification against the prepared source tree. It is **not**",
				"the maintainer's hands-on acceptance, which remains pending until the maintainer reports it.",
			),
			_overlay_text(
				"## Pre-tag verification record (agent-run, 2026-12-09)",
				"",
				"This record was collected against the release-preparation source tree before the tag existed. It is",
				"**not** maintainer testing; the maintainer later reported the local verification recorded in section",
				"10. The post-release publication record below records the evidence collected after publication.",
			),
		),
		(
			"0.7-acceptance.md",
			_overlay_text(
				"Recorded maintainer acceptance result: not yet recorded. Do not describe this agent verification as",
				"the maintainer's acceptance session.",
			),
			_overlay_text(
				"The maintainer's later report is recorded in section 10; this pre-tag agent verification is not a",
				"substitute for it.",
				"",
				"## Publication verification record (agent-run, 2026-12-09)",
				"",
				"The following checks were run after publication. They did not rebuild, move, or recreate the tag or",
				"the distributions.",
				"",
				"- Tag and release: `v0.7.0` is an annotated tag whose peeled commit is",
				"  `97f436295af17e1793eecd7fae08a4f61c447721` on `main`. The GitHub Release is published, immutable,",
				"  and carries the wheel, sdist, and `SHA256SUMS`; it was published at `2026-12-09T19:25:32Z`.",
				"- Release workflow: run `48385128612` completed successfully, including build and verification,",
				"  runtime checks on Python 3.11 and 3.15, attestation, and GitHub Release creation.",
				"- Publication workflows: TestPyPI run `48386347819` and PyPI run `48386451444` completed",
				"  successfully. Each verified the release assets before uploading and skipped the other index.",
				"- Digests: both indexes and the GitHub Release assets match `SHA256SUMS`:",
				"",
				"  | Artifact | SHA-256 | Size |",
				"  | --- | --- | ---: |",
				"  | `objective_morality-0.7.0-py3-none-any.whl` | "
				"`dbe66d5795d1d9c4028784ab0cc78c30ea3093cf52ea784d5eb5c640741d4d1c` | 308,726 bytes |",
				"  | `objective_morality-0.7.0.tar.gz` | "
				"`f253e367c60c0bcbdd4b08d63d7d9b55902a136d17648b77b1e35d8e52cc6009` | 404,164 bytes |",
				"",
				"  Published upload times: TestPyPI `2026-12-09T19:33:21Z` (wheel) and `2026-12-09T19:33:22Z`",
				"  (sdist); PyPI `2026-12-09T19:34:24Z` (wheel) and `2026-12-09T19:34:26Z` (sdist). The",
				"  `SHA256SUMS` asset has SHA-256",
				"  `163a248a60e748dfe9d48a4e3a73109d8325a6e8671597cbd7ac82098c95162b`.",
				"- Provenance: `gh release verify v0.7.0` and `gh release verify-asset v0.7.0` succeeded for both",
				"  artifacts. `gh attestation verify` succeeded with signer workflow",
				"  `mthomason/ObjectiveMorality/.github/workflows/release.yml`, source ref `refs/tags/v0.7.0`, and",
				"  source digest `97f4362`; the verified subjects are the two digests above.",
				"- Fresh installs: agent-run fresh isolated installations from PyPI on CPython 3.13.9 and TestPyPI on",
				"  CPython 3.15.2 reported 0.7.0, ran `morals run --case trolley_switch`, ran `morals analyze` in text",
				"  and JSON for a partial Kantian assessment, and called `analyze_sufficiency` and",
				"  `build_sufficiency_document` from the installed package. Both installations returned",
				"  `strictly_determined: true` and produced byte-identical output.",
				"- Publication switches: `PYPI_PUBLISH_ENABLED` and `TESTPYPI_PUBLISH_ENABLED` are `false`.",
				"- Documentation promotion: the maintenance change sets `/` to `v0.7.0`, adds `/0.7/` as the",
				"  root-canonical duplicate, and changes `/0.6/` to self-canonical. `/dev/` remains unreleased,",
				"  noindex, analytics-free, and excluded from the sitemap.",
				"- Post-release maintenance verification: `python3 -m scripts.check` passed 1,402 tests and the",
				"  generated-docs check; the five-version site build passed localization, canonical, sitemap, and",
				"  internal-link checks for 325 pages.",
				"",
				"The pre-tag local build recorded above used wheel",
				"`e450f6fcde83fd32b7d4036552286b4c4f5624531ca807d3966487bdcb534271` and sdist",
				"`85e98f5edfce746dfe6a1e131b427c9ea5b7081556097a8bb154b6ed7fe87b82`. The tagged release rebuilt",
				"fresh artifacts, so the published digests in this section are the authoritative ones; the",
				"distributions are not claimed to be byte-for-byte reproducible.",
			),
		),
		(
			"reference.md",
			_overlay_text(
				"are exact. It is not a claim of logical sufficiency; the separate 0.7.0 prepared-release report in",
				"`analyze_sufficiency` examines finite and symbolic sufficiency.",
			),
			_overlay_text(
				"are exact. It is not a claim of logical sufficiency; the separate 0.7.0 sufficiency report in",
				"`analyze_sufficiency` examines finite and symbolic sufficiency.",
			),
		),
		(
			"reference.md",
			"The prepared 0.7.0 surface adds `analyze_sufficiency`, `build_sufficiency_document`,",
			"The 0.7.0 release adds `analyze_sufficiency`, `build_sufficiency_document`,",
		),
		(
			"reference.md",
			"Objective Morality 0.7.0 is the version documented here. The 0.6.0 release was the previous "
			"published release; check the project release page for the current publication status. Both require "
			"Python 3.11 or later and have no runtime dependencies. The 0.5.0 artifacts remain available on "
			"[PyPI](https://pypi.org/project/objective-morality/) with their historical Python 3.9 compatibility "
			"and predate the assessment, selection, and adapter surfaces. If your package index still serves "
			"0.5.0, use a checkout of the 0.6.0 tag until it is updated.",
			_overlay_text(
				"Objective Morality 0.7.0 is the current published release (2026-12-09). 0.6.0 is the previous",
				"published release. Both require Python 3.11 or later and have no runtime dependencies. The 0.5.0",
				"artifacts remain available on [PyPI](https://pypi.org/project/objective-morality/) with their",
				"historical Python 3.9 compatibility and predate the assessment, selection, and adapter surfaces.",
			),
		),
		(
			"reference.md",
			_overlay_text(
				"The prepared 0.7.0 release adds the separate sufficiency report without changing the 0.6",
				"evaluation path. `analyze_sufficiency`, `morals analyze`, and the versioned sufficiency",
				"document report finite determination over a declared domain, relevance, established and",
				"hypothetical reasons, acquisition, audited symbolic proofs, selected-profile determination,",
				"and budget use. The 0.6.0 release was the previous published release; check the release page for the",
				"current status of 0.7.0. Correlated priors are deferred to 0.8 because their",
				"measured construction memory exceeded the approved ceilings.",
			),
			_overlay_text(
				"The 0.7.0 release adds the separate sufficiency report without changing the 0.6",
				"evaluation path. `analyze_sufficiency`, `morals analyze`, and the versioned sufficiency",
				"document report finite determination over a declared domain, relevance, established and",
				"hypothetical reasons, acquisition, audited symbolic proofs, selected-profile determination,",
				"and budget use. 0.7.0 was published on 2026-12-09; 0.6.0 is the previous published release.",
				"Correlated priors are deferred to 0.8 because their measured construction memory exceeded the",
				"approved ceilings.",
			),
		),
		(
			"reference.md",
			"- **Start the 0.6 workflow:** [Start with the 0.6 release]({{ '/guides/getting-started/' | "
			"relative_url }}) walks through assessments, selection, adapters, and audit replay.",
			"- **Start the current workflow:** [Start with the current release]({{ '/guides/getting-started/' | "
			"relative_url }}) walks through assessments, selection, adapters, audit replay, and the sufficiency "
			"report.",
		),
		(
			"reference.md",
			"- **Prepare acceptance:** the [0.6 maintainer acceptance checklist]({{ '/design/0.6-acceptance/' | "
			"relative_url }}) gives exact commands and expected outcomes for the post-performance-review session; "
			"the [0.7.0 release acceptance checklist]({{ '/design/0.7-acceptance/' | relative_url }}) covers the "
			"prepared-release boundary.",
			"- **Review acceptance:** the [0.6 maintainer acceptance checklist]({{ '/design/0.6-acceptance/' | "
			"relative_url }}) gives exact commands and expected outcomes for the post-performance-review session; "
			"the [0.7.0 release acceptance and publication record]({{ '/design/0.7-acceptance/' | relative_url }}) "
			"covers the completed release and verified publication.",
		),
		(
			"roadmap.md",
			"| Release status | Objective Morality 0.7.0 is the version documented here; 0.6.0 was the previous "
			"published release. Check the release page for current publication status. The immutable 0.5.0 "
			"[GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.5.0) remains "
			"available with verified provenance and identical TestPyPI/PyPI digests |",
			"| Release status | Objective Morality 0.7.0 is the current published release, published on "
			"2026-12-09. 0.6.0 is the previous published release. The immutable 0.5.0 [GitHub Release]"
			"(https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.5.0) remains available with "
			"verified provenance and identical TestPyPI/PyPI digests |",
		),
		(
			"roadmap.md",
			_overlay_text(
				"The 0.6.0 release implements the premise, assessment, selection, adapter,",
				"and replay layer. The 0.7.0 release preparation implements the sufficiency product surface. The",
				"remaining work is split deliberately: 0.8 philosophical improvement and later integration.",
			),
			_overlay_text(
				"The 0.6.0 release implements the premise, assessment, selection, adapter,",
				"and replay layer. The 0.7.0 release, published on 2026-12-09, implements the sufficiency product",
				"surface. The remaining work is split deliberately: 0.8 philosophical improvement and later",
				"integration.",
			),
		),
		(
			"roadmap.md",
			"Implemented in the 0.7.0 release preparation. Readiness in the 0.6 evaluation path still means the "
			"selected",
			"Released in 0.7.0. Readiness in the 0.6 evaluation path still means the selected",
		),
		(
			"roadmap.md",
			_overlay_text(
				"The 0.6.0 release was the previous published release; check the release page for the current status of",
				"0.7.0. The release engagement is separate from this documentation and implementation work.",
			),
			_overlay_text(
				"0.7.0 is the current published release. 0.8 work has not begun; it is separate from the 0.7.0",
				"documentation and implementation work.",
			),
		),
		(
			"getting-started.md",
			_overlay_text(
				"This walkthrough uses the 0.6 architecture: typed premise contracts, assessment documents, selected",
				"profiles, determined and undetermined decisions, and selected research adapters.",
			),
			_overlay_text(
				"This walkthrough uses the 0.7 architecture: typed premise contracts, assessment documents, selected",
				"profiles, determined and undetermined decisions, selected research adapters, and the separate",
				"sufficiency report.",
			),
		),
		(
			"getting-started.md",
			_overlay_text(
				"**Version notice.** This documentation covers Objective Morality 0.7.0. The 0.6.0 release was the",
				"previous published release; check the project release page for the current publication status.",
				"Objective Morality requires Python 3.11 or later. The earlier 0.5.0 package remains available with",
				"its historical complete-case workflow. If your package index still serves 0.5.0, use a checkout of",
				"the 0.6.0 tag or `main` for this walkthrough until the index is updated.",
			),
			_overlay_text(
				"**Version notice.** This documentation covers Objective Morality 0.7.0, the current published",
				"release (2026-12-09). The 0.6.0 release is the previous published release. Objective Morality",
				"requires Python 3.11 or later. The earlier 0.5.0 package remains available with its historical",
				"complete-case workflow. The examples below use a clone so you can run them against the source tree;",
				"`python3 -m pip install objective-morality` installs the same 0.7.0 package from PyPI.",
			),
		),
		(
			"getting-started.md",
			"The prepared 0.7.0 release provides the separate sufficiency report: the typed",
			"The 0.7.0 release provides the separate sufficiency report: the typed",
		),
		(
			"index.md",
			"Install the package with `python3 -m pip install objective-morality`. Objective Morality requires "
			"Python 3.11 or later and has no runtime dependencies. The 0.5.0 artifacts remain available with their "
			"historical Python 3.9 compatibility. If your package index still serves 0.5.0, use a checkout of the "
			"0.6.0 tag until it is updated.",
			"Install the package with `python3 -m pip install objective-morality`. Objective Morality 0.7.0 is "
			"the current published release (2026-12-09), requires Python 3.11 or later, and has no runtime "
			"dependencies. The 0.6.0 and 0.5.0 artifacts remain available; 0.5.0 retains its historical Python 3.9 "
			"compatibility.",
		),
		(
			"index.md",
			_overlay_text(
				"    <strong>Try the 0.6 workflow</strong>",
				"    <span>Inspect requirements, write a minimal assessment, select traditions, and see determined "
				"and undetermined decisions.</span>",
			),
			_overlay_text(
				"    <strong>Try the current workflow</strong>",
				"    <span>Inspect requirements, write a minimal assessment, select traditions, and see determined "
				"and undetermined decisions, including the sufficiency report.</span>",
			),
		),
		(
			"premise-contracts.md",
			_overlay_text(
				"are implemented. The separate sufficiency report, relevance, and adaptive premise acquisition are",
				"implemented in the 0.7.0 release preparation over explicit finite domains, explicit models, and audited",
				"symbolic fragments. The APIs here are additive and do not change any verdict.",
			),
			_overlay_text(
				"are implemented. The separate sufficiency report, relevance, and adaptive premise acquisition were",
				"released in 0.7.0 over explicit finite domains, explicit models, and audited symbolic fragments. The",
				"APIs here are additive and do not change any verdict.",
			),
		),
		(
			"premise-contracts.md",
			_overlay_text(
				"- The CLI and selected adapters expose these APIs. The separate `morals analyze` path in the prepared",
				"  0.7.0 release provides finite and symbolic sufficiency, relevance, reasons, and acquisition",
				"  over explicit domains and models; it is not part of the 0.6 readiness result.",
			),
			_overlay_text(
				"- The CLI and selected adapters expose these APIs. The separate `morals analyze` path in the 0.7.0",
				"  release provides finite and symbolic sufficiency, relevance, reasons, and acquisition over",
				"  explicit domains and models; it is not part of the 0.6 readiness result.",
			),
		),
		(
			"research/premise-sufficiency.md",
			"**0.7.0 release-preparation status.** The analysis layer is now implemented as a separate product "
			"surface:",
			"**0.7.0 release status.** The analysis layer is implemented as a separate product surface:",
		),
		(
			"research/premise-sufficiency.md",
			_overlay_text(
				"The repository's public release remains 0.6.0 while the 0.7.0 release is prepared. See",
				"[Analysis semantics]({{ '/research/analysis-semantics/' | relative_url }}) for the vocabulary and",
				"[Analyze a case]({{ '/guides/analyze/' | relative_url }}) for runnable examples.",
			),
			_overlay_text(
				"The 0.7.0 release was published on 2026-12-09 and is the current public release. See",
				"[Analysis semantics]({{ '/research/analysis-semantics/' | relative_url }}) for the vocabulary and",
				"[Analyze a case]({{ '/guides/analyze/' | relative_url }}) for runnable examples.",
			),
		),
		(
			"research/index.md",
			'5. [Reproduce the experiments]({{ "/research/reproduce/" | relative_url }}) — run the public probes '
			"against 0.6.0.",
			'5. [Reproduce the experiments]({{ "/research/reproduce/" | relative_url }}) — run the public probes '
			"against 0.7.0.",
		),
		(
			"research/index.md",
			_overlay_text(
				"  cross-checks, and the 0.6 representational layer. The separate sufficiency report is implemented",
				"  in the 0.7.0 release preparation. *Research pass complete; implementation status updated for 0.7",
				"  development.*",
			),
			_overlay_text(
				"  cross-checks, and the 0.6 representational layer. The separate sufficiency report was released in",
				"  0.7.0. *Research pass complete; implementation status updated for the 0.7 release.*",
			),
		),
		(
			"research/reproduce.md",
			'description: "Run the research probes against Objective Morality 0.6.0 and reproduce the recorded '
			"observations without the maintainer's private research library.\"",
			'description: "Run the research probes against Objective Morality 0.7.0 and reproduce the recorded '
			"observations without the maintainer's private research library.\"",
		),
		(
			"research/reproduce.md",
			_overlay_text(
				"- Objective Morality 0.6.0: `python3 -m pip install objective-morality==0.6.0`, or a checkout",
				"  where `pip install -e .` has been run.",
			),
			_overlay_text(
				"- Objective Morality 0.7.0 (current): `python3 -m pip install objective-morality==0.7.0`, or a",
				"  checkout where `pip install -e .` has been run. The 0.6.0 release remains on PyPI if you need the",
				"  exact historical transcript version.",
			),
		),
		(
			"research/reproduce.md",
			_overlay_text(
				"Each script prints the package version and the engine source revision first. The 0.6.0 transcripts",
				"below were generated from the 0.6.0 source. The earlier 0.5.0 release printed `0.5.0` and revision",
				"`46bc6bff8bb6427532c223bdb99e1ba927d00a34fc0250a2f48e75ef973e3292`; the historical observations",
				'remain in [Engine experiments]({{ "/research/experiments/" | relative_url }}). The revision differs '
				"because the 0.6",
				"architecture adds modules to the hashed source, while the engine rules and verdicts are unchanged.",
				"Compare against the revision printed by the source you actually installed, not against a hard-coded",
				"release hash.",
			),
			_overlay_text(
				"Each script prints the package version and the engine source revision first. The 0.6.0 transcripts",
				"below were generated from the 0.6.0 source. The 0.7.0 release keeps the same engine source revision,",
				"so running the probes against 0.7.0 should produce the same observations with `0.7.0` printed instead",
				"of `0.6.0`. The earlier 0.5.0 release printed `0.5.0` and revision",
				"`46bc6bff8bb6427532c223bdb99e1ba927d00a34fc0250a2f48e75ef973e3292`; the historical observations",
				'remain in [Engine experiments]({{ "/research/experiments/" | relative_url }}). The revision differs '
				"because the 0.6",
				"architecture adds modules to the hashed source, while the engine rules and verdicts are unchanged.",
				"Compare against the revision printed by the source you actually installed, not against a hard-coded",
				"release hash.",
			),
		),
		(
			"design/premise-architecture.md",
			_overlay_text(
				"0.6.0 was released and published on 2026-12-08. This document remains the durable design record,",
				"and its earlier sections",
				"describe the 0.5 starting point rather than the current runtime.",
			),
			_overlay_text(
				"0.6.0 was released and published on 2026-12-08; 0.7.0 was released and published on 2026-12-09.",
				"This document remains the durable design record, and its earlier sections",
				"describe the 0.5 starting point rather than the current runtime.",
			),
		),
		(
			"design/premise-architecture.md",
			"**0.7 implementation note.** The 0.7.0 release preparation implemented the analysis layer this design",
			"**0.7 implementation note.** The 0.7.0 release implements the analysis layer this design",
		),
		(
			"research/agents-mcp.md",
			"3. **Determine what is already settled.** The 0.7.0 release preparation provides the finite and "
			"symbolic",
			"3. **Determine what is already settled.** The 0.7.0 release provides the finite and symbolic",
		),
		(
			"research/agents-mcp.md",
			"**0.7.0 release-preparation update (2026-12-09).** The sufficiency report is now a public additive "
			"API and",
			"**0.7.0 release update (2026-12-09).** The sufficiency report is now a public additive API and",
		),
		(
			"research/limitations.md",
			"2. **Sufficiency layer (0.7)** — implemented in the 0.7.0 release preparation as",
			"2. **Sufficiency layer (0.7)** — released in 0.7.0 as",
		),
		(
			"research/limitations.md",
			_overlay_text(
				"The first recommendation is now implemented in the 0.6.0 release. The sufficiency, relevance, and",
				"acquisition layer is implemented in the 0.7.0 release preparation, within the finite-domain, explicit",
				"model, and audited symbolic scopes those surfaces document. The earlier research findings and their",
			),
			_overlay_text(
				"The first recommendation is now implemented in the 0.6.0 release. The sufficiency, relevance, and",
				"acquisition layer was released in 0.7.0, within the finite-domain, explicit model, and audited",
				"symbolic scopes those surfaces document. The earlier research findings and their",
			),
		),
		(
			"research/next-steps.md",
			"- **Sufficiency layer (0.7).** Implemented in the 0.7.0 release preparation as `analyze_sufficiency`",
			"- **Sufficiency layer (0.7).** Released in 0.7.0 as `analyze_sufficiency`",
		),
		(
			"zh/getting-started.md",
			"本教程使用 0.6 架构：类型化前提契约、评估文档、已选画像、确定与未确定的判断，以及已选研究适配器。",
			"本教程使用 0.7 架构：类型化前提契约、评估文档、已选画像、确定与未确定的判断、已选研究适配器，"
			"以及独立的充分性报告。",
		),
		(
			"zh/getting-started.md",
			_overlay_text(
				"**版本说明。** 本文档涵盖 Objective Morality 0.7.0。0.6.0 是上一个已发布版本；当前发布状态",
				"请查看项目发布页面。Objective Morality 要求 Python 3.11 或更高版本。较早的 0.5.0 包仍可用于",
				"历史完整案例流程。若包索引仍提供 0.5.0，请从 0.6.0 标签或 `main` 的代码检出使用本教程，直到",
				"索引更新。",
			),
			_overlay_text(
				"**版本说明。** 本文档涵盖 Objective Morality 0.7.0，即当前已发布版本（2026-12-09）。0.6.0 是",
				"上一个已发布版本。Objective Morality 要求 Python 3.11 或更高版本。较早的 0.5.0 包仍可用于历史",
				"完整案例流程。下面的示例使用代码检出，以便针对源代码树运行；`python3 -m pip install",
				"objective-morality` 会从 PyPI 安装相同的 0.7.0 包。",
			),
		),
		(
			"zh/getting-started.md",
			"准备好的 0.7.0 发布提供独立的充分性报告：类型化的 `analyze_sufficiency` API、`morals analyze` 与",
			"0.7.0 发布提供独立的充分性报告：类型化的 `analyze_sufficiency` API、`morals analyze` 与",
		),
		(
			"zh/index.md",
			"用 `python3 -m pip install objective-morality` 安装。Objective Morality 0.6.0 要求 Python 3.11 "
			"或更高版本，且没有运行时依赖。0.5.0 工件仍可用，并保留其历史 Python 3.9 兼容性。若包索引仍提供 "
			"0.5.0，请在更新前从 0.6.0 标签的代码检出使用。",
			"用 `python3 -m pip install objective-morality` 安装。Objective Morality 0.7.0 是当前已发布版本"
			"（2026-12-09），要求 Python 3.11 或更高版本，且没有运行时依赖。0.6.0 与 0.5.0 工件仍可获取；"
			"0.5.0 保留其历史 Python 3.9 兼容性。",
		),
		(
			"zh/index.md",
			_overlay_text(
				"    <strong>试用 0.6 流程</strong>",
				"    <span>查看引擎要求，编写最小评估，选择传统，并观察确定与未确定的判断。</span>",
			),
			_overlay_text(
				"    <strong>试用当前流程</strong>",
				"    <span>查看引擎要求，编写最小评估，选择传统，观察确定与未确定的判断，并了解充分性报告。</span>",
			),
		),
		(
			"zh/reference.md",
			"但就绪不等于逻辑充分；独立的 0.7.0 准备版本报告 `analyze_sufficiency` 检查有限与符号充分性。",
			"但就绪不等于逻辑充分；独立的 0.7.0 充分性报告 `analyze_sufficiency` 检查有限与符号充分性。",
		),
		(
			"zh/reference.md",
			"已准备的 0.7.0 发布增加独立的充分性报告：`analyze_sufficiency`、`morals analyze` 与带版本的"
			"充分性文档。",
			"0.7.0 发布增加独立的充分性报告：`analyze_sufficiency`、`morals analyze` 与带版本的充分性文档。",
		),
		(
			"zh/reference.md",
			"Objective Morality 0.7.0 是本文档记录的版本。0.6.0 是上一个已发布版本；当前发布状态请查看项目"
			"发布页面。两者都要求 Python 3.11 或更高版本，且没有运行时依赖。0.5.0 工件仍可在 "
			"[PyPI](https://pypi.org/project/objective-morality/) 上获得，保留其历史 Python 3.9 兼容性，并且"
			"不包含评估、选择与适配器接口。若包索引仍提供 0.5.0，请在更新前从 0.6.0 标签的代码检出使用。",
			"Objective Morality 0.7.0 是当前已发布版本（2026-12-09）。0.6.0 是上一个已发布版本。两者都要求 "
			"Python 3.11 或更高版本，且没有运行时依赖。0.5.0 工件仍可在 "
			"[PyPI](https://pypi.org/project/objective-morality/) 上获得，保留其历史 Python 3.9 兼容性，并且"
			"不包含评估、选择与适配器接口。",
		),
		(
			"zh/reference.md",
			"已准备的 0.7.0 接口新增 `analyze_sufficiency`、`build_sufficiency_document`、`SufficiencyAnalysis`、",
			"0.7.0 发布新增 `analyze_sufficiency`、`build_sufficiency_document`、`SufficiencyAnalysis`、",
		),
		(
			"zh/research.md",
			'5. [复现实验]({{ "/research/reproduce/" | relative_url }}) — 用 0.6.0 版本亲自运行公开的实验探针。',
			'5. [复现实验]({{ "/research/reproduce/" | relative_url }}) — 用 0.7.0 版本亲自运行公开的实验探针。',
		),
		(
			"zh/research.md",
			"0.7.0 发布准备现已提供独立的充分性报告、相关性与显式模型的获取分析；它们不属于 0.6 就绪，也不产生",
			"0.7.0 发布现已提供独立的充分性报告、相关性与显式模型的获取分析；它们不属于 0.6 就绪，也不产生",
		),
		(
			"zh/roadmap.md",
			"| 发布状态 | Objective Morality 0.7.0 是本文档记录的版本；0.6.0 是上一个已发布版本。当前发布状态"
			"请查看发布页面。不可变的 0.5.0 [GitHub Release]"
			"(https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.5.0) 仍可用，并保留经过验证的来源"
			"以及 TestPyPI 与 PyPI 上相同的摘要 |",
			"| 发布状态 | Objective Morality 0.7.0 是当前已发布版本，于 2026-12-09 发布。0.6.0 是上一个已发布"
			"版本。不可变的 0.5.0 [GitHub Release]"
			"(https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.5.0) 仍可用，并保留经过验证的来源"
			"以及 TestPyPI 与 PyPI 上相同的摘要 |",
		),
		(
			"zh/roadmap.md",
			"0.6.0 版本已实现前提、评估、选择、适配器与重放层。0.7.0 发布准备已实现充分性产品界面。其余工作分为 "
			"0.8 哲学改进和更晚的集成。",
			"0.6.0 版本已实现前提、评估、选择、适配器与重放层。0.7.0 于 2026-12-09 发布，实现了充分性产品界面。"
			"其余工作分为 0.8 哲学改进和更晚的集成。",
		),
		(
			"zh/roadmap.md",
			"已在开发线中实现。0.6 评估路径中的就绪仍然表示所选引擎要求的前提是精确值；新的 `analyze`",
			"已在 0.7.0 中发布。0.6 评估路径中的就绪仍然表示所选引擎要求的前提是精确值；新的 `analyze`",
		),
		(
			"zh/roadmap.md",
			"0.6.0 是上一个已发布版本；0.7.0 的当前状态请查看发布页面。发布工作与本文档及实现工作相互独立。",
			"0.7.0 是当前已发布版本。0.8 工作尚未开始，它与 0.7.0 的文档及实现工作相互独立。",
		),
		(
			"es/getting-started.md",
			_overlay_text(
				"Este recorrido usa la arquitectura 0.6: contratos tipados de premisas, documentos de evaluación,",
				"perfiles seleccionados, decisiones determinadas e indeterminadas, y adaptadores de investigación",
				"seleccionados.",
			),
			_overlay_text(
				"Este recorrido usa la arquitectura 0.7: contratos tipados de premisas, documentos de evaluación,",
				"perfiles seleccionados, decisiones determinadas e indeterminadas, adaptadores de investigación",
				"seleccionados y el informe de suficiencia separado.",
			),
		),
		(
			"es/getting-started.md",
			_overlay_text(
				"**Aviso de versión.** Esta documentación cubre Objective Morality 0.7.0. La versión 0.6.0 fue la",
				"anterior versión publicada; consulta la página de la versión del proyecto para conocer el estado",
				"actual de publicación. Objective Morality requiere Python 3.11 o posterior. El paquete anterior 0.5.0",
				"sigue disponible con su flujo histórico de caso completo. Si tu índice de paquetes todavía sirve",
				"0.5.0, usa una copia de la etiqueta 0.6.0 o de `main` para este recorrido hasta que se actualice el",
				"índice.",
			),
			_overlay_text(
				"**Aviso de versión.** Esta documentación cubre Objective Morality 0.7.0, la versión publicada actual",
				"(2026-12-09). La versión 0.6.0 es la anterior versión publicada. Objective Morality requiere Python",
				"3.11 o posterior. El paquete anterior 0.5.0 sigue disponible con su flujo histórico de caso completo.",
				"Los ejemplos siguientes usan un clon para ejecutarse contra el árbol de código;",
				"`python3 -m pip install objective-morality` instala el mismo paquete 0.7.0 desde PyPI.",
			),
		),
		(
			"es/getting-started.md",
			"La preparación de 0.7.0 ya ofrece el informe de suficiencia separado: la API tipada",
			"La versión 0.7.0 ofrece el informe de suficiencia separado: la API tipada",
		),
		(
			"es/index.md",
			"Instala el paquete con `python3 -m pip install objective-morality`. Objective Morality 0.6.0 requiere "
			"Python 3.11 o posterior y no tiene dependencias en tiempo de ejecución. Los artefactos 0.5.0 siguen "
			"disponibles con su compatibilidad histórica con Python 3.9. Si tu índice de paquetes todavía sirve "
			"0.5.0, usa una copia de la etiqueta 0.6.0 hasta que se actualice.",
			"Instala el paquete con `python3 -m pip install objective-morality`. Objective Morality 0.7.0 es la "
			"versión publicada actual (2026-12-09), requiere Python 3.11 o posterior y no tiene dependencias en "
			"tiempo de ejecución. Los artefactos 0.6.0 y 0.5.0 siguen disponibles; 0.5.0 conserva su compatibilidad "
			"histórica con Python 3.9.",
		),
		(
			"es/index.md",
			_overlay_text(
				"    <strong>Prueba el flujo 0.6</strong>",
				"    <span>Inspecciona requisitos, escribe una evaluación mínima, selecciona tradiciones y observa "
				"decisiones determinadas e indeterminadas.</span>",
			),
			_overlay_text(
				"    <strong>Prueba el flujo actual</strong>",
				"    <span>Inspecciona requisitos, escribe una evaluación mínima, selecciona tradiciones, observa "
				"decisiones determinadas e indeterminadas y consulta el informe de suficiencia.</span>",
			),
		),
		(
			"es/reference.md",
			_overlay_text(
				"Indeterminado no es `NEUTRAL`. `validate_assessment_for` informa preparación, pero estar preparado no",
				"es suficiencia lógica; el informe separado de la preparación de 0.7.0 en `analyze_sufficiency`",
				"examina la suficiencia finita y simbólica.",
			),
			_overlay_text(
				"Indeterminado no es `NEUTRAL`. `validate_assessment_for` informa preparación, pero estar preparado no",
				"es suficiencia lógica; el informe separado de suficiencia de 0.7.0 en `analyze_sufficiency`",
				"examina la suficiencia finita y simbólica.",
			),
		),
		(
			"es/reference.md",
			"La preparación de 0.7.0 añade el informe de suficiencia separado: la API `analyze_sufficiency`,",
			"La versión 0.7.0 añade el informe de suficiencia separado: la API `analyze_sufficiency`,",
		),
		(
			"es/reference.md",
			"Objective Morality 0.7.0 es la versión documentada aquí. La versión 0.6.0 fue la anterior versión "
			"publicada; consulta la página de la versión del proyecto para conocer el estado actual de publicación. "
			"Ambas versiones requieren Python 3.11 o posterior y no tienen dependencias en tiempo de ejecución. Los "
			"artefactos 0.5.0 siguen disponibles en [PyPI](https://pypi.org/project/objective-morality/) con su "
			"compatibilidad histórica con Python 3.9 y son anteriores a las superficies de evaluación, selección y "
			"adaptadores. Si tu índice de paquetes todavía sirve 0.5.0, usa una copia de la etiqueta 0.6.0 hasta "
			"que se actualice.",
			"Objective Morality 0.7.0 es la versión publicada actual (2026-12-09). La versión 0.6.0 es la anterior "
			"versión publicada. Ambas requieren Python 3.11 o posterior y no tienen dependencias en tiempo de "
			"ejecución. Los artefactos 0.5.0 siguen disponibles en "
			"[PyPI](https://pypi.org/project/objective-morality/) con su compatibilidad histórica con Python 3.9 y "
			"son anteriores a las superficies de evaluación, selección y adaptadores.",
		),
		(
			"es/reference.md",
			"La superficie preparada de 0.7.0 añade `analyze_sufficiency`, `build_sufficiency_document`,",
			"La versión 0.7.0 añade `analyze_sufficiency`, `build_sufficiency_document`,",
		),
		(
			"es/research.md",
			'5. [Reproducir los experimentos]({{ "/research/reproduce/" | relative_url }}) — ejecuta las pruebas '
			"públicas con la versión 0.6.0.",
			'5. [Reproducir los experimentos]({{ "/research/reproduce/" | relative_url }}) — ejecuta las pruebas '
			"públicas con la versión 0.7.0.",
		),
		(
			"es/research.md",
			_overlay_text(
				"no demuestra que la información disponible sea lógicamente insuficiente. La preparación de 0.7.0",
				"ya ofrece el informe de suficiencia separado, la relevancia y el análisis de adquisición con modelos",
				"explícitos; no sustituyen la preparación de 0.6 y no producen un consenso ni un veredicto agregado.",
			),
			_overlay_text(
				"no demuestra que la información disponible sea lógicamente insuficiente. La versión 0.7.0 ya ofrece",
				"el informe de suficiencia separado, la relevancia y el análisis de adquisición con modelos explícitos;",
				"no sustituyen la preparación de 0.6 y no producen un consenso ni un veredicto agregado.",
			),
		),
		(
			"es/roadmap.md",
			"| Estado de publicación | Objective Morality 0.7.0 es la versión documentada aquí; 0.6.0 fue la "
			"anterior versión publicada. Consulta la página de la versión para conocer el estado actual de "
			"publicación. La [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.5.0) "
			"inmutable 0.5.0 sigue disponible con procedencia verificada y los mismos digests en TestPyPI y PyPI |",
			"| Estado de publicación | Objective Morality 0.7.0 es la versión publicada actual, publicada el "
			"2026-12-09. 0.6.0 es la anterior versión publicada. La [GitHub Release]"
			"(https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.5.0) inmutable 0.5.0 sigue disponible "
			"con procedencia verificada y los mismos digests en TestPyPI y PyPI |",
		),
		(
			"es/roadmap.md",
			"La versión 0.6.0 implementa la capa de premisas, evaluaciones, selección, adaptadores y repetición. La "
			"preparación de 0.7.0 implementa la superficie de producto de suficiencia. El trabajo restante se divide "
			"en mejora filosófica 0.8 e integración posterior.",
			"La versión 0.6.0 implementa la capa de premisas, evaluaciones, selección, adaptadores y repetición. La "
			"versión 0.7.0, publicada el 2026-12-09, implementa la superficie de producto de suficiencia. El trabajo "
			"restante se divide en mejora filosófica 0.8 e integración posterior.",
		),
		(
			"es/roadmap.md",
			"Implementado en la línea de desarrollo. Estar preparado en la ruta de evaluación 0.6 sigue",
			"Publicado en 0.7.0. Estar preparado en la ruta de evaluación 0.6 sigue",
		),
		(
			"es/roadmap.md",
			"La versión 0.6.0 fue la anterior versión publicada; consulta la página de la versión para conocer el "
			"estado actual de 0.7.0. El trabajo de publicación es independiente de este trabajo de documentación e "
			"implementación.",
			"0.7.0 es la versión publicada actual. El trabajo de 0.8 aún no ha comenzado; es independiente del "
			"trabajo de documentación e implementación de 0.7.0.",
		),
	),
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


def check_stable_agent_guide(docs: Path, version: Version, repo: Path) -> None:
	"""Refuse to publish a stable guide for an obsolete plugin mechanism.

	The root documentation comes from the latest stable core tag, but the
	Claude Code plugin is versioned independently. Its current installation
	guidance is supplied by a publication overlay. When the plugin version is
	advanced without updating that overlay, the stable guide would keep
	describing the previous mechanism. Fail the build instead.
	"""
	if version.key != "latest":
		return
	launch = json.loads((repo / "integrations" / "launch.json").read_text(encoding="utf-8"))
	plugin_version = str(launch["plugin"]["version"])
	expectations = (
		("agents.md", "| Plugin | " + plugin_version + " (current) |"),
		("es/agents.md", "| Plugin | " + plugin_version + " (actual) |"),
		("zh/agents.md", "| 插件 | " + plugin_version + "（当前） |"),
	)
	obsolete = (
		"`.claude-plugin/plugin.json`, `.mcp.json`",
		"`.claude-plugin/plugin.json`、`.mcp.json`",
	)
	problems = []
	for relative_path, version_row in expectations:
		path = docs / relative_path
		text = path.read_text(encoding="utf-8")
		if version_row not in text:
			problems.append(
				relative_path
				+ " does not identify plugin "
				+ plugin_version
				+ " in its compatibility table; update scripts/publication_overlays_v0100.json."
			)
		if "mcp/objective-morality.mcpb" not in text:
			problems.append(
				relative_path
				+ " does not describe the MCP bundle installation; update the publication overlay."
			)
		for phrase in obsolete:
			if phrase in text:
				problems.append(
					relative_path
					+ " still describes the obsolete .mcp.json plugin layout: "
					+ phrase
					+ "."
				)
	if problems:
		raise SystemExit("Stable agent guide check failed:\n" + "\n".join(problems))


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


def marker_path(path: Path) -> Path:
	"""Return the sibling ownership marker for a staging or work directory."""
	return path.parent / (path.name + OWNERSHIP_MARKER_SUFFIX)


def is_owned(path: Path) -> bool:
	"""Return True when the marker beside path names this exact directory."""
	marker = marker_path(path)
	if marker.is_symlink() or not marker.is_file():
		return False
	try:
		recorded = marker.read_text(encoding="utf-8").strip()
	except OSError:
		return False
	return recorded == str(path)


def write_marker(path: Path) -> None:
	"""Create this builder's ownership marker without overwriting anything.

	An existing marker that names this exact directory is reused untouched. A
	symlink, an unrelated file, a directory, or any other existing object at the
	marker path is refused. A new marker is created exclusively, so a concurrent
	creation cannot be overwritten either.
	"""
	marker = marker_path(path)
	if marker.is_symlink():
		raise SystemExit(f"Refusing to follow a symlinked ownership marker: {marker}")
	if marker.exists():
		if marker.is_file():
			try:
				recorded = marker.read_text(encoding="utf-8").strip()
			except OSError:
				recorded = ""
			if recorded == str(path):
				return
		raise SystemExit(f"Refusing to overwrite an unrelated ownership marker: {marker}")
	try:
		with marker.open("x", encoding="utf-8") as handle:
			handle.write(str(path) + "\n")
	except FileExistsError as error:
		raise SystemExit(
			f"Refusing to overwrite an ownership marker created concurrently: {marker}"
		) from error


def _is_populated(path: Path) -> bool:
	"""Return True when path exists and contains at least one entry."""
	return path.exists() and any(path.iterdir())


def _migration_backup(path: Path) -> Path:
	"""Return an unused, timestamped sibling name for a preserved backup."""
	stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
	base = f"{path.name}.pre-ownership-{stamp}"
	candidate = path.with_name(base)
	counter = 1
	while candidate.exists() or candidate.is_symlink():
		candidate = path.with_name(f"{base}-{counter}")
		counter += 1
	return candidate


def migrate_unmarked_directory(path: Path) -> Path:
	"""Preserve an unmarked populated directory by renaming it aside."""
	backup = _migration_backup(path)
	path.rename(backup)
	marker = marker_path(path)
	if marker.exists() or marker.is_symlink():
		marker.rename(_migration_backup(marker))
	return backup


def validate_output_directories(
	repo: Path, staging: Path, work: Path, migrate_unmarked: bool = False
) -> tuple[Path, Path]:
	"""Validate staging and work paths before any filesystem mutation.

	Only the repository's ``build/`` tree and the system temporary directories
	are allowed, and only in subdirectories dedicated to this builder. The
	repository, its ancestors, the home directory, the filesystem root, the
	temporary roots, and repository source trees are rejected. Symlinked build
	roots and symlinked output directories are rejected. A populated directory
	must carry this builder's ownership marker; an unmarked one is rejected
	unless ``migrate_unmarked`` is set and it lives under ``build/``, in which
	case the preparation step preserves it by renaming it aside.
	"""
	repo = repo.resolve()
	raw_build_root = repo / "build"
	if raw_build_root.is_symlink():
		raise SystemExit(f"Refusing to use a symlinked build root: {raw_build_root}")
	build_root = raw_build_root.resolve()
	temp_roots = tuple({Path(tempfile.gettempdir()).resolve(), Path("/tmp").resolve()})
	home = Path.home().resolve()
	filesystem_root = Path("/").resolve()

	def one(label: str, raw: Path) -> Path:
		provided = Path(raw).expanduser()
		if provided.is_symlink():
			raise SystemExit(f"Refusing to use a symlinked {label}: {provided}")
		path = provided.resolve()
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
	for label, path in (("staging", staging_path), ("work", work_path)):
		if not _is_populated(path) or is_owned(path):
			continue
		if migrate_unmarked and _is_within(path, build_root):
			continue
		raise SystemExit(
			f"Refusing to replace the populated {label} directory {path}: it has no "
			"builder ownership marker. Rerun with --migrate-unmarked-output to rename "
			"existing output aside without deleting it."
		)
	return staging_path, work_path


def _prepare_owned_directory(
	path: Path, build_root: Path, migrate_unmarked: bool, label: str
) -> None:
	"""Create a clean, marked directory without deleting unowned content."""
	if path.is_symlink():
		raise SystemExit(f"Refusing to use a symlinked {label} directory: {path}")
	if _is_populated(path) and not is_owned(path):
		if not (migrate_unmarked and _is_within(path, build_root)):
			raise SystemExit(
				f"Refusing to delete the populated {label} directory {path}: it has no "
				"builder ownership marker. Rerun with --migrate-unmarked-output to "
				"preserve it under a timestamped name."
			)
		migrate_unmarked_directory(path)
	elif path.exists():
		shutil.rmtree(path)
	path.mkdir(parents=True)
	write_marker(path)


def prepare_work_directory(work: Path, build_root: Path, migrate_unmarked: bool = False) -> None:
	"""Create a clean work directory this builder owns."""
	_prepare_owned_directory(work, build_root, migrate_unmarked, "work")


def prepare_staging_directory(
	staging: Path, build_root: Path, migrate_unmarked: bool = False
) -> None:
	"""Create a clean staging directory without deleting user content."""
	_prepare_owned_directory(staging, build_root, migrate_unmarked, "staging")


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
	parser.add_argument(
		"--migrate-unmarked-output",
		action="store_true",
		help=(
			"Preserve existing unmarked staging/work output by renaming it aside "
			"under a timestamped name, then create fresh marked directories"
		),
	)
	args = parser.parse_args(list(argv) if argv is not None else None)
	versions = VERSIONS
	policy_problems = canonical_policy_problems(versions)
	if policy_problems:
		raise SystemExit("Invalid version manifest:\n" + "\n".join(policy_problems))
	dedicated_root = (ROOT / "build").resolve()
	staging, work = validate_output_directories(
		ROOT, args.staging, args.work_dir, args.migrate_unmarked_output
	)
	prepare_work_directory(work, dedicated_root, args.migrate_unmarked_output)
	prepare_staging_directory(staging, dedicated_root, args.migrate_unmarked_output)

	docs_by_ref: dict[str, Path] = {}
	for ref in sorted({version.ref for version in versions}):
		docs_by_ref[ref] = materialize(ROOT, ref, work, args.dev_source)
		rewrite_research_links(docs_by_ref[ref])
		apply_publication_overlay(docs_by_ref[ref], ref)

	for version in versions:
		check_stable_agent_guide(docs_by_ref[version.ref], version, ROOT)

	pages = {version.path: discover_page_urls(docs_by_ref[version.ref]) for version in VERSIONS}
	for docs in docs_by_ref.values():
		write_version_pages(docs, pages)

	build_root = work / "build"
	build_root.mkdir(parents=True)
	for version in versions:
		write_overlay(docs_by_ref[version.ref], version, VERSIONS)
		print(f"Building {version.key} from {version.ref} at {version.path or '/'}")
		build_version(ROOT, docs_by_ref[version.ref], version, build_root)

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
