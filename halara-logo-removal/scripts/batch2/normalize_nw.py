"""Make each clean download exactly the shape of the file it replaces.

A no-watermark download is the same footage, but the service hands it back in
whatever form it likes: #34 came as 720x1280, #43 and #45 as 1080x1920, and
#45 and #65 at 60fps where the originals are 30. Frame count doubles at 60fps.

That matters because every edit in this project is a FRAME NUMBER and a PIXEL
BOX. A 1080x1920 source moves every painted disc by a factor of 1.875; a 60fps
source puts every cut and every track half a video away from where it belongs.
Neither produces an error - the render succeeds and the result is wrong.

So each file is re-encoded to the original's exact width, height and frame
rate, and then the frame count is checked. Only an exact match is accepted.
Scaling and frame-rate conversion are deterministic, so this is reproducible,
and the normalised file is written beside the download rather than over it.

Usage: normalize_nw.py [vid ...]
"""
import os, sys, json, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "videos")
NEW = os.path.join(HERE, "videos_nw")
NORM = os.path.join(HERE, "videos_nw_norm")


def shape(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=width,height,nb_frames,r_frame_rate",
                        "-of", "csv=p=0", p], capture_output=True, text=True).stdout
    q = (o or "").strip().split(",")
    if len(q) < 4:
        return None
    return {"w": int(q[0]), "h": int(q[1]), "fps": q[2], "n": int(q[3])}


def main(only=None):
    os.makedirs(NORM, exist_ok=True)
    ok, bad = [], []
    for f in sorted(os.listdir(NEW)):
        if not f.endswith(".mp4"):
            continue
        vid = f[:-4]
        if only and vid not in only:
            continue
        cur, new = os.path.join(SRC, f), os.path.join(NEW, f)
        dst = os.path.join(NORM, f)
        a, b = shape(cur), shape(new)
        if not a or not b:
            bad.append((vid, "could not probe")); continue
        if (a["w"], a["h"], a["n"], a["fps"]) == (b["w"], b["h"], b["n"], b["fps"]):
            if not os.path.exists(dst):
                import shutil; shutil.copy2(new, dst)
            ok.append((vid, "already identical")); continue
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", new,
               "-vf", "scale=%d:%d,fps=%s" % (a["w"], a["h"], a["fps"]),
               "-c:v", "libx264", "-preset", "medium", "-crf", "17",
               "-pix_fmt", "yuv420p", "-c:a", "copy", dst]
        print("  %s  %dx%d@%s n=%d  ->  %dx%d@%s n=%d"
              % (vid, b["w"], b["h"], b["fps"], b["n"],
                 a["w"], a["h"], a["fps"], a["n"]), flush=True)
        subprocess.run(cmd, capture_output=True)
        c = shape(dst)
        # A 60->30 conversion rounds the frame count down: 2336 halves to 1168
        # where the original has 1169. The footage lines up - only the final
        # frame is absent - so clone the last frame to make the counts equal
        # rather than accept an off-by-one that would quietly shift nothing now
        # and something later. Anything bigger than a couple of frames is a
        # real difference and is still refused.
        if c and c["n"] < a["n"] and (a["n"] - c["n"]) <= 2                 and (c["w"], c["h"]) == (a["w"], a["h"]):
            short = a["n"] - c["n"]
            pad = dst + ".pad.mp4"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", dst,
                            "-vf", "tpad=stop_mode=clone:stop=%d" % short,
                            "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                            "-pix_fmt", "yuv420p", "-c:a", "copy", pad],
                           capture_output=True)
            q = shape(pad)
            if q and q["n"] == a["n"]:
                os.replace(pad, dst)
                c = q
                print("     cloned %d final frame(s) to match %d"
                      % (short, a["n"]), flush=True)
            elif os.path.exists(pad):
                os.remove(pad)
        if c and (c["w"], c["h"], c["n"]) == (a["w"], a["h"], a["n"]):
            ok.append((vid, "normalised to %dx%d n=%d" % (c["w"], c["h"], c["n"])))
        else:
            got = "%dx%d n=%d" % (c["w"], c["h"], c["n"]) if c else "unreadable"
            bad.append((vid, "still differs after normalise: wanted %dx%d n=%d, got %s"
                        % (a["w"], a["h"], a["n"], got)))
    print("\n%d ready, %d not usable" % (len(ok), len(bad)))
    for v, m in ok:
        print("   OK      %s  %s" % (v, m))
    for v, m in bad:
        print("   REFUSE  %s  %s" % (v, m))
    return ok, bad


if __name__ == "__main__":
    main(set(sys.argv[1:]) or None)
