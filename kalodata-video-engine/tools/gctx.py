"""Full-frame context for GROUPS, by their crispest chain.

A tile says what shape a thing is and nothing else. It cannot say that the white blob is
a lamp behind her or that the bright speck is a ring on her finger. Both of those were
erased from clean fabric before anyone looked at a whole frame.
"""
import json, os, sys, subprocess
vid = sys.argv[1]
gids = [int(x) for x in sys.argv[2].split(',')]
out = sys.argv[3]
# A fourth argument names the batch: gctx.py <vid> <groups> <out> [tag]
# Without it, the 60 delivered videos (groups_0.66.json / sweep2). With it, that batch's
# own files. The review routine is the same whichever batch the video came from, so the
# tool has to be, too -- a second copy of this script is how the two drift apart.
tag = sys.argv[4] if len(sys.argv) > 4 else None
gfile = 'groups_0.66.json' if tag is None else 'groups_%s.json' % tag
sweep = 'sweep2' if tag is None else 'sweep_%s' % tag
gs = json.load(open(gfile))[vid]
heads = [str(gs[g][0]) for g in gids]
print('groups', gids, '-> chains', heads)
subprocess.run([sys.executable, 'ctx.py', vid, ','.join(heads), out, '../videos', sweep], check=True)
