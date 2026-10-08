"""Print a tree dump compactly: python show_tree.py <json> [maxlines] [filter-regex] [props csv]"""
import json, sys, re, os
sys.stdout.reconfigure(encoding="utf-8")
p = sys.argv[1]
if not os.path.isabs(p):
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "popup", p)
t = json.load(open(p, encoding="utf-8"))
mx = int(sys.argv[2]) if len(sys.argv) > 2 else 200
flt = re.compile(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] else None
props = sys.argv[4].split(",") if len(sys.argv) > 4 else ["display", "fontSize", "fontWeight", "lineHeight", "color", "backgroundColor", "borderTopWidth", "borderTopStyle", "borderTopColor", "borderRadius", "paddingTop", "paddingRight", "paddingBottom", "paddingLeft", "marginTop", "marginBottom", "gap", "letterSpacing", "textTransform", "outlineWidth", "outlineColor", "opacity", "transform", "boxShadow"]
DEF = {"display": None, "letterSpacing": "normal", "textTransform": "none", "outlineWidth": "0px", "opacity": "1", "transform": "none", "boxShadow": "none", "paddingTop": "0px", "paddingRight": "0px", "paddingBottom": "0px", "paddingLeft": "0px", "marginTop": "0px", "marginBottom": "0px", "gap": "normal", "borderTopWidth": "0px", "borderTopStyle": "none", "borderRadius": "0px", "backgroundColor": "rgba(0, 0, 0, 0)"}
n = 0
for o in t or []:
    if flt and not flt.search(o["el"]):
        continue
    s = o["s"]
    kv = []
    for k in props:
        v = s.get(k)
        if v is None or DEF.get(k) == v:
            continue
        if k == "borderTopColor" and s.get("borderTopWidth") == "0px":
            continue
        if k == "outlineColor" and s.get("outlineWidth") == "0px":
            continue
        kv.append("%s=%s" % (k, v))
    print("%s%s %s %s %s" % ("  " * min(o["d"], 12), o["el"][:110], o["rect"], ("'" + o["text"] + "'") if o.get("text") else "", " ".join(kv)))
    n += 1
    if n >= mx:
        break
