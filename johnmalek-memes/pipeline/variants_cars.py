"""5 aura variants, each ending on a DIFFERENT car, with the audio overlap fixed.

FIX 1 -- THE OVERLAPPING SOUND (my bug)
duck2.py kept the source's audio running at voice gain for the whole clip while my
added music swelled on top at 14s. But the source audio is dialogue PLUS its own
music bed -- so after the swell you heard two different tracks at once. Correct
behaviour: the source audio carries the dialogue and then gets out of the way. It
now fades out across the swell, so the back half is my track alone.

FIX 2 -- A DIFFERENT CAR PER VARIANT
The band is exactly 576x576 at y=224 (measured, not assumed), so the car is overlaid
into the band region and the caption chrome above it survives untouched. The reveal
starts at 14.0s, which is where the freeze beat sits AND where the track's drop was
placed -- so drop, music swell and car reveal all land on the same frame.

Windows were picked off contact sheets, not guessed. Rejected along the way:
Lambo0051 and Lambo0036 are him talking in the driver's seat (no exterior), the Urus
drone clip is windscreen POV, and JM_GIVEAWAY is Dior boxes -- none of them read as
a car reveal.
"""
import os, subprocess, sys

SRC_VIDEO = 'refs/src20.mp4'
TRACK = 'sounds/s1_funk.m4a'
IN_DIR = 'out_variants'
OUT = 'out_variants_cars'
TMP = 'tmpcars'

BAND_W = BAND_H = 576
BAND_Y = 224
TAIL_AT = 14.00          # car reveal + music swell + freeze beat all here
SWELL_LEN = 1.10
BED = 0.20
FULL = 0.95
VOICE = 1.9
TAIL_FREEZES = [16.50, 18.83]
HOLD = 0.85

# (variant, drop_in_track, car label, clip, in-point)
PLAN = [
    ('v1_first_drop', 14.54, 'Rolls-Royce Cullinan, grille lit',
     'src3/B_Roll_Rolls_Royce_B_Roll_Photos__P1420585.mov', 86.0),
    ('v2_mid_drop', 36.36, 'Lamborghini Huracan, garage front',
     'src3/B_Roll_Lambo_Huracan_B_Roll__Lambo0014.mp4', 8.5),
    # 36.0s was wrong -- that window is him walking past a SPEED LIMIT 5 sign with the
    # car out of frame. 11.0s puts the lit taillight bar at ~14s of the clip, which is
    # also where the 16.5s freeze plate is grabbed, so the hold lands on the car.
    ('v3_peak_drop', 47.28, 'Porsche, taillight bar',
     'src3/B_Roll_Porche_B_Roll__P1420553.mov', 11.0),
    ('v4_late_drop', 61.81, 'Lamborghini Urus, front lit',
     'src3/B_Roll_Lambo_Urus_B_Roll_More_In_Vlog_1__C9017_1.mp4', 15.0),
    ('v5_hardest', 90.74, 'Rolls-Royce, Tiffany-blue interior',
     'src3/B_Roll_Rolls_Royce_B_Roll_Photos__P1420607.mov', 29.0),
]


def run(args):
    p = subprocess.run(args, capture_output=True, text=True)
    if p.returncode != 0:
        sys.stderr.write('\n' + ' '.join(args) + '\n' + p.stderr[-1800:] + '\n')
        raise SystemExit(1)


def dur(p):
    return float(subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
         '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)


def build(name, drop, label, clip, cin):
    vid = os.path.join(IN_DIR, name + '.mp4')
    d = dur(vid)
    tail = d - TAIL_AT

    # 1. car footage -> square band, exactly tail-length
    car = os.path.join(TMP, name + '_car.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % cin, '-t', '%.3f' % tail,
         '-i', clip, '-an', '-vf',
         ('scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,'
          'setsar=1,fps=30' % (BAND_W, BAND_H, BAND_W, BAND_H)),
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
         '-pix_fmt', 'yuv420p', car])

    # 2. overlay it into the band for the tail window
    swapped = os.path.join(TMP, name + '_swap.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-itsoffset', '%.3f' % TAIL_AT,
         '-i', car, '-filter_complex',
         ("[1:v]setpts=PTS-STARTPTS+%.3f/TB[c];"
          "[0:v][c]overlay=0:%d:enable='gte(t,%.3f)'[v]" % (TAIL_AT, BAND_Y, TAIL_AT)),
         '-map', '[v]', '-map', '0:a:0', '-c:v', 'libx264', '-preset', 'medium',
         '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', swapped])

    # 3. re-apply the freeze beats on the NEW tail content
    plates, inputs = [], ['-i', swapped]
    for i, t in enumerate(TAIL_FREEZES):
        if t + 0.2 >= d:
            continue
        png = os.path.join(TMP, '%s_f%d.png' % (name, i))
        run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % t, '-i', swapped,
             '-frames:v', '1', '-vf', 'hue=s=0', png])
        plates.append((t, png))
        inputs += ['-loop', '1', '-i', png]

    fc, last = '', '0:v'
    for i, (t, _) in enumerate(plates):
        lbl = 'z%d' % i
        fc += ("[%s][%d:v]overlay=0:0:enable='between(t,%.3f,%.3f)'[%s];"
               % (last, i + 1, t, t + HOLD, lbl))
        last = lbl
    fc = fc.rstrip(';') if fc else '[0:v]null[%s]' % (last := 'z')
    frozen = os.path.join(TMP, name + '_fx.mp4')
    run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', fc,
         '-map', '[%s]' % last, '-map', '0:a:0', '-c:v', 'libx264',
         '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
         '-c:a', 'copy', '-shortest', frozen])
    for _, p in plates:
        os.remove(p)

    # 4. audio: dialogue fades OUT across the swell; music rises to full
    a, b = TAIL_AT, TAIL_AT + SWELL_LEN
    slope = (FULL - BED) / SWELL_LEN
    off = max(0.0, drop - TAIL_AT)
    fc_a = (
        "[1:a]atrim=duration=%.3f,asetpts=N/SR/TB,highpass=f=90,volume=%.2f,"
        "afade=t=out:st=%.3f:d=%.3f[vx];"
        "[2:a]atrim=duration=%.3f,asetpts=N/SR/TB,"
        "volume='if(lt(t,%.2f),%.3f,if(lt(t,%.2f),%.3f+(t-%.2f)*%.4f,%.3f))'"
        ":eval=frame[mus];"
        "[vx][mus]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
        "alimiter=limit=0.95,afade=t=in:st=0:d=0.25,afade=t=out:st=%.3f:d=0.45[a]"
        % (d, VOICE, a, SWELL_LEN, d, a, BED, b, BED, a, slope, FULL,
           max(0.0, d - 0.45))
    )
    dest = os.path.join(OUT, name + '.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-i', frozen, '-i', SRC_VIDEO,
         '-ss', '%.3f' % off, '-i', TRACK, '-filter_complex', fc_a,
         '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac',
         '-b:a', '192k', '-ar', '44100', '-ac', '2', '-shortest', dest])
    for f in (car, swapped, frozen):
        os.remove(f)
    return dest, d, tail


if __name__ == '__main__':
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    for name, drop, label, clip, cin in PLAN:
        if not os.path.exists(clip):
            print('MISSING CLIP', clip); continue
        dest, d, tail = build(name, drop, label, clip, cin)
        print('%-16s %-38s tail %.2fs from %.1fs' % (name, label, tail, cin))
    print('\n-> %s' % OUT)
