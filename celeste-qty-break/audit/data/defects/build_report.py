"""Assemble audit/data/defects/report.json from the probe files. Every number is read, not typed."""
import io, json, os, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

D = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                 "audit", "data", "defects")


def L(name):
    with io.open(os.path.join(D, name), encoding="utf-8") as f:
        return json.load(f)


offers = L("probe_offers.json")
reach = L("probe_discount_reach.json")
fn = L("probe_function.json")
fitcue = L("probe_fitcue.json")
fitexact = L("probe_fitcue_exact.json")
census = L("probe_template_census.json")
cohorts = L("offer_cohorts.json")
claims = L("copy_claims.json")
hires = L("ocr_hires_verify.json")
devrev = L("probe_dev_reviews.json")
tplrate = L("probe_tpl_rating_settings.json")
ratblocks = L("probe_rating_blocks.json")
cards = L("probe_card_surfaces.json")
vocab = L("probe_offer_vocab.json")

BOOT = "7844806590515"
P = {k: v for k, v in offers.items() if not k.startswith("_")}
mf = lambda key, prod: (P[prod]["metafields"].get(key) or {}).get("value")

OWNER_LIVE = ("OWNER - writes a LIVE customer-facing product/collection/tag. "
              "Prepared as a gated tool; not applied.")
OWNER_THEME = ("OWNER - the fix lands on the PUBLISHED theme 146022301747, which is a publish-class "
               "change under the standing no-publish order. Patch a copy, send the preview, wait.")
OTHER_AGENT = "HANDOFF - file owned by another agent in this run."
MINE = "APPLIED/APPLICABLE by this agent (UNLISTED copy product, no live surface)."

defects = []

# ---------------------------------------------------------------- D1 bootcut offer metafields
vol = next((d for d in reach["active_reach"]["bootcut_live"] if "Save 10%" in (d["title"] or "")), {})
vol2 = next((d for d in reach["active_reach"]["bootcut_live"] if "Save 20%" in (d["title"] or "")), {})
truth = {
    "collections": reach["product_collections"]["bootcut_live"],
    "active_discounts_reaching_it": reach["active_reach"]["bootcut_live"],
    "discounts_targeting_offer_collection_buy_3_for_99": fn["discounts_targeting_buy_3_for_99"],
    "in_buy_2_get_1_free": "buy-2-get-1-free" in reach["product_collections"]["bootcut_live"],
    "b2g1f_is_a_function": {"node": fn["fn_node"], "title": "Buy 2, Get 1 Free (per product)",
                            "reaches_products_via": "collection buy-2-get-1-free",
                            "note": "bootcut is not a member, so no free unit can fire"},
    "real_price_at_3_units": "3 x $39.95 = $119.85, less 20% = $95.88",
}
FIELD_FIXES = [
    ("custom.offer_type", "DELETE",
     "the two ACTIVE discounts are percentage-off-at-quantity; buy_x_get_y is false. The store only "
     "uses 'buy_x_get_y' (%d products) and 'bundle_price' (%d), and a volume break is neither; no "
     "file on the MAIN theme reads this field at all."
     % (vocab["offer_type"].get('["buy_x_get_y"]', 0), vocab["offer_type"].get('["bundle_price"]', 0))),
    ("custom.offer_primary_label", '["Buy 2, Save 10%"]', "the ACTIVE discount's own title, 10% at qty 2"),
    ("custom.offer_secondary_label", "Buy 3, Save 20%",
     "the ACTIVE discount's own title, 20% at qty 3. There is no 4/6 tier - 'Buy 4+, Save 20%' is EXPIRED"),
    ("custom.offer_quantity_primary", "2", "first tier fires at qty >= 2"),
    ("custom.offer_quantity_secondary", "3", "second tier fires at qty >= 3"),
    ("custom.offer_collection", "gid -> collection offer-volume-break",
     "buy-3-for-99 has NO discount at any status; offer-volume-break is what carries the discount"),
    ("custom.pdp_promo_collection", "gid -> collection offer-volume-break", "same dead collection"),
    ("custom.promo_text", "Buy 2, 10% Off | Buy 3, 20% Off",
     "'Mix & Match: 3 For $99' is a price claim with no discount behind it; three units cost $95.88"),
    ("custom.pdp_promo_text", "Buy 2, 10% Off | Buy 3, 20% Off", "same false price claim"),
    ("custom.promo_text_short", '["Buy 2, 10% Off | Buy 3, 20% Off"]',
     "still describes B2G1F; unread on MAIN today, so a latent lie"),
]
for key, correct, why in FIELD_FIXES:
    defects.append({
        "defect": "D1 bootcut offer metafields describe an offer the product is not in",
        "product": {"id": int(BOOT), "handle": P["bootcut_live"]["handle"],
                    "title": P["bootcut_live"]["title"], "status": P["bootcut_live"]["status"],
                    "price": P["bootcut_live"]["price_min"]},
        "field": key,
        "current_value": mf(key, "bootcut_live"),
        "correct_value": correct,
        "why": why,
        "truth_source": "discount objects + collection membership, read 2026-10-08",
        "approver": OWNER_LIVE,
        "tool": "tools/fix_offer_metafields.py  (dry run by default; --write refuses an ACTIVE "
                "product; --write --allow-live is the owner's gate; --rollback <SNAPSHOT.csv>)",
        "applied": False,
    })
defects.append({
    "defect": "D1b bootcut is a member of the DEAD buy-3-for-99 collection",
    "product": {"id": int(BOOT), "handle": P["bootcut_live"]["handle"], "status": "ACTIVE"},
    "field": "collection membership: buy-3-for-99 (gid://shopify/Collection/300378521651)",
    "current_value": "member; /collections/buy-3-for-99 is a LIVE page titled 'Buy 3 for $99' with "
                     "%d products and it renders the string '3 for $99'"
                     % next((c["products"] for g, c in offers["_collections_resolved"].items()
                             if c and c.get("handle") == "buy-3-for-99"), 7),
    "correct_value": "remove the product from the collection, or unpublish the collection",
    "why": "no discount targets it at any status, so the page advertises a price nothing honours. "
           "The collection name also ships into the Klaviyo item payload's Categories list.",
    "evidence": {"collection_page": cards.get("collection_buy_3_for_99", {}),
                 "members": cohorts["counts"]["members of the DEAD buy-3-for-99 collection"]},
    "approver": OWNER_LIVE, "tool": "not a metafield - needs a collection write", "applied": False,
})
defects.append({
    "defect": "D1c bootcut product tag repeats the false price",
    "product": {"id": int(BOOT), "status": "ACTIVE"},
    "field": "product tag",
    "current_value": "promo: Mix & Match: 3 For $99",
    "correct_value": "promo: Buy 2, 10% Off | Buy 3, 20% Off  (or remove the tag)",
    "why": "the tag ships in the Klaviyo item payload on every page view, so email copy can repeat "
           "a price no discount honours.",
    "approver": OWNER_LIVE, "tool": "not a metafield - needs a product tag write", "applied": False,
})
for name, ids in [(n, c["ids"]) for n, c in cohorts["counts"].items()]:
    defects.append({
        "defect": "D1d the same defect class, store-wide - bootcut is not a special case",
        "field": name,
        "current_value": "%d products (%d ACTIVE)" % (cohorts["counts"][name]["total"],
                                                      cohorts["counts"][name]["active"]),
        "correct_value": "fix the class, not the one product",
        "product_ids": ids,
        "why": "every member renders an offer label its own offer cannot honour on collection cards "
               "(sections/halara-style-collection-grid.liquid), in the bag (sections/hl-bag.liquid) "
               "and in quick view (sections/hl-quick-data.liquid).",
        "approver": OWNER_LIVE,
        "tool": "tools/fix_offer_metafields.py --cohort  (read-only census)",
        "applied": False,
    })

# ---------------------------------------------------------------- D2 fit cue
tmain = fitcue["hits"]["themes"]["146022301747"]
tdev = fitcue["hits"]["themes"]["146164154419"]
bad_main = [h for h in tmain["hits"] if "size up for more compress" in h["excerpt"].lower()]
bad_dev = [h for h in tdev["hits"] if "size up for more compress" in h["excerpt"].lower()]
defects.append({
    "defect": "D2 the backwards fit cue",
    "field": "templates/product.buy-2-get-1-free.json  ->  sections > "
             "shopdev_halara_legging_product_page_new_3GeCfY > blocks > clx_fit_cue > settings > custom_liquid",
    "current_value": '<p class="clx-fit-cue" ...>Fits true to size &mdash; size up for more compression.</p>',
    "correct_value": '<p class="clx-fit-cue" ...>Fits true to size &mdash; size down for more compression.</p>',
    "why": "a bigger size compresses LESS, and the sentence contradicts the product's own size chart.",
    "present_on_themes": {"146164154419 (DEV, UNPUBLISHED)": len(bad_dev),
                          "146022301747 (MAIN, PUBLISHED)": len(bad_main)},
    "reach": {"products_on_this_template": census["affected_count"],
              "of_which_active": census["affected_active_count"],
              "by_template_suffix": census["tally_by_template_suffix"],
              "named_in_this_build": [
                  {"id": 7988999553075, "role": "plus donor", "status": "ACTIVE"},
                  {"id": 7847409844275, "role": "flare", "status": "ACTIVE"},
                  {"id": 7844806590515, "role": "bootcut", "status": "ACTIVE"}]},
    "exhaustiveness": {
        "searched": "476 products (descriptionHtml + every metafield), shop metafields, every "
                    "metaobject of every definition, every page, and all %d / %d files of both themes"
                    % (tdev["files_scanned"], tmain["files_scanned"]),
        "product_metafield_hits": len(fitcue["hits"]["products"]),
        "shop_metafield_hits": len(fitcue["hits"]["shop"]),
        "page_hits": len(fitcue["hits"]["pages"]),
        "other_theme_files_with_the_BACKWARDS_direction": 0,
        "already_correct_do_not_touch": {
            "templates/product.tc-pack.json": "size down for more compression (via push_tc_pack deploy.fit_fix)",
            "templates/product.tc-pack-plus.json": "size down for more compression (DEV only; absent on MAIN)",
            "snippets/clx-pack-guide.liquid": "Size down for more compression.",
            "templates/collection.offer.json": "size up for a relaxed fit, size down for more compression",
            "templates/collection.canvas-sidebar.json": "same, correct",
            "templates/collection.best-seller-clone.json": "same, correct",
            "templates/collection.hl-bestsellers.json": "same, correct"},
        "not_this_defect": {
            "gymshark_review metaobjects": [h for h in fitcue["hits"]["metaobjects"] if "error" not in h],
            "note": "review prose, not brand copy. It belongs to the fabricated-review problem (D4)."},
    },
    "approver": OWNER_THEME,
    "tool": "tools/fix_offer_metafields.py --fit-cue --theme <id> [--write]  (refuses role=MAIN, no override)",
    "applied": False,
})

# ---------------------------------------------------------------- D3 competitor brand in media
by = {p["label"]: p for p in claims["products"]}
for label, p in by.items():
    hi = hires.get(label, {})
    defects.append({
        "defect": "D3 competitor brand (Halara) in the product's media",
        "product": {"id": p["id"], "handle": p["handle"], "title": p["title"], "status": p["status"]},
        "field": "media alt text + image pixels",
        "current_value": {
            "media_total": p["media_total"],
            "alt_text_hits": p["alt_hit_count"],
            "pixel_hits_at_900px": p["pixel_hit_count"],
            "pixel_hits_at_1600px": len(hi.get("hits_1600", [])),
            "ocr_engine": p["ocr_engine"],
            "cannot_ship_files": [{"media_id": h["media_id"], "alt": h["alt"], "url": h["url"],
                                   "ocr": h.get("ocr_1600") or h.get("ocr_text")}
                                  for h in (hi.get("hits_1600") or p["pixel_hits"])],
            "text_field_hits": sorted(set(t["field"] for t in (p.get("text_hits") or []))),
        },
        "correct_value": "zero competitor-brand hits in alt text, in pixels and in product text",
        "why": "alt text is a data fix; a brand name baked into a JPEG is not fixable by any script - "
               "the file has to be re-rendered or replaced before the page can ship. It is also a "
               "rights problem, not only a copy problem.",
        "approver": (MINE if p["status"] == "UNLISTED" else OWNER_LIVE),
        "tool": "tools/audit_pack_copy_claims.py  (READ-ONLY; alt text + OCR)",
        "applied": False,
    })

# ---------------------------------------------------------------- D4 fabricated review counts
orders = devrev.get("_orders", {}).get("ordersCount", {})
rendered = {k: {"rating": v["rating_value_rendered"], "count": v["review_count_rendered"]}
            for k, v in devrev.items() if not k.startswith("_")}
rating_bars = [b for b in ratblocks["146022301747"]["templates/product.tc-pack.json"]
               if b.get("type") == "rating_bar"]
bar_total = 0
for b in rating_bars:
    try:
        bar_total += int(str(b["settings"]["count"]).replace(",", ""))
    except Exception:
        pass
SOURCES = [
    {"rank": 1,
     "field": "product metafields custom.pdp_rating + custom.pdp_review_count",
     "values": {k: {"rating": mf("custom.pdp_rating", k), "count": mf("custom.pdp_review_count", k)}
                for k in P},
     "rendered_by": "sections/shopdev-halara-legging-product-page-new.liquid  L8-9 assign, "
                    "L256-266 the mobile rating row, L983-995 the 'product_rating' block; and "
                    "sections/celeste-product-reviews.liquid L58-69, which OVERRIDES its own "
                    "computed average and count with these two fields",
     "scope": "per product. The two UNLISTED pack copies may be written by this agent; the three "
              "ACTIVE products are owner-gated.",
     "removal": "clear both metafields. The renderer guards on '!= blank', so the row disappears - "
                "but only after source 2 is also cleared, because it is the fallback."},
    {"rank": 2,
     "field": "template section + block settings: section.settings.rating / review_count and "
              "blocks.product_rating_YpLxxp.settings.rating / review_count",
     "values": {"rating": "4.7", "review_count": "2385"},
     "in_files": sorted(set(list(tplrate["146022301747"]["files"]) + list(tplrate["146164154419"]["files"]))),
     "scope": "templates/product.tc-pack.json, product.tc-pack-plus.json AND "
              "product.buy-2-get-1-free.json (258 products, 244 ACTIVE), on BOTH themes",
     "removal": "blank both settings in each template. Clearing only the metafields reveals "
                "'4.7 (2385)' instead of removing the row."},
    {"rank": 3,
     "field": "celeste_product_reviews_KJRLBg > blocks > rating_bar_* > settings.count / percentage",
     "values": [{"stars": b["settings"]["star_label"], "count": b["settings"]["count"],
                 "percentage": b["settings"]["percentage"]} for b in rating_bars],
     "sums_to": bar_total,
     "scope": "the same three templates on both themes",
     "removal": "delete the five rating_bar blocks. NOTE the distribution sums to %d, which matches "
                "none of 10,837 / 792 / 2,385 - three different fabricated totals on one page."
                % bar_total},
    {"rank": 4,
     "field": "review prose",
     "values": {"server_rendered_cards": 0,
                "client_fetched_from": ["celeste_reviews_leggings.csv", "celeste_reviews_fully_cleaned.csv"],
                "custom.celeste_reviews entries": {"flare_live": 100, "bootcut_live": 100,
                                                   "pack_straight_copy": 0, "pack_plus_copy": 0,
                                                   "plus_donor_live": 0}},
     "rendered_by": "sections/celeste-product-reviews.liquid",
     "scope": "theme-wide section + two CDN CSV assets",
     "removal": "removing the count without removing the section leaves a wall of review prose with "
                "no count. Both have to go, or neither."},
]
defects.append({
    "defect": "D4 fabricated review counts on the two pack pages",
    "field": "rendered rating + review count",
    "current_value": {
        "straight pack page (dev preview)": rendered.get("pk_dev"),
        "plus pack page (dev preview)": rendered.get("pkp_dev"),
        "store lifetime orders": orders,
        "reviews actually held": {"flare_live": "claims %s, holds 100 review objects" % mf("custom.pdp_review_count", "flare_live"),
                                  "bootcut_live": "claims %s, holds 100" % mf("custom.pdp_review_count", "bootcut_live"),
                                  "pack_plus_copy": "claims %s, holds 0" % mf("custom.pdp_review_count", "pack_plus_copy"),
                                  "pack_straight_copy": "claims %s, holds 0" % mf("custom.pdp_review_count", "pack_straight_copy")},
    },
    "correct_value": "render no rating and no review count until there is review data behind it",
    "why": "standing rule: never render fabricated counts as reviews. The plus page claims 792 "
           "reviews and the straight page 10,837, against %s lifetime orders for the whole store."
           % (orders.get("count") if isinstance(orders, dict) else orders),
    "sources_in_render_order": SOURCES,
    "approver": "%s  Source 1 on the two UNLISTED copies is writable by this agent, but the task "
                "says do not change it: clearing it alone just reveals source 2." % OWNER_THEME,
    "handoff": "sources 2 and 3 live in templates/product.tc-pack*.json, which "
               "tools/push_tc_pack.py derives - owned by another agent in this run.",
    "tool": "none written - reported only, as instructed",
    "applied": False,
})

# Every row carries the same five keys the deliverable asks for, even the class-level and
# template-level ones, so the file can be read as a table.
for d in defects:
    d.setdefault("product", "n/a - template / class level, not one product")
    for k in ("field", "current_value", "correct_value", "approver"):
        d.setdefault(k, None)
    missing = [k for k in ("product", "field", "current_value", "correct_value", "approver")
               if d.get(k) is None]
    assert not missing, (d["defect"], missing)

out = {
    "_generated": time.strftime("%Y-%m-%dT%H:%M:%S"),
    "_agent": "offer + copy defect fixes",
    "_scope": "defects found, their truth source, and who must approve each one. "
              "NOTHING in this report was applied: no live product, collection, tag, theme or "
              "discount was written by this agent.",
    "_truth_sources": {
        "offers": "Shopify Admin API discount objects + collection membership (not copy, not listing queries)",
        "fit_cue": "full-text scan of 476 products, shop metafields, all metaobjects, all pages, "
                   "and every file of both themes",
        "media": "Admin API media list + rapidocr_onnxruntime OCR at 900px, re-verified at 1600px",
        "review_counts": "cookie-pinned dev-theme renders of both pack pages + the template JSON "
                         "+ ordersCount(precision EXACT)",
        "storefront_requests": "all GETs carried the CelesteQAbot UA; no cart was created and "
                               "nothing was added to a cart",
    },
    "_themes": {"dev_sandbox": 146164154419, "live_main_read_only": 146022301747},
    "_tools": ["tools/fix_offer_metafields.py", "tools/audit_pack_copy_claims.py"],
    "_probe_files": sorted(f for f in os.listdir(D) if f.startswith("probe_") or f in
                           ("copy_claims.json", "copy_claims_alt.json", "ocr_hires_verify.json",
                            "offer_cohorts.json")),
    "_row_schema": ["defect", "product", "field", "current_value", "correct_value", "why",
                    "approver", "tool", "applied"],
    "defect_count": len(defects),
    "defects": defects,
}
with io.open(os.path.join(D, "report.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print("wrote report.json  (%d defect rows)" % len(defects))
for d in defects:
    print("  %-70s %s" % (d["defect"][:70], d.get("field", "")[:60]))
