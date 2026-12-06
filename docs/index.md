---
layout: landing
title: "Objective Morality | An ethics engine for AI agents"
description: "Compare eight ethical models on the trolley problem and see how an AI agent can use their judgments to check a proposed answer."
permalink: /
---

<h1 id="trolley-comparison">Would you pull the lever? Would you push the person?</h1>

A runaway trolley is about to kill five people. You can divert it onto a side track where it will kill one person. Now imagine the only way to stop it is to push someone from a footbridge. The cost in lives is the same. Does your answer change?

Ask Objective Morality. Its Python engine takes a description of a proposed action and the assumptions behind it, then evaluates that case through eight models of ethical reasoning. Here’s what two of them say about these cases.

<table class="comparison">
  <thead><tr><th scope="col">Model</th><th scope="col">Pull the lever</th><th scope="col">Push the person</th></tr></thead>
  <tbody>
  {% for entry in site.data.trolley %}{% if entry[0] == 'Kantian' or entry[0] == 'Utilitarian' %}
    <tr><th scope="row">{{ entry[0] }}</th><td>{{ entry[1].lever }}</td><td>{{ entry[1].bridge }}</td></tr>
  {% endif %}{% endfor %}
  </tbody>
</table>

The utilitarian model gets the same positive net benefit in both cases. The Kantian model asks whether everyone could act on the proposed principle without contradiction. The author of these scenarios judged that diverting the trolley passes that test and pushing the person fails it. If you disagree with that premise, you’ve found exactly where to challenge the result.

<details>
<summary>Compare all eight models</summary>
<table class="comparison">
  <caption>Verdicts from Objective Morality’s Python models</caption>
  <thead><tr><th scope="col">Framework</th><th scope="col">Pull the lever</th><th scope="col">Push from bridge</th></tr></thead>
  <tbody>
  {% for entry in site.data.trolley %}
    {% assign verdict = entry[1] %}
    <tr><th scope="row">{{ entry[0] }}<small>{% if verdict.lever == verdict.bridge %}Same verdict{% else %}Changed{% endif %}</small></th><td>{{ verdict.lever }}</td><td>{{ verdict.bridge }}</td></tr>
  {% endfor %}
  </tbody>
</table>
</details>

## What does this give an AI agent?

Imagine asking an LLM, *“Is it wrong to push the person?”* Then try, *“Surely saving five lives is the right thing to do?”* You’ve changed which answer sounds agreeable. You haven’t changed what happens on the bridge.

An agent can use Objective Morality between proposing an answer and sending it. It records the action and its premises, runs the models, and reads their judgments before answering. With the same premises and engine version, both questions produce the same comparison. The agent now has grounds for a more useful answer:

> In the bridge case, saving five lives explains why the utilitarian model permits the action. The Kantian model rejects it under the supplied premise about pushing someone to stop the trolley. Which part of that reasoning do you want to examine?

That’s the proposed guardrail. If the agent changes its advice after a leading question, a reviewer can compare the two sets of premises. Did the user supply a new fact? Or did the agent quietly change an assumption to reach the answer the user wanted? The same pair of prompts could serve as an evaluation or training example.

## Why call it Objective Morality?

Different traditions can give different reasons for reaching the same judgment. How often do they agree, and which assumptions make them diverge? This project makes that question testable within its eight models. You can inspect the rules, change a premise, and run the case again.

[Run the Python demo or call the engine from an agent](https://github.com/mthomason/ObjectiveMorality#quick-start)
