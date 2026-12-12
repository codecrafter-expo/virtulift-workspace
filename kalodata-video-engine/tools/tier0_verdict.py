"""Per-video ship / don't-ship verdict for tier 0.

Tier 0 is the set that would go out with no edit at all, because the first detection pass
found nothing in them. That makes them the only tier where a miss ships untouched, so each
one needs a reason to be called clean, not just an absence of hits.

Four independent questions per video, and any one of them failing stops it:
  speech   -- does the stored transcript hold a brand name, including the manglings the
              first matcher could not reach (Laura, Lara, UltraSkull, ultra sculptural)?
  text     -- does a dense re-OCR at 2 fps, four times the first pass's rate and with the
              change-gate removed, find brand text?
  picture  -- does a dense per-frame scan find a garment mark or a green hang tag?
  silence  -- a clip with no speech cannot be cleared on its transcript. It is not a
              failure, but it is a different kind of clean and is reported separately.
"""
import csv, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, default=None):
    p = os.path.join(HERE, name)
    if not os.path.exists(p):
        return default
    return json.load(open(p, encoding='utf-8'))


def main():
    ranked = load('difficulty.json', {}).get('ranked', [])
    tier0 = [r for r in ranked if r.get('tier') == 0]
    ids = [r['video_id'] for r in tier0]
    dur = {r['video_id']: r.get('duration') for r in tier0}

    # speech
    speech_bad = {}
    for r in (load('mangled_flags.json', []) or []):
        speech_bad[r['video_id']] = [h['text'] for h in r['new_hits']]

    # dense OCR
    ocr = load('tier0_ocr_recheck.json')
    ocr_bad, ocr_err, ocr_seen = {}, set(), set()
    if ocr:
        for r in ocr.get('gained', []):
            ocr_bad[r['video_id']] = r
            ocr_seen.add(r['video_id'])
        for v in ocr.get('clean', []):
            ocr_seen.add(v)
        for r in ocr.get('errors', []):
            ocr_err.add(r['video_id'])
            ocr_seen.add(r['video_id'])

    # dense visual
    # the scan writes {hits, clean, errors} and counts tag FRAMES, not tags. Reading it
    # as a flat list of rows found no hits at all and quietly cleared every video.
    vis = load('tier0_visual_scan.json')
    vis_hit, vis_seen, vis_err = {}, set(), set()
    if vis:
        for r in vis.get('hits', []):
            vis_hit[r['video_id']] = r
            vis_seen.add(r['video_id'])
        for v in vis.get('clean', []):
            vis_seen.add(v)
        for r in vis.get('errors', []):
            vis_err.add(r['video_id'])
            vis_seen.add(r['video_id'])

    # speech presence
    has_speech, has_audio = {}, {}
    for v in ids:
        p = os.path.join(HERE, 'detections', v + '.json')
        if os.path.exists(p):
            d = json.load(open(p, encoding='utf-8'))
            has_speech[v] = bool((d.get('transcript') or '').strip())
            has_audio[v] = bool(d.get('has_audio'))

    out = []
    for v in ids:
        reasons = []
        if v in speech_bad:
            reasons.append('speech: ' + ', '.join(speech_bad[v]))
        if v in ocr_bad:
            h = ocr_bad[v]['hits'][0]
            reasons.append('text: %r at %.2fs' % (h['text'][:30], h['t']))
        if v in vis_hit:
            r = vis_hit[v]
            reasons.append('picture: %d mark(s), %d tag frame(s)'
                           % (r.get('n_marks') or 0, r.get('n_tag_frames') or 0))
        unchecked = []
        if ocr is None or v not in ocr_seen:
            unchecked.append('text')
        if vis is None or v not in vis_seen:
            unchecked.append('picture')
        if v in ocr_err:
            unchecked.append('text(error)')
        if v in vis_err:
            unchecked.append('picture(error)')

        if reasons:
            verdict = 'FIX'
        elif unchecked:
            verdict = 'UNVERIFIED'
        else:
            verdict = 'SHIP'
        out.append({
            'video_id': v, 'duration': dur.get(v), 'verdict': verdict,
            'reasons': '; '.join(reasons),
            'unchecked': ','.join(unchecked),
            'has_audio': has_audio.get(v), 'has_speech': has_speech.get(v),
        })

    with open(os.path.join(HERE, 'tier0_verdict.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    json.dump(out, open(os.path.join(HERE, 'tier0_verdict.json'), 'w', encoding='utf-8'), indent=1)

    n = len(out)
    cnt = {}
    for r in out:
        cnt[r['verdict']] = cnt.get(r['verdict'], 0) + 1
    print('tier 0: %d videos' % n)
    for k in ('SHIP', 'FIX', 'UNVERIFIED'):
        print('  %-11s %d' % (k, cnt.get(k, 0)))
    nosp = [r for r in out if r['verdict'] == 'SHIP' and not r['has_speech']]
    print('\nof the SHIP set, %d have no speech at all (cleared on picture and text only)'
          % len(nosp))
    print('\n--- every video that must be fixed ---')
    for r in out:
        if r['verdict'] == 'FIX':
            print('  %s  %5.1fs  %s' % (r['video_id'], r['duration'] or 0, r['reasons']))
    if cnt.get('UNVERIFIED'):
        print('\n--- still unverified (scan incomplete) ---')
        miss = {}
        for r in out:
            if r['verdict'] == 'UNVERIFIED':
                miss[r['unchecked']] = miss.get(r['unchecked'], 0) + 1
        for k, c in sorted(miss.items()):
            print('  %-18s %d videos' % (k, c))
    print('\ntier0_verdict.csv / .json written')


if __name__ == '__main__':
    main()
