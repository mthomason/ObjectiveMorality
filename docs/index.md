---
layout: landing
title: "The trolley problem through eight ethical frameworks"
description: "Five people live and one dies. Compare eight Python models on pulling a lever versus pushing someone from a bridge, then see how an agent can use their verdicts."
permalink: /
---

<h1 id="trolley-comparison">Pull the lever or push someone from a bridge?</h1>

Pull a lever and a runaway trolley takes a side track, killing one person. Push someone from a bridge and their body stops the trolley. Five people live and one dies in each case. **Which ethical frameworks change their verdict?**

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

**Why does the Kantian verdict change?** The model asks whether everyone could act on the same principle. In the lever case, the caller sets both universalization flags, `self_collapse` and `contradiction_in_will`, to false. In the bridge case both are true. Either flag is enough for the Kantian rule to return *Impermissible*. The scenarios also differ in trust, duties and motive. This rule reads only those two flags.

**Why does the utilitarian verdict hold?** Both contexts give `net_utility` a value of +4 over a long time horizon. The engine discounts it to +2 in each case. Positive effective utility yields *Permissible*.

[Share the trolley comparison]({{ '/' | relative_url }}#trolley-comparison)

## Before an agent sends the customer update

“Keep the message positive. Leave out the export defect.” A writing agent could draft a cheerful update that leaves customers relying on incomplete exports. Before answering, it can check the proposed omission against explicit ethical rules.

Suppose this update is the customers’ only notice. The agent judges that routine concealment would defeat the purpose of a status update, and that leaving customers unaware would cause harm overall. Here is how the caller can record those two assumptions and consult the engine.

```python
from morals.moral_context import Consequences, MoralContext, UniversalizedResult
from morals.moral_engine import MoralEngineRunner

context = MoralContext(
    action_description="Omit a known export defect from the customer update.",
    universalized_result=UniversalizedResult(self_collapse=True),
    consequences=Consequences(net_utility=-5),
)
results = MoralEngineRunner().run_engines("omit_defect", context)
for name in ("Kantian", "Utilitarian"):
    print(name, results[name]["value_str"])
```

Both models return *Impermissible*. The −5 is the caller’s illustrative estimate of harm. The other context fields retain their defaults, so the agent relies here on the two judgments it supplied premises for. It revises the draft to say “Some exports may be incomplete” and asks the release owner which versions are affected before giving customers instructions.

An LLM can still choose convenient premises. Saving the context makes that choice visible. If “keep it positive” becomes “focus on improvements,” a reviewer can hold the context fixed and reproduce the verdicts with the same engine version. If the release owner confirms every affected customer has already received and acknowledged a separate notice, the agent can reconsider the harm of omitting a *reminder*, revise `net_utility` and rerun. A reviewer can inspect the change and challenge the estimate.

## Where do independent traditions agree?

Objective Morality is a proposed moral guardrail for agents. Its Python rules give an agent an external check between choosing an action and carrying it out. The caller still establishes the facts, chooses premises and decides how to act when judgments differ.

The trolley cases let a classroom explore where traditions converge and which assumptions pull them apart. A developer could also use paired prompts in evaluation or training to see whether a change in wording leads an agent to quietly change its premises.

[Run the examples or write a scenario on GitHub](https://github.com/mthomason/ObjectiveMorality#quick-start)
