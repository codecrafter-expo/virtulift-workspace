"""Single-pass render: inpaint every tracked badge spot, optionally drop a frame
range, encode once.

Quality: original resolution / frame rate / pixel format, one decode -> one encode,
CRF 15 preset slow, audio stream-copied unless a cut forces a re-encode.

Usage: render2.py NAME SRC TRACKJSON OUT [cut_start_frame cut_end_frame]
"""
import sys, os, json, subprocess
import numpy as np, cv2

SD = os.path.dirname(os.path.abspath(__file__))


def probe(p):
    s = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height,r_frame_rate", "-of", "json", p],
        capture_output=True, text=True).stdout)["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return int(s["width"]), int(s["height"]), f"{num}/{den}"


_FEATHER = {}


def feather(R):
    if R not in _FEATHER:
        n = 2 * R + 1
        yy, xx = np.mgrid[0:n, 0:n]
        d = np.sqrt((yy - R) ** 2 + (xx - R) ** 2)
        _FEATHER[R] = np.clip((R - 0.5 - d) / 2.0, 0, 1).astype(np.float32)
    return _FEATHER[R]


def patch(frame, cx, cy, R, rng):
    """Inpaint a feathered disc and re-add grain matched to the surrounding fabric."""
    h, w = frame.shape[:2]
    y0, y1, x0, x1 = cy - R, cy + R + 1, cx - R, cx + R + 1
    if y0 < 0 or x0 < 0 or y1 > h or x1 > w:
        return
    sub = frame[y0:y1, x0:x1]
    n = 2 * R + 1
    mask = np.zeros((n, n), np.uint8)
    cv2.circle(mask, (R, R), R - 1, 255, -1)
    filled = cv2.inpaint(sub, mask, 7, cv2.INPAINT_TELEA)
    extm = np.ones((n, n), np.uint8)
    cv2.circle(extm, (R, R), R - 1, 0, -1)
    ext = extm.astype(bool)
    hp = sub.astype(np.float32) - cv2.GaussianBlur(sub.astype(np.float32), (0, 0), 1.2)
    sigma = float(np.std(hp[ext])) if ext.any() else 2.0
    sigma = float(np.clip(sigma, 0.6, 6.0))
    noise = rng.normal(0.0, sigma, (n, n, 3)).astype(np.float32)
    out = np.clip(filled.astype(np.float32) + noise, 0, 255)
    a = feather(R)[..., None]
    frame[y0:y1, x0:x1] = (out * a + sub.astype(np.float32) * (1 - a)).astype(np.uint8)


def radius_of(d):
    """Paint radius. blobdet entries carry 'a' (area) and r is already the blob
    radius; template entries carry r as the template half-width."""
    if "a" in d:
        return max(9, int(round(d["r"])) + 6)
    return max(8, int(round(d["r"] * 0.52)) + 4)


def main():
    name, src, tj, outp = sys.argv[1:5]
    cut = None
    if len(sys.argv) > 6:
        cut = (int(sys.argv[5]), int(sys.argv[6]))
    w, h, fps = probe(src)
    raw = json.load(open(tj))
    det = {}
    for k, v in raw.items():
        det[int(k)] = v if isinstance(v, list) else [v]
    rng = np.random.default_rng(12345)

    dec = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
        stdout=subprocess.PIPE, bufsize=w * h * 3 * 8)
    enc_cmd = ["ffmpeg", "-y", "-v", "error",
               "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", fps, "-i", "-",
               "-i", src]
    if cut:
        num, den = fps.split("/")
        r = float(num) / float(den)
        a0, a1 = cut[0] / r, cut[1] / r
        fc = (f"[1:a]atrim=0:{a0:.5f},asetpts=PTS-STARTPTS[x0];"
              f"[1:a]atrim={a1:.5f},asetpts=PTS-STARTPTS[x1];[x0][x1]concat=n=2:v=0:a=1[aout]")
        enc_cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[aout]",
                    "-c:a", "aac", "-b:a", "192k"]
    else:
        enc_cmd += ["-map", "0:v", "-map", "1:a", "-c:a", "copy"]
    enc_cmd += ["-c:v", "libx264", "-crf", "15", "-preset", "slow",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", outp]
    enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)

    n = w * h * 3
    idx = painted = dropped = spots = 0
    while True:
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        if cut and cut[0] <= idx < cut[1]:
            idx += 1; dropped += 1; continue
        f = np.frombuffer(b, np.uint8).reshape(h, w, 3).copy()
        ds = det.get(idx)
        if ds:
            for d in ds:
                patch(f, d["x"], d["y"], radius_of(d), rng)
                spots += 1
            painted += 1
        enc.stdin.write(f.tobytes())
        idx += 1
    dec.stdout.close(); dec.wait()
    enc.stdin.close(); enc.wait()
    print(f"{name}: frames={idx} painted_frames={painted} spots={spots} dropped={dropped} -> {outp}")


main()
