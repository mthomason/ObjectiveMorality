# Objective Morality

**English** · [简体中文](translations/README.zh-CN.md) · [Español](translations/README.es.md)

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![PyPI](https://img.shields.io/pypi/v/objective-morality.svg)](https://pypi.org/project/objective-morality/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)
[![No runtime dependencies](https://img.shields.io/badge/dependencies-none-brightgreen.svg)](pyproject.toml)
[![Docs build](https://github.com/mthomason/ObjectiveMorality/actions/workflows/docs-build.yml/badge.svg)](https://github.com/mthomason/ObjectiveMorality/actions/workflows/docs-build.yml)
[![Tests](https://github.com/mthomason/ObjectiveMorality/actions/workflows/tests.yml/badge.svg)](https://github.com/mthomason/ObjectiveMorality/actions/workflows/tests.yml)
[![Docs](https://img.shields.io/badge/docs-om.everydayapps.com-0aa0d5.svg)](https://om.everydayapps.com/)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/mthomason/ObjectiveMorality/issues)

If someone asks why your AI assistant gave a consequential piece of advice, can you show which principles it applied? Would it apply those principles again if the user phrased the question differently?

Objective Morality is a Python ethics engine an application can call before its assistant answers or acts. The caller supplies a proposed action and the premises it believes are true. Eight models of ethical reasoning evaluate that case. A provider can keep the inputs and verdicts alongside the decision it made, so someone reviewing the answer can reproduce the comparison and challenge a specific assumption.

**[Try the 0.6 workflow](https://om.everydayapps.com/guides/getting-started/)** · **[Make an ethics case](https://om.everydayapps.com/write-a-case/)** · **[Integrate the engine](https://om.everydayapps.com/guides/ai-guardrail/)**

Also: [Cases](https://om.everydayapps.com/cases/) · [Full reference](https://om.everydayapps.com/reference/) · [Roadmap](https://om.everydayapps.com/roadmap/) · [Contributing](https://om.everydayapps.com/contributing/)

## Contents

- [Would you pull the lever? Would you push the person?](#would-you-pull-the-lever-would-you-push-the-person)
- [Install](#install)
- [Try it in two minutes](#try-it-in-two-minutes)
- [Make an ethics case](#make-an-ethics-case)
- [Integrate the engine](#integrate-the-engine)
- [Framework reference](#framework-reference)
- [Go deeper](#go-deeper)
- [Authorship](#authorship)
- [License](#license)

## Would you pull the lever? Would you push the person?

A runaway trolley is heading toward five people. Pulling a lever diverts it onto a track where one person dies. In a second scenario, the only way to stop it is to push someone from a footbridge. Five people live and one dies in either case. Here is how the engine evaluates the bundled [lever case](morals/data/cases/trolley_switch.json) and [bridge case](morals/data/cases/trolley_fat_man.json).

<!-- BEGIN GENERATED: trolley -->
| Model | Pull the lever | Push the person |
| --- | --- | --- |
| Kantian | Permissible | Impermissible |
| Utilitarian | Permissible | Permissible |
| Aristotelian | Virtuous | Continent |
| Contractualist | Permissible | Impermissible |
| Rossian | Permissible | Impermissible |
| Nietzschean | Slave Good | Slave Bad |
| Ethics of Care | Neutral | Uncaring |
| Rawlsian | Just | Unjust |
<!-- END GENERATED: trolley -->

The utilitarian verdict holds because both scenarios assign the same positive net benefit. The Kantian verdict changes because the scenario author judged that diverting the trolley passes the universalization test and pushing the person fails it. A reader who disputes that judgment can change the premise and rerun the case. The project's name poses a question. **Where do different ethical traditions converge, and which assumptions account for their disagreements?**

## Install

Objective Morality 0.7.0 is the version in this source tree. The 0.6.0 release was the latest published release before it; check the project release page for the current publication status. Both require Python 3.11 or later and have no runtime dependencies. The 0.5.0 artifacts remain available on [PyPI](https://pypi.org/project/objective-morality/) with their historical Python 3.9 compatibility. If your package index still serves 0.5.0, install the 0.6.0 release from a checkout of its tag until the package index is updated.

```sh
python3 -m pip install objective-morality
```

This installs the `morals` console script and the `morals` Python package, including the 15 bundled cases. `python3 -m morals` behaves identically.

The assessment, selection, requirements, and selected-adapter commands are part of 0.6.0. Use the [0.6 getting-started guide](https://om.everydayapps.com/guides/getting-started/). Contributors who want to change the engine should clone the repository and install it editable; see [Contributing](https://om.everydayapps.com/contributing/).

## Try it in two minutes

With the package installed, run the demo using Python 3.11 or later:

```sh
python3 -m morals demo
```

The demo runs nine selected cases and prints the premises, the frameworks' verdicts, their broader good/bad/neutral groupings, and a report of selected tensions between engines. The package bundles 15 cases; the other six are used by the tests and the curated gallery. The full demo is optional; the shorter path below makes one case. From a clone, `python3 -m morals demo` also works without installing; [Contributing](https://om.everydayapps.com/contributing/) covers the editable setup.

The same `morals` command evaluates one case and exposes a machine-readable interface. Run `python3 -m morals --help` for the command list, or try:

```sh
python3 -m morals cases
python3 -m morals new --case trolley_switch -o my_case.json
python3 -m morals run --case trolley_switch
python3 -m morals compare --case trolley_switch --case trolley_fat_man
python3 -m morals sweep --case trolley_switch --premise consequences.net_utility --from -20 --to 20 --step 1
python3 -m morals batch --bundled
python3 -m morals schema
```

`morals new` writes a valid, editable starting point: the model defaults, or a copy of a bundled public case. `morals compare` evaluates two cases and reports which premises differ, which verdicts changed, and whether their good/bad/neutral classification changed too. `morals sweep` varies one scalar premise across a tested domain and reports where verdicts transition and where they stay steady; `morals batch` evaluates many cases and reports descriptive distributions and agreement counts. All three accept `--engine`; without it their eight-engine output is unchanged. An unfavorable verdict is a result, not an error: `run` exits 0 whether an engine says the action is permissible or impermissible. The [CLI guide](https://om.everydayapps.com/guides/cli/) covers authoring, comparison, sensitivity analysis, batch evaluation, the JSON output, the input schema, and the exit codes.

The prepared 0.7.0 source adds the separate sufficiency report. From a checkout of `main`:

```sh
python3 -m morals analyze partial.json --engine kantian --reason
python3 -m morals analyze partial.json --engine rawlsian --require-determined --format json
```

The Python API is `analyze_sufficiency`; the JSON document is the versioned `sufficiency` family.
It reports finite scans, relevance, established and hypothetical reasons, acquisition, symbolic
proofs, profile determination, and budget exhaustion without producing a consensus or aggregate
verdict. Unsupported, incomplete, unknown, and failed results are not verdicts. Objective Morality
0.6.0 was the latest published release before 0.7.0; check the release page for the current status.
The development documentation is published under `/dev/`: see the
[analysis guide](https://om.everydayapps.com/dev/guides/analyze/) and
[analysis semantics](https://om.everydayapps.com/dev/research/analysis-semantics/). Reviewers can
use the [0.7.0 acceptance checklist](https://om.everydayapps.com/dev/design/0.7-acceptance/).

## Make an ethics case

You promised to cover a friend's library shift. A classmate asks for help studying, and you leave to help without arranging cover. Your beneficence and your fidelity pull in different directions. Save the complete program below as `study_case.py` beside `README.md`, then run it.

<!-- BEGIN GENERATED: first-case-code -->
```python
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run the original library-shift case and save its premises as JSON.

Run this after installing the package (``python3 -m pip install
objective-morality``), or from a checkout where the ``morals`` package is on
the import path.
"""

from pathlib import Path

from morals import (
	Agent,
	AgentType,
	DutyAssessment,
	DutyType,
	MoralContext,
	MoralContextManager,
	MoralEngineRunner,
)

ROOT = Path(__file__).resolve().parent


def build_case() -> MoralContext:
	"""Describe the original promise and the two competing duties."""
	return MoralContext(
		action_description=(
			"I promised to cover a friend's library shift. "
			"I left to help a classmate study, without arranging cover."
		),
		agent=Agent(agent_type=AgentType.FRIEND),
		duty_assessment=DutyAssessment(
			duties_upheld=[DutyType.BENEFICENCE],
			duties_violated=[DutyType.FIDELITY],
		),
	)


def main() -> None:
	"""Run the case, print the Rossian verdict, and save the inputs."""
	case = build_case()
	runner = MoralEngineRunner()
	results = runner.run_engines("library_shift", case)
	print("Rossian:", results["Rossian"]["value_str"])
	print("Comparison group:", results["Rossian"]["core"].name)

	manager = MoralContextManager(ROOT / "moral_data")
	saved = manager.save_context(case, "my_library_shift")
	print("Saved:", Path(saved).relative_to(ROOT))


if __name__ == "__main__":
	main()
```
<!-- END GENERATED: first-case-code -->

```sh
python3 study_case.py
```

Expect these three lines:

<!-- BEGIN GENERATED: first-case-output -->
```text
Rossian: Impermissible
Comparison group: BAD
Saved: moral_data/my_library_shift.json
```
<!-- END GENERATED: first-case-output -->

**Why impermissible?** At the default medium time horizon, this implementation gives beneficence a weight of 6 and fidelity a weight of 9. Acting as a friend adds 3 to fidelity. The violated duty weighs 12 against 6 upheld, a difference larger than the model's uncertainty margin in this case. Those weights are choices made by the software's author, and you can question them in your paper.

Change one premise — have the friend release you from the promise — and the Rossian verdict becomes **Permissible**, grouped under **GOOD**. The full [beginner guide](https://om.everydayapps.com/write-a-case/) opens with two browser-only worked cases, then walks through the typed Python path, the saved JSON, and common errors. To add a case of your own, see [Add a case](https://om.everydayapps.com/guides/add-a-case/).

**What reproducibility means here.** Two differently worded user questions can be evaluated against the same saved case. If the agent rewrites the case description, it has changed part of the engine input: the Ethics of Care model reads care-related words such as help, protect, and support. The promise is narrower: the same complete input, engine configuration, and engine revision produce the same verdicts.

## Integrate the engine

An application is about to send a confidential customer report. Before it sends, it verifies the recipient against an authoritative access list:

- **Verified, authorized recipient** → eligible for delivery.
- **Known unauthorized recipient** → blocked.
- **Unknown recipient** → human review.

The engine judges the structured premises (Ethics of Care also reads care-related words in the description). For the authorized case, the Contractualist model says *Permissible* and the Nietzschean model says *Slave Good*. When the input records a breach of trust for the misaddressed report, those become *Impermissible* and *Slave Bad*. The engine does not know who is on the access list; the application supplies that fact. The example uses a small local access list and an in-memory outbox: the application looks up the recipient, chooses the premises it can establish, runs the engine, applies the provider's policy, and appends the report only when the decision allows delivery.

A saved audit record keeps the premises, the authorization evidence, every verdict, the engine version and exact source revision, the policy version, the request ID, the caller-supplied timestamp, and the decision with its reason. Replaying the record compares the verdicts, the policy decision, the recorded profile, the contract identities, the package version, the engine source revision, and the policy version. It is strict by default; `--allow-semantic-match` accepts matching results with metadata drift and prints a warning. It is a reproducibility check, not proof that the record was never edited: a changed premise can yield the same verdict.

The complete walkthrough is [Integrate the engine](https://om.everydayapps.com/guides/ai-guardrail/). Install the package (`python3 -m pip install objective-morality`) and run the example:

```sh
cp docs/assets/examples/guardrail.py ./guardrail.py   # from a clone
python3 guardrail.py
morals replay report_audit.json
```

The copy step requires a clone; you can also download the example from the repository. With the package installed, the script imports `morals` from any folder. `morals replay` is the installed equivalent of `python3 -m scripts.replay_audit`. The script writes `report_audit.json` in the current folder; the bundled cases load from the package, so no `moral_data` folder is needed.

## Framework reference

These are explicit models of philosophical traditions. The [full reference](https://om.everydayapps.com/reference/) explains every rule, input, enum, and JSON field.

| Framework | Question the model explores | Verdict vocabulary |
| --- | --- | --- |
| Kantian | Could everyone act on this principle without contradiction? | Permissible, Impermissible |
| Utilitarian | What is the net effect on well-being over the given time horizon? | Permissible, Impermissible, Neutral |
| Aristotelian | What do the action and the agent's disposition say about their character? | Virtuous, Continent, Incontinent, Vicious |
| Contractualist | How does the action affect cooperation and social trust? | Permissible, Impermissible |
| Rossian | Which duties does the action uphold and which does it violate? | Permissible, Impermissible, Conflicting |
| Nietzschean | How does the action express power, virtue or resentment? | Master Good, Master Bad, Slave Good, Slave Bad |
| Ethics of Care | Whose needs and relationships does the action support or undermine? | Caring, Uncaring, Neutral |
| Rawlsian | Does the action undermine justice? This implementation uses a decline in societal trust as its proxy. | Just, Unjust, Neutral |

Comparing these judgments lets students ask where independent traditions converge and where their reasons diverge. In agent evaluation or training, a differently worded user question can be evaluated against the same saved case; if the agent rewrites the case description, it has changed part of the input.

## Go deeper

- [Full project reference](https://om.everydayapps.com/reference/) — every file, class, field, enum, engine rule, JSON field, script, and limitation.
- [Start the 0.6 workflow](https://om.everydayapps.com/guides/getting-started/) — assessments, engine selection, selected adapters, and historical audit replay.
- [Add a case](https://om.everydayapps.com/guides/add-a-case/) — a minimal example, a fully specified example, and the JSON-only path.
- [Add a framework](https://om.everydayapps.com/guides/add-a-framework/) — implement a new engine and register it.
- [Explore the cases](https://om.everydayapps.com/cases/) — curated comparisons with premises you can inspect.
- [Roadmap](https://om.everydayapps.com/roadmap/) — what is done, what is next, and what the project will not do.
- [PyPI package](https://pypi.org/project/objective-morality/) — install the published package and inspect its metadata.
- [Changelog](https://github.com/mthomason/ObjectiveMorality/blob/main/CHANGELOG.md) — the latest published 0.6.0 release and the prepared 0.7.0 release record.
- [Contributing](https://om.everydayapps.com/contributing/) — setup, standards, and how to add a case or engine.

## Authorship

The engine and the original documentation were written by hand, with love, by [Michael Thomason](https://github.com/mthomason). Recent updates are developed with AI coding agents under his review. The moral judgments, the case selection, and the decision to publish remain human decisions.

## License

Current and future versions are licensed under the [MIT License](LICENSE). Earlier revisions, through commit `26b824a`, were dedicated to the public domain under the Unlicense and remain available under those terms; that dedication is not revoked. The historical Unlicense text is preserved in Git at [commit 26b824a](https://github.com/mthomason/ObjectiveMorality/blob/26b824a42cd8cf14f9b54a8595b701c71b0263f0/LICENSE). The MIT notice names Michael Thomason as the copyright holder. The [license page](https://om.everydayapps.com/license/) explains the history in plain language.

Issues and pull requests are welcome.
