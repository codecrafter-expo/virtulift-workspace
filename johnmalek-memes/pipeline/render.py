"""Text Overlay Meme renderer -- matches the M1.mp4 reference spec exactly.

Measured from the reference (ffprobe + cropdetect on M1.mp4):
  canvas      1080x1920, 30fps, h264 yuv420p, aac 44.1k stereo
  active pic  crop=1080:1080:0:420  -> square footage centred in the 9:16 canvas
  overlay txt white Helvetica/Arial-family, centred, ~62px, soft dark shadow,
              text centre at y=987 (i.e. the centre of the square band)
  prop card   optional white PNG graphic composited low-left of the band

Renders each segment to a normalised intermediate, concatenates, then burns the
@johnmalek watermark in a final pass. Two passes instead of one giant
filter_complex -- far less brittle, and the quality cost at crf18 is nil.

Usage:  python render.py spec.json
"""
import json, os, subprocess, sys, textwrap

W, H = 1080, 1920
BAND = 1080                 # square footage edge
BAND_Y = 420                # top of the square band
FPS = 30
FONT = 'C\\:/Windows/Fonts/arialbd.ttf'   # ffmpeg-escaped path

TEXT_SIZE = 62
TEXT_NUDGE = 27             # text centre sits 27px below canvas centre
WRAP = 26                   # chars per line before wrapping

WM_TEXT = '@johnmalek'      # campaign requirement: watermark every video
WM_SIZE = 36
# The watermark lives INSIDE the footage band, not in the bar above it. OpusClip
# (and most auto-reframe pipelines) treat letterbox bars as dead space and paint
# a blurred fill over them, which silently erased the handle when it sat at y=340.
# Inside the band it survives the reframe.
WM_Y = 1085                 # just under the caption, well clear of both band edges

# Bars are near-black rather than pure black on purpose: pure #000 is what
# triggers letterbox detection, which is what invites the blurred-fill reframe.
# At luma ~10 this is indistinguishable from black on a phone.
BAR_COLOR = '0x0A0A0A'

# 'blur' = fill the bars with a darkened blur of the footage (survives auto-reframe
# untouched). 'black' = the original flat bars, true to the reference but rewritten
# by OpusClip on import. See the note in seg_filter().
# NB: 'blur' turned out unreliable. On dark footage (Sphere, club clips) the
# darkened blur renders as pure black anyway, so letterbox detection fires and
# OpusClip repaints it regardless -- it only survives on bright footage, which
# makes the batch inconsistent. Reference bars are pure black (measured mean 0.0),
# so 'black' is both correct and the honest default.
BG_MODE = 'black'
BG_BLUR = 42                # gaussian sigma
BG_DARKEN = '-0.62'         # eq brightness; lands the bars near the reference black

TMP = 'tmp'


def run(args):
    p = subprocess.run(args, capture_output=True, text=True)
    if p.returncode != 0:
        sys.stderr.write('\n--- ffmpeg failed ---\n' + ' '.join(args) + '\n')
        sys.stderr.write(p.stderr[-2500:] + '\n')
        raise SystemExit(1)
    return p.stdout


def has_audio(path):
    out = subprocess.run(
        ['ffprobe', '-v', 'error', '-select_streams', 'a',
         '-show_entries', 'stream=index', '-of', 'csv=p=0', path],
        capture_output=True, text=True).stdout.strip()
    return bool(out)


def wrap_text(s):
    return '\n'.join(textwrap.wrap(s, WRAP)) if s else ''


def has_prop(seg):
    return bool(seg.get('prop')) and os.path.exists(seg['prop'])


def seg_filter(idx, seg, textfile):
    """Build the video filter chain for one segment."""
    f = '[0:v]split=2[bgsrc][sqsrc];'
    # Fill the square band by scaling up the short side, then centre-crop.
    f += ('[sqsrc]scale=%d:%d:force_original_aspect_ratio=increase,'
          'crop=%d:%d,setsar=1,fps=%d[sq];'
          % (BAND, BAND, BAND, BAND, FPS))

    if BG_MODE == 'blur':
        # Fill the full 9:16 frame with a heavily blurred, heavily darkened copy
        # of the footage instead of flat bars.
        #
        # Why: auto-reframe pipelines (OpusClip, and some platform encoders)
        # detect flat letterbox bars and paint their OWN blurred fill over them --
        # measured at luma 175, far brighter than the reference's black, and it
        # ate the watermark. A frame with no detectable letterbox is left alone,
        # so doing the fill deliberately is the only way to keep control of it.
        # BG_DARKEN keeps it close to the reference's black bars.
        f += ('[bgsrc]scale=%d:%d:force_original_aspect_ratio=increase,'
              'crop=%d:%d,setsar=1,fps=%d,gblur=sigma=%d,'
              'eq=brightness=%s:saturation=0.5[bg];'
              % (W, H, W, H, FPS, BG_BLUR, BG_DARKEN))
    else:
        f += '[bgsrc]nullsink;color=c=%s:s=%dx%d:r=%d[bg];' % (
            BAR_COLOR, W, H, FPS)

    f += '[bg][sq]overlay=0:%d:shortest=1[v0];' % BAND_Y

    last = 'v0'
    # Optional joke prop graphic (e.g. the cortisol gauge card).
    if has_prop(seg):
        pw = seg.get('prop_w', 375)
        px = seg.get('prop_x', 95)
        py = seg.get('prop_y', 1180)
        f += '[1:v]scale=%d:-1[pr];[%s][pr]overlay=%d:%d[v1];' % (pw, last, px, py)
        last = 'v1'

    if seg.get('text'):
        f += ("[%s]drawtext=fontfile='%s':textfile='%s':fontcolor=white:"
              "fontsize=%d:line_spacing=10:x=(w-text_w)/2:"
              "y=(h-text_h)/2+%d:shadowcolor=black@0.5:shadowx=3:shadowy=3"
              "[vout]" % (last, FONT, textfile, TEXT_SIZE, TEXT_NUDGE))
    else:
        f += '[%s]null[vout]' % last
    return f


def render_segment(idx, seg):
    src = seg['src']
    dur = round(float(seg['out']) - float(seg['in']), 3)
    if dur <= 0:
        raise SystemExit('segment %d: out must be > in' % idx)

    tf = os.path.join(TMP, 'seg%02d.txt' % idx)
    with open(tf, 'w', encoding='utf-8') as fh:
        fh.write(wrap_text(seg.get('text', '')))
    tf_ff = tf.replace('\\', '/')

    dest = os.path.join(TMP, 'seg%02d.mp4' % idx)
    args = ['ffmpeg', '-v', 'error', '-y',
            '-ss', str(seg['in']), '-t', str(dur), '-i', src]
    if has_prop(seg):
        args += ['-i', seg['prop']]

    aud = has_audio(src)
    if not aud:
        args += ['-f', 'lavfi', '-t', str(dur),
                 '-i', 'anullsrc=r=44100:cl=stereo']

    fc = seg_filter(idx, seg, tf_ff)
    # Audio comes from the source when present, else from the anullsrc input.
    a_label = '0:a' if aud else ('%d:a' % (2 if has_prop(seg) else 1))

    args += ['-filter_complex', fc,
             '-map', '[vout]', '-map', a_label,
             '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
             '-pix_fmt', 'yuv420p', '-r', str(FPS),
             '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-ac', '2',
             '-t', str(dur), dest]
    run(args)
    return dest


def build(spec_path):
    spec = json.load(open(spec_path, encoding='utf-8'))
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(spec.get('outdir', 'out'), exist_ok=True)

    made = []
    for video in spec['videos']:
        parts = []
        for i, seg in enumerate(video['segments']):
            parts.append(render_segment(i, seg))

        lst = os.path.join(TMP, 'concat.txt')
        with open(lst, 'w', encoding='utf-8') as fh:
            for p in parts:
                fh.write("file '%s'\n" % os.path.abspath(p).replace('\\', '/'))

        stitched = os.path.join(TMP, 'stitched.mp4')
        run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0',
             '-i', lst, '-c', 'copy', stitched])

        wm = WM_TEXT.replace(':', '\\:')
        final = os.path.join(spec.get('outdir', 'out'), video['name'] + '.mp4')
        run(['ffmpeg', '-v', 'error', '-y', '-i', stitched,
             '-vf', ("drawtext=fontfile='%s':text='%s':fontcolor=white@0.9:"
                     "fontsize=%d:x=(w-text_w)/2:y=%d:"
                     "shadowcolor=black@0.45:shadowx=2:shadowy=2"
                     % (FONT, wm, WM_SIZE, WM_Y)),
             '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
             '-pix_fmt', 'yuv420p', '-c:a', 'copy', final])

        for p in parts:
            os.remove(p)
        print('BUILT', final)
        made.append(final)
    return made


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else 'spec.json')
