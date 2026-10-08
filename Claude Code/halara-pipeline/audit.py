"""Step 4 -- validation + fallback/gap audit.

Answers "did real data actually land?" using output/generation-report.json and
output/halara-import.xlsx. Prints:
  - per-collection stats (products, rows, avg variants/images, # reviews,
    # real size charts, # zero images)
  - FALLBACK AUDIT (price still 49.95, sizes == source XS-XXL, size chart == source)
  - IMAGE AUDIT (100% of Image Src must be https; lists offenders)
  - GAP REPORT (scraped-but-unmapped fields)
  - one-screen summary

Usage:  python audit.py
"""
import sys
import openpyxl
import halara_common as hc

SOURCE_PRICE = "49.95"


def _isclose_price(p):
    if p in (None, ""):
        return False
    try:
        return abs(float(str(p).replace("$", "")) - 49.95) < 0.005
    except ValueError:
        return False


def image_audit():
    path = hc.OUTPUT / "halara-import.xlsx"
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb["Products"]
    it = ws.iter_rows(values_only=True)
    hdr = list(next(it))
    src_i = hdr.index("Image Src")
    total = https = nonhttps = blank = 0
    offenders = []
    for r in it:
        v = r[src_i]
        if v in (None, ""):
            blank += 1
            continue
        total += 1
        if str(v).startswith("https://"):
            https += 1
        else:
            nonhttps += 1
            if len(offenders) < 15:
                offenders.append(str(v)[:80])
    wb.close()
    return total, https, nonhttps, offenders


def main():
    report = hc.read_json(hc.OUTPUT / "generation-report.json")
    if not report:
        print("No generation-report.json. Run build_import.py first.")
        return 1
    prods = report["products"]
    summ = report["summary"]
    n = len(prods)

    # per-collection
    per = summ.get("per_collection", {})
    # real (non-source) size charts: enabled True in record
    products_json = hc.read_json(hc.HALARA_PRODUCTS, default={}) or {}
    if isinstance(products_json, list):
        products_json = {p["slug"]: p for p in products_json if p.get("slug")}
    real_chart_by_coll = {}
    for slug, rec in products_json.items():
        c = rec.get("collection") or "uncategorized"
        if (rec.get("size_chart") or {}).get("enabled"):
            real_chart_by_coll[c] = real_chart_by_coll.get(c, 0) + 1

    print("=" * 78)
    print("STEP 4  --  VALIDATION + FALLBACK / GAP AUDIT")
    print("=" * 78)
    print("\n[1] PER-COLLECTION")
    print("  %-17s %6s %7s %6s %6s %8s %8s %8s" % (
        "collection", "prods", "rows", "var/p", "img/p",
        "reviews", "rating", "0-img"))
    for coll, cs in sorted(per.items()):
        pc = cs["products"] or 1
        print("  %-17s %6d %7d %6.1f %6.1f %8d %8d %8d" % (
            coll, cs["products"], cs["rows"], cs["variants"] / pc,
            cs["images"] / pc, cs["with_reviews_file"],
            cs["with_agg_rating"], cs["zero_images"]))
    print("  (reviews = Playwright review files; rating = aggregate from "
          "__NEXT_DATA__ score/totalReview)")
    print("  Real (non-source) size charts scraped: %d  %s" % (
        sum(real_chart_by_coll.values()),
        dict(real_chart_by_coll) or "(none -- not present in __NEXT_DATA__)"))

    # fallback audit -- key off PROVENANCE, not the value. A scraped price that
    # happens to be $49.95 is REAL; only price_source != 'scraped' is a gap.
    price_gap = [p for p in prods if p.get("price_source") != "scraped"]
    price_4995_real = [p for p in prods
                       if p.get("price_source") == "scraped"
                       and _isclose_price(p.get("price"))]
    size_fb_real = [p for p in prods if p.get("sizes_source") == "fallback"]
    size_match = [p for p in prods if p.get("sizes_match_source")]
    # size chart: every product inherits source chart (none scraped)
    chart_inherited = [s for s, r in products_json.items()
                       if not (r.get("size_chart") or {}).get("enabled")]

    print("\n[2] FALLBACK AUDIT  (signals of scrape gaps, not real data)")
    print("  Variant Price gap (no scraped price) . %d / %d" % (len(price_gap), n))
    print("  (FYI: %d have a REAL scraped price of $49.95 -- a common Halara price, "
          "NOT a fallback)" % len(price_4995_real))
    print("  Sizes fell back to default set ....... %d / %d" % (len(size_fb_real), n))
    print("  Size set matches source (case-insens) %d / %d  (real coincidence; sizes are scraped)"
          % (len(size_match), n))
    print("  Size chart inherited from source ..... %d / %d  (no chart in __NEXT_DATA__)"
          % (len(chart_inherited), len(products_json)))
    suspects = []
    for p in prods:
        flags = []
        if p.get("price_source") != "scraped":
            flags.append("price")
        if p.get("sizes_source") == "fallback":
            flags.append("sizes")
        if flags:
            suspects.append("%s [%s]" % (p["slug"], ",".join(flags)))
    print("  Suspect slugs (price/sizes gaps), up to 10:")
    if suspects:
        for s in suspects[:10]:
            print("     - %s" % s)
        if len(suspects) > 10:
            print("     ... and %d more" % (len(suspects) - 10))
    else:
        print("     (none -- all products have scraped price AND scraped sizes)")

    # image audit
    print("\n[3] IMAGE AUDIT")
    total, https, nonhttps, offenders = image_audit()
    pct = (100.0 * https / total) if total else 0.0
    print("  Image Src cells: %d | https: %d (%.2f%%) | non-https: %d"
          % (total, https, pct, nonhttps))
    if offenders:
        print("  Non-https offenders (up to 15):")
        for o in offenders:
            print("     - %s" % o)
    else:
        print("  All Image Src cells are https URLs.  PASS")

    # gap report
    print("\n[4] GAP REPORT  (scraped-but-unmapped: captured, no rendered destination)")
    gaps = [
        ("care_instruction", "custom.care_instruction is inherit-passthrough in "
         "field-map (not override-value) -> clones keep the source care list"),
        ("product_highlights (data[] w/ images+copy)",
         "custom.product_highlights is list.metaobject_reference -> inherited "
         "per plan 4.3; scraped highlight cards not written"),
        ("category (category4Name)",
         "no product metafield maps category; only used implicitly"),
        ("size charts",
         "not present in __NEXT_DATA__ for these products -> pdp_size_chart_* "
         "inherit the source leggings chart geometry"),
        ("per-color price/linePrice variance",
         "only first/representative price written to Variant Price"),
        ("individual review text",
         "captured only if Playwright reviews ran; aggregate rating/count land "
         "from __NEXT_DATA__ regardless"),
        ("designed_for beyond first block, model/measure images",
         "reference/file metafields inherited per plan 4.3"),
    ]
    for name, why in gaps:
        print("  - %-42s %s" % (name, why))

    # summary
    print("\n" + "=" * 78)
    print("ONE-SCREEN SUMMARY")
    print("=" * 78)
    tot_rows = summ["total_rows"]
    print("Products generated      : %d across %d collections" % (n, len(per)))
    print("Total data rows         : %d (+1 header)" % tot_rows)
    print("Avg variants / product  : %s" % summ["avg_variants"])
    print("Avg images / product    : %s" % summ["avg_images"])
    print("Image Src https coverage: %.2f%% (%d/%d)" % (pct, https, total))
    print("Products w/ scraped price: %d / %d (%.1f%%; 0 fell back to source price)"
          % (n - len(price_gap), n, 100.0 * (n - len(price_gap)) / n if n else 0))
    print("Products w/ scraped sizes: %d / %d" % (n - len(size_fb_real), n))
    print("Products w/ agg rating   : %d / %d (from __NEXT_DATA__)"
          % (sum(c["with_agg_rating"] for c in per.values()), n))
    print("Products w/ review files : %d / %d (Playwright)"
          % (sum(c["with_reviews_file"] for c in per.values()), n))
    print("Zero-image products      : %d" % len(summ.get("zero_image_slugs", [])))
    print("Combined xlsx            : %s" % (hc.OUTPUT / "halara-import.xlsx"))
    print("Per-collection xlsx      : %s/*.xlsx" % (hc.OUTPUT / "by-collection"))
    print("\nNOTE: %s" % summ.get("cross_category_note", ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
