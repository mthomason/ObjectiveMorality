---
layout: landing
title: "Objective Morality | An ethics engine for AI agents"
description: "Compare eight ethical models on the trolley problem and see how an AI agent can use their judgments to check a proposed answer."
permalink: /
---

<h1 id="trolley-comparison">Would you pull the lever? Would you push the person?</h1>

A runaway trolley is about to kill five people. You can divert it onto a side track where it will kill one person. Now imagine the only way to stop it is to push someone from a footbridge. The cost in lives is the same. Does your answer change?

Objective Morality lets you put that question to eight models of ethical reasoning and inspect the assumptions behind their answers. You can run the comparison yourself. The project also explores what happens when the one being asked for advice is an AI assistant. First, consider two of the models.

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

## What if you asked the same question two different ways?

Suppose two students ask an AI tutor about the person on the bridge. One asks, *“Surely it’s wrong to push someone to their death?”* The other asks, *“Surely it’s right to save five lives when you can?”* Each question invites a different “yes.” A teacher reading the answers would want to know whether the tutor had found a difference in the cases or simply agreed with each student.

Now suppose you build that tutor. You could require it to consult Objective Morality whenever it answers an assigned ethics case. For the bridge exercise, your application already knows which case both students are discussing. It can load the same premises, run the engine, and give the tutor the resulting comparison before either student sees a reply. The tutor can address the concern each student raised while accounting for both judgments.

## Who requires the check?

The developer or organization deploying the assistant makes that decision. A prompt can tell the assistant when to call the engine and how to use its results. To make the check mandatory, the application itself can hold the answer until the engine returns a result for the case. The Python engine supplies the judgments. Connecting it to the assistant and deciding how to handle disagreement are integration decisions for its operator.

In an open-ended conversation, someone still has to identify the action and supply the premises. An agent can propose them. Keeping those premises alongside the engine’s verdicts lets a reviewer see whether a second answer changed because the user supplied a new fact or because the agent interpreted a leading question differently.

## Why call it Objective Morality?

Different traditions can give different reasons for reaching the same judgment. How often do they agree, and which assumptions make them diverge? This project makes that question testable within its eight models. You can inspect the rules, change a premise, and run the case again.

[Run the Python demo or call the engine from an agent](https://github.com/mthomason/ObjectiveMorality#quick-start)
