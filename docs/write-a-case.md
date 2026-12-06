---
layout: landing
title: "Write your first ethics case"
description: "Turn a dilemma into a typed Python case, change one premise, and explain the resulting judgment in your own argument."
permalink: /write-a-case/
---

# Write your first ethics case

You promised to cover a friend’s library shift. A classmate asks for help studying, and you leave to help. **Would your judgment change if your friend had released you from the promise?** In this exercise you’ll make both cases, run them, and explain the difference.

## Start on paper

Write down the action, then separate the facts from your interpretation. The original promise and the decision to leave are facts of this story. Calling the help an act of *beneficence* and leaving a breach of *fidelity* are judgments you’ll have to defend. Predict which duty should carry more weight. We’ll use the Rossian model because it lets you represent both duties in the same decision.

If you’d like to practice before installing anything, pick a pair in the [case gallery]({{ '/cases/' | relative_url }}). Cover the verdicts, predict one, then follow the premise links and explain one result that surprised you.

## Run the typed example

1. [Download the project ZIP](https://github.com/mthomason/ObjectiveMorality/archive/refs/heads/main.zip), extract it, and open the folder containing `README.md` and `morals` in a Python editor. You’ll need Python 3.9 or later. The exercise uses only the standard library.
2. Copy `docs/assets/examples/study_case.py` to that top folder, beside `README.md`. You can also [get the starter here]({{ '/assets/examples/study_case.py' | relative_url }}). Open your working copy in the editor.
3. Read the case below. A *type* gives a field a specific kind of value. For example, `DutyType` offers named choices. In an editor with Python completion, typing `DutyType.` shows the available duties. Choosing one supplies the spelling the engine expects.

```python
{% include_relative assets/examples/study_case.py %}
```

The first block describes your premises. The runner evaluates them. The last line saves your inputs as JSON so another student can reproduce your case without retyping it.

Open the editor’s terminal in the folder containing your working copy and run:

```sh
python3 study_case.py
```

On Windows, try `py study_case.py`. If Python cannot find `morals`, check that your copy of `study_case.py` sits beside the `morals` folder. Expect these three lines:

```text
Rossian: Impermissible
Comparison group: BAD
Saved: moral_data/my_library_shift.json
```

**Why impermissible?** At the default medium time horizon, this implementation gives beneficence a weight of 6 and fidelity a weight of 9. Acting as a friend adds 3 to fidelity. The violated duty weighs 12 against 6 upheld, a difference larger than the model’s uncertainty margin in this case. Those weights are choices made by the software’s author. You can question them in your paper.

## Change one premise

Save a copy as `released_shift.py`. In this version your friend has agreed to cover the shift after all. Make three edits:

1. Change the description to record your friend’s agreement.
2. Change `duties_violated=[DutyType.FIDELITY]` to `duties_violated=[]`. The empty list expresses your judgment that the promise was discharged. Keep beneficence and the actor’s role the same.
3. Change the save name to `"my_released_shift"` so you keep both JSON files.

Run `python3 released_shift.py`. The Rossian result becomes **Permissible**, grouped under **GOOD**. Of the inputs used by the rule, only the fidelity violation changed. Try changing the English description alone in another copy: the models read the structured fields, so that edit alone preserves the verdict.

## Which fields does my own case need?

| Question to ask | Where to put your answer |
| --- | --- |
| Could everyone act on this principle? | In `UniversalizedResult`, set `self_collapse=True` if universal adoption would defeat the practice itself, or `contradiction_in_will=True` if you judge a rational agent could not will its universal adoption. Explain why. |
| Who benefits or suffers? | `Consequences` holds integer estimates for `net_utility` and `net_flourishing`, a `TimeHorizon`, and effects on individuals such as `ImpactSubject.STUDENT`. Supply the overall estimate separately and explain the scale you chose. |
| What happens to cooperation or public trust? | `CooperativeOutcome` records stability and change in societal trust. The current Rawlsian rule uses a decline in trust as a proxy for injustice. Consider whether that proxy fits your case. |
| Whose relationship changed? | In `TrustImpact`, record any breach, the relationship (such as `RelationshipType.FRIEND_FRIEND`), and its change (such as `RelationshipImpact.WEAKENS`). |
| What does the act express about the actor? | `Agent` records role, virtues, and vices. The Nietzschean rule also reads `Consequences.power_expression`. Explain what evidence supports any trait or score you assign. |
| Which obligations compete? | In `DutyAssessment`, list the duties upheld and violated. The choices are fidelity, reparation, gratitude, justice, beneficence, self-improvement, and non-maleficence. |

The runner returns eight verdicts even when you fill in only a few fields. Omitted fields have defaults: for instance, net utility starts at zero and universalization flags start false. In the library exercise you supplied premises for a duty argument. To discuss consequences in your paper, first give and defend your own consequence estimates.

## Turn the output into an argument

Use the framework’s own verdict. The result’s `value_str` gives its label, `quality` explains the label’s meaning, and `core` groups it under GOOD, BAD, or NEUTRAL. For example, Rossian *Conflicting* maps to NEUTRAL because the rule finds competing duties too close to resolve. Describing that as “nothing morally important happened” would miss the dilemma.

A useful homework paragraph answers four questions. **What did I predict? Which premise did I encode? Which rule explains the result? What could a reasonable reader dispute?** In the shift case, you might agree that release from a promise matters while questioning the extra weight assigned to friendship. Cite your assigned reading for the philosopher’s position. Cite Objective Morality for the behavior you observed, naming the case and the Git commit you ran. Include the saved inputs so someone else can repeat the comparison.

## Share a case or add it to the app

Your classmate can put the saved file in their own `moral_data` folder and run the following as a script beside the README. The loader takes the filename without `.json`.

```python
from morals.moral_engine import MoralEngineRunner
from morals.moral_json import MoralContextManager

case = MoralContextManager().load_context("my_library_shift")
runner = MoralEngineRunner()
results = runner.run_engines("library_shift", case)
runner.display_results("library_shift", case, results)
```

Prefer working in the app itself? Open [the typed examples in main()](https://github.com/mthomason/ObjectiveMorality/blob/main/morals/main.py) and search for `context_charity`. Follow its pattern inside `main()`: construct a context, call `engine_runner.run_engines` with a unique case name, and add the matching `engine_runner.display_results` call alongside the others at the end. Run `python3 -m morals` from the top folder. The demo runs the cases explicitly listed there.

When you want to look under the hood, [moral_context.py](https://github.com/mthomason/ObjectiveMorality/blob/main/morals/moral_context.py) defines the inputs you can choose, [moral_engine.py](https://github.com/mthomason/ObjectiveMorality/blob/main/morals/moral_engine.py) shows how each model evaluates them, and [moral_value.py](https://github.com/mthomason/ObjectiveMorality/blob/main/morals/moral_value.py) defines the verdicts and their meanings.
