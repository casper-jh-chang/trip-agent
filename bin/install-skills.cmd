@echo off
rem Link trip-agent skills into an agent's skills folder on Windows (directory junctions: no admin rights needed).
rem usage: bin\install-skills.cmd claude^|codex^|<target_dir>
setlocal enabledelayedexpansion
set "ROOT=%~dp0.."
if "%~1"=="" (echo usage: %~nx0 claude^|codex^|^<dir^> & exit /b 1)
if /i "%~1"=="claude" (set "DEST=%USERPROFILE%\.claude\skills") else if /i "%~1"=="codex" (set "DEST=%USERPROFILE%\.codex\skills") else (set "DEST=%~1")
if not exist "%DEST%" mkdir "%DEST%"
for /d %%D in ("%ROOT%\skills\*") do (
  if exist "%DEST%\%%~nxD" rmdir "%DEST%\%%~nxD"
  mklink /J "%DEST%\%%~nxD" "%%~fD" >nul && echo linked %%~nxD -^> %DEST%\%%~nxD
)
echo Skills read files relative to the repo: keep the repo at %ROOT% (or re-run after moving it).
