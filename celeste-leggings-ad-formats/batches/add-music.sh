#!/usr/bin/env bash
# Lay a music bed under a film, keeping its own audio underneath. 0 credits.
#
#   usage: add-music.sh <in.mp4> <out.mp4> <music.m4a>
#
# The supplied music measured -15 LUFS against these films' own ambience at
# -26 to -32 LUFS, so a straight mix would bury the film entirely. The music is
# normalised and set as the bed at 0.80 while the original is lifted to 0.55 and
# stays audible.
#
# The music is also shorter than the films, so it is looped and trimmed to the
# video's exact duration with a half-second fade at each end.
#
# NOTE ON RIGHTS: this music came from a reference video, not a licensed
# library. Before any of this runs as a paid ad, confirm the track is cleared -
# a reference is for matching the feel, not a licence to use the recording.
set -eu
IN="$1"; OUT="$2"; MUSIC="$3"

DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
FADE=$(python -c "print(max(0.0, float('$DUR') - 0.6))")

ffmpeg -y -loglevel error \
  -i "$IN" \
  -stream_loop -1 -i "$MUSIC" \
  -filter_complex "\
[1:a]atrim=0:${DUR},asetpts=PTS-STARTPTS,\
loudnorm=I=-14:TP=-1.5:LRA=11,\
afade=t=in:st=0:d=0.5,afade=t=out:st=${FADE}:d=0.6,volume=0.80[mus];\
[0:a]volume=0.55[orig];\
[mus][orig]amix=inputs=2:duration=first:dropout_transition=0,\
volume=2.4,alimiter=limit=0.95[a]" \
  -map 0:v -map "[a]" \
  -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart \
  -t "$DUR" \
  "$OUT"

echo "wrote $OUT"
