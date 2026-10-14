#!/usr/bin/env bash
# Composite the selfie unboxing's captions. 0 credits.
#
#   usage: apply-selfie-captions.sh <in.mp4> <out.mp4> <captions_dir>
#
# Subtitle windows follow the film's own spoken lines, taken from its prompt's
# ACTION TIMING. The header swaps to the offer in the final shot, as the
# reference does.
#
# NOTE: every PNG input needs `-loop 1`, or it is a single frame at t=0 and
# nothing appears; with `-loop 1` each stream is infinite, so every overlay
# needs `shortest=1`.
set -eu
IN="$1"; OUT="$2"; C="$3"

ffmpeg -y -loglevel error \
  -i "$IN" \
  -loop 1 -i "$C/head_main.png" \
  -loop 1 -i "$C/head_offer.png" \
  -loop 1 -i "$C/s0.png" -loop 1 -i "$C/s1.png" -loop 1 -i "$C/s2.png" -loop 1 -i "$C/s3.png" \
  -loop 1 -i "$C/s4.png" -loop 1 -i "$C/s5.png" -loop 1 -i "$C/s6.png" -loop 1 -i "$C/s7.png" \
  -filter_complex "\
[0:v]scale=1080:1920,format=rgba,setpts=PTS-STARTPTS[base];\
[1:v]format=rgba,fade=t=in:st=0.3:d=0.35:alpha=1,setpts=PTS-STARTPTS[hm];\
[2:v]format=rgba,fade=t=in:st=11.2:d=0.3:alpha=1,setpts=PTS-STARTPTS[ho];\
[3:v]format=rgba,setpts=PTS-STARTPTS[a0];\
[4:v]format=rgba,setpts=PTS-STARTPTS[a1];\
[5:v]format=rgba,setpts=PTS-STARTPTS[a2];\
[6:v]format=rgba,setpts=PTS-STARTPTS[a3];\
[7:v]format=rgba,setpts=PTS-STARTPTS[a4];\
[8:v]format=rgba,setpts=PTS-STARTPTS[a5];\
[9:v]format=rgba,setpts=PTS-STARTPTS[a6];\
[10:v]format=rgba,setpts=PTS-STARTPTS[a7];\
[base][hm]overlay=0:0:enable='between(t,0.3,11.2)':shortest=1[b1];\
[b1][ho]overlay=0:0:enable='gte(t,11.2)':shortest=1[b2];\
[b2][a0]overlay=0:0:enable='between(t,0.5,3.6)':shortest=1[b3];\
[b3][a1]overlay=0:0:enable='between(t,4.0,5.5)':shortest=1[b4];\
[b4][a2]overlay=0:0:enable='between(t,5.8,7.3)':shortest=1[b5];\
[b5][a3]overlay=0:0:enable='between(t,7.6,8.5)':shortest=1[b6];\
[b6][a4]overlay=0:0:enable='between(t,8.6,9.1)':shortest=1[b7];\
[b7][a5]overlay=0:0:enable='between(t,9.4,10.9)':shortest=1[b8];\
[b8][a6]overlay=0:0:enable='between(t,11.3,12.8)':shortest=1[b9];\
[b9][a7]overlay=0:0:enable='between(t,13.0,13.9)':shortest=1[v]" \
  -map "[v]" -map 0:a? \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart \
  "$OUT"

echo "wrote $OUT"
