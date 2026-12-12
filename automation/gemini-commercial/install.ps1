# Run as the signed-in desktop user; no administrator elevation or credentials required.
$ErrorActionPreference = 'Stop'
$root = Join-Path $env:LOCALAPPDATA 'DDS\GeminiCommercialWorker'
$state = Join-Path $root 'state'
$node = (Get-Command node.exe -ErrorAction Stop).Source
$gh = (Get-Command gh.exe -ErrorAction Stop).Source
$agy = Join-Path $env:LOCALAPPDATA 'agy\bin\agy.exe'
if (-not (Test-Path -LiteralPath $agy -PathType Leaf)) {
    $agy = (Get-Command agy.exe -ErrorAction Stop).Source
}
$taskName = 'DDS-VinMerge-Gemini-Commercial'
$existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($existing -and $existing.State -eq 'Running') {
    throw 'Worker is already running; do not reinstall while it is executing.'
}
& $gh auth status --hostname github.com
if ($LASTEXITCODE -ne 0) { throw 'GitHub authentication is not ready.' }
& $node (Join-Path $PSScriptRoot 'worker.cjs') --self-test
if ($LASTEXITCODE -ne 0) { throw 'Worker self-test failed.' }
New-Item -ItemType Directory -Force -Path $root,$state | Out-Null
foreach ($f in @('worker.cjs','seed.json')) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $f) -Destination (Join-Path $root $f) -Force
}
$cfg = @{ gh = $gh; agy = $agy; state = $state } | ConvertTo-Json -Compress
[IO.File]::WriteAllText((Join-Path $root 'local-config.json'), $cfg, (New-Object System.Text.UTF8Encoding($false)))
$action = New-ScheduledTaskAction -Execute $node -Argument ('"' + (Join-Path $root 'worker.cjs') + '"') -WorkingDirectory $root
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddHours(1) -RepetitionInterval (New-TimeSpan -Hours 1)
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 25) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Description 'Authorized VinMerge research checkpoints only; free quota guard; no production.' -Force | Out-Null
Start-ScheduledTask -TaskName $taskName
Write-Host 'DDS_WORKER_INSTALLED'
Write-Host "Task: $taskName (hourly while you are signed in)"
Write-Host "Log: $state\worker.log"
Write-Host 'No model invocation occurs without a live coordinator reservation and authorized dispatch.'
