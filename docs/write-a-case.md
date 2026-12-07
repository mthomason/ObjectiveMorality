---
layout: landing
title: "Write your first ethics case"
description: "Explore two worked cases, change one premise, and explain why the engine's verdict changed."
permalink: /write-a-case/
---

# Write your first ethics case

You promised to cover a friend's library shift. A classmate asks for help studying, and you leave to help without arranging cover. Your friend's shift is uncovered, and your classmate gets the help they asked for. Did you do something wrong?

Two duties pull in different directions. **Beneficence** is the duty to help others. **Fidelity** is the duty to keep promises. The interesting question is not whether one duty exists, but how they should be weighed. Start with a prediction, then look at what the engine says.

## Explore two worked cases

Write down your prediction: in the original story, should the Rossian model say the action is **permissible** or **impermissible**? Then reveal the engine's verdicts for the original story and for a version where your friend releases you from the promise.

<details>
<summary>Reveal the engine's verdicts for both versions</summary>

{% include case-verdicts.html first="library_shift" label="Original promise" second="library_shift_released" other="Friend releases you" caption="The same story with one changed fact" %}

</details>

The first column is the original story. The second column is the same story with one changed fact: your friend released you from the promise. Only one model changes its verdict. The rest hold steady because this exercise supplies premises only for the duty argument; the other models use their defaults.

### What changed, and why

1. **Which fact changed.** In the original story, you left before your friend released you from the promise. In the second version, your friend released you first. That is the only fact that changed.

2. **How you turned it into a premise.** The Rossian model does not read the English description. It reads `MoralContext.duty_assessment`. In the original case, the premise is:
   ```python
   duties_upheld = [DutyType.BENEFICENCE]
   duties_violated = [DutyType.FIDELITY]
   ```
   In the released case, the promise is discharged, so the premise becomes:
   ```python
   duties_upheld = [DutyType.BENEFICENCE]
   duties_violated = []
   ```
   Beneficence stays upheld in both. The violated-duty list is where the changed fact enters the model.

3. **Why the Rossian verdict changed.** At the default medium time horizon, beneficence has a weight of 6 and fidelity has a weight of 9. Because the agent is a friend, fidelity gains 3 more, for 12. In the original case, the violated duty weighs 12 against 6 upheld. The difference is 6, which exceeds this case's uncertainty margin of 4, so the model returns **Impermissible**. In the released case, nothing is violated: 6 upheld against 0 violated, with an uncertainty margin of 3. The model returns **Permissible**. The weights are choices made by the software's author; you can question them in your paper.

That is the whole method. A fact changes, you state which premise it changes, and the engine shows which model's verdict follows.

## Choose your path

You can stop here and use the comparison in a paper, or take one of two next steps.

### Run these cases on your computer

This path runs the two cases above as Python programs and saves their inputs as JSON.

#### What you need

- A computer with **Python 3.11 or later**. Check by opening a terminal and running `python3 --version` (macOS) or `py --version` (Windows). If neither works, install Python from [python.org](https://www.python.org/downloads/).
- A text editor. VS Code, TextEdit in plain-text mode, and Notepad all work.
- A terminal. On macOS, open **Terminal** from Spotlight. On Windows, open **PowerShell** from the Start menu.

#### Get the package

Install the published package:

```sh
python3 -m pip install objective-morality
```

Then download `docs/assets/examples/study_case.py` and `docs/assets/examples/released_shift.py` from the repository (or copy them from a clone) into any folder you can run from. The scripts import the installed `morals` package.

If you prefer a full checkout without installing, [download the project ZIP](https://github.com/mthomason/ObjectiveMorality/archive/refs/heads/main.zip) or run `git clone https://github.com/mthomason/ObjectiveMorality.git`. In that case, keep the example scripts beside the `morals` folder so the import works.

#### Run the two cases

Copy `docs/assets/examples/study_case.py` and `docs/assets/examples/released_shift.py` into the folder you will run from. If you installed the package, the scripts can run anywhere; if you are using a checkout without installing, keep them beside the `morals` folder. The complete original program is:

```python
{% include_relative assets/examples/study_case.py %}
```

Run it from the project folder:

```sh
python3 study_case.py
```

On Windows, use `py study_case.py`. Expect:

{% include generated/study-case-output.md %}

Now run the released version:

```sh
python3 released_shift.py
```

Expect:

{% include generated/released-shift-output.md %}

The full nine-case demo is optional:

```sh
python3 -m morals demo
```

It runs nine selected cases and prints the verdicts, the good/bad/neutral groupings, and a consistency report. The repository bundles 15 cases; the demo is a selection, not an inventory. You do not need it to follow this guide.

### Write a case of your own

Copy `study_case.py` to `my_first_case.py` and open it in your editor. The program has five parts:

- **The imports** bring in the context types, the runner, and the JSON manager.
- **`MoralContext`** holds the story and the premises. `action_description` is mostly for humans, but the Ethics of Care model also reads care-related words such as help, protect, and support.
- **`Agent`** records who acted and how they are related. `AgentType.FRIEND` gives the Rossian model its friendship modifier.
- **`DutyAssessment`** lists the duties upheld and violated. This is where the changed fact enters.
- **`MoralEngineRunner`** runs all eight models. `results` is a dictionary; `value_str` is the label, and `core` groups it under GOOD, BAD, or NEUTRAL.
- **`MoralContextManager`** saves the inputs as JSON so someone else can reproduce the case.

#### Change one premise

Make three edits to `my_first_case.py`:

1. Change the description to record your friend's release.
2. Change `duties_violated=[DutyType.FIDELITY]` to `duties_violated=[]`.
3. Change the save name to `"my_released_shift"` so you keep both JSON files.

Run your edited file:

```sh
python3 my_first_case.py
```

Expect:

{% include generated/released-shift-output.md %}

The checked-in reference version is `released_shift.py`. It is the same program after those three edits; run it with `python3 released_shift.py` if you want to compare your file with it.

```python
{% include_relative assets/examples/released_shift.py %}
```

Try changing only the English description in another copy. **For this Rossian exercise**, the verdict does not change, because the Rossian model reads `duty_assessment`, not the prose. That is not a general rule: the Ethics of Care model reads `action_description` for care-related words such as help, protect, and support, so rewriting the description can change that model's verdict. Keep the exercise focused on Ross; the [full reference]({{ '/reference/' | relative_url }}#the-data-model) lists which models read which fields.

Two differently worded user questions can still be evaluated against the same saved case. If an agent rewrites the case description, it has changed part of the engine input. That is the lesson to carry into your paper: a moral argument has to say which premise it is changing and why.

#### Open the saved JSON

The program saves `moral_data/my_library_shift.json` (or `my_released_shift.json`). The file contains the same premises you supplied, in a form another program can load. The bundled [library_shift.json](https://github.com/mthomason/ObjectiveMorality/blob/main/morals/data/cases/library_shift.json) has the same shape. The [full reference]({{ '/reference/' | relative_url }}) explains every field, and [Add a case]({{ '/guides/add-a-case/' | relative_url }}) shows the complete JSON-only path.

#### Turn the output into an argument

A useful homework paragraph answers four questions:

1. **What did I predict?**
2. **Which premise did I encode?**
3. **Which rule explains the result?**
4. **What could a reasonable reader dispute?**

In the shift case, you might agree that release from a promise matters while questioning the extra weight assigned to friendship. Cite your assigned reading for the philosopher's position. Cite Objective Morality for the behavior you observed, naming the case and the Git commit you ran. Include the saved inputs so someone else can repeat the comparison.

#### Share and reuse

Your classmate can put the saved file in their own `moral_data` folder and run this complete script beside the README:

```python
from morals import MoralContextManager, MoralEngineRunner

manager = MoralContextManager()
case = manager.load_context("my_library_shift")
runner = MoralEngineRunner()
results = runner.run_engines("library_shift", case)
runner.display_results("library_shift", case, results)
```

To put the case in the app itself, follow the pattern in [Add a case]({{ '/guides/add-a-case/' | relative_url }}) or [Add a framework]({{ '/guides/add-a-framework/' | relative_url }}).

## Troubleshooting

| Problem | What to check |
| --- | --- |
| `python3: command not found` | Install Python 3.11 or later. On Windows, try `py` instead of `python3`. |
| `ModuleNotFoundError: No module named 'morals'` | The script must sit beside the `morals` folder. Run the command from the project folder. |
| `No such file or directory` | Quote paths that contain spaces. Check that you are in the project folder with `ls` (macOS) or `dir` (Windows). |
| `IndentationError` or `TabError` | Python is sensitive to indentation. Use tabs consistently; do not mix tabs and spaces. |
| `FileNotFoundError` for a JSON file | Run from the project folder. The manager creates `moral_data` beside the script, so the path depends on where you run it. |
| A JSON case will not load | Every key is required except `individual_impact`; enum names are case-sensitive. |
| The verdicts look identical | For the Rossian exercise, check that you changed `duties_violated`, not only the English description. |

## What you should be able to explain

After the two worked cases, can you explain in your own words **which fact changed**, **which premise you chose to change because of it**, and **why the engine returned a different verdict**? If you can, you have done the exercise. If one of those three steps is fuzzy, reread that step above; it is the part a paper will ask you to defend.

This question is also the review standard for this page. Actual feedback from a new reader is collected separately and is never invented.

## Where to go next

- [Full project reference]({{ '/reference/' | relative_url }}) — every class, field, enum, engine rule, and JSON field.
- [Add a case]({{ '/guides/add-a-case/' | relative_url }}) — a minimal case, a fully specified case, and the JSON-only path.
- [Add a framework]({{ '/guides/add-a-framework/' | relative_url }}) — implement and register a new engine.
- [Integrate the engine]({{ '/guides/ai-guardrail/' | relative_url }}) — use the engine as an authorization guardrail with a replayable audit record.
- [Explore the cases]({{ '/cases/' | relative_url }}) — more curated comparisons.
- [Roadmap]({{ '/roadmap/' | relative_url }}) — what is done and what is next.
