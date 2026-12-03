@echo off
rem trip-agent entry point for Windows (cmd.exe and PowerShell): bin\trip.cmd <command> ...
rem Picks Python like bin/trip does: TRIP_PYTHON, then the repo .venv, then the py launcher, then python.
setlocal
set "ROOT=%~dp0.."
set "PYTHONPATH=%ROOT%;%PYTHONPATH%"
if defined TRIP_PYTHON (
  set "PY=%TRIP_PYTHON%"
) else if exist "%ROOT%\.venv\Scripts\python.exe" (
  set "PY=%ROOT%\.venv\Scripts\python.exe"
) else (
  where py >nul 2>nul
  if errorlevel 1 (set "PY=python") else (set "PY=py -3")
)
if "%PY%"=="py -3" goto launcher
"%PY%" -m tripkit.cli %*
exit /b %ERRORLEVEL%
:launcher
py -3 -m tripkit.cli %*
exit /b %ERRORLEVEL%
