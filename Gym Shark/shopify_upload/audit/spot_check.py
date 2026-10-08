"""Read-only spot-check of the Gymshark demo upload on celestelamour.com.

Products: 20 sampled products compared field-by-field against the payload the uploader builds from the scrape
(title, status, vendor, type, category, tags, description, options, every variant, media, every metafield).
Reviews: 60 sampled review entries compared field-by-field, plus store-wide totals (entry count, list links,
duplicates, CSV coverage). Queries only; nothing is written to the store.
"""
import csv, json, os, random, re, sys, html
import datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import upload_gymshark_demo as U  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
SEED = 20260915
N_PRODUCTS, N_REVIEWS = 20, 60

Q_PRODUCT = """query($id: ID!) { product(id: $id) {
  id handle title status vendor productType descriptionHtml tags category { id }
  seo { title description }
  options { name position optionValues { name } }
  variants(first: 50) { nodes { sku price compareAtPrice barcode inventoryPolicy inventoryQuantity position
    selectedOptions { name value } inventoryItem { tracked sku } } }
  media(first: 50) { nodes { alt mediaContentType status } }
  metafields(first: 250) { nodes { namespace key type value } }
  resourcePublicationsV2(first: 20) { nodes { isPublished } } } }"""
Q_ALL_LISTS = """query($cursor: String) { products(first: 25, after: $cursor, query: "tag:gymshark-demo") { nodes { id handle
  reviews: metafield(namespace: "gymshark", key: "reviews") { jsonValue }
  reviewsMore: metafield(namespace: "gymshark", key: "reviews_more") { jsonValue } }
  pageInfo { hasNextPage endCursor } } }"""
Q_MO = """query($id: ID!) { metaobject(id: $id) { id handle type fields { key type value } } }"""
Q_MO_IDS = """query($cursor: String) { metaobjects(type: "gymshark_review", first: 250, after: $cursor) { nodes { id }
  pageInfo { hasNextPage endCursor } } }"""
Q_DEF = """query { metaobjectDefinitionByType(type: "gymshark_review") { metaobjectsCount access { storefront admin } } }"""


def norm_text(s):
    return re.sub(r"\s+", " ", html.unescape(s or "")).strip()


def norm_dt(s):
    if not s:
        return s
    try:
        d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        return (d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    except ValueError:
        return s


def same_value(typ, expected, got):
    if got is None:
        return False
    if typ == "json" or typ.startswith("list."):
        try:
            return json.loads(expected) == json.loads(got)
        except ValueError:
            return expected == got
    if typ == "number_decimal":
        return abs(float(expected) - float(got)) < 1e-6
    if typ == "number_integer":
        return int(expected) == int(got)
    if typ == "date_time":
        return norm_dt(expected) == norm_dt(got)
    if typ in ("multi_line_text_field", "single_line_text_field"):
        return expected.strip() == got.strip() or norm_text(expected) == norm_text(got)
    return expected == got


def check_product(admin, data, state, p, expected_reviews, colour_mo):
    h = p["algolia_record"]["handle"]
    exp = data.product_payload(p, state["location_id"])
    got = admin.call(Q_PRODUCT, {"id": state["products"][h]})["product"]
    issues, notes = [], []

    def cmp(name, e, g):
        if e != g:
            issues.append({"field": name, "expected": e, "store": g})

    cmp("handle", exp["handle"], got["handle"])
    cmp("title", exp["title"], got["title"])
    cmp("status", "DRAFT", got["status"])
    cmp("vendor", exp["vendor"], got["vendor"])
    cmp("productType", exp["productType"], got["productType"])
    cmp("category", exp["category"], (got["category"] or {}).get("id"))
    cmp("tags", sorted(exp["tags"]), sorted(got["tags"]))
    if any(x["isPublished"] for x in got["resourcePublicationsV2"]["nodes"]):
        issues.append({"field": "published", "expected": False, "store": True})
    if exp["descriptionHtml"] != got["descriptionHtml"]:
        if norm_text(re.sub(r"<[^>]+>", " ", exp["descriptionHtml"])) == norm_text(re.sub(r"<[^>]+>", " ", got["descriptionHtml"])):
            notes.append("description: same text, Shopify normalised the HTML markup")
        else:
            issues.append({"field": "descriptionHtml", "expected": exp["descriptionHtml"][:200], "store": got["descriptionHtml"][:200]})
    if exp.get("seo"):
        cmp("seo.title", exp["seo"].get("title") or None, got["seo"]["title"] or None)
        cmp("seo.description", exp["seo"].get("description") or None, got["seo"]["description"] or None)
    cmp("options", [(o["name"], [v["name"] for v in o["values"]]) for o in exp["productOptions"]],
        [(o["name"], [v["name"] for v in o["optionValues"]]) for o in sorted(got["options"], key=lambda o: o["position"])])

    gv = {v["sku"]: v for v in got["variants"]["nodes"]}
    cmp("variant_count", len(exp["variants"]), len(gv))
    for ev in exp["variants"]:
        v = gv.get(ev["sku"])
        if not v:
            issues.append({"field": f"variant {ev['sku']}", "expected": "present", "store": "missing"})
            continue
        pre = f"variant {ev['sku']}"
        if abs(float(ev["price"]) - float(v["price"])) > 1e-6:
            issues.append({"field": f"{pre}.price", "expected": ev["price"], "store": v["price"]})
        ec, gc = ev.get("compareAtPrice"), v.get("compareAtPrice")
        if (ec is None) != (gc is None) or (ec is not None and abs(float(ec) - float(gc)) > 1e-6):
            issues.append({"field": f"{pre}.compareAtPrice", "expected": ec, "store": gc})
        cmp(f"{pre}.barcode", ev.get("barcode"), v.get("barcode") or None)
        cmp(f"{pre}.inventoryPolicy", ev["inventoryPolicy"], v["inventoryPolicy"])
        cmp(f"{pre}.tracked", True, v["inventoryItem"]["tracked"])
        cmp(f"{pre}.quantity", ev["inventoryQuantities"][0]["quantity"], v["inventoryQuantity"])
        cmp(f"{pre}.options", [(o["optionName"], o["name"]) for o in ev["optionValues"]], [(o["name"], o["value"]) for o in v["selectedOptions"]])
        cmp(f"{pre}.position", ev["position"], v["position"])

    media = got["media"]["nodes"]
    cmp("media_count", len(exp["files"]), len(media))
    cmp("media_alt", [f["alt"] for f in exp["files"]], [m["alt"] for m in media])
    not_ready = [m["status"] for m in media if m["status"] != "READY"]
    if not_ready:
        issues.append({"field": "media_status", "expected": "READY", "store": not_ready})

    gm = {(m["namespace"], m["key"]): m for m in got["metafields"]["nodes"]}
    checked = 0
    for em in exp["metafields"]:
        m = gm.get((em["namespace"], em["key"]))
        checked += 1
        if not m:
            issues.append({"field": f"{em['namespace']}.{em['key']}", "expected": "present", "store": "missing"})
        elif m["type"] != em["type"]:
            issues.append({"field": f"{em['namespace']}.{em['key']}.type", "expected": em["type"], "store": m["type"]})
        elif not same_value(em["type"], em["value"], m["value"]):
            issues.append({"field": f"{em['namespace']}.{em['key']}", "expected": em["value"][:300], "store": m["value"][:300]})
    # metafields the scrape has no value for must not exist either
    want = {(em["namespace"], em["key"]) for em in exp["metafields"]}
    for key, _t, _n in U.PRODUCT_FIELDS + U.FILTER_FIELDS:
        ns = "custom" if key.startswith("filter_") else U.NS
        if (ns, key) not in want and (ns, key) in gm:
            issues.append({"field": f"{ns}.{key}", "expected": "absent (no scraped value)", "store": gm[(ns, key)]["value"][:120]})
    colour = U.COLOR_LABEL.get((p["algolia_record"].get("canonicalColour") or "").lower())
    if colour and colour_mo.get(colour):
        checked += 1
        m = gm.get(("shopify", "color-pattern"))
        cmp("shopify.color-pattern", [colour_mo[colour]], json.loads(m["value"]) if m else None)
    # review links
    ids = expected_reviews.get(h, [])
    for key, part in (("reviews", ids[:U.REF_LIST_LIMIT]), ("reviews_more", ids[U.REF_LIST_LIMIT:2 * U.REF_LIST_LIMIT])):
        m = gm.get((U.NS, key))
        checked += 1
        cmp(f"gymshark.{key}", part or None, json.loads(m["value"]) if m else None)
    sib = [state["products"][c.get("handle")] for c in (p.get("pdp_colour_picker") or []) if c.get("handle") in state["products"] and c.get("handle") != h]
    m = gm.get((U.NS, "colour_siblings"))
    checked += 1
    cmp("gymshark.colour_siblings", sib[:U.LIST_LIMIT] or None, json.loads(m["value"]) if m else None)
    return {"handle": h, "variants": len(gv), "media": len(media), "metafields_checked": checked,
            "issues": issues, "notes": notes, "pass": not issues}


def main():
    shop, token = U.load_env(U.DEFAULT_ENV)
    admin = U.Admin(shop, token)
    domain = admin.call(U.Q_SHOP)["shop"]
    if domain["primaryDomain"]["host"].replace("www.", "") != U.STORE:
        sys.exit(f"Connected store is not {U.STORE}")
    data, state = U.Data(), U.load_state()
    rng = random.Random(SEED)
    assignments = data.review_assignments()
    expected_reviews = {}
    for h, _a, _s, rv in assignments:
        expected_reviews.setdefault(h, []).append(state["reviews"][rv["Id"]][0])

    # ---------------- products
    handles = [p["algolia_record"]["handle"] for p in data.products]
    must = [h for h, ids in expected_reviews.items() if len(ids) > U.REF_LIST_LIMIT]          # the reviews_more products
    must += [p["algolia_record"]["handle"] for p in data.products if not p.get("in_default_collection_view")][:1]
    must += [h for h in handles if h not in expected_reviews][:1]                            # a product with no reviews
    sample = list(dict.fromkeys(must))
    sample += rng.sample([h for h in handles if h not in sample], N_PRODUCTS - len(sample))
    prod_results = []
    for h in sample:
        r = check_product(admin, data, state, data.by_handle[h], expected_reviews, state["colour_metaobjects"])
        prod_results.append(r)
        print(f"product {'PASS' if r['pass'] else 'FAIL'} {h} variants={r['variants']} media={r['media']} metafields={r['metafields_checked']}"
              + (f" issues={len(r['issues'])}" if r["issues"] else ""))

    # ---------------- reviews: totals
    d = admin.call(Q_DEF)["metaobjectDefinitionByType"]
    store_ids, cursor = [], None
    while True:
        page = admin.call(Q_MO_IDS, {"cursor": cursor})["metaobjects"]
        store_ids += [n["id"] for n in page["nodes"]]
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    linked, cursor, per_product_store = [], None, {}
    while True:
        page = admin.call(Q_ALL_LISTS, {"cursor": cursor})["products"]
        for n in page["nodes"]:
            ids = (n["reviews"]["jsonValue"] if n["reviews"] else []) + (n["reviewsMore"]["jsonValue"] if n["reviewsMore"] else [])
            per_product_store[n["handle"]] = ids
            linked += ids
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    state_ids = {v[0] for v in state["reviews"].values()}
    csv_rows = list(csv.DictReader(open(os.path.join(os.path.dirname(HERE), "review_app_import.csv"), encoding="utf-8-sig", newline="")))
    fam_ids = {rv["Id"] for f in data.reviews for rv in f["Results"]}
    ratings = {}
    for f in data.reviews:
        for rv in f["Results"]:
            ratings[int(rv.get("Rating") or 0)] = ratings.get(int(rv.get("Rating") or 0), 0) + 1
    totals = {
        "scraped_english_reviews_unique": len(fam_ids),
        "scraped_rating_distribution": dict(sorted(ratings.items())),
        "store_review_entries": len(store_ids), "definition_metaobjectsCount": d["metaobjectsCount"],
        "definition_access": d["access"],
        "store_entries_match_state": set(store_ids) == state_ids,
        "linked_on_products": len(linked), "linked_unique": len(set(linked)),
        "linked_duplicates": len(linked) - len(set(linked)),
        "entries_not_linked_to_any_product": len(set(store_ids) - set(linked)),
        "links_to_missing_entries": len(set(linked) - set(store_ids)),
        "per_product_order_matches_expected": sum(1 for h, ids in expected_reviews.items() if per_product_store.get(h) == ids),
        "products_with_reviews_expected": len(expected_reviews),
        "products_with_reviews_store": sum(1 for v in per_product_store.values() if v),
        "csv_rows": len(csv_rows), "csv_unique_review_ids": len({r["review_id"] for r in csv_rows}),
        "csv_ids_match_scrape": {r["review_id"] for r in csv_rows} == fam_ids,
        "csv_handles_all_demo_products": all(r["product_handle"] in state["products"] for r in csv_rows),
        "csv_handle_matches_store_link": sum(1 for r in csv_rows if state["reviews"].get(r["review_id"], [None, None])[1] == r["product_handle"]),
    }
    print("review totals", json.dumps(totals))

    # ---------------- reviews: 60 field-level
    by_handle_id = {mo_id: h for h, ids in per_product_store.items() for mo_id in ids}
    picks = rng.sample(assignments, N_REVIEWS)
    style_linked = [a for a in assignments if a[1].startswith("style")]
    if not any(a[1].startswith("style") for a in picks) and style_linked:
        picks[-1] = rng.choice(style_linked)
    photo = [a for a in assignments if a[3].get("Photos")]
    if not any(a[3].get("Photos") for a in picks) and photo:
        picks[-2] = rng.choice(photo)
    reply = [a for a in assignments if a[3].get("ClientResponses")]
    if not any(a[3].get("ClientResponses") for a in picks) and reply:
        picks[-3] = rng.choice(reply)
    types = {k: t for k, t, _n, _r in U.REVIEW_FIELDS}
    review_results = []
    for h, assignment, style, rv in picks:
        mo_id, state_h = state["reviews"][rv["Id"]]
        got = admin.call(Q_MO, {"id": mo_id})["metaobject"]
        issues = []
        if not got:
            review_results.append({"review_id": rv["Id"], "pass": False, "issues": [{"field": "entry", "store": "missing"}]})
            continue
        exp = {f["key"]: f["value"] for f in data.review_fields(rv, state["products"][h], assignment, style)}
        gf = {f["key"]: f for f in got["fields"]}
        for k, t in types.items():
            e, g = exp.get(k), (gf.get(k) or {}).get("value")
            if e is None:
                if g not in (None, ""):
                    issues.append({"field": k, "expected": None, "store": g[:120]})
            elif not same_value(t, e, g):
                issues.append({"field": k, "expected": e[:200], "store": (g or "")[:200]})
        if got["handle"] != f"gs-review-{rv['Id']}":
            issues.append({"field": "handle", "expected": f"gs-review-{rv['Id']}", "store": got["handle"]})
        if by_handle_id.get(mo_id) != h:
            issues.append({"field": "listed_on_product", "expected": h, "store": by_handle_id.get(mo_id)})
        rid_ok = (rv.get("ProductId") or "").lower() == (data.colour_sku.get(h) or "").lower()
        if assignment == "exact colour" and not rid_ok:
            issues.append({"field": "colour_link", "expected": rv.get("ProductId"), "store": data.colour_sku.get(h)})
        if assignment.startswith("style") and data.by_handle[h]["algolia_record"].get("sku") != style:
            issues.append({"field": "style_link", "expected": style, "store": data.by_handle[h]["algolia_record"].get("sku")})
        review_results.append({"review_id": rv["Id"], "product": h, "rating": rv.get("Rating"), "assignment": assignment,
                               "has_photos": bool(rv.get("Photos")), "has_reply": bool(rv.get("ClientResponses")),
                               "issues": issues, "pass": not issues})
        print(f"review {'PASS' if not issues else 'FAIL'} {rv['Id']} -> {h} ({assignment})" + (f" issues={issues}" if issues else ""))

    report = {"generated": dt.datetime.now().isoformat(timespec="seconds"), "store": U.STORE, "read_only": True, "seed": SEED,
              "products": {"checked": len(prod_results), "passed": sum(r["pass"] for r in prod_results),
                           "variants_checked": sum(r["variants"] for r in prod_results),
                           "media_checked": sum(r["media"] for r in prod_results),
                           "metafields_checked": sum(r["metafields_checked"] for r in prod_results), "results": prod_results},
              "reviews": {"checked": len(review_results), "passed": sum(r["pass"] for r in review_results),
                          "fields_per_review": len(types), "totals": totals, "results": review_results}}
    ok = (report["products"]["passed"] == report["products"]["checked"] and report["reviews"]["passed"] == report["reviews"]["checked"]
          and totals["store_review_entries"] == totals["scraped_english_reviews_unique"] == totals["linked_unique"] == totals["csv_rows"]
          and totals["linked_duplicates"] == 0 and totals["entries_not_linked_to_any_product"] == 0 and totals["links_to_missing_entries"] == 0)
    report["result"] = "PASS" if ok else "CHECK"
    path = os.path.join(HERE, f"spot_check_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    json.dump(report, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("RESULT", report["result"], "->", path)


if __name__ == "__main__":
    main()
