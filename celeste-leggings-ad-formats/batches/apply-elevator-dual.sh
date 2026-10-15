#!/usr/bin/env bash
# Elevator film: two-stage reveal, with the placement handover at SWITCH.
#
#   usage: apply-elevator-dual.sh <in.mp4> <out.mp4> <band_dir> <orig_dir>
#
# The film reveals hero line 1 alone (plate_s1, 0.2-1.3s) and the rest joins
# about a second later (plate_full, from 1.0s onward).
#
# PLACEMENT SPLIT. plate_s1 lives and dies inside the opening, so it is band
# throughout - splitting it would move a card 0.3s before it leaves, which
# reads as a glitch rather than a design. plate_full runs to the last frame, so
# it is the one that hands over: band from 1.0 to SWITCH, composed placement
# after. In the composed placement the block sits at y 0.030-0.191, above the
# heroine in every one of the 120 sampled frames.
set -eu
IN="$1"; OUT="$2"; B="$3"; O="$4"
SWITCH="${5:-2.0}"

ffmpeg -y -loglevel error \
  -i "$IN" \
  -loop 1 -i "$B/plate_s1.png" \
  -loop 1 -i "$B/plate_full.png" \
  -loop 1 -i "$O/plate_full.png" \
  -filter_complex "\
[0:v]scale=1080:1920,format=rgba,setpts=PTS-STARTPTS[base];\
[1:v]format=rgba,fade=t=in:st=0.2:d=0.35:alpha=1,setpts=PTS-STARTPTS[s1];\
[2:v]format=rgba,fade=t=in:st=1.0:d=0.40:alpha=1,setpts=PTS-STARTPTS[fb];\
[3:v]format=rgba,setpts=PTS-STARTPTS[fo];\
[base][s1]overlay=0:0:enable='between(t,0.2,1.3)':shortest=1[b1];\
[b1][fb]overlay=0:0:enable='between(t,1.0,$SWITCH)':shortest=1[b2];\
[b2][fo]overlay=0:0:enable='gte(t,$SWITCH)':shortest=1[v]" \
  -map "[v]" -map 0:a? \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart \
  "$OUT"
echo "wrote $OUT"
