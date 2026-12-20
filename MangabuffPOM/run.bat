@echo off
setlocal
cd /d "%~dp0"

echo === Mangabuff POM: running tests ===
where py >nul 2>nul
if %errorlevel%==0 (
  py -3.11 run_tests.py %*
  exit /b %errorlevel%
)

where python >nul 2>nul
if %errorlevel%==0 (
  python run_tests.py %*
  exit /b %errorlevel%
)

echo [ERROR] Python not found. Install Python 3.11+ and try again.
exit /b 1
