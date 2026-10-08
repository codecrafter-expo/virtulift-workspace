"""Score the 37-video batch to "Subterranean Funk", landing the drop on the
A->B caption switch, with the freeze beats snapped to the bar grid.

WHY THE SWITCH IS THE HIT POINT
Every Format A video flips its caption at the midpoint ("Their garage" -> "My
garage"), and that flip is the joke. Putting the track's drop on that exact frame
means the bass arrives as the text turns over. The switch time is read from
spec2.json (sum of the A-side segment durations), so it's exact per video rather
than a guessed percentage.

MEASURED INPUTS
  track  124.7s, 130.8 BPM -> beat 0.459s, bar 1.836s
  drops  detected at ~0.05s resolution (1024-hop, 1.5s pre/post dB comparison):
         14.54 (+11.1), 24.57 (+9.6), 36.36 (+7.6), 47.28 (+12.7),
         61.81 (+11.5), 72.59 (+8.4), 90.74 (+17.4), 98.17 (+10.0)
         Rotated across the batch so 37 videos don't all use one section.

Freeze beats go at the switch itself and at whole bars either side, so every hold
lands on a beat instead of wherever a percentage happened to fall.
"""
import json, os, subprocess, sys, glob

SRC = 'out_v2'            # pre-effect renders; freezes get placed here
OUT = 'out_scored'
TMP = 'tmpscore'
TRACK = 'refs/funk.m4a'
TRACK_LEN = 124.72

BPM = 130.8
BAR = 4 * 60.0 / BPM      # 1.836s
HOLD = 0.80
END_HOLD = 0.70

DROPS = [14.54, 24.57, 36.36, 47.28, 61.81, 72.59, 90.74, 98.17]


def run(args):
    p = subprocess.run(args, capture_output=True, text=True)
    if p.returncode != 0:
        sys.stderr.write('\n' + ' '.join(args) + '\n' + p.stderr[-1500:] + '\n')
        raise SystemExit(1)


def dur(p):
    return float(subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
         '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)


def still(src, t, dest, grey=True):
    vf = ['-vf', 'hue=s=0'] if grey else []
    run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % t, '-i', src,
         '-frames:v', '1'] + vf + [dest])


def switch_time(segs):
    """When the caption first changes -- the A->B turn."""
    first = segs[0]['text']
    t = 0.0
    for s in segs:
        if s['text'] != first:
            return round(t, 3)
        t += s['out'] - s['in']
    return None


def build(name, segs, drop, idx):
    src = os.path.join(SRC, name + '.mp4')
    d = dur(src)
    sw = switch_time(segs)
    hit = sw if (sw and 1.0 < sw < d - 1.5) else round(d * 0.45, 3)

    # freeze beats: on the hit, one bar before, and two bars after; plus end hold
    cands = [hit - BAR, hit, hit + 2 * BAR]
    beats = []
    for t in cands:
        t = round(t, 3)
        if 0.5 < t < d - HOLD - 0.3 and all(abs(t - b) > 1.1 for b in beats):
            beats.append(t)
    end_t = round(d - END_HOLD, 3)
    if end_t > (beats[-1] + 1.0 if beats else 0.5):
        beats.append(end_t)

    inputs = ['-i', src]
    plates = []
    for i, t in enumerate(beats):
        png = os.path.join(TMP, '%s_%d.png' % (name, i))
        still(src, t, png, grey=(t != end_t))     # end hold stays in colour
        plates.append(png)
        inputs += ['-loop', '1', '-i', png]

    fc, last = '', '0:v'
    for i, t in enumerate(beats):
        h = END_HOLD if t == end_t else HOLD
        lbl = 'z%d' % i
        fc += ("[%s][%d:v]overlay=0:0:enable='between(t,%.3f,%.3f)'[%s];"
               % (last, i + 1, t, t + h, lbl))
        last = lbl
    fc = fc.rstrip(';')

    fx = os.path.join(TMP, name + '_fx.mp4')
    run(['ffmpeg', '-v', 'error', '-y'] + inputs +
        ['-filter_complex', fc, '-map', '[%s]' % last, '-map', '0:a:0',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
         '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', fx])
    for p in plates:
        os.remove(p)

    # audio offset so the drop sits on the hit; clamp so we never run off the track
    off = max(0.0, min(drop - hit, TRACK_LEN - d - 0.2))
    dest = os.path.join(OUT, name + '.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-i', fx, '-ss', '%.3f' % off,
         '-i', TRACK, '-filter_complex',
         ('[1:a]atrim=duration=%.3f,asetpts=N/SR/TB,afade=t=in:st=0:d=0.3,'
          'afade=t=out:st=%.3f:d=0.5,loudnorm=I=-14:TP=-1.5:LRA=11[a]'
          % (d, max(0.0, d - 0.5))),
         '-map', '0:v', '-map', '[a]', '-c:v', 'copy',
         '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-ac', '2',
         '-shortest', dest])
    os.remove(fx)
    return hit, off, beats


if __name__ == '__main__':
    spec = {v['name']: v for v in json.load(open('spec2.json'))['videos']}
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    files = sorted(glob.glob(os.path.join(SRC, '*.mp4')))
    print('bar %.3fs @ %.1f BPM | %d videos\n' % (BAR, BPM, len(files)))
    for i, f in enumerate(files):
        name = os.path.splitext(os.path.basename(f))[0]
        drop = DROPS[i % len(DROPS)]
        hit, off, beats = build(name, spec[name]['segments'], drop, i)
        print('%-30s hit %5.2fs  drop %5.2fs -> audio @%6.2fs  freezes %s'
              % (name, hit, drop, off, ','.join('%.2f' % b for b in beats)))
    print('\n%d scored -> %s' % (len(files), OUT))
