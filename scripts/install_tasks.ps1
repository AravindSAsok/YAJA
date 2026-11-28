param(
    [string]$TaskName = "YAJA Daily",
    [string]$ConfigPath = (Join-Path (Split-Path $PSScriptRoot -Parent) "config.json")
)
$ErrorActionPreference = "Stop"
$Root = Split-Path $PSScriptRoot -Parent
if (-not (Test-Path $ConfigPath)) { throw "Missing config.json. Copy config.example.json and configure it first." }
$Config = Get-Content -Raw $ConfigPath | ConvertFrom-Json
$Time = [string]$Config.daily_time
if ($Time -notmatch '^([01]\d|2[0-3]):[0-5]\d$') { throw "config.json daily_time must be HH:MM" }
$RunCmd = Join-Path $Root "scripts\run_yaja.cmd"
$EscapedCmd = [System.Security.SecurityElement]::Escape("cmd.exe")
$EscapedUser = [System.Security.SecurityElement]::Escape([System.Security.Principal.WindowsIdentity]::GetCurrent().Name)
$EscapedArgs = [System.Security.SecurityElement]::Escape(('/c "' + $RunCmd + '"'))
$Boundary = (Get-Date).ToString("yyyy-MM-dd") + "T" + $Time + ":00"
$Xml = @"
<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.4" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>Run YAJA daily. Runs only while this user is logged on.</Description></RegistrationInfo>
  <Triggers><CalendarTrigger><StartBoundary>$Boundary</StartBoundary><Enabled>true</Enabled><ScheduleByDay><DaysInterval>1</DaysInterval></ScheduleByDay></CalendarTrigger></Triggers>
  <Principals><Principal id="Author"><UserId>$EscapedUser</UserId><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings><MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy><StartWhenAvailable>true</StartWhenAvailable><ExecutionTimeLimit>PT4H</ExecutionTimeLimit><Enabled>true</Enabled><RestartOnFailure><Interval>PT15M</Interval><Count>3</Count></RestartOnFailure><DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries><StopIfGoingOnBatteries>false</StopIfGoingOnBatteries></Settings>
  <Actions Context="Author"><Exec><Command>$EscapedCmd</Command><Arguments>$EscapedArgs</Arguments><WorkingDirectory>$Root</WorkingDirectory></Exec></Actions>
</Task>
"@
$TempXml = Join-Path $env:TEMP "yaja-task.xml"
Set-Content -Path $TempXml -Value $Xml -Encoding Unicode
try {
    & schtasks.exe /Create /TN $TaskName /XML $TempXml /F
    if ($LASTEXITCODE -ne 0) { throw "schtasks /Create failed with exit code $LASTEXITCODE" }
} finally { Remove-Item $TempXml -Force -ErrorAction SilentlyContinue }
Write-Host "Installed '$TaskName' at $Time daily. Missed runs start when available; failures retry 3 times, 15 minutes apart."
