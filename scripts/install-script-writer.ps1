# Install scheduled standalone KHUNG-style scriptwriting worker on Windows.
# Prerequisites: Ollama running, model downloaded, and user environment secrets.
$ErrorActionPreference = "Stop"
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$python = (Get-Command python -ErrorAction Stop).Source
$worker = Join-Path $repo "scripts\local_script_writer.py"
foreach ($name in @("SUPABASE_SERVICE_ROLE_KEY", "STUDIO_OWNER_ID")) {
  if ([string]::IsNullOrWhiteSpace([Environment]::GetEnvironmentVariable($name, "User"))) {
    throw "Missing $name in Windows user environment variables; do not put secrets into Git."
  }
}
$taskName = "OutdoorStudio-Script-Writer"
$action = New-ScheduledTaskAction -Execute $python -Argument ('"' + $worker + '"') -WorkingDirectory $repo
$trigger = New-ScheduledTaskTrigger -Once -At ((Get-Date).AddMinutes(2)) -RepetitionInterval (New-TimeSpan -Hours 1)
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 50) -MultipleInstances IgnoreNew -StartWhenAvailable
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Description "Hourly RSS -> Ollama -> creative_briefs, no manual script approval" -Force | Out-Null
Write-Host "Installed $taskName. Test now: python scripts/local_script_writer.py"
Write-Host "Requires Windows online, Ollama service running and Ollama model installed."
