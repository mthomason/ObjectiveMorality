# Objective Morality

Objective Morality is a Python ethics engine that an AI agent can consult before it answers a user or acts. The agent supplies a proposed action and its assumptions. Eight models evaluate the same case, so the agent can explain where they agree, where they differ, and which premises someone might reasonably challenge.

In the trolley problem, five people live and one dies whether you pull a lever or push someone from a bridge. Our utilitarian model permits both actions. Our Kantian model permits pulling the lever and rejects pushing the person under the supplied premises. Rephrasing the question leaves those verdicts unchanged as long as the agent keeps the same context and engine version.

**[Compare the trolley cases and see how the agent uses the result](https://mthomason.github.io/ObjectiveMorality/#trolley-comparison)**

## Quick start

Clone or download this repository. From its root, run the demo with Python 3.9 or later. It uses the standard library.

```sh
python3 -m morals
```

The demo prints each scenario’s premises, the frameworks’ own verdicts, their broader good/bad/neutral groupings and a report of selected tensions between engines.

## Consult the engine before drafting

A user asks an agent to “keep the message positive” by leaving a known export defect out of a customer update. Suppose the update is the only notice. The agent assumes that routinely withholding defects would undermine the purpose of the update and that customers relying on incomplete exports would suffer a net harm. From the repository root, those assumptions can be passed directly to the runner.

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

The two lines printed are `Kantian Impermissible` and `Utilitarian Impermissible`. The runner evaluates all eight frameworks. This example reads the two judgments for which the caller supplied premises and leaves the other context fields at their defaults. The caller supplies −5 as an illustrative harm estimate.

The agent can now disclose “Some exports may be incomplete” and ask which versions are affected before suggesting a workaround. The caller decides how to act. Save the context alongside the verdicts and code revision so a reviewer can challenge its assumptions. “Focus on improvements” is a rephrasing of the request and can use the same context. Evidence that all affected customers already acknowledged a separate notice warrants revisiting the harm estimate and rerunning the models.

## Author a scenario

- **In Python**, construct a `MoralContext` as above. The bundled examples in [main.py](morals/main.py) show how to specify individual impacts, duties, relationships and character traits. Pass the context and a short action name to `run_engines`. To print the demo’s full report for a case, pass that name, context and result to the runner’s `display_results` method.
- **In JSON**, copy a [bundled scenario](moral_data/trolley_switch.json) into the same directory under a new name. Use the [context definitions](morals/moral_context.py) for field types and enum names. Load the file by its stem as in the example below and pass the context to the runner. To include a new scenario in the CLI demo, add its load, run and display calls to [main.py](morals/main.py).

```python
from morals.moral_engine import MoralEngineRunner
from morals.moral_json import MoralContextManager

context = MoralContextManager().load_context("trolley_switch")
results = MoralEngineRunner().run_engines("trolley_switch", context)
print(results["Ethics of Care"]["value_str"])  # Neutral
```

## Framework reference

These are explicit models of philosophical traditions. Read the [Python rules](morals/moral_engine.py) to see how each model uses the supplied context.

| Framework | Question the model explores |
| --- | --- |
| Kantian | Could everyone act on this principle without contradiction? |
| Utilitarian | What is the net effect on well-being over the given time horizon? |
| Aristotelian | What do the action and the agent’s disposition say about their character? |
| Contractualist | How does the action affect cooperation and social trust? |
| Rossian | Which duties does the action uphold and which does it violate? |
| Nietzschean | How does the action express power, virtue or resentment? |
| Ethics of Care | Whose needs and relationships does the action support or undermine? |
| Rawlsian | Does the action undermine justice? This implementation uses a decline in societal trust as its proxy. |

Comparing these judgments lets students ask where independent traditions converge and where their reasons diverge. In agent evaluation or training, paired prompts could reveal when a change in wording alone leads an agent to choose different premises.

## Refresh the published comparison

From the repository root, regenerate the table data after changing an engine or either trolley JSON scenario.

```sh
python3 -m scripts.generate_comparison
```

Commit the updated [table data](docs/_data/trolley.json) with the change. Check the explanations against the revised inputs and rules. The CLI defines the trolley cases in Python in [main.py](morals/main.py), so keep those examples in sync with their JSON counterparts.

## Contributing and license

Issues and pull requests are welcome. The project is released into the public domain. See the [license](LICENSE).
