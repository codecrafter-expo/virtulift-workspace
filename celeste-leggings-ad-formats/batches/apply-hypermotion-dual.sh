#!/usr/bin/env bash
# Hyper-motion film: standing label plus five timed cards.
#
#   usage: apply-hypermotion-dual.sh <in.mp4> <out.mp4> <band_dir> <orig_dir>
#
# PLACEMENT SPLIT. The ULTRASCULPT label stands for the whole film, so it hands
# over at SWITCH. The cards take the placement of their START, whole:
#   c0_title  0.3-2.3s   -> band   (the opening hook)
#   c1 3.4s, c2 4.9s, c3 9.6s, c4 12.6s -> composed
# c0 is not split at 2.0: it would move 0.3s before it leaves.
#
# The closing card carries the 58% pill, which in the composed placement sits
# at y 1540 - below the plinth, clear of both the leggings and the phone in the
# pocket shot the card also plays over. See placement.py for the measurement.
set -eu
IN="$1"; OUT="$2"; B="$3"; O="$4"
SWITCH="${5:-2.0}"

ffmpeg -y -loglevel error \
  -i "$IN" \
  -loop 1 -i "$B/label.png" \
  -loop 1 -i "$O/label.png" \
  -loop 1 -i "$B/c0_title.png" \
  -loop 1 -i "$O/c1_shape.png" \
  -loop 1 -i "$O/c2_pocket.png" \
  -loop 1 -i "$O/c3_stays.png" \
  -loop 1 -i "$O/c4_free.png" \
  -filter_complex "\
[0:v]scale=1080:1920,format=rgba,setpts=PTS-STARTPTS[base];\
[1:v]format=rgba,setpts=PTS-STARTPTS[lb];\
[2:v]format=rgba,setpts=PTS-STARTPTS[lo];\
[3:v]format=rgba,setpts=PTS-STARTPTS[t0];\
[4:v]format=rgba,setpts=PTS-STARTPTS[t1];\
[5:v]format=rgba,setpts=PTS-STARTPTS[t2];\
[6:v]format=rgba,setpts=PTS-STARTPTS[t3];\
[7:v]format=rgba,setpts=PTS-STARTPTS[t4];\
[base][lb]overlay=0:0:enable='lt(t,$SWITCH)':shortest=1[b0];\
[b0][lo]overlay=0:0:enable='gte(t,$SWITCH)':shortest=1[b1];\
[b1][t0]overlay=0:0:enable='between(t,0.3,2.3)':shortest=1[b2];\
[b2][t1]overlay=0:0:enable='between(t,3.4,4.85)':shortest=1[b3];\
[b3][t2]overlay=0:0:enable='between(t,4.9,6.8)':shortest=1[b4];\
[b4][t3]overlay=0:0:enable='between(t,9.6,12.3)':shortest=1[b5];\
[b5][t4]overlay=0:0:enable='between(t,12.6,15.1)':shortest=1[v]" \
  -map "[v]" -map 0:a? \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart \
  "$OUT"
echo "wrote $OUT"
