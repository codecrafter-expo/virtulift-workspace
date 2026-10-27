"""Build the chunk list the sweep review runs on, from the pages that exist.

Three page sets feed one review:

  torso   work/bands/<vid>_torso_pNN.png      batch 2, shoulders to hip
  wide    work/bands/<vid>_wide_pNN.png       batch 2, whole frame
  b1      work/gsweep2/b1_<nn>_<vid>_clean_pNN.png
          batch 1's DELIVERED renders, re-swept through the rebuilt sweep. The
          sweep that cleared them was later measured too small to show the mark,
          so a confirmed sighting here is a logo that shipped. Its verify step
          has to open the render, not the source, so the chunk carries that path.

Counting the files rather than trusting a log means a video whose sweep died
half way shows up as short instead of silently contributing fewer pages.

Usage: chunks.py OUT.json [pages_per_chunk]
"""
import os, sys, json, glob, re

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work")
RENDERS_B1 = ("C:/Users/keita/OneDrive/Desktop/.claude/worktrees/"
              "remove-halara-videos-934527/halara-logo-removal/renders/top20")
PER = 25


def rank_of(batch, vid):
    for m in batch:
        if str(m["vid"]) == str(vid):
            return m["rank"]
    return 0


def split(stem, vid, rank, band, n, directory, video_path=None):
    nparts = -(-n // PER)
    out = []
    for p in range(nparts):
        c = {"rank": rank, "vid": vid, "band": band, "stem": stem,
             "dir": directory.replace("\\", "/"),
             "p0": p * PER, "p1": min(n - 1, (p + 1) * PER - 1),
             "part": p, "nparts": nparts}
        if video_path:
            c["video_path"] = video_path.replace("\\", "/")
        out.append(c)
    return out


def main(outp, per=PER):
    global PER
    PER = per
    batch = json.load(open(os.path.join(HERE, "batch2.json"), encoding="utf-8"))
    chunks, tally = [], {}

    bands_dir = os.path.join(W, "bands")
    for band in ("torso", "wide"):
        for vid in sorted({os.path.basename(p).split("_" + band + "_")[0]
                           for p in glob.glob(os.path.join(bands_dir, "*_%s_p*.png" % band))}):
            n = len(glob.glob(os.path.join(bands_dir, "%s_%s_p*.png" % (vid, band))))
            chunks += split("%s_%s" % (vid, band), vid, rank_of(batch, vid), band, n, bands_dir)
            tally[band] = tally.get(band, 0) + n

    gdir = os.path.join(W, "gsweep2")
    stems = sorted({re.sub(r"_p\d+\.png$", "", os.path.basename(p))
                    for p in glob.glob(os.path.join(gdir, "b1_*_p*.png"))})
    for stem in stems:
        n = len(glob.glob(os.path.join(gdir, "%s_p*.png" % stem)))
        m = re.match(r"b1_(\d+)_(\d+)_clean$", stem)
        if not m:
            print("  skip %s: unexpected name, cannot find its render" % stem)
            continue
        idx, vid = m.group(1), m.group(2)
        render = os.path.join(RENDERS_B1, "%s_%s_clean.mp4" % (idx, vid))
        if not os.path.exists(render):
            print("  skip %s: no render at %s" % (stem, render))
            continue
        chunks += split(stem, vid, int(idx), "garment", n, gdir, render)
        tally["b1"] = tally.get("b1", 0) + n

    json.dump(chunks, open(outp, "w"), indent=1)
    per_band = {}
    for c in chunks:
        k = "b1" if c.get("video_path") else c["band"]
        per_band[k] = per_band.get(k, 0) + 1
    print("pages: %s" % tally)
    print("chunks: %s  total %d" % (per_band, len(chunks)))
    print("wrote", outp)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else PER)
