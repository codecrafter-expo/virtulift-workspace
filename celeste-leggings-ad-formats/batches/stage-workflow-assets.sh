#!/usr/bin/env bash
# Stage every final render into the ad-library app's Higgsfield Workflow tab.
#
# Images are re-encoded to 1080-wide JPEG: the source PNGs total 44.7 MB and the
# app is already 127 MB, and a Vercel deploy ships the whole tree every time.
# Videos are copied untouched - they are the deliverables and people will want
# to download them.
#
#   usage: stage-workflow-assets.sh
set -eu

APP="C:/Users/keita/OneDrive/Desktop/leggings-ad-library"
S="C:/Users/keita/AppData/Local/Temp/claude/C--Users-keita-OneDrive-Desktop--claude-worktrees-celeste-leggings-ad-skill-a737af/c20c5643-a01f-455b-9c45-6005c3e58cfa/scratchpad"
B="C:/Users/keita/OneDrive/Desktop/.claude/worktrees/celeste-leggings-ad-skill-a737af/celeste-leggings-ad-formats/batches"
OUT="$APP/workflow"

mkdir -p "$OUT/video" "$OUT/img" "$OUT/poster"

copy_video () {  # src, name
  [ -f "$1" ] || { echo "  MISSING video: $1"; return 0; }
  cp "$1" "$OUT/video/$2.mp4"
  ffmpeg -y -loglevel error -ss 1.0 -i "$1" -frames:v 1 -vf "scale=540:-1" -q:v 5 "$OUT/poster/$2.jpg"
  printf "  video  %-26s %5.1f MB\n" "$2" "$(python -c "import os;print(round(os.path.getsize('$1')/1048576,1))")"
}

copy_image () {  # src, name
  [ -f "$1" ] || { echo "  MISSING image: $1"; return 0; }
  ffmpeg -y -loglevel error -i "$1" -vf "scale='min(1080,iw)':-1" -q:v 4 "$OUT/img/$2.jpg"
  printf "  image  %-26s %5.0f KB\n" "$2" "$(python -c "import os;print(round(os.path.getsize('$OUT/img/$2.jpg')/1024))")"
}

echo "VIDEOS"
copy_video "$S/graphics/hero12_FULL_plated.mp4"      hero-12s
copy_video "$S/graphics/hero20_plated.mp4"           hero-20s
copy_video "$S/graphics/elevator_FINAL.mp4"          elevator
copy_video "$S/graphics/unbox_FULL_plated.mp4"       unboxing-desk
copy_video "$S/graphics/unbox_selfie_captioned.mp4"  unboxing-selfie
copy_video "$S/graphics/hyper_FULL_plated.mp4"       hypermotion
copy_video "$S/graphics/leg4_music.mp4"              ugc-multilook-1
copy_video "$S/graphics/leg5_music.mp4"              ugc-multilook-2

echo "STATICS - article layouts"
copy_image "$S/statics2/A-floating.png"  static-floating
copy_image "$S/statics2/B-selfie.png"    static-selfie
copy_image "$S/statics2/C-stack.png"     static-stack

echo "STATICS - three formats"
copy_image "$S/statics/1-callout.png"    static-callout
copy_image "$S/statics/2-review.png"     static-review
copy_image "$S/statics/3-offer.png"      static-offer

echo "STATICS - 2026-10-12 batch"
copy_image "$B/2026-10-12-renders/ad1-callout-pockets.png"     oct12-callout-pockets
copy_image "$B/2026-10-12-renders/ad2-callout-three-days.png"  oct12-callout-three-days
copy_image "$B/2026-10-12-renders/ad3-review-true-to-size.png" oct12-review-true-to-size
copy_image "$B/2026-10-12-renders/ad4-stretch-opacity.png"     oct12-stretch-opacity
copy_image "$B/2026-10-12-renders/ad5-offer-b1g1f.png"         oct12-offer-b1g1f

echo "REFERENCE ASSETS"
copy_image "$S/hardcut-sheets/model_v5.png"   ref-model-phone-real
copy_image "$S/hardcut-sheets/model_v4.png"   ref-model-athletic
copy_image "$S/hardcut-sheets/product.png"    ref-legging-flat
copy_image "$S/hardcut-sheets/ub_box2.png"    ref-box-branded
copy_image "$S/hardcut-sheets/ub_black2.png"  ref-colour-black
copy_image "$S/hardcut-sheets/ub_red2.png"    ref-colour-red
copy_image "$S/hardcut-sheets/ub_almond.png"  ref-colour-almond
copy_image "$B/2026-10-12-refs/ref1_home.png"    ref-oct12-home
copy_image "$B/2026-10-12-refs/ref2_gym.png"     ref-oct12-gym
copy_image "$B/2026-10-12-refs/ref3_travel.png"  ref-oct12-travel

echo
echo "staged into $OUT"
du -sh "$OUT"
