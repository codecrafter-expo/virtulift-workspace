#!/usr/bin/env bash
# Composite the persistent elevator offer block. 0 credits.
#
#   usage: apply-elevator-plate.sh <in.mp4> <out.mp4> <cards_dir>
#
# The block is PERSISTENT - on screen from 0.2s to the last frame, like the
# source, which carries its offer for 100% of its runtime. Stage 1 is the hero
# line alone; the full block joins at 1.0s, matching the source's reveal.
#
# NOTE: every PNG input needs `-loop 1`. Without it a still is a single frame
# at t=0, so nothing appears. With it the stream is infinite, so every overlay
# needs `shortest=1`.
set -eu

IN="$1"; OUT="$2"; C="$3"

ffmpeg -y -loglevel error \
  -i "$IN" \
  -loop 1 -i "$C/plate_s1.png" \
  -loop 1 -i "$C/plate_full.png" \
  -filter_complex "\
[0:v]scale=1080:1920,format=rgba,setpts=PTS-STARTPTS[base];\
[1:v]format=rgba,fade=t=in:st=0.2:d=0.35:alpha=1,setpts=PTS-STARTPTS[s1];\
[2:v]format=rgba,fade=t=in:st=1.0:d=0.40:alpha=1,setpts=PTS-STARTPTS[s2];\
[base][s1]overlay=0:0:enable='between(t,0.2,1.3)':shortest=1[b1];\
[b1][s2]overlay=0:0:enable='gte(t,1.0)':shortest=1[v]" \
  -map "[v]" -map 0:a? \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart \
  "$OUT"

echo "wrote $OUT"
