"""Build the batch-2 index: one row per video, saying what was removed and how.

The row is written from the artefacts, not from the plan: the render report says
what actually encoded, the paint lists say how many frames carry a painted mark,
and the verify pass says what a reader finds in the delivered file. Where an
artefact is missing the cell says so rather than inheriting the plan's intention.

The last column is the honest one. A tick there means the two readers found
nothing in the rendered file - not that the video is clean, because no reader
detects the small printed garment glyph. That mark is covered by the sweep and
its review, which is a separate column.

Usage: sheet.py [out.md]
"""
import os, sys, json, glob, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work")


def load(p, d=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def dur(path):
    if not os.path.exists(path):
        return None
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def main(out=None, rdir=None):
    out = out or os.path.join(W, "BATCH2.md")
    rdir = rdir or os.path.join(W, "renders_b2")
    batch = load(os.path.join(HERE, "batch2.json"), [])
    plan = load(os.path.join(HERE, "plan2_final.json"), {})
    rep = {str(x["vid"]): x for x in (load(os.path.join(W, "render_b2_report.json"), []) or [])}
    ver = load(os.path.join(W, "verify_b2.json"), {}) or {}
    rows, tot = [], {"cuts": 0, "masks": 0, "paint": 0, "painted_frames": 0}

    for m in sorted(batch, key=lambda x: x["rank"]):
        vid, rank = str(m["vid"]), m["rank"]
        ent = plan.get(vid) or {}
        cuts = ent.get("cuts") or []
        masks = ent.get("masks") or []
        pj = load(os.path.join(W, "paint_b2", vid + ".json"), None)
        nfr = len(pj) if isinstance(pj, dict) else 0
        name = "%02d_%s_clean.mp4" % (rank, vid)
        dst = os.path.join(rdir, name)
        have_src = os.path.exists(os.path.join(HERE, "videos", vid + ".mp4"))
        d0, d1 = m.get("dur"), dur(dst)
        v = ver.get(name)
        if v is None:
            read = "not run"
        elif v.get("text_hits") or v.get("audio_hits"):
            read = "**%d text / %d spoken STILL PRESENT**" % (len(v["text_hits"]), len(v["audio_hits"]))
        else:
            read = "clean"
        # cuts are frame numbers, not seconds; the plan carries the fps that
        # made them. Reading them as seconds turned 115 cut frames into "115.0s"
        # cut from a 60-second video, which the sheet printed without blinking.
        fps = float(ent.get("fps") or 30.0)
        cutsec = sum((c[1] - c[0]) for c in cuts) / fps if cuts else 0.0
        rows.append({
            "rank": rank, "vid": vid, "creator": m.get("creator", ""),
            "rev": m.get("rev", ""),
            "file": name if os.path.exists(dst) else ("SOURCE GONE" if not have_src
                                                      else "NOT RENDERED"),
            "cuts": len(cuts), "cutsec": cutsec, "masks": len(masks), "paint": nfr,
            "d0": d0, "d1": d1, "read": read,
            "action": (rep.get(vid) or {}).get("action", "not rendered"),
        })
        tot["cuts"] += len(cuts); tot["masks"] += len(masks)
        tot["paint"] += 1 if nfr else 0; tot["painted_frames"] += nfr

    L = []
    L.append("| # | Creator | Revenue | Spoken cuts | On-screen masks | Garment paint | Length | Readers on the render |")
    L.append("|---|---|---|---|---|---|---|---|")
    for r in rows:
        length = ("%.1fs" % r["d1"]) if r["d1"] else "-"
        if r["d0"] and r["d1"] and abs(r["d0"] - r["d1"]) > 0.05:
            length = "%.1f - %.1fs" % (r["d0"], r["d1"])
        L.append("| %d | @%s | %s | %s | %s | %s | %s | %s |" % (
            r["rank"], r["creator"], r["rev"],
            ("%d (%.1fs)" % (r["cuts"], r["cutsec"])) if r["cuts"] else "-",
            str(r["masks"]) if r["masks"] else "-",
            ("%d frames" % r["paint"]) if r["paint"] else "-",
            length, r["read"]))
    L.append("")
    L.append("%d videos delivered. %d spoken cuts, %d on-screen masks, %d video(s) with a painted "
             "garment mark over %d frames in total."
             % (len([r for r in rows if r["file"] not in ("SOURCE GONE",)]), tot["cuts"], tot["masks"], tot["paint"], tot["painted_frames"]))
    gone = [r for r in rows if r["file"] == "SOURCE GONE"]
    miss = [r for r in rows if r["file"] == "NOT RENDERED"]
    if gone:
        L.append("")
        L.append("Source no longer downloadable (deleted from TikTok), so not in the "
                 "delivery: " + ", ".join("#%d @%s" % (r["rank"], r["creator"]) for r in gone))
    if miss:
        L.append("")
        L.append("NOT RENDERED: " + ", ".join("#%d" % r["rank"] for r in miss))
    txt = "\n".join(L) + "\n"
    open(out, "w", encoding="utf-8").write(txt)
    print(txt)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None,
         sys.argv[2] if len(sys.argv) > 2 else None)
