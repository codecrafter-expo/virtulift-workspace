#!/usr/bin/env bash
# price_study.sh - top-N videos for one Kalodata product -> where (and whether) each says a price.
#
#   bash price_study.sh <rows.json from kalo_list.js> <media dir> [top N, default 700]
#
# Media (several GB of other creators' videos) lives OUTSIDE OneDrive and outside the repo, e.g.
# C:/Users/keita/kalodata-media/p<product id>. Every stage is resumable: re-run the same command
# after a crash and finished work is skipped.
#
# Stages
#   1 dedupe rows            (ties past rank ~570 repeat across pages)
#   2 kalo_fetch.py          Kalodata CDN, no auth, 32 threads        (~1 min)
#   3 kalo_fetch_tt.py       TikTok for the rest, cookie jar/thread    (~7 min / 1,000 ids)
#   4 kalo_verify.py         ffprobe gate -> MANIFEST.json
#   5 price_asr.py + price_ocr.py scan, in parallel on the GPU          (~2.5 h for 700 here)
#   6 price_classify.py      first pass -> dense_windows.json
#   7 price_ocr.py dense     4 fps around every hit and every spoken price
#   8 price_classify.py      final, applying review.json if present
#   9 price_review_sheets.py contact sheets for the low-confidence on-screen numbers
# Then: look at the sheets, write decisions into <media>/review.json, re-run stage 8 only:
#   bash price_study.sh <rows.json> <media dir> <N> classify
set -euo pipefail

ROWS="$1"; M="$2"; TOP="${3:-700}"; ONLY="${4:-}"
T="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VE=/c/Users/keita/.venvs/video-edit/Scripts/python.exe     # faster-whisper, openpyxl
OG=/c/Users/keita/.venvs/ocr-gpu/Scripts/python.exe        # onnxruntime-gpu 1.22 (CUDA 12)
REP="$M/report"
mkdir -p "$M" "$REP"

classify() {
  "$VE" -I "$T/price_classify.py" --manifest "$M/MANIFEST.json" --asr "$M/asr" --ocr "$M/ocr" \
        --ocr-dense "$M/ocr_dense" --review "$M/review.json" --out "$REP" --top "$TOP"
}

dense() {
  "$OG" -I "$T/price_ocr.py" dense --manifest "$M/MANIFEST.json" --videos "$M/videos" --out "$M/ocr_dense" \
        --windows "$REP/dense_windows.json" --top "$TOP" 2>&1 | grep -v -i -E "warn|nvrtc" | tail -1
}

# Re-classify after a rule change or new review.json. New rules can create new hits, so densify
# any video that has none yet (finished videos are skipped), then classify again.
if [ "$ONLY" = "classify" ]; then classify > /dev/null; dense; classify; exit 0; fi

echo "== 1 dedupe"
python -I - "$ROWS" "$M/rows.json" <<'EOF'
import json, sys
rows = json.load(open(sys.argv[1], encoding="utf-8"))
seen, out = set(), []
for r in rows:
    if r["id"] in seen:
        continue
    seen.add(r["id"]); r["kalo_rank"] = r["rank"]; r["rank"] = len(out) + 1; out.append(r)
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
print(len(rows), "rows ->", len(out), "unique")
EOF

echo "== 2 Kalodata CDN"
python -I "$T/kalo_fetch.py" --meta "$M/rows.json" --outdir "$M/videos" --workers 32 | tail -1
python -I - "$M" <<'EOF'
import json, sys
m = json.load(open(sys.argv[1] + "/videos/_manifest.json", encoding="utf-8"))
r = [x for x in m if x["status"] not in ("ok", "exists")]
json.dump(r, open(sys.argv[1] + "/retry_tt.json", "w", encoding="utf-8"))
print(len(r), "left for TikTok")
EOF

echo "== 3 TikTok"
python -I "$T/kalo_fetch_tt.py" --meta "$M/retry_tt.json" --outdir "$M/videos" --workers 8 | tail -1

echo "== 4 verify"
python -I "$T/kalo_verify.py" --meta "$M/rows.json" --videos "$M/videos" --workers 12 | tail -6

echo "== 5 speech + on-screen text (parallel, GPU)"
"$VE" "$T/price_asr.py" --manifest "$M/MANIFEST.json" --videos "$M/videos" --out "$M/asr" --top "$TOP" > "$M/asr.log" 2>&1 &
P1=$!
"$OG" -I "$T/price_ocr.py" scan --manifest "$M/MANIFEST.json" --videos "$M/videos" --out "$M/ocr" --top "$TOP" > "$M/ocr.log" 2>&1 &
P2=$!
wait $P1; wait $P2
grep -v -i -E "warn|nvrtc" "$M/asr.log" | tail -1
grep -v -i -E "warn|nvrtc" "$M/ocr.log" | tail -1

echo "== 6 first classify"
classify > /dev/null

echo "== 7 dense OCR around hits"
dense

echo "== 8 classify"
classify

echo "== 9 review sheets"
"$VE" -I "$T/price_review_sheets.py" --candidates "$REP/review_candidates.json" --videos "$M/videos" --out "$REP/review_sheets"
echo "done -> $REP/price_study.xlsx"
