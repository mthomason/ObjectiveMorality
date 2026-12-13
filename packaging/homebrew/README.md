# Homebrew formula record

Objective Morality's engine and noninteractive commands are dependency-free. The 0.9.1 formula
also installs the optional interactive extra (Questionary and its two dependencies) so
`morals new --interactive` works by default; the engine itself still has no required third-party
runtime dependency.

## Published 0.9.1 formula

`objective-morality.rb` is the finalized 0.9.1 formula. It is published in
`mthomason/homebrew-tap` at `Formula/objective-morality.rb` (tap commit `991fd0c`) and installs
the verified PyPI source distribution
(`f6c1eb63aabd3f397e6f64870b12e7c32fec276d625b666c4cff804153490a1b`). It keeps the three verified
resource blocks so the optional interactive extra is installed by default:

| Resource | Version | SHA-256 |
| --- | --- | --- |
| questionary | 2.1.1 | `3d7e980292bb0107abaa79c68dd3eee3c561b83a0f89ae482860b181c8bd412d` |
| prompt-toolkit | 3.0.53 | `9ec8a0ad96d5c56148b3f914aa79c1564c3fde5d2e6b876e7bc327e353cf8fa6` |
| wcwidth | 0.9.6 | `17ed780897b9dcc95eb71324425b2bc0500a6f4d4f2461db6ac4fd212daa3f3c` |

The formula passed `brew audit --strict`, `brew upgrade --build-from-source`, a clean uninstall and
install, and `brew test` on 2026-12-11. The test block checks the version, help, 28-engine
inventory, keyed evaluation, the corrected requirements and analyze summaries, the `questionary`
import from the formula virtualenv, and a scripted `morals new --interactive` fallback session. The
MAD Designer cask was not modified.

## 0.10.0 preparation (pending publication)

The checked-in formula remains the published 0.9.1 formula; do not point it at a 0.10.0 artifact
until that artifact exists and is immutable. After the core 0.10.0 release:

1. Download the release sdist and confirm its SHA-256 against the GitHub Release `SHA256SUMS`,
   `gh release verify`, `gh release verify-asset`, and the PyPI/TestPyPI records.
2. Update the formula `url` and `sha256` to the verified 0.10.0 source distribution. Keep the
   three interactive-extra resources unless the core `interactive` extra's resolved versions
   change; if they do, update each resource URL and digest and rerun the formula test block.
3. Keep `depends_on "python@3.15"` unless the supported Homebrew Python policy changes. Run
   `brew audit --strict --formula`, `brew install --build-from-source`, a clean uninstall/reinstall,
   and `brew test`. The test block must report `morals --version` as 0.10.0 and must still list 28
   engines, evaluate a one-engine keyed case, import Questionary, and complete the scripted
   interactive fallback.
4. Publish the tap commit only after the release is immutable. Do not modify or remove the MAD
   Designer cask, and do not submit the formula to `homebrew/core`.

The MCP server is a separate distribution and has no Homebrew formula in this release preparation.

## Historical formulas

The 0.9.0 formula was published at tap commit `5478032` and installs the verified 0.9.0 source
distribution (`f1300def2acb927b5665c5bea71328e60725a0e4e7bf1068df1145dd88c2caa9`).

The 0.8.1 formula was published at tap commit `5856b37` and installs the verified 0.8.1 source
distribution (`af60fa4a0ace87f21e79be5ac3ea25ee5a343607e941a8c5f49a9e8baf604098`).

The rest of this README records the published 0.8.0 formula.

The supported formula installs the package into an isolated Homebrew virtualenv and exposes the
`morals` console script. The public tap is:

```text
https://github.com/mthomason/homebrew-tap
```

The published command is:

```sh
brew install mthomason/tap/objective-morality
```

## Status

The checked-in `objective-morality.rb` is the published 0.9.1 formula. The 0.9.0 formula is at tap
commit `5478032`; the 0.8.1 formula is at tap commit `5856b37`; the 0.8.0 formula is at tap commit
`9db25e5`, which installs the verified 0.8.0 source distribution
(`028a4f09605885d9f63804fe127fda74944707dbaee922225c92e2bde457fd53`). The
repository copy is the record of the published formula; it is not part of the Python package or
release artifacts.

## Why a formula rather than a cask

The project ships a Python package and a command-line program, not a macOS `.app`. Homebrew's
Python application convention is a formula using `Language::Python::Virtualenv` and
`virtualenv_install_with_resources`, which builds the package in an isolated environment and
links only the resulting scripts. The base package has no runtime dependencies; the 0.9.1 formula
adds `resource` blocks only to install the optional interactive extra.

The source distribution is preferred over the wheel: it is the artifact Homebrew builds, and it
is the same source the release workflow attests. The wheel is also acceptable if the sdist cannot
be built, but changing the artifact form requires re-verifying the digest and the test block.

## Publication record (0.9.1, completed 2026-12-11)

The 0.9.1 formula passed these checks before publication:

1. Downloaded `objective_morality-0.9.1.tar.gz` from the immutable `v0.9.1` GitHub Release and
   from PyPI; both carried SHA-256
   `f6c1eb63aabd3f397e6f64870b12e7c32fec276d625b666c4cff804153490a1b`.
2. Verified the asset against the release `SHA256SUMS`, with `gh release verify`, and with
   `gh release verify-asset`; the PyPI and TestPyPI artifact records carried the same digest.
3. Finalized the formula's `url` and `sha256` with the verified values. The hashed
   `files.pythonhosted.org/packages/<hash-path>/...` URL was read from the PyPI JSON API.
4. Copied the finalized file to the tap as `Formula/objective-morality.rb`. The
   `Casks/mad-designer.rb` cask was not modified.
5. `brew audit --strict --formula mthomason/tap/objective-morality` passed, and
   `brew upgrade --build-from-source mthomason/tap/objective-morality` passed.
6. The verification commands below passed. A clean `brew uninstall` followed by
   `brew install --build-from-source mthomason/tap/objective-morality` also passed, and
   `brew test mthomason/tap/objective-morality` passed.
7. The tap change was committed and pushed at commit `991fd0c`. The formula is not part of the
   ObjectiveMorality release tag and did not move, recreate, or modify that tag or its assets.

## Verification

The installed formula must pass at least:

```sh
morals --version                       # prints 0.9.1
morals --help
morals engines --format json           # must list 28 canonical engines
morals demo
morals run --case trolley_multitradition --engine kantian --format json
```

`morals engines --format json` must list 28 canonical engines. The `run` command selects one
engine, so its report must contain exactly one engine entry and its profile must name only
`kantian`; the report must still declare `"document": "evaluation-report"` and
`"schema_version": "2"`. The formula's own `test do` block checks the version, the 28-engine
inventory, the one-engine keyed evaluation, the corrected requirements and analyze summaries, the
interactive extra, and the side-by-side demo.

Also confirm that the installation works without the source checkout, without network access at
run time, and without any third-party Python package. `brew uninstall objective-morality` and
`brew install mthomason/tap/objective-morality` again to verify a clean install.

## Safeguards

- Do not publish a formula that references an unavailable artifact or an unverified digest.
- Do not modify or remove the existing MAD Designer cask.
- Do not submit the formula to `homebrew/core` during this engagement.
- For a future release, publish only after the release is immutable and the digest is verified.
- Keep the formula's Python dependency on a supported version; the project supports Python 3.11
  through 3.15, with 3.16 experimental. Raising the Homebrew dependency requires re-running the
  formula test block.
