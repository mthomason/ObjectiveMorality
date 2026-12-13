# Changelog — objective-morality-mcp

The MCP server is independently versioned and released. Its engine dependency is pinned to the
tested core release. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

**Publication status.** `objective-morality-mcp` 0.1.0 was published on 2026-12-13 as an immutable
[GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/mcp-v0.1.0), on
[TestPyPI](https://test.pypi.org/project/objective-morality-mcp/0.1.0/), and on
[PyPI](https://pypi.org/project/objective-morality-mcp/0.1.0/). The published wheel has SHA-256
`a9ec48ec8d0a9227bc5a48e28fc30a3aaa5a5038ae7353a1af85cbc3b1dff0de`; the sdist has SHA-256
`19d6d132b671d5d0ea7ff1333f8f305f0be564ecf515eba6266c0acdcdaeeb8f`. The MCP Registry entry is a
separate authenticated maintainer publication.

## 0.1.0 — First server release — 2026-12-13

This is the first server release. It is distributed separately from the core engine and pins the
tested core release.

### Added

- A local, read-only Model Context Protocol server over stdio with four tools:
  `om_catalog`, `om_evaluate`, `om_compare`, and `om_next_question`.
- Versioned structured output with a short text equivalent; server, engine, and effective selection
  metadata; independent statuses; native verdicts; warnings; and stable domain error codes.
- Typed premise edits for controlled comparisons, exact edited-case return, and citations preserved
  from the source document.
- A guided authoring protocol that rehydrates from a portable keyed document, carries skipped keys
  separately, and records only explicit answers.
- Input and response budgets, read-only tool annotations, no telemetry, no caller-supplied file
  path or URL access, no file writes, and no network or process access. Named public cases are read
  from the bundled package data.
- Claude Code marketplace and plugin manifests, Codex portable plugin manifests, a VS Code fallback
  configuration, three shared skills, and a generated MCP Registry `server.json`.

### Changed

- Unknown top-level tool arguments are rejected with a stable `unknown_argument` error instead of
  being silently ignored. A typo such as `engine` cannot silently evaluate the full canonical
  profile.
- Guided-authoring turns with more than four selected engines use the deterministic question
  planner. A 28-engine interview remains responsive; the same answers and verdicts are recorded.
- A missing or malformed bundled case file returns `bundled_case_unavailable` or
  `bundled_case_invalid` and logs the installation error, instead of being reported as an unknown
  case name.
- Codex manifests live in `plugins/objective-morality-codex`, separate from the Claude Code plugin,
  so a client that reads both manifest families cannot register the server twice.
- Compact results truncate long labels and actions, and error messages truncate long caller-supplied
  names, keeping error envelopes bounded.
- Every tool error now passes through one bounded serializer. Reflected message text, field names,
  details, and suggestion lists are compacted; if details must be dropped or a message shortened to
  fit the 16 KiB error budget, the error carries `truncated: true` with the affected paths. Stable
  error codes and fields are preserved, and unknown-argument and ambiguous-source messages summarize
  large lists instead of echoing every name.
- A missing or wrong-typed tool argument is returned as a bounded `invalid_arguments` domain error
  with field paths and short messages, rather than the SDK's potentially very large Pydantic
  validation text. When only the first ten validation messages are shown, `details.truncated` is
  true and `details.error_count` reports the full count. Malformed JSON-RPC requests remain SDK
  protocol errors.
- A guided-authoring `skip` answer cannot remove a confirmed assessment. A skip that names a
  recorded premise returns `skip_conflicts_with_answer` and leaves the document unchanged; revising
  or removing an answer must be explicit.

### Testing

- In-process and real stdio clients; semantic parity with the Python and CLI surfaces; malformed
  protocol requests; invalid domain input; skip/revisit/revision flows across process restarts;
  budgets; isolated wheelhouse installation; and a core-only install with neither the MCP SDK nor
  Questionary.

### Known limitations

- Codex and VS Code agent sessions require logins that were unavailable during verification. Codex
  direct registration and the portable-plugin install/list/remove lifecycle were exercised with
  Codex CLI 0.177.4; VS Code accepted the stdio definition through `code --add-mcp`. Their chat tool
  calls remain unverified.
- The MCP SDK transport ignores unparseable JSON lines rather than returning a JSON-RPC `-32700`
  parse error. Valid but malformed requests return the expected protocol errors (`-32601`,
  `-32602`). The SDK parser also silently drops a request nested beyond its recursion limit
  (roughly 198 containers); the server's documented 32-container budget applies below that limit.
  Keep case documents shallow.
- The MCP SDK pre-parses JSON-looking strings before argument validation. An action or label whose
  entire value is valid JSON (for example `{"refund": true}`) may be coerced and rejected; pass
  prose or quote it as part of a larger text value.
- The MCP Registry metadata in `server.json` is validated; publishing it as
  `io.github.mthomason/objective-morality` requires a separate authenticated maintainer step.
