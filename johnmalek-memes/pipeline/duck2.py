"""Aura variants: original dialogue up front, music as a bed that SWELLS when he stops.

WHY NOT sidechaincompress (my first attempt, measured and rejected)
Ducking needs a clean voice as the key. This source's audio is dialogue mixed with
its OWN music bed, so the key never drops below threshold -- the compressor clamped
a near-constant ~6dB and gave only 0.71dB of extra duck during speech. Verified with
a controlled render (sidechain on vs off, everything else identical, no loudnorm):
separation -0.71dB, corr(voice, duck) -0.05. Inaudible. Wrong tool for this input.

WHY NOT auto-detected speech regions
Tried twice. A dB-percentile gate returned 0.49s of speech in a 20s clip; a
voice/bass ratio gate returned 0.42s. Both plainly wrong -- the whole clip is
voice-band dominant because it's a phone recording with thin music. The signal
doesn't support automatic segmentation here.

WHAT IT ACTUALLY DOES
A scripted envelope, which is honest about the one thing the audio does tell us
clearly: voice/bass ratio collapses to 0.61 at 17s, so the dialogue is done by then.
Music sits at BED level through the talking, then ramps to FULL across the first
freeze beat at 14.0s -- which is also where the track's drop was placed, so the swell
and the drop arrive together. Static, predictable, and audible.
"""
import os, subprocess, sys

SRC_VIDEO = 'refs/src20.mp4'
TRACK = 'sounds/s1_funk.m4a'
IN_DIR = 'out_variants'
OUT = 'out_variants_ducked'

FIRST_FREEZE = 14.00
SWELL_AT = 14.00      # music rises here, on the first freeze / drop
SWELL_LEN = 1.10      # ramp length
BED = 0.20            # music level under the dialogue
FULL = 0.95           # music level once he's done
VOICE = 1.9           # dialogue gain

VARIANTS = {
    'v1_first_drop': 14.54,
    'v2_mid_drop': 36.36,
    'v3_peak_drop': 47.28,
    'v4_late_drop': 61.81,
    'v5_hardest': 90.74,
}


def run(args):
    p = subprocess.run(args, capture_output=True, text=True)
    if p.returncode != 0:
        sys.stderr.write('\n' + ' '.join(args) + '\n' + p.stderr[-1800:] + '\n')
        raise SystemExit(1)


def dur(p):
    return float(subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
         '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)


def envelope():
    a, b = SWELL_AT, SWELL_AT + SWELL_LEN
    slope = (FULL - BED) / SWELL_LEN
    return ("volume='if(lt(t,%.2f),%.3f,if(lt(t,%.2f),%.3f+(t-%.2f)*%.4f,%.3f))'"
            ":eval=frame" % (a, BED, b, BED, a, slope, FULL))


def build(name, drop):
    vid = os.path.join(IN_DIR, name + '.mp4')
    d = dur(vid)
    off = max(0.0, drop - FIRST_FREEZE)
    dest = os.path.join(OUT, name + '.mp4')

    fc = ('[1:a]atrim=duration=%.3f,asetpts=N/SR/TB,highpass=f=90,'
          'volume=%.2f[vx];'
          '[2:a]atrim=duration=%.3f,asetpts=N/SR/TB,%s[mus];'
          '[vx][mus]amix=inputs=2:duration=first:dropout_transition=0:'
          'normalize=0,alimiter=limit=0.95,'
          'afade=t=in:st=0:d=0.25,afade=t=out:st=%.3f:d=0.45[a]'
          % (d, VOICE, d, envelope(), max(0.0, d - 0.45)))

    run(['ffmpeg', '-v', 'error', '-y',
         '-i', vid, '-i', SRC_VIDEO, '-ss', '%.3f' % off, '-i', TRACK,
         '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
         '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
         '-ar', '44100', '-ac', '2', '-shortest', dest])
    return dest, off, d


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    print('bed %.2f -> full %.2f across %.1fs at t=%.1fs | voice %.1f\n'
          % (BED, FULL, SWELL_LEN, SWELL_AT, VOICE))
    for name, drop in VARIANTS.items():
        if not os.path.exists(os.path.join(IN_DIR, name + '.mp4')):
            print('missing', name); continue
        dest, off, d = build(name, drop)
        print('%-18s music from %5.2fs  dur %.2fs' % (name, off, d))
    print('\n-> %s' % OUT)
