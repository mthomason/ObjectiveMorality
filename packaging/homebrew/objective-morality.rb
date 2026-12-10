# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason
#
# Prepared formula template for the public mthomason/homebrew-tap.
#
# THIS FILE IS NOT PUBLISHABLE UNTIL THE PLACEHOLDER DIGEST IS REPLACED WITH
# THE VERIFIED SHA-256 OF THE IMMUTABLE objective_morality-0.8.0.tar.gz
# RELEASE ASSET. See README.md in this directory for the finalization and
# verification procedure.

class ObjectiveMorality < Formula
  include Language::Python::Virtualenv

  desc "Deterministic ethics engine for AI agents and philosophy students"
  homepage "https://om.everydayapps.com/"
  url "https://files.pythonhosted.org/packages/source/o/objective-morality/objective_morality-0.8.0.tar.gz"
  sha256 "REPLACE_WITH_VERIFIED_SHA256_OF_0.8.0_SDIST"
  license "MIT"

  depends_on "python@3.15"

  def install
    virtualenv_install_with_resources
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/morals --version")
    assert_match "usage: morals", shell_output("#{bin}/morals --help")

    engines = JSON.parse(shell_output("#{bin}/morals engines --format json"))
    assert_equal 28, engines.fetch("engines").length

    report = JSON.parse(
      shell_output("#{bin}/morals run --document-case trolley_multitradition " \
                   "--engine kantian --format json"),
    )
    assert_equal "evaluation-report", report.fetch("document")
    assert_equal "2", report.fetch("schema_version")
    assert_equal ["kantian"], report.fetch("profile").fetch("engine_ids")
    assert_equal "Kantian", report.fetch("engines").first.fetch("display_name")

    demo = shell_output("#{bin}/morals demo")
    assert_match "Evaluation report: trolley_multitradition", demo
  end
end
