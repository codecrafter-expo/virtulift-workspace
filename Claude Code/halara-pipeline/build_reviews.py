"""Step 3+4 -- per-product review CSVs from REAL scraped Halara reviews.

For each product that has real reviews in data/reviews/<slug>.json, emit
output/reviews/<new_handle>.csv using ONLY that product's real reviews, filled
into the exact column order of
config/celeste_reviews_import_template_with_formulas.csv per config/reviews-field-map.yaml.

HARD RULE enforced here: every emitted row corresponds 1:1 to a real scraped
review (real text required). No row is synthesized, padded, or duplicated.
Columns with no real source are left blank. new_handle comes from the existing
generation report / index so review files line up with the product clones.

Resumable: skips products whose CSV already exists (unless --force).

Usage:  python build_reviews.py [--force]
"""
import sys
import csv
import re
import pathlib
import statistics

import halara_common as hc

LOG = hc.setup_logger("build_reviews")

TEMPLATE = hc.CONFIG / "celeste_reviews_import_template_with_formulas.csv"
OUT_DIR = hc.OUTPUT / "reviews"
CONSTANT_SOURCE = "halara_migrated"


def template_header():
    with TEMPLATE.open("r", encoding="utf-8-sig", newline="") as fh:
        return next(csv.reader(fh))


def iso_date(v):
    if not v:
        return ""
    s = str(v).strip().replace("/", "-")
    m = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if m:
        return "%s-%02d-%02d" % (m.group(1), int(m.group(2)), int(m.group(3)))
    return s


def base_size(v):
    if v in (None, ""):
        return ""
    return re.sub(r"\s*\(.*?\)\s*", "", str(v)).strip()


def fit_value(name, code):
    s = (name or "").strip().lower()
    if "true" in s:
        return "true_to_size"
    if "small" in s:
        return "runs_small"
    if "large" in s or "big" in s:
        return "runs_large"
    # fallback to numeric code: 1=SMALL, 2=TRUE TO SIZE, 3=LARGE
    return {1: "runs_small", 2: "true_to_size", 3: "runs_large"}.get(code, "")


def slug_to_handle_map():
    """slug -> new_handle from output/halara_index.csv (built by build_import)."""
    idx = hc.OUTPUT / "halara_index.csv"
    m = {}
    if idx.exists():
        with idx.open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                if row.get("slug") and row.get("new_handle"):
                    m[row["slug"]] = row["new_handle"]
    if not m:  # fallback to generation-report.json
        rep = hc.read_json(hc.OUTPUT / "generation-report.json", default={}) or {}
        for p in rep.get("products", []):
            if p.get("slug") and p.get("new_handle"):
                m[p["slug"]] = p["new_handle"]
    return m


def row_for(review, idx_in_product, handle, header):
    imgs = review.get("images") or []
    vals = {
        "review_id": "rvw_%03d" % idx_in_product,
        "product_handle": handle,
        "product_id": "",                       # no real source
        "reviewer_name": review.get("author") or "",
        "rating": _num(review.get("rating")),
        "review_title": "",                      # no real source
        "review_body": (review.get("text") or "").strip(),
        "review_date": iso_date(review.get("date")),
        "sort_date": iso_date(review.get("date")),
        "verified_buyer": "",                    # no real source
        "incentivized": "",                      # no real source
        "badge_text": "",                        # no real source
        "size_purchased": base_size(review.get("size")),
        "usual_size": base_size(review.get("usual_size")),
        "reviewer_height": review.get("height") or "",
        "height_group": "",                      # derived; no deterministic map
        "reviewer_weight": review.get("weight") or "",
        "body_type": "",                         # no real source
        "fit_value": fit_value(review.get("size_fit"), review.get("fit_code")),
        "color_purchased": review.get("color") or "",
        "keywords": "",                          # derived; would be fabrication
        "image_1_url": imgs[0] if len(imgs) > 0 else "",
        "image_2_url": imgs[1] if len(imgs) > 1 else "",
        "image_3_url": imgs[2] if len(imgs) > 2 else "",
        "video_url": "",                         # no real source
        "helpful_count": _num(review.get("helpful")),
        "not_helpful_count": "",                 # no real source
        "source": CONSTANT_SOURCE,
    }
    return [vals.get(col, "") for col in header]


def _num(v):
    if v in (None, ""):
        return ""
    if isinstance(v, float) and v.is_integer():
        return int(v)
    return v


def main(argv):
    force = "--force" in argv
    only_coll = argv[argv.index("--collection") + 1] if "--collection" in argv else None
    out_dir = (pathlib.Path(argv[argv.index("--outdir") + 1]) / "reviews"
               if "--outdir" in argv else OUT_DIR)
    report_dir = out_dir.parent
    header = template_header()
    out_dir.mkdir(parents=True, exist_ok=True)
    handle_map = slug_to_handle_map()

    # restrict to a collection's slugs when scoped
    coll_slugs = None
    if only_coll:
        prods = hc.read_json(hc.HALARA_PRODUCTS, default={}) or {}
        if isinstance(prods, list):
            prods = {p["slug"]: p for p in prods if p.get("slug")}
        coll_slugs = {s for s, r in prods.items() if r.get("collection") == only_coll}
    LOG.info("template cols=%d, slug->handle=%d, scope=%s (%s slugs), out=%s",
             len(header), len(handle_map), only_coll or "all",
             len(coll_slugs) if coll_slugs is not None else "all", out_dir)

    review_files = sorted(hc.REVIEWS.glob("*.json"))
    counts = {}          # new_handle -> migrated review count
    zero = []            # slugs with zero real reviews
    skipped = emitted = total_rows = 0
    missing_handle = []

    for jf in review_files:
        data = hc.read_json(jf, default=None)
        if not data:
            continue
        slug = data.get("slug") or jf.stem
        if coll_slugs is not None and slug not in coll_slugs:
            continue
        reviews = [r for r in (data.get("reviews") or []) if (r.get("text") or "").strip()]
        handle = handle_map.get(slug)
        if not handle:
            missing_handle.append(slug)
            continue
        if not reviews:
            zero.append(slug)
            continue
        out_csv = out_dir / ("%s.csv" % handle)
        if out_csv.exists() and not force:
            skipped += 1
            counts[handle] = sum(1 for _ in open(out_csv, encoding="utf-8")) - 1
            continue
        rows = [row_for(r, i, handle, header) for i, r in enumerate(reviews, 1)]
        with out_csv.open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(header)
            w.writerows(rows)
        counts[handle] = len(rows)
        total_rows += len(rows)
        emitted += 1

    # ---- report (Step 4) ----
    per = sorted(counts.values())
    rep = {
        "products_with_reviews": len(counts),
        "csvs_emitted_this_run": emitted,
        "csvs_skipped_existing": skipped,
        "total_reviews_migrated": sum(counts.values()),
        "min": per[0] if per else 0,
        "median": int(statistics.median(per)) if per else 0,
        "max": per[-1] if per else 0,
        "products_zero_reviews": len(zero),
        "missing_handle": missing_handle,
    }
    report_path = report_dir / "reviews-generation-report.json"
    hc.write_json(report_path,
                  {"summary": rep,
                   "zero_review_slugs": zero,
                   "per_handle_counts": counts})

    top10 = sorted(counts.items(), key=lambda x: -x[1])[:10]
    print("\n===== REVIEW MIGRATION REPORT =====")
    print("Template columns           : %d (exact order preserved)" % len(header))
    print("Products with real reviews : %d" % rep["products_with_reviews"])
    print("CSVs emitted (this run)    : %d  (skipped existing: %d)" % (emitted, skipped))
    print("Total REAL reviews migrated: %d" % rep["total_reviews_migrated"])
    print("Per-product reviews        : min=%d  median=%d  max=%d"
          % (rep["min"], rep["median"], rep["max"]))
    print("Products with ZERO reviews : %d (no CSV emitted -- nothing fabricated)"
          % rep["products_zero_reviews"])
    if missing_handle:
        print("Slugs with no clone handle : %d (skipped)" % len(missing_handle))
    print("\nNO-SYNTHESIS CONFIRMATION: every emitted row maps 1:1 to a real "
          "scraped review with non-empty text. No rows were synthesized, padded, "
          "or duplicated; columns without a real source were left blank.")
    print("\nTop 10 products by real-review count:")
    for h, c in top10:
        print("  %4d  %s" % (c, h))
    print("\nUp to 10 products with ZERO real reviews (spot-check):")
    for s in zero[:10]:
        print("  - %s" % s)
    print("\nOutput CSV dir : %s" % out_dir)
    print("Report         : %s" % report_path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
