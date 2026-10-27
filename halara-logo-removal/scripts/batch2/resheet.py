"""Redraw every check sheet in full, for tracks whose sheets were cut short.

locate.py used to pass kf[::step][:MAXCHECK] to boxcheck. That reads like an
even sample and is not: with 8 keyframes the step is 1, so it drew the FIRST
six and dropped the last two, and with 104 keyframes it drew six and dropped
98. It cut the tail off every run, and the tail is where a follow drifts.

Across the 40 tracks already located, 31 have an unseen tail and 487 keyframes
were never drawn at all. The agents who signed those off were answering about
the part they were shown.

Relocating would mean redoing pose detection, decoding and following, which is
the expensive part and is not what was wrong. The tracks are fine; only the
pictures of them were short. So this redraws from the track files that already
exist and nothing else is recomputed.

Rows are capped the same way locate.py now caps them - evenly sampled but
always keeping BOTH ends, because the ends are the point - and the cap also
keeps boxcheck under zoomfr.grab's 24-frame decode guard.

Usage: resheet.py [OUT.json]
"""
import os, sys, json, glob

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import boxcheck

FOLLOW = os.path.join(HERE, "work", "follow")
MAXROWS = 24


def rows_of(kf):
    if len(kf) <= MAXROWS:
        return kf
    idx = sorted({0, len(kf) - 1} |
                 {round(i * (len(kf) - 1) / (MAXROWS - 1)) for i in range(MAXROWS)})
    return [kf[i] for i in idx]


def main(outp=None):
    out = []
    for p in sorted(glob.glob(os.path.join(FOLLOW, "*.json"))):
        if p.endswith("_items.json"):
            continue
        try:
            rec = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(rec, dict) or "keyframes" not in rec:
            continue
        name = os.path.basename(p)[:-5]
        vid = name.split("_f")[0]
        kf = rec["keyframes"]
        pick = rows_of(kf)
        items = [{"vid": vid, "frame": k["f"], "box": k["box"],
                  "label": "f%d" % k["f"]} for k in pick]
        ip = os.path.join(FOLLOW, name + "_allitems.json")
        json.dump(items, open(ip, "w"), indent=1)
        pages = boxcheck.main(ip, os.path.join(FOLLOW, name + "_full")) or []
        rec_out = {"track": p, "vid": vid, "name": name,
                   "keyframes": len(kf), "rows": len(items),
                   "was_shown": min(6, len(kf)), "pages": pages,
                   "f0": rec.get("f0"), "f1": rec.get("f1"),
                   "unseen_before": max(0, len(kf) - 6)}
        out.append(rec_out)
        print("  %-44s %3d keyframes -> %2d row(s), %d page(s)  (was %d)"
              % (name, len(kf), len(items), len(pages), rec_out["was_shown"]),
              flush=True)
    if outp:
        json.dump(out, open(outp, "w"), indent=1)
        print("wrote", outp)
    print("\n%d track(s) redrawn; %d had an unseen tail before"
          % (len(out), sum(1 for o in out if o["unseen_before"])))
    return out


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
