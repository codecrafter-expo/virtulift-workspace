#!/usr/bin/env bash
# Composite the timed hyper-motion text plates onto a render. 0 credits.
#
#   usage: apply-hypermotion-cards.sh <in.mp4> <out.mp4> <cards_dir>
#
# Card timings follow the beat boundaries of the hyper-motion film. The water
# beat is deliberately left clean — a card-free beat gives the splash its moment
# and the landing page makes no washing claim to support one.
#
# NOTE: every PNG input needs `-loop 1`. Without it a still is a single frame at
# t=0, so the timed fades never fire and nothing appears.
set -eu

IN="$1"; OUT="$2"; C="$3"

ffmpeg -y -loglevel error \
  -i "$IN" \
  -loop 1 -i "$C/label.png" \
  -loop 1 -i "$C/c0_title.png" \
  -loop 1 -i "$C/c1_shape.png" \
  -loop 1 -i "$C/c2_pocket.png" \
  -loop 1 -i "$C/c3_stays.png" \
  -loop 1 -i "$C/c4_free.png" \
  -filter_complex "\
[0:v]scale=1080:1920,format=rgba,setpts=PTS-STARTPTS[base];\
[1:v]format=rgba,fade=t=in:st=0.3:d=0.4:alpha=1,setpts=PTS-STARTPTS[lbl];\
[2:v]format=rgba,fade=t=in:st=0.5:d=0.5:alpha=1,fade=t=out:st=1.9:d=0.3:alpha=1,setpts=PTS-STARTPTS[t0];\
[3:v]format=rgba,fade=t=in:st=3.5:d=0.3:alpha=1,fade=t=out:st=4.5:d=0.3:alpha=1,setpts=PTS-STARTPTS[t1];\
[4:v]format=rgba,fade=t=in:st=5.0:d=0.3:alpha=1,fade=t=out:st=6.4:d=0.3:alpha=1,setpts=PTS-STARTPTS[t2];\
[5:v]format=rgba,fade=t=in:st=9.7:d=0.3:alpha=1,fade=t=out:st=11.9:d=0.3:alpha=1,setpts=PTS-STARTPTS[t3];\
[6:v]format=rgba,fade=t=in:st=12.7:d=0.4:alpha=1,setpts=PTS-STARTPTS[t4];\
[base][lbl]overlay=0:0:shortest=1[b1];\
[b1][t0]overlay=0:0:enable='between(t,0.3,2.3)':shortest=1[b2];\
[b2][t1]overlay=0:0:enable='between(t,3.4,4.85)':shortest=1[b3];\
[b3][t2]overlay=0:0:enable='between(t,4.9,6.8)':shortest=1[b4];\
[b4][t3]overlay=0:0:enable='between(t,9.6,12.3)':shortest=1[b5];\
[b5][t4]overlay=0:0:enable='between(t,12.6,15.1)':shortest=1[v]" \
  -map "[v]" -map 0:a? \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart \
  "$OUT"

echo "wrote $OUT"
