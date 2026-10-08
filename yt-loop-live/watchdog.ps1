<#
  watchdog.ps1 — keeps the broadcast alive without a babysat terminal.

  Runs from Task Scheduler every 5 minutes and at logon. If the stream
  encoder is not running, it relaunches 3_stream.ps1 hidden. Layered on top
  of 3_stream.ps1's own supervisor, that covers every way the stream dies:

    ffmpeg hiccup / ingest blip   -> supervisor restarts it in seconds
    window closed / process killed / reboot / Windows Update
                                  -> this watchdog brings it back within 5 min

  KILL SWITCH — to stop streaming ON PURPOSE (the watchdog would otherwise
  fight you):    New-Item C:\yt-loop-media\PAUSE
  resume with:   Remove-Item C:\yt-loop-media\PAUSE
#>

$MediaRoot = 'C:\yt-loop-media'
$LogFile   = Join-Path $MediaRoot 'logs\watchdog.log'

function Log([string]$m) {
    $line = "[{0}] {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $m
    Add-Content -Path $LogFile -Value $line -Encoding utf8
}

New-Item -ItemType Directory -Path (Split-Path $LogFile) -Force | Out-Null

# 1. Intentionally paused?
if (Test-Path (Join-Path $MediaRoot 'PAUSE')) {
    Log "PAUSE file present - not launching"
    exit 0
}

# 2. Already live? Identify OUR encoder by its RTMP push, so an unrelated
#    ffmpeg (an episode build, a normalize pass) doesn't fool the check.
$live = Get-CimInstance Win32_Process -Filter "Name='ffmpeg.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -like '*rtmp://a.rtmp.youtube.com*' }
if ($live) { exit 0 }

# 3. Sanity: never launch into a missing playlist or key; 3_stream would
#    just throw, and a throw-loop every 5 minutes helps nobody.
$playlist = Join-Path $MediaRoot 'playlist.txt'
$key      = Join-Path $PSScriptRoot '.stream_key'
if (-not (Test-Path $playlist)) { Log "no playlist - run 2_build_playlist.ps1"; exit 1 }
if (-not (Test-Path $key) -and [string]::IsNullOrWhiteSpace($env:YT_STREAM_KEY)) {
    Log "no stream key"; exit 1
}

# 4. Relaunch, detached and hidden. The supervisor takes it from here.
Log "stream down - relaunching"
Start-Process powershell -WindowStyle Hidden -ArgumentList @(
    '-NoProfile', '-ExecutionPolicy', 'Bypass',
    '-File', (Join-Path $PSScriptRoot '3_stream.ps1')
)
Log "relaunched"
