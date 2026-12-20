$Host.UI.RawUI.WindowTitle = 'LIVE AUTOGEN SDLC CONSOLE'
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class CWin {
  [DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int n);
}
"@
[CWin]::ShowWindow([CWin]::GetConsoleWindow(), 3) | Out-Null
$Host.UI.RawUI.BackgroundColor = 'Black'; $Host.UI.RawUI.ForegroundColor = 'Gray'; Clear-Host
function Head($t) { Write-Host ""; Write-Host ("=" * 78) -ForegroundColor DarkCyan; Write-Host "  $t" -ForegroundColor Cyan; Write-Host ("=" * 78) -ForegroundColor DarkCyan }
Head 'AUTOGEN TODO API SDLC - LIVE CONSOLE EVIDENCE'
Write-Host "  Date: $(Get-Date -Format o)" -ForegroundColor DarkGray
Write-Host "  Repo: D:\dev\autogen-demo  (WSL: /mnt/d/dev/autogen-demo)" -ForegroundColor DarkGray
Start-Sleep -Milliseconds 800

Head 'STEP 1 - AutoGen four-agent SDLC workflow (live)'
wsl.exe -e bash -lc "cd /mnt/d/dev/autogen-demo && .venv/bin/python scripts/live_sdlc_evidence.py"
Start-Sleep -Milliseconds 600

Head 'STEP 2 - Automated pytest suite (live)'
wsl.exe -e bash -lc "cd /mnt/d/dev/autogen-demo && .venv/bin/python -m pytest -v --no-header -q 2>&1 | tail -25"
Start-Sleep -Milliseconds 600

Head 'STEP 3 - Execution service and Todo API (live)'
wsl.exe -e bash -lc "cd /mnt/d/dev/autogen-demo && .venv/bin/python scripts/live_service_evidence.py"
Start-Sleep -Milliseconds 600

Head 'STEP 4 - Langfuse live trace (SDK v5)'
wsl.exe -e bash -lc "cd /mnt/d/dev/autogen-demo && .venv/bin/python scripts/live_langfuse_evidence.py"
Start-Sleep -Milliseconds 600

Head 'STEP 5 - e2e browser visual journey (live recording)'
wsl.exe -e bash -lc "cd /mnt/d/dev/autogen-demo && bash scripts/live_e2e_journey.sh 2>&1 | tail -15"
Start-Sleep -Milliseconds 600

Head 'LIVE RUN COMPLETE'
Write-Host '  Evidence: evidence/runs/live-sdlc-console  |  Langfuse trace  |  e2e clip' -ForegroundColor Green
Write-Host '  Allure report: allure-report3/index.html' -ForegroundColor Green
Start-Sleep -Seconds 6
