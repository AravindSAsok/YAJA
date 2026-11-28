param([string]$TaskName = "YAJA Daily")
$ErrorActionPreference = "Stop"
& schtasks.exe /End /TN $TaskName 2>$null
& schtasks.exe /Delete /TN $TaskName /F
if ($LASTEXITCODE -ne 0) { throw "Could not delete task '$TaskName' (exit $LASTEXITCODE)." }
Write-Host "Removed '$TaskName'."
