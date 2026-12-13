# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

class ObjectiveMorality < Formula
  include Language::Python::Virtualenv

  desc "Deterministic ethics engine for AI agents and philosophy students"
  homepage "https://om.everydayapps.com/"
  url "https://files.pythonhosted.org/packages/05/a9/0d297c3331a9137b90f42bf243879b879851ca8ad77a1b4da496cd25fff2/objective_morality-0.10.0.tar.gz"
  sha256 "9b743317242780f1f81acc7235813d201c9ffc2181ee3ed3d3a17becaa52a50f"
  license "MIT"

  depends_on "python@3.15"

  resource "questionary" do
    url "https://files.pythonhosted.org/packages/f6/45/eafb0bba0f9988f6a2520f9ca2df2c82ddfa8d67c95d6625452e97b204a5/questionary-2.1.1.tar.gz"
    sha256 "3d7e980292bb0107abaa79c68dd3eee3c561b83a0f89ae482860b181c8bd412d"
  end

  resource "prompt-toolkit" do
    url "https://files.pythonhosted.org/packages/7d/ea/39b988c938f75cb75d7045b5c69f8bfed47ee2152c8837fb403de29d6fb8/prompt_toolkit-3.0.53.tar.gz"
    sha256 "9ec8a0ad96d5c56148b3f914aa79c1564c3fde5d2e6b876e7bc327e353cf8fa6"
  end

  resource "wcwidth" do
    url "https://files.pythonhosted.org/packages/26/a7/47de4acf6d05145685a9c8ac9de666af935a1cf491197e8add76d4c4f21d/wcwidth-0.9.6.tar.gz"
    sha256 "17ed780897b9dcc95eb71324425b2bc0500a6f4d4f2461db6ac4fd212daa3f3c"
  end

  def install
    virtualenv_install_with_resources
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/morals --version")
    assert_match "usage: morals", shell_output("#{bin}/morals --help")

    engines = JSON.parse(shell_output("#{bin}/morals engines --format json"))
    assert_equal 28, engines.fetch("engines").length

    report = JSON.parse(
      shell_output("#{bin}/morals run --case trolley_multitradition " \
                   "--engine kantian --format json"),
    )
    assert_equal "evaluation-report", report.fetch("document")
    assert_equal "2", report.fetch("schema_version")
    assert_equal ["kantian"], report.fetch("profile").fetch("engine_ids")
    assert_equal "Kantian", report.fetch("engines").first.fetch("display_name")

    requirements = shell_output("#{bin}/morals requirements --engine kantian")
    assert_match "kantian.humanity_used_merely_as_means", requirements

    reasons = shell_output(
      "#{bin}/morals analyze --case trolley_fat_man --engine kantian " \
      "--preset research --reason",
    )
    assert_match "Reasons (--reason)", reasons
    assert_match "kantian.humanity_used_merely_as_means = true", reasons

    foil = shell_output(
      "#{bin}/morals analyze --case trolley_fat_man --engine kantian " \
      "--preset research --foil PERMISSIBLE_FROM_DUTY",
    )
    assert_match "Foil (--foil)", foil
    assert_match(/reachability reachable\s+\(witnessed\)/, foil)

    assert_match "2.", shell_output(
      "#{libexec}/bin/python -c 'import questionary; print(questionary.__version__)'",
    )
    interactive = pipe_output(
      "#{bin}/morals new --interactive --plain --engine kantian " \
      "--output interactive_case.json",
      "A doctor considers lying to a patient to obtain consent.\n" \
      "interactive_case\n1\n1\n2\n",
    )
    assert_match "Saved case:", interactive
    case_document = JSON.parse(File.read("interactive_case.json"))
    assert_equal "interactive:kantian", case_document.fetch("profile")
    assert_equal true, case_document.fetch("premises").fetch(
      "kantian.maxim_fails_conception",
    ).fetch("value")

    demo = shell_output("#{bin}/morals demo")
    assert_match "Trolley switch (trolley_switch) vs footbridge", demo
  end
end
