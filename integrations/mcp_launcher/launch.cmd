@echo off
rem SPDX-License-Identifier: MIT
rem Copyright (c) 2025-2026 Michael Thomason
rem
rem Find a Python 3.11+ interpreter and run the launcher, or fall back to an
rem existing uv installation. This wrapper never installs uv or changes the
rem system Python. An existing uv may provision its own managed Python under
rem the plugin data directory. The plugin's private environment lives in the
rem directory exported as CLAUDE_PLUGIN_DATA.

setlocal EnableExtensions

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
	if errorlevel 1 exit /b 1
	exit /b 0
)

for %%V in (3.15 3.14 3.13 3.12 3.11) do (
	py -%%V "%HERE%check_python.py" >nul 2>nul
	if not errorlevel 1 (
		py -%%V "%HERE%objective_morality_launcher.py" %*
		if errorlevel 1 exit /b 1
		exit /b 0
	)
)

rem Skip the Microsoft Store App Execution Alias, which can open the Store UI.
for /f "delims=" %%P in ('where python.exe 2^>nul') do (
	echo "%%P" | findstr /i /c:"\WindowsApps\" >nul
	if errorlevel 1 (
		"%%P" "%HERE%check_python.py" >nul 2>nul
		if not errorlevel 1 (
			"%%P" "%HERE%objective_morality_launcher.py" %*
			if errorlevel 1 exit /b 1
			exit /b 0
		)
	)
)

if defined OBJECTIVE_MORALITY_MCP_DATA (
	set "OM_DATA=%OBJECTIVE_MORALITY_MCP_DATA%"
) else if defined CLAUDE_PLUGIN_DATA (
	set "OM_DATA=%CLAUDE_PLUGIN_DATA%"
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
		if errorlevel 1 exit /b 1
		exit /b 0
	)
	uvx.exe -q "%SPEC%"
	if errorlevel 1 exit /b 1
	exit /b 0
)

where uv.exe >nul 2>nul
if not errorlevel 1 (
	uv.exe --offline -q tool run --from "%SPEC%" python -c "import objective_morality_mcp" >nul 2>nul
	if not errorlevel 1 (
		uv.exe --offline -q tool run --from "%SPEC%" objective-morality-mcp
		if errorlevel 1 exit /b 1
		exit /b 0
	)
	uv.exe -q tool run --from "%SPEC%" objective-morality-mcp
	if errorlevel 1 exit /b 1
	exit /b 0
)

echo objective-morality: no Python 3.11+ or uv installation was found. 1>&2
echo Install Python 3.11+ from https://www.python.org/downloads/ or uv from https://docs.astral.sh/uv/, then start a new session. 1>&2
echo The plugin does not install anything globally, use administrator rights, or change your shell profile. 1>&2
exit /b 1
