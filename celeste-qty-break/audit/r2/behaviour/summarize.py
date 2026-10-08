"""Aggregate every round-2 behaviour run into one PASS/FAIL matrix (rows 1-13 x site/viewport) + the failing checks."""
import json, os, glob, sys
D = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "r2behaviour")
rows = []
for f in sorted(glob.glob(os.path.join(D, "*.json"))):
    name = os.path.basename(f)
    if name.startswith(("x0", "cart_r2", "anim_us", "anim_sc")):
        continue
    d = json.load(open(f, encoding="utf-8"))
    for run in (d if isinstance(d, list) else [d]):
        for r in run.get("rows", []):
            if r.get("pass") is None:
                continue
            rows.append(dict(r, src=name))
cols = ["us/m", "us/d", "sc/m", "sc/d", "us/m375", "us/dshort"]
mat = {}
for r in rows:
    k = (int(r["row"]) if str(r["row"]).isdigit() else 0, "%s/%s" % (r["site"], r["vp"]))
    p, f = mat.get(k, (0, 0))
    mat[k] = (p + (1 if r["pass"] else 0), f + (0 if r["pass"] else 1))
print("row  " + "  ".join("%-10s" % c for c in cols))
for row in range(0, 14):
    cells = []
    for c in cols:
        p, f = mat.get((row, c), (0, 0))
        cells.append("%-10s" % ("-" if p + f == 0 else ("PASS %d" % p if not f else "FAIL %d/%d" % (f, p + f))))
    print("%-4d " % row + "  ".join(cells))
print("\nFAILING CHECKS")
seen = set()
for r in rows:
    if r["pass"]:
        continue
    key = (r["row"], r["check"].split(":")[0][:70])
    print(" %s %s/%s [%s] %s" % (r["row"], r["site"], r["vp"], r["src"], r["check"][:110]))
if "-v" in sys.argv:
    print(json.dumps([r for r in rows if not r["pass"]], ensure_ascii=False, indent=1)[:6000])
