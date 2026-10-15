#!/usr/bin/env bash
# Wait on a Higgsfield job and save its result to an exact path.
#
# `generate wait` has no --output, so the URL comes out of the JSON. The
# payload carries a _min.webp preview as well as the full-resolution
# result_url; pick_result_url.py prefers the latter.
#
# The saved file is decoded before it is accepted. A byte count is not evidence
# that an image is intact - an earlier download in this project came back 6.8MB
# of corruption that still probed as a valid file.
#
#   usage: fetch-render.sh <job_id> <out_path>
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

HERE="$(cd "$(dirname "$0")" && pwd)"
ID="${1:?usage: fetch-render.sh <job_id> <out_path>}"
OUT="${2:?usage: fetch-render.sh <job_id> <out_path>}"

J=$(higgsfield generate wait "$ID" --quiet --json --timeout 15m 2>&1)
URL=$(printf '%s' "$J" | python "$HERE/pick_result_url.py")

if [ -z "$URL" ]; then
  echo "FAILED $ID - no result url"
  printf '%s\n' "$J" | tail -3
  exit 1
fi

mkdir -p "$(dirname "$OUT")"
curl -sL "$URL" -o "$OUT.dl"
python "$HERE/save_jpeg.py" "$OUT.dl" "$OUT" || { echo "FAILED $ID - undecodable"; exit 1; }
rm -f "$OUT.dl"
