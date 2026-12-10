---
layout: landing
title: "Contributing"
description: "Set up the project, run the checks, and contribute a case, an engine, or a documentation fix."
permalink: /contributing/
---

# Contributing

The original engine and documentation were **written by hand, with love, by Michael Thomason**. Current maintenance is done with AI coding agents under human review. Contributions from students, philosophers, engineers, and reviewers are welcome.

You do not need to be a Python expert to contribute. A well-argued case, a corrected premise, a clearer explanation, or a philosophical objection is as useful as a code change.

## Setup

Python 3.11 or later is required. The engine has no runtime dependencies; the development tools live in the `dev` extra.

If you only want to use the package, install it from [PyPI](https://pypi.org/project/objective-morality/):

```sh
python3 -m pip install objective-morality
```

The steps below are for contributors working in the repository.

```sh
git clone https://github.com/mthomason/ObjectiveMorality.git
cd ObjectiveMorality
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
python3 -m pip install -e ".[dev]"
python3 -m pytest
python3 -m scripts.generate_docs --check
```

Run the demo and the CLI help to confirm the install:

```sh
morals demo
morals --help
```

## What to work on

- **A case.** Add a keyed `objective-morality-case` document, a legacy `MoralContext`, or a comparison. See [Add a case]({{ '/guides/add-a-case/' | relative_url }}).
- **An engine.** Add a tradition with a verdict type, a rule, tests, and docs. See [Add a framework]({{ '/guides/add-a-framework/' | relative_url }}).
- **Documentation.** Fix an explanation, add an example, or improve a worked case. Every runnable example must be checked in under `docs/assets/examples/` and covered by a test.
- **A translation.** Keep the Chinese and Spanish mirrors aligned with English, keep README translations in `translations/`, and refresh the generated labels and README blocks with `python3 -m scripts.generate_docs`.
- **A test.** Add a regression case, a round-trip test, or a consistency check.
- **A philosophical review.** Challenge a weight, a premise, or a proxy. Open an issue with the case and the reading it relies on.

## Standards

Read [AGENTS.md](https://github.com/mthomason/ObjectiveMorality/blob/main/AGENTS.md). The non-negotiables are:

- **Tabs in Python.** The editor config and `ruff format` enforce it.
- **Type everything.** New functions, methods, and data structures are annotated.
- **Preserve the public API.** Engine keys, verdict labels, JSON field names, enum names, CLI sections, and URLs are compatibility promises.
- **Do not change a verdict silently.** Add a test, document the reason, and update the generated data.
- **Every documented example runs.** Run `python3 -m scripts.generate_docs` after changing a case, engine, or example.
- **Lint locally, not in CI.** Run `python3 -m scripts.check` before opening a pull request. CI runs tests and the generated-doc check.

## Pull requests

1. Branch from `main` with a descriptive name, such as `docs/explain-rossian-weights` or `feat/buddhist-engine`.
2. Keep the change focused. Split unrelated work.
3. Run `python3 -m scripts.check`.
4. Commit the generated files with the source change.
5. Open a pull request with the problem, the change, and the tests you ran.
6. Do not merge your own pull request. The maintainer reviews and merges.

Agents working on this repository must run the tests and the generated-doc check before reporting completion, and must not merge pull requests.

## License of contributions

By contributing, you agree that your contribution is licensed under the [MIT License](https://github.com/mthomason/ObjectiveMorality/blob/main/LICENSE). Earlier revisions, through commit `26b824a`, were released into the public domain under the Unlicense; that grant is preserved in the [historical Unlicense text](https://github.com/mthomason/ObjectiveMorality/blob/26b824a42cd8cf14f9b54a8595b701c71b0263f0/LICENSE). See the [license page]({{ '/license/' | relative_url }}) for the plain-language explanation.

## Related pages

- [Project reference]({{ '/reference/' | relative_url }}) — the architecture and every rule.
- [Add a case]({{ '/guides/add-a-case/' | relative_url }}) — the input side.
- [Add a framework]({{ '/guides/add-a-framework/' | relative_url }}) — the engine side.
- [Roadmap]({{ '/roadmap/' | relative_url }}) — what could come next.
