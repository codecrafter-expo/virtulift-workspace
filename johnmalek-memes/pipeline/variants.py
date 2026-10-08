"""5 variants of the attached @rawjohnmalek video, each scored to a different
section of "Subterranean Funk" so the drop lands on the edit.

MEASURED, not guessed:

  video  refs/src20.mp4 -- 20.04s, 576x1024, 30fps. Already carries its own
         freeze+greyscale beats at 14.00s, 16.50s and 18.83s (frame-diff ~0,
         saturation -> 0.1-0.8), holds ~1.1s, scene cuts at 2.67s and 15.17s.

  track  refs/funk.m4a -- 124.7s, 130.8 BPM => beat 0.459s, bar 1.836s.
         Energy per 2s block puts drops (a dip immediately followed by a jump of
         6-9 dB) at 14s, 36s, 48s, 62s and 76s.

STRATEGY: the video's edit already exists, so the music moves to fit it -- not the
other way round. For each variant the audio offset is chosen so a drop lands exactly
on the video's FIRST existing freeze at 14.00s:  offset = drop_time - 14.00.
That puts a musical hit on the freeze in every variant, from five different sections
of the track, which is what makes them feel like different edits rather than the same
edit five times.

Extra freeze beats are added on the BAR GRID (multiples of 1.836s counted back from
14.00s) so anything added also lands on the beat.

Loudness is normalised to -14 LUFS, which is TikTok's playback target -- an
un-normalised bed either gets turned down on upload or clips.
"""
import os, subprocess, sys

VIDEO = 'refs/src20.mp4'
TRACK = 'refs/funk.m4a'
OUT = 'out_variants'
TMP = 'tmpvar'

BAR = 1.836
FIRST_FREEZE = 14.00
HOLD = 1.00
FONT = 'fonts/Poppins-SemiBold.ttf'

# (name, drop_time_in_track, extra freeze beats as bar-counts back from 14.00s)
#
# Drop times re-measured at ~0.05s resolution (1024-sample hop, comparing mean dB
# over 1.5s before vs after). The first pass read them off 2s energy blocks, which
# carries +-1s of error -- and it showed: the 48s estimate was really 47.28s, so that
# variant landed its drop at 13s, a second ahead of the freeze. Verified by measuring
# per-second energy in the finished files.
#
# These five are the hardest-hitting drops in the track, spread across it:
VARIANTS = [
    ('v1_first_drop',  14.54, []),          # +11.1 dB
    ('v2_mid_drop',    36.36, [4]),         # +7.6 dB
    ('v3_peak_drop',   47.28, [4, 6]),      # +12.7 dB
    ('v4_late_drop',   61.81, [2, 6]),      # +11.5 dB
    ('v5_hardest',     90.74, [3, 6]),      # +17.4 dB -- biggest in the track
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


def grey_still(src, t, dest):
    run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % t, '-i', src,
         '-frames:v', '1', '-vf', 'hue=s=0', dest])


def build(name, drop, extra_bars, vdur):
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)

    # --- extra freeze beats, snapped to the bar grid behind the first freeze
    beats = []
    for k in extra_bars:
        t = round(FIRST_FREEZE - k * BAR, 3)
        if 0.6 < t < vdur - HOLD - 0.2:
            beats.append(t)
    beats.sort()

    stage = VIDEO
    if beats:
        inputs = ['-i', VIDEO]
        plates = []
        for i, t in enumerate(beats):
            png = os.path.join(TMP, '%s_%d.png' % (name, i))
            grey_still(VIDEO, t, png)
            plates.append(png)
            inputs += ['-loop', '1', '-i', png]
        fc, last = '', '0:v'
        for i, t in enumerate(beats):
            lbl = 'x%d' % i
            fc += ("[%s][%d:v]overlay=0:0:enable='between(t,%.3f,%.3f)'[%s];"
                   % (last, i + 1, t, t + HOLD, lbl))
            last = lbl
        fc = fc.rstrip(';')
        stage = os.path.join(TMP, '%s_fx.mp4' % name)
        run(['ffmpeg', '-v', 'error', '-y'] + inputs +
            ['-filter_complex', fc, '-map', '[%s]' % last, '-map', '0:a:0',
             '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
             '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', stage])
        for p in plates:
            os.remove(p)

    # --- score it: audio offset puts the drop on the first freeze
    offset = max(0.0, drop - FIRST_FREEZE)
    dest = os.path.join(OUT, name + '.mp4')
    run(['ffmpeg', '-v', 'error', '-y',
         '-i', stage, '-ss', '%.3f' % offset, '-i', TRACK,
         '-filter_complex',
         ('[1:a]atrim=duration=%.3f,asetpts=N/SR/TB,'
          'afade=t=in:st=0:d=0.35,afade=t=out:st=%.3f:d=0.5,'
          'loudnorm=I=-14:TP=-1.5:LRA=11[a]' % (vdur, max(0.0, vdur - 0.5))),
         '-map', '0:v', '-map', '[a]',
         '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100',
         '-ac', '2', '-shortest', dest])
    if stage != VIDEO:
        os.remove(stage)
    return dest, offset, beats


if __name__ == '__main__':
    vdur = dur(VIDEO)
    print('video %.2fs | track %.1fs | bar %.3fs @130.8 BPM\n' % (vdur, dur(TRACK), BAR))
    for name, drop, extra in VARIANTS:
        dest, off, beats = build(name, drop, extra, vdur)
        print('%-18s drop %4.0fs -> audio from %5.1fs   extra freezes: %s'
              % (name, drop, off,
                 ', '.join('%.2fs' % b for b in beats) or 'none (as original)'))
    print('\n5 variants -> %s' % OUT)
