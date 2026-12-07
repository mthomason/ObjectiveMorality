# Releasing Objective Morality

This is the maintainer-facing release procedure. It covers the versioning policy, the
one-time account and environment configuration, the release and publication workflows, and
recovery. The engineering is in place, but **nothing has been tagged or published yet**.
No tag, GitHub Release, PyPI project, or TestPyPI project exists, and the name
`objective-morality` is not reserved on either index.

## Status and scope

- The intended first formal release is **0.5.0**. Development milestones 0.1.0 through
  0.4.0 were never tagged or published.
- As of 2026-12-06, `https://pypi.org/pypi/objective-morality/json` and the TestPyPI
  equivalent both returned HTTP 404, so the name appears unclaimed. That is **not** a
  reservation: the name can be taken before the first upload.
- GitHub Releases are independent of PyPI. `release.yml` creates a verified GitHub Release
  and never publishes to a package index.
- Publishing an existing release is a separate, explicitly invoked workflow,
  `.github/workflows/publish.yml`, which accepts a release tag and publishes its verified
  assets. It never rebuilds distributions and never moves or recreates the tag.
- Production publication is disabled until the maintainer configures the `pypi`
  environment, registers the pending publisher, and sets `PYPI_PUBLISH_ENABLED=true`.

## Current repository state (inspected 2026-12-06)

These observations came from the GitHub API, not from assumptions:

| Item | Current state | Action needed |
| --- | --- | --- |
| Repository | Public, default branch `main`, maintainer has admin | None |
| Default `GITHUB_TOKEN` permissions | Read-only | None |
| Environments | Only `github-pages`; `pypi` and `testpypi` do not exist | Create both |
| Repository variables | None | Create the two publish switches when ready |
| Tags | None | Tag `v0.5.0` after merge |
| GitHub Releases | None | Created by the tag push |
| Immutable releases | `enabled: false`, not enforced by the owner | Recommended: enable before the first release |
| PyPI / TestPyPI project | 404 on both indexes | Register the pending publishers |
| PyPI / TestPyPI accounts | Maintainer reports they now exist | Confirm 2FA and publisher registration |

## Remaining maintainer checklist

1. Confirm two-factor authentication is enabled on the PyPI and TestPyPI accounts.
2. Register a pending Trusted Publisher on each index: project `objective-morality`,
   owner `mthomason`, repository `ObjectiveMorality`, workflow `publish.yml`, environment
   `pypi` (PyPI) or `testpypi` (TestPyPI).
3. Create the GitHub environments `pypi` and `testpypi` with required reviewers; restrict
   `pypi` to `v*` tags. Leave **Prevent self-review** disabled for a single maintainer.
4. Enable **immutable releases** for the repository before the first release.
5. Set `PYPI_PUBLISH_ENABLED=true` and `TESTPYPI_PUBLISH_ENABLED=true` only when publication
   is intended.
6. Merge the release-engineering pull request and confirm `main` is green.
7. Tag and push `v0.5.0`; wait for `release.yml` to create and publish the GitHub Release.
8. Optionally run one TestPyPI rehearsal from the tag with `index: testpypi`.
9. Run the production publication from the tag with `index: pypi` and approve the `pypi`
   deployment if reviewers are configured.
10. Verify installation from PyPI, then update the changelog status, README, translations,
    and roadmap.

## Versioning policy (pre-1.0)

The package is on 0.x, so the policy differs from a post-1.0 project.

| Change | 0.x increment | 1.0+ increment |
| --- | --- | --- |
| Backward-compatible correction: fixes a defect with no verdict change for any valid case and no API or contract change | PATCH (`0.x.y` → `0.x.y+1`) | PATCH |
| Additive functionality: new CLI command, new versioned document, new engine, new optional field with a default | MINOR (`0.x.y` → `0.x+1.0`) | MINOR |
| Breaking change to a compatibility promise: renamed or removed export, engine key, `value_str`, JSON field, enum member, CLI section, or URL | MINOR during 0.x | MAJOR |
| Intentional philosophical or numerical change that alters evaluation behavior | MINOR during 0.x | MAJOR |

A philosophical correction is a MINOR during 0.x; it does **not** by itself justify
promoting the project to 1.0.

Classify against **arbitrary valid cases**, not only the bundled regression fixtures. Any
intentional evaluation change must:

1. be explained in the pull request and in `CHANGELOG.md`;
2. add or update a test, updating `tests/fixtures/bundled_verdicts_before.json` when a
   bundled verdict changes;
3. carry the appropriate version increment;
4. note that the engine revision changes.

Adding an engine is not automatically backward-compatible: the runner result gains a
verdict key. Adding a field to an existing versioned document should bump that document's
schema version. Name the affected consumer contract in the changelog.

**Engine revision.** `morals/adapters/revision.py` computes the engine revision as a
SHA-256 over 16 files in a fixed order: `adapters/serialization.py` plus every module under
`morals/philosophy/` (`__init__.py`, `base.py`, `engine.py`, `premises.py`, `runner.py`,
`values.py`, `traditions/__init__.py`, and the eight engine files in `traditions/`). Each
file contributes its path, a NUL byte, its bytes, and another NUL byte. Provider policy,
revision tracking, the CLI, and the non-serialization adapters are excluded. The revision
changes whenever one of those files changes, independently of the package version.

## One-time maintainer configuration

These steps require the maintainer's accounts and explicit action. They are **not**
performed by the implementation pull request.

### 1. PyPI and TestPyPI accounts

The maintainer has created the accounts. Confirm that two-factor authentication is enabled
on both, and that the email addresses are verified.

### 2. Pending Trusted Publishers

On each index, open the account's **Publishing** page (not a project page, because the
project does not exist yet) and add a **pending trusted publisher**:

| Field | Production (PyPI) | Rehearsal (TestPyPI) |
| --- | --- | --- |
| Project name | `objective-morality` | `objective-morality` |
| Owner | `mthomason` | `mthomason` |
| Repository | `ObjectiveMorality` | `ObjectiveMorality` |
| Workflow file | `publish.yml` | `publish.yml` |
| Environment | `pypi` | `testpypi` |

The workflow filename is the actual publishing workflow, not `release.yml`. A pending
publisher does **not** reserve the name. If someone else claims the name first, the pending
publisher is invalidated. The first successful OIDC upload creates the project and converts
the pending publisher into a normal one. There is no long-lived token to store.

### 3. GitHub environments and approval

In the repository settings, create two environments:

- **`pypi`** — required reviewers: the maintainer (or a reviewer team). Restrict
  **deployment branches and tags** to `v*` tags. For a single-maintainer repository, leave
  **Prevent self-review** disabled so the maintainer can approve their own deployment.
  Approval is then a deliberate, audited action, but it is not independent review.
- **`testpypi`** — the same reviewer configuration, restricted to an approved rehearsal
  tag (for example `v*` or a dedicated `v*-test*` pattern).

The three controls are different and must not be conflated:

| Control | What it does | What it does not do |
| --- | --- | --- |
| Repository variable (`PYPI_PUBLISH_ENABLED`) | Explicitly enables the publish job | Approve a deployment or review the artifacts |
| Environment deployment branch/tag rule | Restricts which refs may deploy | Require a human approval |
| Required reviewers | Require a human to approve the deployment | Review the source or verify the artifacts |

**If required reviewers are unavailable on the plan, there is no approval gate.** The
workflow still requires an explicit dispatch from the release tag and the repository
variable, but that is authorization, not independent approval. Do not describe it as
approval. In that situation, use a second maintainer or team as reviewers, or perform an
external manual review before dispatching. Do not weaken the workflow conditions to
compensate.

### 4. Publication enable switches

Both publishing jobs are disabled until the maintainer creates repository variables
(Settings → Secrets and variables → Actions → Variables):

| Variable | Value | Effect |
| --- | --- | --- |
| `PYPI_PUBLISH_ENABLED` | `true` | Allows `publish-pypi` in `publish.yml`. |
| `TESTPYPI_PUBLISH_ENABLED` | `true` | Allows `publish-testpypi` in `publish.yml`. |

A missing or non-`true` variable keeps the corresponding job disabled. GitHub does not
create these variables automatically. Set them only when a publication is intended.

### 5. Immutable releases (recommended)

GitHub immutable releases are generally available. When enabled, a published release's
assets cannot be added, modified, or deleted, and its tag is locked to a commit and cannot
be moved or deleted while the release exists. GitHub also creates a signed release
attestation that `gh release verify` and `gh release verify-asset` can check.

Recommendation: **enable immutable releases for this repository before creating 0.5.0**
(Settings → General → Releases). The current setting is disabled.

- The release workflow creates a **draft**, attaches the assets, and then publishes the
  release. This is compatible with immutable releases; attaching assets directly to an
  already-published immutable release would fail.
- Immutable releases apply prospectively. Enabling the setting does not protect existing
  releases.
- Tag names become permanently associated with the release. This reinforces the rule that a
  tag is never moved, deleted, or re-pushed.
- `publish.yml` reads the release's `isImmutable` field and, when it is true, runs
  `gh release verify` and `gh release verify-asset` in addition to the build-provenance
  check.
- An organization-level policy can enforce the setting. The current inspection reports
  `enforced_by_owner: false`; repository-level enablement is sufficient.

### 6. Action pins

Every third-party action in `release.yml` and `publish.yml` is pinned to an immutable commit
SHA with a version comment. When choosing the SHA, check whether the release tag is
annotated: `git ls-remote --tags <repo> <tag>` prints both the tag object and its `^{}`
peeled commit. Pin the **peeled commit**, not the tag object. For Docker actions, also
confirm that the image is published for that commit tag (for example,
`docker manifest inspect ghcr.io/pypa/gh-action-pypi-publish:<commit>`). To update an
action, verify the new release, replace both the SHA and the comment, and run the workflow
on a pull request before merging.

## Release procedure

### 1. Confirm the version and changelog

1. Confirm `main` is green and the intended source revision is approved.
2. Confirm the `0.5.0` section in `CHANGELOG.md` is current. The release-engineering entries
   are already folded into it; do not leave an `Unreleased` heading in the release commit.
   Do not invent dates. Release notes are read from the section whose heading starts with
   `## X.Y.Z`.
3. Confirm the same version in both places:
   - `pyproject.toml` → `version = "X.Y.Z"`
   - `morals/_version.py` → `__version__ = "X.Y.Z"`
4. Commit any remaining documentation change, open a pull request, and have it reviewed and
   merged. Do not tag from a pull request branch.

### 2. Verify locally

From a clean checkout of the merged commit:

```sh
python3 -m scripts.check
python3 -m scripts.generate_docs --check
python3 -m scripts.check_release --version X.Y.Z
```

`scripts.check` runs ruff, format, mypy, pytest, and the generated-doc check. It must pass.
When documentation changed, also run the production Jekyll build and localized checks:

```sh
cd docs
bundle exec jekyll build
cd ..
python3 scripts/check_localized_site.py docs/_site
```

### 3. Build and test the distributions locally

```sh
python3 -m pip install -e ".[dev,build]"
python3 -m build
python3 -m twine check dist/*
python3 -m scripts.check_release --check-dist dist/*.whl dist/*.tar.gz
```

Then install each artifact into a fresh virtual environment outside the repository and
exercise the console script, the module entry point, and the bundled cases:

```sh
python3 -m venv "/tmp/om wheel venv"
"/tmp/om wheel venv/bin/python" -m pip install --no-deps dist/objective_morality-X.Y.Z-py3-none-any.whl
"/tmp/om wheel venv/bin/morals" --version
"/tmp/om wheel venv/bin/morals" run --case trolley_switch

python3 -m venv "/tmp/om sdist venv"
"/tmp/om sdist venv/bin/python" -m pip install --no-deps dist/objective_morality-X.Y.Z.tar.gz
"/tmp/om sdist venv/bin/python" -m morals --version
"/tmp/om sdist venv/bin/morals" --help
```

The release workflow repeats this on Python 3.9 and 3.13 against the **same** artifacts it
built, so the runtime compatibility promise is tested without rebuilding.

### 4. Tag the approved commit

Only tag a commit that is already on `main`:

```sh
git checkout main
git pull --ff-only
git tag -a vX.Y.Z -m "Objective Morality X.Y.Z"
git push origin vX.Y.Z
```

The tag must be `vX.Y.Z` and must match the package version. The release workflow rejects a
tag that disagrees with `pyproject.toml`/`morals/_version.py` or that is not an ancestor of
`origin/main`.

### 5. Build and create the GitHub Release

A tag push triggers `.github/workflows/release.yml`:

1. **build** — runs the tests and generated-doc check, validates the tag and ancestry,
   builds the wheel and sdist once, runs `twine check` and `scripts.check_release`, writes
   `SHA256SUMS` and the changelog release notes, and uploads the artifacts. `contents: read`
   only.
2. **runtime-check** — installs the same wheel and sdist on Python 3.9 and 3.13 in clean
   environments and exercises all eleven subcommands.
3. **attest** — creates SLSA build provenance for the verified artifacts. It does not run
   for pull requests.
4. **github-release** — verifies the downloaded checksums, creates a **draft** release with
   the wheel, sdist, `SHA256SUMS`, and the changelog notes, then publishes the release. It
   needs `contents: write` plus `actions: read`; it has no OIDC or package-index
   dependency. A failure after the draft is created leaves a draft release, not a public
   one.

The GitHub Release is complete and public before any package-index publication.

### 6. Optional TestPyPI rehearsal

TestPyPI is a **real publication to a separate index**, not a dry run. It is worth one
rehearsal before production because it exercises the OIDC trusted-publisher path, the
protected environment, the artifact retrieval, provenance verification, and the partial-
publication selector. It does not validate the production PyPI publisher itself.

Trigger it from **Actions → Publish → Run workflow**, choose the release **tag** in the
"Use workflow from" control, set `tag` to the same tag, and choose `index: testpypi`.
The workflow rejects any dispatch whose ref is not exactly `refs/tags/<tag>` and rejects a
tag whose commit is not on `main`. The `testpypi` environment must restrict deployments to
that ref, and `TESTPYPI_PUBLISH_ENABLED` must be `true`.

TestPyPI does not permit re-uploading an existing filename for a version. A rehearsal of
0.5.0 consumes that filename on TestPyPI. Repeating a rehearsal requires a **distinct
development version** (for example `0.5.0.dev1`, then `0.5.0.dev2`) with matching version
files, a matching tag, a corresponding GitHub Release, and a `CHANGELOG.md` section headed
`## <version>` (the release workflow reads the notes from that section). Do not assume that
deleting a TestPyPI release frees the filename for reuse.

### 7. Publish to PyPI

Trigger **Actions → Publish → Run workflow** from the release **tag** with the same tag and
`index: pypi`. Approve the `pypi` deployment if required reviewers are configured.

The workflow:

1. checks out the tag and confirms it is on `main`;
2. downloads the wheel, sdist, and `SHA256SUMS` from the **existing GitHub Release**;
3. verifies build provenance with `gh attestation verify`, pinned to
   `.github/workflows/release.yml`, the tag ref, and the tagged commit;
4. verifies immutable-release attestations when that setting is enabled;
5. verifies `SHA256SUMS` and the distribution identity;
6. queries PyPI for the version and selects only files that are not already published;
7. fails closed if a published file has a different digest or an unexpected published file
   is not in the verified set;
8. uploads only the selected files through the protected `pypi` environment using OIDC.

It never rebuilds and never replaces a published file.

### 8. Verify the published artifacts

```sh
python3 -m venv "/tmp/om published venv"
"/tmp/om published venv/bin/python" -m pip install --no-deps objective-morality==X.Y.Z
"/tmp/om published venv/bin/morals" --version
"/tmp/om published venv/bin/python" -m morals --version
"/tmp/om published venv/bin/morals" run --case trolley_switch
"/tmp/om published venv/bin/python" -c "from morals import MoralEngineRunner, load_bundled_case; print(sorted(MoralEngineRunner().run_engines('trolley_switch', load_bundled_case('trolley_switch'))))"
```

Compare the published files' SHA-256 digests with the GitHub Release's `SHA256SUMS` and with
the attestation subject digests. Confirm the PyPI file page shows the MIT license and the
expected Python requirement. Only after the installation is verified, update:

- the **Publication status** paragraph in `CHANGELOG.md`;
- the roadmap and README installation text;
- the translated READMEs and installation documentation;
- optionally, a PyPI version badge in `README.md`.

Do not advertise `pip install objective-morality` before this verification succeeds.

## Trigger and permission model

`release.yml`:

| Trigger | build | runtime-check | attest | GitHub Release |
| --- | --- | --- | --- | --- |
| Pull request | yes | yes | no | no |
| Push to `main` | yes | yes | no | no |
| Push tag `v*` | yes | yes | yes | yes |
| Manual dispatch | yes | yes | yes | no |

`publish.yml` (manual only):

| Input | verify | TestPyPI | PyPI |
| --- | --- | --- | --- |
| `index: testpypi` | yes | after approval and if enabled | no |
| `index: pypi` | yes | no | after approval and if enabled |

- Ordinary pull requests and branch pushes receive `contents: read` only. Fork pull requests
  never receive `id-token` or `attestations` permissions.
- Provenance attestation is limited to tag pushes and manual release builds.
- GitHub Release creation uses `contents: write` plus `actions: read` for artifact
  retrieval.
- The `verify` job in `publish.yml` is unprivileged: `contents: read` and `actions: read`,
  no OIDC. It runs the repository's verification scripts.
- The publish jobs receive `id-token: write` and the matching protected environment; they
  run only standard GitHub and PyPA actions plus `sha256sum`, with no checkout and no
  repository scripts.
- No long-lived credentials are stored.

## Failure recovery

**A failed GitHub Release creation.** Re-run the `github-release` job; it uses the same
downloaded artifacts and checksums. If the draft was created but not published, re-run the
job or publish the draft manually after confirming its assets and checksums.

**A failed publication.** Do not re-run the original release workflow and do not delete or
re-push the tag. Re-run **Actions → Publish** from the same tag. It retrieves the assets
from the GitHub Release, re-verifies provenance and checksums, and publishes only what is
missing. This path does not depend on the original workflow run still being rerunnable.

**Workflow rerun limits.** GitHub allows re-running a workflow run for up to **30 days**
after its initial run, with a maximum of **50 reruns**. Those limits apply to the original
`release.yml` run. `publish.yml` avoids them because it can be dispatched at any later date
and reads the release assets, not the old run's artifacts.

**A broken publishing action pin, after the release tag is immutable.** A Docker action
pinned to an annotated tag object can fail with `manifest unknown` because the registry
tags images by commit, not by the tag object. The fix is to pin the peeled commit (the
`^{}` target of the tag) and confirm the container image exists:

```sh
git ls-remote --tags https://github.com/pypa/gh-action-pypi-publish.git | grep 'v1.14.3'
docker manifest inspect ghcr.io/pypa/gh-action-pypi-publish:7245906fb61fa33a13554f9d5fb856fe61758086
```

Because the release tag and its workflow file cannot be changed, the corrected workflow is
dispatched from a dedicated support tag at the merged fix commit:

1. Merge the narrowly scoped fix to `main`.
2. Create and push `publish-workflow-<version>` (for 0.5.0: `publish-workflow-0.5.0`) at
   the merged fix commit. The workflow accepts either the release tag or this exact support
   tag.
3. Add an **exact** `publish-workflow-<version>` tag deployment policy to both the `pypi`
   and `testpypi` environments. Do not use a wildcard for the support tag.
4. Dispatch `publish.yml` from the support tag with `tag=v<version>` and the intended
   `index`.
5. Confirm the run summary shows two different revisions: the publishing-workflow revision
   (`GITHUB_SHA`, the support tag) and the distribution source revision (`HEAD`, the
   release tag). Provenance is verified against the release tag and its commit, not the
   support tag.
6. Remove the exact support-tag environment policy after publication. Keep the support tag
   as a historical record; it is not a distribution release tag and must never be used to
   move or replace the release tag.

**Partial publication.** The selector queries the target index before uploading. If a file
is already published with the same SHA-256, it is skipped; if a file is missing, it is
uploaded; if a published file has a different digest, or the index has a distribution that
is not in the verified release, the workflow stops and publishes nothing. The selection is
a snapshot: if another publication wins the race, the index rejects the duplicate filename,
which is also fail-closed. Never bypass this with a blind "skip existing" flag.

**A published file is wrong.** Yank the release so installers do not select it, and publish
a corrected version. Never replace a published file: do not delete and re-upload it under
the same version.

**A tag that points at the wrong source.** Never move, delete, and re-push a tag as a retry
mechanism. If nothing has been published, increment the version, correct the source on
`main`, and tag the corrected commit with the new version. If anything has been published,
publish a new patch version. The original tag and its GitHub Release remain as a historical
record.

## Supply-chain notes

- **Provenance and immutable releases.** `release.yml` attests that the artifacts were built
  from the identified workflow and source revision (SLSA provenance). When immutable
  releases are enabled, GitHub also signs a release attestation over the tag, commit, and
  asset digests. `publish.yml` verifies the build provenance on every asset and, when
  available, the release attestation. A consumer can do the same with `gh attestation
  verify`, `gh release verify`, and `gh release verify-asset`. This is source-to-artifact
  provenance, not a byte-for-byte reproducible build; reproducibility has not been tested
  and is not claimed.
- **No default runtime dependencies.** `scripts/check_release.py` parses every
  `Requires-Dist` entry as a PEP 508 requirement and evaluates its marker for Python 3.9
  through 3.13 on Linux, macOS, and Windows. Any dependency that applies without an extra
  is a release failure; extras are permitted.
- **Checksums are released separately.** `SHA256SUMS` lives in `release-meta/`, never in the
  `dist/` directory submitted to an index, because the index accepts only distributions.
- **Setuptools metadata.** The source distribution legitimately contains its
  `objective_morality.egg-info/` metadata. It is not a local build cache and is not
  excluded.
- **Third-party notices.** The package has no runtime dependencies and vendors no
  third-party code, so the distributions carry only the project's MIT `LICENSE`. If a
  future change adds a vendored component, add its notice before the next release.
