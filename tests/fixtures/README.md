# Test fixtures

## `report_audit_v0.5.0.json`

The actual audit record shipped in Objective Morality v0.5.0. It is preserved unchanged as the
historical migration fixture.

- Tag: `v0.5.0`
- Annotated tag object: `473bd458174ce8a3de9cc512846688a711855bd8`
- Tagged commit: `01d7b6f8f605baa80a4d34fe26e781c1149fea4c`
- Source: <https://github.com/mthomason/ObjectiveMorality/blob/v0.5.0/docs/assets/examples/report_audit.json>
- SHA-256: `5e41712d290bf46edadb21870d465aab0d81ee2d6adbecac05651645c48b4ba5`

Do not regenerate this file from the current implementation. The migration tests pin its hash.

## 0.6.0 compatibility fixtures

These files were generated from the published `v0.6.0` tag and preserve the pre-0.7 public surface.
`public_surface_v0_6_0.json` records root export names, function signatures with annotations removed,
and CLI commands, options, and positionals. The two document goldens record the complete and selected
profile JSON result shapes. Their package-version field is the only field normalized by the test.

- Tag: `v0.6.0`
- Tagged commit: `b47e33d`
- Generator: read-only import of the tag with CPython 3.13.9; no current-implementation output was
  used
- Tests: `tests/test_compatibility_v0_6.py`

Do not regenerate these fixtures from a later implementation. Add a new fixture for a new
compatibility boundary instead.

## `report_audit_v0.6.0.json`

A prepared-release audit record generated from the published `v0.6.0` tag with the same
`report_authorized` case and authorization evidence used by the release runtime smoke. It verifies
strict-versus-semantic replay across the 0.6 to 0.7 version boundary.

- Tag: `v0.6.0`
- Tagged commit: `b47e33d`
- SHA-256: `0704c873262e21c9ffe8b27c26e23d896ba387794f50d4ed9071fbf0cd58d472`
- Tests: `tests/test_audit_migration.py`

Do not regenerate this file from a later implementation. It is a historical compatibility record.
