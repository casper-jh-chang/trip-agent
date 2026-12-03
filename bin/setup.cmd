@echo off
rem One-command setup for Windows (cmd.exe or PowerShell): bin\setup.cmd   Options: -Dev, -NoQa
rem Runs bin\setup.ps1 with this window's execution policy bypassed, so nothing needs to be changed first.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1" %*
exit /b %ERRORLEVEL%
