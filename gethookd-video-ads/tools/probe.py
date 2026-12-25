import json, io, os, sys, subprocess
from concurrent.futures import ThreadPoolExecutor
MAN, VID, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
man = json.load(io.open(MAN, encoding='utf-8'))

def probe(rec):
    p = os.path.join(VID, rec['filename'])
    out = {'filename': rec['filename'], 'ad_id': rec['ad_id'],
           'claimed_seconds': rec.get('video_length_seconds')}
    if not os.path.exists(p):
        out['ok'] = False; out['error'] = 'missing'; return out
    out['bytes'] = os.path.getsize(p)
    try:
        r = subprocess.run(['ffprobe','-v','error','-print_format','json',
                            '-show_format','-show_streams', p],
                           capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            out['ok'] = False; out['error'] = (r.stderr or 'ffprobe fail')[:200]; return out
        d = json.loads(r.stdout)
        vs = [s for s in d.get('streams', []) if s.get('codec_type') == 'video']
        aud = [s for s in d.get('streams', []) if s.get('codec_type') == 'audio']
        if not vs:
            out['ok'] = False; out['error'] = 'no video stream'; return out
        v = vs[0]
        out.update({
            'ok': True,
            'duration': round(float(d['format'].get('duration') or 0), 2),
            'width': v.get('width'), 'height': v.get('height'),
            'codec': v.get('codec_name'), 'nb_frames': v.get('nb_frames'),
            'has_audio': bool(aud),
            'ffprobe_stderr': (r.stderr or '').strip()[:200],
        })
        c = out['claimed_seconds']
        out['duration_matches'] = (c is None) or abs(out['duration'] - c) <= max(2, 0.1 * c)
        return out
    except Exception as e:
        out['ok'] = False; out['error'] = repr(e)[:200]; return out

with ThreadPoolExecutor(max_workers=8) as ex:
    res = list(ex.map(probe, man))
json.dump(res, io.open(OUT, 'w', encoding='utf-8'), indent=1)
bad = [r for r in res if not r.get('ok')]
mism = [r for r in res if r.get('ok') and not r.get('duration_matches')]
noaud = [r for r in res if r.get('ok') and not r.get('has_audio')]
warn = [r for r in res if r.get('ok') and r.get('ffprobe_stderr')]
tiny = [r for r in res if r.get('ok') and (r.get('duration') or 0) < 1]
print(f"probed {len(res)}  invalid={len(bad)}  duration_mismatch={len(mism)}  no_audio={len(noaud)}  decoder_warnings={len(warn)}  under_1s={len(tiny)}")
for lbl, g in (('INVALID', bad), ('MISMATCH', mism), ('NO AUDIO', noaud), ('WARN', warn)):
    for r in g[:6]:
        print(f"  {lbl}: {r['filename']} claimed={r.get('claimed_seconds')} actual={r.get('duration')} {r.get('error') or r.get('ffprobe_stderr') or ''}")
from collections import Counter
oks = [r for r in res if r.get('ok')]
print('resolutions:', Counter(f"{r['width']}x{r['height']}" for r in oks).most_common(8))
print('codecs:', dict(Counter(r['codec'] for r in oks)))
ds = sorted(r['duration'] for r in oks)
print(f"duration min/median/max: {ds[0]} / {ds[len(ds)//2]} / {ds[-1]}")
