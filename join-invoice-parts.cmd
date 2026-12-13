@echo off
setlocal
set "PSModulePath=%SystemRoot%\System32\WindowsPowerShell\v1.0\Modules"
cd /d "%~dp0"
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0join-invoice-parts.ps1"
set "CODE=%ERRORLEVEL%"
echo Exit code %CODE%
pause
exit /b %CODE%
