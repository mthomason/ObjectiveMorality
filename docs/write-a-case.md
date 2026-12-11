---
layout: landing
title: "Write your first ethics case"
description: "Explore two worked cases, change one premise, and explain why the engine's verdict changed."
permalink: /write-a-case/
---

# Write your first ethics case

You promised to cover a friend's library shift. A classmate asks for help studying, and you leave to help without arranging cover. Your friend's shift is uncovered, and your classmate gets the help they asked for. Did you do something wrong?

Two duties pull in different directions. **Beneficence** is the duty to help others. **Fidelity** is the duty to keep promises. The interesting question is not whether one duty exists, but how they should be weighed. Start with a prediction, then look at what the engine says.

This guide uses the canonical keyed-premise case document. A case supplies only the premises it assessed. An absent premise is unknown, not zero, false, or neutral.

**Prefer not to edit JSON?** You can build a case by answering questions instead. Install the
optional extra and run `morals new --interactive`; the
[Twenty Questions guide]({{ '/guides/interactive/' | relative_url }}) walks through the flow. The
result is the same keyed document used below, so you can start interactively and then edit the
saved file.

## Explore two worked cases

Write down your prediction: in the original story, should the Rossian engine say the action is **prima facie overridden** or **not overridden**? Then reveal the engine's verdicts for the original story and for a version where your friend releases you from the promise.

<details>
<summary>Reveal the Rossian verdicts for both versions</summary>

| Case | Rossian verdict | Meaning |
| --- | --- | --- |
| Original promise | Prima Facie Overridden (BAD) | A listed violated duty outweighs the upheld duties |
| Friend releases you | Not Overridden (GOOD) | No listed violated duty outweighs the upheld duties |

Only the Rossian engine is determined in these two documents, because the documents supply only the duties and degrees that the Rossian contract reads. The other engines are **undetermined**, not steady and not neutral: their premises were not supplied. Undetermined is a valid status.

</details>

### What changed, and why

1. **Which fact changed.** In the original story, you left before your friend released you from the promise. In the second version, your friend released you first. That is the only fact that changed.

2. **How you turned it into a premise.** The Rossian engine does not read the English description. It reads the duty lists and their ordinal degrees. In the original case, the premises include:
   ```json
   "duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
   "duty_assessment.duties_violated": {"value": ["FIDELITY"]},
   "rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
   "rossian.violated_degrees": {"value": {"FIDELITY": "MODERATE"}}
   ```
   In the released case, the promise is discharged, so the violated list and its degree mapping become empty:
   ```json
   "duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
   "duty_assessment.duties_violated": {"value": []},
   "rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
   "rossian.violated_degrees": {"value": {}}
   ```
   Beneficence stays upheld in both. The violated-duty list is where the changed fact enters the model.

3. **Why the Rossian verdict changed.** The corrected Rossian rule does not assign cardinal weights or sum the two sides. It applies an ordinal partial order. Fidelity is a duty of perfect obligation. At an equal degree, a perfect obligation is weightier than beneficence. In the original case, the only violated duty is fidelity, and every violated tendency outranks every upheld tendency, so the verdict is **Prima Facie Overridden**. In the released case, nothing is violated, so the verdict is **Not Overridden**. The degrees are coarse modeling choices made by the software's author; you can question them in your paper.

That is the whole method. A fact changes, you state which premise it changes, and the engine shows which model's verdict follows.

## Choose your path

You can stop here and use the comparison in a paper, or take one of two next steps.

### Run these cases on your computer

This path runs the two cases above as JSON documents with the `morals` command.

#### What you need

- A computer with **Python 3.11 or later**. Check by opening a terminal and running `python3 --version` (macOS) or `py --version` (Windows). If neither works, install Python from [python.org](https://www.python.org/downloads/).
- A text editor. VS Code, TextEdit in plain-text mode, and Notepad all work.
- A terminal. On macOS, open **Terminal** from Spotlight. On Windows, open **PowerShell** from the Start menu.

#### Get the package

Install the published package:

```sh
python3 -m pip install objective-morality
```

The published 0.9.0 release contains the canonical keyed workflow in this guide. If you prefer to
work from a source checkout, clone the repository and install it editable:

```sh
git clone https://github.com/mthomason/ObjectiveMorality.git
cd ObjectiveMorality
python3 -m pip install -e ".[dev]"
```

#### Save the two cases

Save this as `library_shift.json`:

```json
{
  "format": "objective-morality-case",
  "version": "1",
  "label": "library_shift",
  "action": "I promised to cover a friend's library shift. I left to help a classmate study, without arranging cover.",
  "premises": {
    "duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
    "duty_assessment.duties_violated": {"value": ["FIDELITY"]},
    "rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
    "rossian.violated_degrees": {"value": {"FIDELITY": "MODERATE"}}
  }
}
```

Save this as `library_shift_released.json`:

```json
{
  "format": "objective-morality-case",
  "version": "1",
  "label": "library_shift_released",
  "action": "I promised to cover a friend's library shift. My friend released me from the promise, so I left to help a classmate study.",
  "premises": {
    "duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
    "duty_assessment.duties_violated": {"value": []},
    "rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
    "rossian.violated_degrees": {"value": {}}
  }
}
```

#### Run the two cases

```sh
python3 -m morals run library_shift.json --engine rossian --detail verbose
```

The report includes the Rossian line (it may wrap in your terminal):

```text
Rossian: Prima Facie Overridden - A listed violated duty outweighs the upheld duties ...
```

Then run the released version:

```sh
python3 -m morals run library_shift_released.json --engine rossian --detail verbose
```

The verdict line becomes:

```text
Rossian: Not Overridden - No listed violated duty outweighs the upheld duties ...
```

The demo is optional:

```sh
python3 -m morals demo
```

It loads the two keyed trolley documents and prints one evaluation report for each through 13 selected traditions. The repository bundles 15 complete cases; the demo is a focused trolley comparison, not an inventory. You do not need it to follow this guide.

#### Read the JSON report

Add `--format json` to either command:

```sh
python3 -m morals run library_shift.json --engine rossian --format json
```

The JSON document is an `evaluation-report`. It records the case label, action, every supplied premise and its assessment kind, the selected profile, the determined Rossian verdict with its core projection, and the engine version and source revision. The core projection is a lossy comparison convenience, not the Rossian verdict itself.

### Write a case of your own

Copy `library_shift.json` to `my_first_case.json` and open it in your editor. The document has five parts:

- **`format` and `version`** declare the keyed case document family.
- **`label`** names the case in the report.
- **`action`** states the story. The Rossian engine does not read it, but it is recorded and passed to the engines.
- **`premises`** maps each assessed premise key to exactly one entry: an exact value, a constraint, or an inapplicable reason. Absent keys are unknown.
- **The Rossian keys** are the two duty lists and the two degree mappings. A degree is `SLIGHT`, `MODERATE`, or `SERIOUS`; every listed duty needs one.

#### Change one premise

Make three edits to `my_first_case.json`:

1. Change the action text to record your friend's release.
2. Change `"duty_assessment.duties_violated": {"value": ["FIDELITY"]}` to `{"value": []}`, and change `"rossian.violated_degrees": {"value": {"FIDELITY": "MODERATE"}}` to `{"value": {}}`.
3. Change the label to `"my_released_shift"` so you keep both reports.

Validate and run your edited file:

```sh
python3 -m morals validate my_first_case.json --engine rossian
python3 -m morals run my_first_case.json --engine rossian
```

The checked-in reference versions are `library_shift.json` and `library_shift_released.json` above; compare your file with them if the verdict is not what you expect.

Try changing only the English action text in another copy. **For this Rossian exercise**, the verdict does not change, because the Rossian engine reads the duty lists and degrees, not the prose. That is not a general rule about every engine: the corrected Ethics of Care engine reads the relationship types and the particular impact recorded for each cared-for person, so changing those premises can change its verdict. The old 0.6 guide described care-related keywords in the description; the corrected engine does not read them. Keep the exercise focused on Rossian; the [full reference]({{ '/reference/' | relative_url }}#the-canonical-engine-profile) lists which premises each engine reads.

Two differently worded user questions can still be evaluated against the same saved case. If an agent rewrites the action text, it has changed part of the engine input, even when the Rossian verdict is unaffected. That is the lesson to carry into your paper: a moral argument has to say which premise it is changing and why.

#### Open the saved JSON

The case file contains the same premises you supplied, in a form another program can load. The bundled keyed documents under `morals/data/cases_v2/` have the same shape. The [full reference]({{ '/reference/' | relative_url }}#the-case-document) explains every field, and [Add a case]({{ '/guides/add-a-case/' | relative_url }}) shows the JSON-only path.

#### Turn the output into an argument

A useful homework paragraph answers four questions:

1. **What did I predict?**
2. **Which premise did I encode?**
3. **Which rule explains the result?**
4. **What could a reasonable reader dispute?**

In the shift case, you might agree that release from a promise matters while questioning whether fidelity should always outrank beneficence at an equal degree. Cite your assigned reading for the philosopher's position. Cite Objective Morality for the behavior you observed, naming the case and the Git commit you ran. Include the saved inputs so someone else can repeat the comparison.

#### Share and reuse

Your classmate can run your case file directly:

```sh
python3 -m morals run my_first_case.json --engine rossian
```

Or export it in JSON and run it elsewhere. The case document is portable; it carries no machine-specific paths. To add a case to the package, follow the pattern in [Add a case]({{ '/guides/add-a-case/' | relative_url }}) or [Add a framework]({{ '/guides/add-a-framework/' | relative_url }}).

### Let the engine ask you instead

If the premise keys and JSON are getting in the way, the interactive flow asks the same evaluations
as questions. It is the fastest way to get from a story to a runnable case:

```sh
python3 -m pip install 'objective-morality[interactive]'
morals new --interactive --engine rossian -o my_first_case.json
```

Answer what you know, skip the rest, and save. Open `my_first_case.json` afterward and you will see
the canonical keys and values your answers produced. The
[Twenty Questions guide]({{ '/guides/interactive/' | relative_url }}) covers the controls and the
adaptive behavior.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| `python3: command not found` | Install Python 3.11 or later. On Windows, try `py` instead of `python3`. |
| `ModuleNotFoundError: No module named 'morals'` | Install the package, or run from a checkout with the `morals` package on the import path. |
| `No such file or directory` | Quote paths that contain spaces. Check that you are in the folder containing the JSON file. |
| `The case document is not valid` | Read the listed field. Every entry needs exactly one of `value`, `constraint`, or `inapplicable`. |
| `Unknown premise key` | The key is not declared by the selected profile. Check it with `morals requirements --engine rossian`. |
| The verdict is `INSUFFICIENT_INFORMATION` | A listed duty has no degree in the matching degree mapping. Supply one. |
| The verdict is `JUDGMENT_REQUIRED` | The listed duties conflict and the partial order does not rank them. The engine does not invent a weight. |
| The engines are undetermined | The case does not supply every premise those engines read. That is a valid result, not an error. |
| The verdicts look identical | For the Rossian exercise, check that you changed both the violated duty list and its degree mapping. |

## What you should be able to explain

After the two worked cases, can you explain in your own words **which fact changed**, **which premise you chose to change because of it**, and **why the engine returned a different verdict**? If you can, you have done the exercise. If one of those three steps is fuzzy, reread that step above; it is the part a paper will ask you to defend.

This question is also the review standard for this page. Actual feedback from a new reader is collected separately and is never invented.

## Where to go next

- [Full project reference]({{ '/reference/' | relative_url }}) — every engine, premise, status, report field, and JSON family.
- [Add a case]({{ '/guides/add-a-case/' | relative_url }}) — a minimal case, a fully specified case, and the JSON-only path.
- [Add a framework]({{ '/guides/add-a-framework/' | relative_url }}) — implement and register a new engine.
- [Integrate the engine]({{ '/guides/ai-guardrail/' | relative_url }}) — use the engine as an authorization guardrail with a replayable audit record.
- [Explore the cases]({{ '/cases/' | relative_url }}) — more curated comparisons.
- [Roadmap]({{ '/roadmap/' | relative_url }}) — what is done and what is next.
