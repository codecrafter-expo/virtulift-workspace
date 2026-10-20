# -*- coding: utf-8 -*-
"""Which review rows belong to the everyday legging, and what do they say most?"""
import csv, collections, os, io, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = "everyday-leggings-high-rise-full-length-side-pocket"
rows = []
for name in ("celeste_reviews_leggings.csv", "celeste_reviews_batch2_leggings_with_images.csv"):
    with io.open(os.path.join(HERE, "reviews", name), encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            r["_src"] = name
            rows.append(r)
print("total rows: %d" % len(rows))
handles = collections.Counter(r.get("product_handle", "") for r in rows)
print("\ndistinct product_handle values (%d):" % len(handles))
for h, n in handles.most_common():
    mark = "  <== everyday" if h == SLUG else ""
    print("  %5d  %s%s" % (n, h[:80], mark))

print("\n=== ratings ===")
rt = collections.Counter(r["rating"] for r in rows)
tot = sum(int(k)*v for k, v in rt.items()); n = sum(rt.values())
for k in sorted(rt, reverse=True):
    print("  %s star  %5d  %5.1f%%" % (k, rt[k], 100.0*rt[k]/n))
print("  mean = %.2f" % (tot/float(n)))

print("\n=== fit_value ===")
for k, v in collections.Counter(r["fit_value"] for r in rows).most_common():
    print("  %-14s %5d  %5.1f%%" % (k, v, 100.0*v/n))

print("\n=== keywords (top 30) ===")
kw = collections.Counter()
for r in rows:
    for k in (r.get("keywords") or "").split(","):
        k = k.strip().lower()
        if k: kw[k] += 1
for k, v in kw.most_common(30):
    print("  %-26s %5d  %5.1f%%" % (k, v, 100.0*v/n))

print("\n=== body-text phrase counts ===")
PHRASES = ["pocket", "phone", "tummy", "squat", "see through", "see-through", "sheer",
           "roll down", "rolls down", "roll", "dig", "compress", "soft", "buttery",
           "shape", "sculpt", "lift", "all day", "true to size", "sized down",
           "compliment", "waistband", "snatched", "travel", "work", "gym", "stay up",
           "stays up", "muffin", "squeeze", "thick", "opaque"]
low = [((r.get("review_body") or "") + " " + (r.get("review_title") or "")).lower() for r in rows]
for p in PHRASES:
    c = sum(1 for t in low if p in t)
    print("  %-14s %5d  %5.1f%%" % (p, c, 100.0*c/n))

print("\n=== highest-helpful 5-star bodies (top 12) ===")
five = [r for r in rows if r["rating"] == "5"]
five.sort(key=lambda r: int(r.get("helpful_count") or 0), reverse=True)
for r in five[:12]:
    print("  [%3s] %-18s %s" % (r.get("helpful_count"), (r.get("review_title") or "")[:18],
                                (r.get("review_body") or "")[:150]))
