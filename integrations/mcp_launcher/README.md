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
3. Reuses `venv-<server-version>` when its `launcher-state.json` records the
   expected server and engine versions.
4. Otherwise acquires the advisory `.install.lock`, removes abandoned temporary installs,
   creates a virtual environment in a temporary directory, installs
   `requirements.lock` with `pip --require-hashes --only-binary=:all:`, imports
   both packages to verify the pinned versions, writes the state file, and
   atomically renames the environment into place.
5. Replaces itself with `python -m objective_morality_mcp`.

The process writes protocol data only to standard output. Failures and the
no-prerequisite message go to standard error; routine installation output goes
to `provision.log` in the data directory. `--doctor` prints the resolved paths,
environment state, lock presence, and whether `uv`/`uvx` are available.

## Security boundaries

- Nothing is installed into the system Python, a user site directory, or a shell
  profile. The environment lives under the plugin's data directory and is removed
  when the plugin is uninstalled from its last scope.
- `PYTHONNOUSERSITE`, `PYTHONSAFEPATH`, `PYTHONUTF8`, and an ignored pip
  configuration file isolate the installer. `PYTHONPATH` and `PYTHONHOME` are
  removed. `PIP_INDEX_URL` remains available for an explicitly configured mirror.
- With Python, every wheel is verified against a SHA-256 hash from `requirements.lock`.
  The optional uv fallback uses uv's own resolver and cache; it does not read this lock.
- Concurrent first launches serialize on a kernel advisory lock (POSIX
  `flock`, Windows `msvcrt.locking`). The operating system releases it when the
  process exits, so there is no stale-lock heuristic and no unlink race.
- A partial environment is never renamed into place. A failed install leaves the
  log and an unlocked, inert `.install.lock` file.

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
environment reuse, kernel-lock exclusion and release, wrapper discovery and
failure messages, the uv fallback, and actionable install failures. The CI workflow runs
`integrations/mcp_launcher/tests/run_stdio_smoke.py` on Ubuntu, macOS, and
Windows; it provisions from PyPI and calls the four tools over a real stdio
session.
