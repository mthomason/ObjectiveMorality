# Releasing Objective Morality

This is the maintainer-facing release procedure. It covers the versioning policy, the
one-time account and environment configuration, and the exact steps for building,
verifying, releasing, and recovering. The engineering is in place; **nothing in this
document has been executed yet**. No tag, GitHub Release, PyPI project, or TestPyPI project
exists, and the name `objective-morality` is not reserved on either index.

## Status and scope

- The intended first formal release is **0.5.0**. Development milestones 0.1.0 through
  0.4.0 were never tagged or published.
- As of 2026-12-06, `https://pypi.org/pypi/objective-morality/json` and the TestPyPI
  equivalent both returned HTTP 404, so the name appears unclaimed. That is **not** a
  reservation: the name can be taken before the first upload.
- GitHub Releases are independent of PyPI. A maintainer can create a verified GitHub
  Release without creating a PyPI account or configuring Trusted Publishing.
- Production publishing is disabled until the `pypi` environment and pending publisher are
  configured and a maintainer explicitly approves the deployment.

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

These steps are **not** performed by this repository's implementation work. They require
the maintainer's accounts and explicit approval.

### 1. PyPI and TestPyPI accounts

Create an account on <https://pypi.org> and on <https://test.pypi.org>. Enable two-factor
authentication on both.

### 2. Pending Trusted Publishers

On each index, open the account's **Publishing** page (not a project page, because the
project does not exist yet) and add a **pending trusted publisher**:

| Field | Production (PyPI) | Rehearsal (TestPyPI) |
| --- | --- | --- |
| Project name | `objective-morality` | `objective-morality` |
| Owner | `mthomason` | `mthomason` |
| Repository | `ObjectiveMorality` | `ObjectiveMorality` |
| Workflow file | `release.yml` | `release.yml` |
| Environment | `pypi` | `testpypi` |

A pending publisher does **not** reserve the name. If someone else claims the name first,
the pending publisher is invalidated. The first successful OIDC upload creates the project
and converts the pending publisher into a normal one. There is no long-lived token to store.

### 3. GitHub environments

In the repository settings, create two environments:

- **`pypi`** — required reviewers: the maintainer. For a single-maintainer repository,
  leave **Prevent self-review** disabled so the maintainer can approve their own
  deployment. Approval remains a deliberate, audited gate even when the approver is the
  same person. Optionally restrict the deployment branch to `v*` tags.
- **`testpypi`** — the same reviewer configuration, restricted to the branch or tag used
  for rehearsals.

If GitHub's deployment protection rules are unavailable on the plan, the `environment`
still records the deployment, and the job's `if:` conditions and required approval remain
the safety boundary. Do not weaken the `if:` conditions to compensate.

Restrict each environment's **deployment branches and tags** to the refs that may publish:
`pypi` to `v*` tags and `testpypi` to the approved rehearsal branch or tag.

### 4. Publication enable switches

Production and TestPyPI publication are disabled until the maintainer creates repository
variables (Settings → Secrets and variables → Actions → Variables):

| Variable | Value | Effect |
| --- | --- | --- |
| `PYPI_PUBLISH_ENABLED` | `true` | Allows the `pypi-publish` job to run after a successful GitHub Release. |
| `TESTPYPI_PUBLISH_ENABLED` | `true` | Allows the `testpypi-publish` job to run on an approved manual dispatch. |

A missing or non-`true` variable keeps the corresponding publishing job disabled even if
the tag or manual input is present. GitHub does not create these variables automatically.

### 5. Action pins

Every third-party action in `.github/workflows/release.yml` is pinned to an immutable
commit SHA with a version comment. To update one, verify the new release, replace both the
SHA and the comment, and run the workflow on a pull request before merging.

## Release procedure

### 1. Prepare the version and changelog

1. Confirm `main` is green and the intended source revision is approved.
2. Fold the `Unreleased — release engineering` entries into the `0.5.0` section of
   `CHANGELOG.md` (the version stays 0.5.0) and remove the `Unreleased` heading for the
   release commit. Do not invent dates. The generated release notes read the section whose
   heading starts with `## X.Y.Z`.
3. Set the same version in both places:
   - `pyproject.toml` → `version = "X.Y.Z"`
   - `morals/_version.py` → `__version__ = "X.Y.Z"`
4. Commit with a scoped message, open a pull request, and have it reviewed and merged. Do
   not tag from a pull request branch.

### 2. Verify locally

From a clean checkout of the merged commit:

```sh
python3 -m scripts.check
python3 -m scripts.generate_docs --check
python3 -m scripts.check_release --version X.Y.Z
```

`scripts.check` runs ruff, format, mypy, pytest, and the generated-doc check. It must pass.
The production Jekyll build and the localized checks run in CI (`docs-build.yml`) and in
step 5 below; run them locally as well when documentation changed:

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

The tag must be `vX.Y.Z` and must match the package version. The workflow's build job
rejects a tag that disagrees with `pyproject.toml`/`morals/_version.py` or that is not an
ancestor of `origin/main`.

### 5. Let the workflow build and create the GitHub Release

A tag push triggers `.github/workflows/release.yml`:

1. **build** — runs the tests and generated-doc check, validates the tag and ancestry,
   builds the wheel and sdist once, runs `twine check` and `scripts.check_release`,
   writes `SHA256SUMS` and the changelog release notes, and uploads the artifacts. This
   job has `contents: read` only.
2. **runtime-check** — installs the same wheel and sdist on Python 3.9 and 3.13 in clean
   environments and exercises all eleven subcommands.
3. **attest** — creates SLSA build provenance for the verified artifacts. It does not run
   for pull requests.
4. **github-release** — verifies the downloaded checksums and creates the GitHub Release
   with the wheel, sdist, `SHA256SUMS`, and the changelog notes. It needs only
   `contents: write`; it has no OIDC, PyPI, or environment dependency.
5. **pypi-publish** — depends on a successful GitHub Release, waits for the `pypi`
   environment approval, then publishes the same verified wheel and sdist through Trusted
   Publishing. It also requires `PYPI_PUBLISH_ENABLED=true`.

The GitHub Release is completed before the PyPI job starts. A failed PyPI approval or
upload does not block or remove the GitHub Release.

### 6. Publish to PyPI (separate authorization)

The `pypi-publish` job appears only for a tag push. Approve the `pypi` deployment in the
Actions UI. The job downloads the artifacts produced by the build job, verifies
`SHA256SUMS`, and uploads with OIDC. It never rebuilds.

### 7. Verify the published artifacts

```sh
python3 -m pip install --no-deps objective-morality==X.Y.Z
python3 -m morals --version
python3 -m morals run --case trolley_switch
```

Also compare the published files' SHA-256 digests with `SHA256SUMS` from the GitHub
Release. Confirm the PyPI file page shows the MIT license and the expected Python
requirement. Then update the **Publication status** paragraph in `CHANGELOG.md` so it no
longer says the release is pending, and commit that documentation change on `main`.

### 8. TestPyPI rehearsals (optional, explicitly authorized)

TestPyPI is a **real publication to a separate index**, not a dry run. It has its own
`testpypi` environment and approval.

Trigger it only from **Actions → Release → Run workflow** on an approved branch or tag with
`publish_test` enabled. The `testpypi` environment must restrict deployments to that ref,
and `TESTPYPI_PUBLISH_ENABLED` must be `true`. A manual dispatch never creates a GitHub
Release and never publishes to production PyPI, even when the ref is a tag, because the
release and PyPI jobs require a `push` event.

TestPyPI does not permit re-uploading an existing filename for a version. Repeating a
rehearsal requires a **distinct development version** (for example `0.5.0.dev1`, then
`0.5.0.dev2`), changed in both version files on the rehearsal branch. Do not assume that
deleting a TestPyPI release frees the filename for reuse.

## Trigger and permission model

| Trigger | build | runtime-check | attest | GitHub Release | PyPI | TestPyPI |
| --- | --- | --- | --- | --- | --- | --- |
| Pull request | yes | yes | no | no | no | no |
| Push to `main` | yes | yes | no | no | no | no |
| Push tag `v*` | yes | yes | yes | yes | after approval and if enabled | no |
| Manual dispatch, `publish_test: false` | yes | yes | yes | no | no | no |
| Manual dispatch, `publish_test: true` | yes | yes | yes | no | no | after approval and if enabled |

- Ordinary pull requests and branch pushes receive `contents: read` only. Fork pull requests
  never receive `id-token` or `attestations` permissions.
- Provenance attestation is limited to tag pushes and manual release builds.
- GitHub Release creation uses `contents: write` plus `actions: read` for artifact
  retrieval.
- PyPI and TestPyPI publication use `id-token: write` and the matching protected
  environment; no long-lived credentials are stored. `actions: read` retrieves the
  artifacts, and the PyPI job also has `contents: read` only so it can recover expired
  artifacts from the GitHub Release.
- Repository-controlled code is executed only in the unprivileged `build` and
  `runtime-check` jobs. The publishing jobs download artifacts (or recover them from the
  GitHub Release), verify checksums, and call the publishing action.

## Failure recovery

**A failed PyPI publication.** Do not delete or re-push the release tag. Re-run only the
failed `pypi-publish` job from the same workflow run; it re-downloads the original
artifacts and verifies their checksums. If the run's artifacts have expired, the job
automatically recovers the verified wheel, sdist, and `SHA256SUMS` from the GitHub Release
created earlier in the same release, then verifies the checksums before publishing.
Rebuilding is a last resort and produces a new verification, not the original artifacts;
do not publish rebuilt files if the GitHub Release assets are available.

**Partial publication.** PyPI rejects an existing filename, so never try to replace a
published file. Compare the published files' digests with `SHA256SUMS`; if the existing
files match, upload only the missing files from the verified set (for example, point
`packages-dir` at a directory containing only the missing artifact). If a published file is
wrong, **yank** the release so installers do not select it, and publish a corrected version.
Never replace a published file: do not delete and re-upload it under the same version.

**A failed GitHub Release creation.** Re-run the `github-release` job; it uses the same
downloaded artifacts and checksums.

**A tag that points at the wrong source.** Never move, delete, and re-push a tag as a retry
mechanism. If the tagged source is wrong and nothing has been published, increment the
version, correct the source on `main`, and tag the corrected commit with the new version.
If anything has been published, publish a new patch version. The original tag and its
GitHub Release remain as a historical record.

## Supply-chain notes

- **Provenance, not reproducibility.** The workflow attests that the published artifacts
  were built from the identified workflow and source revision (SLSA provenance), and PyPI
  adds its own Trusted Publishing attestation. A consumer can use these to check that a
  downloaded file came from this repository and tag rather than from an unrelated build.
  The provenance is tied to the repository, workflow file, and environment; it does not
  prove that the source is correct or that the build is byte-for-byte reproducible.
  Byte-for-byte reproducibility has not been tested and is not claimed.
- **Checksums are released separately.** `SHA256SUMS` lives in `release-meta/`, never in the
  `dist/` directory submitted to PyPI, because the index accepts only distributions.
- **Setuptools metadata.** The source distribution legitimately contains its
  `objective_morality.egg-info/` metadata. It is not a local build cache and is not
  excluded.
- **Third-party notices.** The package has no runtime dependencies and vendors no
  third-party code, so the distributions carry only the project's MIT `LICENSE`. If a
  future change adds a vendored component, add its notice before the next release.
