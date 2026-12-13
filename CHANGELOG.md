# Changelog

All notable changes to Objective Morality are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses the
pre-1.0 versioning policy in [RELEASING.md](RELEASING.md).

**Publication status.** Objective Morality 0.10.0 was published on 2026-12-13 as an immutable
[GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.10.0), on
[TestPyPI](https://test.pypi.org/project/objective-morality/0.10.0/), and on
[PyPI](https://pypi.org/project/objective-morality/0.10.0/). The published wheel has SHA-256
`659fa9d2b3e0a437a13f334dcccdad641d35edc7706cea5ab93f90096fff4839`; the sdist has SHA-256
`9b743317242780f1f81acc7235813d201c9ffc2181ee3ed3d3a17becaa52a50f`. The verified Homebrew formula
is in `mthomason/homebrew-tap` at commit `92d50d9`. The 0.9.1 release remains available as the
previous published core.

Objective Morality 0.9.1 was published on 2026-12-11 as an immutable
[GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.9.1), to
[TestPyPI](https://test.pypi.org/project/objective-morality/0.9.1/), and to
[PyPI](https://pypi.org/project/objective-morality/0.9.1/). The published wheel has SHA-256
`c484bf5ad0dd9d6720e2cf1e076c3dc39f73d5e98322afb3674b7c28b6f65d4a`; the sdist has SHA-256
`f6c1eb63aabd3f397e6f64870b12e7c32fec276d625b666c4cff804153490a1b`. The verified formula is
published in `mthomason/homebrew-tap` at commit `991fd0c`; it installs the interactive extra by
default. 0.9.0 was published on 2026-12-11, 0.8.1 and 0.8.0 on 2026-12-10, 0.7.0 on 2026-12-09,
0.6.0 on 2026-12-08, and 0.5.0 on 2026-12-07. All remain available with the same digests on each
surface. The entries below **0.5.0** are development milestones reconstructed from the repository
history; they were never tagged or published at the time, and they now carry retrospective
`milestone-*` tags that are not releases.

## Agent plugin 0.2.0 — 2026-12-13

**Plugin-only release.** Core `objective-morality` 0.10.0 and server `objective-morality-mcp` 0.1.0
are unchanged. Their canonical verdicts, premise definitions, philosophical rules, and public APIs
are untouched.

### Fixed

- **Installation no longer requires uv.** The generated Claude Code plugin ships an MCP bundle whose
  platform wrappers start a stdlib-only launcher. On first launch it reuses a verified private
  environment or creates one under Claude Code's plugin data directory, installs the hash-pinned
  `objective-morality-mcp==0.1.0` closure from PyPI, verifies the server and engine versions, and
  starts the server. It never installs into the system Python, needs no administrator rights, and
  does not edit shell profiles. A machine with Python 3.11+ works without uv; a machine with uv works
  without a separate Python installation. A machine with neither fails with an actionable message.
- **No obsolete publication language.** The generated plugin, Codex, and VS Code READMEs now describe
  the published server instead of a preview and a local wheelhouse. Tests reject prepublication
  wording.
- **Missing-server behavior is explicit.** The `demo`, `interview`, and `what-if` skills tell the
  agent to stop, diagnose, and point to the guide instead of searching the source checkout, creating
  temporary environments or scripts, or reconstructing verdicts.
- **Interview continuation names are consistent.** The response field `selection.engine_ids` maps to
  the request field `engines`; tool descriptions, response text, skill examples, and regression tests
  state the mapping. Sending `engine_ids` is rejected with the expected argument name.
- **Contextual interviewing.** The interview skill now asks the agent to explain tradition choices,
  ground premise questions in the user's scenario, confirm interpretive judgments, separate
  user-supplied facts from agent interpretations, and preserve unanswered premises.
- **Dependency-refresh integrity.** The launcher records the SHA-256 of the complete hash-pinned
  dependency lock in `launcher-state.json` and names each private environment from the server
  version and that digest. A dependency-only correction therefore provisions a fresh environment
  even when the server and engine versions are unchanged. State written by an earlier launcher, a
  missing installation, or an environment whose packages fail their import probe is replaced; the
  previous environment is kept aside until the verified replacement is active and restored if
  activation fails.
- **Stable installation guide corrected.** The publication overlay for the published 0.10.0
  documentation now describes the MCP bundle, the private environment, the plugin's independent
  version, and the interview contract in English, Spanish, and Simplified Chinese instead of the
  obsolete `uvx`-in-`.mcp.json` plugin layout.

### Changed

- The Claude Code plugin version is independent of the server version. Plugin 0.2.0 launches server
  0.1.0; a later plugin correction does not require a PyPI release.
- The generated Claude Code plugin manifest requires Claude Code 2.1.328 or later, which supports the
  plugin manifest fields this plugin uses.

## 0.10.0 — Agent Integrations — 2026-12-13

**Published 2026-12-13.** The separate `objective-morality-mcp` 0.1.0 distribution was published
after this core release and is versioned independently.

This is a MINOR increment under the 0.x policy: it adds a public guided-authoring protocol and
small public helpers. No philosophical rule, premise definition, canonical verdict, case
selection, or existing document schema changed. The historical and canonical verdict fixtures are
unchanged. The core package remains free of required runtime dependencies; the MCP server is a
separate distribution under `integrations/mcp/` and is not installed by the core package.

### Added

- **Public guided-authoring protocol.** `start_agent_authoring()` and
  `advance_agent_authoring()` expose a JSON-compatible, one-question-at-a-time protocol on top of
  the existing `AuthoringSession`. The helper rehydrates from a keyed case document, carries the
  skip rotation separately, records only explicit answers, and returns one question with its
  guidance and admissible domain. `AUTHORING_PROTOCOL_VERSION`, `AgentAuthoringError`, and
  `STARTER_ENGINE_IDS` are exported from the package root (lazily, so importing `morals` does not
  load the minimax acquisition machinery).
- **Public resolver and constraint helper.** `load_public_document_case()` is the exported public
  `--case` resolver; it rejects the nonpublic regression reconstruction. `document_case_kind()`
  reports the documentation category. `parse_premise_constraint()` parses the integer-range and
  value-set forms the keyed case loader accepts.
- **Local MCP server and agent integrations.** An independently versioned
  `objective-morality-mcp` distribution (read-only, stdio, no telemetry) lives in
  `integrations/mcp/`. It exposes `om_catalog`, `om_evaluate`, `om_compare`, and
  `om_next_question`, with Claude Code, OpenAI Codex, and VS Code configuration, shared
  workflows, and an English/Spanish/Simplified Chinese guide. The server pins this engine
  version and is not a dependency of the core package.

### Fixed

- A guided-authoring `skip` answer now applies only to an unanswered question. A skip that names a
  premise with a recorded assessment is rejected with `skip_conflicts_with_answer` instead of
  silently deleting the confirmed answer; the error directs the caller to an explicit revision or
  `remove`. Skip rotation, revisiting a skipped question, revision, and removal are unchanged.

### Verification

- New tests cover explicit and default selections, exact/constraint/inapplicable answers, skip
  and revisit across turns, revision and removal, confirmed-answer preservation against a
  misdirected skip, stale and mismatched answers, profile continuation, JSON portability, input
  immutability, and the public resolver's rejection of the nonpublic case.
- The MCP package has its own tests, including a real stdio client session, semantic parity with
  the Python and CLI result surfaces, malformed-protocol and invalid-domain handling, input and
  response budgets, and isolated dependency checks.

## 0.9.1 — Review Corrections — 2026-12-11

**Published 2026-12-11.** This is a PATCH increment under the 0.x policy: it corrects diagnostics
and protective filesystem handling without changing a philosophical rule, premise definition,
canonical verdict, case selection, or document schema. The current
`tests/fixtures/canonical_keyed_profile.json` and `tests/fixtures/canonical_bundled_profile.json`
gates, and the historical `tests/fixtures/bundled_verdicts_before.json` baseline, are unchanged.

### Fixed

- Assessment-document validation now combines schema errors with constraint diagnostics. A
  constraint that is schema-valid but cannot be constructed (for example an integer range whose
  minimum exceeds its maximum) is reported instead of being silently dropped, and a specific
  wrong-kind constraint message no longer replaces an unrelated schema error in the same document.
  The schema's companion "missing value" artifact for a constrained entry is suppressed when the
  constraint diagnostic is the real problem.
- Keyed case-document parsing now prefixes a constraint construction failure with the offending
  premise key, matching the other constraint diagnostics.
- Noninteractive filesystem protection now fails closed. `_paths_collide()` and
  `_packaged_case_conflict()` refuse a write when file identity cannot be established instead of
  treating the failure as two different files. Existence checks distinguish genuine absence from an
  unexpected `OSError`, and packaged-case protection covers hard-link aliases of every packaged
  JSON case. A circular symbolic link whose resolution raises `RuntimeError` on Python 3.11 or 3.12
  is treated as unknown identity and refused, not raised as an unhandled traceback.
- Interactive authoring protection uses the same fail-closed identity checks. Package-data,
  report/case collision, resume, and draft-recovery writes refuse to proceed when identity is
  unknown; package-data detection now also catches hard-link aliases. Atomic temporary-file
  replacement and exclusive creation are unchanged.
- Default text and Markdown evaluation summaries annotate a determinate judgment reached on a
  partial basis, using the authoritative `partial_basis` field, and print one shared explanatory
  sentence. Keyed comparison, demonstration, batch, and sweep detail presentations show the same
  inline annotation where their documents already carry the field. No verbosity level expands into
  a premise inventory; JSON and standard/verbose evidence are unchanged.

### Verification

- Regression tests cover schema-valid but unconstructible ranges through both the assessment and
  keyed case-document paths, multiple independent validation defects, valid incomplete assessments,
  a partial-basis judgment, an incomplete assessment with no verdict, default-summary annotations,
  and the strict-determination gate.
- Fault-injection tests make file identity raise `OSError` or path resolution raise `RuntimeError`
  and verify that noninteractive and interactive writes are refused, protected files stay
  byte-identical, JSON-mode errors remain structured, normal writes still succeed, hard-link
  package aliases are detected, and a circular symbolic link produces a controlled refusal.
- The shipped audit example and generated documentation outputs were regenerated for the new
  engine source revision and version.

### Publication

- **Source revision:** `d7b57ba0a26cbb9bbca66d0275a4c0aadcaed733` (merge of PR #61).
- **Tag:** annotated `v0.9.1`, tag object `8e1b942214aa35446b2d7fc985e697edc6a86497`.
- **GitHub Release:** immutable, published `2026-12-11T23:21:41Z`; release workflow run
  [48896498612](https://github.com/mthomason/ObjectiveMorality/actions/runs/48896498612).
- **Artifacts:** wheel `objective_morality-0.9.1-py3-none-any.whl` (680,636 bytes, SHA-256
  `c484bf5ad0dd9d6720e2cf1e076c3dc39f73d5e98322afb3674b7c28b6f65d4a`); sdist
  `objective_morality-0.9.1.tar.gz` (895,179 bytes, SHA-256
  `f6c1eb63aabd3f397e6f64870b12e7c32fec276d625b666c4cff804153490a1b`); `SHA256SUMS` SHA-256
  `decc556b306156ef2c785437939754263b446fdf62ac4ea89f2de1a7a09df249`.
- **TestPyPI:** publish run
  [48897437765](https://github.com/mthomason/ObjectiveMorality/actions/runs/48897437765); both
  artifacts match the GitHub Release digests.
- **PyPI:** publish run
  [48897843490](https://github.com/mthomason/ObjectiveMorality/actions/runs/48897843490); fresh
  standard and interactive installs were verified. Both publication enable variables returned to
  `false`.
- **Homebrew:** tap commit `991fd0cd9c6d5249ec97c2313d84162aeecfc95c`; the formula installs the
  verified sdist plus `questionary`, `prompt-toolkit`, and `wcwidth`. `brew audit --strict`, upgrade
  from source, clean install, and `brew test` passed. The MAD Designer cask is unchanged.
- **Documentation:** the root is promoted to `v0.9.1`, `/0.9.1/` is the duplicate canonical archive,
  and `/0.9/` becomes self-canonical. A `v0.9.1` publication overlay corrects the frozen tag's
  publication-status prose in English, Simplified Chinese, and Spanish. The nine-tree build and
  internal-link checks pass.

## 0.9.0 — The Human Condition — 2026-12-11

**Version decision.** This is a MINOR increment under the 0.x policy: it intentionally changes
public case selection, retires a bundled input inventory, changes default human-readable output,
and adds machine-readable summary fields. No canonical philosophical rule or canonical keyed-case
verdict changed; the historical `tests/fixtures/bundled_verdicts_before.json` baseline is
untouched, and the new `tests/fixtures/canonical_keyed_profile.json` pins every public keyed case.

### Added

- `--use-case-profile` on `run` and `validate` explicitly reproduces the engine selection recorded
  in an interactive case document. Without the flag the declared profile remains metadata.
- Report JSON now names execution-level and judgment-level counts explicitly:
  `engines_with_verdict`, `engines_without_verdict`, `determinate_judgments`, and
  `non_determinate_judgments`, alongside the retained `determined`, `undetermined`, and
  `judgment_counts`.
- Sufficiency JSON records each engine's `established_verdict`, `judgment_status`, and
  `judgment_determinate`. Sufficiency schema `"2"` makes `strict_determination.satisfied` the
  philosophical gate that matches `--require-determined`, adds `computational_satisfied` for the
  older per-engine unconditional-determination meaning, and adds explicit
  `computationally_undetermined_engine_ids`, `determinate_judgment_satisfied`,
  `non_determinate_judgment_engine_ids`, `scope`, `computational_scope`, and `gate` fields.
- Keyed sweep JSON separates `determinate_verdict_transitions`, `judgment_status_transitions`, and
  `execution_status_transitions`, and records stable determinate, non-determinate, and no-verdict
  engines separately. Stable runs carry `judgment_determinate`, `reported_verdict`, and `outcome`.
- Keyed batch JSON adds aggregate judgment counts while retaining per-group non-pooling.
- `--detail summary|standard|verbose` is available on the human-facing commands, with `summary` as
  the default. Shared terminal presentation honors `COLUMNS`, terminal width, `NO_COLOR`,
  `TERM=dumb`, and `--no-color`.
- `analyze --detail summary` now shows the principal retained result when `--reason` or `--foil`
  is explicitly requested: the sufficient reason's constraint, establishment, and minimality; the
  foil's reachability and principal established exclusion; and how many further results are
  omitted, with a pointer to `--detail standard`. JSON and standard/verbose evidence are unchanged.
- `morals requirements --engine ID` now lists each explicitly selected engine's premise keys and
  value types in the default summary, grouped by engine for multiple selections. The unfiltered
  summary remains the concise engine inventory.
- A bare `morals` invocation prints a concise quick start with runnable examples.
- `tests/fixtures/canonical_keyed_profile.json` is the current canonical keyed-case regression
  gate. `tests/fixtures/legacy_cases/` preserves the retired complete-case inputs.

### Changed

- `--case NAME` is the sole bundled-case selector in `run`, `analyze`, `validate`, `new`,
  `compare`, `sweep`, and `batch`. It resolves the canonical public keyed catalog in every command.
  `compare` and `batch` now accept bundled keyed cases directly, and `batch --bundled` evaluates
  the 35-case public keyed catalog.
- Default text and Markdown reports are concise: judgment-status counts first, one line per engine
  with a result, grouped engines without a verdict, and a lossy projection with a short caveat.
  Standard adds published reasoning and premise keys; verbose retains citations, limitations,
  contract metadata, consistency scope, and full revisions.
- `demo` is a side-by-side switch/footbridge comparison with one row per selected tradition.
- `engines` and `cases` default to one line per entry; `cases` lists only the 35 public keyed cases.
- `sweep` distinguishes stable determinate verdicts from unchanged non-determinate and no-verdict
  outcomes, and reports judgment-status transitions separately from verdict transitions.
- `analyze` leads with computational determination, the established judgment status, the strict gate,
  and completion. A finite proof of `NOT_ASSESSED` is reported as insufficient information, not as a
  determinate moral judgment; `--require-determined` now matches `run`.
- `batch` exits 0 for successfully evaluated cases with unresolved judgments. Genuine input or
  execution errors still exit 1. `--require-determined` is the explicit strict gate.
- Validation separates structural validity from declared-premise completeness. It no longer calls an
  incomplete engine "not ready" or implies that it cannot evaluate a case; a sufficient partial
  judgment may still be available.
- An inapplicable premise's sufficiency remedy now says the premise is deliberately out of scope and
  must not be given an invented value.
- The default `scans` and `candidates` budgets are 200, sufficient for the documented elementary
  Kantian research-preset foil example (which used 73 candidates and 48 scans) with headroom. A
  budget-exhaustion message names the limiting pool and gives an actionable `--budget` example.
- Interactive numbered-menu instructions describe typing numbers rather than arrow keys; progress
  is one concise line between questions.
- Runtime and usage errors are JSON when JSON output was requested. Unknown cases, engines, and
  premise keys offer close-match suggestions instead of dumping catalogs. A closed downstream pipe
  exits 141 without a traceback.
- Deprecation warnings are structured too: a successful `-f json` invocation emits one JSON warning
  document on stderr, and a failing invocation carries the warning list inside the single JSON error
  document. Plain-text and Markdown invocations keep the concise text warning.
- Archived complete-case inputs now preserve their recorded `action_description` in `run`, `analyze`,
  `compare`, `sweep`, and `batch`, rather than substituting the file label as the evaluand.
- Text written with `--output` never receives terminal styling, even when the command runs in a TTY.
- The demo's standard and verbose action descriptions keep every wrapped line, including on narrow
  terminals.
- Wrapping, table widths, padding, and heading layout use visible width, so ANSI styling cannot
  change alignment; colored and `--no-color` output have the same visible layout.
- First-time quick-start and `cases` descriptions say "bundled cases" rather than implementation
  terms such as "keyed"; the technical reference retains the precise terminology.
- The analyze summary keeps the established verdict and judgment status but moves the full
  possible-verdict quality prose to standard detail, retaining the evidence and uncertainty lines.

### Removed or retired

- The 15 bundled version-1 complete-case files and `load_bundled_case` / `bundled_case_names` /
  `case_document_from_bundled_case` are retired from the production package. The files are preserved
  under `tests/fixtures/legacy_cases/`; complete-case JSON remains accepted as archived input.
- `new --case NAME --document-format complete` is retired; a bundled case exports its keyed document.
  `new --document-format complete` without `--case` still writes a blank legacy template.
- The old default `standard` detail for `run` is now explicit; the default is `summary`.

### Compatibility and migration notes

- `--document-case NAME` remains a deprecated alias for `--case NAME` and warns on standard error.
- The evaluation-report schema remains version `"2"`; the new summary fields are additive.
- Keyed comparison, sweep, and batch document versions remain `"4"`; their additions are additive.
- `tests/fixtures/bundled_verdicts_before.json` is unchanged. The retired complete-case inputs no
  longer select public cases, but archived complete-case documents still load through `run FILE`
  and replay.
- Consumers that relied on `--case` selecting a complete case must use `--case` for the canonical
  keyed assessment or pass the archived complete-case file positionally. Consumers that imported
  the retired loader names must load archived documents themselves or use
  `load_bundled_document_case` for the keyed catalog.

### Publication

- **Source revision:** `ae6fcc1c76674997f2470ba9476abc63f9b881d8` (merge of PR #58).
- **Tag:** annotated `v0.9.0`, tag object `255243de593aa87e22b0cc78b3670767b4c18fda`.
- **GitHub Release:** immutable, published 2026-12-11; release workflow run
  [48806621528](https://github.com/mthomason/ObjectiveMorality/actions/runs/48806621528).
- **Artifacts:** wheel `objective_morality-0.9.0-py3-none-any.whl` (676,314 bytes, SHA-256
  `f12d0597c105dbaac47177c8e14134b26849a43fa17df8597aee59577597bf5c`); sdist
  `objective_morality-0.9.0.tar.gz` (887,880 bytes, SHA-256
  `f1300def2acb927b5665c5bea71328e60725a0e4e7bf1068df1145dd88c2caa9`); `SHA256SUMS` SHA-256
  `557109e884ad984efa6be88979e759628d8ce5f43d0c57dd488317701e8d2a72`.
- **TestPyPI:** published through the protected `testpypi` environment; run
  [48808040794](https://github.com/mthomason/ObjectiveMorality/actions/runs/48808040794).
- **PyPI:** published through the protected `pypi` environment; run
  [48809530322](https://github.com/mthomason/ObjectiveMorality/actions/runs/48809530322).
- **Fresh installs:** the standard wheel installs with no dependencies; the interactive extra
  installs Questionary 2.1.1 and its two dependencies. The published wheel and sdist both report
  `0.9.0`, and clean installs exercise the corrected summaries, JSON reports, audit replay, and
  strict-determination gate.
- **Homebrew:** tap commit `5478032`; the formula installs the verified sdist plus `questionary`,
  `prompt-toolkit`, and `wcwidth` resources. `brew audit --strict`, upgrade from source, and
  `brew test` passed. The MAD Designer cask is unchanged.
- **Publication switches:** `PYPI_PUBLISH_ENABLED` and `TESTPYPI_PUBLISH_ENABLED` returned to
  `false` after publication.
- **Documentation:** the root is promoted to `v0.9.0`, `/0.9/` is the duplicate canonical archive,
  and `/0.8.1/` becomes self-canonical. English, Simplified Chinese, and Spanish pages are
  promoted from the release tag with a publication overlay. The maintenance PR merged as
  `fd2ae39` and the Pages deployment `48813389662` published the eight-tree site.

## 0.8.1 — Twenty Questions — 2026-12-10

**Published 2026-12-10.** Objective Morality 0.8.1 is available from the immutable
[GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.8.1), TestPyPI,
PyPI, and the verified Homebrew formula. The version decision is release-specific: the maintainer
explicitly authorized 0.8.1 for this additive feature, notwithstanding the pre-1.0 convention that
counts intentional behavior changes and additive contract changes as MINOR increments. The general
policy in [RELEASING.md](RELEASING.md) is unchanged. No canonical verdict, bundled case, engine, or
evaluation rule changed, so `tests/fixtures/canonical_bundled_profile.json` and the historical
`tests/fixtures/bundled_verdicts_before.json` are untouched.

### Release summary

- `morals new --interactive` adds the **Twenty Questions** authoring flow. It asks plain-language
  questions generated from the selected engines' own premise definitions, re-evaluates the case
  after every answer, and saves the canonical `objective-morality-case` document.
- Boolean, enum, integer, text, list, and mapping controls are generated from the contracts.
  Named choices carry short philosophical explanations; skip, inapplicable, integer-range, and
  enum-set answers are distinct, and an intentionally empty collection is recorded as an exact
  answer. An unanswered premise is never defaulted.
- The flow reuses the existing runner and partial judgments. A determined engine drops out of the
  question set; a shared premise is asked once; the existing finite minimax acquisition analysis
  proposes a next premise when one engine's whole contract has natural boolean or enum domains,
  and a deterministic order covers the rest. No optimality or finite-domain claim is added.
- Answers can be reviewed, revised, and skipped. An incomplete case can be evaluated and saved.
- `--resume FILE` restores the recorded `interactive:<engine-id>,...` selection and continues an
  incomplete case. `--report FILE` writes the evaluation report in text, Markdown, or JSON.
- The enhanced experience is the optional `objective-morality[interactive]` extra (Questionary).
  The engine and every existing noninteractive command stay dependency-free. Without Questionary,
  or when standard input is not a terminal, the flow uses a numbered-menu fallback; `--plain`
  forces it.
- Existing files are protected before overwriting, a cancellation with a known output path saves a
  draft, and the nonpublic `suicide` regression case is never listed or opened by the flow.
- The interactive guide is published in English, Simplified Chinese, and Spanish; the README,
  getting-started guide, CLI guide, case-authoring guide, roadmap, and reference are updated.
- Tests cover the authoring session, every canonical enum member's guidance, typed controls,
  adaptive selection, save/resume, cancellation, missing-Questionary fallback, existing-file
  protection, invalid input, a real subprocess transcript, and a real PTY session on supported
  POSIX systems.

### Added

- `morals new --interactive`, with `--resume`, `--plain`, `--engine`, `--report`,
  `--report-format`, and `--detail`.
- The optional `interactive = ["questionary>=2.0,<3"]` extra in `pyproject.toml`.
- `morals/application/guidance.py`: reusable labels and descriptions for every canonical enum
  member and premise type, keyed by stable identifiers for a future localization pass.
- `morals/application/authoring.py`: the testable authoring session, adaptive question selection,
  and canonical case-document assembly.
- `morals/cli/prompting.py`: the Questionary prompter and the dependency-free numbered fallback.
- `morals/cli/interactive.py`: the Twenty Questions flow, review and revision menus, report
  rendering, protected saves, and draft recovery.
- The runnable `interactive_session` documentation example and its generated output.
- The English `/guides/interactive/` page with Simplified Chinese and Spanish mirrors.

### Changed

- `pyproject.toml` and `morals/_version.py` advance to `0.8.1`.
- The default test workflow installs `.[dev,interactive]` so the enhanced prompts are tested on the
  supported Python versions; the PTY test is skipped where no POSIX terminal is available.
- `morals new` now accepts interactive options. Its existing template and export behavior is
  unchanged, and the interactive options are rejected without `--interactive`.

### Corrective pass before publication

- Adaptive ordering now offers every unskipped question before revisiting a skipped one. A skipped
  premise that several engines share no longer jumps ahead of an unread premise merely because it is
  shared.
- File persistence uses a uniquely created temporary sibling (`mkstemp`), flushes it, and replaces
  the target atomically. A new file receives owner-only permissions, an existing file keeps its
  mode, and a cancellation does not overwrite a file that appeared after the session began.
- Resuming a packaged public case is read-only. The bundled document is never a draft target;
  saving requires a new path, and a packaged path is refused as an output.
- The terminal test module imports `pty` lazily, so Windows test collection no longer fails before
  the platform skip is evaluated.
- Unanswered boolean and enum questions start on **Skip**, and integer, text, list, and mapping
  questions start on Skip or the editor's finish action instead of an affirmative or substantive
  value. Revising an answer preselects its exact choice, constrained set, inapplicable reason, or
  current mapping. Mapping and list editors highlight Finish after the first edit.
- Fixed a defect where the boolean **No** choice carried the same internal value as **Yes**, so a
  No answer could be recorded as true. The new `answering_no` regression test pins the behavior.
- Added a real PTY Rossian session test covering duty selection, contextual descriptions, degree
  mappings, answer revision, and case/report saving; the existing Kantian PTY test remains.

### Compatibility

- The public Python API, the 28 canonical engines, the mathematical computation core, the keyed and
  complete case formats, the `evaluation-report`, comparison, sweep, batch, and audit documents,
  and the CLI exit-code conventions are preserved.
- `compare` treats a saved interactive case as declaring a profile, so cases authored with different
  interactive engine selections are not silently grouped together.

### Publication

- **Source revision:** `25831f083028b64f7fb93452e82b5295392bff99` (merge of PR #51).
- **Tag:** annotated `v0.8.1`, tag object `0f4b0f88c58ad21dd2a0d01a486e5d063d90678b`.
- **GitHub Release:** immutable, published 2026-12-10; release workflow run
  [48570742510](https://github.com/mthomason/ObjectiveMorality/actions/runs/48570742510).
- **Artifacts:** wheel `objective_morality-0.8.1-py3-none-any.whl` (665,530 bytes, SHA-256
  `2e00e3f1025bec7d9b8e059af99cf20b01d14e637491bd006b2dc5a3dea75f85`); sdist
  `objective_morality-0.8.1.tar.gz` (863,177 bytes, SHA-256
  `af60fa4a0ace87f21e79be5ac3ea25ee5a343607e941a8c5f49a9e8baf604098`); `SHA256SUMS` SHA-256
  `1fa70afb9766815feecbc644b5212f6471522a1b6a04c88d48eed4f9e7f53613`.
- **TestPyPI:** published through the protected `testpypi` environment; run
  [48571795670](https://github.com/mthomason/ObjectiveMorality/actions/runs/48571795670).
- **PyPI:** published through the protected `pypi` environment; run
  [48572446161](https://github.com/mthomason/ObjectiveMorality/actions/runs/48572446161).
- **Fresh installs:** the standard wheel installs with no dependencies; the interactive extra
  installs Questionary 2.1.1 and its two dependencies. A real PTY Rossian session from the
  published PyPI and Homebrew installations selected duties, showed the contextual definitions,
  set both degree mappings, revised a degree, and saved a case and report.
- **Homebrew:** tap commit `5856b37`; the formula installs the verified sdist plus `questionary`,
  `prompt-toolkit`, and `wcwidth` resources. `brew audit --strict`, install from source, a clean
  install, and `brew test` passed. The MAD Designer cask is unchanged.
- **Publication switches:** `PYPI_PUBLISH_ENABLED` and `TESTPYPI_PUBLISH_ENABLED` returned to
  `false` after publication.
- **Documentation:** the root is promoted to `v0.8.1`, `/0.8.1/` is the duplicate canonical
  archive, and `/0.8/` becomes self-canonical. English, Simplified Chinese, and Spanish pages are
  promoted from the release tag with a publication overlay.

## 0.8.0 — The Philosophers Strike Back — 2026-12-10

**Published 2026-12-10.** Objective Morality 0.8.0 is available from the immutable
[GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.8.0), TestPyPI, and
PyPI, and from the verified Homebrew formula in `mthomason/homebrew-tap`. The GitHub Release, both
package indexes, and the original artifacts carry the same SHA-256 digests: wheel
`c72171a6b237ef0ab6591adbb7c8f7cccf3d08da5a5607d542ec7446881b9e16`; sdist
`028a4f09605885d9f63804fe127fda74944707dbaee922225c92e2bde457fd53`. Publication did not change
the source or engine revision described below.

### Release summary

- 0.8.0 replaces the eight-engine default with one canonical registry of twenty-eight engines:
  the corrected eight classical engines and twenty expansion traditions, each with a declared
  interpretation, contract, execution explanation, sources, and limitations.
- The keyed `objective-morality-case` document is the primary input. Exact, constrained, and
  inapplicable premises are distinct, and an absent premise is unknown rather than a default.
- Every canonical engine publishes a case-specific execution explanation, and twenty-two provide
  a completion-checked `partial_judgment` hook. A determined engine may still return a
  non-determinate judgment; that outcome is counted separately from a moral verdict.
- The `evaluation-report` has summary, standard (default), and verbose presentation levels over
  one authoritative report; JSON is complete and independent of detail.
- The case library reconstructs the historical cases as keyed documents and adds fourteen
  source-grounded cases. The 0.7-era gallery remains a frozen historical record.
- Five explicitly labelled experimental finite-domain presets are available through
  `morals analyze --preset research` for the Aristotelian, Buddhist, Kantian, Nietzschean, and
  Rawlsian contracts.
- The 0.7 mathematical computation core is preserved. No canonical engine currently has an
  audited symbolic fragment, so every symbolic request returns an explicit `UNSUPPORTED` result.
  General symbolic analysis is not available, and this release does not claim it.
- The philosophical readings are internally reviewed and traceable to sources. They have not
  received external academic peer review and are not a claim of universal philosophical
  correctness.

### Added

- The canonical 0.8 registry: 28 engines, one implementation per tradition, in public
  profile order. The corrected eight classical engines and twenty expansion traditions
  are registered in `morals/philosophy/canonical.py`.
- The keyed `objective-morality-case` document as the canonical input, with exact,
  constrained, and inapplicable premise entries; absence means unknown, never a default.
- `EvaluationReport` and its versioned `evaluation-report` text, Markdown, and JSON forms.
- Keyed comparison, sweep, batch, and audit adapters with per-engine status and explicit
  determined/undetermined outcomes.
- A curated keyed case library in `morals/data/cases_v2/`, including multi-tradition
  trolley, incomplete, inapplicable, coercive-agreement, conflict, and
  insufficient-information cases.
- Research pages, dossiers, source records, and independent critique records for the
  expansion traditions.

### Changed

- The default CLI and public evaluation path now evaluate the canonical profile through
  the single `run_case` core. The demo compares the keyed trolley pair through 13
  selected traditions instead of the retired nine-case complete-context demo.
- The Ethics of Care, Buddhist, Rawlsian, Kantian, Aristotelian, Stoic, Rossian,
  Contractualist, Confucian, Ubuntu, Nietzschean, Natural Law, Utilitarian, and Mohist
  rules were corrected after independent review. Their changed verdicts, premises, and
  limitations are recorded in the research pages and dossiers.
- **Rawlsian fair value.** The Rawlsian contract is version 4 and reads five premises.
  `rawlsian.fair_value_of_political_liberties` separates the equal political liberties from
  their fair value; a scheme whose political influence tracks private wealth now returns the
  distinct first-principle verdict `VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES`. The change
  follows the revised edition of *A Theory of Justice* (1999), preface pp. xi-xv and §36
  pp. 197-198. The difference-principle limitation now states that Rawls presents it as a
  principle of reciprocity in a property-owning democracy or liberal socialist regime.
- **Discourse compromise.** The Discourse Ethics contract is version 4. `Acceptability`
  gains `ALL_ACCEPT_COMPROMISE`: when every affected person accepts a fair balance of
  particular interests but no common interest is established, the engine returns
  `JUSTIFICATION_UNDERDETERMINED`, not `DISCURSIVELY_JUSTIFIED`. The change follows
  *Moral Consciousness and Communicative Action* (1990), pp. 72-73, where Habermas
  distinguishes a practical discourse about a common interest from a compromise.
- **Ethics of Care confirmation.** Gilligan's *In a Different Voice* was inspected in full.
  It confirms the engine's relational, non-aggregative core and its universal condemnation of
  exploitation and hurt. It also states that mature care includes the carer among those not
  to hurt. The engine records the carer's impact but cannot distinguish chosen cost from
  basic harm, so this remains a declared limitation rather than a rule change.
- The published v1 gallery file is retained as a frozen 0.7-era historical record; it is
  not regenerated under the 0.8 rules. The keyed case library is the current evaluation
  surface.
- The audited symbolic manifest set is empty. No canonical engine matches the audited
  fragment, so symbolic requests return an honest `UNSUPPORTED`.
- Five explicitly labelled experimental research presets are restored for the corrected
  Aristotelian, Buddhist, Kantian, Nietzschean, and Rawlsian contracts. A preset is never
  selected implicitly; callers pass `--preset research`, the document records the
  `experimental_preset` strategy and its provenance note, and an engine without a preset
  still requires an explicit finite declaration or returns `UNSUPPORTED`.
- The judgment envelope: every decision carries a `JudgmentStatus` (`determinate`,
  `inapplicable`, `insufficient_information`, `conflict`, or `undetermined`), and a
  determined engine may publish a non-determinate judgment. Determinate-only projection
  groups, comparison comparability, sweep transitions, batch distributions, and
  `--require-determined` all use the judgment status, not merely the presence of a
  verdict.
- `EngineAssessment` with a stable branch id, case-specific explanation, decisive and
  considered premises, sources, and limitations; all 28 canonical engines publish
  execution-derived explanations, and 22 engines have a defensible `partial_judgment`
  hook. Partial hooks are completion-checked: a partial verdict must equal the full rule
  on every typed completion of its missing premises.
- `EvaluationReport` schema 2 with `summary`, `standard` (default), and `verbose` text and
  Markdown levels (`full` is an alias for verbose), a complete JSON document independent
  of detail, per-engine judgment status and execution path, and judgment-status counts.
- Fifteen 0.7 historical cases reconstructed as keyed documents, and a
  `case-reconstruction` page that marks them as hypothetical reconstructions rather than
  original evidence. The `suicide` reconstruction remains nonpublic.
- Fourteen 0.8 source-grounded cases across medical, professional, environmental,
  technology, religious, institutional, and privacy categories, with a controlled
  Rights pair, a Care counterexample, a genuine conflict, incomplete and inapplicable
  documents, and a combined-library test that every canonical engine reaches a
  determinate judgment somewhere. All new case facts are stipulated; the page separates
  stipulation from the interpretive sources in each contract.
- Representative text, Markdown, and JSON outputs for every detail level and for
  inapplicable, incomplete, conflict, and partial-basis outcomes, checked in under
  `docs/research/reports/`.
- Keyed document schemas: comparison, sweep, batch, and keyed audit are version 4;
  profile result is version 2. The added fields are judgment status, outcome, partial
  basis, branch, explanation, decisive and considered premises, sources, and
  limitations. A version-3 keyed record is rejected rather than compared with a
  different entry shape; regenerate records under the current schema.
- Rights-based: a priority rule that selects an infringed right now returns
  `RIGHTS_PRIORITIZED` (still an infringement) and never `RIGHTS_RESPECTED`; legal
  authorization alone does not defeat a claim-right or protected liberty.
- Buddhist: `buddhist.act_intention` separates a deliberate harmful or
  precept-breaking act from a foreseen side effect. `DELIBERATE` with harm or a breach
  is `UNSKILLFUL`; `FORESEEN_SIDE_EFFECT` remains `MIXED`; an unreported root or
  act-intention is `UNDETERMINED`.
- Divine Command: a non-binding branch now reports the supplied prior status
  (`WRONG`, `OBLIGATORY`, or `SUPEREROGATORY`) instead of discarding it.
- Ethics of Care: a responsive act that serves some cared-for persons while
  established non-service harms another is `NEUTRAL`, not `CARING`.
- Islamic: `RevealedRuling` and `EpistemicStrength` replace the combined text status; a
  probable ruling is `OBLIGATORY`/`FORBIDDEN` with a ẓannī marker, and an opposing
  reason is a limitation, not an interpretive conflict.
- Jewish: a commanded act assessed to harm either perfection returns `CONFLICT`; the
  body/soul rank is encoded in the verdict.
- Existentialist: the Kierkegaardian sphere report is no longer a required contract
  premise, so a complete Sartrean case is not made undetermined by it.
- Capabilities: `INCOMPARABLE` is a separate insufficient-information finding; a known
  below-threshold capability or unjustified choice restriction is decisive before the
  completeness gate; `partial_judgment` requires a known affected population.
- Discourse Ethics: a generalizable rejection is distinguished from a bare or
  non-generalizable one; `consequences_preferred` makes the comparative clause
  decisive; a defect in the discourse conditions is reported as an unmet test, not as
  an unjustified norm.
- Epicurean: detection risk is explicit; secret injustice without detection or fear is
  `UNJUST_BUT_SECURE` rather than categorically unchoiceworthy.
- Kantian: `IMPERMISSIBLE_IMPERFECT_DUTY` projects to `NEUTRAL` and is described as a
  maxim-level failure, while a perfect-duty prohibition remains act-level `BAD`.
- Utilitarian: a supplied better alternative is `SUBOPTIMAL` even when the comparison is
  incomplete, provided the value theory and aggregation rule are supplied and supported.
- Rawlsian: an opportunity violation is a partial basis only when equal basic liberties
  are supplied `True`; otherwise an unassessed lexically prior violation could change
  the verdict, so the case stays undetermined.
- Confucian: `confucian.public_duty` makes the care order role-relative, so a magistrate
  who favors kin can be reported as `PUBLIC_DUTY_VIOLATED`.
- Mohist: `mohist.no_group_harmed` is the distribution check on the aggregate; a gain
  that leaves a group worse off is `GROUP_HARM`, not benefit to all.

### Breaking changes

See [Migrating from 0.7 to 0.8](docs/design/0.8-migration.md) for the caller-facing migration procedure and the document-version table.

- The complete-context `MoralContext` path is historical, not the primary evaluation
  path. `run_engines` and the version-1 comparison/sweep/batch adapters raise for a
  corrected engine whose keyed premises the context cannot supply; they never receive a
  default verdict.
- The duplicate first-pass engine classes were removed. The published names
  (`KantianEngine`, `AristotelianEngine`, `RossianEngine`, `NietzscheanEngine`,
  `RawlsianEngine`, `EthicsOfCareEngineBasic`) are aliases to the one canonical class.
- The CLI `run` document is now `evaluation-report` schema version 2; the keyed
  comparison, sweep, batch, and audit documents are schema version 4, and the
  profile-result document is schema version 2. Historical v1/v2 replay is marked
  `historical` and does not claim to reproduce an implementation that no longer exists.
- The `rawlsian` engine ID is retained for compatibility; its implementation is now the
  institutional justice-as-fairness rule. Its contract version is 4: a fifth premise,
  `rawlsian.fair_value_of_political_liberties`, is required for a full evaluation, and the
  new verdict member `VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES` is reachable. A Rawlsian
  case written for version 3 is incomplete until the premise is supplied.
- The Discourse Ethics contract version is 4: `Acceptability` gains the member
  `ALL_ACCEPT_COMPROMISE`. Existing values remain valid; a caller that exhaustively matches
  every enum member must handle the new one.

### Fixed

- Contractualist: the alternative complaint maximum is taken over everyone affected by
  the alternative, not only over people with standing against the assessed principle.
- Ethics of Care: explicit `EXPLOITS` is decisive; a global relational-harm label is not
  attributed to particular cared-for persons in multi-relation cases; unknown
  information is reported as `INSUFFICIENT_INFORMATION`, not as neutral.
- Buddhist: `NONE` is an affirmative finding; `NOT_REPORTED` yields a determined
  `UNDETERMINED` result; the verdict-inert brahmavihāra binding was removed.
- Kantian: the core projection reports action status, not motive/worth.
- Aristotelian: coercion is a separate premise and no longer produces a continence label.
- Stoic: `RIGHT_ACTION` requires perfect understanding; a non-sage's fitting act is
  `APPROPRIATE_ACTION`.
- Rossian: unsourced cross-duty degree conditions were removed; `NOT_OVERRIDDEN` is
  described as prima facie, with required-vs-permitted explanation.
- Confucian: care-order has a not-at-issue member; equal care is a failure only in a
  genuine kin/non-kin conflict.
- Ubuntu: material flourishing harm is reported, not erased as relational idleness.
- Nietzschean: rank order is reported evidence, not a type-flip.
- Natural Law: the minimization condition is labelled post-classical; `LICIT_SIDE_EFFECT`
  projects to `NEUTRAL`.
- Utilitarian: unsupported value theories and aggregation rules are undetermined; a sole
  feasible act is `TRIVIALLY_OPTIMAL`, not a claim of good consequences.
- Mohist: the first-two-standards veto and the declared graded-care reading are stated
  accurately.
- The documentation deployment names its Pages artifact for the workflow run and attempt, and waits
  for the current attempt's artifact to become visible before deploying. This prevents transient
  "No artifacts named github-pages" failures and duplicate-artifact failures when a failed job is
  rerun. Historical workflow runs and artifacts remain the audit record.

### Documentation

- The 0.8 documentation covers the canonical 28-engine profile, the keyed case document, the
  evaluation report and its detail levels, execution explanations, judgment status, partial
  judgments, the case library, the experimental research presets, and the 0.7-to-0.8 migration.
  Generated examples and inventories are refreshed with the release.
- The post-release 0.7.0 maintenance record remains in this changelog: it records the verified
  publication evidence, updates the release-status documentation in English, Simplified Chinese,
  and Spanish, and promoted the versioned documentation root to 0.7.0 with a `/0.7/` archive.

## 0.7.0 — 2026-12-09

**Published 2026-12-09.** The GitHub Release, TestPyPI, and PyPI serve the same verified artifacts;
publication did not change the source, engine revision, or documented behavior.

### Release summary

- 0.7.0 adds the separate sufficiency product surface: the additive public analysis API,
  `morals analyze`, the versioned sufficiency document and input families, relevance, reasons,
  acquisition, symbolic proofs, selected-profile determination, measured resource defaults, and
  localized documentation.
- The package requires Python 3.11 or later and has no runtime dependencies.
- The engine revision, philosophical rules, bundled cases, bundled verdicts, premise contract,
  public case catalog, and existing versioned document families are unchanged.

### Added

- The additive public sufficiency API: `analyze_sufficiency`, frozen result records, the
  `"document": "sufficiency"` / schema `"1"` document, and curated lazy root exports.
- `morals analyze` with explicit finite domains or research presets, versioned domain/prior/cost
  input documents, budget overrides, text/Markdown/JSON output, soft/hard termination exit codes,
  and `--require-determined` over finite or qualifying symbolic evidence.
- Relevance, established and hypothetical reason families, foil-excluding cubes, permissive sets,
  model-free minimax, explicit-model expected cost, audited symbolic proofs, and selected-profile
  determination as separate evidence sections.
- One cumulative resource ledger per analysis call; conservative acquisition preflights; exact
  single-snapshot validation and reuse for built-in and custom priors/cost models.
- Strict determination rejects symbolic-only certification when an exact assessment is outside the
  declared finite domain or the assessment/declaration intersection is empty, while preserving
  valid symbolic-only determination for a merely unbounded finite domain.
- Real benchmark workloads, measured shared-ledger defaults, and machine-labelled CPython 3.13.9
  and 3.15.2 baselines. The correlated-prior memory gate exceeded the approved 4 MiB peak and
  2 MiB incremental ceilings on both interpreters, so correlated priors are deferred to 0.8; the
  class remains internal and the CLI rejects a correlated prior document.
- Runnable analysis and CLI examples, an analyze guide in English/Chinese/Spanish, an
  English-only analysis-semantics page, the 0.7 acceptance checklist, and updated
  reference/roadmap/research/developer docs.
- Human-readable analysis reports now open with an evidence-derived conclusion that states
  established verdicts, determination status, remaining uncertainty, the next known question, and
  the strict-determination result before the detailed mathematical evidence. Markdown adds a
  summary table.
- The sufficiency JSON document records `strict_determination` from the authoritative per-engine
  API result.
- Permissive sets are documented as a Python API capability with a runnable example; the CLI does
  not add a permissive option. Factorized-prior compatibility with the effective assessment domain
  is documented.
- CLI analyze help and foil errors list the available verdict values, and engine-selection errors
  include display names.

### Changed

- Documentation is versioned. The site root serves the latest stable release, `/dev/` serves
  unreleased development documentation, and each published release keeps an archive. A version
  selector keeps the current page and language when it exists in the destination version and falls
  back to that version's localized home otherwise.
- `/dev/` is `noindex,follow` and excluded from the sitemap. The archive matching the latest stable
  release uses root-pointing canonical URLs; older archives keep self-canonical URLs.
- Historical milestones are recorded as annotated `milestone-0.1.0` through `milestone-0.4.0`
  tags. They are not releases and publish no packages.
- `RELEASING.md` records the 0.6.0 publication verification, the Trusted Publisher environment
  restriction, the versioned-documentation procedure, and the Pages cutover and rollback steps.

### Fixed

- The documentation version selector now sits in the footer instead of the header. It no longer
  inherits the site-wide content-disclosure card styling, which added header height and shifted the
  page downward while the menu was open. The footer selector reads as a footer link and opens
  upward.
- The versioned header uses its stacked layout between 901 and 1199 pixels instead of squeezing the
  brand and overflowing in longer translations.
- Human-readable analysis reports no longer repeat the final cumulative ledger under every engine;
  the top-level budget section and the machine-readable per-engine budget snapshots remain.
- The finite status line, acquisition block, and documentation now distinguish finite-domain
  construction and acquisition-search completion from a moral-verdict determination.

## 0.6.0 — 2026-12-08

### Release summary

- 0.6.0 is the first release with the premise-architecture implementation: 18 versioned premise
  definitions, eight immutable engine contracts, typed premise views, assessment documents,
  `AssessedCase`, selected profiles, determined and undetermined decisions, versioned
  profile-result documents, selected research adapters, and selected-profile audit replay.
- The package requires Python 3.11 or later and has no runtime dependencies. The 0.5.0 artifacts
  remain available with their historical Python 3.9 compatibility metadata.
- All philosophical decision rules and all 120 bundled verdicts are unchanged. Existing version-1
  document shapes and the v0.5.0 audit fixture are preserved.
- The dedicated performance review, independent agent screening, correction verification, and
  maintainer hands-on testing are recorded below. 0.6.0 was tagged and published on 2026-12-08.

### Acceptance and verification record

- **Maintainer hands-on testing:** completed and explicitly reported by the maintainer on
  2026-12-08. This was the maintainer's personal testing against the reviewed implementation, not
  an agent-executed session. The maintainer continues to own final acceptance and release
  authorization.
- **Independent agent screening:** completed by a separate screening session against commit
  `77f2cd8`, which was not the maintainer's personal testing. The screening returned a conditional
  pass and confirmed one material comparison defect, two small runtime/presentation defects, and
  one stale research transcript. Its report and session transcript were preserved unchanged.
- **Correction verification:** completed against the corrected commit `f5be5ca`, including a fresh
  isolated installation, the affected screening experiments, an equivalent comparison
  consistency cross-check, historical semantic replay, the full local suite, distribution
  verification, and remote CI.
- **Dedicated performance review:** completed on 2026-12-07. The warm full-profile workload is
  within the approved 2x budget; the report is
  `research/benchmarks/2026-12-07-performance-review.md`.
- **Release authorization:** tagging and publication were authorized by the maintainer and
  completed on 2026-12-08.

### Publication

- `v0.6.0` is an immutable GitHub Release whose peeled commit is `b47e33d` on `main`. Its wheel,
  sdist, and `SHA256SUMS` digests match the artifacts served by TestPyPI and PyPI:

  | Artifact | SHA-256 |
  | --- | --- |
  | `objective_morality-0.6.0-py3-none-any.whl` | `a59be0d25021a8c8f5591c9729a5175611b7dcd8fbf133fd7f424763a3d74f21` |
  | `objective_morality-0.6.0.tar.gz` | `0f7a7cdc073dcc72322e67206073ecf7e0ec1c9f4e007f5b67ca9e0023a2b80e` |

- Build provenance verifies against `release.yml`, ref `refs/tags/v0.6.0`, and source digest
  `b47e33d`. The immutable-release attestation verifies with `gh release verify`.

### 0.6 prerequisites

#### Changed

- The minimum supported Python version is now 3.11. Python 3.9 and 3.10 are end of life; the
  published 0.5.0 artifacts remain available with their historical compatibility metadata. The
  engine has no runtime dependencies on any supported version.
- CI verifies Python 3.11, 3.12, 3.13, 3.14, and 3.15, with a non-blocking experimental 3.16 job.
- Packaging, typing configuration, syntax checks, release verification, documentation, and
  translations follow the new minimum.

#### Added

- The approved 0.6 premise-architecture specification is tracked at
  `docs/design/premise-architecture.md`.
- A reproducible benchmark harness at `scripts/benchmark.py` and a recorded baseline under
  `research/benchmarks/`. The harness reports environment metadata, median timings, and distinct
  memory measurements; it is not a CI gate.

#### Unchanged

- The engine rules, verdicts, bundled case contents, JSON formats, public API, and audit-record
  format. This prerequisite does not bump the package version or publish a distribution.

### 0.6 contract and assessment foundation

#### Added

- `PremiseDefinition` and typed value descriptors (integer, boolean, text, enum, list, mapping),
  with the 18 current premise definitions and their stable compatibility signatures.
- `EngineContract`, `PremiseBinding`, `ProfileContract`, and `compose_engine_contracts` for the
  eight canonical engine contracts and custom contracts.
- `AssessedCase` and `Assessment`, including exact, constrained, inapplicable, and unknown-by-absence
  semantics; `IntegerRange` and `ValueSet` constraints; deep immutability; and validation against
  premise domains.
- The versioned assessment document (`format: "objective-morality-assessment"`, version 1), a schema
  generated from the definitions, dependency-free validation, and document round trips.
- Public documentation at `docs/premise-contracts.md` and a runnable example.
- Contract and assessment workloads in `scripts/benchmark.py`.

#### Changed

- The engine source revision changes because the contract and assessment modules are hashed. The
  saved audit record, generated research outputs, and the example revision pin were regenerated.
  The historical 0.5.0 revision remains `46bc6bff…`; the current tree prints a different revision
  while the engine rules and verdicts are unchanged.

#### Unchanged

- The eight engines still evaluate `MoralContext`. The engine rules, verdicts, bundled case
  contents, complete-case input and result formats, and audit-record format are unchanged. This
  milestone does not implement engine selection, native assessed-case execution, or sufficiency, and
  it does not bump the package version.

### 0.6 typed premise views

#### Added

- A frozen, engine-specific premise view for each of the eight traditions, containing only the
  leaves that engine reads.
- `MoralEngine.evaluate_case(action, premises)` as the authoritative decision-rule method, with the
  inherited `evaluate(action, context)` as the complete-context compatibility path over the same
  rule.
- `EngineContract.premise_type` and `EngineContract.premise_from_context`, which project the bound
  leaves directly from a `MoralContext`, validate them against their definitions, and freeze
  collections without building an `AssessedCase`.
- Tests for contract/view field agreement, field types, static AST read sets, recording-view reads,
  a verdict-changing toggle per binding, collection isolation, the mutated-collection validation
  boundary, and the Utilitarian truncation boundary.
- Typed-view projection and decision-rule workloads in `scripts/benchmark.py`.

#### Changed

- The engine source revision changes because the philosophy modules changed. The saved audit record,
  generated research outputs, and the example revision pin were regenerated.
- Complete-context projection validates the bound leaves. A `MoralContext` whose frozen dataclass
  still holds a mutated nested collection now raises a premise-specific `ValueError` instead of
  passing an invalid value into a rule.

#### Unchanged

- The eight engine rules, verdicts, bundled case contents, complete-case input and result formats,
  CLI behavior, comparison/sweep/batch documents, and audit-record format. This milestone does not
  implement engine selection, native assessed-case execution, or sufficiency, and it does not bump
  the package version.

### 0.6 engine selection core

#### Added

- An immutable default engine registry with canonical registration descriptors, stable engine IDs,
  display names, implementation IDs, and per-runner engine instances.
- `MoralEngineRunner.select`, which accepts IDs or exact display names, deduplicates repeats,
  preserves registry order, and validates atomically. Empty, unknown, ambiguous, duplicate, and
  contract-conflicting selections are rejected.
- `MoralEngineRunner.run_case` and `ProfileResult` with status-aware `EngineDecision` values.
  Undetermined decisions carry the missing, constrained, or inapplicable premise keys; no verdict is
  invented. `run_engines` is now a complete-case adapter over the same core.
- A lightweight `CompleteContextCase` source that reads, validates, and freezes only the leaves an
  evaluation needs, caches them for that evaluation, and is rebuilt for every run.
- Scoped consistency checks with declared engine and premise dependencies, structured
  `ConsistencyScope`, `ConsistencyNote`, and `SkippedCheck` records, and checked premises exposed
  through the case source.
- Status-aware public names: `EngineRegistration`, `DEFAULT_ENGINE_REGISTRY`,
  `default_engine_registrations`, `EngineDecision`, `DecisionStatus`, `ProfileResult`,
  `ConsistencyNote`, `ConsistencyScope`, `SkippedCheck`, `Readiness`, `EngineVerdictError`, and the
  selection error classes.
- All canonical IDs and display names are reserved for every runner, including the legacy
  registration path and custom registries that omit the canonical engine.
- `EngineVerdictError` enforces each engine's declared verdict type. An engine returning `None` or
  another tradition's verdict enum is an implementation error, never an undetermined decision. The
  legacy adapter accepts any `PhilosophicalMoralValue` but not `None`.
- `ProfileResult` records the case `label` and the `action` passed to the engines separately.
- Consistency checks record `premise_incompatible` when a case's definition for an extra premise
  does not match the definition the check expects; a matching key alone is not semantic
  compatibility.
- A dedicated performance review is recorded as a required engagement before 0.6.0 acceptance and
  publication.

#### Changed

- A one-engine or other strict subset now runs without the old consistency-check `KeyError`. Checks
  whose engines are not selected are recorded as skipped.
- The Rossian uncertainty check counts only the eight canonical engines, ignores custom extras, and
  describes its result as an observation rather than proof of consensus.
- `consistency_log` is replaced at the start of each evaluation. Findings no longer accumulate
  across cases run through one runner.
- Complete-case evaluation validates and freezes every leaf it reads, so a mutated nested collection
  in a frozen `MoralContext` raises a premise-specific error instead of entering a rule. A new
  snapshot is taken for each run; changed context values are observed on the next run. The snapshot
  is lazy per premise, not atomic for the whole context; values already read are reused by
  `to_context` and `readiness`, while an unread premise can observe a mutation during the same run.
- Custom engines that declare a contract must implement `evaluate_case`; legacy engines that
  implement only `evaluate` are adapted conservatively over all 18 complete-case leaves. A custom
  engine cannot reuse a canonical ID or display name.

#### Unchanged

- The eight engine rules, verdicts, bundled cases, complete-case input and result formats, existing
  CLI commands, comparison/sweep/batch documents, and guardrail behavior. This milestone does not
  add the profile result document, new CLI commands, sufficiency, or adaptive acquisition, and it
  does not bump the package version.

### 0.6 partial assessments and profile results

#### Added

- `build_profile_result_document(result)` and `PROFILE_RESULT_SCHEMA_VERSION`: a versioned
  `"document": "profile-result"` family carrying the action, case label, effective assessment,
  per-engine readiness, selected identities and registry order, contract versions, implementation
  IDs, canonical flags, premise-definition identities and interpretations, determined and
  undetermined decisions, consistency notes, and skipped checks with reasons.
- `validate_assessment_for(document, engine_ids, contracts=...)`, which validates an assessment
  document and reports each selected engine's readiness without requiring unrelated premises.
- `ProfileResult.registrations`, so a document can name implementation identities without global
  state.
- `build_assessment_schema`, `load_assessment_document`, and `validate_assessment_document` accept a
  `ProfileContract` as the definition source, combining built-in and selected custom definitions
  under one compatibility policy: a compatible redefinition is accepted, and an incompatible
  redefinition of a built-in key is rejected consistently.
- `validate_assessment_for` uses the same identity-resolution, deduplication, ordering, and
  conflict semantics as `MoralEngineRunner.select`.
- Profile-result documents record the actual definition identity for every assessed premise,
  including consistency-only premises; the definitions each consistency check expects; and the
  custom definitions and implementations a caller must supply for reproduction.
- Benchmark workloads for profile-result document construction and selected-profile validation.

#### Changed

- `build_result_document` rejects a result set that is not the canonical eight-engine profile; a
  selected or custom profile uses the profile-result family. The complete result shape is unchanged.
- The profile-result engine block labels the global source revision as covering built-in engine
  source files only and records `revision_authentication: false`. It identifies source; it is not a
  signature or authentication. Custom entries are marked `canonical: false` and
  `revision_covered: false`.
- `ProfileResult` requires registration contracts to match the composed profile contracts, not
  merely the engine IDs, and requires every determined decision to match its contract's verdict
  type.
- `engine_revision()` is cached for the process with an explicit `cache_clear()` for tools that edit
  source in place.

#### Unchanged

- The eight engine rules, verdicts, bundled cases, complete-case input and result formats, CLI
  commands, comparison/sweep/batch documents, audit format, and guardrail policy. This milestone does
  not add CLI engine selection, audit-profile redesign, sufficiency, or adaptive acquisition, and it
  does not bump the package version.

### 0.6 CLI and discovery

#### Added

- `morals requirements`, showing the selected profile's premise keys, types, domains, semantic
  descriptions, versions, definition identities, owners, required-by sets, and engine-specific
  interpretations. Shared premises are deduplicated by profile composition, and premises used only
  by available consistency checks are separated from engine requirements.
- Repeatable or comma-separated `--engine` selection on `morals run` and `morals validate`.
- Assessment-document support in `run` and `validate`, with explicit family detection by `format`
  and `version`. A malformed, unsupported, or unidentified assessment is an error, never a silent
  fallback to complete-case parsing.
- Profile-result output for selected and partial runs in text, JSON, and Markdown, clearly
  separating determined verdicts from undetermined decisions, unresolved premises, consistency
  findings, and skipped checks.
- Readiness reporting in `validate`, distinguishing structural validity from per-engine readiness.
- `run --require-determined`, which writes the unchanged result but exits 1 when any selected
  engine is undetermined. The default remains exit 0 for a valid partial evaluation.
- Registry-derived `engines` metadata: stable IDs, names, contract versions, premise counts,
  implementation IDs, canonical flags, verdict values, and accurate implementation summaries.

#### Changed

- `morals engines` text and Markdown output adds ID, contract, and premise columns; JSON fields are
  additive. The hard-coded engine catalog was removed.
- `run` and `validate` exit 0 for a valid evaluation even when selected engines are undetermined;
  invalid input, unsupported document families, and unknown engines exit 1; usage errors exit 2.
- Engine discovery descriptions now state the implemented computational rule rather than the
  broader tradition. Rawlsian is a trust-sign test, Contractualist is a breach/trust proxy,
  Utilitarian names the discounted-utility fallback, and the other summaries are correspondingly
  narrowed. Philosophical decision behavior is unchanged.
- Profile-result Markdown includes the package version, engine source revision, revision scope and
  non-authentication status, premise-contract version, contract versions, and revision coverage.
- Text rendering builds no profile-result document; the structured document is constructed only
  for JSON and Markdown.
- Complete-case `run` without `--engine` keeps its existing complete result document and renderers.

#### Unchanged

- The eight engine rules, verdicts, bundled cases, complete-case input and result formats,
  comparison/sweep/batch documents, audit format, and guardrail policy. Selection-aware `compare`,
  `sweep`, `batch`, and audit replay remain milestone 6. This milestone does not add sufficiency or
  adaptive acquisition and does not bump the package version.

### 0.6 adapters and audit selection

#### Added

- Selected-profile support in the comparison, sweep, and batch adapters and in the
  `compare`, `sweep`, and `batch` commands. An explicit `engine_ids`/`--engine` selection emits a
  version-2 document that records the profile's engine IDs, contracts, implementations, canonical
  and revision-coverage flags, revision scope, authentication status, and premise-contract version.
- `build_comparison_document`, `build_sweep_document`, and `build_batch_document` accept an optional
  `engine_ids` sequence. Without it, their version-1 code path and document shape are unchanged.
- Scoped consistency information in selected comparison and sweep documents. Batch profile results
  retain their structured consistency scope.
- Selected-profile audit records: `build_audit_record(..., engine_ids=...)` writes schema version
  `"2"` with an `AuditProfile` identity block. Default records keep the version-1 shape with no
  `schema_version` or `profile` field.
- `ReplayReport` fields `profile_match`, `contract_identities_match`,
  `revision_metadata_matches`, `premise_contract_version_matches`, `metadata_match`,
  `metadata_drift`, `semantic_match`, `semantic_mismatch`, and `strict_match`. `all_match` remains the strict
  conjunction. Replay resolves exactly the recorded profile and raises a specific error when an
  engine is unavailable rather than substituting the canonical eight.
- `morals replay --allow-semantic-match`, which accepts matching verdicts, decision, recorded
  profile, and policy with package/revision/contract metadata drift and prints a warning to
  standard error. Strict matching remains the default.
- Constants `COMPARISON_SELECTION_SCHEMA_VERSION`, `SWEEP_SELECTION_SCHEMA_VERSION`,
  `BATCH_SELECTION_SCHEMA_VERSION`, and `AUDIT_SELECTED_SCHEMA_VERSION`.

#### Changed

- A selected comparison evaluates both sides under one profile. A selected sweep composes the
  profile once and builds a fresh assessed case per point. A selected batch composes the profile
  once, embeds a profile-result document per evaluated case, and computes distributions and
  agreement only over the selected engines.
- A one-engine batch is marked `single_engine: true`; its agreement counts are not presented as
  cross-tradition agreement. Undetermined selected engines are counted separately and excluded from
  distributions, never treated as `NEUTRAL`.
- `morals replay` and `scripts.replay_audit` remain strict by default. The script reports the
  profile, contract, metadata, semantic, and strict comparisons in addition to its existing fields.
- The provider's release policy is unchanged: selection changes which verdicts an audit records,
  not `decide_release`, and audit records remain complete-case.

#### Corrected after review

- Version-2 audit parsing requires `revision_scope`, `revision_authentication`,
  `premise_contract_version`, `profile.engine_ids`, and each engine's `revision_covered` with exact
  types. Missing or malformed fields are rejected instead of defaulting to current values.
- Replay distinguishes contract-version drift from an unavailable implementation. An unregistered
  engine, a recorded custom implementation, or a different implementation ID is unsupported and is
  never replaced with the canonical implementation. Only contract-version drift is metadata drift.
- Replay validates recorded premises with the strict case validator before conversion, so malformed
  inputs cannot become valid through permissive context defaults.
- A single-engine version-2 batch sets `cross_tradition_agreement_applicable` to `false`, uses
  `not_applicable_single_engine`, and reports no unanimity or grouping statistics while preserving
  its individual verdict and core distributions.
- Batch conversion and premise-validation errors are isolated per case in both the default and
  selected paths. Engine verdict-contract failures are not swallowed.
- Migration tests use the actual v0.5.0 audit fixture from tag `v0.5.0`, pinned by SHA-256, and
  verify strict failure, semantic reproduction, the opt-in warning, and semantic mismatch failure.

#### Unchanged

- The eight engine rules and all bundled verdicts. Version-1 comparison, sweep, batch, result,
  profile-result, and audit documents keep their shapes. This milestone does not add
  partial-assessment authorization, package-version changes, or publication.

### 0.6 documentation and acceptance

#### Added

- A 0.6 getting-started guide covering installation from a development checkout, engine discovery,
  requirements, one- and two-premise assessments, validation, selected profiles, determined and
  undetermined decisions, comparison, sweep, batch, research adapters, and historical audit replay
  in English, Simplified Chinese, and Spanish.
- Executable examples `getting_started.py`, `research_adapters.py`, and `audit_replay.py`, plus a
  rewritten typed-engine `add_framework.py` that defines a custom premise, typed view, contract,
  verdict type, rule, registration, and assessed-case evaluation.
- Generated engine and premise inventories from `DEFAULT_ENGINE_REGISTRY` and the composed profile.
- A maintainer acceptance checklist at `docs/0.6-acceptance.md` with exact commands and expected
  outcomes for the post-performance-review session.
- Installed-artifact verification now covers requirements, selected execution, minimal assessment
  validation, selected compare/sweep/batch, and strict versus historical semantic replay. The
  release procedure is reconciled with the twelve-command CLI and the unreleased 0.6.0 state.
- A localized getting-started page and an updated typed-engine guide in Chinese and Spanish, with
  preserved code identifiers, enum values, JSON keys, and executable output.

#### Changed

- The reference, CLI guide, premise-contract page, roadmap, TODO, research index, premise-sufficiency
  page, limitations, and audit guide now describe the implemented 0.6 architecture rather than
  planning it.
- English, Chinese, and Spanish navigation and generated examples link to the new workflow.
- The historical v0.5.0 audit record is included unchanged in the documentation examples and linked
  to the migration tests; its SHA-256 remains
  `5e41712d290bf46edadb21870d465aab0d81ee2d6adbecac05651645c48b4ba5`.

#### Unchanged

- Philosophical rules, verdicts, bundled cases, version-1 document shapes, and the single evaluation
  core. No package version bump or publication is included. The dedicated performance review remains
  a separate release gate.

### 0.6 performance engineering

#### Changed

- Complete canonical profiles use a precomputed execution plan: projection paths, readers, view
  argument indexes, and static consistency scope are prepared once per runner selection. The plan
  reads and freezes the current context on every run and is rebuilt when selection or registration
  changes.
- Canonical complete-case results are built directly from values without constructing an
  intermediate `EngineDecision`; the status-aware core remains authoritative for assessed cases and
  custom contracts.
- Assessed cases use a prepared plan and cache only their immutable exact values. Typed views are
  built by index instead of repeating readiness and definition scans for every engine.
- The default canonical profile composition is shared as an immutable value, and complete/assessed
  plans are built lazily on first use.
- Premise-definition compatibility and machine signatures are stored per immutable definition
  instead of in unbounded process-wide `lru_cache` entries.
- Verdict display fields are cached for the finite canonical verdict types; custom verdict types are
  recomputed and are not retained process-wide.
- Case validation reuses a read-only schema internally while `build_case_schema` still returns a
  fresh document.
- Comparison, sweep, and batch adapters reuse canonical runners within one document instead of
  constructing a runner per side, point, or case.
- Final review corrections preserve scalar subclass validation, current-run-only consistency
  logging on failure, validate-before-execute ordering, and custom-engine fallback; plan and verdict
  caches are bounded or restricted to canonical identities. Differential coverage now compares
  verdicts, consistency messages, and consistency scope on every bundled case and all 255 canonical
  subsets.

#### Performance

- Warm full-profile `trolley_switch`: 16.70 µs on CPython 3.13 and 15.89 µs on CPython 3.15, from
  38.74 / 37.43 µs. The 2× objective (18.7 / 17.44 µs) is met on the recorded primary workload.
- Representative `tell_a_lie`: 17.51 / 16.81 µs.
- Selected single-engine Rawlsian: 0.89 / 0.76 µs, from 5.62 / 5.09 µs.
- Selected three-engine profile: 2.50 / 2.38 µs, from 11.51 / 10.95 µs.
- Complete / selected comparison: 78.96 / 117.21 µs and 80.79 / 106.42 µs.
- Complete / selected 41-point sweep: 2.42 / 2.76 ms and 2.24 / 2.53 ms.
- Complete / selected 14-case batch: 378.58 / 972.29 µs and 383.17 / 1000.67 µs.
- Audit replay: 68.88 / 52.12 µs and 67.62 / 55.46 µs, with strict historical premise validation
  retained.

#### Unchanged

- Philosophical rules, verdicts, document versions, authorization policy, strict audit validation,
  public validation semantics, and custom-engine support. No package version bump or publication is
  included. Maintainer acceptance remains pending.

### 0.6 independent acceptance corrections

#### Fixed

- The version-1 comparison now snapshots each side's consistency notes at evaluation time. The
  default comparison previously returned a live reference to the runner's mutable log, so the
  second evaluation overwrote the first and could attribute a note to the wrong case.
- A runtime type diagnostic for an assessment value now uses one full field path instead of
  repeating the premise key. Integral floats remain rejected; validation was not relaxed.
- Profile-result Markdown output now ends with a newline, matching the other report formats.
- A wrong constraint kind, such as `integer_range` for a boolean premise, now names the constraint
  kind and value type instead of reporting only a required/unexpected field pair.
- `MoralContextManager` named-context operations now reject empty names, path separators, absolute
  paths, traversal, and existing symlink targets outside the configured data directory.
  `list_contexts` omits entries that fail the same check. Explicit-path serialization is unchanged.

#### Documentation and presentation

- The premise-sufficiency research page now derives its declared dependency table from engine
  contracts, retains the legacy AST observation as historical provenance, and distinguishes
  declared dependencies, observed syntax, and logical sufficiency. The incorrect claim that the AST
  probe expands method calls was removed.
- Profile-result documentation explains the structured `value_type` machine signature and its
  compatibility purpose. Batch documentation states the mixed-input ordering rule. Output
  documentation states the overwrite policy and how it differs from `new`.
- Human-readable evaluation output now labels the cross-engine grouping as a core verdict summary
  and states that verdicts apply the implemented rules to supplied premises rather than proving a
  tradition's philosophical claims. Replay text and Markdown output state that a match is not
  authentication and does not prove a record was never edited. Structured output remains
  machine-readable, and recorded quality strings are unchanged.

#### Verification

- Regression tests cover asymmetric comparison notes in both directions, different notes on both
  sides, default and selected comparison paths, text/JSON/Markdown rendering, the corrected
  diagnostics, Markdown newlines, substantive contract-to-page dependency inventory, and named
  context containment.
- The historical v0.5.0 audit fixture still reproduces semantically.
- No philosophical decision rule, bundled verdict, document version, or authorization policy
  changed. No package version bump, tag, release, or publication is included.

## 0.5.0 — first formal release

### Release

- Published to PyPI and TestPyPI from the immutable GitHub Release assets. The release, both
  indexes, and the original artifacts have the same SHA-256 digests:

  - `objective_morality-0.5.0-py3-none-any.whl` —
    `7ed2cf2aa0e3d421a84ef1c2ed6e33c711d86b235b40a918032b758182e0ea6d`
  - `objective_morality-0.5.0.tar.gz` —
    `de5fe7fd56870a144e1a083aff110239570326ddda687199000d16246320c3dc`

### Added

- `morals sweep`: vary one scalar premise across a tested domain and report each verdict,
  the observed transitions, and the stable runs, stating that stability is observed only
  within the tested values. Adds `SWEEP_SCHEMA_VERSION` and `build_sweep_document`.
- `morals batch`: evaluate a collection of cases and report descriptive verdict and core
  distributions, unanimity counts, and core groupings, including tied pluralities without
  choosing a winner. Adds `BATCH_SCHEMA_VERSION` and `build_batch_document`.
- Both capabilities are available from the Python API and the command-line interface.
- `CHANGELOG.md` and `RELEASING.md` (versioning policy and maintainer release procedure).
- `.github/workflows/release.yml`, which builds and verifies the wheel and source
  distribution once, installs the same artifacts on Python 3.9 and 3.13, attests build
  provenance, and creates the GitHub Release as a draft before publishing it.
- `.github/workflows/publish.yml`, a deferred publication workflow that verifies an existing
  GitHub Release's assets and publishes them separately to PyPI or TestPyPI without
  rebuilding or moving the tag.
- `scripts/check_release.py`, which validates the release version and inspects the built
  artifacts and their dependency metadata, and `scripts/select_unpublished.py`, which
  selects only distributions the target index does not already have.
- A `build` optional dependency extra (`build`, `twine`, `packaging`) for reproducing the
  release build.

### Changed

- The current source tree ships only the MIT `LICENSE`; `pyproject.toml` declares
  `license-files = ["LICENSE"]`, and the wheel and sdist carry unambiguous MIT metadata.
  Earlier revisions, through commit
  [`26b824a`](https://github.com/mthomason/ObjectiveMorality/blob/26b824a42cd8cf14f9b54a8595b701c71b0263f0/LICENSE),
  remain dedicated to the public domain under the Unlicense. That grant is preserved in Git
  history and is not revoked.
- The version tests compare `morals.__version__` with `pyproject.toml` instead of pinning a
  literal, so a release bump touches only the two version declarations.

### Unchanged

- The engine rules, verdicts, bundled case contents, input format, result format, and audit
  records.

## 0.4.0 — development milestone, never tagged or published

### Added

- `morals new`: write a valid, editable case template or export a bundled case, with
  overwrite protection.
- `morals compare`: evaluate two cases and report premise differences, side-by-side
  verdicts, verdict and core-value changes, and consistency notes. Adds
  `COMPARISON_SCHEMA_VERSION`.

### Fixed

- JSON parsing reports an oversized integer literal as a clean error instead of a traceback.
- Output-producing commands refuse to overwrite a case shipped with the package.

## 0.3.0 — development milestone, never tagged or published

### Added

- A one-shot command-line interface with `demo`, `run`, `validate`, `schema`, `replay`,
  `engines`, and `cases`.
- The 15 bundled cases moved into the package at `morals/data/cases/`, so they ship with
  the wheel and load without a checkout. `moral_data/` became a writable runtime directory.

### Changed

- Bare `morals` prints help instead of running the demo; use `morals demo` for the nine
  demonstration cases. The console script changed from `morals.cli.demo:main` to
  `morals.cli.main:main`.

## 0.2.0 — development milestone, never tagged or published

### Changed

- The `morals` package was split into the `philosophy/`, `application/`, `adapters/`, and
  `cli/` layers, with dependencies pointing inward.
- `morals/_version.py` was added and the runtime version became importable as
  `morals.__version__`.

### Removed

- `MoralContext.to_json` and `MoralContext.from_json` (breaking). Use `context_to_json` /
  `context_from_json` for one file, or `MoralContextManager` for a data directory. The JSON
  field names and file format were unchanged.

## 0.1.0 — development milestone, never tagged or published

### Added

- The first `pyproject.toml`, SPDX MIT license metadata, the `morals/py.typed` marker, and
  tab-enforced formatting and tooling.
- The `morals` console script.
