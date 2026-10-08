"""Compare one state's measured keys between two runs.
    python cmp.py <tc_json> <cl_json> <state_tc> <state_cl> <section> [keys csv] [props csv]"""
import json, sys, os
sys.stdout.reconfigure(encoding="utf-8")
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "popup")
a = json.load(open(os.path.join(D, sys.argv[1]), encoding="utf-8"))
b = json.load(open(os.path.join(D, sys.argv[2]), encoding="utf-8"))
sa, sb, sec = sys.argv[3], sys.argv[4], sys.argv[5]
A = a["states"][sa][sec] if sec != "-" else a["states"][sa]
B = b["states"][sb][sec] if sec != "-" else b["states"][sb]
keys = sys.argv[6].split(",") if len(sys.argv) > 6 and sys.argv[6] else sorted(set(A) | set(B))
props = sys.argv[7].split(",") if len(sys.argv) > 7 else ["rect", "text", "display", "fontSize", "fontWeight", "lineHeight", "letterSpacing", "textTransform", "color",
                                                           "backgroundColor", "borderTopWidth", "borderTopStyle", "borderTopColor", "borderRadius", "paddingTop", "paddingRight",
                                                           "paddingBottom", "paddingLeft", "marginTop", "marginBottom", "gap", "gridTemplateColumns", "alignItems",
                                                           "justifyContent", "textDecorationLine", "opacity", "transform", "boxShadow", "outlineStyle", "outlineWidth",
                                                           "outlineColor", "aspectRatio", "objectFit", "objectPosition", "zIndex", "transition", "backdropFilter",
                                                           "maxHeight", "maxWidth", "overflowY", "width", "height", "minHeight", "verticalAlign", "cursor", "whiteSpace"]
for k in keys:
    va, vb = A.get(k), B.get(k)
    first = lambda v: (v[0] if isinstance(v, list) and v else v)
    va, vb = first(va), first(vb)
    print("== %s" % k)
    if not isinstance(va, dict) or not isinstance(vb, dict):
        print("   TC:", str(va)[:200]); print("   CL:", str(vb)[:200]); continue
    for p in props:
        x, y = va.get(p), vb.get(p)
        if p == "rect":
            x = "%s x %s @ (%s,%s)" % (x["w"], x["h"], x["x"], x["y"]) if x else x
            y = "%s x %s @ (%s,%s)" % (y["w"], y["h"], y["x"], y["y"]) if y else y
        mark = "  " if x == y else "!="
        if x == y and p not in ("rect", "text"):
            continue
        print("   %s %-20s TC=%-45s CL=%s" % (mark, p, str(x)[:45], str(y)[:80]))
