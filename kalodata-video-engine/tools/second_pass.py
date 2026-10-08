"""
second_pass.py - re-run detect+edit on clips whose OUTPUT still carries a brand token.

Why a second pass exists: speech-to-text is not deterministic. detect.py transcribes the source
once; QC re-transcribes the edited audio and sometimes renders a brand that the first pass heard
differently ("so cinched", "Ultra sculpt", "lululemon"). Those are real spoken mentions that were
never muted, not edit failures - and the fix is simply to look again at what we actually produced.

So: treat the edited file as the new source, detect on IT, and edit again. Repeat until a pass
finds nothing or --max-rounds is hit. This is loop-until-clean, and it converges because each
round can only remove.

  python tools/second_pass.py --max-rounds 2 --workers 4
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import detect as D
import edit as E
import rules as R

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def failing(qc_path):
    if not os.path.exists(qc_path):
        return []
    out = []
    for r in json.load(open(qc_path, encoding='utf-8')):
        if not r.get('pass') and (r.get('survivors') or []):
            out.append(r['video_id'])
    return out


def _round(vid, workdir):
    """Detect on the current edited file and re-edit it. Returns hits found."""
    cur = os.path.join(HERE, 'edited', vid + '.mp4')
    if not os.path.exists(cur):
        return None
    det = D.analyse(cur, R.build())
    det['video_id'] = vid
    if det.get('error'):
        return None
    n = (det.get('n_box_hits') or 0) + (det.get('n_mute_hits') or 0)
    if n == 0:
        return 0

    stage = os.path.join(workdir, vid + '.src.mp4')
    shutil.copy2(cur, stage)
    tmp = os.path.join(workdir, vid + '.out.mp4')
    res = E.edit_one(vid, stage, tmp, det)
    if res.get('status') in ('edited', 'clean_copy') and os.path.exists(tmp) \
            and os.path.getsize(tmp) > 10240:
        shutil.move(tmp, cur)
    for p in (stage, tmp):
        if os.path.exists(p):
            os.remove(p)
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--qc', default=os.path.join(HERE, 'data', 'qc_report.json'))
    ap.add_argument('--max-rounds', type=int, default=2)
    a = ap.parse_args()

    vids = failing(a.qc)
    print('clips still carrying a token:', len(vids))
    workdir = os.path.join(HERE, 'data', '_second_pass')
    os.makedirs(workdir, exist_ok=True)

    log = []
    for i, vid in enumerate(vids, 1):
        hits = []
        for rnd in range(a.max_rounds):
            n = _round(vid, workdir)
            if n is None:
                hits.append('err')
                break
            hits.append(n)
            if n == 0:
                break
        log.append({'video_id': vid, 'rounds': hits})
        print('[%d/%d] %s rounds=%s' % (i, len(vids), vid, hits), flush=True)

    json.dump(log, open(os.path.join(HERE, 'data', 'second_pass.json'), 'w',
                        encoding='utf-8'), indent=1)
    try:
        os.rmdir(workdir)
    except OSError:
        pass
    print('done')


if __name__ == '__main__':
    main()
