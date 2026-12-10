# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason
#
# Finalized formula for the public mthomason/homebrew-tap.
#
# The published copy is Formula/objective-morality.rb in that tap. This
# repository copy records the exact URL and digest that were verified against
# the immutable v0.8.0 GitHub Release and PyPI source distribution.

class ObjectiveMorality < Formula
  include Language::Python::Virtualenv

  desc "Deterministic ethics engine for AI agents and philosophy students"
  homepage "https://om.everydayapps.com/"
  url "https://files.pythonhosted.org/packages/98/19/71394049a387018c0e3f92c1d9548aee70593604dd8f214145e40adc9724/objective_morality-0.8.0.tar.gz"
  sha256 "028a4f09605885d9f63804fe127fda74944707dbaee922225c92e2bde457fd53"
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
