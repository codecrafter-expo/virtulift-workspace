#!/usr/bin/env bash
# Composite the ugc multi-look plate. 0 credits.
#
#   usage: apply-hero-plate.sh <in.mp4> <out.mp4> <plate.png>
#
# The block is PERSISTENT - on screen from 0.3s to the last frame, as the source
# jersey film carries its offer for 100% of its runtime.
#
# NOTE: a PNG input needs `-loop 1`, or it is a single frame at t=0 and nothing
# appears. With `-loop 1` the stream is infinite, so the overlay needs
# `shortest=1`.
set -eu
IN="$1"; OUT="$2"; PLATE="$3"

ffmpeg -y -loglevel error \
  -i "$IN" -loop 1 -i "$PLATE" \
  -filter_complex "\
[0:v]scale=1080:1920,format=rgba,setpts=PTS-STARTPTS[base];\
[1:v]format=rgba,fade=t=in:st=0.3:d=0.45:alpha=1,setpts=PTS-STARTPTS[p];\
[base][p]overlay=0:0:enable='gte(t,0.3)':shortest=1[v]" \
  -map "[v]" -map 0:a? \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart \
  "$OUT"
echo "wrote $OUT"
