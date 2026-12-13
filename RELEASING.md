# Releasing Objective Morality

This is the maintainer-facing release procedure. It covers the versioning policy, the
one-time account and environment configuration, the release and publication workflows,
versioned documentation, and recovery. **Objective Morality 0.5.0 was released on 2026-12-07,
0.6.0 on 2026-12-08, 0.7.0 on 2026-12-09, and 0.8.0 on 2026-12-10**; the procedure below is the
reference for future releases and recovery.

## Status and scope

- **0.10.0 and `objective-morality-mcp` 0.1.0 (published 2026-12-13).** Core `v0.10.0` and server
  `mcp-v0.1.0` are immutable GitHub Releases, published to TestPyPI and PyPI, with the 0.10.0
  Homebrew formula published in `mthomason/homebrew-tap` at commit `92d50d9`. The MCP Registry listing
  `io.github.mthomason/objective-morality` is active. The versioned-documentation root promotion
  remains a separate maintainer-reviewed PR. All four publication switches are `false`. See the
  publication record below.

- **0.9.1** is published as an immutable
  [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.9.1), on
  [TestPyPI](https://test.pypi.org/project/objective-morality/0.9.1/), and on
  [PyPI](https://pypi.org/project/objective-morality/0.9.1/). The GitHub Release, both indexes,
  and the original artifacts carry the same SHA-256 digests:

  | Artifact | SHA-256 |
  | --- | --- |
  | `objective_morality-0.9.1-py3-none-any.whl` | `c484bf5ad0dd9d6720e2cf1e076c3dc39f73d5e98322afb3674b7c28b6f65d4a` |
  | `objective_morality-0.9.1.tar.gz` | `f6c1eb63aabd3f397e6f64870b12e7c32fec276d625b666c4cff804153490a1b` |

  The formula is published in `mthomason/homebrew-tap` at commit `991fd0c` and installs the same
  verified sdist.

- **0.9.0** is published as an immutable
  [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.9.0), on
  [TestPyPI](https://test.pypi.org/project/objective-morality/0.9.0/), and on
  [PyPI](https://pypi.org/project/objective-morality/0.9.0/). The GitHub Release, both indexes,
  and the original artifacts carry the same SHA-256 digests:

  | Artifact | SHA-256 |
  | --- | --- |
  | `objective_morality-0.9.0-py3-none-any.whl` | `f12d0597c105dbaac47177c8e14134b26849a43fa17df8597aee59577597bf5c` |
  | `objective_morality-0.9.0.tar.gz` | `f1300def2acb927b5665c5bea71328e60725a0e4e7bf1068df1145dd88c2caa9` |

  The formula is published in `mthomason/homebrew-tap` and installs the same verified sdist.

- **0.8.1** is published as an immutable
  [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.8.1), on
  [TestPyPI](https://test.pypi.org/project/objective-morality/0.8.1/), and on
  [PyPI](https://pypi.org/project/objective-morality/0.8.1/). The GitHub Release, both indexes,
  and the original artifacts carry the same SHA-256 digests:

  | Artifact | SHA-256 |
  | --- | --- |
  | `objective_morality-0.8.1-py3-none-any.whl` | `2e00e3f1025bec7d9b8e059af99cf20b01d14e637491bd006b2dc5a3dea75f85` |
  | `objective_morality-0.8.1.tar.gz` | `af60fa4a0ace87f21e79be5ac3ea25ee5a343607e941a8c5f49a9e8baf604098` |

  The formula is published in `mthomason/homebrew-tap` and installs the same verified sdist.

- **0.8.0** is published as an immutable
  [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.8.0), on
  [TestPyPI](https://test.pypi.org/project/objective-morality/0.8.0/), and on
  [PyPI](https://pypi.org/project/objective-morality/0.8.0/). The GitHub Release, both indexes,
  and the original artifacts carry the same SHA-256 digests:

  | Artifact | SHA-256 |
  | --- | --- |
  | `objective_morality-0.8.0-py3-none-any.whl` | `c72171a6b237ef0ab6591adbb7c8f7cccf3d08da5a5607d542ec7446881b9e16` |
  | `objective_morality-0.8.0.tar.gz` | `028a4f09605885d9f63804fe127fda74944707dbaee922225c92e2bde457fd53` |

  The formula is published in `mthomason/homebrew-tap` and installs the same verified sdist.

- **0.7.0** is published as an immutable
  [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.7.0), on
  [TestPyPI](https://test.pypi.org/project/objective-morality/0.7.0/), and on
  [PyPI](https://pypi.org/project/objective-morality/0.7.0/). The GitHub Release, both
  indexes, and the original artifacts carry the same SHA-256 digests:

  | Artifact | SHA-256 |
  | --- | --- |
  | `objective_morality-0.7.0-py3-none-any.whl` | `dbe66d5795d1d9c4028784ab0cc78c30ea3093cf52ea784d5eb5c640741d4d1c` |
  | `objective_morality-0.7.0.tar.gz` | `f253e367c60c0bcbdd4b08d63d7d9b55902a136d17648b77b1e35d8e52cc6009` |

- **0.6.0** remains published as an immutable
  [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.6.0), on
  [TestPyPI](https://test.pypi.org/project/objective-morality/0.6.0/), and on
  [PyPI](https://pypi.org/project/objective-morality/0.6.0/), with the same SHA-256 digests:

  | Artifact | SHA-256 |
  | --- | --- |
  | `objective_morality-0.6.0-py3-none-any.whl` | `a59be0d25021a8c8f5591c9729a5175611b7dcd8fbf133fd7f424763a3d74f21` |
  | `objective_morality-0.6.0.tar.gz` | `0f7a7cdc073dcc72322e67206073ecf7e0ec1c9f4e007f5b67ca9e0023a2b80e` |

- **0.5.0** remains published as an immutable
  [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.5.0), on
  TestPyPI, and on PyPI with the same digests on each.
- Development milestones 0.1.0 through 0.4.0 were never tagged or published. They now carry
  retrospective `milestone-*` tags (see **Historical milestone tags**); those tags are not
  releases.
- GitHub Releases are independent of PyPI. `release.yml` creates a verified GitHub Release
  and never publishes to a package index.
- Documentation deployment is independent of package publication. `pages.yml` builds the
  versioned site; it never packages or uploads a distribution. See **Versioned documentation**.
- Publishing an existing release is a separate, explicitly invoked workflow,
  `.github/workflows/publish.yml`, which accepts a release tag and publishes its verified
  assets. It never rebuilds distributions and never moves or recreates the tag.
- Production publication is disabled by default: `PYPI_PUBLISH_ENABLED` and
  `TESTPYPI_PUBLISH_ENABLED` are `false` until a maintainer enables them for an authorized
  publication, then returns them to `false`.

## Current repository state (verified 2026-12-13)

| Item | Current state |
| --- | --- |
| Repository | Public, default branch `main`, maintainer has admin |
| Default `GITHUB_TOKEN` permissions | Read-only |
| Environments | `pypi` and `testpypi`, each with required reviewer `mthomason`, self-review allowed, and `v*` + `mcp-v*` tag deployment policies; `github-pages` with a `main` branch policy (the Pages source is GitHub Actions) |
| Trusted Publishers | `objective-morality` uses `publish.yml`; the separately versioned `objective-morality-mcp` pending publishers were configured by the maintainer for `mcp-publish.yml` with `pypi`/`testpypi` environments |
| Repository variables | `PYPI_PUBLISH_ENABLED=false`, `TESTPYPI_PUBLISH_ENABLED=false`, `MCP_PYPI_PUBLISH_ENABLED=false`, and `MCP_TESTPYPI_PUBLISH_ENABLED=false` (all returned to false after the 0.10.0/MCP publications), `PAGES_DEPLOY_ENABLED=true` |
| Documentation deployment | GitHub Actions (`pages.yml`); Pages source is **GitHub Actions**. The 0.10.0 promotion PR moves the root to `v0.10.0`, adds `/0.10.0/`, makes `/0.9.1/` self-canonical, and preserves every earlier archive; deployment occurs only after the maintainer merges that PR |
| Tags | `v0.5.0` through `v0.10.0` (core releases), `mcp-v0.1.0` (server release); `publish-workflow-0.5.0` (historical recovery tag); `milestone-0.1.0` through `milestone-0.4.0` (retrospective history, not releases) |
| GitHub Releases | `v0.5.0` through `v0.10.0`, plus `mcp-v0.1.0`, published and immutable; `v0.10.0` remains Latest |
| Immutable releases | `enabled: true` |
| PyPI / TestPyPI projects | `objective-morality` 0.5.0–0.10.0 and `objective-morality-mcp` 0.1.0 published on both |
| Support-tag policy | Removed after publication; the exact `publish-workflow-0.5.0` tag remains as a historical record |
| Branch protection | None existed before the release; unchanged |
| Next release | Web integration remains future work. |

## First-release record (completed 2026-12-07)

1. Confirmed two-factor authentication on the PyPI and TestPyPI accounts.
2. Registered pending Trusted Publishers: project `objective-morality`, owner `mthomason`,
   repository `ObjectiveMorality`, workflow `publish.yml`, environment `pypi`/`testpypi`.
3. Created the GitHub environments with required reviewer `mthomason`, self-review allowed,
   and `v*` tag restrictions.
4. Enabled immutable releases before the release.
5. Enabled both publication variables for the authorized publication and disabled them
   afterward.
6. Merged the release-engineering pull request and confirmed `main` was green.
7. Tagged `v0.5.0`; `release.yml` built, verified, attested, and created the GitHub Release.
8. Rehearsed on TestPyPI from the dedicated recovery tag, then published the same artifacts
   to PyPI.
9. Verified installation from PyPI, then updated the changelog, README, translations,
   roadmap, and this procedure.

See **Release procedure** for the repeatable steps and **Failure recovery** for the
publishing-workflow recovery path used by 0.5.0.

## 0.6.0 publication record (completed 2026-12-08)

Verified after publication, without rebuilding or moving anything:

1. `v0.6.0` is an annotated tag whose peeled commit is
   `b47e33def5ceb45a4a3c33c95c99987df5617045` on `main`.
2. The GitHub Release is published (`isDraft: false`), immutable (`isImmutable: true`), and
   carries the wheel, the sdist, and `SHA256SUMS`.
3. The `release.yml` jobs (`build`, `runtime-check`, `attest`, `github-release`) completed
   successfully for the tag.
4. PyPI and TestPyPI both serve 0.6.0 with digests identical to the release assets and to
   `SHA256SUMS`.
5. `gh attestation verify` succeeds for both artifacts against `release.yml`, source ref
   `refs/tags/v0.6.0`, and source digest `b47e33d`. `gh release verify` succeeds for the
   immutable-release attestation.
6. Fresh isolated installations from both indexes report version 0.6.0 and run `morals
   --help`, `morals engines`, `morals run --case trolley_switch`, `morals analyze --case
   trolley_switch --engine kantian`, and the Python API.
7. `PYPI_PUBLISH_ENABLED` and `TESTPYPI_PUBLISH_ENABLED` are both `false` again.

## 0.7.0 publication record (completed 2026-12-09)

Verified after publication without rebuilding, moving, or recreating anything:

1. `v0.7.0` is an annotated tag whose peeled commit is
   `97f436295af17e1793eecd7fae08a4f61c447721` on `main`.
2. The GitHub Release is published (`isDraft: false`), immutable (`isImmutable: true`), and carries
   the wheel, the sdist, and `SHA256SUMS`. It was published at `2026-12-09T19:25:32Z`.
3. The `release.yml` jobs (`build`, `runtime-check` on Python 3.11 and 3.15, `attest`, and
   `github-release`) completed successfully in run
   [`48385128612`](https://github.com/mthomason/ObjectiveMorality/actions/runs/48385128612).
4. The TestPyPI rehearsal succeeded in publish run `48386347819`; the production PyPI publication
   succeeded in publish run `48386451444`. Both runs verified the release assets before uploading,
   and the other index's job was skipped by the selector.
5. TestPyPI serves 0.7.0 with upload times `2026-12-09T19:33:21Z` (wheel) and
   `2026-12-09T19:33:22Z` (sdist). PyPI serves 0.7.0 with upload times `2026-12-09T19:34:24Z`
   (wheel) and `2026-12-09T19:34:26Z` (sdist). Both indexes, the GitHub Release assets, and
   `SHA256SUMS` carry the same digests:

   | Artifact | SHA-256 | Size |
   | --- | --- | ---: |
   | `objective_morality-0.7.0-py3-none-any.whl` | `dbe66d5795d1d9c4028784ab0cc78c30ea3093cf52ea784d5eb5c640741d4d1c` | 308,726 bytes |
   | `objective_morality-0.7.0.tar.gz` | `f253e367c60c0bcbdd4b08d63d7d9b55902a136d17648b77b1e35d8e52cc6009` | 404,164 bytes |

   The `SHA256SUMS` asset has SHA-256
   `163a248a60e748dfe9d48a4e3a73109d8325a6e8671597cbd7ac82098c95162b`.

6. `gh release verify v0.7.0` and `gh release verify-asset v0.7.0` succeeded for both artifacts.
   `gh attestation verify` succeeded for both artifacts with the signer workflow
   `mthomason/ObjectiveMorality/.github/workflows/release.yml`, source ref `refs/tags/v0.7.0`, and
   source digest `97f4362`. The verified attestation subjects are the two digests above.
7. Fresh isolated installations (agent-run) from PyPI on CPython 3.13.9 and from TestPyPI on
   CPython 3.15.2 reported version 0.7.0, ran `morals run --case trolley_switch`, produced identical
   `morals analyze` text and JSON output for a partial Kantian assessment, and returned
   `strictly_determined: true` from the installed public API. The two installations' outputs were
   byte-identical.
8. `PYPI_PUBLISH_ENABLED` and `TESTPYPI_PUBLISH_ENABLED` are both `false` again.
9. The maintainer reported verifying the merged `main` branch locally on 2026-12-09: all 1,400 tests
   passed, generated documentation was current, and release validation succeeded. That report is the
   maintainer's verification; the fresh-install and attestation checks above are agent-run.
10. The post-release maintenance branch promotes the versioned-documentation root to `v0.7.0`, adds
    the `/0.7/` archive as the root-canonical duplicate, and changes `/0.6/` to self-canonical.
    Deployment occurs when that maintenance change merges.
11. The 0.7.0 release shipped through PyPI, TestPyPI, and GitHub Releases only. No Homebrew
    formula was part of 0.7.0; Homebrew preparation begins with 0.8.0.

## 0.10.0 and MCP 0.1.0 publication record (completed 2026-12-13)

1. `main` merged PR #64 at `0ca839c`; post-merge Tests, Release, and documentation deployment
   succeeded. `pyproject.toml`/`morals/_version.py` declare 0.10.0; the server declares 0.1.0 and
   pins `objective-morality==0.10.0`.
2. Annotated tag `v0.10.0` points at `0ca839c`; release workflow `49059053611` built, verified,
   attested, and published the immutable GitHub Release
   <https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.10.0> on 2026-12-13. Wheel SHA-256
   `659fa9d2b3e0a437a13f334dcccdad641d35edc7706cea5ab93f90096fff4839`; sdist SHA-256
   `9b743317242780f1f81acc7235813d201c9ffc2181ee3ed3d3a17becaa52a50f`.
3. TestPyPI publication run `49059601925` and PyPI publication run `49060520601` succeeded through
   the `testpypi` and `pypi` environments. Fresh installs reported 0.10.0, 28 engines, and
   Questionary 2.1.1 for the interactive extra. `TESTPYPI_PUBLISH_ENABLED` and
   `PYPI_PUBLISH_ENABLED` returned to `false`.
4. Annotated tag `mcp-v0.1.0` points at `0ca839c`; release workflow `49060739279` verified the
   public core pin, built, attested, and published the immutable server GitHub Release
   <https://github.com/mthomason/ObjectiveMorality/releases/tag/mcp-v0.1.0> without changing the
   repository's Latest release (still `v0.10.0`). Wheel SHA-256
   `a9ec48ec8d0a9227bc5a48e28fc30a3aaa5a5038ae7353a1af85cbc3b1dff0de`; sdist SHA-256
   `19d6d132b671d5d0ea7ff1333f8f305f0be564ecf515eba6266c0acdcdaeeb8f`.
5. MCP TestPyPI publication run `49061094976` and PyPI publication run `49061425730` succeeded.
   Cold-cache `uvx objective-morality-mcp==0.1.0` exercised all four tools and reported core
   0.10.0. `MCP_TESTPYPI_PUBLISH_ENABLED` and `MCP_PYPI_PUBLISH_ENABLED` returned to `false`.
6. The 0.10.0 Homebrew formula installs the verified sdist, passed `brew audit --strict`, upgrade
   from source, clean reinstall, and `brew test`, and is published in `mthomason/homebrew-tap` at
   commit `92d50d9`. The MAD Designer cask was unchanged.
7. The MCP Registry entry was validated and published with `mcp-publisher` as
   `io.github.mthomason/objective-morality` version 0.1.0. The listing is active; its `publishedAt`
   timestamp is `2026-12-13T03:54:56Z`.
8. The versioned-documentation promotion to `v0.10.0` and the public publication-status updates are
   prepared in documentation PR #65 for maintainer review.

## 0.9.1 publication record (completed 2026-12-11)

1. The maintainer accepted PR #61 and merged it as
   `d7b57ba0a26cbb9bbca66d0275a4c0aadcaed733`; the accepted head
   `650b2659c7bda43a82db8b5c26d80f23257f0baf` is its parent.
2. `pyproject.toml` and `morals/_version.py` declare `0.9.1`; the annotated tag `v0.9.1`
   (tag object `8e1b942214aa35446b2d7fc985e697edc6a86497`) points at the merge commit.
3. Release workflow `48896498612` built, verified, attested, and published the immutable
   GitHub Release with wheel digest
   `c484bf5ad0dd9d6720e2cf1e076c3dc39f73d5e98322afb3674b7c28b6f65d4a` (680,636 bytes)
   and sdist digest
   `f6c1eb63aabd3f397e6f64870b12e7c32fec276d625b666c4cff804153490a1b` (895,179 bytes).
4. TestPyPI publication `48897437765` and PyPI publication `48897843490` succeeded through the
   protected environments. `PYPI_PUBLISH_ENABLED` and `TESTPYPI_PUBLISH_ENABLED` returned to
   `false`.
5. Fresh PyPI installations of `objective-morality==0.9.1` and
   `objective-morality[interactive]==0.9.1` were verified. The standard install has no
   dependencies; the interactive install provides Questionary 2.1.1. The published commands,
   partial-basis summaries, invalid-input diagnostics, JSON report, and strict-determination gate
   were exercised.
6. The Homebrew formula is published in `mthomason/homebrew-tap` at commit `991fd0c`. It installs
   the verified sdist plus `questionary`, `prompt-toolkit`, and `wcwidth` resources. `brew audit
   --strict`, upgrade from source, clean install, and `brew test` passed. The MAD Designer cask is
   unchanged.
7. The documentation promotion sets the root to `v0.9.1`, adds `/0.9.1/` as the duplicate canonical
   archive, and makes `/0.9/` self-canonical. A `v0.9.1` publication overlay corrects the frozen
   tag's publication-status prose in English, Simplified Chinese, and Spanish. The nine-tree build
   and internal-link checks pass.

## 0.9.0 publication record (completed 2026-12-11)

1. The maintainer accepted the implementation in PR #58 and merged it as
   `ae6fcc1c76674997f2470ba9476abc63f9b881d8`; the accepted head
   `4fdd0c6eeecd2a0bd5b4b51a9a8590876a5f4bfe` is its parent.
2. `pyproject.toml` and `morals/_version.py` declare `0.9.0`; the annotated tag `v0.9.0`
   (tag object `255243de593aa87e22b0cc78b3670767b4c18fda`) points at the merge commit.
3. Release workflow `48806621528` built, verified, attested, and published the immutable
   GitHub Release with wheel digest
   `f12d0597c105dbaac47177c8e14134b26849a43fa17df8597aee59577597bf5c` (676,314 bytes)
   and sdist digest
   `f1300def2acb927b5665c5bea71328e60725a0e4e7bf1068df1145dd88c2caa9` (887,880 bytes).
4. TestPyPI publication `48808040794` and PyPI publication `48809530322` succeeded through the
   protected environments. `PYPI_PUBLISH_ENABLED` and `TESTPYPI_PUBLISH_ENABLED` returned to
   `false`.
5. Fresh PyPI installations of `objective-morality==0.9.0` and
   `objective-morality[interactive]==0.9.0` were verified. The standard install has no
   dependencies; the interactive install provides Questionary 2.1.1. The published commands,
   JSON report, audit replay, and strict-determination gate were exercised.
6. The Homebrew formula is published in `mthomason/homebrew-tap` at commit `5478032`. It installs
   the verified sdist plus `questionary`, `prompt-toolkit`, and `wcwidth` resources. `brew audit
   --strict`, upgrade from source, and `brew test` passed. The MAD Designer cask is unchanged.
7. The documentation promotion sets the root to `v0.9.0`, adds `/0.9/` as the duplicate canonical
   archive, and makes `/0.8.1/` self-canonical. A `v0.9.0` publication overlay corrects the frozen
   tag's publication-status prose on the homepage, getting-started, roadmap, reference, and
   write-a-case pages in English, Simplified Chinese, and Spanish. The eight-tree build and
   internal-link checks pass.
8. PR #59 merged as `fd2ae39f30b795306b29e5546acdf527df967808`; the Pages workflow
   `48813389662` deployed the root, `/dev/`, and every archive. Live-site checks verified the
   canonical policy, version selector, localized navigation, installation text, and representative
   deep links.

## 0.8.1 publication record (completed 2026-12-10)

1. The maintainer accepted the corrective candidate and merged PR #51 as
   `25831f083028b64f7fb93452e82b5295392bff99`.
2. `pyproject.toml` and `morals/_version.py` declare `0.8.1`; the annotated tag `v0.8.1`
   (tag object `0f4b0f88c58ad21dd2a0d01a486e5d063d90678b`) points at the merge commit.
3. Release workflow `48570742510` built, verified, attested, and published the immutable
   GitHub Release with wheel digest
   `2e00e3f1025bec7d9b8e059af99cf20b01d14e637491bd006b2dc5a3dea75f85` (665,530 bytes)
   and sdist digest
   `af60fa4a0ace87f21e79be5ac3ea25ee5a343607e941a8c5f49a9e8baf604098` (863,177 bytes).
4. TestPyPI rehearsal `48571795670` and PyPI publication `48572446161` succeeded through the
   protected environments. Both publication switches were returned to `false`.
5. Fresh PyPI installations of `objective-morality==0.8.1` and
   `objective-morality[interactive]==0.8.1` were verified. The standard install has no
   dependencies; the interactive install provides Questionary 2.1.1. A real PTY Rossian session
   from the published install selected duties, showed contextual definitions, set both degree
   mappings, revised a degree, and saved a case and report.
6. The Homebrew formula is published in `mthomason/homebrew-tap` at commit `5856b37`. It installs
   the verified sdist plus `questionary`, `prompt-toolkit`, and `wcwidth` resources. `brew audit
   --strict`, install from source, a clean install, and `brew test` passed. The MAD Designer cask
   is unchanged.
7. The documentation promotion sets the root to `v0.8.1`, adds `/0.8.1/` as the duplicate canonical
   archive, and makes `/0.8/` self-canonical. A `v0.8.1` publication overlay corrects the frozen
   tag's publication-status prose on the homepage, getting-started, roadmap, reference, and
   write-a-case pages in English, Simplified Chinese, and Spanish. The seven-tree build and
   internal-link checks pass.

## 0.8.0 publication record (completed 2026-12-10)

1. The maintainer accepted the release candidate and authorized publication on 2026-12-10.
   PR #49 merged as `2d3255d375f96753fb272ea2c1e3668015910834`.
2. `pyproject.toml` and `morals/_version.py` declare `0.8.0`; the annotated tag `v0.8.0` points
   at the merge commit. The changelog records the publication, and the
   [0.8.0 acceptance record](docs/0.8-acceptance.md) records the digests and workflows.
3. The release workflow `48542406391` built, verified, attested, and published the immutable
   GitHub Release with wheel digest
   `c72171a6b237ef0ab6591adbb7c8f7cccf3d08da5a5607d542ec7446881b9e16` and sdist digest
   `028a4f09605885d9f63804fe127fda74944707dbaee922225c92e2bde457fd53`.
4. TestPyPI rehearsal `48543281793` and PyPI publication `48545195257` succeeded through the
   protected environments. Both publication switches were returned to `false`.
5. Fresh `pip install objective-morality`, `pip install objective-morality==0.8.0`, and
   `brew install mthomason/tap/objective-morality` installations were verified, including the
   version, CLI help, demo, 28-engine inventory, keyed evaluation report, and audit replay.
6. The Homebrew formula is published in `mthomason/homebrew-tap` at commit `9db25e5`; the MAD
   Designer cask is unchanged.

### Final sequence for a release engagement: agent checks and maintainer decisions

The release engagement is short because the engineering checks are executable by an agent. The
maintainer makes the judgment calls and the publication authorizations.

**Before merge, agent-executed on the candidate branch:**

```sh
python3 -m scripts.check
python3 -m scripts.generate_research_reports
git diff --exit-code
python3 -m scripts.build_versioned_docs --staging build/pages --check
python3 -m scripts.check_site_links build/pages
python3 -m build
python3 -m twine check dist/*
python3 -m scripts.check_release --check-dist dist/*.whl dist/*.tar.gz
```

Then install the wheel and the source distribution into fresh environments outside the repository
and run the installed-artifact smoke tests in **Release procedure, step 3**. Commit the refreshed
research reports and record the final revision and CI results in the acceptance record.

**Before merge, maintainer decisions:**

1. Read the [0.8.0 acceptance record](docs/0.8-acceptance.md), including the intentional verdict and
   schema changes, the remaining limitations, and the agent's verification results.
2. Run the hands-on acceptance checklist that matters to the maintainer. Repeating every automated
   command is optional; the agent's recorded runs are evidence, not a substitute for the
   maintainer's decision.
3. Approve and merge PR #49. Agents do not merge.

**After merge, before tagging:**

1. Agent and maintainer confirm `main` is green and the merged revision is the reviewed revision.
2. Maintainer tags `v0.8.0` on `main`. Agents do not create tags.

**After tagging:**

1. `release.yml` builds, verifies, attests, and creates the immutable GitHub Release. No package
   index is involved.
2. Maintainer enables `PYPI_PUBLISH_ENABLED` (and optionally `TESTPYPI_PUBLISH_ENABLED`), dispatches
   `publish.yml` from the tag, approves the protected environment, and returns the switches to
   `false`. Agents do not publish packages or change publication enablement.
3. Agent verifies the public artifacts, their digests, and fresh installs once publication succeeds;
   maintainer records the publication status in `CHANGELOG.md`, the README, the translations, and the
   roadmap.
4. Agent prepares the documentation promotion branch (root and `/0.8/` from `v0.8.0`, `/0.7/`
   self-canonical) and runs the six-tree build and link checks; maintainer reviews and merges it.
5. Maintainer finalizes and publishes the Homebrew formula after the immutable source distribution
   and its digest are verified; the formula is advertised only after its own tests pass.

The automated gates are `scripts.check`, `generate_docs --check`, the research-report
reproducibility check, the versioned documentation build, `check_site_links`, `check_release`, and
the fresh-install smoke tests. The maintainer-only decisions are acceptance, merge, tag, publication
enablement, publication approval, documentation promotion merge, and Homebrew publication.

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

**Agent plugin versions are independent.** The Claude Code plugin version lives in
`integrations/launch.json` under `plugin.version`. A plugin-only distribution correction bumps that
version, regenerates the bundle and manifests, and ships through the GitHub marketplace; it does not
require a core or server release. If the plugin begins pinning a different server version, release
the server first, update the launcher's pin, regenerate `integrations/mcp_launcher/requirements.lock`
and the plugin bundle, then bump the plugin version.

**Release-specific exception (0.8.1).** The maintainer explicitly authorized 0.8.1 for the
additive Twenty Questions feature, notwithstanding the MINOR convention above. The exception
applies to 0.8.1 only and does not change the general policy or the version table.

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
SHA-256 over `ENGINE_FILES`, in a fixed declaration order. The inventory is assembled at
import time from three sources: `adapters/assessment.py`, `adapters/serialization.py`, and
every `.py` file under `morals/philosophy/`, sorted by package-relative POSIX path. At 0.8.0
that is 45 files: the canonical registry, the shared assessment, contract, execution, and
runner modules, every tradition module and its supporting module, and the two adapters.
Discovery is sorted so the digest is deterministic on every filesystem, and a new philosophy
module is covered without a second central list to forget.

Each file contributes its path, a NUL byte, its bytes, and another NUL byte. Provider policy,
revision tracking, the CLI, and the adapters other than assessment and serialization are
excluded. The revision changes whenever one of the listed files changes, independently of the
package version. `tests/test_revision.py` verifies that `ENGINE_FILES` equals discovered
philosophy modules plus the two adapters and fails if a new philosophy module is omitted.

## One-time maintainer configuration

These steps require the maintainer's accounts and explicit action. They are **not**
performed by the implementation pull request.

### 1. PyPI and TestPyPI accounts

The maintainer has created the accounts. Confirm that two-factor authentication is enabled
on both, and that the email addresses are verified.

### 2. Trusted Publishers (completed)

**Completed and maintainer-confirmed (2026-12-08).** Both Trusted Publishers are configured
with their environment restrictions — `pypi` on PyPI and `testpypi` on TestPyPI — and both
former unrestricted publishers have been removed. The maintainer received confirmation
emails for the additions and the deletions. This record is maintainer-confirmed; the private
index settings were not independently inspected by an agent, and no API token is used.

The configured fields are (account **Publishing** page, not a project page, because the
project did not exist when the publisher was created):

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

**Environment restriction.** The Trusted Publisher must name the workflow environment:
`pypi` for production and `testpypi` for rehearsal. A publisher registered without the
environment field accepts an OIDC token from any job in `publish.yml`, which bypasses the
GitHub environment's reviewer and tag gates. PyPI previously notified the maintainer that the
publisher was configured without an environment restriction. The maintainer has since added
the restrictions above to both publishers, removed the two former unrestricted publishers,
and received confirmation emails for both the additions and the deletions.

The GitHub side is independently verified here: the two environments exist, carry required
reviewers and `v*` policies, and the publish jobs request `id-token: write`. The PyPI-side
change is recorded on the maintainer's confirmation, not on an agent inspection of the
private index settings.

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

Both publishing jobs are gated by repository variables (Settings → Secrets and variables →
Actions → Variables):

| Variable | Current value | Effect when `true` |
| --- | --- | --- |
| `PYPI_PUBLISH_ENABLED` | `false` | Allows `publish-pypi` in `publish.yml`. |
| `TESTPYPI_PUBLISH_ENABLED` | `false` | Allows `publish-testpypi` in `publish.yml`. |

A missing or non-`true` variable keeps the corresponding job disabled. Set the relevant
variable to `true` only for an authorized publication, and return it to `false` afterward.
The 0.5.0 publication set both to `true` and disabled them on completion.

### 5. Immutable releases (recommended)

GitHub immutable releases are generally available. When enabled, a published release's
assets cannot be added, modified, or deleted, and its tag is locked to a commit and cannot
be moved or deleted while the release exists. GitHub also creates a signed release
attestation that `gh release verify` and `gh release verify-asset` can check.

This repository has immutable releases **enabled** (verified 2026-12-07), and the 0.5.0
release is immutable. For a new repository, enable it before creating the first release
(Settings → General → Releases).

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

## Release readiness gates

Automated verification is necessary but not sufficient to publish a release. For **0.6.0**, the
maintainer performs hands-on acceptance testing of the completed 0.6 architecture before
publication: run the new CLI commands and documented examples, compose a profile, load a partial
assessment document, replay an audit record, and read the updated documentation as a student would.
Use the exact commands and expected outcomes in the
[0.6 maintainer acceptance checklist](docs/0.6-acceptance.md), and record the result with the
release decision.

**Recorded 0.6.0 acceptance status.** The maintainer explicitly reported completing personal
hands-on testing on 2026-12-08. That was the maintainer's own testing, not an agent-executed
session. A separate independent agent screening against `77f2cd8` returned a conditional pass,
confirmed the reported defects, and did not substitute for the maintainer's personal testing. The
corrections were verified against `f5be5ca` with a fresh isolated installation. The maintainer then
authorized tagging and publication, and 0.6.0 was tagged and published on 2026-12-08.

For **0.7.0**, the [0.7 release acceptance checklist](docs/0.7-acceptance.md) records the completed
release and publication verification. The maintainer reported verifying the merged `main` branch
locally on 2026-12-09 with all 1,400 tests, current generated documentation, and successful release
validation, then authorized and completed tagging and publication. 0.7.0 shipped through PyPI,
TestPyPI, and GitHub Releases only; no Homebrew formula was part of that release.

For **0.8.0**, the [0.8.0 release acceptance and publication record](docs/0.8-acceptance.md)
records the agent-run verification, the maintainer's acceptance and authorization on 2026-12-10,
the immutable GitHub Release, the TestPyPI and PyPI publications, the artifact digests, and the
published Homebrew formula. The release workflow and fresh installations were verified before the
installation commands were advertised.

The dedicated performance review was completed on 2026-12-07. It profiled cold construction, warm
execution, consistency bookkeeping, validation, typed-view construction, result construction,
research adapters, and cache lifetime against the recorded baselines. The review achieved the 2×
full-profile objective on the recorded primary workload; the report and its remaining representative
case measurements are in `research/benchmarks/2026-12-07-performance-review.md`. The 2× budget remains
an engineering objective, not a CI timing assertion. The recorded maintainer hands-on testing and
the separate independent agent screening remain mandatory; this review alone does not authorize
release.

### 0.10.0 release sequence

This is the prepared order for the release after the release-preparation PR is reviewed and
merged. It does not itself authorize a tag, publication, or deployment.

1. Merge the release-preparation PR; confirm `main` is green on the merged revision.
2. Maintainer accepts the candidate and tags core `v0.10.0` on `main`. `release.yml` builds,
   verifies, attests, and creates the core GitHub Release.
3. Publish the verified core release from the existing tag through `publish.yml`: TestPyPI first
   if desired, then PyPI. Verify `objective-morality==0.10.0` and the interactive extra from fresh
   environments. Return the publication switches to `false`.
4. Confirm the core 0.10.0 release is public. Only then tag server `mcp-v0.1.0`. `mcp-release.yml`
   verifies the pinned public core, runs both suites, builds and inspects the server artifacts,
   attests them, and creates the server GitHub Release with `--latest=false`.
5. Configure the server PyPI Trusted Publisher before its publication: project
   `objective-morality-mcp`, owner `mthomason`, repository `ObjectiveMorality`, workflow
   `mcp-publish.yml`, environments `pypi` and `testpypi`; restrict the environments to the
   `mcp-v*` tag policy. Keep `MCP_PYPI_PUBLISH_ENABLED` and `MCP_TESTPYPI_PUBLISH_ENABLED` false
   except during the authorized publication.
6. Dispatch `mcp-publish.yml` from the `mcp-v0.1.0` tag for TestPyPI, verify the selected artifacts,
   then publish to PyPI and return the switches to `false`. Verify `uvx
   objective-morality-mcp==0.1.0` from a cold cache and the plugin installation.
7. After the PyPI publication, validate `server.json` with the MCP Registry schema and publish it
   as `io.github.mthomason/objective-morality` from an authenticated maintainer session.
8. After the immutable core release and verified sdist digest exist, finalize and publish the
   Homebrew formula in `mthomason/homebrew-tap`; run `brew audit --strict`, install from source,
   clean reinstall, and `brew test`. Do not advertise the 0.10.0 formula before those checks pass.
   The MCP server has no Homebrew formula.
9. After the release artifacts and publication records exist, prepare the documentation promotion:
   move the root to `v0.10.0`, add the numbered archive, make the former root self-canonical, update
   publication-status prose and links, and run the versioned site and link checks. Deploy only after
   maintainer review.
10. Verify the published Claude Code plugin, portable Codex plugin, and VS Code configuration
    against the published artifacts. Record the publication status in `CHANGELOG.md`, README,
    translations, and the roadmap.

The maintainer-only decisions remain acceptance, merge, tags, GitHub Releases, publication
enablement and approval, registry publication, Homebrew publication, and deployment.

## Release procedure

### 1. Confirm the version and changelog

1. Confirm `main` is green and the intended source revision is approved. For 0.7.0, the
   [release acceptance record](docs/0.7-acceptance.md) documents the completed checks and
   publication evidence. For a future release, confirm the prepared-release verification and the
   maintainer's own acceptance before authorizing the tag.
2. Confirm the release version's section in `CHANGELOG.md` is current. Fold the relevant
   `Unreleased` entries into that section and do not leave an `Unreleased` heading in the release
   commit. Do not invent dates. Release notes are read from the section whose heading starts with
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

Then build every version tree, including the archived tags, and run the rendered-page and
internal-link checks:

```sh
python3 -m scripts.build_versioned_docs --staging build/pages --check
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

The release workflow repeats this on Python 3.11 and 3.15 against the **same** artifacts it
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
2. **runtime-check** — installs the same wheel and sdist on Python 3.11 and 3.15 in clean
   environments, exercises all thirteen subcommands, validates a minimal assessment, runs selected
   engines, compares/sweeps/batches selected profiles, and checks strict versus historical semantic
   audit replay.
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
"/tmp/om published venv/bin/morals" run --case trolley_multitradition --engine kantian --format json
"/tmp/om published venv/bin/python" -c "from morals import MoralEngineRunner, load_bundled_document_case; runner = MoralEngineRunner(select=['kantian']); loaded = load_bundled_document_case('trolley_multitradition'); print(runner.run_case(loaded.action, loaded.case).decisions[0].display_name)"
```

Compare the published files' SHA-256 digests with the GitHub Release's `SHA256SUMS` and with
the attestation subject digests. Confirm the PyPI file page shows the MIT license and the
expected Python requirement. Only after the installation is verified, update:

- the **Publication status** paragraph in `CHANGELOG.md`;
- the roadmap and README installation text;
- the translated READMEs and installation documentation;
- optionally, a PyPI version badge in `README.md`.

`pip install objective-morality` was verified before it was advertised.

### 9. Archive the documentation version

The documentation site is built from tags, not from duplicated trees. The 0.8.0 promotion was
applied after the tag existed:

1. The `latest` entry now uses `ref="v0.8.0"`, `label="0.8"`, and `release="0.8.0"`.
2. A new archived `Version(key="v0.8", label="0.8", path="/0.8", ref="v0.8.0",
   release="0.8.0", archived=True, canonical_root=True, ...)` is the duplicate of the new stable
   root, so it starts with root-pointing canonical URLs.
3. The former latest archive (`/0.7`) now has `canonical_root=False`. It differs from the new
   stable root, so it keeps self-canonical URLs.
4. The manifest tests were updated and `python3 -m scripts.build_versioned_docs --check` passed
   for all six version trees.
5. `python3 -m scripts.check` passed; `canonical_policy_problems` accepts exactly one stable root
   and one duplicate archive.
6. A maintenance pull request promotes the change; when it merges, `pages.yml` rebuilds and
   deploys the root, `/dev/`, and every archived version.

Before a future promotion, do not add a tag to `VERSIONS` before it exists: the pull-request
documentation build materializes every listed ref with `git archive` and will fail.

Do not commit a generated `_site` tree. The root and the newest numbered archive are
identical builds of the same tag; the orchestrator points that archive's canonical URLs at
the root (so it is not indexed twice) while keeping it independently addressable. In the 0.8.0
promotion, `/0.7/` became self-canonical and `/0.8/` became the duplicate.

## Versioned documentation

`docs/` is the Jekyll source. `scripts/build_versioned_docs.py` materializes each Git ref
with `git archive`, overlays version-independent chrome, writes a per-version config, runs
`bundle exec jekyll build` with that version's `baseurl`, and assembles the outputs:

| URL | Ref | baseurl | Indexing |
| --- | --- | --- | --- |
| `/` | `v0.8.0` | `""` | indexable, canonical self |
| `/dev/` | `main` working tree | `/dev` | `noindex,follow`, no analytics, excluded from the sitemap |
| `/0.8/` | `v0.8.0` | `/0.8` | canonical points at the root duplicate, excluded from the sitemap |
| `/0.7/` | `v0.7.0` | `/0.7` | indexable, canonical self |
| `/0.6/` | `v0.6.0` | `/0.6` | indexable, canonical self |
| `/0.5/` | `v0.5.0` | `/0.5` | indexable, canonical self |

The version selector is injected by `docs/_plugins/version_chrome.rb`. It preserves the
current page and language when that page exists in the destination version, and otherwise
falls back to the destination version's localized home page. Its interface strings, the
archived and unreleased notices, and the latest-documentation link come from
`docs/_data/version_ui.yml` in English, Simplified Chinese, and Spanish; the latest link keeps the
reader's language.

**Builder-owned output.** Staging and work directories are protected by sibling ownership
markers (`<dir>.om-build-directory`) that record the exact path. The markers sit beside the
directories, so they are never deployed. A populated directory without a matching marker is
never deleted, even under `build/`. If output from an older layout exists, run once with
`--migrate-unmarked-output`; the builder renames it to `<name>.pre-ownership-<timestamp>`
(preserving it) and creates fresh marked output. A symlinked build root or a symlinked
staging/work directory is rejected before any mutation.

`scripts/check_site_links.py` resolves every HTML `href`, `src`, `srcset`, and web-manifest
target and checks fragments. It also requires root-relative content links in `/dev/` and each
archive to stay inside that version. Deliberate cross-version links are exempt: the version
selector, the notice's latest-documentation link, and canonical/hreflang metadata for the
duplicate archive. It does not follow CSS `url(...)`, JavaScript navigation, Open Graph image
content, or external sites. Version prefixes come from the `VERSIONS` manifest, so a future
version is checked automatically.

`robots.txt` allows crawlers so they can read the `/dev/` `noindex,follow` directive;
`/dev/` is omitted from `sitemap.xml`.

### Pages cutover (completed 2026-12-08)

The site deploys with **GitHub Actions** (`pages.yml`). The former "Deploy from a branch"
source (`main` / `docs`) is no longer used.

- `PAGES_DEPLOY_ENABLED=true`.
- Settings → Pages → Build and deployment → Source is **GitHub Actions**.
- The cutover deployment succeeded in run `48164625640`.
- The `github-pages` environment's deployment branch policy remains restricted to `main`, and
  the deploy job requires `github.ref == 'refs/heads/main'`, so a manual dispatch from a
  branch or tag cannot deploy.

For a later deployment, use **Actions → Deploy documentation → Run workflow** on `main`, then
check the root, `/dev/`, `/0.7/`, `/0.6/`, and `/0.5/` in both themes, canonical and hreflang tags,
the version selector in all three languages, and a representative deep link in each language.

### Pages deployment reliability and recovery (updated 2026-12-09)

The deploy job runs the build and upload in the same job, so rerunning the failed job re-runs the
upload. The Pages artifact is named `github-pages-<run_id>-<run_attempt>`, and `deploy-pages`
receives the matching `artifact_name`. Before deploying, the workflow waits up to 120 seconds
(3-second polling, requiring two consecutive visible listings) for the current attempt's artifact.
This is a bounded consistency check, not a blind delay or an unbounded retry.

On 2026-12-09, automatic run `48392928718` failed twice. The first attempt saw zero artifacts
immediately after upload; the failed-job rerun then created a second artifact with the same name,
and deployment refused the ambiguous result. A fresh manual dispatch, run `48394121988`, succeeded.
The attempt-scoped name prevents the duplicate; the bounded wait addresses the visibility race.

Recovery:

- **No artifacts named `github-pages-...`:** confirm the upload step succeeded and check GitHub
  Actions/Pages status. If the bounded wait timed out, rerun the failed job (it re-uploads under a
  new attempt name) or dispatch a fresh run from `main`. Do not delete artifacts or historical
  runs.
- **Multiple artifacts named `github-pages-...`:** this is a run created before this fix, or a
  workflow that reused a name. Do not rerun that run; dispatch a fresh run from `main`. Current
  runs use attempt-scoped names.
- **Pages/API outage:** wait for GitHub status to recover, then dispatch a fresh run from `main`.
  Do not move tags or rebuild distributions.
- **Never delete failed workflow runs or artifacts to conceal a failure.** They remain the audit
  record and the evidence needed to diagnose the next incident.

### Rollback

Disabling the variable stops **new** deployments; it does not cancel or undo one already
running. To roll back:

1. Set `PAGES_DEPLOY_ENABLED` back to `false`.
2. In **Actions**, open any running **Deploy documentation** run and cancel it, or wait for it
   to finish. The workflow's `cancel-in-progress: false` concurrency setting means a newer run
   queues rather than cancelling the active one.
3. Confirm the Pages settings show no deployment in progress.
4. Switch Settings → Pages → Source back to **Deploy from a branch** (`main` / `docs`).
5. Verify the branch-built single-version site.

Then fix the workflow on a branch and repeat the cutover. Do not force-push `main` or move
tags to recover.

### Deployment behavior and permissions

`pages.yml` runs only on a push to `main` that touches docs, scripts, or the workflow, or on
manual dispatch. It uses `concurrency: {group: pages, cancel-in-progress: false}` so
deployments never overlap and an in-progress deployment is never cancelled. The deploy job
has `contents: read`, `actions: read`, `pages: write`, and `id-token: write`, and uses the
`github-pages` environment. `actions: read` is only for the bounded artifact-visibility check; it
does not grant write access to workflow runs or artifacts. The job has no access to publication
variables or package credentials.

## Homebrew distribution (0.8.0 and later)

Objective Morality is a dependency-free Python application. The supported tap is the existing
public `mthomason/homebrew-tap`, which also carries the MAD Designer cask. The formula is a
**formula**, not a cask, and installs the Python package into an isolated Homebrew virtualenv:

```sh
brew install mthomason/tap/objective-morality
```

The published formula is in `mthomason/homebrew-tap` at `Formula/objective-morality.rb`; the
repository copy `packaging/homebrew/objective-morality.rb` and its README record the finalized
formula and procedure. It follows the established Homebrew Python application convention:
`include Language::Python::Virtualenv`, a versioned `python@3.x` dependency, and
`virtualenv_install_with_resources`. The source distribution is preferred over the wheel so the
formula builds the same source the release attests.

The 0.8.0 formula was published at tap commit `9db25e5` and passed `brew audit --strict`,
`brew install --build-from-source`, a clean reinstall with `brew install`, and `brew test`.

The 0.8.1 formula was published at tap commit `5856b37`. It installs the verified 0.8.1 source
distribution and adds `resource` blocks for `questionary`, `prompt-toolkit`, and `wcwidth`, so the
optional interactive extra is installed by default. It passed `brew audit --strict`,
`brew install --build-from-source`, a clean reinstall with `brew install`, and `brew test`,
including the scripted interactive fallback and the `questionary` import check. The MAD Designer
cask is unchanged.

**Before publishing a future formula,** all of the following must be true:

1. The immutable GitHub Release exists and contains the source distribution.
2. The source distribution's SHA-256 has been computed from the downloaded release asset and
   cross-checked against `SHA256SUMS`, the release attestation, and the package-index digest.
3. The formula's `url` and `sha256` fields point at that exact artifact, and any placeholders are
   gone.
4. `brew audit --strict --formula` and `brew install --build-from-source` succeed on a clean
   checkout of the tap.
5. The installed formula passes the verification in the task list below.

**Formula verification.** At minimum:

```sh
morals --version                 # 0.8.1
morals --help
morals engines --format json     # 28 canonical engines
morals demo
morals run --case trolley_multitradition --engine kantian -f json
morals new --interactive --plain --engine kantian -o interactive_case.json
```

`morals engines --format json` must list 28 canonical engines. The `run` command selects only
the Kantian engine, so its `evaluation-report` must contain one engine entry and a profile whose
`engine_ids` is `["kantian"]`; it must still declare `"schema_version": "2"`. The 0.8.1 formula
must also import `questionary` from its virtualenv and complete the scripted numbered-menu
session above. The installed formula must not rely on the source checkout or network access at
run time. The engine and the existing noninteractive commands must not require a third-party
Python package; the interactive extra is supplied by the formula's verified resources.

**Safeguards.** Do not modify or remove the existing MAD Designer cask. Do not submit the formula
to `homebrew/core` in this engagement. For a future release, do not advertise the `brew install`
command until the formula is published and the verification above passes. Formula publication is
separate from tagging the release; it must not change the release tag, its artifacts, or their
attestations. The 0.8.1 formula is published and the README advertises it.

## Historical milestone tags

Four retrospective annotated tags record development boundaries. They are **not** releases:
they have no GitHub Release, no package, and no `vX.Y.Z` name that `release.yml` would act on.

| Tag | Commit | Date | Boundary |
| --- | --- | --- | --- |
| `milestone-0.1.0` | `47bb66a` | 2025-09-25 | Final commit of the original development phase |
| `milestone-0.2.0` | `c403e37` | 2026-12-06 | Merge of PR #14, layered package |
| `milestone-0.3.0` | `d26c6ef` | 2026-12-06 | Merge of PR #15, one-shot CLI |
| `milestone-0.4.0` | `29cc5a4` | 2026-12-06 | Merge of PR #16, authoring and comparison |

Push safety: `release.yml` triggers only on `v*` tags; `publish.yml` is dispatch-only;
`pages.yml` triggers on `main` branches only. `tests.yml` has a bare `push` trigger, so a
milestone tag push runs the historical revision's tests; that is intended and harmless.
`docs-build.yml` has no push trigger. At `47bb66a` no workflows existed; at the three
December commits only `tests.yml` and `docs-build.yml` existed, and only `tests.yml` runs on
a tag push.

The hiatus description is precise: the original development phase ended 2025-09-25 and was
followed by a 44-day pause; three documentation and front-end commits landed 2025-11-08;
then an extended ~13-month hiatus ran to 2026-12-06.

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

`pages.yml`:

| Trigger | Build and check | Deploy |
| --- | --- | --- |
| Push to `main` touching docs/scripts/workflow | yes | yes |
| Manual dispatch from `main` | yes | yes |
| Manual dispatch from any other branch or tag | yes | no (the job requires `github.ref == 'refs/heads/main'`) |
| Any tag push | no | no |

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

The 0.5.0 release used this path: `publish-workflow-0.5.0` was created at the merged fix,
the exact policy was added to both environments, TestPyPI and PyPI published the original
verified artifacts, and the policy was removed. The support tag remains as a historical
record.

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

## Independent MCP server release

The MCP server (`objective-morality-mcp`) is a separate distribution in
`integrations/mcp/`. It is versioned and released independently, but it pins the tested core release
(`objective-morality==0.10.0` for server 0.1.0). A server release therefore follows, and never
precedes, the matching core release.

- **Candidate versions.** Core 0.10.0, server 0.1.0.
- **Server tag.** `mcp-v0.1.0`. The core workflow reacts only to `v*`; the server release workflow
  reacts only to `mcp-v*`; the two tag spaces are disjoint.
- **Latest-release designation.** Both workflows create a draft without a `make_latest` value,
  because GitHub does not allow a draft to be the latest release. When the draft is published,
  `release.yml` explicitly requests `--latest=true` and `mcp-release.yml` explicitly requests
  `--latest=false`. Publishing a server release therefore cannot replace the core release as the
  repository's “Latest” release or change the documentation version selection, whose allowlist
  accepts only `main` and core `v*` tags.
- **Workflows.** `.github/workflows/mcp.yml` is PR/dispatch validation only.
  `.github/workflows/mcp-release.yml` builds, checks, attests, and creates the server GitHub Release
  from an `mcp-v*` tag. `.github/workflows/mcp-publish.yml` is a separate manual publication step.
- **Required manual configuration.** Register a PyPI Trusted Publisher for
  `objective-morality-mcp` in the existing `pypi` and `testpypi` environments, with workflow
  `mcp-publish.yml`. Keep `MCP_PYPI_PUBLISH_ENABLED` and `MCP_TESTPYPI_PUBLISH_ENABLED` unset or
  `false` except during an authorized publication. The `pypi`/`testpypi` environments must allow
  the `mcp-v*` tag policy used by the release.
- **Release sequence.** Merge the reviewed changes; release and verify core 0.10.0; confirm the
  core wheel and the dependency-free headless CLI; push `mcp-v0.1.0`; confirm the release workflow
  verifies the public core, runs both test suites, builds and attests the server artifacts, and
  creates the GitHub Release. Then dispatch `mcp-publish.yml` from the `mcp-v0.1.0` tag, TestPyPI
  first, verify the selected artifacts, and publish to PyPI only after the maintainer authorizes it.
- **Post-publication checks.** Verify `uvx objective-morality-mcp==0.1.0` from a cold cache on
  macOS and Windows, including a GUI PATH; test the GitHub marketplace install, plugin update, and
  removal; and confirm the pinned engine version. The server README already carries the
  `mcp-name: io.github.mthomason/objective-morality` ownership marker for the MCP Registry.
- **Registry.** After the PyPI publication, validate `server.json` with the MCP Registry schema and
  publish it with `mcp-publisher` from an authenticated maintainer session. Do not reserve or
  publish the namespace before the package exists.
- **Agent limits.** Agents prepare these workflows and artifacts but never create the tag, the
  GitHub Release, the PyPI publication, or the registry entry.

## Claude Code plugin release (independent)

The generated Claude Code plugin is distributed through the GitHub marketplace at
`.claude-plugin/marketplace.json`; installing or updating the plugin does not use a PyPI release of
the plugin itself. Its version is independent of both the core engine and the server.

**Plugin-only correction (no server change).**

1. Bump `plugin.version` in `integrations/launch.json`.
2. Run `python3 -m scripts.generate_agent_integrations`. If the launcher's server or SDK pins changed,
   also run `python3 -m scripts.generate_plugin_lock` and verify with `--check`.
3. If installation behavior or the plugin version described in the published guide changed, update
   the stable release's entries in `scripts/publication_overlays_v0100.json` and run the complete
   versioned documentation build, including its link and localization checks.
4. Run `python3 -m scripts.check`, `python3 -m scripts.generate_docs --check`, and
   `claude plugin validate plugins/objective-morality --strict`.
5. Record the change in `CHANGELOG.md` under an `Agent plugin <version>` heading. Do not bump
   `pyproject.toml`, `morals/_version.py`, `integrations/mcp/pyproject.toml`, or `server.json`.
6. Merge the reviewed pull request. The marketplace reads `main`; no tag, GitHub Release, PyPI
   publication, or registry update is required for a plugin-only correction.
7. Verify from a clean Claude Code profile without uv: install from the marketplace, confirm the
   bundle extracts, the launcher provisions the pinned server, the four tools answer, and
   update/disable/enable/uninstall/reinstall behave. Test macOS, Windows, and Linux where available.

**Dependency-only update.** A correction to a transitive pin, a withdrawn wheel, or a security update
can change `integrations/mcp_launcher/requirements.lock` without changing the server or engine
version. Regenerate the lock with `python3 -m scripts.generate_plugin_lock`, regenerate the bundle,
and follow the plugin-only steps. The launcher names each private environment from the server
version and the lock's SHA-256, so the next launch provisions a fresh environment and does not
install over the environment an existing session is using. Never edit the lock or a recorded
`launcher-state.json` by hand.

**Server pin change.** Release and verify the new server first. Then change `server.version` in
`integrations/launch.json`, regenerate the launcher lock and bundle, bump `plugin.version`, and follow
the plugin-only steps. The plugin's launcher installs the exact server version from PyPI with hashes;
an unpublished pin will fail at first launch.

**Agent limits.** Agents update the version, bundle, lock, tests, and documentation. They never merge,
publish a marketplace release, create tags, or alter an already published plugin version.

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
  `Requires-Dist` entry as a PEP 508 requirement and evaluates its marker for Python 3.11
  through 3.15 on Linux, macOS, and Windows. Any dependency that applies without an extra
  is a release failure; extras are permitted.
- **Checksums are released separately.** `SHA256SUMS` lives in `release-meta/`, never in the
  `dist/` directory submitted to an index, because the index accepts only distributions.
- **Setuptools metadata.** The source distribution legitimately contains its
  `objective_morality.egg-info/` metadata. It is not a local build cache and is not
  excluded.
- **Third-party notices.** The package has no runtime dependencies and vendors no
  third-party code, so the distributions carry only the project's MIT `LICENSE`. If a
  future change adds a vendored component, add its notice before the next release.
