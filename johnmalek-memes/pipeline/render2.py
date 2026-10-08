"""Renderer for the @malekunscripted / @vincent_empire4 top-bar caption format.

MEASURED from the top performers of both accounts (4 videos pulled and probed,
not guessed):

  canvas      1080x1920, 30fps            (native; refs download at 576x1024)
  footage     1080x1080 square band at y=420  -- rows 420..1498
              (identical geometry to the old M1 format, so the crop math carries over)
  caption     Poppins SemiBold, white, ~42px, CENTRED, sitting in the BLACK BAR
              ABOVE the band -- ink measured at rows 366..403, centre y=385.
              This is the single biggest change from the old format, where the
              caption sat inside the footage at y=987.
  structure   hard A/B turn: caption switches at the midpoint
              ("Students make grades" -> "We make money")
  pacing      4-6 cuts, ~2.5-3s each, 10-15s total (median: malekunscripted 12.3s,
              vincent_empire4 14.3s)

Engagement profile that justifies the format: shares dominate comments by 10-50x
(one malekunscripted video: 27,524 shares vs 1,537 comments on 572k plays). It is
built to be sent to a friend, not argued about -- so captions address a "you/bro".

Usage:  python render2.py spec2.json
"""
import json, os, subprocess, sys, textwrap

W, H = 1080, 1920
BAND = 1080
BAND_Y = 420
FPS = 30

FONT = 'fonts/Poppins-SemiBold.ttf'
# 42 rendered 43px of ink against the reference's ~37 (measured on the identical
# string "Students make grades"), so trimmed to 37. Reference ink carries +-2px of
# quantisation error -- it downloads at 576x1024 and gets scaled back up to 1920.
CAP_SIZE = 37
CAP_CENTRE_Y = 385          # measured ink centre in the top bar
WRAP = 34                   # Poppins at 42px is narrower than Arial at 62px

# The reference accounts carry "@johnmalek" in the post caption, not on-screen.
# Campaign still wants a visible handle, so it goes low INSIDE the band -- small
# enough not to fight the format, and inside the band so auto-reframe can't eat it.
WM_TEXT = '@johnmalek'
WM_SIZE = 30
WM_Y = 1420

TMP = 'tmp2'


def run(args):
    p = subprocess.run(args, capture_output=True, text=True)
    if p.returncode != 0:
        sys.stderr.write('\n--- ffmpeg failed ---\n' + ' '.join(args) + '\n')
        sys.stderr.write(p.stderr[-2500:] + '\n')
        raise SystemExit(1)


def has_audio(path):
    """True only if there's a DECODABLE audio stream. Some iPhone .mov files
    report an audio stream whose codec_name is 'unknown' -- counting that as
    audio is what produced the 'no decoder found' failures."""
    out = subprocess.run(
        ['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries',
         'stream=codec_name', '-of', 'csv=p=0', path],
        capture_output=True, text=True).stdout.split()
    return any(c.strip() and c.strip() not in ('unknown', 'none') for c in out)


def wrap_text(s):
    return '\n'.join(textwrap.wrap(s, WRAP)) if s else ''


def render_segment(idx, seg):
    src = seg['src']
    dur = round(float(seg['out']) - float(seg['in']), 3)
    if dur <= 0:
        raise SystemExit('segment %d: out must be > in' % idx)

    tf = os.path.join(TMP, 'c%02d.txt' % idx)
    with open(tf, 'w', encoding='utf-8') as fh:
        fh.write(wrap_text(seg.get('text', '')))

    f = ('[0:v]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,'
         'setsar=1,fps=%d[sq];' % (BAND, BAND, BAND, BAND, FPS))
    f += 'color=c=black:s=%dx%d:r=%d[bg];' % (W, H, FPS)
    f += '[bg][sq]overlay=0:%d:shortest=1[v0];' % BAND_Y

    if seg.get('text'):
        # y is the top of the text box; offset so the ink centres on CAP_CENTRE_Y
        f += ("[v0]drawtext=fontfile='%s':textfile='%s':fontcolor=white:"
              "fontsize=%d:line_spacing=8:x=(w-text_w)/2:"
              "y=%d-text_h/2:shadowcolor=black@0.35:shadowx=2:shadowy=2[vout]"
              % (FONT.replace('\\', '/'), tf.replace('\\', '/'),
                 CAP_SIZE, CAP_CENTRE_Y))
    else:
        f += '[v0]null[vout]'

    dest = os.path.join(TMP, 's%02d.mp4' % idx)
    args = ['ffmpeg', '-v', 'error', '-y',
            '-ss', str(seg['in']), '-t', str(dur), '-i', src]
    aud = has_audio(src)
    if not aud:
        args += ['-f', 'lavfi', '-t', str(dur), '-i',
                 'anullsrc=r=44100:cl=stereo']
    # 0:a:0 not 0:a -- iPhone .mov files carry a second, undecodable "unknown"
    # audio track (spatial-audio metadata). Mapping all audio streams makes ffmpeg
    # try to decode it and die with "no decoder found for: none".
    args += ['-filter_complex', f, '-map', '[vout]',
             '-map', '0:a:0' if aud else '1:a:0',
             '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
             '-pix_fmt', 'yuv420p', '-r', str(FPS),
             '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-ac', '2',
             '-t', str(dur), dest]
    run(args)
    return dest


def build(spec_path):
    spec = json.load(open(spec_path, encoding='utf-8'))
    outdir = spec.get('outdir', 'out2')
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(outdir, exist_ok=True)

    made = []
    for video in spec['videos']:
        parts = [render_segment(i, s) for i, s in enumerate(video['segments'])]

        lst = os.path.join(TMP, 'cc.txt')
        with open(lst, 'w', encoding='utf-8') as fh:
            for p in parts:
                fh.write("file '%s'\n" % os.path.abspath(p).replace('\\', '/'))
        stitched = os.path.join(TMP, 'st.mp4')
        run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0',
             '-i', lst, '-c', 'copy', stitched])

        final = os.path.join(outdir, video['name'] + '.mp4')
        run(['ffmpeg', '-v', 'error', '-y', '-i', stitched,
             '-vf', ("drawtext=fontfile='%s':text='%s':fontcolor=white@0.85:"
                     "fontsize=%d:x=(w-text_w)/2:y=%d:shadowcolor=black@0.5:"
                     "shadowx=2:shadowy=2"
                     % (FONT.replace('\\', '/'),
                        WM_TEXT.replace(':', '\\:'), WM_SIZE, WM_Y)),
             '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
             '-pix_fmt', 'yuv420p', '-c:a', 'copy', final])

        for p in parts:
            os.remove(p)
        print('BUILT', final)
        made.append(final)
    return made


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else 'spec2.json')
