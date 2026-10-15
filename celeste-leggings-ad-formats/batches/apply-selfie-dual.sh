#!/usr/bin/env bash
# Selfie unboxing: yellow headline, offer headline, eight timed subtitles.
#
#   usage: apply-selfie-dual.sh <in.mp4> <out.mp4> <band_dir> <orig_dir>
#
# PLACEMENT SPLIT. head_main is on screen from 0.3s to 11.2s, so it hands over
# at SWITCH: band first, composed placement after. Everything else is a
# discrete card and takes the placement of its START, whole:
#   s0   starts 0.5s  -> band
#   s1-7 start >4.0s  -> composed
#   head_offer starts 11.2s -> composed
# A card is never split mid-life. s0 leaving at the band height and s1 arriving
# at the composed height is a change of caption, not a jump of one caption.
set -eu
IN="$1"; OUT="$2"; B="$3"; O="$4"
SWITCH="${5:-2.0}"

ffmpeg -y -loglevel error \
  -i "$IN" \
  -loop 1 -i "$B/head_main.png" \
  -loop 1 -i "$O/head_main.png" \
  -loop 1 -i "$O/head_offer.png" \
  -loop 1 -i "$B/s0.png" \
  -loop 1 -i "$O/s1.png" -loop 1 -i "$O/s2.png" -loop 1 -i "$O/s3.png" \
  -loop 1 -i "$O/s4.png" -loop 1 -i "$O/s5.png" -loop 1 -i "$O/s6.png" \
  -loop 1 -i "$O/s7.png" \
  -filter_complex "\
[0:v]scale=1080:1920,format=rgba,setpts=PTS-STARTPTS[base];\
[1:v]format=rgba,setpts=PTS-STARTPTS[hmb];\
[2:v]format=rgba,setpts=PTS-STARTPTS[hmo];\
[3:v]format=rgba,setpts=PTS-STARTPTS[ho];\
[4:v]format=rgba,setpts=PTS-STARTPTS[a0];\
[5:v]format=rgba,setpts=PTS-STARTPTS[a1];\
[6:v]format=rgba,setpts=PTS-STARTPTS[a2];\
[7:v]format=rgba,setpts=PTS-STARTPTS[a3];\
[8:v]format=rgba,setpts=PTS-STARTPTS[a4];\
[9:v]format=rgba,setpts=PTS-STARTPTS[a5];\
[10:v]format=rgba,setpts=PTS-STARTPTS[a6];\
[11:v]format=rgba,setpts=PTS-STARTPTS[a7];\
[base][hmb]overlay=0:0:enable='between(t,0.3,$SWITCH)':shortest=1[b1];\
[b1][hmo]overlay=0:0:enable='between(t,$SWITCH,11.2)':shortest=1[b2];\
[b2][ho]overlay=0:0:enable='gte(t,11.2)':shortest=1[b3];\
[b3][a0]overlay=0:0:enable='between(t,0.5,3.6)':shortest=1[b4];\
[b4][a1]overlay=0:0:enable='between(t,4.0,5.5)':shortest=1[b5];\
[b5][a2]overlay=0:0:enable='between(t,5.8,7.3)':shortest=1[b6];\
[b6][a3]overlay=0:0:enable='between(t,7.6,8.5)':shortest=1[b7];\
[b7][a4]overlay=0:0:enable='between(t,8.6,9.1)':shortest=1[b8];\
[b8][a5]overlay=0:0:enable='between(t,9.4,10.9)':shortest=1[b9];\
[b9][a6]overlay=0:0:enable='between(t,11.3,12.8)':shortest=1[b10];\
[b10][a7]overlay=0:0:enable='between(t,13.0,13.9)':shortest=1[v]" \
  -map "[v]" -map 0:a? \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart \
  "$OUT"
echo "wrote $OUT"
