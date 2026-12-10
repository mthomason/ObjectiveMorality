# Homebrew formula preparation

Objective Morality is a dependency-free Python application. The supported formula installs it
into an isolated Homebrew virtualenv and exposes the `morals` console script. The public tap is:

```text
https://github.com/mthomason/homebrew-tap
```

The published command is:

```sh
brew install mthomason/tap/objective-morality
```

## Status

`objective-morality.rb` is the finalized 0.8.0 formula. It is published in
`mthomason/homebrew-tap` at `Formula/objective-morality.rb` (tap commit `9db25e5`) and installs
the verified PyPI source distribution
(`028a4f09605885d9f63804fe127fda74944707dbaee922225c92e2bde457fd53`). The repository copy is
the record of the published formula; it is not part of the Python package or release artifacts.

## Why a formula rather than a cask

The project ships a Python package and a command-line program, not a macOS `.app`. Homebrew's
Python application convention is a formula using `Language::Python::Virtualenv` and
`virtualenv_install_with_resources`, which builds the package in an isolated environment and
links only the resulting scripts. The package has no runtime dependencies, so the formula needs
no `resource` blocks.

The source distribution is preferred over the wheel: it is the artifact Homebrew builds, and it
is the same source the release workflow attests. The wheel is also acceptable if the sdist cannot
be built, but changing the artifact form requires re-verifying the digest and the test block.

## Publication record (completed 2026-12-10)

The 0.8.0 formula passed these checks before publication:

1. Downloaded `objective_morality-0.8.0.tar.gz` from the immutable `v0.8.0` GitHub Release and
   from PyPI; both carried SHA-256
   `028a4f09605885d9f63804fe127fda74944707dbaee922225c92e2bde457fd53`.
2. Verified the asset against the release `SHA256SUMS`, with `gh release verify`, and with
   `gh release verify-asset`; the PyPI and TestPyPI artifact records carried the same digest.
3. Finalized the formula's `url` and `sha256` with the verified values. The hashed
   `files.pythonhosted.org/packages/<hash-path>/...` URL was read from the PyPI JSON API.
4. Copied the finalized file to the tap as `Formula/objective-morality.rb`. The
   `Casks/mad-designer.rb` cask was not modified.
5. Added an Objective Morality section to the tap README and kept the existing MAD Designer
   content.
6. `brew audit --strict --formula mthomason/tap/objective-morality` passed, and
   `brew install --build-from-source mthomason/tap/objective-morality` passed.
7. The verification commands below passed. A clean `brew uninstall` followed by
   `brew install mthomason/tap/objective-morality` also passed, and
   `brew test mthomason/tap/objective-morality` passed.
8. The tap change was committed and pushed at commit `9db25e5`. The formula is not part of the
   ObjectiveMorality release tag and did not move, recreate, or modify that tag or its assets.

## Verification

The installed formula must pass at least:

```sh
morals --version                       # prints 0.8.0
morals --help
morals engines --format json           # must list 28 canonical engines
morals demo
morals run --document-case trolley_multitradition --engine kantian --format json
```

`morals engines --format json` must list 28 canonical engines. The `run` command selects one
engine, so its report must contain exactly one engine entry and its profile must name only
`kantian`; the report must still declare `"document": "evaluation-report"` and
`"schema_version": "2"`. The formula's own `test do` block checks the version, the 28-engine
inventory, the one-engine keyed evaluation, and the demo.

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
