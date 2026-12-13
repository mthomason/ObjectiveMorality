# Changelog — objective-morality-mcp

The MCP server is independently versioned and released. Its engine dependency is pinned to the
tested core release. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## 0.1.0 — First server release — Unreleased

First review candidate. The package is prepared for a `mcp-v0.1.0` tag and a GitHub Release after
the pinned core release (`objective-morality` 0.10.0) is published. Publishing the package to PyPI
or TestPyPI is a separate, manually authorized step.

### Added

- A local, read-only Model Context Protocol server over stdio with four tools:
  `om_catalog`, `om_evaluate`, `om_compare`, and `om_next_question`.
- Versioned structured output with a short text equivalent; server, engine, and effective selection
  metadata; independent statuses; native verdicts; warnings; and stable domain error codes.
- Typed premise edits for controlled comparisons, exact edited-case return, and citations preserved
  from the source document.
- A guided authoring protocol that rehydrates from a portable keyed document, carries skipped keys
  separately, and records only explicit answers.
- Input and response budgets, read-only tool annotations, no telemetry, and no file, network, or
  process access.
- Claude Code marketplace and plugin manifests, Codex portable plugin manifests, a VS Code fallback
  configuration, three shared skills, and a generated MCP Registry `server.json`.

### Testing

- In-process and real stdio clients; semantic parity with the Python and CLI surfaces; malformed
  protocol requests; invalid domain input; skip/revisit/revision flows across process restarts;
  budgets; isolated wheelhouse installation; and a core-only install with neither the MCP SDK nor
  Questionary.

### Known limitations

- Codex and VS Code client sessions were not exercised live in this review; their manifests and
  configurations were validated statically.
- The MCP SDK transport ignores unparseable JSON lines rather than returning a JSON-RPC `-32700`
  parse error. Valid but malformed requests return the expected protocol errors (`-32601`,
  `-32602`).
- The registry `server.json` is prepared but was not submitted; publication requires the maintainer
  and the PyPI ownership marker already present in the server README.
