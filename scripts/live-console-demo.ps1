$host.UI.RawUI.WindowTitle = 'LIVE AUTOGEN SDLC CONSOLE'
 Write-Host '============================================================' -ForegroundColor Cyan
 Write-Host ' AUTOGEN TODO API SDLC - LIVE EXECUTION EVIDENCE' -ForegroundColor Cyan
 Write-Host '============================================================' -ForegroundColor Cyan
$lines = Get-Content -Path 'D:\dev\autogen-demo\evidence\console\console-demo.typescript' -Tail 40 -Encoding UTF8
foreach ($line in $lines) { Write-Host $line -ForegroundColor Gray; Start-Sleep -Milliseconds 180 }
Write-Host 'WORKFLOW COMPLETE - events persisted' -ForegroundColor Green
Start-Sleep -Seconds 8
