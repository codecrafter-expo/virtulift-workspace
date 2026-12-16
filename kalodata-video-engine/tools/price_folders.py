"""price_folders.py --media <media dir>: sort the studied videos into one folder per price category.

<media>/by_category/<category>/<GMV rank>_<video id>.mp4, named like the tabs in price_study.xlsx.
Every file is a hard link to the one in <media>/videos, so the copies take no disk space and
deleting one here leaves the original alone. Editing one in place would change both.

Re-run after the labels change: links that no longer belong are removed, and only when the
original is still in videos/. Files this script did not name are never touched.
"""
import argparse, json, os, re, sys

LABEL = {"none": "No price", "audio_only": "Price in audio only",
         "screen_only": "Price on screen only", "both": "Price in audio AND on screen"}
OURS = re.compile(r"^\d{3,}_(\d+)\.mp4$")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--media", required=True)
    a = ap.parse_args()
    rows = json.load(open(os.path.join(a.media, "report", "price_study.json"), encoding="utf-8"))
    src = os.path.join(a.media, "videos")
    out = os.path.join(a.media, "by_category")

    want = {}                                          # path -> original
    for v in rows:
        p = os.path.join(out, LABEL[v["bucket"]], "%03d_%s.mp4" % (v["pos"], v["id"]))
        want[p] = os.path.join(src, "%s.mp4" % v["id"])
    missing = [s for s in want.values() if not os.path.exists(s)]
    if missing:
        sys.exit("%d originals missing, e.g. %s" % (len(missing), missing[0]))

    made = gone = 0
    for label in LABEL.values():
        d = os.path.join(out, label)
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(d):
            p, m = os.path.join(d, f), OURS.match(f)
            if not m or p in want:
                continue
            orig = os.path.join(src, m.group(1) + ".mp4")
            if os.path.exists(orig) and os.path.samefile(orig, p):
                os.remove(p)
                gone += 1
    for p, s in want.items():
        if os.path.exists(p):
            if not os.path.samefile(p, s):
                sys.exit("not a link to the original, left alone: " + p)
            continue
        os.link(s, p)
        made += 1

    for label in LABEL.values():
        print("%4d  %s" % (len(os.listdir(os.path.join(out, label))), label))
    print("%d linked, %d stale links removed -> %s" % (made, gone, out))


if __name__ == "__main__":
    main()
