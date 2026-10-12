import json, subprocess, os, shutil
from pathlib import Path
FF = shutil.which('ffmpeg'); FP = shutil.which('ffprobe')
vids = json.load(open('data/videos.json'))
OUT = Path('media/sheets'); OUT.mkdir(parents=True, exist_ok=True)
ranked = sorted(vids.items(), key=lambda x: -x[1]['spend'])
for i, (vid, x) in enumerate(ranked):
    x['rank'] = i + 1
    lp = x.get('local')
    if not lp or not Path(lp).exists(): continue
    try:
        pr = subprocess.run([FP, '-v', 'quiet', '-print_format', 'json', '-show_format',
                             '-show_streams', lp], capture_output=True, text=True, timeout=90)
        meta = json.loads(pr.stdout)
        dur = float(meta['format'].get('duration', 0))
        vs = next((s for s in meta['streams'] if s['codec_type'] == 'video'), {})
        aus = [s for s in meta['streams'] if s['codec_type'] == 'audio']
        x['dur'] = round(dur, 2); x['w'] = vs.get('width'); x['h'] = vs.get('height')
        x['has_audio'] = bool(aus)
        x['ar'] = f"{vs.get('width')}x{vs.get('height')}"
    except Exception as e:
        x['probe_err'] = str(e)[:80]; continue
    tag = f"R{i+1:02d}_{vid}"
    sheet = OUT / f"{tag}.jpg"
    if sheet.exists(): x['sheet'] = str(sheet); continue
    n = 9
    pts = [max(0.05, dur * k / (n + 1)) for k in range(1, n + 1)]
    sel = '+'.join(f"lt(prev_pts*TB,{p})*gte(pts*TB,{p})" for p in pts)
    cmd = [FF, '-v', 'error', '-i', lp, '-vf',
           f"select='{sel}',scale=300:-2,tile=3x3:padding=4:color=white",
           '-frames:v', '1', '-q:v', '4', '-y', str(sheet)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if not sheet.exists():
        cmd2 = [FF, '-v', 'error', '-i', lp, '-vf',
                f"fps=9/{max(dur,1):.3f},scale=300:-2,tile=3x3:padding=4:color=white",
                '-frames:v', '1', '-q:v', '4', '-y', str(sheet)]
        subprocess.run(cmd2, capture_output=True, text=True, timeout=300)
    x['sheet'] = str(sheet) if sheet.exists() else None
json.dump(vids, open('data/videos.json', 'w'), indent=1)
ok = sum(1 for v in vids.values() if v.get('sheet'))
print(f"contact sheets built: {ok} / {len(vids)}")
print(f"\n{'rk':>3} {'spend':>8} {'imp':>7} {'dur':>6} {'res':>10} {'aud':>4} {'ctr':>6} {'atc':>4} {'p':>3} {'roas':>6}  name")
for vid, x in ranked:
    if not x.get('sheet'): continue
    ctr = 100 * x['clicks'] / x['imp'] if x['imp'] else 0
    roas = x['rev'] / x['spend'] if x['spend'] else 0
    print(f"{x['rank']:3d} ${x['spend']:7,.0f} {x['imp']:7,d} {x.get('dur',0):6.1f} {x.get('ar','?'):>10} {'Y' if x.get('has_audio') else 'n':>4} {ctr:5.2f}% {x['atc']:4d} {x['purch']:3d} {roas:5.2f}x  {x['ads'][0][:44]}")
