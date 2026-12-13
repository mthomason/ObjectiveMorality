@echo off
rem SPDX-License-Identifier: MIT
rem Copyright (c) 2025-2026 Michael Thomason
rem
rem Find a Python 3.11+ interpreter and run the launcher, or fall back to an
rem existing uv installation. This wrapper never installs Python, uv, or any
rem system package. The plugin's private environment lives in the directory
rem exported as CLAUDE_PLUGIN_DATA.

setlocal EnableExtensions EnableDelayedExpansion

set "HERE=%~dp0"
set "SPEC="
if exist "%HERE%server-spec.txt" set /p SPEC=<"%HERE%server-spec.txt"

if not defined SPEC (
	echo objective-morality: the launcher is incomplete; server-spec.txt is missing. 1>&2
	exit /b 1
)

if defined OBJECTIVE_MORALITY_PYTHON (
	"%OBJECTIVE_MORALITY_PYTHON%" "%HERE%check_python.py" >nul 2>nul
	if errorlevel 1 (
		echo objective-morality: OBJECTIVE_MORALITY_PYTHON is not Python 3.11 or later: %OBJECTIVE_MORALITY_PYTHON% 1>&2
		exit /b 1
	)
	"%OBJECTIVE_MORALITY_PYTHON%" "%HERE%objective_morality_launcher.py" %*
	exit /b !ERRORLEVEL!
)

for %%V in (3.15 3.14 3.13 3.12 3.11) do (
	py -%%V "%HERE%check_python.py" >nul 2>nul
	if not errorlevel 1 (
		py -%%V "%HERE%objective_morality_launcher.py" %*
		exit /b !ERRORLEVEL!
	)
)

where python.exe >nul 2>nul
if not errorlevel 1 (
	python.exe "%HERE%check_python.py" >nul 2>nul
	if not errorlevel 1 (
		python.exe "%HERE%objective_morality_launcher.py" %*
		exit /b !ERRORLEVEL!
	)
)

if defined CLAUDE_PLUGIN_DATA (
	set "OM_DATA=%CLAUDE_PLUGIN_DATA%"
) else if defined OBJECTIVE_MORALITY_MCP_DATA (
	set "OM_DATA=%OBJECTIVE_MORALITY_MCP_DATA%"
) else (
	set "OM_DATA=%LOCALAPPDATA%\ObjectiveMorality\mcp"
)
if not exist "%OM_DATA%" mkdir "%OM_DATA%" >nul 2>nul

set "UV_CACHE_DIR=%OM_DATA%\uv-cache"
set "UV_TOOL_DIR=%OM_DATA%\uv-tools"
set "UV_PYTHON_INSTALL_DIR=%OM_DATA%\uv-python"

where uvx.exe >nul 2>nul
if not errorlevel 1 (
	uvx.exe --offline -q --from "%SPEC%" python -c "import objective_morality_mcp" >nul 2>nul
	if not errorlevel 1 (
		uvx.exe --offline -q "%SPEC%"
		exit /b !ERRORLEVEL!
	)
	uvx.exe -q "%SPEC%"
	exit /b !ERRORLEVEL!
)

where uv.exe >nul 2>nul
if not errorlevel 1 (
	uv.exe --offline -q tool run --from "%SPEC%" python -c "import objective_morality_mcp" >nul 2>nul
	if not errorlevel 1 (
		uv.exe --offline -q tool run --from "%SPEC%" objective-morality-mcp
		exit /b !ERRORLEVEL!
	)
	uv.exe -q tool run --from "%SPEC%" objective-morality-mcp
	exit /b !ERRORLEVEL!
)

echo objective-morality: no Python 3.11+ or uv installation was found. 1>&2
echo Install Python 3.11+ from https://www.python.org/downloads/ or uv from https://docs.astral.sh/uv/, then start a new session. 1>&2
echo The plugin does not install anything globally, use administrator rights, or change your shell profile. 1>&2
exit /b 1
