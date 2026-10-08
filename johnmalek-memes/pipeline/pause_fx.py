"""Add the @rawjohnmalek "pause" effect + bottom CTA to already-rendered videos.

MEASURED off https://www.tiktok.com/@rawjohnmalek/video/7646372464016051469
(10.6s, sampled at 6fps, per-frame luma / saturation / frame-diff):

  t=5.50-6.33  frame-diff ~0.0 AND saturation 27 -> 0.41   => FREEZE + greyscale
  t=6.50-7.33  moving but saturation still ~4.7            => stays B&W briefly
  t=7.50-8.33  frame-diff ~0.0, saturation 0.07            => FREEZE + greyscale
  t=9.83-end   frame-diff ~0.0, saturation 19 (colour)     => end freeze, in colour

So the effect is NOT a grey translucent wash -- black floor stays at 0 and contrast
is preserved through the frozen frames. It is a hard FREEZE plus full desaturation,
held ~0.85s. (The play triangle people see is TikTok's own paused-video UI, not part
of the video.)

Also measured: a second caption line in the BOTTOM black bar --
"Follow @johnmalek for more", ink rows 1524..1562, centre y=1543.

IMPLEMENTATION NOTE -- why overlay instead of concat:
Freezing by cutting and concatenating still-frame clips would stretch the runtime and
force silence (or a duplicated audio window) across each hold. Instead each freeze is
a pre-greyscaled PNG of that exact frame, overlaid for its window with an `enable`
expression. Video holds, audio keeps running underneath, total duration is unchanged
-- which is what the reference actually does.
"""
import json, os, subprocess, sys, glob

FONT = 'fonts/Poppins-SemiBold.ttf'
CTA_TEXT = 'Follow @johnmalek for more'
CTA_SIZE = 32
CTA_CENTRE_Y = 1543          # measured ink centre in the bottom bar

HOLD = 0.80                  # reference holds ~0.85s
BEAT_FRACS = (0.45, 0.72)    # reference beats sat at ~52% and ~71%
END_HOLD = 0.70

TMP = 'tmpfx'
ADD_CTA = False   # render2.py draws the bottom CTA; set True for legacy inputs


def run(args):
    p = subprocess.run(args, capture_output=True, text=True)
    if p.returncode != 0:
        sys.stderr.write('\n' + ' '.join(args) + '\n' + p.stderr[-2000:] + '\n')
        raise SystemExit(1)


def dur_of(p):
    return float(subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
         '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)


def add_cta(src, dest):
    txt = CTA_TEXT.replace(':', r'\:')
    run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf',
         ("drawtext=fontfile='%s':text='%s':fontcolor=white:fontsize=%d:"
          "x=(w-text_w)/2:y=%d-text_h/2:shadowcolor=black@0.4:shadowx=2:shadowy=2"
          % (FONT, txt, CTA_SIZE, CTA_CENTRE_Y)),
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
         '-pix_fmt', 'yuv420p', '-c:a', 'copy', dest])


def grab_still(src, t, dest, grey=True):
    """One frame at t -- the freeze plate.

    grey=False for the END hold: the reference desaturates its two mid-video
    freezes (saturation -> 0.4 and 0.07) but holds the FINAL frame in colour
    (saturation 19.13). Greyscaling the last frame would end the video on a
    dead note the reference deliberately avoids.
    """
    vf = ['-vf', 'hue=s=0'] if grey else []
    run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % t, '-i', src,
         '-frames:v', '1'] + vf + [dest])


def apply_freezes(src, dest, beats):
    """beats = [(start, hold, plate_png), ...]"""
    inputs = ['-i', src]
    for _, _, png in beats:
        inputs += ['-loop', '1', '-i', png]

    fc, last = '', '0:v'
    for i, (start, hold, _) in enumerate(beats):
        lbl = 'v%d' % i
        fc += ("[%s][%d:v]overlay=0:0:enable='between(t,%.3f,%.3f)'[%s];"
               % (last, i + 1, start, start + hold, lbl))
        last = lbl
    fc = fc.rstrip(';')

    run(['ffmpeg', '-v', 'error', '-y'] + inputs +
        ['-filter_complex', fc, '-map', '[%s]' % last, '-map', '0:a:0',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
         '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', dest])


def process(src, outdir):
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(outdir, exist_ok=True)
    name = os.path.basename(src)

    # render2.py now draws the bottom CTA itself, so skip it here unless asked.
    if ADD_CTA:
        withcta = os.path.join(TMP, 'cta_' + name)
        add_cta(src, withcta)
    else:
        withcta = src

    d = dur_of(withcta)
    times = [round(d * f, 3) for f in BEAT_FRACS] + [round(d - END_HOLD, 3)]
    holds = [HOLD, HOLD, END_HOLD]

    beats = []
    for i, (t, h) in enumerate(zip(times, holds)):
        if t <= 0.1 or t + 0.05 >= d:
            continue
        png = os.path.join(TMP, 'p%d_%s.png' % (i, name.replace('.mp4', '')))
        is_end = (i == len(times) - 1)
        grab_still(withcta, t, png, grey=not is_end)
        beats.append((t, min(h, d - t), png))

    dest = os.path.join(outdir, name)
    apply_freezes(withcta, dest, beats)
    for _, _, png in beats:
        os.remove(png)
    if ADD_CTA and withcta != src:
        os.remove(withcta)
    return dest, [b[0] for b in beats]


if __name__ == '__main__':
    srcdir = sys.argv[1] if len(sys.argv) > 1 else 'out_v2'
    outdir = sys.argv[2] if len(sys.argv) > 2 else 'out_v3'
    files = sorted(glob.glob(os.path.join(srcdir, '*.mp4')))
    for f in files:
        dest, beats = process(f, outdir)
        print('FX %-34s beats @ %s' % (os.path.basename(dest),
                                       ', '.join('%.1fs' % b for b in beats)))
    print('\n%d videos processed -> %s' % (len(files), outdir))
