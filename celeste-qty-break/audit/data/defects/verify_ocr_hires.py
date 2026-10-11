"""Second OCR pass at 1600px over every image that returned ANY text at 900px.

Guards against a false 'clean' on the two products that reported zero pixel hits: a brand mark
rendered small enough to be unreadable at 900px would be missed.
"""
import io, json, os, sys, time, urllib.request
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                "celeste-qty-break", "tools"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import audit_pack_copy_claims as A  # the tool itself, so matching is identical

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
d = json.load(open(os.path.join(OUT, "copy_claims.json"), encoding="utf-8"))
ocr = A.Ocr(True)
print("engine:", ocr.kind)
report = {}
for prod in d["products"]:
    cands = [m for m in (prod["media"] or [])
             if m.get("pixels") == "ocr" and (m.get("ocr_text") or "").strip()]
    print("\n== %-20s %d of %d media returned text at 900px -> re-reading at 1600px"
          % (prod["label"], len(cands), prod["media_total"]))
    hits, t0 = [], time.time()
    for i, m in enumerate(cands):
        url = A.sized(m["url"], 1600)
        try:
            raw = A.download(url, "hi_%s_%s.img" % (prod["id"], m["media_id"]))
            txt, _n = ocr.read(raw)
        except Exception as e:
            print("   err", m["media_id"], str(e)[:80])
            continue
        bh = A.brand_hits(txt, fuzzy=True)
        if bh:
            hits.append({"media_id": m["media_id"], "alt": m["alt"], "url": m["url"],
                         "brands": [h["brand"] for h in bh], "ocr_1600": txt})
            print("   HIT %s  %s" % (m["media_id"], [h["brand"] for h in bh]))
            print("       %r" % txt[:200])
    print("   %d hits at 1600px (%.0fs)" % (len(hits), time.time() - t0))
    report[prod["label"]] = {"candidates": len(cands), "hits_1600": hits,
                             "hits_900": [h["media_id"] for h in prod["pixel_hits"]]}

with open(os.path.join(OUT, "ocr_hires_verify.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, indent=1, ensure_ascii=False)
print("\nWROTE ocr_hires_verify.json")
for k, v in report.items():
    print("%-22s 900px hits=%-2d  1600px hits=%d" % (k, len(v["hits_900"]), len(v["hits_1600"])))
