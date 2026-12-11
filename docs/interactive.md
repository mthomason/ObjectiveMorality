---
layout: landing
title: "Answer twenty questions"
description: "Author a case interactively: choose traditions, answer plain-language questions generated from the premise contracts, revise your answers, and save a keyed case and evaluation report."
permalink: /guides/interactive/
---

# Answer twenty questions

You do not need to write Python or JSON to make a case. `morals new --interactive` asks plain-language
questions generated from the selected traditions' own premise contracts, evaluates the case after
every answer, and saves the same `objective-morality-case` document the rest of the command line
uses.

The flow is called **Twenty Questions** because that is about the size of a small starter case. It
is not a limit: a case can take fewer questions when a decisive answer settles a tradition, and more
when you select more traditions. The questions come from the contracts, not from a separate
handwritten questionnaire, so they cannot drift from the engines.

## Install

The engine and every existing noninteractive command remain free of runtime dependencies. The
enhanced prompts are an optional extra:

```sh
python3 -m pip install 'objective-morality[interactive]'
```

From a checkout, install the same extra in editable mode:

```sh
python3 -m pip install -e ".[interactive]"
```

The extra installs [Questionary](https://github.com/tmbo/questionary) and its terminal support
library. If the extra is missing, or if standard input is not a terminal, the command falls back to
a numbered menu automatically. `--plain` forces the fallback.

## Start a case

```sh
morals new --interactive
morals new --interactive -o my_case.json
```

The first command asks where to save at the end. The second resolves the case file before the
questions begin, so an interruption can save a draft instead of losing your answers.

The flow asks, in order:

1. **The action.** One or two plain sentences describing what is being considered.
2. **A case name.** Used as the label in the report and as the default file name.
3. **One or more traditions.** A starter set of Kantian, Utilitarian, Rossian, and Ethics of Care;
   a menu of all twenty-eight; or all of them.
4. **The premise questions.** Generated per type from the contracts.

To choose traditions on the command line instead of in a menu:

```sh
morals new --interactive --engine kantian --engine rossian
```

## What a question looks like

The enhanced interface shows the premise title, a short explanation, the traditions that still need
it, the admissible values, and the premise's canonical key. Named choices carry a short description:

```text
Question: Motive
----------------
The incentive on which the agent acts.

Kantian still needs this premise.
Premise: kantian.motive

? Which one applies?  (Use arrow keys)
   Duty
     Acting from respect for the moral law.
   Inclination
     Acting from sympathy, affection, or another feeling.
   Self-interest
     Acting from prudence or advantage.
   Not sure - choose the possible values
 » Skip for now - leave this premise unknown
   Mark as inapplicable - record a reason
   Explain this question
   ...
```

An unanswered question starts on **Skip**, never on an affirmative answer or a substantive value.
When you revise an answer, the current choice, constrained set, inapplicable reason, or mapping is
preselected instead. `Explain this question` prints the premise's fuller philosophical meaning and
its admissible values. The same help is available in the numbered fallback by choosing the explain
item.

## The runnable example

This complete example runs the real command with scripted answers. It uses `--plain` so the
transcript is reproducible without a terminal. The first answer establishes a perfect-duty failure
for the Kantian rule, so the remaining Kantian questions are not asked:

```python
{% include_relative assets/examples/interactive_session.py %}
```

Its real output:

{% include generated/interactive-session-output.md %}

## Typed controls

The control comes from the actual premise contract:

| Premise type | What the flow does |
| --- | --- |
| Boolean | Yes / No, with the premise statement shown above the choice. |
| Enum | A single selection, with a short explanation for each member. |
| Integer | A validated whole number; the contract's domain is enforced. |
| Text | A free-text answer. |
| List of enums | A multi-select with descriptions. An explicit empty list is a separate choice. |
| List of integers | Add, remove, and clear entries one at a time. An explicit empty list is a separate choice. |
| Mapping | A guided key/value editor: choose a key, choose or enter its value, add or remove entries. |

The flow also supports the existing constrained and inapplicable assessment forms where the
contract supports them: an integer range, a set of possible enum values, and an inapplicable premise
with a required reason.

**An empty collection is an answer; a skipped question is not.** If you select no list items, the
flow asks whether you mean "none apply" (record an empty list) or "skip" (leave the premise
unknown). The same distinction applies to mappings. An unanswered premise is never recorded as
false, zero, or an empty collection.

## Adaptive questioning

After every answer, the flow re-evaluates the selected engines through the normal runner:

- A tradition whose verdict is already established is not questioned further. A decisive partial
  judgment ends that engine's questions even when its other premises remain unknown.
- A premise shared by several still-undetermined engines is asked once.
- When one engine's entire contract has naturally finite boolean or enum domains, and the declared
  completion space is at most 4096 assignments, the existing finite minimax acquisition analysis
  proposes the next premise for that engine. This is an aid, not a claim that the question is
  globally optimal for a multi-engine profile.
- Otherwise the flow uses a transparent deterministic order: shared premises first, then booleans,
  then smaller enum domains, then wider or open-ended types, in contract order.
- Skipped questions rotate behind the others. When only skipped questions remain, the flow says so
  and offers evaluation, review, or a skipped question to revisit.

The flow shows how many premises you have answered and how many selected traditions have a verdict.
It does not pretend to know the total number of questions in advance; a decisive answer can end an
engine's questions early, and a revision can reopen them.

**Determined is not complete.** A tradition is determined when the rule's declared premises are
answered, or when a partial judgment establishes its verdict from a sufficient subset. That is not a
proof that no other fact could change the verdict, and it is not a claim of philosophical
optimality. The evaluation report keeps partial, undetermined, constrained, inapplicable, and
non-determinate outcomes separate.

## Review, revise, and finish

Every question offers **Back**, which returns to the previous question with its current answer
shown. When at least one answer is recorded, the finish menu offers **Review my answers** and
**Revise an answer**; when some questions were skipped, it also offers **Answer a skipped question**.
You can choose **Finish now** at any question.

An incomplete case is a legitimate result. If no selected tradition has a verdict, the report still
shows which premises are unresolved; if some do, the report separates the determined traditions from
the undetermined ones. Neither is treated as a neutral verdict.

## Save and resume

At the finish menu, **Save the case and report** writes:

- the canonical keyed case document, which `morals run`, `validate`, `compare`, `sweep`, and
  `batch` accept unchanged; and
- optionally, the evaluation report in text, Markdown, or JSON.

```sh
morals new --interactive -o my_case.json --report my_case.report.md
morals new --interactive -o my_case.json --report my_case.report.json --report-format json --detail verbose
```

The saved document records the engine selection in its declared profile as
`interactive:<engine-id>,...`; resuming the file restores that selection:

```sh
morals new --interactive --resume my_case.json
```

An existing file is protected. Without `--force`, the flow asks before overwriting, and you can
choose another path or continue without a draft. A newly chosen path is checked again at save time,
and a cancellation writes a draft only when the output path was already approved; a file that
appeared after the session started is not overwritten silently. The case document permits partial
premises, so the draft can be resumed. A packaged public case can be opened with `--resume`, but it
is read-only: the flow never writes back to the bundled file and asks for a new path when saving.
The flow never writes into the package's bundled case directories.

## Use the saved case with the other commands

The interactive flow introduces no second case format and no second evaluator:

```sh
morals validate my_case.json --engine kantian
morals run my_case.json --engine kantian --detail verbose
morals run my_case.json --use-case-profile
morals compare my_case.json my_case_revised.json --engine kantian
morals sweep my_case.json --premise kantian.maxim_fails_conception --values false,true
morals batch my_case.json
```

Without `--engine`, `run` and `validate` select the canonical profile: the declared
`interactive:...` profile is metadata, not an implicit selection. `--use-case-profile` explicitly
uses the recorded selection and cannot be combined with `--engine`.

The saved case retains canonical premise keys, enum identifiers, and values. The prompts and
explanations are English strings in this release and are structured for a future localization pass;
the philosophical labels and descriptions live in one reusable module. The saved case, by contrast,
always uses the canonical English identifiers.

## Limits

- The flow is a terminal interface. It works over SSH and in a numbered fallback, but it is not a
  graphical application.
- The questions are only as good as the declared premise definitions. They do not infer facts from
  the action text, and they do not call a model.
- The finite minimax aid applies only when every premise in one engine's contract has a boolean or
  enum type. Contracts with integers, text, lists, or mappings use the deterministic order.
- The multi-select list control records each selected value once, in the enum's declaration order.
  If a case needs a repeated entry or a specific order, edit the saved JSON; the document keeps
  order and repeats.
- A question is not a philosophical proof. The engine reports the implemented reading, its sources,
  and its limitations; the report remains the authoritative record.
- Twenty Questions is proprietary to none of the twenty-eight traditions. Selecting more traditions
  produces more questions and more disagreement, not a consensus.

Return to the [CLI guide]({{ '/guides/cli/' | relative_url }}) for the one-shot commands, the
[reference]({{ '/reference/' | relative_url }}) for every premise definition, or the
[roadmap]({{ '/roadmap/' | relative_url }}) for what comes next.
