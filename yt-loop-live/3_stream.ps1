<#
  3_stream.ps1 — the 24/7 supervisor.

  One long-lived ffmpeg process pushes the looping playlist to YouTube. When
  it dies (and over months it will — ingest hiccups, transient DNS, a YouTube
  server rotating out) the supervisor relaunches it with exponential backoff.

  YouTube ends a broadcast after ~60s with no data, so a fast restart keeps
  the SAME broadcast alive rather than requiring a new one.
#>

[CmdletBinding()]
param(
    [switch]$DryRun   # print the ffmpeg command and exit; touches nothing
)

$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\config.ps1"

# --- preflight -----------------------------------------------------------
if (-not (Test-Path $PlaylistPath)) {
    throw "No playlist at $PlaylistPath  --  run .\2_build_playlist.ps1 first."
}
if ((Get-Content $PlaylistPath | Measure-Object -Line).Lines -eq 0) {
    throw "Playlist is empty: $PlaylistPath"
}
if (-not (Test-Path $LogDir)) { New-Item -ItemType Directory -Path $LogDir -Force | Out-Null }

# Stream key: env var wins, then .stream_key file. Never inline it.
$keyFile = Join-Path $PSScriptRoot '.stream_key'
if (-not [string]::IsNullOrWhiteSpace($env:YT_STREAM_KEY)) {
    $StreamKey = $env:YT_STREAM_KEY.Trim()
    $keySource = '$env:YT_STREAM_KEY'
} elseif (Test-Path $keyFile) {
    $StreamKey = (Get-Content $keyFile -Raw).Trim()
    $keySource = '.stream_key'
} else {
    throw @"
No stream key found.

Get a PERSISTENT key from YouTube Studio -> Create -> Go live -> Stream
(left tab), then either:

  Set-Content -Path '$keyFile' -Value 'xxxx-xxxx-xxxx-xxxx-xxxx' -Encoding ascii

or set `$env:YT_STREAM_KEY for this session.
"@
}
if ([string]::IsNullOrWhiteSpace($StreamKey)) { throw "Stream key resolved empty (source: $keySource)." }

$target = "$IngestUrl/$StreamKey"

# --- build the ffmpeg invocation ----------------------------------------
# Input-side flags MUST precede -i:
#   -re            pace the read at realtime, else ffmpeg blasts the whole
#                  playlist at YouTube in minutes and the broadcast dies
#   -stream_loop -1  loop the concat list forever
#   +genpts        regenerate presentation timestamps across loop boundaries
$inArgs = @(
    '-hide_banner','-loglevel','warning','-stats','-stats_period','300',
    '-re','-stream_loop','-1',
    '-fflags','+genpts',
    '-f','concat','-safe','0','-i', $PlaylistPath
)

if ($CopyMode) {
    # Valid only because 1_normalize.ps1 already produced the exact output
    # spec. Near-zero CPU. Watch the first few loop boundaries.
    $outArgs = @('-c','copy')
} else {
    # True CBR (min=max=bitrate) and a keyframe every 2s are what YouTube's
    # ingest wants. -sc_threshold 0 stops x264 inserting scene-cut keyframes
    # that would break the fixed GOP cadence.
    $outArgs = @(
        '-c:v','libx264','-preset',$Preset,
        '-b:v',$VideoBitrate,'-minrate',$VideoBitrate,'-maxrate',$VideoBitrate,'-bufsize',$BufSize,
        '-pix_fmt','yuv420p','-profile:v','high','-level','4.0',
        '-g', [string]($Fps * 2), '-keyint_min', [string]($Fps * 2), '-sc_threshold','0',
        '-r',[string]$Fps,
        '-c:a','aac','-b:a',$AudioBitrate,'-ar',[string]$AudioRate,'-ac','2'
    )
}
$outArgs += @('-f','flv','-flvflags','no_duration_filesize', $target)

$ffArgs = $inArgs + $outArgs

if ($DryRun) {
    $shown = ($ffArgs | ForEach-Object { if ($_ -eq $target) { "$IngestUrl/<STREAM_KEY>" } else { $_ } })
    Write-Host ""
    Write-Host "ffmpeg $($shown -join ' ')" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "mode     : $(if ($CopyMode) { 'stream-copy' } else { "re-encode ${Width}x${Height}@${Fps} ${VideoBitrate}" })"
    Write-Host "key from : $keySource"
    Write-Host "playlist : $PlaylistPath"
    exit 0
}

# --- single-instance lock ------------------------------------------------
# Exactly ONE supervisor may own the broadcast. Without this, the watchdog
# can catch the encoder mid-backoff and start a second supervisor; the two
# then steal the RTMP session from each other forever (YouTube ingest lets a
# new connection preempt the old one), and the stream stutters in a loop.
# A named mutex makes every extra instance exit instantly instead.
# Global\ namespace: Task Scheduler launches can land in a different logon
# session than a console launch, and a Local\ mutex only excludes within one
# session — two sessions would each happily "win" their own copy.
$script:StreamMutex = New-Object System.Threading.Mutex($false, 'Global\yt-loop-stream')
if (-not $script:StreamMutex.WaitOne(0)) {
    Write-Host "another 3_stream.ps1 already owns the broadcast - exiting."
    exit 0
}

# --- supervise -----------------------------------------------------------
$logFile = Join-Path $LogDir ('stream-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.log')
function Write-Log([string]$msg) {
    $line = "[{0}] {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg
    Write-Host $line
    # A log-write failure (file lock contention, disk hiccup) must never take
    # the supervisor down with it — under Stop it otherwise would.
    try { Add-Content -Path $logFile -Value $line -Encoding utf8 -ErrorAction Stop } catch {}
}

Write-Log "starting supervisor"
Write-Log "mode=$(if ($CopyMode) { 'copy' } else { "encode ${Width}x${Height}@${Fps} $VideoBitrate" }) key=$keySource"
Write-Log "log=$logFile"
Write-Log "press Ctrl+C to stop"

$backoff  = $MinBackoff
$restarts = 0

# Start-Process joins the array with spaces, so anything containing one has to
# carry its own quotes. None of our paths do today, but a media root under
# "C:\My Videos" would otherwise split into two broken arguments.
$spArgs = $ffArgs | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { $_ } }

try {
    while ($true) {
        $started = Get-Date
        Write-Log "launching ffmpeg (restart #$restarts)"

        # Never pipe a native command's stderr through the PowerShell pipeline
        # on 5.1: every stderr line comes back wrapped in an ErrorRecord, and
        # with $ErrorActionPreference='Stop' ffmpeg's first ordinary progress
        # message ("Resumed reading at pts ... after a lag of 0.3s") becomes a
        # terminating error that kills the supervisor before it can ever
        # restart. Let the child inherit the console and log itself via
        # FFREPORT instead — no PowerShell anywhere in that path.
        $env:FFREPORT = "file=ffmpeg-{0}.log:level=32" -f (Get-Date -Format 'yyyyMMdd-HHmmss')
        $p = Start-Process -FilePath 'ffmpeg' -ArgumentList $spArgs `
                           -NoNewWindow -PassThru -WorkingDirectory $LogDir
        # Touching .Handle forces .NET to cache it. Without this, ExitCode
        # comes back $null after WaitForExit and every restart is logged with
        # a blank reason — exactly when you most need to know why it died.
        $null = $p.Handle
        $p.WaitForExit()
        $code = $p.ExitCode

        $ran = (Get-Date) - $started
        Write-Log ("ffmpeg exited code={0} after {1:hh\:mm\:ss}" -f $code, $ran)

        # A run that survived >2 min was healthy; reset the backoff so a
        # once-a-week blip doesn't leave us in a 60s penalty box.
        if ($ran.TotalSeconds -gt 120) { $backoff = $MinBackoff }
        else { $backoff = [Math]::Min($backoff * 2, $MaxBackoff) }

        $restarts++
        Write-Log "reconnecting in ${backoff}s"
        Start-Sleep -Seconds $backoff
    }
}
finally {
    Write-Log "supervisor stopped after $restarts restart(s)"
    # Kill only OUR encoder. A blanket Get-Process ffmpeg here once nuked a
    # sibling supervisor's healthy stream AND the episode build's muxes.
    if ($p -and -not $p.HasExited) {
        Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
    }
    $script:StreamMutex.ReleaseMutex() 2>$null
    $script:StreamMutex.Dispose()
}
