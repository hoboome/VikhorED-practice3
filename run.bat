@echo off
rem Usage: run.bat [test^|spec^|errors^|copy^|popcnt^|vectors^|all]
cd /d "%~dp0"
set TASK=%1
if "%TASK%"=="" set TASK=all
where py >nul 2>nul
if %errorlevel%==0 (
    py tasks.py %TASK%
) else (
    python tasks.py %TASK%
)
exit /b %errorlevel%
