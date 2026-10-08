"""Build the 4- and 5-star review workbook, every review linked to the exact product (colour) it was written for.

Usage: python build_review_workbook.py [--collection leggings] [--gender womens] [--min-stars 4] [--spot-check 30]
Outputs: reviews_4_5_star/<collection>_<gender>/  (xlsx + csv + checks.json)
"""
import argparse
import csv
import html
import json
import os
import random
import re
import sys
from collections import Counter, OrderedDict, defaultdict
from urllib.parse import urlparse

import requests

from gsutil import load_json, save_json
from scraper import BASE, BV_LOCALE, BV_PASSKEY, BV_URL, http

CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
STAR = "★"
SEP = " | "


def clean_text(v):
    if v is None:
        return ""
    s = html.unescape(str(v)).replace("\r\n", "\n").replace("\r", "\n")
    s = CONTROL.sub("", s)
    s = "\n".join(line.rstrip() for line in s.split("\n"))
    s = re.sub(r"\n{3,}", "\n\n", s)
    return re.sub(r"[ \t]{2,}", " ", s).strip()


def bv_catalog(product_ids, cache_path):
    if os.path.exists(cache_path):
        cached = load_json(cache_path)
        if set(cached) >= set(product_ids):
            return cached
    out = {}
    ids = sorted(product_ids)
    for i in range(0, len(ids), 50):
        batch = ids[i:i + 50]
        params = [("apiversion", "5.4"), ("passkey", BV_PASSKEY), ("Locale", BV_LOCALE),
                  ("Filter", "Id:" + ",".join(batch)), ("Limit", 100)]
        d = http("GET", BV_URL.replace("reviews.json", "products.json"), params=params,
                 headers={"Referer": BASE + "/", "Origin": BASE}).json()
        if d.get("HasErrors"):
            raise RuntimeError(d.get("Errors"))
        for p in d.get("Results", []):
            out[p["Id"]] = {k: p.get(k) for k in ("Id", "Name", "ProductPageUrl", "ImageUrl", "Active", "Disabled", "FamilyIds", "EANs")}
    save_json(cache_path, out, indent=1)
    return out


def page_status(handles, cache_path):
    """Is www.gymshark.com/products/<handle> a live product page? Cached; ~1 request per second."""
    import time
    from scraper import get_next_page
    cache = load_json(cache_path) if os.path.exists(cache_path) else {}
    for h in sorted(set(handles) - set(cache)):
        try:
            r, nd = get_next_page(f"{BASE}/products/{h}")
            prod = (((nd or {}).get("props") or {}).get("pageProps") or {}).get("productData") or {}
            live = bool(nd) and r.status_code == 200 and (prod.get("product") or {}).get("handle") == h
            cache[h] = {"live": live, "status": r.status_code, "final_url": r.url,
                        "title": (prod.get("product") or {}).get("title"), "in_stock": (prod.get("product") or {}).get("inStock")}
        except Exception as e:
            cache[h] = {"live": False, "status": None, "error": repr(e)[:200]}
        save_json(cache_path, cache, indent=1)
        time.sleep(1)
    return cache


def handle_from_url(url):
    if not url:
        return None
    m = re.search(r"/products/([^/?#]+)", urlparse(url).path)
    return m.group(1) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--collection", default="leggings")
    ap.add_argument("--gender", default="womens")
    ap.add_argument("--min-stars", type=int, default=4)
    ap.add_argument("--spot-check", type=int, default=30)
    a = ap.parse_args()
    tag = f"{a.collection}_{a.gender}"
    out_dir = os.path.join("reviews_4_5_star", tag)
    os.makedirs(out_dir, exist_ok=True)

    P = load_json(os.path.join("output", tag, "products.json"))
    R = load_json(os.path.join("output", tag, "reviews.json"))
    scraped_at = P["meta"]["scraped_at"]
    products = P["products"]

    # ---- dataset product lookups
    ds_by_colour, ds_by_style = {}, defaultdict(list)
    for p in products:
        rec = p["algolia_record"]
        sizes = rec.get("availableSizes") or []
        sku = (sizes[0].get("sku") or "") if sizes else ""
        colour_sku = sku[: sku.rfind("-")] if "-" in sku else rec.get("sku")
        row = {"handle": rec["handle"], "url": f"{BASE}/products/{rec['handle']}", "title": rec.get("title"),
               "colour": rec.get("colour"), "price": rec.get("price"), "style_sku": rec.get("sku"), "colour_sku": colour_sku,
               "in_default_view": p.get("in_default_collection_view"), "position": p.get("position"),
               "en_stats": p.get("bazaarvoice_english_stats") or {}}
        ds_by_colour[(colour_sku or "").lower()] = row
        ds_by_style[rec.get("sku")].append(row)
    style_title = {s: rows[0]["title"] for s, rows in ds_by_style.items()}

    # ---- reviews (deduped), all stars first for completeness checks
    all_reviews, seen = [], set()
    for fam in R["families"]:
        for r in fam["Results"]:
            if r["Id"] in seen:
                continue
            seen.add(r["Id"])
            all_reviews.append((fam["family"], r))
    catalog = bv_catalog({r.get("ProductId") for _, r in all_reviews if r.get("ProductId")},
                         os.path.join("raw", tag, "reviews", "bv_products_catalog.json"))
    cat_lower = {k.lower(): v for k, v in catalog.items()}
    sec_ids, ctx_ids = [], []
    for _, r in all_reviews:
        for k in r.get("SecondaryRatingsOrder") or list((r.get("SecondaryRatings") or {}).keys()):
            sec_ids.append(k) if k not in sec_ids else None
        for k in r.get("ContextDataValuesOrder") or list((r.get("ContextDataValues") or {}).keys()):
            ctx_ids.append(k) if k not in ctx_ids else None
    sec_labels, ctx_labels = {}, {}
    for _, r in all_reviews:
        for k, v in (r.get("SecondaryRatings") or {}).items():
            sec_labels.setdefault(k, v.get("Label") or k)
        for k, v in (r.get("ContextDataValues") or {}).items():
            ctx_labels.setdefault(k, v.get("DimensionLabel") or k)

    selected = [(fam, r) for fam, r in all_reviews if (r.get("Rating") or 0) >= a.min_stars]
    outside = {handle_from_url((cat_lower.get((r.get("ProductId") or "").lower()) or {}).get("ProductPageUrl"))
               for _, r in selected if not ds_by_colour.get((r.get("ProductId") or "").lower())}
    live_pages = page_status({h for h in outside if h}, os.path.join("raw", tag, "reviews", "product_page_status.json"))
    rows, links, link_status = [], [], Counter()
    for fam, r in selected:
        pid = r.get("ProductId") or ""
        ds = ds_by_colour.get(pid.lower())
        bv = cat_lower.get(pid.lower()) or {}
        if ds:
            url, handle, status = ds["url"], ds["handle"], "Reviewed colour is in this dataset"
        elif handle_from_url(bv.get("ProductPageUrl")) and (live_pages.get(handle_from_url(bv["ProductPageUrl"])) or {}).get("live"):
            handle = handle_from_url(bv["ProductPageUrl"])
            url, status = f"{BASE}/products/{handle}", "Reviewed colour has its own live Gymshark page (not in this collection snapshot)"
        elif handle_from_url(bv.get("ProductPageUrl")):
            handle, url, status = handle_from_url(bv["ProductPageUrl"]), None, "Reviewed colour's page no longer available - linked via style"
        else:
            handle, url, status = None, None, "Reviewed colour discontinued (no product page) - linked via style"
        link_status[status] += 1
        shown = ds_by_style.get(fam, [])
        colour_name = (ds or {}).get("colour") or (clean_text(bv.get("Name") or r.get("OriginalProductName")).split(" - ")[-1] if " - " in (bv.get("Name") or r.get("OriginalProductName") or "") else None)
        resp = r.get("ClientResponses") or []
        rating = int(r.get("Rating"))
        rec = r.get("IsRecommended")
        row = OrderedDict([
            ("Review ID", r["Id"]),
            ("Stars", rating),
            ("Star Display", STAR * rating + "☆" * (int(r.get("RatingRange") or 5) - rating)),
            ("Review Title", clean_text(r.get("Title"))),
            ("Review Text", clean_text(r.get("ReviewText"))),
            ("Rating Only (no text)", "Yes" if not clean_text(r.get("ReviewText")) else "No"),
            ("Submitted Date", (r.get("SubmissionTime") or "")[:10]),
            ("Submitted At (UTC offset)", r.get("SubmissionTime")),
            ("Recommends Product", "Yes" if rec is True else ("No" if rec is False else "Not answered")),
            ("Reviewer Nickname", clean_text(r.get("UserNickname"))),
            ("Reviewer Location", clean_text(r.get("UserLocation"))),
        ])
        for k in ctx_ids:
            v = (r.get("ContextDataValues") or {}).get(k) or {}
            row[f"Reviewer {ctx_labels.get(k, k)}"] = clean_text(v.get("ValueLabel") or v.get("Value"))
        for k in sec_ids:
            v = (r.get("SecondaryRatings") or {}).get(k) or {}
            row[f"{sec_labels.get(k, k)} Rating"] = v.get("Value")
            row[f"{sec_labels.get(k, k)} Label"] = clean_text(v.get("ValueLabel")) or (f"{v.get('Value')}/{v.get('ValueRange')}" if v.get("Value") else "")
        photos = [((ph.get("Sizes") or {}).get("large") or (ph.get("Sizes") or {}).get("normal") or {}).get("Url", "") for ph in (r.get("Photos") or [])]
        row.update([
            ("Photo Count", len(photos)), ("Photo URLs", SEP.join(p for p in photos if p)),
            ("Gymshark Replied", "Yes" if resp else "No"),
            ("Gymshark Reply", clean_text("\n".join(x.get("Response", "") for x in resp))),
            ("Gymshark Reply Date", (resp[0].get("Date") or "")[:10] if resp else ""),
            ("Helpful Votes (Yes)", r.get("TotalPositiveFeedbackCount") or 0),
            ("Helpful Votes (No)", r.get("TotalNegativeFeedbackCount") or 0),
            ("Review Language", r.get("ContentLocale")),
            ("Reviewed Colour SKU", pid),
            ("Reviewed Product Name", clean_text(bv.get("Name") or r.get("OriginalProductName"))),
            ("Reviewed Colour", colour_name),
            ("Reviewed Product Handle", handle),
            ("Reviewed Product URL", url),
            ("Link Status", status),
            ("Reviewed Product In Dataset", "Yes" if ds else "No"),
            ("Dataset Product Title", (ds or {}).get("title")),
            ("Dataset Product Price (USD)", (ds or {}).get("price")),
            ("Style SKU", fam),
            ("Style Name", style_title.get(fam)),
            ("Shown On # Dataset Products", len(shown)),
            ("Shown On Product Handles", SEP.join(s["handle"] for s in shown)),
        ])
        rows.append(row)
        if url:
            links.append(OrderedDict([("Review ID", r["Id"]), ("Product Handle", handle), ("Product URL", url),
                                      ("Relationship", "Reviewed this exact colour"), ("In Dataset", "Yes" if ds else "No")]))
        for s in shown:
            if s["handle"] != handle:
                links.append(OrderedDict([("Review ID", r["Id"]), ("Product Handle", s["handle"]), ("Product URL", s["url"]),
                                          ("Relationship", "Same style - review appears on this colour's page"), ("In Dataset", "Yes")]))

    rows.sort(key=lambda x: (x["Style SKU"], x["Reviewed Colour SKU"], x["Submitted At (UTC offset)"] or ""), reverse=False)

    # ---- per-product summary
    by_colour = Counter(r["Reviewed Colour SKU"].lower() for r in rows)
    by_colour5 = Counter(r["Reviewed Colour SKU"].lower() for r in rows if r["Stars"] == 5)
    by_style = Counter(r["Style SKU"] for r in rows)
    all_by_style = Counter(fam for fam, _ in all_reviews)
    prod_rows = []
    for p in sorted(ds_by_colour.values(), key=lambda x: (x["position"] is None, x["position"] or 0)):
        en = p["en_stats"]
        dist = {d.get("RatingValue"): d.get("Count") for d in en.get("RatingDistribution") or []}
        prod_rows.append(OrderedDict([
            ("Product Handle", p["handle"]), ("Product URL", p["url"]), ("Title", p["title"]), ("Colour", p["colour"]),
            ("Price (USD)", p["price"]), ("Collection Position", p["position"]), ("In Default Collection View", "Yes" if p["in_default_view"] else "No (discount sort only)"),
            ("Colour SKU", p["colour_sku"]), ("Style SKU", p["style_sku"]),
            ("4-5★ Reviews Written For This Colour", by_colour.get((p["colour_sku"] or "").lower(), 0)),
            ("5★ Reviews Written For This Colour", by_colour5.get((p["colour_sku"] or "").lower(), 0)),
            ("4-5★ Reviews Shown On This Page (whole style)", by_style.get(p["style_sku"], 0)),
            ("All English Reviews On This Page", all_by_style.get(p["style_sku"], 0)),
            ("% Of Reviews That Are 4-5★", round(100 * by_style.get(p["style_sku"], 0) / all_by_style[p["style_sku"]], 1) if all_by_style.get(p["style_sku"]) else None),
            ("BV English Avg Rating", round(en["AverageOverallRating"], 3) if en.get("AverageOverallRating") else None),
            ("BV 5★ Count", dist.get(5)), ("BV 4★ Count", dist.get(4)),
        ]))

    # ---- checks
    checks = OrderedDict()
    expected = sum(1 for _, r in all_reviews if (r.get("Rating") or 0) >= a.min_stars)
    checks["all_4_5_star_reviews_included"] = (len(rows) == expected, f"rows={len(rows)} expected={expected} (of {len(all_reviews)} English reviews)")
    checks["no_duplicate_review_ids"] = (len({r['Review ID'] for r in rows}) == len(rows), "")
    checks["stars_only_4_or_5"] = (all(r["Stars"] in range(a.min_stars, 6) for r in rows), "")
    checks["every_review_has_colour_sku_and_style"] = (all(r["Reviewed Colour SKU"] and r["Style SKU"] for r in rows), "")
    checks["every_review_linked_to_a_dataset_product_page"] = (all(r["Shown On # Dataset Products"] > 0 for r in rows), "")
    checks["every_reviewed_product_url_is_live_or_flagged"] = (all((r["Reviewed Product URL"] is None) or r["Reviewed Product In Dataset"] == "Yes"
                                                               or (live_pages.get(r["Reviewed Product Handle"]) or {}).get("live") for r in rows), "")
    checks["dates_iso"] = (all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["Submitted Date"] or "") for r in rows), "")
    checks["no_control_characters"] = (not any(CONTROL.search(str(v)) for r in rows for v in r.values() if isinstance(v, str)), "")
    checks["no_html_entities_left"] = (not any(re.search(r"&(amp|lt|gt|quot|#\d+);", r["Review Text"] + r["Review Title"]) for r in rows), "")
    # completeness vs Bazaarvoice's own English star distribution, per style (4+5 stars)
    bad = []
    for style, rows_ in ds_by_style.items():
        en = rows_[0]["en_stats"]
        if not en:
            continue
        dist = {d.get("RatingValue"): d.get("Count") for d in en.get("RatingDistribution") or []}
        bv_45 = sum(dist.get(s, 0) for s in range(a.min_stars, 6))
        if bv_45 != by_style.get(style, 0):
            bad.append((style, bv_45, by_style.get(style, 0)))
    checks["counts_match_bazaarvoice_star_distribution"] = (not bad, f"style, bazaarvoice, workbook: {bad[:10]}")
    # live spot check
    rng = random.Random(11)
    sample = rng.sample(rows, min(a.spot_check, len(rows)))
    spot_bad = []
    for s in sample:
        params = [("apiversion", "5.4"), ("passkey", BV_PASSKEY), ("Locale", BV_LOCALE), ("Filter", f"Id:{s['Review ID']}")]
        live = (http("GET", BV_URL, params=params, headers={"Referer": BASE + "/", "Origin": BASE}).json().get("Results") or [{}])[0]
        if (live.get("Rating"), clean_text(live.get("Title")), clean_text(live.get("ReviewText")), live.get("ProductId")) != \
           (s["Stars"], s["Review Title"], s["Review Text"], s["Reviewed Colour SKU"]):
            spot_bad.append(s["Review ID"])
    checks["live_spot_check_matches_bazaarvoice"] = (not spot_bad, f"checked {len(sample)}, mismatched: {spot_bad}")
    link_summary = dict(link_status)

    # ---- write
    readme = [
        ("What this is", f"Every English 4★ and 5★ review shown on Gymshark's women's leggings product pages (snapshot {scraped_at})."),
        ("One row per review", "Reviews are stored once even though Gymshark shows a review on every colour of the same style."),
        ("Link to the exact product", "'Reviewed Colour SKU' + 'Reviewed Product URL' = the colour the reviewer bought and reviewed."),
        ("Link to every page it appears on", "'Shown On Product Handles' and the Review_Product_Links sheet list every product page in the dataset that displays the review."),
        ("Join keys", "Review ID (reviews), Product Handle (products), Style SKU (review family), Colour SKU (exact colour)."),
        ("Sub-ratings", "Value, Sizing (1 Too tight - 2 True to size - 3 Too loose), Length (1 Too short - 2 Spot on - 3 Too long), Squat-Proof, Comfort etc. Label columns give the words."),
        ("Link status counts", json.dumps(link_summary)),
    ]
    tables = OrderedDict([("Reviews_4_5_Star", rows), ("Review_Product_Links", links), ("Products", prod_rows)])
    for name, t in tables.items():
        cols = list(OrderedDict.fromkeys(k for r in t for k in r))
        with open(os.path.join(out_dir, f"{name}.csv"), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(t)
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    wb = Workbook()
    ws = wb.active
    ws.title = "README"
    ws.append(["Gymshark Women's Leggings - 4★ & 5★ Reviews"])
    ws["A1"].font = Font(bold=True, size=14)
    for k, v in readme:
        ws.append([k, v])
    ws.append([])
    ws.append(["Validation check", "Pass", "Detail"])
    for k, (ok, det) in checks.items():
        ws.append([k, ok, det])
    ws.column_dimensions["A"].width = 44
    ws.column_dimensions["B"].width = 110
    widths = {"Review Text": 80, "Gymshark Reply": 50, "Review Title": 32, "Shown On Product Handles": 60, "Photo URLs": 40,
              "Reviewed Product URL": 60, "Product URL": 60, "Reviewed Product Name": 40, "Link Status": 40}
    for name, t in tables.items():
        sh = wb.create_sheet(name)
        cols = list(OrderedDict.fromkeys(k for r in t for k in r))
        sh.append(cols)
        for c in sh[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F2937")
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for r in t:
            sh.append([r.get(c) for c in cols])
        for row_cells in sh.iter_rows(min_row=2):
            for cell in row_cells:
                if isinstance(cell.value, str):
                    if cell.value[:1] in ("=", "+", "-", "@"):
                        cell.data_type = "s"  # never let review text be read as a formula
                    if len(cell.value) > 32767:
                        cell.value = cell.value[:32760] + " …"
            for cell in row_cells:
                if cols[cell.column - 1] in ("Review Text", "Gymshark Reply"):
                    cell.alignment = Alignment(wrap_text=True, vertical="top")
        for i, c in enumerate(cols, 1):
            sh.column_dimensions[get_column_letter(i)].width = widths.get(c, min(28, max(10, len(c) + 2)))
        sh.freeze_panes = "B2"
        sh.auto_filter.ref = sh.dimensions
        if name == "Reviews_4_5_Star":
            for i, c in enumerate(cols, 1):
                if c in ("Reviewed Product URL",):
                    for row_i in range(2, sh.max_row + 1):
                        cell = sh.cell(row=row_i, column=i)
                        if cell.value:
                            cell.hyperlink = cell.value
                            cell.font = Font(color="1D4ED8", underline="single")
    xlsx = os.path.join(out_dir, "Gymshark_Leggings_4-5_Star_Reviews.xlsx")
    wb.save(xlsx)
    save_json(os.path.join(out_dir, "checks.json"), {k: {"pass": bool(v[0]), "detail": v[1]} for k, v in checks.items()} | {"link_status": link_summary}, indent=1)
    print(f"4-5★ reviews: {len(rows)} (5★ {sum(1 for r in rows if r['Stars'] == 5)}, 4★ {sum(1 for r in rows if r['Stars'] == 4)}) "
          f"from {len(all_reviews)} English reviews | links {len(links)} | products {len(prod_rows)}")
    print("link status:", json.dumps(link_summary))
    for k, (ok, det) in checks.items():
        print(("PASS " if ok else "FAIL ") + k, "" if ok else det)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
