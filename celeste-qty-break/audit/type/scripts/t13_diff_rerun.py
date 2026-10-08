"""Diff Celeste inventories before (v1/, scroll-locked page) and after the harness fix."""
import json, os, sys
D = r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit/data/type"
V1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "v1")
KEYS = ["path", "text", "fontSize", "fontWeight", "lineHeight", "letterSpacing", "textTransform", "color", "fontFeatureSettings", "fontVariantNumeric", "textDecorationLine"]
for f in sys.argv[1:]:
    a = json.load(open(os.path.join(V1, f), encoding="utf-8")); b = json.load(open(os.path.join(D, f), encoding="utf-8"))
    nd, nw, tot = 0, 0, 0
    for st in b["states"]:
        if st not in a["states"]:
            print(f, "new state", st); continue
        A = [o for o in a["states"][st] if not o.get("pseudo")]; B = [o for o in b["states"][st] if not o.get("pseudo")]
        sa = sorted(tuple(str(o.get(k)) for k in KEYS) for o in A); sb = sorted(tuple(str(o.get(k)) for k in KEYS) for o in B)
        tot += len(sb)
        if sa != sb:
            nd += 1
            print(f, st, "style/text differs:", len(sa), len(sb), [x for x in sb if x not in sa][:3], [x for x in sa if x not in sb][:3])
        wa = {(o["path"], o["text"]): o.get("tw") for o in A};
        for o in B:
            w0 = wa.get((o["path"], o["text"]))
            if w0 is not None and o.get("tw") is not None and abs(w0 - o["tw"]) > 0.05:
                nw += 1
    print("%s: %d text nodes compared, %d states with style differences, %d width differences" % (f, tot, nd, nw))
