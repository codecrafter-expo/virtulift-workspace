<#
  GO.ps1 — one command: normalize, build the playlist, go live.

  Runs the three steps in order and stops at the first real problem instead of
  streaming something broken. Safe to re-run: normalizing skips clips it has
  already done, so a second run goes straight to the stream.

      powershell -File GO.ps1
      powershell -File GO.ps1 -SkipNormalize    # nothing new since last run
#>

[CmdletBinding()]
param(
    [switch]$SkipNormalize
)

$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\config.ps1"

function Step([int]$n, [string]$msg) {
    Write-Host ""
    Write-Host "  [$n/3] $msg" -ForegroundColor Cyan
    Write-Host ""
}

# --- preflight: fail here, not halfway through a live broadcast -----------
$keyFile = Join-Path $PSScriptRoot '.stream_key'
$haveKey = (-not [string]::IsNullOrWhiteSpace($env:YT_STREAM_KEY)) -or
           ((Test-Path $keyFile) -and (Get-Content $keyFile -Raw).Trim())
if (-not $haveKey) {
    Write-Host ""
    Write-Host "  No stream key." -ForegroundColor Red
    Write-Host "  Paste it into: $keyFile" -ForegroundColor Yellow
    Write-Host ""
    exit 1
}

$srcCount = (Get-ChildItem $SourceDir -Filter '*.mp4' -ErrorAction SilentlyContinue).Count
if ($srcCount -eq 0) {
    Write-Host ""
    Write-Host "  No videos in $SourceDir" -ForegroundColor Red
    Write-Host "  Build episodes first, or drop your own mp4s there." -ForegroundColor Yellow
    Write-Host ""
    exit 1
}
Write-Host ""
Write-Host "  $srcCount episode(s) ready · key found · ffmpeg OK" -ForegroundColor Green

# --- 1. normalize --------------------------------------------------------
if ($SkipNormalize) {
    Step 1 "Normalize - skipped"
} else {
    Step 1 "Normalizing $srcCount episode(s) to one spec (this is the slow part)"
    & "$PSScriptRoot\1_normalize.ps1"
    if ($LASTEXITCODE -ne 0) { Write-Host "  normalize failed" -ForegroundColor Red; exit 1 }
}

# --- 2. playlist ---------------------------------------------------------
Step 2 "Building shuffled playlist"
& "$PSScriptRoot\2_build_playlist.ps1" -Shuffle

# --- 3. stream -----------------------------------------------------------
Step 3 "Going live - leave this window OPEN. Ctrl+C to stop."
Write-Host "  Watch YouTube Studio: 'No data' turns green in 10-30s," -ForegroundColor DarkGray
Write-Host "  then click GO LIVE if it does not start on its own." -ForegroundColor DarkGray
& "$PSScriptRoot\3_stream.ps1"
