"""Install a frame straight from the scraped lululemon source, bypassing ChatGPT.

Front views (no lululemon mark anywhere):
  python source_frame.py "<Colour>" <idx>
    -> source JPEG copied as PNG into pre_normalize_backup, untouched.

Back views (omega on the centre-back waistband):
  python source_frame.py "<Colour>" <idx> --omega <x> <y> <w> <h>
    -> omega inpainted on the source, written to pre_composite_backup, and the
       bbox registered in BBOX_RESULT_source.json so process_colour.py stamps
       the real Celeste logo there at the fixed per-shot-type size.

Either way STAGE1_RESULTS.json is updated (shot type from the Align convention,
duplicate flag cleared) so process_colour.py will accept the colour.
A source frame is higher fidelity than any regeneration: no re-render drift,
no pose substitution, no quota. Only valid when the frame needs no change
beyond the logo swap.
"""
import json, sys
from pathlib import Path
from PIL import Image
import composite_logo as C

ROOT = Path(__file__).resolve().parent
CONV = {1: "front-full", 2: "front-legs", 3: "back-full", 4: "front-closeup", 5: "back-closeup"}


def main():
    colour, idx = sys.argv[1], int(sys.argv[2])
    omega = None
    if "--omega" in sys.argv:
        i = sys.argv.index("--omega"); omega = list(map(int, sys.argv[i + 1:i + 5]))
    q = {x["celeste"]: x for x in json.loads((ROOT / "GEN_QUEUE.json").read_text(encoding="utf-8"))}[colour]
    src = Path(q["files"][idx - 1]); set_name = Path(q["out"]).name
    name = src.stem + ".png"; shot = CONV[idx]
    is_back = shot.startswith("back")
    if is_back and not omega:
        raise SystemExit(f"{colour} frame {idx} is a back view - --omega x y w h is required")
    if not is_back and omega:
        raise SystemExit(f"{colour} frame {idx} is a front view - do not pass --omega")

    im = Image.open(src).convert("RGB")
    if is_back:
        x, y, w, h = omega
        im = C.inpaint(im, x, y, w, h, pad=8)
        dst = ROOT / "pre_composite_backup" / set_name / name
        dst.parent.mkdir(parents=True, exist_ok=True); im.save(dst)
        bb_path = ROOT / "BBOX_RESULT_source.json"
        bb = json.loads(bb_path.read_text(encoding="utf-8")) if bb_path.exists() else []
        bb = [r for r in bb if Path(r["path"]).name != name]
        bb.append({"path": str(ROOT / "celeste-branded" / set_name / name), "file": name, "mark": True,
                   "x": x, "y": y, "w": w, "h": h, "confidence": "high", "origin": "source-omega"})
        bb_path.write_text(json.dumps(bb, indent=1), encoding="utf-8")
        # the normalize backup must not hold a stale ChatGPT copy either
        stale = ROOT / "pre_normalize_backup" / set_name / name
        if stale.exists(): stale.unlink()
        print(f"{colour} frame {idx} ({shot}): omega inpainted at {omega}, bbox registered -> {dst.relative_to(ROOT)}")
    else:
        dst = ROOT / "pre_normalize_backup" / set_name / name
        dst.parent.mkdir(parents=True, exist_ok=True); im.save(dst)
        stale = ROOT / "pre_composite_backup" / set_name / name
        if stale.exists(): stale.unlink()
        print(f"{colour} frame {idx} ({shot}): source installed untouched -> {dst.relative_to(ROOT)}")

    res = json.loads((ROOT / "STAGE1_RESULTS.json").read_text(encoding="utf-8"))
    for r in res:
        if r["colour"] == colour:
            for im_ in r["images"]:
                if im_["file"] == name:
                    im_.update({"shot_type": shot, "duplicate_of": "", "matches_own_source": True,
                                "logo_visible": is_back, "logo_location": "centre-back-waistband" if is_back else "none",
                                "notes": "scraped source used directly" + (" (omega inpainted, Celeste stamped)" if is_back else " (no mark present)")})
            r["verdict"] = "HAS_DUPLICATES" if any(i.get("duplicate_of") for i in r["images"]) else "CLEAN"
            print(f"  {colour} verdict: {r['verdict']}")
    (ROOT / "STAGE1_RESULTS.json").write_text(json.dumps(res, indent=1), encoding="utf-8")


main()
