"""Prepare the videos that need a new mute to be re-detected and re-edited.

detect.py skips a video that already has a detection json, and edit.py skips one that
already has an output file. Both skips are right for a resumable run and wrong here, so
the stale artefacts have to be moved out of the way -- and KEPT, because an edit built on
a detection I have replaced is the only record of what the old pipeline believed.

Re-editing always starts from the ORIGINAL video, never from the file in edited/. Muting
an already-muted render would stack a second generation of AAC on the whole track to add
one span of silence.
"""
import json, os, shutil, sys

FLAGS = 'mangled_flags.json'
DET = 'detections'
EDITED = 'edited'
BK = '_prefix_backup'

rows = json.load(open(FLAGS, encoding='utf-8'))
os.makedirs(os.path.join(BK, 'detections'), exist_ok=True)
os.makedirs(os.path.join(BK, 'edited'), exist_ok=True)

moved_det = moved_ed = 0
for r in rows:
    vid = r['video_id']
    d = os.path.join(DET, vid + '.json')
    if os.path.exists(d):
        shutil.copy2(d, os.path.join(BK, 'detections', vid + '.json'))
        os.remove(d)
        moved_det += 1
    e = os.path.join(EDITED, vid + '.mp4')
    if os.path.exists(e):
        shutil.move(e, os.path.join(BK, 'edited', vid + '.mp4'))
        moved_ed += 1

json.dump([{'video_id': r['video_id']} for r in rows],
          open('shortlist_mangled_refix.json', 'w', encoding='utf-8'), indent=1)

print('flagged videos          : %d' % len(rows))
print('detections set aside    : %d  -> %s' % (moved_det, os.path.join(BK, 'detections')))
print('stale edits set aside   : %d  -> %s' % (moved_ed, os.path.join(BK, 'edited')))
print('shortlist written       : shortlist_mangled_refix.json')
