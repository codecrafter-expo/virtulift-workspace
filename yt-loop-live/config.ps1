# ---------------------------------------------------------------------------
# yt-loop-live : configuration
# ---------------------------------------------------------------------------
# No secrets in this file. The stream key is read at runtime from either
#   $env:YT_STREAM_KEY   or   .\.stream_key   (single line, gitignored)
# ---------------------------------------------------------------------------

# Media lives OUTSIDE OneDrive on purpose. A 24/7 loop channel holds tens of
# GB of normalized video; letting OneDrive sync that would burn the same
# upstream bandwidth the stream needs.
$MediaRoot   = 'C:\yt-loop-media'
$SourceDir   = Join-Path $MediaRoot 'source'      # your owned / licensed mp4s
$NormalDir   = Join-Path $MediaRoot 'normalized'  # written by 1_normalize.ps1
$PlaylistPath= Join-Path $MediaRoot 'playlist.txt'
$LogDir      = Join-Path $MediaRoot 'logs'

# --- Encode target -------------------------------------------------------
# 720p30 is the right default for a kids' toy loop: nobody needs 1080p for
# this, it halves CPU, and it fits inside a 1 TB/mo VPS transfer cap.
# See README "Bandwidth math" before raising these.
$Width       = 1280
$Height      = 720
$Fps         = 30
$VideoBitrate= '2500k'   # 720p30. Use 4500k for 1080p30 (~1.5 TB/mo!)
$BufSize     = '5000k'   # 2x bitrate
$AudioBitrate= '128k'
$AudioRate   = 44100     # safest for the FLV muxer YouTube ingests
$Preset      = 'veryfast'

# --- Ingest --------------------------------------------------------------
$IngestUrl   = 'rtmp://a.rtmp.youtube.com/live2'

# --- Behaviour -----------------------------------------------------------
# $true  = stream-copy the normalized files (near-zero CPU, but loop-boundary
#          timestamps are less forgiving; watch the first few cycles).
# $false = re-encode live. Bulletproof CBR + keyframe cadence. DEFAULT.
$CopyMode    = $false

# Seconds. Supervisor waits this long before the first restart attempt,
# doubling up to $MaxBackoff, and resets after a healthy run.
$MinBackoff  = 5
$MaxBackoff  = 60
