#!/usr/bin/env bash
# Rebuild every film with the two-placement text: band for the opening, the
# composed placement after. 0 credits - this is all local compositing.
#
#   usage: build-replate.sh <work_dir> <out_dir>
#     work_dir  holds src/ (the clean pre-text renders) and plates/{band,orig}/
#     out_dir   where the finished films land
#
# AUDIO. The clean renders carry only what Seedance generated; the published
# films also carry a music bed mixed in afterwards. Rather than re-derive that
# mix, the finished audio is copied straight off the published film. Exact, and
# it cannot drift from what was approved.
#
# hero-20s is deliberately absent. Its clean pre-text render is gone - not on
# disk and not in the Higgsfield job list, where the only 20s job is the
# 480x854 draft (and the published film is not that draft upscaled; it carries
# about ten times the fine detail). It cannot be rebuilt without re-rendering
# the source, so it is left exactly as published.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
W="${1:?usage: build-replate.sh <work_dir> <out_dir>}"
OUT="${2:?usage: build-replate.sh <work_dir> <out_dir>}"
APP=/c/Users/keita/OneDrive/Desktop/leggings-ad-library/workflow/video
B="$W/plates/band"; O="$W/plates/orig"
TMP="$W/tmp"; mkdir -p "$OUT" "$TMP"

# mux <silent_video> <film_with_the_wanted_audio> <final>
mux () {
  if ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$2" | grep -q .; then
    ffmpeg -y -loglevel error -i "$1" -i "$2" \
      -map 0:v -map 1:a -c:v copy -c:a copy -shortest "$3"
  else
    cp "$1" "$3"
  fi
}

run () {  # run <name> <then the compositing command...>
  name="$1"; shift
  echo "### $name"
  "$@"
  mux "$TMP/$name.mp4" "$APP/$name.mp4" "$OUT/$name.mp4"
}

run elevator          bash "$HERE/apply-elevator-dual.sh" \
    "$W/src/elevator.mp4" "$TMP/elevator.mp4" "$B/elevator" "$O/elevator"

run hero-12s          bash "$HERE/apply-dual-plate.sh" \
    "$W/src/hero12.mp4" "$TMP/hero-12s.mp4" "$B/hero/hero_plate.png" "$O/hero/hero_plate.png"

run hypermotion       bash "$HERE/apply-hypermotion-dual.sh" \
    "$W/src/hyper.mp4" "$TMP/hypermotion.mp4" "$B/hyper" "$O/hyper"

run ugc-multilook-1   bash "$HERE/apply-dual-plate.sh" \
    "$W/src/ugc1.mp4" "$TMP/ugc-multilook-1.mp4" "$B/graphics.png" "$O/graphics.png"

run ugc-multilook-2   bash "$HERE/apply-dual-plate.sh" \
    "$W/src/ugc2.mp4" "$TMP/ugc-multilook-2.mp4" "$B/graphics.png" "$O/graphics.png"

run unboxing-desk     bash "$HERE/apply-dual-plate.sh" \
    "$W/src/unbox_desk.mp4" "$TMP/unboxing-desk.mp4" \
    "$B/unboxing/unboxing_plate.png" "$O/unboxing/unboxing_plate.png"

run unboxing-selfie   bash "$HERE/apply-selfie-dual.sh" \
    "$W/src/unbox_selfie.mp4" "$TMP/unboxing-selfie.mp4" "$B/selfie" "$O/selfie"

# carried over untouched, for the reason in the header
cp "$APP/hero-20s.mp4" "$OUT/hero-20s.mp4"
echo "### hero-20s  carried over unchanged (no clean source)"

echo
for f in "$OUT"/*.mp4; do
  printf "  %-24s %s\n" "$(basename "$f")" \
    "$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height \
       -show_entries format=duration -of csv=p=0 "$f" | tr '\n' ' ')"
done
