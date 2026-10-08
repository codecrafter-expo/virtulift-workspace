"""Refresh d2/*.json for the complete Sep 20 2026 day (orders #1148/#1149, full Meta spend, full sessions)."""
import json, os, sys
from collections import defaultdict

D = "d2"
ADS_WIN_FILE = sys.argv[1]   # windsor ad-level, whole window, no date
ADS_2D_FILE = sys.argv[2]    # windsor ad-level, Sep 19-20, with date
J = lambda f: json.load(open(os.path.join(D, f), encoding="utf-8"))
W = lambda f, o: json.dump(o, open(os.path.join(D, f), "w", encoding="utf-8"), indent=1)

# ---------------------------------------------------------------- orders
OG = J("orders_gql.json")
orders = OG["orders"]
have = {o["name"] for o in orders}


def li(lid, sku, variant, orig, disc):
    return {"id": lid, "title": "UltraSculptâ„¢ Everyday Legging", "variantTitle": variant, "productType": "Leggings",
            "sku": sku, "vendor": "Celeste L'Amour", "quantity": 1, "currentQuantity": 1, "requiresShipping": True,
            "originalUnitPrice": orig, "originalTotal": orig, "discountAllocations": disc,
            "discountAllocationDetail": ([{"amount": disc, "type": "Automatic", "title": "Buy 2, Save 10%"}] if disc else []),
            "net": round(orig - disc, 2), "tax": 0.0, "is_legging": True, "is_shipping_protection": False}


def mk(num, oid, created, processed, cust, ship, lines, ship_charged, ship_title, total, fee, journey, discapps, refid):
    net = round(sum(l["net"] for l in lines), 2)
    gross = round(sum(l["originalTotal"] for l in lines), 2)
    disc = round(gross - net, 2)
    return {
        "id": oid, "admin_url": f"https://admin.shopify.com/store/5k20rb-1r/orders/{oid}", "name": f"#{num}", "number": num,
        "createdAt": created, "store_date": "2026-09-20", "processedAt": processed, "test": False, "cancelledAt": None,
        "cancelReason": None, "closed": False, "displayFinancialStatus": "PAID", "displayFulfillmentStatus": "UNFULFILLED",
        "flags": [],
        "sales_channel": {"app_name": "Online Store", "publication": "Online Store", "sourceName": "web",
                          "sourceIdentifier": None, "channelName": "Online Store", "channelHandle": "web"},
        "channel": "Online Store", "tags": [], "note": None,
        "customAttributes": [{"key": "__ref_id", "value": refid}], "supplier_refs": [],
        "discountCodes": [], "discountApplications": discapps,
        "customer": {"displayName": cust, "numberOfOrders": "1"}, "shippingAddress": ship,
        "line_items": lines,
        "gross_product_sales": gross, "line_discount_allocations": disc, "net_product_sales": net,
        "net_legging_sales": net, "net_shipping_protection": 0.0, "net_other_product_sales": 0.0,
        "order_totalDiscounts": disc, "subtotalPrice": net, "currentSubtotalPrice": net,
        "shipping_original": ship_charged, "shipping_discounts": 0.0, "shipping_charged": ship_charged,
        "shipping_current": ship_charged,
        "shipping_lines": [{"title": ship_title, "isRemoved": False, "original": ship_charged,
                            "discountAllocations": 0.0, "discountedPrice": ship_charged,
                            "currentDiscountedPrice": ship_charged}],
        "totalTax": 0.0, "currentTotalTax": 0.0, "totalPrice": total, "currentTotalPrice": total,
        "totalRefunded": 0.0, "totalRefundedShipping": 0.0, "netPayment": total, "totalReceived": total,
        "return_fee_in_totalPrice": 0.0, "refunds": [], "paymentGatewayNames": ["shopify_payments"],
        "transactions": [{"kind": "CAPTURE", "status": "SUCCESS", "gateway": "shopify_payments",
                          "formattedGateway": "Shopify Payments", "test": False, "amount": total,
                          "processedAt": processed, "paymentDetails": "CardPaymentDetails",
                          "fees": [{"amount": fee, "rate": 0.029, "flatFee": 0.3, "rateName": "domestic_card_not_present",
                                    "flatFeeName": None, "type": "processing_fee", "taxAmount": 0.0}]}],
        "processing_fees": fee, "fulfillments": [], "customerJourney": journey,
        "legging_pairs": sum(l["quantity"] for l in lines), "legging_pairs_current": sum(l["currentQuantity"] for l in lines),
        "non_legging_items": 0, "non_legging_items_current": 0,
    }


FB = "https://celestelamour.com/products/lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings"


def journey(medium, campaign):
    v = {"source": "Facebook", "sourceType": None, "sourceDescription": "1st session from Facebook",
         "referrerUrl": "https://facebook.com/", "landingPage": FB, "occurredAt": None,
         "utm_source": "fb", "utm_medium": medium, "utm_campaign": campaign, "utm_content": None, "utm_term": None}
    return {"ready": True, "customerOrderIndex": 1, "daysToConversion": None, "firstVisit": dict(v), "lastVisit": dict(v)}


new = []
if "#1148" not in have:
    new.append(mk(
        1148, "6156972523571", "2026-09-20T23:55:17Z", "2026-09-20T23:55:12Z", "Maria Haro",
        {"name": "Maria Haro", "address1": None, "city": "Tucson", "provinceCode": "AZ", "zip": "85736", "countryCode": "US"},
        [li("14615328358451", "celeste-everyday-leggings-high-rise-full-length-side-pocket-black-l", "Black / L", 44.95, 4.49),
         li("14615328391219", "celeste-everyday-leggings-high-rise-full-length-side-pocket-mood-indigo-l", "Mood Indigo / L", 44.95, 4.49)],
        0.0, "Complimentary Standard Shipping (3-5 business days to TUCSON)", 80.92, 2.65,
        journey("PDP: PDP: Halara PDP Template | Creatives: Halara Inspiration Creatives | Ad Text: Oner Inspiration",
                "Halara Landing Page Testing | Broad Winning CTR"),
        [{"index": 0, "type": "Automatic", "title": "Buy 2, Save 10%", "code": None, "value_type": "percentage",
          "value": 10, "allocationMethod": "EACH", "targetType": "LINE_ITEM", "targetSelection": "ENTITLED", "description": None}],
        "j!+cQ:OpJ.dTf4~=?tO[y)nCPvS{"))
if "#1149" not in have:
    new.append(mk(
        1149, "6157101367347", "2026-09-21T01:50:48Z", "2026-09-21T01:50:44Z", "Maya ford",
        {"name": "Maya ford", "address1": None, "city": "Fitchburg", "provinceCode": "MA", "zip": "01420", "countryCode": "US"},
        [li("14615577428019", "celeste-everyday-leggings-high-rise-full-length-side-pocket-black-m", "Black / M", 44.95, 0.0)],
        4.99, "Economy Shipping (5-8 business days)", 49.94, 1.75,
        journey("Broad", "Creative Testing - Bronny Method (ABO| 1 Adset | TOF UGC Winners)"), [],
        "o%7?kmwH.YNUx06ifi;w!9t3!;0_"))

orders += new
for o in orders:
    if o["name"] == "#1147":
        o["flags"] = [f for f in o["flags"] if f != "PARTIAL_DAY"]
OG["orders"] = sorted(orders, key=lambda x: x["number"])
t = OG["totals"]
t["partial_day"] = False
t["window"] = t.get("window", "")
t["order_name_range"] = "#1041 - #1149"
t["refresh_2026_09_21"] = ("Re-pulled 2026-09-21: Sep 20 is now a complete store day. Added #1148 (2 pairs, $80.92, "
                           "'Buy 2, Save 10%') and #1149 (1 pair, $49.94), both created Sep 20 EDT. A GraphQL sweep of "
                           "updated_at >= 2026-09-20T21:30Z returned only these two orders, so no earlier order changed "
                           "(no new refunds, cancellations or fulfilments).")
W("orders_gql.json", OG)
print("orders:", len(OG["orders"]), "added:", [o["name"] for o in new])

# ---------------------------------------------------------------- meta
M = J("meta.json")
md = {d["date"]: d for d in M["daily"]}
md["2026-09-19"].update(spend=282.01, impressions=4394)
md["2026-09-20"].update(spend=456.49, impressions=6399, reach=4426, link_clicks=243,
                        actions_landing_page_view=241, actions_offsite_conversion_fb_pixel_add_to_cart=41,
                        actions_offsite_conversion_fb_pixel_initiate_checkout=4,
                        actions_offsite_conversion_fb_pixel_purchase=3,
                        action_values_offsite_conversion_fb_pixel_purchase=180.8)
md["2026-09-20"].pop("partial_day", None)

k = lambda r, *names: next((r[n] for n in names if r.get(n) is not None), 0) or 0
aw = []
for r in json.load(open(ADS_WIN_FILE, encoding="utf-8"))["result"]:
    sp = k(r, "spend"); val = k(r, "action_values_offsite_conversion_fb_pixel_purchase")
    aw.append({"campaign": r.get("campaign"), "campaign_id": r.get("campaign_id"), "adset_name": r.get("adset_name"),
               "adset_id": r.get("adset_id"), "ad_name": r.get("ad_name"), "ad_id": r.get("ad_id"),
               "spend": round(sp, 2), "impressions": int(k(r, "impressions")), "link_clicks": int(k(r, "link_clicks")),
               "actions_landing_page_view": int(k(r, "actions_landing_page_view")),
               "actions_offsite_conversion_fb_pixel_add_to_cart": int(k(r, "actions_offsite_conversion_fb_pixel_add_to_cart")),
               "actions_offsite_conversion_fb_pixel_initiate_checkout": int(k(r, "actions_offsite_conversion_fb_pixel_initiate_checkout")),
               "actions_offsite_conversion_fb_pixel_purchase": int(k(r, "actions_offsite_conversion_fb_pixel_purchase")),
               "action_values_offsite_conversion_fb_pixel_purchase": round(val, 2),
               "roas": round(val / sp, 2) if sp else 0})
M["ads_window"] = aw

new2d = [r for r in json.load(open(ADS_2D_FILE, encoding="utf-8"))["result"] if r.get("date") in ("2026-09-19", "2026-09-20")]
M["ads_daily"] = [r for r in M["ads_daily"] if r["date"] not in ("2026-09-19", "2026-09-20")] + [
    {"date": r["date"], "campaign": r.get("campaign"), "adset_name": r.get("adset_name"), "ad_name": r.get("ad_name"),
     "ad_id": r.get("ad_id"), "spend": round(k(r, "spend"), 2), "impressions": int(k(r, "impressions")),
     "link_clicks": int(k(r, "link_clicks")), "add_to_cart": int(k(r, "actions_offsite_conversion_fb_pixel_add_to_cart")),
     "purchases": int(k(r, "actions_offsite_conversion_fb_pixel_purchase")),
     "value": round(k(r, "action_values_offsite_conversion_fb_pixel_purchase"), 2)} for r in new2d]
M["ads_daily"].sort(key=lambda r: (r["date"], -r["spend"]))

tot = lambda key: round(sum(d.get(key) or 0 for d in M["daily"]), 2)
M["window_totals"] = {"spend": tot("spend"), "impressions": tot("impressions"), "link_clicks": tot("link_clicks"),
                      "landing_page_views": tot("actions_landing_page_view"),
                      "add_to_cart": tot("actions_offsite_conversion_fb_pixel_add_to_cart"),
                      "initiate_checkout": tot("actions_offsite_conversion_fb_pixel_initiate_checkout"),
                      "purchases": tot("actions_offsite_conversion_fb_pixel_purchase"),
                      "purchase_value": tot("action_values_offsite_conversion_fb_pixel_purchase")}
M["window_totals_sep15_sep20"] = {"spend": round(sum(d["spend"] for d in M["daily"] if d["date"] >= "2026-09-15"), 2),
                                  "purchases": sum(d.get("actions_offsite_conversion_fb_pixel_purchase") or 0 for d in M["daily"] if d["date"] >= "2026-09-15")}
M["pulled_at"] = "2026-09-21 (Sep 20 re-pulled as a complete day)"
M["notes"] = (M.get("notes") or "") + (
    " | 2026-09-21 refresh: Sep 20 finished at $456.49 spend / 6,399 impressions / 243 link clicks / 241 LPV / 41 ATC / "
    "4 IC / 3 purchases / $180.80 value (the partial 6 pm pull had $320.75 and 1 purchase). Meta's 3 purchases and $180.80 "
    "match Shopify's 3 Sep 20 orders (#1147, #1148, #1149) and their $180.80 of gross product sales exactly. Sep 19 "
    "settled up $0.03 to $282.01. ads_window re-pulled for the whole window; ads_daily Sep 19-20 replaced.")
W("meta.json", M)
print("meta window spend: %.2f  ads_window rows: %d  sum %.2f" % (M["window_totals"]["spend"], len(aw), sum(a["spend"] for a in aw)))

# ---------------------------------------------------------------- sessions (Sep 20 full day)
ROWS = [
    ("/products/lamour-ultrasculpt", "social", "mobile", "US", 127, 17, 4, 3),
    ("/collections/bestsellers", "social", "mobile", "US", 35, 2, 0, 0),
    ("/products/gymshark-black", "social", "mobile", "US", 25, 1, 0, 0),
    ("/products/lamour-ultrasculpt", "direct", "desktop", "US", 23, 8, 0, 0),
    ("/products/gymshark-blue", "social", "mobile", "US", 19, 0, 0, 0),
    ("/products/lamour-ultrasculpt", "direct", "mobile", "US", 19, 3, 0, 0),
    ("/", "direct", "desktop", "US", 16, 0, 0, 0),
    ("/collections/gymshark-demo-leggings-womens", "social", "mobile", "US", 14, 1, 0, 0),
    ("/", "direct", "mobile", "US", 6, 0, 1, 0),
    ("/cart", "direct", "desktop", "US", 3, 2, 0, 0),
    ("/orders/4932eca9", "direct", "mobile", "US", 3, 0, 0, 0),
    ("/products/lamour-ultrasculpt", "social", "desktop", "US", 2, 0, 0, 0),
    ("/password", "direct", "desktop", "US", 2, 0, 0, 0),
    ("/products/celeste-sports-bra", "direct", "desktop", "US", 2, 0, 0, 0),
    ("/collections/bestsellers", "direct", "mobile", "US", 2, 0, 0, 0),
    ("/orders/74391381", "direct", "mobile", "US", 1, 0, 0, 0),
    ("/products/ultrasculpt-lace-flare", "direct", "mobile", "US", 1, 0, 0, 0),
    ("/products/lamour-ultrasculpt", "social", "tablet", "US", 1, 0, 0, 0),
    ("/products/celeste-stripe-flare", "social", "mobile", "US", 1, 0, 0, 0),
    ("/cart", "direct", "mobile", "US", 1, 1, 1, 0),
    ("/products/celeste-twisted-tank", "direct", "desktop", "US", 1, 0, 0, 0),
    ("/collections/leggings", "direct", "mobile", "US", 1, 0, 0, 0),
    ("/products/celeste-body-shaping", "social", "mobile", "US", 1, 0, 0, 0),
    ("/products/gymshark-blue", "direct", "mobile", "US", 1, 0, 0, 0),
    ("/", "unknown", "desktop", "US", 1, 0, 0, 0),
    ("/", "direct", "desktop", "China", 1, 0, 0, 0),
    ("/products/celeste-socinched", "direct", "desktop", "US", 1, 0, 0, 0),
    ("/", "social", "mobile", "US", 1, 0, 0, 0),
    ("/products/ultrasculpt-leopard", "direct", "desktop", "US", 1, 0, 0, 0),
    ("/products/celeste-shorts", "direct", "desktop", "US", 1, 0, 0, 0),
    ("/products/gymshark-blue", "social", "desktop", "US", 1, 0, 0, 0),
    ("/collections/gymshark-demo-petite-leggings", "direct", "mobile", "US", 1, 0, 0, 0),
    ("/products/lift-biker-5", "social", "mobile", "US", 1, 0, 0, 0),
    ("/products/celeste-flare-denim", "social", "desktop", "US", 1, 0, 0, 0),
    ("/products/low-rise-baggy-jean", "social", "mobile", "US", 1, 0, 0, 0),
    ("/products/lift-biker-7", "direct", "desktop", "US", 1, 0, 0, 0),
    ("/products/gymshark-black", "social", "mobile", "Mexico", 1, 0, 0, 0),
    ("/products/wholesale-bra", "direct", "desktop", "US", 1, 0, 0, 0),
    ("/products/gymshark-blue", "direct", "desktop", "US", 1, 0, 0, 0),
    ("/", "search", "mobile", "US", 1, 1, 0, 0),
    ("/products/everyday-seamless-copy", "social", "desktop", "US", 1, 0, 0, 0),
    ("/products/lamour-ultrasculpt", "social", "desktop", "Vietnam", 1, 0, 0, 0),
    ("/products/gymshark-black", "direct", "mobile", "US", 1, 0, 0, 0),
    ("/products/celeste-yoga-shorts", "social", "desktop", "Ireland", 1, 0, 0, 0),
    ("/products/celeste-waffle-pants", "social", "mobile", "US", 1, 0, 0, 0),
    ("/products/gymshark-blue", "social", "mobile", "Mexico", 1, 0, 0, 0),
    ("/products/celeste-patitoff", "social", "mobile", "US", 1, 0, 0, 0),
    ("/products/celeste-active-dress", "social", "mobile", "US", 1, 0, 0, 0),
    ("/products/gymshark-black", "social", "tablet", "US", 1, 0, 0, 0),
]
AD_PDP = {"/products/lamour-ultrasculpt", "/products/gymshark-black", "/products/gymshark-blue"}
AD_NONPDP = {"/collections/bestsellers", "/collections/gymshark-demo-leggings-womens", "/"}
V = lambda rs: [sum(r[i] for r in rs) for i in (4, 5, 6, 7)]

intl = [r for r in ROWS if r[3] != "US"]
rest0 = [r for r in ROWS if r[3] == "US"]
desk = [r for r in rest0 if r[2] == "desktop"]
rest = [r for r in rest0 if r[2] != "desktop"]
pools = defaultdict(list)
for r in rest:
    if r[5] == 0: pools[(r[1], r[2])].append(r)
burst_rows = [r for p in pools.values() if sum(x[4] for x in p) >= 50 for r in p]
clean = [r for r in rest if r not in burst_rows]
paid = [r for r in clean if r[1] == "social" and r[0] in AD_PDP]
lit_burst = [r for r in rest if r[4] >= 50 and r[5] == 0]
lit_clean = [r for r in rest if r not in lit_burst]
lit_paid = [r for r in lit_clean if r[1] == "social" and r[0] in AD_PDP]
by_ref = defaultdict(list)
for r in clean: by_ref[r[1]].append(r)

S = J("sessions.json")
day = [d for d in S["days"] if d["date"] == "2026-09-20"][0]
day.update({
    "raw": V(ROWS), "burst": V(burst_rows), "desktop": V(desk), "intl": V(intl), "clean": V(clean), "paid": V(paid),
    "ad_landing_pages": [{"path": p, "social_sessions": sum(r[4] for r in clean if r[0] == p and r[1] == "social")}
                         for p in ("/products/lamour-ultrasculpt", "/products/gymshark-black", "/products/gymshark-blue")],
    "ad_nonproduct_landings": [{"path": p, "social_sessions": sum(r[4] for r in clean if r[0] == p and r[1] == "social")}
                               for p in ("/collections/bestsellers", "/collections/gymshark-demo-leggings-womens", "/")],
    "clean_by_referrer": {k2: V(v) for k2, v in sorted(by_ref.items(), key=lambda kv: -sum(x[4] for x in kv[1]))},
    "burst_pools": [{"key": list(k2), "sessions": sum(x[4] for x in p)} for k2, p in pools.items() if sum(x[4] for x in p) >= 50],
    "literal_row_rule": {"burst": V(lit_burst), "clean": V(lit_clean), "paid": V(lit_paid)},
    "paid_rows_in_burst": V([r for r in burst_rows if r[1] == "social" and r[0] in AD_PDP]),
    "paid_incl_nonproduct_landings": V([r for r in clean if r[1] == "social" and (r[0] in AD_PDP or r[0] in AD_NONPDP)]),
    "note": ("COMPLETE DAY (re-pulled 2026-09-21; the earlier figures were a partial 6 pm EDT pull). 332 raw sessions: "
             "5 international, 59 US desktop (23 owner sessions on the L'Amour PDP with 8 cart adds, 16 homepage, 3 /cart, "
             "2 /password), no bot burst (largest zero-cart pool 27 sessions, under the 50 threshold). Clean 268. "
             "Paid 173 = L'Amour PDP social 127 mobile + 1 tablet (17 cart adds, 4 reached checkout, 3 orders), "
             "Gymshark black 25 mobile + 1 tablet, Gymshark blue 19 mobile. Ad traffic also landed on collection pages "
             "(/collections/bestsellers 35 social-mobile with 2 cart adds, gymshark-demo 14) which stay in clean but not "
             "paid: paid_incl_nonproduct_landings = 223 vs Meta's 241 landing page views (7% gap). All 3 of the day's "
             "orders came from paid sessions. ad_landing_pages counts are clean social sessions per landing page "
             "(the partial pull used utm_campaign-tagged sessions, so they are not comparable line for line).")
})
day.pop("partial_day", None)
S["checks"] = (S.get("checks") or "") if isinstance(S.get("checks"), str) else S.get("checks", {})
_msg = ("Sep 20 re-pulled as a complete store day: raw 332 (was 223 at 6 pm), clean 268, paid 173, "
         "3 completed checkouts. Same bucket rules as every other day.")
if isinstance(S["checks"], str): S["checks"] = S["checks"] + " | 2026-09-21 refresh: " + _msg
else: S["checks"]["refresh_2026_09_21"] = _msg
W("sessions.json", S)
print("sessions Sep20 raw/clean/paid:", day["raw"], day["clean"], day["paid"])
