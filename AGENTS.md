# AGENTS.md — engineering standards for Objective Morality

Read this before changing code, cases, examples, or documentation. `CLAUDE.md` imports this file with `@AGENTS.md`.

## What this project is

Objective Morality is a deterministic Python ethics engine with two audiences:

- **Students and teachers** who want to compare the canonical traditions on the same explicit premises, change one assumption, and explain the result.
- **AI providers** who want a check they can call before an assistant answers or acts, with an audit record a reviewer can replay.

The engine returns one authoritative verdict per selected engine. It does not average them into one answer. The provider owns its policy; the engine owns the comparison.

Some of the student audience is new to programming. They may be comfortable with logic and moral argument but not with Python, so the code is teaching material as much as an implementation. Write for that reader.

## Authorship

The original engine and documentation were **written by hand, with love, by Michael Thomason**. Current maintenance is done with **AI coding agents under human review**. Do not describe the original as agent-written, and do not remove the authorship note. The moral judgments, case selection, and publication decisions remain human.

## Readability

Readability outranks brevity and cleverness.

- Prefer explicit, literal names over abbreviations and idioms.
- Prefer plain `if`/`elif`/`else` and straightforward loops over compressed or clever expressions.
- Name the enum in a comparison (`MoralValue.GOOD`, not `self.GOOD`) so the line says which value it means.
- If a line needs a comment to explain its syntax, rewrite the line.

When two versions are equally correct, choose the one a student can read aloud and explain to a classmate.

Readability is layered. The philosophical engines, premise views, and interpretations follow this section absolutely. Internal computational infrastructure — contract machinery, registry, runner, consistency bookkeeping, serialization, and the future `morals/computation/` library — may use sophisticated representations, precomputed execution plans, caching, or mathematical algorithms where they materially improve performance, correctness, or capability. Those implementations still need developer-level documentation, strict typing, mathematical correctness where applicable, comprehensive tests, inspectability, reproducibility, and zero mandatory third-party runtime dependencies. Do not impose engine-level simplicity on infrastructure, and do not let infrastructure complexity leak into engine rules.

## Non-negotiables

1. **Tabs in Python.** Indentation is tabs, four columns wide. `.editorconfig` and `ruff format` enforce it. Never reindent a Python file with spaces.
2. **Type everything.** Every new or changed function, method, and data structure has annotations, including `-> None`. Use `dict[str, Any]` only at a JSON boundary. Add a `TypedDict` when a dictionary has a public shape.
3. **Preserve the public API.** The public API is the set of names exported by `morals/__init__.py`. Module paths below the package root are internal and may change between releases. Engine registry keys, `value_str` labels, JSON field names, enum member names, CLI output sections, and URLs are compatibility promises. Add fields with defaults; do not rename existing ones.
4. **Do not change a verdict silently.** `tests/fixtures/bundled_verdicts_before.json` preserves the historical version-1 eight-engine baseline. `tests/fixtures/canonical_keyed_profile.json` is the current canonical profile gate over every public keyed case. `tests/fixtures/canonical_bundled_profile.json` retains the conversion behavior of the archived complete-case fixtures. If a change intentionally alters a current verdict, update the affected canonical fixture in the same commit, add a test, and explain the reason in the pull request. Never edit the historical baseline to look current.
5. **Public case selection is deliberate.** `morals/data/document_cases.py` lists `BUNDLED_DOCUMENT_CASES` and the nonpublic `NONPUBLIC_DOCUMENT_CASES`; `morals/data/catalog.py` aliases the canonical public keyed inventory as `BUNDLED_CASES` and `PUBLIC_CASES`, and keeps the historical gallery tuples for documentation only. `--case NAME` is the sole bundled-case selector in every command. The `suicide` reconstruction stays nonpublic for regression and is excluded from every public inventory, gallery, document gallery, and the CLI's `cases` command. Never switch a public surface to a directory glob.
6. **Every documented example runs.** Runnable examples live in `docs/assets/examples/`, are included by reference, are executed by `scripts.generate_docs`, and are tested. Inline fragments that are not complete are labeled as fragments. Do not add a runnable example outside that directory.
7. **License history.** Current and future versions are MIT with a Michael Thomason copyright notice, and the current tree ships only `LICENSE`. Earlier revisions, through commit `26b824a`, were dedicated to the public domain under the Unlicense; that grant is preserved in Git at <https://github.com/mthomason/ObjectiveMorality/blob/26b824a42cd8cf14f9b54a8595b701c71b0263f0/LICENSE> and is not revoked. Keep the SPDX MIT header on every Python file and point license-history prose at that immutable commit, not at a tree file.
8. **Lint locally, test in CI.** Run `python3 -m scripts.check` before opening a pull request. CI runs pytest and `generate_docs --check` on Python 3.11, 3.12, 3.13, 3.14, and 3.15, plus a non-blocking experimental 3.16 job. There is **no lint in CI**.
9. **Do not merge.** Agents push branches and open pull requests. The maintainer reviews and merges.

## Package architecture

`morals/` is a lightweight layered package. Dependencies point inward:

```text
cli/ ──► application/ ──► philosophy/
 │            │
 └──► adapters/ ◄──┘
```

- `morals/philosophy/` is the coded philosophy: premises, verdict types, the
  canonical engines (one per file in `traditions/`), the canonical registry, the
  assessment model, and the runner. It imports nothing from the other layers.
- `morals/application/` is provider policy and reporting: `guardrail.py`,
  replay, and `evaluation_report.py`.
- `morals/adapters/` is serialization, the keyed case document, the analysis
  adapters, and the deterministic engine revision.
- `morals/cli/` is the one-shot CLI, the demo, and their rendering.

Consumers import from the package root, never from these internal paths. Each layer
has a README with a reading order; `morals/philosophy/README.md` is the place to send
a philosophy student.

Agent integrations live outside the engine package. The independently versioned MCP server
and its tests are in `integrations/mcp/`; the shared launch specification and skills are in
`integrations/launch.json` and `integrations/workflows/skills/`; the Claude Code plugin's
private-environment launcher and hash-pinned runtime lock are in `integrations/mcp_launcher/`;
generated native plugin directories are in `plugins/`; the prepared registry metadata is
`server.json`. The base `objective-morality` distribution must never depend on the MCP SDK or on
these directories.

The plugin version is independent of the server version. A plugin distribution correction must not
require a PyPI release of `objective-morality-mcp` or the core engine. The generated Claude Code
plugin ships an MCP bundle (`.mcpb`) whose platform wrappers start the launcher. With Python, the
launcher may create a private environment only under `${CLAUDE_PLUGIN_DATA}` (or the documented
per-user fallback when a client does not provide one) and must install a hash-pinned closure from
PyPI. When no suitable Python exists, an existing `uv`/`uvx` may provision its own isolated
environment under the same data directory. The launcher must never write to the system Python and
must fail with an actionable message when neither Python 3.11+ nor uv is available. Do not
reintroduce a raw `uvx` launch as the Claude Code plugin's only route.

## Judgment, explanations, and status

A canonical engine implements `assess_case(action, premise_view) -> EngineAssessment`.
The assessment carries the tradition's own verdict plus a stable branch id, a
case-specific explanation of why this case reached this branch, the decisive and
considered premise keys, public source strings, and limitations. The inherited
`evaluate_case` returns the same assessment's verdict; engines must not keep a second
rule implementation that can drift. An engine that still implements only
`evaluate_case` is supported during migration, but its explanation is explicitly
unavailable.

`partial_judgment(action, supplied)` is an optional hook for a rule with a defensible
early-conclusion structure (for example, a lexically prior Rawlsian principle whose
violation is decisive). It must use the same branch logic as the full assessment. The
runner marks such a result with `partial_basis=True` and records which supplied
premises were decisive; unrelated missing premises are reported as not needed, never
defaulted.

`JudgmentStatus` classifies the outcome (`determinate`, `inapplicable`,
`insufficient_information`, `conflict`, `undetermined`) without becoming a second
moral verdict. Execution failure is separate. A determined engine may return a
non-determinate judgment (for example, a Buddhist `UNDETERMINED` member or a Rossian
`JUDGMENT_REQUIRED`); the report must not count that as a determinate moral conclusion
or include it in the GOOD/BAD/NEUTRAL projection. Inapplicability, missing information,
genuine conflict, neutrality, and error remain distinct throughout reports,
comparisons, sweeps, batches, audits, and JSON.

`EngineContract` metadata (`evaluand`, `question`, `interpretation_id`, `maturity`,
`public_sources`) is part of the public interpretation scope. Fill it when adding or
revising a tradition. Maturity is an internal, AI-assisted review label, not external
peer review.

The authoritative `EvaluationReport` has three presentation levels: `summary`,
`standard` (the default), and `verbose`; `full` is accepted as an alias for verbose.
Text, Markdown, and JSON derive from the same report. JSON is always the complete
machine document. Detail changes presentation only, never reasoning or JSON content.

### Philosophical and historical language

Prioritize intellectual clarity, precision, and fidelity to philosophical sources.

Retain established terminology, historical names, and the substantive details of philosophical thought experiments. Do not euphemize or sanitize philosophical questions merely to make their language less uncomfortable.

For example, retain the established name and construction of the Fat Man variant of the trolley problem.

Use direct, respectful language without gratuitous insults. When a historical term requires contextual explanation, provide that context rather than silently altering the underlying philosophical material.

Changes to terminology that affect philosophical meaning or historical fidelity require substantive justification.

## Repository map

- `morals/__init__.py` — the full public API.
- `morals/_version.py` — runtime version; keep it in sync with `pyproject.toml`.
- `morals/README.md` — package navigation and reading order.
- `morals/philosophy/premises.py` — input enums and frozen dataclasses.
- `morals/philosophy/premise_views.py` — the typed premise view each engine reads.
- `morals/philosophy/values.py` — verdict types and the `GOOD`/`BAD`/`NEUTRAL` mapping.
- `morals/philosophy/engine.py` — `EngineResult`, `EngineDecision`, and the `MoralEngine` abstraction.
- `morals/philosophy/contracts.py` — premise definitions, engine contracts, and profile composition.
- `morals/philosophy/canonical.py` — the canonical 28-engine registry in public profile order.
- `morals/philosophy/registry.py` — the default registry and selection identities.
- `morals/philosophy/assessment.py` — `AssessedCase`, exact/constraint/inapplicable assessments, and readiness.
- `morals/philosophy/execution.py` — precomputed plans for the shared evaluation core.
- `morals/philosophy/consistency.py` — scoped consistency checks and skip records.
- `morals/philosophy/traditions/` — one canonical implementation per ethical tradition.
- `morals/philosophy/runner.py` — selection state and the single evaluation core.
- `morals/application/evaluation_report.py` — the authoritative report and its text, Markdown, and JSON forms.
- `morals/application/guardrail.py` — authorization policy, keyed audit record, and replay.
- `morals/application/authoring.py` — the interactive authoring session, adaptive question selection, and canonical case assembly.
- `morals/application/agent_authoring.py` — the JSON-compatible guided-authoring protocol for non-terminal clients.
- `morals/application/guidance.py` — reusable plain-language labels and descriptions for premise types and every canonical enum member.
- `morals/adapters/case_document.py` — the keyed `objective-morality-case` document and its schema.
- `morals/adapters/serialization.py` — JSON save/load manager for the legacy complete context.
- `morals/adapters/schema.py` — JSON Schema for a legacy case input, `build_case_template`, and `validate_case`.
- `morals/adapters/results.py` — versioned complete-result and profile-result documents.
- `morals/adapters/keyed.py` — shared keyed-case normalization and status-aware evaluation.
- `morals/adapters/comparison.py` — versioned two-case comparison document and premise diff.
- `morals/adapters/sweep.py` — one-premise sensitivity analysis and its versioned document.
- `morals/adapters/batch.py` — batch evaluation and its versioned aggregate document.
- `morals/adapters/revision.py` — SHA-256 engine source revision.
- `morals/data/catalog.py` — the canonical public keyed case names and the historical documentation tuples.
- `tests/fixtures/legacy_cases/` — the 15 archived version-1 complete-case JSON files, preserved as test fixtures and never shipped.
- `morals/data/document_cases.py` — the explicit keyed document catalog and loader: demonstrations, the 0.7 reconstructions, and the 0.8 source-grounded case library. The `suicide` reconstruction is catalogued separately and never public.
- `morals/data/cases_v2/` — the bundled keyed demonstration cases.
- `morals/cli/main.py` — one-shot CLI; `reporting.py` — its presentation.
- `morals/cli/demo.py` — the two-document canonical demo; `render.py` — its output.
- `morals/cli/interactive.py` — the Twenty Questions authoring flow; `prompting.py` — the optional Questionary prompter and the dependency-free numbered fallback.
- `integrations/launch.json` — the one tested server launch specification, plugin version, and launcher settings.
- `integrations/workflows/skills/` — the shared `demo`, `interview`, and `what-if` agent skills.
- `integrations/mcp/` — the independent `objective-morality-mcp` package, its locked CI constraints, and its tests.
- `integrations/mcp_launcher/` — the stdlib-only provisioning launcher, POSIX and Windows wrappers, hash-pinned `requirements.lock`, and its cross-platform stdio smoke test.
- `plugins/objective-morality/` — the generated Claude Code plugin, its generated MCP bundle, and the marketplace entry.
- `plugins/objective-morality-codex/` — the generated Codex portable plugin.
- `.claude-plugin/marketplace.json` — the Claude Code marketplace index; `.vscode/mcp.json` — the VS Code fallback; `server.json` — the prepared MCP Registry metadata.
- `scripts/` — generators, checks, and the replay CLI. `generate_agent_integrations.py` writes the plugin bundle, native manifests, and skills from the launch specification; `generate_plugin_lock.py` regenerates the launcher's PyPI hash lock; `build_versioned_docs.py` assembles the documentation versions; `check_site_links.py` verifies every internal link in the assembled site; `generate_research_reports.py` regenerates the checked-in real command outputs under `docs/research/reports/` after a rule, presentation, or schema change.
- `docs/` — Jekyll site. Guide sources live at the `docs/` root with `/guides/...` permalinks so `include_relative` can reach `assets/examples/`. Its `_plugins/version_chrome.rb` injects the version selector at build time. `docs/maturity.md` publishes the generated maturity inventory; `docs/research/case-reconstruction.md` maps the 0.7 cases to their keyed reconstructions; `docs/research/reports/` holds real CLI outputs, not hand-written samples.
- `.github/workflows/pages.yml` — builds and deploys the versioned documentation; it is separate from release and publication.
- `translations/` — Simplified Chinese and Spanish READMEs. Their generated blocks are maintained by `scripts.generate_docs`.
- `tests/` — pytest suite, the historical version-1 verdict fixture, and the canonical profile fixture.
- `docs/superpowers/` — local design and plan notes, git-ignored and excluded from Jekyll. Never commit it.

The full architecture is in `docs/reference.md`.

## Commands

```sh
morals --help                         # discover the commands
morals demo                           # print the two keyed trolley reports
morals run --case trolley_multitradition  # evaluate a keyed demonstration case
morals run --case trolley_switch      # evaluate the canonical keyed reconstruction
morals analyze --case trolley_incomplete --engine kantian --reason  # sufficiency report
morals analyze partial.json --engine rawlsian --require-determined -f json
morals validate --case trolley_incomplete # validate inputs without evaluating
morals new -o my_case.json            # write an editable keyed case template
morals new --interactive              # author a case by answering generated questions
morals new --interactive --resume my_case.json  # continue an incomplete interactive case
morals new --interactive --plain -o my_case.json  # numbered-menu fallback, no optional dependency
morals new --case trolley_multitradition -o my_case.json  # export a keyed case
morals new --case trolley_switch --document-format complete -o my_case.json
morals compare original.json modified.json        # compare two keyed or legacy cases
morals sweep --case trolley_incomplete --premise aristotelian.coercion --values false,true
morals batch --bundled -f json        # evaluate the public cases and aggregate
morals schema                         # print the keyed case JSON Schema
morals replay FILE                    # replay a keyed or historical audit record
morals engines                        # canonical IDs, contracts, premise counts
morals requirements --engine rawlsian # selected-profile premise requirements
morals run --case rawlsian_out_of_scope --engine rawlsian
morals validate partial.json --engine rawlsian
morals cases                          # list the public legacy cases and keyed documents
python3 -m pytest                     # run the tests
python3 -m scripts.generate_docs      # refresh data, README blocks, examples, inventories
python3 -m scripts.generate_docs --check  # fail if generated files are stale
python3 -m scripts.generate_agent_integrations  # refresh the plugin bundle, manifests, and skills
python3 -m scripts.generate_agent_integrations --check  # fail if a generated integration file is stale
python3 -m scripts.generate_agent_integrations --local-python /abs/python  # isolated local test tree
python3 -m scripts.generate_plugin_lock        # refresh the launcher's PyPI hash lock after a pin change
python3 -m scripts.generate_plugin_lock --check  # fail if the checked-in launcher lock is stale
python3 -m scripts.generate_research_reports  # refresh the checked-in representative CLI outputs
python3 -m scripts.build_versioned_docs --staging build/pages --check  # build root, /dev, /0.5, /0.6 and check them
# add --migrate-unmarked-output once if build/pages or build/version-work predates the ownership markers
python3 -m scripts.check_site_links build/pages  # check every internal link in the assembled site
python3 -m scripts.check              # ruff, format, mypy, pytest, docs and agent-manifest checks
python3 -m scripts.replay_audit FILE  # replay an audit record
python3 -m pip install -e ".[dev]"    # install the dev extra
python3 -m pip install -e ".[dev,interactive]"  # include Questionary for the enhanced prompts
```

## Python style

- Tabs for indentation; line length 100; the package requires Python 3.11 (`requires-python`). Do not use `match` or `X | Y` type unions: keep the plain, explicit form the rest of the code uses.
- Imports: standard library, then local, sorted. Keep `__all__` current on public modules.
- Examples, docs, and tests import from the `morals` package root. Internal modules use relative imports and may be reorganized.
- Use frozen dataclasses for context objects and validate in `__post_init__`.
- Use `MoralEnumBase` from `morals/philosophy/base.py` for JSON-facing enums and `from_str()` at the JSON boundary.
- Do not add to `DutyType`. Its seven members are Ross's prima facie duties and the Rossian weights assume them. If an engine needs another obligation, give the engine its own field.
- No mutable class-level state. Runner state is per instance. Register custom engines per runner unless you are deliberately extending the default registry.
- Docstrings on public classes and functions. Comments explain the philosophical rationale, not the syntax.
- Error messages are specific: name the field and the expected type.

## Documentation

- **Hook first, jargon later.** The README and homepage lead with the question, the trolley comparison, and the two starting paths. The reference page carries the detail.
- **Complete samples.** A runnable sample includes imports, the call, and the expected output. Put it in `docs/assets/examples/`; include it with `include_relative`; generate its output.
- **Generated blocks.** README regions use `<!-- BEGIN GENERATED: name -->` and `<!-- END GENERATED: name -->`. Never edit inside them by hand; run `python3 -m scripts.generate_docs`. The translated READMEs live in `translations/` and use the same markers.
- **Localization.** English pages live at the site root; translated pages mirror them under `zh/` and `es/`. Every translated page declares `lang` and `locale` in its front matter. Display glosses come from the generated `docs/_data/labels.yml`. Keep canonical code, enum values, JSON keys, case inputs, and generated output in English.
- **Jekyll.** New pages use `layout: landing` and a stable `permalink`. Guide sources live at the `docs/` root so `include_relative assets/...` works. Add header or footer links and a page test.
- **Accessibility.** Use real headings, table headers, alt text, and readable contrast in both the light and dark themes.
- **Voice.** Plain, specific, and honest about what the engine does not do. Do not claim objectivity as moral truth or call a proxy the thing itself.

## Testing

- pytest, tests under `tests/`.
- Test public behavior: verdicts, result shapes, JSON round-trips, policy decisions, replay, and generated output.
- Every bug fix gets a failing test first.
- Every new engine gets a test for each return value and a test for the default registry order.
- Every example runs in a temporary directory whose path contains a space.
- Interactive authoring tests cover the session, guidance coverage for every canonical enum member, the numbered fallback, the missing-extra fallback, invalid input, cancellation, save/resume, a real subprocess transcript, and a real PTY session where the platform provides one. The engine and noninteractive commands must remain testable without Questionary or a terminal.
- `generate_docs --check` and `generate_agent_integrations --check` must pass; they are the guards against stale docs and native manifests. `generate_plugin_lock --check` is a network check run when a server, engine, or SDK pin changes.
- The plugin launcher has unit tests for bundle extraction, environment reuse, kernel-lock exclusion and release, data-directory trust, version pins, and clear failure messages. CI also provisions the bundle from PyPI and calls all four tools over a real stdio session on Ubuntu, macOS, and Windows.
- Generated plugin READMEs, marketplace descriptions, and translated guides must never regress to prepublication language such as “Preview”, “prepared for publication”, or “until the server is published”. Tests enforce this.
- The Pages build runs `scripts/check_localized_site.py` after building, which checks the rendered HTML language, selected language, localized header, self-canonical URL, and reciprocal equivalent-language links for every translated page.
- The versioned build runs `scripts/check_site_links.py` after assembling the site, which checks every internal link, image, stylesheet, manifest, example, and fragment across all versions, and verifies that content links stay inside their version except for the selector, notice, and canonical/hreflang metadata.
- Documentation versions: the root serves the latest stable release, `/dev/` serves unreleased development documentation, and each published release keeps a numbered archive. Versions are derived from Git tags by `scripts/build_versioned_docs.py`; never commit a built `_site` tree.
- `tests/fixtures/canonical_keyed_profile.json` is the current public keyed-case regression gate; `tests/fixtures/canonical_bundled_profile.json` retains archived complete-case conversion coverage. `tests/fixtures/bundled_verdicts_before.json` preserves the historical version-1 baseline and is never rewritten to look current.

## Git

- Branch from `main`: `docs/...`, `feat/...`, `fix/...`, `refactor/...`, `test/...`.
- Commit in reviewable chunks. Imperative, scoped messages.
- Commit generated files with the source change that caused them.
- Push the branch and open a pull request. Do not merge.

## Releasing

The full procedure and the versioning policy live in `RELEASING.md`. What every contributor and agent must know:

- Bump `pyproject.toml` and `morals/_version.py` together; they must agree. Tests assert the agreement rather than a literal value.
- Record the change in `CHANGELOG.md`. A change that intentionally alters evaluation behavior for any valid case (not only the bundled fixtures) must say so, update `tests/fixtures/canonical_keyed_profile.json` when a current keyed verdict changes (and `canonical_bundled_profile.json` when archived complete-case conversion coverage changes), add a test, and carry an appropriate version increment. Leave the historical `tests/fixtures/bundled_verdicts_before.json` unchanged.
- During 0.x, intentional evaluation-behavior changes and additive or breaking contract changes are **MINOR** increments; corrections with no verdict change are **PATCH**. A philosophical correction does not by itself justify 1.0.
- `release.yml` builds, verifies, attests, and creates the GitHub Release. Publishing an existing release is the separate, manually dispatched `publish.yml`; it never rebuilds or moves the tag.
- The MCP server has its own `mcp-v*` release workflow. It publishes with `--latest=false`, and the versioned documentation allowlist never selects an `mcp-v*` tag, so a server release cannot displace the core release as GitHub's “Latest” or change the documentation version selection.
- The Claude Code plugin version is independent: bump `plugin.version` in `integrations/launch.json`, regenerate the plugin bundle, and publish the marketplace update. Do not bump the core or server version merely to ship a plugin correction. If the plugin changes its pinned server version, update the server first and regenerate both the bundle and `integrations/mcp_launcher/requirements.lock`.
- Agents never create tags, GitHub Releases, or publish to PyPI/TestPyPI. The maintainer authorizes releases and publication after review.

## Definition of done

A change is done when:

- `python3 -m scripts.check` passes.
- `python3 -m scripts.generate_docs --check` passes.
- Every documented example has run and matches its generated output.
- Public cases still exclude `suicide` and match the curated catalog.
- The historical verdicts are preserved, and any intentional current-verdict change is documented and tested.
- The site builds and the new links resolve in both themes.
- The Claude Code plugin installs from a clean profile without a preinstalled uv, connects its MCP server, and runs the four tools; a machine with neither Python 3.11+ nor uv fails with an actionable message rather than a traceback.
- No authorship or license note was removed.
- The beginner guide still passes this acceptance question, reviewed by a human:

  > After the first exercise, can someone new to the repository explain in their own words which fact changed, which premise they chose to change because of it, and why the engine returned a different verdict?

Actual novice feedback is recorded separately if someone tries it; it is never fabricated.

## Agent-specific notes

- Read the code before editing. Verify APIs; do not invent them.
- Prefer a small, focused file over a large one that does too much.
- Run the tests and the docs check before claiming success. Report failures honestly.
- When the plan and the spec disagree, the spec wins; record the decision.
- Do not commit `docs/superpowers/`, `.superpowers/`, `.obsidian/`, or local environment files.
