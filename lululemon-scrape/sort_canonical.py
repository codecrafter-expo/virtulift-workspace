"""Reorder each colour's images into merchandising order, using stage-1 shot types.

Canonical order (what a shopper expects):
  1 front-full  2 front-legs  3 front-closeup  4 back-full  5 back-closeup  6 side  7 other
Within a type, original index order is kept. Files are renamed in place to _1.._N.
Writes SORT_MAP.json (old name -> new name) so Shopify alt/order can follow.
"""
import json, shutil, sys
from pathlib import Path
ORDER = {"front-full": 1, "front-legs": 2, "front-closeup": 3, "back-full": 4, "back-closeup": 5, "side": 6, "other": 7}
ROOT = Path(__file__).resolve().parent

def main(classify_path):
    res = json.loads(Path(classify_path).read_text(encoding="utf-8"))
    q = {x["celeste"]: x for x in json.loads((ROOT / "GEN_QUEUE.json").read_text(encoding="utf-8"))}
    sort_map = {}
    for r in res:
        col = r["colour"]; d = Path(q[col]["out"])
        imgs = r["images"]
        # stable sort: canonical type rank, then original index
        def key(im):
            idx = int(im["file"].rsplit("_", 1)[1].split(".")[0])
            return (ORDER.get(im["shot_type"], 9), idx)
        ordered = sorted(imgs, key=key)
        base = ordered[0]["file"].rsplit("_", 1)[0]
        tmp = d / "_sort_tmp"; tmp.mkdir(exist_ok=True)
        moves = []
        for new_i, im in enumerate(ordered, 1):
            src = d / im["file"]; dst_name = f"{base}_{new_i}.png"
            shutil.copy2(src, tmp / dst_name); moves.append((im["file"], dst_name, im["shot_type"]))
        for im in imgs: (d / im["file"]).unlink(missing_ok=True)
        for f in sorted(tmp.glob("*.png")): shutil.move(str(f), d / f.name)
        tmp.rmdir()
        sort_map[col] = moves
        changed = sum(1 for a, b, _ in moves if a != b)
        print(f"  {col:21} " + " ".join(f"{t[:6]}" for _, _, t in moves) + (f"   ({changed} moved)" if changed else "   (already)"))
    (ROOT / "SORT_MAP.json").write_text(json.dumps(sort_map, indent=1), encoding="utf-8")

if __name__ == "__main__":
    main(sys.argv[1])
