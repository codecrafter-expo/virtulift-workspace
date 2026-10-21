"""report.py - one table of what happened to all 85 clips.

Reads the sidecars the other tools left and prints the only four questions that
matter per clip, plus the things that were found and deliberately NOT acted on,
because "we saw it and left it" and "we never looked" must not be confusable.

  python tools/report.py [--md REPORT.md]
"""
import argparse
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(d, vid):
    p = os.path.join(d, vid + '.json')
    if not os.path.exists(p):
        return None
    try:
        return json.load(open(p, encoding='utf-8'))
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', default=os.path.join(HERE, 'data', 'ids.txt'))
    ap.add_argument('--md', default=None)
    a = ap.parse_args()
    ids = [x.strip() for x in open(a.ids, encoding='utf-8') if x.strip()]

    pindex = {}
    pi = os.path.join(HERE, 'data', 'plates', 'index.json')
    if os.path.exists(pi):
        pindex = json.load(open(pi, encoding='utf-8'))

    rows, notes = [], []
    tally = Counter()
    for vid in ids:
        au = load(os.path.join(HERE, 'data', 'audit'), vid) or {}
        lo = load(os.path.join(HERE, 'data', 'logos'), vid) or {}
        rn = load(os.path.join(HERE, 'data', 'render'), vid) or {}
        qc = load(os.path.join(HERE, 'qc'), vid) or {}
        pl = pindex.get(vid, {})

        spoken = len(au.get('halara_spoken', []))
        onscr = len(au.get('halara_visual', []))
        masked = lo.get('frames_masked', 0)
        frames = lo.get('frames', 0) or 1
        rows.append({
            'id': vid,
            'dur': au.get('duration'),
            'halara_spoken': spoken,
            'halara_onscreen': onscr,
            'logo_frames': '%d/%d' % (masked, frames) if lo else '-',
            'logo_pct': round(100.0 * masked / frames, 1) if lo else None,
            'wordmark': pl.get('wordmark_top'),
            'offer': pl.get('offer_top'),
            'moved': bool(pl) and (abs(pl.get('offer_moved', 0)) > 1e-9
                                   or abs(pl.get('wordmark_moved', 0)) > 1e-9),
            'rendered': bool(rn),
            'qc': 'ok' if qc.get('ok') else ('FAIL' if qc else '-'),
            'qc_fails': qc.get('fails', []),
        })
        tally['rendered'] += bool(rn)
        tally['qc_ok'] += bool(qc.get('ok'))
        tally['qc_fail'] += bool(qc) and not qc.get('ok')
        tally['halara_spoken'] += bool(spoken)
        tally['halara_onscreen'] += bool(onscr)
        tally['logo_masked'] += bool(masked)
        tally['moved'] += rows[-1]['moved']

        # Found, reported, and left alone - the brief was Halara only.
        for s in (au.get('audio', {}) or {}).get('spans', []):
            if 'other_brand' in s.get('kinds', []):
                notes.append((vid, 'spoken', s['text'].strip(), s['s']))
        for b in au.get('boxes', []):
            if 'other_brand' in b.get('kinds', []):
                notes.append((vid, 'on-screen', b['text'][:40], b['t0']))

    print('clips %d | rendered %d | qc ok %d | qc fail %d'
          % (len(ids), tally['rendered'], tally['qc_ok'], tally['qc_fail']))
    print('halara spoken %d | halara on screen %d | garment mask %d | overlay moved %d'
          % (tally['halara_spoken'], tally['halara_onscreen'],
             tally['logo_masked'], tally['moved']))
    print()
    print('%-20s %6s %4s %4s %11s %7s %6s %5s' %
          ('id', 'dur', 'spk', 'scr', 'logo', 'wmark', 'offer', 'qc'))
    for r in rows:
        print('%-20s %6s %4d %4d %11s %7s %6s %5s' %
              (r['id'], ('%.1f' % r['dur']) if r['dur'] else '-',
               r['halara_spoken'], r['halara_onscreen'], r['logo_frames'],
               ('%.3f' % r['wordmark']) if r['wordmark'] else '-',
               ('%.3f' % r['offer']) if r['offer'] else '-', r['qc']))
    bad = [r for r in rows if r['qc'] == 'FAIL']
    if bad:
        print('\nQC findings:')
        for r in bad:
            print('  %s: %s' % (r['id'], '; '.join(map(str, r['qc_fails']))[:220]))
    if notes:
        print('\nOther brands found and left in place (brief was Halara only): %d'
              % len(notes))
        for vid, where, text, t in notes[:30]:
            print('  %s %-9s %6.1fs  %s' % (vid, where, t, text))

    if a.md:
        with open(a.md, 'w', encoding='utf-8') as f:
            f.write('# celeste-video-edits - run report\n\n')
            f.write('%d clips | %d rendered | %d QC clean | %d QC findings\n\n'
                    % (len(ids), tally['rendered'], tally['qc_ok'], tally['qc_fail']))
            f.write('| id | dur | halara spoken | halara on screen | logo frames masked'
                    ' | wordmark y | offer y | QC |\n|---|---|---|---|---|---|---|---|\n')
            for r in rows:
                f.write('| `%s` | %s | %d | %d | %s | %s | %s | %s |\n'
                        % (r['id'], ('%.1f' % r['dur']) if r['dur'] else '-',
                           r['halara_spoken'], r['halara_onscreen'], r['logo_frames'],
                           ('%.3f' % r['wordmark']) if r['wordmark'] else '-',
                           ('%.3f' % r['offer']) if r['offer'] else '-', r['qc']))
            if notes:
                f.write('\n## Found, reported, not removed\n\n'
                        'The brief was Halara. These are other brands that are still '
                        'in the clips.\n\n| id | where | at | text |\n|---|---|---|---|\n')
                for vid, where, text, t in notes:
                    f.write('| `%s` | %s | %.1fs | %s |\n' % (vid, where, t, text))
        print('\nwrote %s' % a.md)


if __name__ == '__main__':
    main()
