<#
  4_refresh.ps1 — reshuffle the playlist and bounce the stream.

  Run daily. Two reasons:
    1. `-stream_loop -1` fixes the play order at launch. Without a periodic
       reshuffle the channel plays an identical sequence every cycle forever.
    2. A scheduled restart picks up newly normalized clips and refreshes the
       RTMP connection before it degrades on its own.

  The gap is a few seconds, well inside YouTube's ~60s tolerance, so the
  broadcast survives.

  Register it:
    $a = New-ScheduledTaskAction -Execute 'powershell.exe' `
           -Argument '-NoProfile -ExecutionPolicy Bypass -File "C:\Users\keita\OneDrive\Desktop\yt-loop-live\4_refresh.ps1"'
    $t = New-ScheduledTaskTrigger -Daily -At 4am
    Register-ScheduledTask -TaskName 'yt-loop-refresh' -Action $a -Trigger $t -RunLevel Highest
#>

$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\config.ps1"

if (-not (Test-Path $LogDir)) { New-Item -ItemType Directory -Path $LogDir -Force | Out-Null }
$log = Join-Path $LogDir 'refresh.log'
function Say([string]$m) {
    $l = "[{0}] {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $m
    Write-Host $l; Add-Content -Path $log -Value $l -Encoding utf8
}

Say "refresh starting"

# Pick up anything new that was dropped into source/ since last run.
& "$PSScriptRoot\1_normalize.ps1"
if ($LASTEXITCODE -ne 0) { Say "normalize reported no work / failed - continuing" }

& "$PSScriptRoot\2_build_playlist.ps1" -Shuffle
Say "playlist rebuilt (shuffled)"

# The supervisor in 3_stream.ps1 relaunches ffmpeg automatically, so killing
# the child is enough — it re-reads the new playlist on the next launch.
# Match on the RTMP push, NOT the process name: other projects on this
# machine run their own ffmpeg encodes, and killing one mid-write corrupts
# that project's render.
$ff = Get-CimInstance Win32_Process -Filter "Name = 'ffmpeg.exe'" |
      Where-Object { $_.CommandLine -match 'rtmp://' }
if ($ff) {
    $ff | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
    Say "signalled stream ffmpeg ($(@($ff).Count) proc) - supervisor will relaunch with new order"
} else {
    Say "no stream ffmpeg running - is 3_stream.ps1 up?"
}

Say "refresh done"
