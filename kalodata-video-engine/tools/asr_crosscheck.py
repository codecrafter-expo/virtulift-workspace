"""Re-transcribe a few clips with a bigger model, to test a reading rather than assert it.

The pipeline runs faster-whisper 'small'. I concluded that its "Laura leggings" and
"Marca Lara" are the brand, and that "these whole leggings" might be. That is inference
from context, and context is exactly what a brand-slot argument is made of -- so it can
talk itself into a conclusion.

large-v3 is independent evidence. If it writes "Halara" where small wrote "Laura", the
reading is confirmed by measurement. If it writes "Laura" again, I was guessing.

Prints both transcripts side by side for the span in question. Decides nothing.
"""
import argparse, json, os, re, sys, time

VID = r'C:\Users\keita\kalodata-pulls\1730356078947897636\videos'
DET = r'C:\Users\keita\kalodata-pulls\1730356078947897636\debrand\detections'

def run(args):
    vid, model_name, probe = args
    from faster_whisper import WhisperModel
    m = WhisperModel(model_name, device='cpu', compute_type='int8')
    segs, _ = m.transcribe(os.path.join(VID, vid + '.mp4'), word_timestamps=True,
                           vad_filter=True, beam_size=5)
    words = []
    for s in segs:
        for w in (s.words or []):
            words.append({'w': w.word.strip(), 's': round(w.start, 2), 'e': round(w.end, 2)})
    text = ' '.join(w['w'] for w in words)
    found = []
    for pat in probe:
        for mt in re.finditer(pat, text, re.I):
            a, b = mt.span()
            hw = [w for w in words if w['w'].lower().strip('.,!?') in
                  mt.group(0).lower().split()]
            found.append({'pat': pat, 'text': mt.group(0),
                          'context': text[max(0, a-70):b+70],
                          'words': hw[:6]})
    return {'video_id': vid, 'model': model_name, 'transcript': text, 'found': found,
            'n_words': len(words)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', required=True, help='comma separated video ids')
    ap.add_argument('--model', default='large-v3')
    ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--out', default='asr_crosscheck.json')
    a = ap.parse_args()

    ids = [i.strip() for i in a.ids.split(',') if i.strip()]
    probe = [r'h[ae]l+a+r+a\w*', r'\bl+a+ura\b', r'\bl+a+ra\b', r'ultra[\s-]*sculpt\w*',
             r'ultra[\s-]*sk\w+', r'\bwhole\b', r'\bmarca\b', r'\bhol[ao]ra\w*']
    tasks = [(v, a.model, probe) for v in ids]
    print('cross-check %d clips with %s on %d workers' % (len(tasks), a.model, a.workers), flush=True)

    import multiprocessing as mp
    t0 = time.time()
    rows = []
    with mp.Pool(a.workers) as pool:
        for i, r in enumerate(pool.imap_unordered(run, tasks), 1):
            rows.append(r)
            print('[%d/%d] %s  %.0fs' % (i, len(tasks), r['video_id'], time.time()-t0), flush=True)
    json.dump(rows, open(a.out, 'w', encoding='utf-8'), indent=1)

    print('\n================ small  vs  %s ================' % a.model)
    for r in sorted(rows, key=lambda x: x['video_id']):
        old = ''
        p = os.path.join(DET, r['video_id'] + '.json')
        if os.path.exists(p):
            old = (json.load(open(p, encoding='utf-8')).get('transcript') or '')
        print('\n--- %s ---' % r['video_id'])
        for f in r['found']:
            print('  %s: %r' % (a.model, f['context'].strip()))
            if f['words']:
                print('      timings: %s' % ', '.join('%s@%.2f-%.2f' % (w['w'], w['s'], w['e'])
                                                      for w in f['words']))
        if not r['found']:
            print('  %s: no probe word found' % a.model)
        for pat in [r'\bL+a+ura\b', r'\bL+a+ra\b', r'\bwhole\b', r'[Uu]ltra[\s-]*[Ss]k\w+',
                    r'ultra[\s-]*sculpt\w*']:
            for mt in re.finditer(pat, old, re.I):
                a0, b0 = mt.span()
                print('  small  : %r' % old[max(0, a0-70):b0+70].strip())
                break

if __name__ == '__main__':
    main()
