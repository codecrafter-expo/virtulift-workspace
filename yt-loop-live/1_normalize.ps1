<#
  1_normalize.ps1 — transcode every source video to ONE identical spec.

  This is the step people skip, and it is the reason most DIY loop streams
  glitch, desync, or die after an hour. ffmpeg's concat demuxer does not
  re-negotiate codec parameters between files: if clip 3 is 24fps stereo and
  clip 4 is 30fps mono, the muxer produces garbage timestamps and the RTMP
  push eventually stalls.

  Run this once per batch of new content. It is slow. That is fine — it is
  the price of a stream that never has to think again.
#>

[CmdletBinding()]
param(
    [switch]$Force   # re-normalize files that already have an output
)

$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\config.ps1"

foreach ($d in @($MediaRoot, $SourceDir, $NormalDir, $LogDir)) {
    if (-not (Test-Path $d)) { New-Item -ItemType Directory -Path $d -Force | Out-Null }
}

# Leftover partials from a previous run that was killed mid-encode.
Get-ChildItem -Path $NormalDir -Filter '*.part.mp4' -ErrorAction SilentlyContinue | Remove-Item -Force

# Probe through cmd so ffprobe's stderr never enters the PowerShell pipeline:
# under $ErrorActionPreference='Stop', PS 5.1 turns any native stderr line
# into a terminating error — a single truncated file would kill the whole run.
function Get-Duration([string]$path) {
    $d = cmd /c "ffprobe -v error -show_entries format=duration -of csv=p=0 `"$path`" 2>nul"
    if ($d) { [double]$d } else { $null }
}

$sources = Get-ChildItem -Path $SourceDir -File |
           Where-Object { $_.Extension -match '^\.(mp4|mov|mkv|avi|webm|m4v|ts|flv)$' } |
           Sort-Object Name

if ($sources.Count -eq 0) {
    Write-Host ""
    Write-Host "No source videos found in: $SourceDir" -ForegroundColor Yellow
    Write-Host "Put videos you OWN or have LICENSED there, then re-run." -ForegroundColor Yellow
    Write-Host ""
    exit 1
}

Write-Host "Normalizing $($sources.Count) file(s) -> ${Width}x${Height} @ ${Fps}fps, AAC ${AudioRate}Hz stereo" -ForegroundColor Cyan
Write-Host ""

# Letterbox rather than crop: kids' toy content is often 4:3 or square, and
# cropping cuts the toy out of frame. setsar=1 forces square pixels so every
# output is byte-for-byte comparable to the muxer.
$vf = "scale=${Width}:${Height}:force_original_aspect_ratio=decrease," +
      "pad=${Width}:${Height}:(ow-iw)/2:(oh-ih)/2:black,setsar=1,fps=${Fps}"

$done = 0; $skipped = 0; $failed = @()

foreach ($src in $sources) {
    $out  = Join-Path $NormalDir ($src.BaseName + '.mp4')
    $part = Join-Path $NormalDir ($src.BaseName + '.part.mp4')

    if ((Test-Path $out) -and (-not $Force)) {
        # Trust the file only if it actually probes. A normalize killed
        # mid-encode leaves a moov-less stub that would otherwise be
        # "skipped" as done forever and crash every playlist build after.
        if (Get-Duration $out) {
            $skipped++
            Write-Host ("  skip  {0}" -f $src.Name) -ForegroundColor DarkGray
            continue
        }
        Write-Host ("  redo  {0}  (existing output truncated)" -f $src.Name) -ForegroundColor Yellow
        Remove-Item $out -Force
    }

    # A source still being copied in by the episode build also has no moov
    # yet — skip it this pass rather than burning an encode that will fail.
    if (-not (Get-Duration $src.FullName)) {
        Write-Host ("  wait  {0}  (source not fully written yet)" -f $src.Name) -ForegroundColor DarkGray
        continue
    }

    # A source with no audio track will desync every file after it in the
    # concat. Detect it and splice in digital silence.
    $audioProbe = cmd /c "ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 `"$($src.FullName)`" 2>nul"
    $hasAudio   = -not [string]::IsNullOrWhiteSpace($audioProbe)

    Write-Host ("  enc   {0}{1}" -f $src.Name, $(if ($hasAudio) { "" } else { "  [no audio -> silence]" }))

    if ($hasAudio) {
        $ffArgs = @(
            '-hide_banner','-loglevel','error','-y',
            '-i', $src.FullName,
            '-vf', $vf,
            '-c:v','libx264','-preset',$Preset,'-crf','20',
            '-pix_fmt','yuv420p','-profile:v','high','-level','4.0',
            '-g', [string]($Fps * 2), '-keyint_min', [string]($Fps * 2), '-sc_threshold','0',
            '-fps_mode','cfr','-r',[string]$Fps,
            '-c:a','aac','-b:a',$AudioBitrate,'-ar',[string]$AudioRate,'-ac','2',
            '-af','aresample=async=1:first_pts=0',
            '-movflags','+faststart',
            '-max_muxing_queue_size','1024',
            $part
        )
    } else {
        $ffArgs = @(
            '-hide_banner','-loglevel','error','-y',
            '-i', $src.FullName,
            '-f','lavfi','-i',"anullsrc=channel_layout=stereo:sample_rate=$AudioRate",
            '-map','0:v:0','-map','1:a:0','-shortest',
            '-vf', $vf,
            '-c:v','libx264','-preset',$Preset,'-crf','20',
            '-pix_fmt','yuv420p','-profile:v','high','-level','4.0',
            '-g', [string]($Fps * 2), '-keyint_min', [string]($Fps * 2), '-sc_threshold','0',
            '-fps_mode','cfr','-r',[string]$Fps,
            '-c:a','aac','-b:a',$AudioBitrate,'-ar',[string]$AudioRate,'-ac','2',
            '-movflags','+faststart',
            '-max_muxing_queue_size','1024',
            $part
        )
    }

    # Encode lands on a .part name; only a COMPLETED encode gets renamed to
    # the real filename. Killing this script mid-encode now leaves a .part
    # file that the next run sweeps up, never a poisoned "finished" clip.
    & ffmpeg @ffArgs
    if ($LASTEXITCODE -ne 0 -or -not (Get-Duration $part)) {
        $failed += $src.Name
        Write-Host ("  FAIL  {0}" -f $src.Name) -ForegroundColor Red
        if (Test-Path $part) { Remove-Item $part -Force }
    } else {
        Move-Item -Path $part -Destination $out -Force
        $done++
    }
}

Write-Host ""
Write-Host "encoded: $done   skipped: $skipped   failed: $($failed.Count)" -ForegroundColor Cyan
if ($failed.Count -gt 0) {
    Write-Host "failed files:" -ForegroundColor Red
    $failed | ForEach-Object { Write-Host "  - $_" -ForegroundColor Red }
}
Write-Host ""
Write-Host "Next:  .\2_build_playlist.ps1 -Shuffle" -ForegroundColor Green
