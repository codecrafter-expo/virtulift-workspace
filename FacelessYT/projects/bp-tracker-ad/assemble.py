"""Assemble the four acts, concat, then mux the VO.

Act structure mirrors the reference teardown:
  1 hook           pattern-interrupt + red bar
  2 list           8 risk cards on a persisting cascade collage (~2.1s each)
  3 pivot          the 'enemy' beat, struck through
  4 demo           one long static product shot, no cuts
"""
import json
import pathlib
import subprocess

PROJ = pathlib.Path(__file__).parent
CLIPS, GFX, OUT = PROJ / "clips", PROJ / "gfx", PROJ / "out"
OUT.mkdir(exist_ok=True)

TL = json.loads((PROJ / "timeline.json").read_text(encoding="utf-8"))
B = {b["id"]: b for b in TL["beats"]}
W, H, FPS = 1080, 1920, 30

COVER = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
# cards get a white border so they read as distinct in the pile-up
CARD_W, CARD_H, BORDER = 520, 924, 8
CARD = (f"scale={CARD_W}:{CARD_H}:force_original_aspect_ratio=increase,"
        f"crop={CARD_W}:{CARD_H},"
        f"pad={CARD_W + 2 * BORDER}:{CARD_H + 2 * BORDER}:{BORDER}:{BORDER}:white,"
        f"setsar=1")


def run(args):
    p = subprocess.run(args, capture_output=True, text=True)
    if p.returncode:
        print(p.stderr[-3000:])
        raise SystemExit(f"ffmpeg failed: {p.returncode}")


def enc(extra):
    return ["-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-r", str(FPS), "-an"] + extra


# ------------------------------------------------------------------ 1. HOOK
hook = B["hook"]
run(["ffmpeg", "-y", "-v", "error",
     "-ss", "2.5", "-t", f"{hook['dur']:.3f}", "-i", str(CLIPS / "hook.mp4"),
     "-i", str(GFX / "cap_hook.png"),
     "-filter_complex",
     # slow punch-in adds urgency to an otherwise calm shot
     f"[0:v]{COVER},fps={FPS},"
     f"zoompan=z='min(1+0.0022*on,1.09)':d=1:x='iw/2-(iw/zoom/2)':"
     f"y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}[v];"
     f"[v][1:v]overlay=0:0[o]",
     "-map", "[o]"] + enc([str(OUT / "act1.mp4")]))
print(f"act1 hook      {hook['dur']:.2f}s")

# ------------------------------------------------------------------ 2. LIST
RISKS = ["r1_age", "r2_family", "r3_salt", "r4_weight",
         "r5_sitting", "r6_alcohol", "r7_smoking", "r8_stress"]
t0 = B["intro"]["start"]
seclen = B["r8_stress"]["end"] - t0
POS = [(40 + i * 78, 126 + i * 92) for i in range(7)]

# real footage under the intro beat instead of dead grey
args = ["ffmpeg", "-y", "-v", "error",
        "-stream_loop", "-1", "-t", f"{seclen:.3f}", "-i", str(CLIPS / "intro.mp4")]
for r in RISKS:                                    # looped so cards keep moving
    args += ["-stream_loop", "-1", "-t", f"{seclen:.3f}", "-i", str(CLIPS / f"{r}.mp4")]
caps = ["intro"] + RISKS
for c in caps:
    args += ["-i", str(GFX / f"cap_{c}.png")]

fc = [f"[0:v]{COVER},fps={FPS}[base]"]
for i, r in enumerate(RISKS):
    style = COVER if i == 0 else CARD
    fc.append(f"[{i + 1}:v]{style},fps={FPS}[c{i}]")

prev = "base"
for i, r in enumerate(RISKS):
    rel = B[r]["start"] - t0
    xy = "0:0" if i == 0 else f"{POS[i - 1][0]}:{POS[i - 1][1]}"
    fc.append(f"[{prev}][c{i}]overlay={xy}:enable='gte(t,{rel:.3f})'[s{i}]")
    prev = f"s{i}"

cap_base = 1 + len(RISKS)
for j, c in enumerate(caps):
    rel0, rel1 = B[c]["start"] - t0, B[c]["end"] - t0
    tag = f"t{j}"
    fc.append(f"[{prev}][{cap_base + j}:v]"
              f"overlay=0:0:enable='between(t,{rel0:.3f},{rel1:.3f})'[{tag}]")
    prev = tag

args += ["-filter_complex", ";".join(fc), "-map", f"[{prev}]"]
run(args + enc([str(OUT / "act2.mp4")]))
print(f"act2 list      {seclen:.2f}s  ({len(RISKS)} cards)")

# ----------------------------------------------------------------- 3. PIVOT
p1, p2 = B["pivot1"], B["pivot2"]
plen = p2["end"] - p1["start"]
run(["ffmpeg", "-y", "-v", "error",
     "-stream_loop", "-1", "-t", f"{plen:.3f}", "-i", str(CLIPS / "r5_sitting.mp4"),
     "-i", str(GFX / "cap_pivot1.png"),
     "-i", str(GFX / "symptoms_x.png"),
     "-i", str(GFX / "cap_pivot2.png"),
     "-filter_complex",
     f"[0:v]{COVER},fps={FPS}[v];"
     f"[v][1:v]overlay=0:0:enable='lt(t,{p1['dur']:.3f})'[a];"
     f"[a][2:v]overlay=0:0:enable='gte(t,{p1['dur']:.3f})'[b];"
     f"[b][3:v]overlay=0:0:enable='gte(t,{p1['dur']:.3f})'[o]",
     "-map", "[o]"] + enc([str(OUT / "act3.mp4")]))
print(f"act3 pivot     {plen:.2f}s")

# ------------------------------------------------------------------ 4. DEMO
d0 = B["demo1"]["start"]
dlen = B["demo3"]["end"] - d0
fade_in = dlen - 1.4
args = ["ffmpeg", "-y", "-v", "error",
        "-stream_loop", "-1", "-t", f"{dlen:.3f}", "-i", str(CLIPS / "pivot.mp4"),
        "-framerate", "12", "-i", str(GFX / "demo" / "frame_%04d.png"),
        "-i", str(GFX / "cap_demo1.png"),
        "-i", str(GFX / "cap_demo2.png"),
        "-i", str(GFX / "cap_demo3.png"),
        # -loop 1 is required: a bare PNG is a single frame at t=0, so the
        # fade below would evaluate alpha at t=0 (transparent) and freeze it.
        "-loop", "1", "-framerate", str(FPS), "-t", f"{dlen:.3f}",
        "-i", str(GFX / "endcard.png")]
fc = [f"[0:v]{COVER},fps={FPS},boxblur=18:1,eq=brightness=-0.16[bg]",
      f"[1:v]fps={FPS}[ui]",
      "[bg][ui]overlay=0:0[d0]"]
prev = "d0"
for j, c in enumerate(["demo1", "demo2", "demo3"]):
    rel0, rel1 = B[c]["start"] - d0, B[c]["end"] - d0
    rel1 = min(rel1, fade_in)          # clear the caption before the end card
    fc.append(f"[{prev}][{j + 2}:v]"
              f"overlay=0:0:enable='between(t,{rel0:.3f},{rel1:.3f})'[e{j}]")
    prev = f"e{j}"
fc.append(f"[5:v]format=rgba,fade=t=in:st={fade_in:.3f}:d=0.7:alpha=1[ec]")
fc.append(f"[{prev}][ec]overlay=0:0:enable='gte(t,{fade_in:.3f})'[o]")
args += ["-filter_complex", ";".join(fc), "-map", "[o]"]
run(args + enc([str(OUT / "act4.mp4")]))
print(f"act4 demo      {dlen:.2f}s")

# ----------------------------------------------------------------- CONCAT+MUX
lst = OUT / "acts.txt"
lst.write_text("\n".join(f"file '{(OUT / f'act{i}.mp4').as_posix()}'"
                         for i in range(1, 5)), encoding="utf-8")
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
     "-c", "copy", str(OUT / "silent.mp4")])

# Drop any track at audio/music.* and it is mixed in automatically at -22dB.
music = next((p for p in (PROJ / "audio").glob("music.*")
              if p.suffix.lower() in {".mp3", ".m4a", ".wav", ".aac"}), None)

# Final pass re-encodes rather than stream-copies: the concat demuxer leaves
# timestamp discontinuities at act boundaries that some players/uploaders trip
# on. Also writes faststart for web streaming.
VENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-r", str(FPS), "-movflags", "+faststart"]
fade_out = TL["total"] - 1.4

if music:
    run(["ffmpeg", "-y", "-v", "error",
         "-i", str(OUT / "silent.mp4"), "-i", str(PROJ / "audio" / "vo.m4a"),
         "-stream_loop", "-1", "-i", str(music),
         "-filter_complex",
         f"[2:a]volume=-22dB,afade=t=out:st={fade_out:.2f}:d=1.4[m];"
         "[1:a][m]amix=inputs=2:duration=first:dropout_transition=0[a]",
         "-map", "0:v:0", "-map", "[a]"] + VENC +
        ["-c:a", "aac", "-b:a", "192k", "-shortest",
         str(OUT / "bp_tracker_ad.mp4")])
    print(f"music bed: {music.name}")
else:
    run(["ffmpeg", "-y", "-v", "error",
         "-i", str(OUT / "silent.mp4"), "-i", str(PROJ / "audio" / "vo.m4a"),
         "-map", "0:v:0", "-map", "1:a:0"] + VENC +
        ["-c:a", "aac", "-b:a", "192k", "-shortest",
         str(OUT / "bp_tracker_ad.mp4")])
    print("music bed: none (drop a track at audio/music.mp3 and re-run)")

print(f"\n-> {OUT / 'bp_tracker_ad.mp4'}")
