"""Link mark2 spots into tracklets so a human judges tracks, not spots.

mark2 is tuned for recall and returns hundreds of spots per video; most are one
object seen many times - a cushion edge, a fingernail, a ceiling light. Linking
them by proximity collapses a video to a handful of tracks, and a track is
something you can look at once and rule in or out.

Deliberately NOT filtering on length or score here. On #09 the false positive
(a teal cushion) is both longer-lived and similarly scored to the real roundel,
so any automatic rule that kills it also kills the logo. The filter is the eye;
this just makes the eye's job small.

Usage: link.py SPOTS.json OUT.json [maxmove] [maxgap]
"""
import sys, json

spots, outp = sys.argv[1], sys.argv[2]
MAXMOVE = float(sys.argv[3]) if len(sys.argv) > 3 else 34.0
MAXGAP = int(sys.argv[4]) if len(sys.argv) > 4 else 6

d = json.load(open(spots))
frames = sorted(int(k) for k in d)
tracks = []          # each: {"last": f, "pts": [(f, spot)]}
for f in frames:
    for s in d[str(f)]:
        best, bd = None, 1e9
        for t in tracks:
            if f - t["last"] > MAXGAP or f == t["last"]:
                continue
            lf, ls = t["pts"][-1]
            dist = ((ls["x"]-s["x"])**2 + (ls["y"]-s["y"])**2) ** 0.5
            # allow more drift across a longer gap
            if dist < bd and dist <= MAXMOVE * max(1, f - lf) ** 0.75:
                best, bd = t, dist
        if best is None:
            tracks.append({"last": f, "pts": [(f, s)]})
        else:
            best["pts"].append((f, s)); best["last"] = f

out = []
for i, t in enumerate(tracks):
    fs = [p[0] for p in t["pts"]]
    sc = [p[1]["score"] for p in t["pts"]]
    sz = [max(p[1]["bw"], p[1]["bh"]) for p in t["pts"]]
    xs = [p[1]["x"] for p in t["pts"]]; ys = [p[1]["y"] for p in t["pts"]]
    span = max(fs) - min(fs) + 1
    travel = ((max(xs)-min(xs))**2 + (max(ys)-min(ys))**2) ** 0.5
    out.append({"id": i, "f0": min(fs), "f1": max(fs), "n": len(fs), "span": span,
                "score_mean": round(sum(sc)/len(sc), 3), "score_max": round(max(sc), 3),
                "size_mean": round(sum(sz)/len(sz), 1), "travel": round(travel, 1),
                "pts": [[f, s["x"], s["y"], s["bw"], s["bh"], round(s["score"], 3)]
                        for f, s in t["pts"]]})
out.sort(key=lambda t: -t["n"])
json.dump(out, open(outp, "w"))
print(f"{len(d)} frames, {sum(len(v) for v in d.values())} spots -> {len(out)} tracks")
print("id  f0    f1    n   span  score  size  travel")
for t in out[:22]:
    print("%-3d %-5d %-5d %-4d %-5d %.2f   %-5.1f %.0f" %
          (t["id"], t["f0"], t["f1"], t["n"], t["span"], t["score_mean"],
           t["size_mean"], t["travel"]))
