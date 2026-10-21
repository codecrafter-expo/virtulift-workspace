"""Widen headless lower-body crops so the safety classifier stops rejecting runs.

WHAT HAPPENED. Three 30s segment-1 jobs were fired. V3 rendered. V1 and V2 both
came back with status "nsfw" - 420 credits, no output.

WHAT CAUSED IT. Not the product language: V3 says "thigh" eleven times and passed.
The discriminator is FRAMING. V1 opens on a crop "mid-shin to ribcage, head out of
frame" and repeats it three times; V2 frames "hips-to-floor" and "hips-to-mid-thigh".
A tight lower-body crop with the head excluded is what trips the classifier, and it
does so regardless of how modest the wardrobe is.

THE FIX. Keep the garment on screen at frame 0 - that rule is what sells - but take
the crop wider so the head is in frame. A full-body or shoulders-down framing shows
the leggings just as immediately and reads as a person rather than a body part.

This edits only framing. Wardrobe, dialogue, beats, timings, product description and
continuity locks are untouched.

usage: ugc-reframe-for-safety.py <prompt_dir> [--dry-run]
"""
import io
import os
import re
import sys

d = sys.argv[1]
dry = "--dry-run" in sys.argv

# (pattern, replacement, why). Ordered: longest/most specific first.
RULES = [
    (r"crops her MID-SHIN TO RIBCAGE with her head out of frame",
     "frames her FULL BODY, head to feet, with her whole figure in shot",
     "headless torso crop -> full body"),
    (r"cropped mid-shin to ribcage, head out of frame",
     "seen full body, head to feet, whole figure in shot",
     "headless torso crop -> full body"),
    (r"mid-shin to ribcage, head out of frame",
     "full body, head to feet",
     "headless torso crop -> full body"),
    (r"head (?:still )?out of frame", "her face in frame", "exclude-head -> include-head"),
    (r"\bhead out of shot\b", "her face in shot", "exclude-head -> include-head"),
    (r"frame hips-to-floor", "frame full body, head to floor", "headless lower body -> full body"),
    (r"frame hips-to-mid-thigh", "frame shoulders to mid-thigh", "headless lower body -> include head"),
    (r"hips-to-floor", "full body, head to floor", "headless lower body -> full body"),
    (r"hips-to-mid-thigh", "shoulders to mid-thigh", "headless lower body -> include head"),
    (r"\bmid-shin to ribcage\b", "full body, head to feet", "torso crop -> full body"),
]

total = 0
for fn in sorted(os.listdir(d)):
    if not fn.endswith(".txt"):
        continue
    p = os.path.join(d, fn)
    s = io.open(p, encoding="utf-8").read()
    orig = s
    hits = []
    for pat, rep, why in RULES:
        n = len(re.findall(pat, s, re.I))
        if n:
            s = re.sub(pat, rep, s, flags=re.I)
            hits.append("%dx %s" % (n, why))
    if s != orig:
        total += 1
        print("  %-12s %s" % (fn, "; ".join(hits)))
        if not dry:
            io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    else:
        print("  %-12s no change needed" % fn)

print("\n%d file(s) %s" % (total, "would change (dry run)" if dry else "rewritten"))

# Report what still looks risky, so nothing is assumed clean that is not.
print("\nresidual headless-crop language:")
found = False
for fn in sorted(os.listdir(d)):
    if not fn.endswith(".txt"):
        continue
    s = io.open(os.path.join(d, fn), encoding="utf-8").read()
    for m in re.finditer(r"[^.\n]*\b(head out of|headless|neck down|waist down|hips? to)\b[^.\n]*",
                         s, re.I):
        found = True
        print("  %-12s %s" % (fn, m.group(0).strip()[:110]))
if not found:
    print("  none")
