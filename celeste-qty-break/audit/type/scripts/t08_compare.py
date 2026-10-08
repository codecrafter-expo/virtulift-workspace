"""Element-by-element typography: TC (tc1/tc3/tc6) vs Celeste (us/sc), mobile + desktop. Writes data/type/compare.json."""
import json, os, re, collections
from labels import tc_label, cl_label, face, load, visible, D

PROPS = ["fontSize", "face", "fontWeight", "lineHeight", "letterSpacing", "textTransform", "color", "fontFeatureSettings",
         "fontVariantNumeric", "textDecorationLine", "fontStyle"]


def tier_id(o, kind):
    p, t = o["path"], o["text"]
    if kind == "tc":
        return 6 if "label.best-deal" in p else (1 if "shop-singles-label" in p else 3)
    return 6 if "tier--best" in p else (1 if "colors" in t or "Singles" in t else 3)


def sel_tier(kind, site, state):
    if kind == "tc":
        return {"tc1": 1, "tc3": 3, "tc6": 6}[site]
    return 1 if state.startswith("single") else (6 if state.startswith("t6") else 3)


def variant(lab, o, kind, site, state):
    if lab in ("tier name", "tier sub"):
        t = tier_id(o, kind)
        return "t%d-%s" % (t, "sel" if t == sel_tier(kind, site, state) else "unsel")
    if lab == "popup size chip":
        return "sel" if o["color"] == "rgb(255, 255, 255)" else "unsel"
    if lab in ("main button", "popup CTA"):
        return "disabled" if (o.get("effOpacity") or 1) < 0.9 else "enabled"
    return ""


def sig(o):
    s = {p: o.get(p) for p in PROPS if p != "face"}
    s["face"] = face(o)
    s["letterSpacing"] = "0px" if s["letterSpacing"] in ("normal", "0px") else s["letterSpacing"]
    return s


rows = collections.defaultdict(lambda: {"tc": collections.Counter(), "cl": collections.Counter(), "tc_txt": set(), "cl_txt": set(), "tc_w": [], "cl_w": []})
for kind, sites in (("tc", ("tc1", "tc3", "tc6")), ("cl", ("us", "sc"))):
    for site in sites:
        for vp in ("m", "d"):
            d = load(kind, site, vp)
            for st, items in d["states"].items():
                prev = None
                for o in items:
                    if not visible(o):
                        continue
                    if kind == "cl":
                        o["prev"] = prev; prev = o["text"]
                    lab = tc_label(o) if kind == "tc" else cl_label(o)
                    if not lab:
                        continue
                    if lab == "Top Seller" and o["text"].strip() in ("🔥",):
                        continue
                    k = (lab, vp, variant(lab, o, kind, site, st))
                    rows[k][kind][json.dumps(sig(o), sort_keys=True)] += 1
                    rows[k][kind + "_txt"].add(o["text"][:22])
out = []
for (lab, vp, var), v in sorted(rows.items()):
    tcs = [json.loads(x) for x, _ in v["tc"].most_common()]
    cls = [json.loads(x) for x, _ in v["cl"].most_common()]
    diffs = []
    if tcs and cls:
        t0, c0 = tcs[0], cls[0]
        for p in PROPS:
            if p == "fontWeight":
                continue          # compare the rendered face, not the declared number
            tv = sorted(set(str(x[p]) for x in tcs)); cv = sorted(set(str(x[p]) for x in cls))
            if tv != cv:
                diffs.append({"prop": p, "tc": tv, "cl": cv})
    out.append({"label": lab, "vp": vp, "variant": var, "tc": tcs, "cl": cls, "tc_txt": sorted(v["tc_txt"])[:6], "cl_txt": sorted(v["cl_txt"])[:6], "diffs": diffs,
                "missing": "cl" if tcs and not cls else ("tc" if cls and not tcs else None)})
json.dump(out, open(os.path.join(D, "compare.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for r in out:
    if r["missing"]:
        print("%-20s %s %-12s MISSING on %s  (tc=%s cl=%s)" % (r["label"], r["vp"], r["variant"], r["missing"], r["tc_txt"][:3], r["cl_txt"][:3]))
        continue
    if not r["diffs"]:
        print("%-20s %s %-12s ok" % (r["label"], r["vp"], r["variant"]))
        continue
    print("%-20s %s %-12s %s" % (r["label"], r["vp"], r["variant"], "; ".join("%s TC=%s CL=%s" % (d["prop"], "/".join(d["tc"]), "/".join(d["cl"])) for d in r["diffs"])))
