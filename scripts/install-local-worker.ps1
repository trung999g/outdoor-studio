# Outdoor Studio Local Video Worker (Windows + NVIDIA)
# Run in a PowerShell window on the Windows GPU machine:
#   powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install-local-worker.ps1
# This installs a recurring Task Scheduler job under CURRENT account, every hour.
# It does not store secrets; the Python worker inherits environment variables
# from the account running the task. Configure persistent user-level vars yourself.
$ErrorActionPreference = "Stop"
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$python = (Get-Command python -ErrorAction Stop).Source
$worker = Join-Path $repo "scripts\local_video_worker.py"
if (-not (Test-Path $worker)) { throw "Worker script not found" }
foreach ($name in @("SUPABASE_URL","SUPABASE_SERVICE_ROLE_KEY","STUDIO_OWNER_ID")) {
  if ([string]::IsNullOrWhiteSpace([Environment]::GetEnvironmentVariable($name,"User"))) {
    throw "Missing user environment variable: $name. Do not put credentials in the repository."
  }
}
$taskName = "OutdoorStudio-Local-Video-Worker"
$action = New-ScheduledTaskAction -Execute $python -Argument ('"' + $worker + '"') -WorkingDirectory $repo
$trigger = New-ScheduledTaskTrigger -Once -At ((Get-Date).AddMinutes(2)) -RepetitionInterval (New-TimeSpan -Hours 1)
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Hours 3) -MultipleInstances IgnoreNew -StartWhenAvailable
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Description "ComfyUI + Voicebox + FFmpeg production every hour, final approval only" -Force | Out-Null
Write-Host "Task registered: $taskName. Runs only when this Windows machine, Voicebox and ComfyUI are available."
Write-Host "Task Scheduler: taskschd.msc. Do not use a sleep/hibernate mode if 24h availability is required."
