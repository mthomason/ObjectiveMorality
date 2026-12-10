# Homebrew formula preparation

Objective Morality is a dependency-free Python application. The supported formula installs it
into an isolated Homebrew virtualenv and exposes the `morals` console script. The public tap is:

```text
https://github.com/mthomason/homebrew-tap
```

The target command, once the formula is published, is:

```sh
brew install mthomason/tap/objective-morality
```

Do not advertise that command until the formula has been published and verified.

## Status

`objective-morality.rb` is a **template**, not a publishable formula. Its `sha256` field is a
placeholder. It must not be copied to the tap until the immutable 0.8.0 source distribution
exists and its digest has been verified. The template itself is not part of the Python package
or the release artifacts.

## Why a formula rather than a cask

The project ships a Python package and a command-line program, not a macOS `.app`. Homebrew's
Python application convention is a formula using `Language::Python::Virtualenv` and
`virtualenv_install_with_resources`, which builds the package in an isolated environment and
links only the resulting scripts. The package has no runtime dependencies, so the formula needs
no `resource` blocks.

The source distribution is preferred over the wheel: it is the artifact Homebrew builds, and it
is the same source the release workflow attests. The wheel is also acceptable if the sdist cannot
be built, but changing the artifact form requires re-verifying the digest and the test block.

## Finalization procedure

Perform these steps only after `v0.8.0` has been tagged and the immutable GitHub Release exists.

1. Download `objective_morality-0.8.0.tar.gz` from the `v0.8.0` GitHub Release. Do not use a
   locally rebuilt archive.
2. Verify the asset:
   - compare its SHA-256 with the release's `SHA256SUMS`;
   - run `gh release verify v0.8.0` and `gh release verify-asset v0.8.0`;
   - run `gh attestation verify objective_morality-0.8.0.tar.gz --repo mthomason/ObjectiveMorality`;
   - after publication, compare the digest with the PyPI and TestPyPI artifact records.
3. Replace the template's `url` and `sha256` with the verified values. The
   `files.pythonhosted.org/packages/source/o/objective-morality/...` URL is stable and acceptable;
   the hashed `files.pythonhosted.org/packages/<hash-path>/...` URL is also acceptable after it is
   read from the PyPI JSON API. Never invent a digest or point at a draft or nonexistent asset.
4. Copy the finalized file to the tap as `Formula/objective-morality.rb`. Do not modify
   `Casks/mad-designer.rb`.
5. Add an Objective Morality section to the tap README. Keep the existing MAD Designer content.
6. Audit and install from the tap checkout:

   ```sh
   brew audit --strict --formula mthomason/tap/objective-morality
   brew install --build-from-source mthomason/tap/objective-morality
   ```

7. Run the verification commands below against the installed formula.
8. Commit and push the tap change. The formula is not part of the ObjectiveMorality release tag;
   publishing it must not move, recreate, or modify that tag or its assets.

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
- Do not publish the formula before the 0.8.0 release is immutable and verified.
- Keep the formula's Python dependency on a supported version; the project supports Python 3.11
  through 3.15, with 3.16 experimental. Raising the Homebrew dependency requires re-running the
  formula test block.
