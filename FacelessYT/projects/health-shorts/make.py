"""Spec-driven build: fetch -> gfx -> vo -> assemble.  Usage: python make.py <id|all>

Generalised from projects/bp-tracker-ad. Handles any item count (5..8) by
computing the cascade offsets from the number of cards.
"""
import json
import math
import pathlib
import subprocess
import sys
import time

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\FacelessYT\engine")
import requests                                          # noqa: E402
from PIL import Image, ImageDraw, ImageFont              # noqa: E402

import voice_edge                                        # noqa: E402
from specs import ALL                                    # noqa: E402

ROOT = pathlib.Path(__file__).parent
FONTS = pathlib.Path(r"C:\Users\keita\OneDrive\Desktop\FacelessYT\style\fonts")
ENV = pathlib.Path(r"C:\Users\keita\OneDrive\Desktop\atkins-doc\.env")

W, H, FPS = 1080, 1920, 30
RED, MINT, WHITE = (253, 76, 76, 255), (126, 232, 198, 255), (255, 255, 255, 255)
VOICE, RATE = "en-US-AndrewNeural", "-6%"
COVER = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
CARD_W, CARD_H, BORDER = 520, 924, 8
CARD = (f"scale={CARD_W}:{CARD_H}:force_original_aspect_ratio=increase,"
        f"crop={CARD_W}:{CARD_H},"
        f"pad={CARD_W + 2 * BORDER}:{CARD_H + 2 * BORDER}:{BORDER}:{BORDER}:white,setsar=1")


def key():
    return next(l.split("=", 1)[1].strip().strip('"').strip("'")
                for l in ENV.read_text(encoding="utf-8", errors="ignore").splitlines()
                if l.strip().startswith("PEXELS_API_KEY"))


def run(args):
    p = subprocess.run(args, capture_output=True, text=True)
    if p.returncode:
        print(p.stderr[-2500:])
        raise SystemExit("ffmpeg failed")


def font(name, size, weight):
    f = ImageFont.truetype(str(FONTS / name), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:                                    # noqa: BLE001
        pass
    return f


def tw(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


# ------------------------------------------------------------------ 1. FETCH
def fetch(spec, proj):
    clips = proj / "clips"
    clips.mkdir(parents=True, exist_ok=True)
    slots = [("hook", spec["hook"]["q"]), ("intro", spec["intro"]["q"])]
    slots += [(f"i{i}", q) for i, (_, _, q) in enumerate(spec["items"])]
    slots += [("pivot", spec["pivot_q"]), ("payoff", spec["payoff_q"])]

    hdrs, src = {"Authorization": key()}, []
    for slot, q in slots:
        dest = clips / f"{slot}.mp4"
        if dest.exists() and dest.stat().st_size > 50_000:
            continue
        r = requests.get("https://api.pexels.com/videos/search", headers=hdrs,
                         params={"query": q, "orientation": "portrait",
                                 "size": "medium", "per_page": 8}, timeout=60)
        vids = r.json().get("videos", []) if r.status_code == 200 else []
        if not vids:
            print(f"  !! no results: {slot} '{q}'")
            continue
        vids.sort(key=lambda v: (v.get("duration", 0) < 4, -v.get("height", 0)))
        v = vids[0]
        files = [f for f in v["video_files"] if f.get("height")]
        files.sort(key=lambda f: abs(f["height"] - 1920))
        f0 = files[0]
        with requests.get(f0["link"], stream=True, timeout=300) as dl:
            dl.raise_for_status()
            with open(dest, "wb") as fh:
                for c in dl.iter_content(1 << 16):
                    fh.write(c)
        src.append({"slot": slot, "query": q, "id": v["id"], "page": v["url"],
                    "author": v["user"]["name"], "res": f'{f0["width"]}x{f0["height"]}'})
        print(f"  {slot:<8} {f0['width']}x{f0['height']}  {v['url'].rstrip('/').split('/')[-1][:52]}")
        time.sleep(0.25)

    if src:
        md = ["# Asset sources", "",
              "Pexels License — free for commercial use, no attribution required.",
              "Logged anyway as claim defence.", ""]
        md += [f"- **{s['slot']}** — [Pexels #{s['id']}]({s['page']}) by {s['author']} "
               f"— {s['res']} — `{s['query']}`" for s in src]
        md += ["", "Captions, myth card, summary card and end card are rendered in "
               "code by `make.py` — original work, no third-party licence.", ""]
        (proj / "SOURCES.md").write_text("\n".join(md), encoding="utf-8")


# -------------------------------------------------------------------- 2. GFX
def red_bar(lines, out):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font("Fredoka.ttf", 66, "Bold")
    y = 183
    for ln in lines:
        bw = tw(d, ln, f) + 52
        x0 = (W - bw) // 2
        asc, desc = f.getmetrics()
        bh = asc + desc + 24
        d.rounded_rectangle([x0, y, x0 + bw, y + bh], radius=14, fill=RED)
        d.text((x0 + 26, y + 12), ln, font=f, fill=WHITE)
        y += bh + 6
    img.save(out)


def outlined(lines, out):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    size = 116 if max(len(x) for x in lines) <= 15 else 96
    f = font("Fredoka.ttf", size, "Bold")
    asc, desc = f.getmetrics()
    lh = asc + desc + 8
    y = H - 261 - lh * len(lines) + desc
    for ln in lines:
        d.text(((W - tw(d, ln, f)) // 2, y), ln, font=f, fill=WHITE,
               stroke_width=13, stroke_fill=(0, 0, 0, 255))
        y += lh
    img.save(out)


def panel(title, items, out, struck=False, checked=0):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ft = font("Fredoka.ttf", 44, "Bold")
    fi = font("Nunito.ttf", 42, "SemiBold")
    cw = 780
    ch = 150 + 88 * len(items)
    x0, y0 = (W - cw) // 2, 560
    d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=34,
                        fill=(255, 255, 255, 242) if struck else (18, 21, 27, 244))
    d.text((x0 + 44, y0 + 36), title, font=ft,
           fill=(40, 44, 52, 255) if struck else MINT)
    y = y0 + 122
    for i, it in enumerate(items):
        if struck:
            d.ellipse([x0 + 50, y + 12, x0 + 76, y + 38], outline=(150, 155, 165, 255), width=4)
            d.text((x0 + 98, y + 2), it, font=fi, fill=(60, 65, 75, 255))
        else:
            on = i < checked
            col = MINT if on else (86, 94, 108, 255)
            d.ellipse([x0 + 50, y + 12, x0 + 76, y + 38],
                      outline=col, width=4, fill=col if on else None)
            if on:
                d.line([x0 + 57, y + 25, x0 + 62, y + 31, x0 + 70, y + 19],
                       fill=(18, 21, 27, 255), width=5)
            d.text((x0 + 98, y + 2), it, font=fi,
                   fill=WHITE if on else (120, 128, 142, 255))
        y += 88
    if struck:
        for off in (-14, 0, 14):
            d.line([x0 + 46 + off, y0 + 40, x0 + cw - 46 + off, y0 + ch - 40], fill=RED, width=20)
            d.line([x0 + cw - 46 + off, y0 + 40, x0 + 46 + off, y0 + ch - 40], fill=RED, width=20)
    img.save(out)


def endcard(big, sub, out):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=(10, 12, 16, 234))
    f1, f2 = font("Fredoka.ttf", 104, "Bold"), font("Nunito.ttf", 40, "SemiBold")
    for i, ln in enumerate(big):
        d.text(((W - tw(d, ln, f1)) // 2, 770 + i * 128), ln, font=f1, fill=WHITE)
    d.text(((W - tw(d, sub, f2)) // 2, 1054), sub, font=f2, fill=(170, 178, 192, 255))
    img.save(out)


def gfx(spec, proj):
    g = proj / "gfx"
    g.mkdir(parents=True, exist_ok=True)
    red_bar(spec["hook"]["cap"], g / "cap_hook.png")
    outlined(spec["intro"]["cap"], g / "cap_intro.png")
    for i, (_, cap, _) in enumerate(spec["items"]):
        outlined(cap, g / f"cap_i{i}.png")
    for j, (_, cap) in enumerate(spec["pivot"]):
        red_bar(cap, g / f"cap_p{j}.png")
    for j, (_, cap) in enumerate(spec["payoff"]):
        outlined(cap, g / f"cap_o{j}.png")
    panel(*spec["struck"], g / "struck.png", struck=True)
    title, items = spec["summary"]
    for k in range(len(items) + 1):
        panel(title, items, g / f"summary_{k}.png", checked=k)
    endcard(*spec["endcard"], g / "endcard.png")


# --------------------------------------------------------------------- 3. VO
def synth(say, aud):
    for a in range(5):
        try:
            return voice_edge.synthesize([{"say": say}], aud, voice_id=VOICE, rate=RATE)
        except Exception:                                # noqa: BLE001
            time.sleep(2 * (a + 1))
    raise RuntimeError(f"TTS failed: {say!r}")


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                 "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True, check=True).stdout.strip())


def vo(spec, proj):
    aud = proj / "audio"
    aud.mkdir(parents=True, exist_ok=True)
    beats = [("hook", spec["hook"]["say"], 3.3, .30),
             ("intro", spec["intro"]["say"], 1.9, .25)]
    beats += [(f"i{i}", s, 1.85, .40) for i, (s, _, _) in enumerate(spec["items"])]
    beats += [(f"p{j}", s, 2.8, .30) for j, (s, _) in enumerate(spec["pivot"])]
    beats += [(f"o{j}", s, 2.8, .30) for j, (s, _) in enumerate(spec["payoff"])]
    beats[-1] = (beats[-1][0], beats[-1][1], beats[-1][2], 1.10)   # tail for end card

    tl, t, lines = [], 0.0, []
    for bid, say, floor, pad in beats:
        d = synth(say, aud)
        raw = pathlib.Path(d["audio"])
        seg = aud / f"seg_{bid}.mp3"
        sp = dur(raw)
        slot = max(floor, sp + pad)
        run(["ffmpeg", "-y", "-v", "error", "-i", str(raw),
             "-af", f"apad=pad_dur={slot - sp:.3f}", "-t", f"{slot:.3f}",
             "-ar", "48000", "-ac", "2", str(seg)])
        tl.append({"id": bid, "start": round(t, 3), "end": round(t + slot, 3),
                   "dur": round(slot, 3)})
        lines.append(f"file '{seg.as_posix()}'")
        t += slot

    (aud / "concat.txt").write_text("\n".join(lines), encoding="utf-8")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", str(aud / "concat.txt"), "-c:a", "aac", "-b:a", "192k",
         str(aud / "vo.m4a")])
    (proj / "timeline.json").write_text(
        json.dumps({"total": round(t, 3), "beats": tl}, indent=2), encoding="utf-8")
    return {"total": t, "beats": {b["id"]: b for b in tl}}


# ---------------------------------------------------------------- 4. ASSEMBLE
def assemble(spec, proj, tl):
    C, G, O = proj / "clips", proj / "gfx", proj / "out"
    O.mkdir(parents=True, exist_ok=True)
    B, n = tl["beats"], len(spec["items"])

    def enc(o):
        return ["-c:v", "libx264", "-preset", "medium", "-crf", "18",
                "-pix_fmt", "yuv420p", "-r", str(FPS), "-an", str(o)]

    # act 1 — hook, slow punch-in
    hk = B["hook"]
    run(["ffmpeg", "-y", "-v", "error", "-ss", "1.5", "-t", f"{hk['dur']:.3f}",
         "-i", str(C / "hook.mp4"), "-i", str(G / "cap_hook.png"),
         "-filter_complex",
         f"[0:v]{COVER},fps={FPS},zoompan=z='min(1+0.0022*on,1.09)':d=1:"
         f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}[v];"
         f"[v][1:v]overlay=0:0[o]", "-map", "[o]"] + enc(O / "a1.mp4"))

    # act 2 — cascade; item 0 full frame, rest are cards
    t0 = B["intro"]["start"]
    seclen = B[f"i{n - 1}"]["end"] - t0
    k = n - 1
    dx = min(78, 464 / max(1, k - 1))
    dy = min(92, 554 / max(1, k - 1))
    pos = [(int(40 + i * dx), int(126 + i * dy)) for i in range(k)]

    a = ["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-t", f"{seclen:.3f}",
         "-i", str(C / "intro.mp4")]
    for i in range(n):
        a += ["-stream_loop", "-1", "-t", f"{seclen:.3f}", "-i", str(C / f"i{i}.mp4")]
    caps = ["intro"] + [f"i{i}" for i in range(n)]
    for c in caps:
        a += ["-i", str(G / f"cap_{c}.png")]

    fc = [f"[0:v]{COVER},fps={FPS}[base]"]
    for i in range(n):
        fc.append(f"[{i + 1}:v]{COVER if i == 0 else CARD},fps={FPS}[c{i}]")
    prev = "base"
    for i in range(n):
        xy = "0:0" if i == 0 else f"{pos[i - 1][0]}:{pos[i - 1][1]}"
        fc.append(f"[{prev}][c{i}]overlay={xy}:"
                  f"enable='gte(t,{B[f'i{i}']['start'] - t0:.3f})'[s{i}]")
        prev = f"s{i}"
    for j, c in enumerate(caps):
        fc.append(f"[{prev}][{1 + n + j}:v]overlay=0:0:enable='between(t,"
                  f"{B[c]['start'] - t0:.3f},{B[c]['end'] - t0:.3f})'[t{j}]")
        prev = f"t{j}"
    run(a + ["-filter_complex", ";".join(fc), "-map", f"[{prev}]"] + enc(O / "a2.mp4"))

    # act 3 — pivot, myth struck through on the second beat
    p0, p1 = B["p0"], B["p1"]
    plen = p1["end"] - p0["start"]
    run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-t", f"{plen:.3f}",
         "-i", str(C / "pivot.mp4"),
         "-i", str(G / "cap_p0.png"), "-i", str(G / "struck.png"),
         "-i", str(G / "cap_p1.png"),
         "-filter_complex",
         f"[0:v]{COVER},fps={FPS}[v];"
         f"[v][1:v]overlay=0:0:enable='lt(t,{p0['dur']:.3f})'[a];"
         f"[a][2:v]overlay=0:0:enable='gte(t,{p0['dur']:.3f})'[b];"
         f"[b][3:v]overlay=0:0:enable='gte(t,{p0['dur']:.3f})'[o]",
         "-map", "[o]"] + enc(O / "a3.mp4"))

    # act 4 — payoff: summary card checks off, then end card
    d0 = B["o0"]["start"]
    dlen = B[f"o{len(spec['payoff']) - 1}"]["end"] - d0
    fade = dlen - 1.5
    nsum = len(spec["summary"][1])
    a = ["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-t", f"{dlen:.3f}",
         "-i", str(C / "payoff.mp4")]
    for k2 in range(nsum + 1):
        a += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dlen:.3f}",
              "-i", str(G / f"summary_{k2}.png")]
    for j in range(len(spec["payoff"])):
        a += ["-i", str(G / f"cap_o{j}.png")]
    # -loop 1 required: a bare PNG is one frame at t=0 and the fade would
    # evaluate alpha there (transparent) and freeze it.
    a += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dlen:.3f}",
          "-i", str(G / "endcard.png")]

    fc = [f"[0:v]{COVER},fps={FPS},boxblur=18:1,eq=brightness=-0.18[bg]"]
    prev = "bg"
    step = fade / (nsum + 1)
    for k2 in range(nsum + 1):
        # last state ends at `fade` so the summary clears for the end card
        lo, hi = k2 * step, min((k2 + 1) * step, fade)
        fc.append(f"[{prev}][{1 + k2}:v]"
                  f"overlay=0:0:enable='between(t,{lo:.3f},{hi:.3f})'[u{k2}]")
        prev = f"u{k2}"
    cbase = 1 + nsum + 1
    for j in range(len(spec["payoff"])):
        b = B[f"o{j}"]
        fc.append(f"[{prev}][{cbase + j}:v]overlay=0:0:enable='between(t,"
                  f"{b['start'] - d0:.3f},{min(b['end'] - d0, fade):.3f})'[e{j}]")
        prev = f"e{j}"
    fc.append(f"[{cbase + len(spec['payoff'])}:v]format=rgba,"
              f"fade=t=in:st={fade:.3f}:d=0.7:alpha=1[ec]")
    fc.append(f"[{prev}][ec]overlay=0:0:enable='gte(t,{fade:.3f})'[o]")
    run(a + ["-filter_complex", ";".join(fc), "-map", "[o]"] + enc(O / "a4.mp4"))

    (O / "acts.txt").write_text("\n".join(
        f"file '{(O / f'a{i}.mp4').as_posix()}'" for i in range(1, 5)), encoding="utf-8")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", str(O / "acts.txt"), "-c", "copy", str(O / "silent.mp4")])

    final = O / f"{spec['id']}.mp4"
    music = next((p for p in (proj / "audio").glob("music.*")), None)
    venc = ["-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-r", str(FPS), "-movflags", "+faststart"]
    if music:
        run(["ffmpeg", "-y", "-v", "error", "-i", str(O / "silent.mp4"),
             "-i", str(proj / "audio" / "vo.m4a"), "-stream_loop", "-1", "-i", str(music),
             "-filter_complex",
             f"[2:a]volume=-22dB,afade=t=out:st={tl['total'] - 1.5:.2f}:d=1.5[m];"
             "[1:a][m]amix=inputs=2:duration=first:dropout_transition=0[a]",
             "-map", "0:v:0", "-map", "[a]"] + venc +
            ["-c:a", "aac", "-b:a", "192k", "-shortest", str(final)])
    else:
        run(["ffmpeg", "-y", "-v", "error", "-i", str(O / "silent.mp4"),
             "-i", str(proj / "audio" / "vo.m4a"), "-map", "0:v:0", "-map", "1:a:0"] +
            venc + ["-c:a", "aac", "-b:a", "192k", "-shortest", str(final)])
    return final


def build(sid):
    spec = ALL[sid]
    proj = ROOT / sid
    proj.mkdir(exist_ok=True)
    print(f"\n=== {sid} ===")
    fetch(spec, proj)
    gfx(spec, proj)
    tl = vo(spec, proj)
    out = assemble(spec, proj, tl)
    print(f"  -> {out.name}  {tl['total']:.2f}s")
    return out


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    for sid in (list(ALL) if which == "all" else [which]):
        build(sid)
