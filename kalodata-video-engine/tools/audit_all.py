"""Score every painted spot in every delivered render, and rank the worst globally.

The point of ranking across videos rather than per video: a bad patch is bad whatever
file it is in, and the eye has to go to the worst ones first. audit.py measures each
spot in the RENDER -- how far its level sits from the ring around it, how much flatter
it is, and whether a mark survived inside it -- so a high score means a patch that
shows, not a detector that is unsure.

    python audit_all.py <accept.json> [...]
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

vids = []
for f in sys.argv[1:]:
    vids += [v for v, g in json.load(open(f)).items() if g]
vids = sorted(set(vids))
print('auditing %d carriers' % len(vids), flush=True)


def one(v):
    if not os.path.exists('spots/%s.json' % v):
        return v, None
    r = subprocess.run([sys.executable, 'audit.py', v, 'clean'],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return v, r.stderr.strip()[-200:]
    return v, None


with ThreadPoolExecutor(6) as ex:
    for v, err in ex.map(one, vids):
        if err:
            print('ERR', v, err, flush=True)

rows = []
for v in vids:
    p = 'audit_%s.json' % v
    if not os.path.exists(p):
        continue
    for r in json.load(open(p)):
        # r = [f, x, y, lev, tex, surv]
        rows.append((max(r[3], r[4]) + r[5] / 25.0, v, r))
rows.sort(reverse=True)
print('scored %d spots across %d videos' % (len(rows), len(vids)))
print('%-22s %6s %5s %5s %6s %6s %6s' % ('video', 'frame', 'x', 'y', 'lev', 'tex', 'surv'))
for sc, v, r in rows[:30]:
    print('%-22s %6d %5d %5d %6.2f %6.2f %6.1f' % (v, r[0], r[1], r[2], r[3], r[4], r[5]))
json.dump([[v] + list(r) for _, v, r in rows[:200]], open('worst_all.json', 'w'))
