"""Swap in clean no-watermark sources and reproduce every edit on them.

Nothing has to be redone, because no edit lives in a rendered file. The cuts
and caption masks are in plan2_final.json, the painted marks are in
work/paint_b2/<vid>.json, and the tracks those came from are in work/follow/.
Replacing the source and re-rendering reproduces all of it exactly.

That only holds while the replacement is frame-identical, and this is the part
worth being strict about. Every cut, mask and disc is a FRAME NUMBER. A source
with one extra frame at the head shifts all of them by one; a source at a
different fps shifts them progressively. Either way the render succeeds, the
log looks normal, and the paint lands somewhere it was never meant to go. There
is no error to notice - only a worse video.

So a candidate is compared on width, height, frame count and fps, and is used
only on an exact match. A mismatch is reported and the old file is left in
place. The original is backed up before any swap, so this is reversible.

Usage: reapply.py [--render=DIR] [--no-audit] [--dry-run]
"""
import os, sys, json, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "videos")
NEW = os.path.join(HERE, "videos_nw_norm")   # normalised to the original shape
BAK = os.path.join(HERE, "videos_watermarked")
PY = "C:/Users/keita/.venvs/video-edit/Scripts/python.exe"
RENDERS = ("C:/Users/keita/OneDrive/Desktop/.claude/worktrees/"
           "remove-halara-videos-934527/halara-logo-removal/renders/batch2")


def shape(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=width,height,nb_frames,r_frame_rate",
                        "-of", "csv=p=0", p], capture_output=True, text=True).stdout
    parts = (o or "").strip().split(",")
    return tuple(parts) if len(parts) >= 4 else None


def main(rdir=RENDERS, audit=True, dry=False):
    batch = json.load(open(os.path.join(HERE, "batch2.json"), encoding="utf-8"))
    r_of = {str(m["vid"]): m["rank"] for m in batch}
    os.makedirs(BAK, exist_ok=True)
    swapped, refused, missing = [], [], []

    for f in sorted(os.listdir(NEW)) if os.path.isdir(NEW) else []:
        if not f.endswith(".mp4"):
            continue
        vid = f[:-4]
        cur = os.path.join(SRC, f)
        new = os.path.join(NEW, f)
        rank = r_of.get(vid)
        if not os.path.exists(cur):
            missing.append((rank, vid, "no current source to compare against"))
            continue
        a, b = shape(cur), shape(new)
        if a is None or b is None:
            refused.append((rank, vid, "could not probe one of them"))
            continue
        if a != b:
            refused.append((rank, vid, "shape differs: current %s vs clean %s" % (a, b)))
            continue
        print("  #%-3s %s  matches %s - swapping" % (rank, vid, ",".join(a)), flush=True)
        if not dry:
            bak = os.path.join(BAK, f)
            if not os.path.exists(bak):
                shutil.copy2(cur, bak)
            shutil.copy2(new, cur)
        swapped.append((rank, vid))

    if refused:
        print("\n%d file(s) REFUSED - left untouched:" % len(refused))
        for rank, vid, why in refused:
            print("   #%-3s %s  %s" % (rank, vid, why))
    if missing:
        for rank, vid, why in missing:
            print("   #%-3s %s  %s" % (rank, vid, why))
    if not swapped:
        print("\nnothing to reapply")
        return
    if dry:
        print("\ndry run - %d would be swapped" % len(swapped))
        return

    # re-render only the ones whose source changed
    for rank, vid in swapped:
        for g in os.listdir(rdir):
            if g.startswith("%02d_" % rank) and g.endswith(".mp4"):
                os.remove(os.path.join(rdir, g))
    print("\nre-rendering %d video(s)..." % len(swapped), flush=True)
    subprocess.run([PY, "-I", os.path.join(HERE, "render_b2.py"), rdir,
                    os.path.join(HERE, "plan2_final.json"), "--skip-existing"],
                   cwd=HERE)

    if not audit:
        return
    print("\nauditing the re-rendered files for all four classes...", flush=True)
    rows = []
    for rank, vid in swapped:
        o = subprocess.run([PY, "-I", os.path.join(HERE, "audit_video.py"),
                            str(rank), "--render=" + rdir, "--step=8"],
                           capture_output=True, text=True, cwd=HERE)
        t = o.stdout or ""
        i = t.find("{")
        try:
            d = json.loads(t[i:])
        except Exception:
            print("   #%-3s audit did not parse" % rank)
            continue
        rows.append(d)
        print("   #%-3s garment %-3d watermark %-3d brand %-3d blur %-3d  %s"
              % (rank, d["n_garment"], d["n_watermark"], d["n_brand"],
                 d["n_blur"], "CLEAN" if d["clean"] else "look at this"),
              flush=True)
    json.dump(rows, open(os.path.join(HERE, "work", "reapply_audit.json"), "w"),
              indent=1)
    still = [d for d in rows if d.get("n_watermark")]
    if still:
        print("\n%d still report a watermark after the swap: %s"
              % (len(still), ", ".join("#%s" % d["rank"] for d in still)))
    print("\ncandidates are for a person to look at - this detector has called a "
          "highlight and the TikTok logo itself a garment mark.")


if __name__ == "__main__":
    rd = ([x.split("=", 1)[1] for x in sys.argv[1:] if x.startswith("--render=")]
          or [RENDERS])[0]
    main(rd, "--no-audit" not in sys.argv, "--dry-run" in sys.argv)
