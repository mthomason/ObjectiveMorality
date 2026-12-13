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

Objective Morality is a Python ethics engine an application can call before its assistant answers or acts. The caller supplies a proposed action and the premises it assessed. Twenty-eight models of ethical reasoning evaluate that case, each returning its own verdict. A provider can keep the inputs and verdicts alongside the decision it made, so someone reviewing the answer can reproduce the comparison and challenge a specific assumption.

The canonical input is a keyed-premise case document: exact values, constraints, or inapplicability reasons, with an absent premise meaning unknown. The engine does not average the twenty-eight verdicts into one answer. The GOOD/BAD/NEUTRAL value shown for comparison is a lossy projection, not a consensus.

You can also author a case without touching JSON. The interactive **Twenty Questions** flow asks plain-language questions generated from the selected traditions' premise contracts, re-evaluates after every answer, and saves a normal keyed case document.

**[Answer twenty questions](https://om.everydayapps.com/guides/interactive/)** · **[Try the canonical profile](https://om.everydayapps.com/guides/getting-started/)** · **[Make an ethics case](https://om.everydayapps.com/write-a-case/)** · **[Integrate the engine](https://om.everydayapps.com/guides/ai-guardrail/)**

Also: [Cases](https://om.everydayapps.com/cases/) · [Full reference](https://om.everydayapps.com/reference/) · [Roadmap](https://om.everydayapps.com/roadmap/) · [Contributing](https://om.everydayapps.com/contributing/)

## Try it in your agent

**[Connect Claude Code, OpenAI Codex, or VS Code](https://om.everydayapps.com/dev/agents/)** to a
local, read-only Model Context Protocol server. It exposes four tools — catalog, evaluate, compare,
and one-question-at-a-time authoring — over stdio. It needs no account, API key, telemetry, or
listening port; your AI client may still send the inputs and results to its provider.

Once the server is installed and connected, ask:

> Use Objective Morality to compare pulling the lever with pushing the man off the bridge. Show
> Kant, utilitarianism and Rawls. Which judgments changed? Which assumptions did the case author
> supply?

The [agent guide](https://om.everydayapps.com/dev/agents/) (the development guide until the 0.10.0
documentation promotion) has the client selector, prerequisites, copyable setup, the tested result,
a one-premise what-if, the refund interview, and removal instructions. The server
(`objective-morality-mcp` 0.1.0) is prepared for release but is not yet
published. The guide separates post-publication installation (`pip install`/`uvx`) from the
local-wheelhouse route available now.

After publication, the server installs with:

```sh
python3 -m pip install objective-morality-mcp==0.1.0
# or launch it without a persistent install:
uvx objective-morality-mcp==0.1.0
```

## Contents

- [Would you pull the lever? Would you push the fat man?](#would-you-pull-the-lever-would-you-push-the-fat-man)
- [Try it in your agent](#try-it-in-your-agent)
- [Install](#install)
- [Answer twenty questions](#answer-twenty-questions)
- [Try it in two minutes](#try-it-in-two-minutes)
- [Make an ethics case](#make-an-ethics-case)
- [Integrate the engine](#integrate-the-engine)
- [Framework reference](#framework-reference)
- [Go deeper](#go-deeper)
- [Authorship](#authorship)
- [License](#license)

## Would you pull the lever? Would you push the fat man?

A runaway trolley is heading toward five people. Pulling a lever diverts it onto a track where one person dies. In a second scenario, the only way to stop the trolley is to push a fat man off a footbridge and into its path. He is large enough that his body will stop the trolley. Five people live and one dies in either case. Here is how the canonical traditions evaluate the bundled keyed [lever document](morals/data/cases_v2/trolley_multitradition.json) and [bridge document](morals/data/cases_v2/trolley_bridge_multitradition.json). The Rawlsian row is not a verdict: justice as fairness applies to the basic structure, not to one bystander's act.

<!-- BEGIN GENERATED: trolley -->
| Model | Pull the lever | Push the fat man |
| --- | --- | --- |
| Kantian | Permissible From Inclination | Impermissible Perfect Duty |
| Utilitarian | Optimal | Optimal |
| Aristotelian | Not Assessed | Not Assessed |
| Contractualist | Justifiable | Unjustifiable |
| Rossian | Prima Facie Overridden | Prima Facie Overridden |
| Ethics of Care | Uncaring | Uncaring |
| Rawlsian | Not applicable | Not applicable |
| Buddhist | Mixed | Unskillful |
| Confucian | Unrefined | Unformed |
| Mohist | Group Harm | Group Harm |
| Natural Law | Licit Side Effect | Disordered Object |
| Stoic | Appropriate Action | Wrong Action |
| Ubuntu | Relationally Idle | Violates Recognition |
<!-- END GENERATED: trolley -->

The utilitarian verdict holds because both scenarios assign the same positive net benefit. The Kantian verdict changes because the scenario author judged that diverting the trolley passes the universalization test and pushing the fat man fails it. A reader who disputes that judgment can change the premise and rerun the case. The project's name poses a question. **Where do different ethical traditions converge, and which assumptions account for their disagreements?**

## Install

Objective Morality 0.9.1 was published on 2026-12-11 as an immutable
[GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.9.1),
on [TestPyPI](https://test.pypi.org/project/objective-morality/0.9.1/), and on
[PyPI](https://pypi.org/project/objective-morality/0.9.1/). It is a maintenance release: it
corrects assessment diagnostics and fail-closed filesystem protection, and annotates partial-basis
judgments in concise summaries. No philosophical rule, premise definition, or canonical verdict
changed. The package requires Python 3.11 or later; the engine and the existing noninteractive
commands have no runtime dependencies. The interactive extra is optional, and the Homebrew formula
installs it by default. The 0.9.0, 0.8.1, 0.8.0, 0.7.0, and 0.6.0 artifacts remain available with
their historical workflows; 0.5.0 retains its historical Python 3.9 compatibility.

**0.10.0 release preparation (2026-12-13).** Objective Morality 0.10.0 and the separate
`objective-morality-mcp` 0.1.0 server are prepared for release but are **not yet published**. The
commands below install the current 0.9.1 package until the new release is published. After
publication, the exact 0.10.0 release will install with
`python3 -m pip install objective-morality==0.10.0`. The core engine remains dependency-free; the
MCP server is a separate install.

```sh
python3 -m pip install objective-morality

# The enhanced interactive experience (optional):
python3 -m pip install 'objective-morality[interactive]'
```

Homebrew users can install the same release from the public tap; the formula includes the
interactive extra:

```sh
brew install mthomason/tap/objective-morality
```

Both commands install the `morals` console script and the `morals` Python package, including the 35
public bundled keyed cases and the nonpublic regression reconstruction. `python3 -m morals` behaves
identically.

The canonical 28-engine profile, the keyed `objective-morality-case` document, the
`evaluation-report`, execution explanations, judgment status, partial judgments, the interactive
authoring flow, and the keyed comparison, sweep, batch, and audit adapters are the 0.9 surface
documented here and in the [reference](https://om.everydayapps.com/reference/). The published 0.9.1
package includes this surface and the review corrections; 0.9.0 keeps its earlier diagnostic and
summary behavior, 0.8.1 keeps its earlier noninteractive workflow, and 0.7.0 keeps its earlier
eight-engine default and report. Use the
[getting-started guide](https://om.everydayapps.com/guides/getting-started/). Contributors who want
to change the engine should clone the repository and install it editable; see
[Contributing](https://om.everydayapps.com/contributing/).

## Answer twenty questions

You do not need to write JSON to make a case. Install the interactive extra and start the guided flow:

```sh
python3 -m pip install 'objective-morality[interactive]'
morals new --interactive
```

The flow asks for the action, a case name, and one or more traditions. It then generates typed
questions from those engines' own premise contracts: yes/no tests, named choices with short
explanations, whole numbers, text, multi-select lists, and guided key/value mappings. After every
answer it re-evaluates the selected engines, so a tradition whose verdict is already established is
not questioned further.

Every question is optional. You can skip it and leave the premise unknown, record a range or a set
of possible values when you are uncertain, mark it inapplicable with a required reason, go back and
revise an earlier answer, or finish with an incomplete case. An unanswered premise is never
defaulted to false, zero, or an empty list; an intentionally empty list is recorded as an answer.

```sh
morals new --interactive -o my_case.json
morals new --interactive --resume my_case.json
morals new --interactive --engine kantian --engine rossian --report my_case.report.md
```

The saved file is the same `objective-morality-case` document the rest of the command line uses.
`morals run my_case.json --engine kantian` reproduces the report, and `validate`, `compare`, `sweep`,
and `batch` accept it. The enhanced prompts need Questionary; without it, or when standard input is
not a terminal, the command falls back to a numbered menu. `--plain` forces that fallback. The flow
runs entirely offline and never calls a model. The
[interactive guide](https://om.everydayapps.com/guides/interactive/) shows the complete walkthrough,
the typed question controls, the adaptive behavior, and its limits.

## Try it in two minutes

With a 0.9.1 or 0.10.0 installation, run the demo using Python 3.11 or later:

```sh
python3 -m morals demo
```

The demo compares the trolley switch and footbridge side by side for 13 selected traditions, one row per engine, preserving each tradition's own verdict and judgment status. The package ships 35 public keyed cases plus the nonpublic regression reconstruction; the deprecated legacy complete-case flag is gone, and archived complete-case JSON remains accepted as input. The full demo is optional; the shorter path below makes one case. From a clone, `python3 -m morals demo` also works without installing; [Contributing](https://om.everydayapps.com/contributing/) covers the editable setup.

The same `morals` command evaluates one case and exposes a machine-readable interface. Run `python3 -m morals --help` for the command list, or try:

```sh
python3 -m morals cases
python3 -m morals new --case trolley_multitradition -o my_case.json
python3 -m morals run --case trolley_multitradition --detail full
python3 -m morals compare my_case.json my_case.json
python3 -m morals sweep my_case.json --premise kantian.maxim_fails_conception --values false,true
python3 -m morals batch --bundled
python3 -m morals schema
```

`morals new` writes a valid, editable keyed case document: a blank template, the same bundled keyed case that `run --case NAME` evaluates, or, with `--interactive`, the answers from the guided flow. `morals run` evaluates every canonical engine unless `--engine` selects a subset. Text and Markdown have `--detail summary` (the default), `--detail standard`, and `--detail verbose`; `full` is accepted as an alias for `verbose`. JSON is the complete versioned `evaluation-report` document. `morals compare` reports verdict and judgment-status differences first, then the premise differences and full engine table at standard detail. `morals sweep` varies one exact scalar premise across a tested domain and separates stable determinate verdicts, unchanged non-determinate outcomes, verdict transitions, and judgment-status transitions. `morals batch` evaluates many cases and reports one line per case plus descriptive distributions without pooling unrelated cases. All three accept `--engine` and bundled `--case` names directly. An unfavorable verdict is a result, not an error: `run` exits 0 whether an engine says the action is permissible or impermissible. An engine with no verdict is not neutral, and a determined conflict or insufficient-information finding is not a determinate moral judgment. The [CLI guide](https://om.everydayapps.com/guides/cli/) covers authoring, comparison, sensitivity analysis, batch evaluation, the report formats, the input schema, and the exit codes.

The separate sufficiency report was added in 0.7.0 and remains part of the 0.9.1 and 0.10.0
surface. With a 0.9.1 or 0.10.0 installation:

```sh
python3 -m morals analyze partial.json --engine kantian --reason
python3 -m morals analyze partial.json --engine rawlsian --require-determined --format json
```

The Python API is `analyze_sufficiency`; the JSON document is the versioned `sufficiency` family.
It reports finite scans, relevance, established and hypothetical reasons, acquisition, symbolic
evidence, profile determination, and budget exhaustion without producing a consensus or aggregate
verdict. Every canonical symbolic request currently returns `UNSUPPORTED` because no engine has an
audited fragment; general symbolic analysis is not available. Unsupported, incomplete, unknown, and failed results are not verdicts. The
[analysis guide](https://om.everydayapps.com/guides/analyze/) and
[analysis semantics](https://om.everydayapps.com/research/analysis-semantics/) are part of the
stable documentation. Reviewers can use the
[0.7.0 acceptance and publication record](https://om.everydayapps.com/design/0.7-acceptance/) and
the [0.8.0 acceptance and publication record](https://om.everydayapps.com/design/0.8-acceptance/).
The 0.8.1, 0.9.0, and 0.9.1 releases are recorded in the
[changelog](https://github.com/mthomason/ObjectiveMorality/blob/main/CHANGELOG.md) and their
[GitHub Releases](https://github.com/mthomason/ObjectiveMorality/releases).
Development documentation remains available under `/dev/`.

## Make an ethics case

You promised to cover a friend's library shift. A classmate asks for help studying, and you leave to help without arranging cover. Your beneficence and your fidelity pull in different directions.

The canonical input is a keyed case document. Save this as `library_shift.json`:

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

Then run the Rossian engine:

```sh
python3 -m morals run library_shift.json --engine rossian --detail full
```

Fidelity is a duty of perfect obligation and, at an equal degree, outranks beneficence. The verdict is **Prima Facie Overridden**. The same story with the promise discharged sets `duty_assessment.duties_violated` to `[]` and `rossian.violated_degrees` to `{}`; no listed duty is violated, and the verdict becomes **Not Overridden**. The changed fact enters a premise, not the prose. The full [beginner guide](https://om.everydayapps.com/write-a-case/) walks through the exercise and the saved document.

### Keyed case document

The generated block below is maintained by `scripts.generate_docs`. It builds a keyed case document, evaluates it through the selected profile, and renders the authoritative evaluation report. The package also retains the 0.6 complete-case API (`MoralContext`, `MoralEngineRunner.run_engines`) for compatibility and historical records. A complete case supplies a default for every classic premise, so it cannot express an unknown premise; corrected engines that need a premise outside the classic set are undetermined on it. Use the keyed document above for the canonical path.

<!-- BEGIN GENERATED: first-case-code -->
```python
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run the keyed library-shift case and print its evaluation report.

The document supplies only the Rossian premises the case assessed. A premise
that is absent is unknown: the report keeps that fact visible instead of
substituting a default.
"""

from morals import (
	MoralEngineRunner,
	build_evaluation_report,
	parse_case_document,
	render_text,
)

DOCUMENT = {
	"format": "objective-morality-case",
	"version": "1",
	"label": "library_shift",
	"action": (
		"I promised to cover a friend's library shift. "
		"I left to help a classmate study, without arranging cover."
	),
	"premises": {
		"duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
		"duty_assessment.duties_violated": {"value": ["FIDELITY"]},
		"rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
		"rossian.violated_degrees": {"value": {"FIDELITY": "MODERATE"}},
	},
}


def main() -> None:
	"""Evaluate the case with the Rossian engine and render the report."""
	runner = MoralEngineRunner(select=["rossian"])
	loaded = parse_case_document(DOCUMENT, runner.profile)
	result = runner.run_case(loaded.action, loaded.case)
	report = build_evaluation_report(result)
	print(render_text(report, "summary"))


if __name__ == "__main__":
	main()
```
<!-- END GENERATED: first-case-code -->

Evaluation report output, as recorded by the generator:

<!-- BEGIN GENERATED: first-case-output -->
```text
Evaluation report: library_shift

Action: I promised to cover a friend's library shift. I left to help a classmate
        study, without arranging cover.
Profile: 1 selected engine
Supplied premises: 4

Outcome: 1 determinate.

Verdicts:
  Rossian: Prima Facie Overridden

Comparison projection (lossy): GOOD 0, BAD 1, NEUTRAL 0
Caveat: GOOD/BAD/NEUTRAL is a lossy comparison projection, not agreement or a
        replacement verdict.

Engine: 0.10.0 | Detail: --detail standard | JSON: --format json
```
<!-- END GENERATED: first-case-output -->

The full [beginner guide](https://om.everydayapps.com/write-a-case/) opens with two worked cases, then walks through the keyed case document, the saved JSON, and common errors. To add a case of your own, see [Add a case](https://om.everydayapps.com/guides/add-a-case/).

**What reproducibility means here.** Two differently worded user questions can be evaluated against the same saved case. If the agent rewrites the action text, it has changed part of the engine input even when a particular engine does not read the prose. The promise is narrower: the same case document, engine configuration, and engine revision produce the same verdicts.

## Integrate the engine

An application is about to send a confidential customer report. Before it sends, it verifies the recipient against an authoritative access list:

- **Verified, authorized recipient** → eligible for delivery.
- **Known unauthorized recipient** → blocked.
- **Unknown recipient** → human review.

The engine judges the structured premises. Each tradition returns its own verdict, and the verdict changes only when the premises that tradition reads change. For the authorized case, the contractualist and Nietzschean engines return their own judgments; when the input records a breach of trust for the misaddressed report, those judgments can change because the trust premises changed. The exact labels depend on the premises the application supplies. The engine does not know who is on the access list; the application supplies that fact. The example uses a small local access list and an in-memory outbox: the application looks up the recipient, chooses the premises it can establish, runs the engine, applies the provider's policy, and appends the report only when the decision allows delivery.

A saved audit record keeps the premises, the authorization evidence, every verdict, the engine version and exact source revision, the policy version, the request ID, the caller-supplied timestamp, and the decision with its reason. A historical complete-case record is compared with a current re-evaluation under its recorded profile; it is not claimed to reproduce the retired rules, and a corrected engine that reads new premises will be undetermined. A 0.8 keyed record is re-evaluated and reports the recorded and re-evaluated statuses and verdicts separately. Replay compares the verdicts, the policy decision, the recorded profile, the contract identities, the package version, the engine source revision, and the policy version. It is strict by default; `--allow-semantic-match` accepts matching results with metadata drift and prints a warning. It is a reproducibility check, not proof that the record was never edited: a changed premise can yield the same verdict.

The complete walkthrough is [Integrate the engine](https://om.everydayapps.com/guides/ai-guardrail/). Install the package (`python3 -m pip install objective-morality`) and run the example:

```sh
cp docs/assets/examples/guardrail.py ./guardrail.py   # from a clone
python3 guardrail.py
morals replay report_audit.json
```

The copy step requires a clone; you can also download the example from the repository. With the package installed, the script imports `morals` from any folder. `morals replay` is the installed equivalent of `python3 -m scripts.replay_audit`. The script writes `report_audit.json` in the current folder; the bundled cases load from the package, so no `moral_data` folder is needed.

## Framework reference

These are explicit, implemented readings of philosophical traditions. Each returns its own verdict; the GOOD/BAD/NEUTRAL comparison is a lossy projection. The [full reference](https://om.everydayapps.com/reference/) explains every rule, premise, verdict, limitation, and JSON field.

| Framework | Question the implementation explores | Verdict vocabulary |
| --- | --- | --- |
| Kantian | Does the maxim survive universalization, and is humanity treated as an end? | Impermissible perfect duty, Impermissible imperfect duty, Obligatory from duty, Obligatory without moral worth, Permissible from duty, Permissible from inclination |
| Utilitarian | Is the act at least as good as every feasible alternative? | Optimal, Tied optimal, Trivially optimal, Suboptimal, Undetermined |
| Aristotelian | What do this action and the agent's disposition express about character? | Virtuous, Continent, Incontinent, Vicious, Not assessed |
| Contractualist | Could a person with standing reasonably reject the principle permitting the act? | Justifiable, Unjustifiable, Undetermined, Not applicable |
| Rossian | Can the upheld and violated prima facie duties be ranked? | Not overridden, Prima facie overridden, Judgment required, Insufficient information |
| Nietzschean | What type of valuation does the action express? | Noble valuation, Slave valuation, Mixed valuation, Undiagnosed |
| Ethics of Care | Is the action responsive to each particular cared-for person? | Caring, Uncaring, Neutral, Insufficient information |
| Rawlsian | Does the basic structure satisfy justice as fairness? | Just basic structure, Violates equal basic liberties, Violates fair value of political liberties, Violates fair equality of opportunity, Violates difference principle |
| Buddhist | Are the intention and its roots skillful? | Skillful, Mixed, Unskillful, Undetermined |
| Confucian | Is the action humane, ritually fitting, right, filial, and properly ordered in care? | Exemplary, Ritualistic, Unrefined, Petty, Unfilial, Public duty violated, Ungraded care, Unformed |
| Mohist | Does inclusive care promote benefit for all? | Right, Partial care, Unestablished, No benefit, Harmful, Group harm, Exclusionary, Aggressive war |
| Natural Law | Is the act ordered in its object, end, means, and circumstances? | Ordinate, Indifferent, Licit side effect, Disordered object, Disordered intention, Disordered means, Disordered circumstances |
| Stoic | Does the agent use the indifferent rightly? | Right action, Appropriate action, Wrong action, Outside control |
| Ubuntu | Does the action promote shared identity grounded on good-will? | Harmonious, Goodwill without identity, Identity without goodwill, Costly harmony, Harms flourishing, Discordant, Violates recognition, Relationally idle |
| Divine Command (Adams) | Is there an actual, authoritative, love-consistent divine demand? | Obligatory, Wrong, Permitted, Supererogatory, Not binding, Conflict, Undetermined |
| Existentialist (Beauvoir/Sartre) | Does the mode of existence affirm or deny freedom? | Freedom affirmed, Freedom denied, Ambiguous, Undetermined |
| Islamic (Ashʿarī) | What is the assessed revealed ruling? | Obligatory, Recommended, Permitted, Disapproved, Forbidden, Interpretive conflict, Undetermined |
| Jewish (Maimonidean) | How does the act serve the well-being of body and soul? | Body and soul, Body only, Soul only, Body against soul, Soul against body, Neither, Harmful, Conventional detail, Violates prohibition, Conflict, Undetermined |
| Bhagavad Gītā | Is svadharma performed as detached action? | Dharma fulfilled, Dharma fulfilled for world, Dharma neglected, Attached action, Dharma conflict, Undetermined |
| Jain | Is harm intended, careless, or carefully minimized? | Careful nonharm, Careless action, Graded harm, Careless harm, Violent intention, Vow violation, Perspective undetermined |
| Daoist | Is the mode of engagement non-forcing and responsive? | Effortless responsiveness, Contrived action, Coercive action, Perspective undetermined |
| Pragmatist (Dewey) | Is the inquiry fallible, tested, and open to revision? | Warranted experiment, Unreflective habit, Dogmatic fixation, Inquiry foreclosed, Plural demands unresolved, Inquiry incomplete, No problem |
| Capabilities (Nussbaum) | Does the intervention meet the central-capability threshold? | Meets threshold, Falls short, Partially meets, Incomparable, Not applicable, Undetermined |
| Rights (Hohfeldian) | Is the asserted incident respected, justifiedly infringed, or violated? | Rights respected, Rights infringed justified, Rights violated, Rights conflict, Rights prioritized, Not applicable, Undetermined |
| Discourse Ethics (Habermas) | Could all affected accept the norm under valid discourse conditions? | Discursively justified, Discursively unjustified, Discourse conditions unmet, Justification underdetermined, Application uncertain, No normative claim |
| Sentimentalism (Humean) | What would a corrected spectator approve in the trait expressed? | Approved, Approved as artificial, Disapproved, Mixed, Undetermined |
| Environmental (Leopold) | Does the action preserve the biotic community's integrity, stability, and beauty? | Preserves integrity, Partially preserves, Harms integrity, Mixed, Not applicable, Undetermined |
| Epicurean | Does the choice tend to the agent's tranquil, physically easeful life? | Choiceworthy, Unchoiceworthy, Unjust but secure, Neutral, Undetermined |

Comparing these judgments lets students ask where independent traditions converge and where their reasons diverge. In agent evaluation or training, a differently worded user question can be evaluated against the same saved case; if the agent rewrites the case description, it has changed part of the input. A determined verdict is the implemented rule's result, not proof that the tradition has been exhaustively captured.

## Go deeper

- [Full project reference](https://om.everydayapps.com/reference/) — every file, class, field, enum, engine rule, JSON field, script, and limitation.
- [Start with the canonical profile](https://om.everydayapps.com/guides/getting-started/) — keyed case documents, all 28 engines, determined and undetermined statuses, reports, and audit replay.
- [Add a case](https://om.everydayapps.com/guides/add-a-case/) — a minimal example, a fully specified example, and the JSON-only path.
- [Add a framework](https://om.everydayapps.com/guides/add-a-framework/) — implement a new engine and register it.
- [Explore the cases](https://om.everydayapps.com/cases/) — curated comparisons with premises you can inspect.
- [Roadmap](https://om.everydayapps.com/roadmap/) — what is done, what is next, and what the project will not do.
- [PyPI package](https://pypi.org/project/objective-morality/) — install the published package and inspect its metadata.
- [Changelog](https://github.com/mthomason/ObjectiveMorality/blob/main/CHANGELOG.md) — the 0.10.0 release preparation and earlier release records.
- [Contributing](https://om.everydayapps.com/contributing/) — setup, standards, and how to add a case or engine.

## Authorship

The engine and the original documentation were written by hand, with love, by [Michael Thomason](https://github.com/mthomason). Recent updates are developed with AI coding agents under his review. The moral judgments, the case selection, and the decision to publish remain human decisions.

## License

Current and future versions are licensed under the [MIT License](LICENSE). Earlier revisions, through commit `26b824a`, were dedicated to the public domain under the Unlicense and remain available under those terms; that dedication is not revoked. The historical Unlicense text is preserved in Git at [commit 26b824a](https://github.com/mthomason/ObjectiveMorality/blob/26b824a42cd8cf14f9b54a8595b701c71b0263f0/LICENSE). The MIT notice names Michael Thomason as the copyright holder. The [license page](https://om.everydayapps.com/license/) explains the history in plain language.

Issues and pull requests are welcome.
