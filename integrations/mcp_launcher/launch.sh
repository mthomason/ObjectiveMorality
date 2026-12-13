#!/bin/sh
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason
#
# Find a Python 3.11+ interpreter and run the launcher, or fall back to an
# existing uv installation. This wrapper never installs uv or changes the
# system Python. An existing uv may provision its own managed Python under
# the plugin data directory. The plugin's private environment lives in that
# directory too.

set -u

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

if [ -f "$HERE/server-spec.txt" ]; then
	SPEC=$(sed -n '1p' "$HERE/server-spec.txt")
else
	SPEC=""
fi

python_is_supported() {
	"$1" "$HERE/check_python.py" >/dev/null 2>&1
}

if [ -n "${OBJECTIVE_MORALITY_PYTHON:-}" ]; then
	if python_is_supported "$OBJECTIVE_MORALITY_PYTHON"; then
		exec "$OBJECTIVE_MORALITY_PYTHON" "$HERE/objective_morality_launcher.py" "$@"
	fi
	echo "objective-morality: OBJECTIVE_MORALITY_PYTHON is not Python 3.11 or later: $OBJECTIVE_MORALITY_PYTHON" >&2
	exit 1
fi

for candidate in python3.15 python3.14 python3.13 python3.12 python3.11 python3 python; do
	command -v "$candidate" >/dev/null 2>&1 || continue
	resolved=$(command -v "$candidate")
	if [ "$resolved" = "/usr/bin/python3" ] \
		&& [ -x /usr/bin/xcode-select ] \
		&& ! /usr/bin/xcode-select -p >/dev/null 2>&1; then
		# On a Mac without Command Line Tools this path is a stub that opens an
		# installer dialog. Do not trigger a hidden system interaction.
		continue
	fi
	if python_is_supported "$resolved"; then
		exec "$resolved" "$HERE/objective_morality_launcher.py" "$@"
	fi
done

if [ -z "$SPEC" ]; then
	echo "objective-morality: the launcher is incomplete; server-spec.txt is missing." >&2
	exit 1
fi

OM_DATA="${OBJECTIVE_MORALITY_MCP_DATA:-${CLAUDE_PLUGIN_DATA:-}}"
if [ -z "$OM_DATA" ]; then
	if [ -n "${XDG_DATA_HOME:-}" ]; then
		OM_DATA="$XDG_DATA_HOME/objective-morality/mcp"
	elif [ -n "${HOME:-}" ]; then
		OM_DATA="$HOME/.local/share/objective-morality/mcp"
	else
		echo "objective-morality: HOME and XDG_DATA_HOME are not set; cannot choose a plugin data directory." >&2
		exit 1
	fi
fi
mkdir -p "$OM_DATA" 2>/dev/null || true
export UV_CACHE_DIR="$OM_DATA/uv-cache"
export UV_TOOL_DIR="$OM_DATA/uv-tools"
export UV_PYTHON_INSTALL_DIR="$OM_DATA/uv-python"

if command -v uvx >/dev/null 2>&1; then
	if uvx --offline -q --from "$SPEC" python -c "import objective_morality_mcp" >/dev/null 2>&1; then
		exec uvx --offline -q "$SPEC"
	fi
	exec uvx -q "$SPEC"
fi
if command -v uv >/dev/null 2>&1; then
	if uv --offline -q tool run --from "$SPEC" python -c "import objective_morality_mcp" >/dev/null 2>&1; then
		exec uv --offline -q tool run --from "$SPEC" objective-morality-mcp
	fi
	exec uv -q tool run --from "$SPEC" objective-morality-mcp
fi

echo "objective-morality: no Python 3.11+ or uv installation was found." >&2
echo "Install Python 3.11+ from https://www.python.org/downloads/ or uv from https://docs.astral.sh/uv/, then start a new session." >&2
echo "The plugin does not install anything globally, use administrator rights, or change your shell profile." >&2
exit 1
