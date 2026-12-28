@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
set "JOB=%~dp0refresh_catalog.py"
set "REFRESH_OPT="
if /i "%~1"=="--verify" set "REFRESH_OPT=--verify"
if /i "%~1"=="--rebuild" set "REFRESH_OPT=--rebuild"
set "RUNTIME="
if defined ASSET_PYTHON set "RUNTIME=%ASSET_PYTHON%"
if exist "%RUNTIME%" (
  "%RUNTIME%" -I -B -c "import sys;sys.exit(sys.version_info < (3,10))" >nul 2>&1
  if not errorlevel 1 goto bundled
)
py -3 -I -B -c "import sys;sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 goto launcher
python -I -B -c "import sys;sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 goto system
echo Python 3.10+ required. 请将 ASSET_PYTHON 指向 python.exe。
set "RESULT=1"
goto finish
:bundled
"%RUNTIME%" -I -B -X utf8 "%JOB%" %REFRESH_OPT%
goto done
:launcher
py -3 -I -B -X utf8 "%JOB%" %REFRESH_OPT%
goto done
:system
python -I -B -X utf8 "%JOB%" %REFRESH_OPT%
:done
set "RESULT=%ERRORLEVEL%"
:finish
if not "%~2"=="--quiet" pause
exit /b %RESULT%
