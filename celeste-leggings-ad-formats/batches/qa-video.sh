#!/usr/bin/env bash
# QA a generated video against the article target.
# usage: qa.sh <video.mp4> <label>
V="$1"; LABEL="${2:-qa}"
P="C:/Users/keita/AppData/Local/Temp/claude/C--Users-keita-OneDrive-Desktop--claude-worktrees-celeste-leggings-ad-skill-a737af/c20c5643-a01f-455b-9c45-6005c3e58cfa"
OUT="$P/scratchpad/qa/$LABEL"
rm -rf "$OUT"; mkdir -p "$OUT"

echo "=============================================="
echo "QA: $LABEL"
echo "=============================================="
echo "--- specs ---"
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames \
  -show_entries format=duration -of default=nw=1 "$V"

echo "--- scene cuts (target: 7.125s and 9.042s) ---"
ffmpeg -i "$V" -filter:v "select='gt(scene,0.25)',showinfo" -f null - 2>&1 \
  | grep -oE 'pts_time:[0-9.]+' | sed 's/pts_time://' | awk '{printf "  %.2fs\n",$1}'

echo "--- stage frames ---"
i=1
for t in 0.0 0.5 3.0 5.0 6.9 7.4 8.5 9.3 11.0 12.6; do
  ffmpeg -y -loglevel error -ss "$t" -i "$V" -frames:v 1 -vf "scale=300:-2" \
    "$OUT/f$(printf '%02d' $i).png" 2>/dev/null
  i=$((i+1))
done
ffmpeg -y -loglevel error -i "$OUT/f%02d.png" \
  -filter_complex "tile=5x2:margin=6:padding=6:color=white" "$OUT/sheet.png"
echo "  sheet -> $OUT/sheet.png"

echo "--- opening frame at full res (product-close check) ---"
ffmpeg -y -loglevel error -ss 0.1 -i "$V" -frames:v 1 -vf "scale=560:-2" "$OUT/open.png"
echo "  open -> $OUT/open.png"
