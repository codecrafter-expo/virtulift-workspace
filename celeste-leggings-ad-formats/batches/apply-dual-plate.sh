#!/usr/bin/env bash
# Composite a PERSISTENT text plate that changes placement at SWITCH. 0 credits.
#
#   usage: apply-dual-plate.sh <in.mp4> <out.mp4> <band.png> <orig.png> [start] [switch]
#
# WHY TWO PLATES. Lifting the copy into the placement-safe band keeps it clear
# of Meta's chrome, but on a legging ad the lower two thirds IS the product, so
# the band puts the block straight over the model. The film therefore opens in
# the band placement, where the hook has to survive chrome, and returns to the
# composed placement at SWITCH, where the garment has to be visible.
#
# The handover is a hard swap on one frame, not a cross-fade: two copies of the
# same words dissolving through each other reads as a mistake. The band plate
# keeps its fade-in so the open still arrives softly.
#
# NOTE: a PNG input needs `-loop 1`, or it is a single frame at t=0 and nothing
# appears. With `-loop 1` the stream is infinite, so every overlay needs
# `shortest=1`.
set -eu
IN="$1"; OUT="$2"; BAND="$3"; ORIG="$4"
START="${5:-0.3}"; SWITCH="${6:-2.0}"

ffmpeg -y -loglevel error \
  -i "$IN" -loop 1 -i "$BAND" -loop 1 -i "$ORIG" \
  -filter_complex "\
[0:v]scale=1080:1920,format=rgba,setpts=PTS-STARTPTS[base];\
[1:v]format=rgba,fade=t=in:st=$START:d=0.45:alpha=1,setpts=PTS-STARTPTS[pb];\
[2:v]format=rgba,setpts=PTS-STARTPTS[po];\
[base][pb]overlay=0:0:enable='between(t,$START,$SWITCH)':shortest=1[b1];\
[b1][po]overlay=0:0:enable='gte(t,$SWITCH)':shortest=1[v]" \
  -map "[v]" -map 0:a? \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart \
  "$OUT"
echo "wrote $OUT"
