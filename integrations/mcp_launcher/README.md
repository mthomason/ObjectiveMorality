# MCP launcher

The Claude Code plugin ships this directory inside a generated MCP bundle
(`plugins/objective-morality/mcp/objective-morality.mcpb`). The bundle's manifest
starts `launch.sh` on macOS and Linux and `launch.cmd` on Windows. Both wrappers
check interpreters with `check_python.py`, run `objective_morality_launcher.py`,
and fall back to an existing `uv`/`uvx` installation when no suitable Python
exists. The uv path preflights its cached environment with `--offline` and
launches offline once that environment exists.

## What the Python launcher does

1. Reads `config.json` beside itself and the pinned server specification in
   `server-spec.txt`.
2. Resolves the private data directory: `OBJECTIVE_MORALITY_MCP_DATA`, then
   `${CLAUDE_PLUGIN_DATA}`, then a documented per-user application-data path.
3. Reuses `venv-<server-version>-<lock-prefix>` only when its
   `launcher-state.json` records the expected server version, engine version,
   and the full SHA-256 of the shipped `requirements.lock`, and an import probe
   reports both pinned versions. A missing, partial, or corrupted installation
   fails that probe and is replaced. State written by an older launcher has no
   dependency digest and is not reused.
4. Otherwise acquires the advisory `.install.lock`, restores an environment
   left aside by an interrupted replacement, removes abandoned temporary
   installs, creates a virtual environment in a temporary directory, installs
   `requirements.lock` with `pip --require-hashes --only-binary=:all:`, imports
   both packages to verify the pinned versions, writes the state file with the
   lock digest, renames any previous environment aside, and activates the
   verified environment. The previous environment is restored if activation
   fails and deleted only after the replacement is in place.
5. Replaces itself with `python -m objective_morality_mcp`.

The process writes protocol data only to standard output. Failures and the
no-prerequisite message go to standard error; routine installation output goes
to `provision.log` in the data directory. `--doctor` prints the resolved paths,
the lock file and its SHA-256, environment state, and whether `uv`/`uvx` are
available.

## Dependency-only updates

The environment is keyed by the server version and the SHA-256 of the complete
dependency lock. Correcting a transitive pin, withdrawing a compromised wheel,
or publishing a security update without changing the server or engine version
therefore changes the environment path. The next launch provisions a fresh
environment from the new lock; it does not install over the environment a
running session is using. Superseded environments are kept for 30 days so an
already-running session keeps working, then removed during a later launch.

The uv fallback has different semantics. It runs
`uvx --from objective-morality-mcp==<version>` (or `uv tool run`), so uv
resolves the server's dependencies from its package metadata and cache on first
use. It does not read the plugin's hash lock, cannot use the lock digest as an
environment key, and may reuse a cached resolution. A server or plugin version
change selects a different uv tool environment; a dependency-only correction
inside an unchanged server version follows uv's resolver and cache policy rather
than this plugin's lock. The Python route is the hash-pinned, reproducible
route; the uv fallback exists for machines that have uv but no suitable Python.

## Security boundaries

- Nothing is installed into the system Python, a user site directory, or a shell
  profile. The environment lives under the plugin's data directory and is removed
  when the plugin is uninstalled from its last scope.
- `PYTHONNOUSERSITE`, `PYTHONSAFEPATH`, `PYTHONUTF8`, and an ignored pip
  configuration file isolate the installer. `PYTHONPATH` and `PYTHONHOME` are
  removed. `PIP_INDEX_URL` remains available for an explicitly configured mirror.
- With Python, every wheel is verified against a SHA-256 hash from `requirements.lock`,
  and the environment is keyed to that lock's SHA-256.
  The optional uv fallback uses uv's own resolver and cache; it does not read this lock.
- Concurrent first launches serialize on a kernel advisory lock (POSIX
  `flock`, Windows `msvcrt.locking`). The operating system releases it when the
  process exits, so there is no stale-lock heuristic and no unlink race.
- A partial environment is never renamed into place. A failed install leaves the
  log and an unlocked, inert `.install.lock` file. A failed replacement restores
  the previous working environment instead of deleting it first.

## Regenerating the lock

`requirements.lock` pins the server, the engine, every transitive dependency,
and every published wheel hash for the supported platforms. Regenerate it after
an intentional server, engine, or MCP SDK update:

```sh
python3 -m scripts.generate_plugin_lock
python3 -m scripts.generate_plugin_lock --check
```

## Tests

`python3 -m pytest tests/test_mcp_launcher.py` covers bundle extraction,
environment reuse, dependency-lock digest matching and invalidation, legacy
state, damaged and missing installations, non-destructive replacement and
interrupted-swap recovery, kernel-lock exclusion and release, wrapper discovery
and failure messages, the uv fallback, and actionable install failures. The CI
workflow runs `integrations/mcp_launcher/tests/run_stdio_smoke.py` on Ubuntu,
macOS, and Windows; it provisions from PyPI through the wrapper's ordinary
interpreter discovery (without `OBJECTIVE_MORALITY_PYTHON`), verifies the
recorded lock digest, and calls the four tools over a real stdio session.
