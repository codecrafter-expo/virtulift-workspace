<#
  2_build_playlist.ps1 — write the concat manifest ffmpeg loops over.

  -Shuffle randomizes order. Worth doing: `-stream_loop -1` replays the SAME
  order forever, so without reshuffling, a viewer who tunes in at the same
  time each day sees the identical sequence. Pair with 4_refresh.ps1 on a
  daily schedule.
#>

[CmdletBinding()]
param(
    [switch]$Shuffle
)

$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\config.ps1"

if (-not (Test-Path $NormalDir)) {
    throw "Normalized dir not found: $NormalDir  --  run .\1_normalize.ps1 first."
}

$all = Get-ChildItem -Path $NormalDir -File -Filter '*.mp4' |
       Where-Object { $_.Name -notlike '*.part.mp4' } | Sort-Object Name
if ($all.Count -eq 0) {
    throw "No normalized clips in $NormalDir  --  run .\1_normalize.ps1 first."
}

# Validate every clip BEFORE it can enter the playlist. Probing via cmd keeps
# ffprobe's stderr out of the PowerShell pipeline (under Stop, PS 5.1 turns a
# native stderr line into a terminating error — one truncated mp4 used to
# kill this script and take GO.ps1's stream launch down with it). A clip that
# fails the probe is dropped with a warning: a bad playlist entry would stall
# the live encoder mid-broadcast, which is strictly worse.
$clips = @(); $dropped = @(); $total = 0.0
foreach ($c in $all) {
    $d = cmd /c "ffprobe -v error -show_entries format=duration -of csv=p=0 `"$($c.FullName)`" 2>nul"
    if ($d) { $clips += $c; $total += [double]$d }
    else    { $dropped += $c.Name }
}
if ($dropped.Count -gt 0) {
    Write-Host "WARNING: excluded $($dropped.Count) unreadable clip(s):" -ForegroundColor Yellow
    $dropped | ForEach-Object { Write-Host "  - $_  (delete it and re-run 1_normalize.ps1)" -ForegroundColor Yellow }
}
if ($clips.Count -eq 0) {
    throw "Every clip in $NormalDir failed to probe -- re-run 1_normalize.ps1."
}

if ($Shuffle) { $clips = $clips | Sort-Object { Get-Random } }

# concat demuxer format: single-quoted absolute paths, with literal single
# quotes escaped as '\''. Forward slashes work fine on Windows ffmpeg and
# sidestep backslash-escaping entirely.
$lines = foreach ($c in $clips) {
    $p = $c.FullName.Replace('\','/').Replace("'", "'\''")
    "file '$p'"
}

# ASCII, no BOM — the concat demuxer chokes on a UTF-8 BOM on the first line.
[System.IO.File]::WriteAllLines($PlaylistPath, $lines, (New-Object System.Text.UTF8Encoding($false)))

$ts = [TimeSpan]::FromSeconds($total)

Write-Host ""
Write-Host "playlist : $PlaylistPath" -ForegroundColor Cyan
Write-Host "clips    : $($clips.Count)$(if ($Shuffle) { '  (shuffled)' })"
Write-Host ("loop     : {0:hh\:mm\:ss}  ({1:N1} full cycles/day)" -f $ts, (86400 / [Math]::Max($total,1)))
Write-Host ""
if ($ts.TotalMinutes -lt 60) {
    Write-Host "WARNING: a loop under 1h reads as 'repetitious content' to YouTube's" -ForegroundColor Yellow
    Write-Host "         monetization review. Aim for 3h+ of distinct footage." -ForegroundColor Yellow
    Write-Host ""
}
Write-Host "Next:  .\3_stream.ps1" -ForegroundColor Green
