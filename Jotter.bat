@echo off
rem Starts Jotter. Double-click to use the "notes" folder next to this file,
rem or drag a folder onto this file to keep your notes there instead.
title Jotter

rem Prefer the Windows "py" launcher; fall back to "python" if it is not installed
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 "%~dp0jotter.py" %*
) else (
    python "%~dp0jotter.py" %*
)

rem If something went wrong, keep the window open so the error can be read
if errorlevel 1 pause
