#!/usr/bin/env bash
# finish.sh - run the rest of the pipeline to completion, unattended.
#
# Stages are deliberately SEQUENTIAL. Detection and QC both load a speech model per worker
# (~620MB each); running them at the same time exhausts RAM and QC dies with
# "mkl_malloc: failed to allocate memory" - which looks like a quality failure but isn't.
set -u
cd "$(dirname "$0")/.." || exit 1
LOG=data/finish.log
say(){ echo "[$(date +%H:%M:%S)] $*" | tee -a "$LOG"; }

# 1. wait for any detect.py already running to exit.
#    Git Bash on Windows has no pgrep, and `tasklist` only shows "python.exe" - it cannot
#    see which SCRIPT a process is running. Both failure modes silently return "nothing
#    running", which is how a second detect.py once launched on top of a live one and OOM-ed
#    the box. PowerShell is the only thing here that can match on the command line.
count_proc(){
  powershell -NoProfile -Command \
    "@(Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { \$_.CommandLine -like '*$1*' }).Count" \
    2>/dev/null | tr -d '[:space:]'
}
say "waiting for in-flight detect.py ..."
for _ in $(seq 1 720); do
  n=$(count_proc 'detect.py')
  case "$n" in ''|*[!0-9]*) say "cannot read process list - refusing to start a second pass"; exit 1;; esac
  [ "$n" -eq 0 ] && break
  sleep 20
done
say "no detect.py in flight"

# 2. second detect pass - picks up anything downloaded after the first pass started
say "detect pass 2 ..."
python tools/detect.py --limit 250 --workers 5 >> data/detect_stdout.log 2>&1
say "detections on disk: $(ls data/detections 2>/dev/null | wc -l)"

# 3. edit everything that now has a detection
say "edit ..."
python tools/edit.py --limit 250 --workers 6 >> data/edit_stdout.log 2>&1
say "edited on disk: $(ls edited 2>/dev/null | wc -l)"

# 4. QC the finished files (alone, so it has the RAM)
say "qc ..."
python tools/qc_edits.py --workers 4 >> data/qc_stdout.log 2>&1
say "$(tail -1 data/qc_stdout.log)"

# 5. rebuild the review page
python tools/build_gallery.py >> "$LOG" 2>&1
say "DONE - open site/review.html"
