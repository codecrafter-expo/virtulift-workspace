"""Compact key-number table across every run (writes data/popup/summary.json and prints)."""
import json, os, sys, glob
sys.stdout.reconfigure(encoding="utf-8")
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "popup")
rows = []
for f in sorted(glob.glob(os.path.join(D, "m_*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    site, vp = d["site"], d["vp"]
    for k, st in d["states"].items():
        if k.startswith("popup") and "popup" in st:
            p = st["popup"]
            g = lambda key: p.get(key) if isinstance(p.get(key), dict) else ((p.get(key) or [None])[0] if isinstance(p.get(key), list) else None)
            panel, gal, gimg, prog, sl, sr, conf, foot = g("panel"), g("gallery"), g("gimg"), g("progress"), g("size_label"), g("size_row"), g("confirm"), g("footer")
            imgs = p.get("gimg") if isinstance(p.get("gimg"), list) else []
            gap = round(imgs[1]["rect"]["x"] - imgs[0]["rect"]["x"] - imgs[0]["rect"]["w"], 1) if len(imgs) > 1 else None
            head_gap = None
            if sl and sr:
                # size header row bottom -> buttons top (TC: header div; CL: opt-head) approximated by label bottom
                head_gap = round(sr["rect"]["y"] - (sl["rect"]["y"] + sl["rect"]["h"]), 1)
            rows.append(dict(site=site, vp=vp, state=k, sheet=(panel or {}).get("rect"), gallery_h=(gal or {}).get("rect", {}).get("h"),
                             slide=((gimg or {}).get("rect", {}).get("w"), (gimg or {}).get("rect", {}).get("h")), slide_gap=gap,
                             progress=(prog or {}).get("display"), label_to_buttons=head_gap, cta_h=(conf or {}).get("rect", {}).get("h"),
                             footer_h=(foot or {}).get("rect", {}).get("h"), body_scroll=st.get("scroll"), texts=st.get("texts")))
        if k.startswith("builder") and "builder" in st:
            b, sl = st["builder"], st["slots"]
            slot = sl.get("filled") or sl.get("empty")
            slot = slot[0] if isinstance(slot, list) and slot else slot
            rows.append(dict(site=site, vp=vp, state=k, builder_w=b["builder"]["rect"]["w"], builder_h=b["builder"]["rect"]["h"], cols=b["grid"]["gridTemplateColumns"],
                             slot=(slot or {}).get("rect"), count=(b.get("count") or {}).get("text")))
json.dump(rows, open(os.path.join(D, "summary.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for r in rows:
    if "sheet" in r:
        if r["state"].endswith(("add_nosize_t3", "add_nosize_t6")):
            print("%-5s %-5s %-22s sheet %s galH %s slide %s gap %s prog %s lbl->btn %s cta %s foot %s scroll %s" % (r["site"], r["vp"], r["state"], r["sheet"], r["gallery_h"], r["slide"], r["slide_gap"], r["progress"], r["label_to_buttons"], r["cta_h"], r["footer_h"], r["body_scroll"]))
    else:
        if "filled" in r["state"] or "empty" in r["state"]:
            print("%-5s %-5s %-22s builder %sx%s cols %s slot %s %s" % (r["site"], r["vp"], r["state"], r["builder_w"], r["builder_h"], r["cols"], r["slot"], r["count"]))
