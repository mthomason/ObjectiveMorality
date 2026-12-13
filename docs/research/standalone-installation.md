---
layout: landing
title: "Standalone installation investigation"
description: "Whether Objective Morality should ship a self-contained executable, with measured startup, size, offline behavior, and the engineering tradeoffs."
permalink: /research/standalone-installation/
untranslated: true
---

# Standalone installation investigation

> **Scope.** This is an investigation for the 0.1.0 MCP server, not a shipped artifact. The server
> remains a Python package. A one-file PyInstaller build was produced only to measure the
> alternative; it is not attached to a release and is not supported.
>
> **Update 2026-12-13.** The Claude Code plugin now ships a launcher that installs the published
> server into a plugin-private Python environment. That route needs Python 3.11+ or an existing uv,
> but not a separate uvx launcher for every user; it remains a Python-package installation, not a
> standalone executable. This note does not change the measurements or recommendation below.

## Question

The server is distributed as `objective-morality-mcp`, a Python 3.11+ package launched over stdio.
That requires a Python interpreter, and the convenience route uses `uvx`, which requires `uv`.
Would a self-contained executable remove a meaningful adoption barrier, and what would it cost?

## What was measured

The measurements below were taken on one machine:

- macOS 26.7.3, arm64, Python 3.13.9
- `objective-morality-mcp` 0.1.0, engine `objective-morality` 0.10.0, MCP Python SDK 2.3.0,
  PyInstaller 6.16.0 for the standalone build
- A local wheelhouse built from the review branch, with no package-index access during install
- A first comparison of `trolley_switch` against `trolley_fat_man` under Kantian, Utilitarian, and
  Rawlsian, over a real stdio client session

“Cold” means the first launch after installation; “warm” means later launches on the same machine.
The operating system’s file cache was not forcibly purged, so the cold numbers are indicative, not a
controlled benchmark.

| Route | Installed size | Cold launch to ready | Warm launch to ready | First successful comparison | Offline restart |
| --- | ---: | ---: | ---: | ---: | --- |
| Python virtual environment from the wheelhouse | 57 MiB (packages and metadata; the base interpreter is separate) | 0.487 s | 0.324–0.332 s | 0.495 s cold; 0.333–0.340 s warm | 0.346–0.355 s |
| PyInstaller one-file executable | 22,057,712 bytes (21.0 MiB) | 0.465–0.491 s | 0.464–0.491 s | 0.473–0.500 s | 0.473–0.478 s |

A fresh user following the documented install instructions, from a new virtual environment, completed the environment, wheel build, dependency download, and offline install in
under a minute on the same machine. That walkthrough’s first comparison took 0.333 s once the
installation was complete. The wheelhouse itself is 9.4 MiB; the server-only environment measured
57 MiB, and the documented walkthrough environment measured 63 MiB because it also contains the
`build` tool used to produce the wheels.

The offline column was produced by wrapping the server launch in a macOS `sandbox-exec` profile that
denies all network access. The same profile caused a control `curl` request to fail with a
connection error. Both the Python server and the standalone binary started, answered the comparison,
and exited normally with networking denied. This is consistent with the server source, which makes
no network or subprocess calls and reads no caller-supplied file path or URL. It does read its
bundled public case JSON from the installed package, so a file-denying sandbox would break a
named-case evaluation; the offline test denied only the network.

The standalone binary also ran with `PATH=/nonexistent` and no `PYTHON*` environment variables,
confirming that it did not use a system Python. It ran from a working directory whose path contains a
space. It was built with PyInstaller in a separate environment; the morals package data and all lazy
`morals.application` modules had to be collected explicitly, which is a maintenance burden in itself.

## Options considered

| Option | Python or uv still required? | Main advantages | Main costs |
| --- | --- | --- | --- |
| PyPI wheel plus `pip`/`pipx` | Python; pip or pipx | Small download, normal package updates, dependency and security tooling, one wheel family | Interpreter prerequisite; virtual-environment advice |
| `uvx objective-morality-mcp==0.1.0` | `uv`; uv can provision Python | Short launch command, isolated cache, convenient version pinning | First run needs network and a managed Python download; updates require changing the pin; uv must be installed |
| PyInstaller one-file executable | No | Single file, no Python prerequisite, comparable startup on this machine | Per-architecture builds; 21 MiB download; extraction to a temporary directory on every launch; ad-hoc or absent signature by default; macOS notarization and Windows SmartScreen work; antivirus false positives; no package-manager updates; every dependency update requires new binaries and re-signing |
| shiv, PEX, or a zipapp | Python | One file with a smaller archive than PyInstaller; simple build | Still requires a compatible interpreter; no native code or interpreter isolation; little adoption benefit over a wheel |
| Native rewrite (Rust or Go) | No | Truly native, small, easy to install | A second implementation of 28 philosophical engines outside the package-of-record is a correctness and maintenance hazard; rejected |

## Recommendation

**Keep the Python package and the `uvx` launch as the primary route, and do not ship standalone
binaries for 0.1.0.** The measured startup advantage is negligible: the one-file binary was not
faster than a warm Python virtual environment and was roughly comparable to a cold one. Its install
size is 21 MiB versus a 9.4 MiB wheelhouse, and it adds signing, notarization, per-platform CI,
antivirus, and update-distribution obligations before the server has even been published. The `uvx`
route already removes the manual virtual-environment steps for users who have uv, and uv can fetch a
Python interpreter when the system one is too old.

Revisit this decision only if first-time-user research shows that the Python/uv prerequisite is a
real blocker. A future standalone channel should be optional, built and signed per macOS arm64/x86_64,
Windows x86_64, and Linux x86_64/arm64, covered by the same semantic parity tests as the wheel, and
released with a software bill of materials. It must never become the only implementation of the
engines.

## Reproducing the comparison

The Python route is the documented install path in the
[agent guide]({{ '/agents/' | relative_url }}). The standalone
measurement used:

The published server can be installed directly. The original measurement used the same release
built from a local wheelhouse before publication; the installed version and dependency set are
identical. The measurement used Python 3.13.9; PyInstaller 6.16.0 supports Python before 3.15, so
use a 3.11–3.14 interpreter for this build even though the server itself supports 3.11 or later:

```sh
python3.13 -m venv /tmp/om-standalone-build
/tmp/om-standalone-build/bin/python -m pip install --upgrade pip "pyinstaller==6.16.0"
/tmp/om-standalone-build/bin/python -m pip install objective-morality-mcp==0.1.0
```

Create the entry point with the exact contents the investigation used:

```python
# /tmp/om-standalone-entry.py
from objective_morality_mcp.__main__ import main

if __name__ == "__main__":
	main()
```

Then build and run it from a directory whose path contains a space:

```sh
mkdir -p "/tmp/om-standalone work"
cd "/tmp/om-standalone work"
/tmp/om-standalone-build/bin/pyinstaller --noconfirm --clean --onefile \
  --name objective-morality-mcp-standalone \
  --collect-all morals \
  --collect-submodules objective_morality_mcp \
  --distpath /tmp/om-standalone-dist \
  /tmp/om-standalone-entry.py
```

Launch the resulting binary from an MCP client; it waits for protocol input on stdin like the
Python module. This is a build recipe for the investigation, not a supported distribution command. The resulting
binary was launched by a separate MCP client process; startup and comparison times were measured
around the client’s `initialize`/`list_tools` and `om_compare` calls. The PyInstaller build above uses the network to fetch the build tool and the published package
once; the installed server itself then runs without network access, including under the
network-denying sandbox described above.
