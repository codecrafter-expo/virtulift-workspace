"""Where to look in each delivered file: the frame spans of the groups a person accepted,
turned into timestamps.

Generated, not typed. The last index was written by hand from the batch notes and said
every delivered file was clean; three of them were not. A table derived from the accept
lists cannot say something the accept lists do not.
"""
import json, os, subprocess, sys

def fps_of(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                        '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', p],
                       capture_output=True, text=True)
    n, d = r.stdout.strip().split('/')
    return float(n) / float(d)

def spans(vid, acc, grp, sweep, pad=0.5, merge=1.5):
    tr = json.load(open(os.path.join(sweep, vid + '.json')))['tracks']
    f = fps_of('../videos/%s.mp4' % vid)
    iv = []
    for gi in acc[vid]:
        for c in grp[vid][gi]:
            ch = tr[int(c)]
            iv.append((ch['f0'] / f - pad, ch['f1'] / f + pad))
    iv.sort()
    out = []
    for a, b in iv:
        if out and a <= out[-1][1] + merge:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([max(0.0, a), b])
    return ['%d:%02d-%d:%02d' % (int(a)//60, int(a)%60, int(b+0.999)//60, int(b+0.999)%60)
            for a, b in out]

if __name__ == '__main__':
    acc = json.load(open(sys.argv[1])); grp = json.load(open(sys.argv[2])); sw = sys.argv[3]
    for v in sorted(acc):
        if acc[v]:
            print(v, '|', ', '.join(spans(v, acc, grp, sw)))
