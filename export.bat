@echo off
cd /d "%~dp0"

set "SCRIPT=obsidian-to-gd.py"
set "LOG=%~dp0last_sync.log"
set "PYTHONIOENCODING=utf-8"

python "%SCRIPT%" > "%LOG%" 2>&1
set "EXITCODE=%ERRORLEVEL%"

if not "%EXITCODE%"=="0" (
    powershell -NoProfile -Command "$msg = 'Sync failed (exit code ' + $env:EXITCODE + '). Check last_sync.log for details.'; (New-Object -ComObject WScript.Shell).Popup($msg, 0, 'Obsidian Export Failed', 16) | Out-Null"
    notepad "%LOG%"
    exit /b %EXITCODE%
)

powershell -NoProfile -Command "$log = Get-Content -LiteralPath $env:LOG -Encoding UTF8 -ErrorAction SilentlyContinue; $n = @($log | Select-String '^Uploaded:').Count; $u = @($log | Select-String '^Updated:').Count; $s = @($log | Select-String '^Skipped').Count; $msg = 'New: ' + $n + ' | Updated: ' + $u + ' | Skipped: ' + $s; (New-Object -ComObject WScript.Shell).Popup($msg, 6, 'Obsidian Export Complete', 64) | Out-Null"