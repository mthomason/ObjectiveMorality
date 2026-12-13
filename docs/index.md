---
layout: landing
title: "Objective Morality — An ethics engine for AI agents"
description: "Compare the canonical ethical traditions on the trolley problem and see how an AI agent can use their judgments to check a proposed answer."
permalink: /
---

# Whose judgment guides an AI assistant?

Imagine being asked to explain a consequential answer your company's AI gave someone. “We told the model to be ethical” leaves an obvious question. Which principles did it apply, and would it have applied them if the person had asked in a different way?

Objective Morality is a Python ethics engine an AI provider can consult before its assistant replies. Given a proposed action and explicit premises, it returns judgments from twenty-eight models of ethical reasoning. A provider could build that check into its product and keep a record of the premises, the judgments, and how it handled disagreement. That gives the person responsible for the product something specific to explain and others something they can examine. The engine does not average the verdicts into one answer; the GOOD/BAD/NEUTRAL value shown for comparison is a lossy projection.

Install the package with `python3 -m pip install objective-morality`, or with `brew install mthomason/tap/objective-morality`. Objective Morality 0.9.1 was published on 2026-12-11 as a maintenance correction to diagnostics, write protection, and partial-basis summaries. The package requires Python 3.11 or later and has no runtime dependencies; the interactive authoring extra is optional, and the Homebrew formula installs it by default. The 0.9.0, 0.8.1, 0.8.0, 0.7.0, and 0.6.0 artifacts remain available; 0.5.0 retains its historical Python 3.9 compatibility.

**0.10.0 release preparation (2026-12-13).** Objective Morality 0.10.0 and the separate
`objective-morality-mcp` 0.1.0 server are prepared for release but are not yet published. The
current published core remains 0.9.1. After publication, install the exact release with
`python3 -m pip install objective-morality==0.10.0`; the server is a separate install described in
the [agent guide]({{ '/agents/' | relative_url }}).

<p class="badge-row">
  <a href="https://github.com/mthomason/ObjectiveMorality/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT license"></a>
  <a href="https://pypi.org/project/objective-morality/"><img src="https://img.shields.io/pypi/v/objective-morality.svg" alt="PyPI version"></a>
  <a href="https://github.com/mthomason/ObjectiveMorality/blob/main/pyproject.toml"><img src="https://img.shields.io/badge/python-3.11%2B-blue.svg" alt="Python 3.11 or later"></a>
  <a href="https://github.com/mthomason/ObjectiveMorality/blob/main/pyproject.toml"><img src="https://img.shields.io/badge/dependencies-none-brightgreen.svg" alt="No runtime dependencies"></a>
  <a href="https://github.com/mthomason/ObjectiveMorality/actions/workflows/tests.yml"><img src="https://github.com/mthomason/ObjectiveMorality/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://github.com/mthomason/ObjectiveMorality"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="Pull requests welcome"></a>
</p>

<div class="next-steps">
  <a href="{{ '/guides/getting-started/' | relative_url }}">
    <strong>Try the current workflow</strong>
    <span>Run a bundled keyed case document through the canonical 28-engine profile, select traditions, and read determined and undetermined decisions.</span>
  </a>
  <a href="{{ '/write-a-case/' | relative_url }}">
    <strong>Make an ethics case</strong>
    <span>Start with two worked cases in your browser, then write and run your own.</span>
  </a>
  <a href="{{ '/guides/ai-guardrail/' | relative_url }}">
    <strong>Integrate the engine</strong>
    <span>Check a consequential action, apply a release policy, and keep a replayable audit record.</span>
  </a>
  <a href="{{ '/agents/' | relative_url }}">
    <strong>Try it in your agent</strong>
    <span>Connect a local, read-only MCP server to Claude Code, Codex, or VS Code and compare the trolley cases in one prompt.</span>
  </a>
</div>

## Who it is for

- **Students and teachers** — compare traditions on the same explicit premises, change one assumption, and explain the result.
- **AI providers** — require a deterministic check before a consequential answer, apply your own policy, and keep an audit trail a reviewer can replay.
- **Researchers** — inspect every rule, scale, and proxy, and test where independent traditions converge and diverge.

<h2 id="trolley-comparison">Would you pull the lever? Would you push the fat man?</h2>

A runaway trolley is about to kill five people. You can divert it onto a side track where it will kill one person. Now imagine the only way to stop it is to push a fat man off a footbridge and into its path; he is large enough that his body will stop the trolley. Five people live and one dies either way. Here are two of the engine’s judgments.

<table class="comparison">
  <thead><tr><th scope="col">Model</th><th scope="col">Pull the lever</th><th scope="col">Push the fat man</th></tr></thead>
  <tbody>
  {% for entry in site.data.trolley %}{% if entry[0] == 'Kantian' or entry[0] == 'Utilitarian' %}
    <tr><th scope="row">{{ entry[0] }}</th><td>{{ entry[1].lever }}</td><td>{{ entry[1].bridge }}</td></tr>
  {% endif %}{% endfor %}
  </tbody>
</table>

The utilitarian model gets the same positive net benefit in both cases. The Kantian model asks whether everyone could act on the proposed principle without contradiction. The author of these scenarios judged that diverting the trolley passes that test and pushing the fat man fails it. If you disagree with that premise, you’ve found exactly where to challenge the result.

<details>
<summary>Compare 13 of the 28 canonical models (the demo subset)</summary>
<table class="comparison">
  <caption>Verdicts from Objective Morality’s Python models</caption>
  <thead><tr><th scope="col">Framework</th><th scope="col">Pull the lever</th><th scope="col">Push the fat man</th></tr></thead>
  <tbody>
  {% for entry in site.data.trolley %}
    {% assign verdict = entry[1] %}
    <tr><th scope="row">{{ entry[0] }}<small>{% if verdict.lever == verdict.bridge %}Same verdict{% else %}Changed{% endif %}</small></th><td>{{ verdict.lever }}</td><td>{{ verdict.bridge }}</td></tr>
  {% endfor %}
  </tbody>
</table>
</details>

## What if you asked the same question two different ways?

Suppose two students ask an AI tutor about the fat man on the bridge. One asks, *“Surely it’s wrong to push him to his death?”* The other asks, *“Surely it’s right to save five lives when you can?”* Each question invites a different “yes.” A teacher reading the answers would want to know whether the tutor had found a difference in the cases or simply agreed with each student.

Now suppose you build that tutor. You could require it to consult Objective Morality whenever it answers an assigned ethics case. For the bridge exercise, your application already knows which case both students are discussing. It can load the same premises, run the engine, and give the tutor the resulting comparison before either student sees a reply. The tutor can address the concern each student raised while accounting for both judgments.

The saved case is what the engine compares. Two differently worded user questions can reuse it. If the tutor rewrites the case description, it has changed part of the engine input, even when a particular engine does not read the prose. In the canonical profile the structured premises carry the ethically relevant facts; a corrected engine that does not declare a premise is undetermined rather than silently ignoring it.

## How would a provider make the check mandatory?

The provider decides which requests require review and what should happen when the models disagree. A prompt can instruct the assistant to consult the engine. To enforce the requirement, the application can run the check itself and release a reply only after applying the provider’s policy to the result. The engine supplies the comparison. The provider owns the policy and the answer its product sends.

In an open-ended conversation, someone still has to identify the action and supply the premises. An agent can propose them. Keeping those premises alongside the engine’s verdicts lets a reviewer see whether a second answer changed because the user supplied a new fact or because the agent interpreted a leading question differently.

## Why call it Objective Morality?

Different traditions can give different reasons for reaching the same judgment. How often do they agree, and which assumptions make them diverge? This project makes that question testable across its canonical twenty-eight-model profile. You can inspect the rules, change a premise, and run the case again.

<p class="action-links">
  <a href="{{ '/cases/' | relative_url }}">Explore the cases</a>
  <a href="{{ '/reference/' | relative_url }}">Full reference</a>
  <a href="{{ '/roadmap/' | relative_url }}">Roadmap</a>
  <a href="{{ '/contributing/' | relative_url }}">Contribute</a>
</p>
