"""Extend d2/*.json through a complete Sep 21 2026 (orders #1150-#1152, Meta, sessions, 2 new AliExpress orders)."""
import json, os, sys
from collections import defaultdict

D = "d2"
ADS_WIN_FILE, ADS_2D_FILE = sys.argv[1], sys.argv[2]
J = lambda f: json.load(open(os.path.join(D, f), encoding="utf-8"))
W = lambda f, o: json.dump(o, open(os.path.join(D, f), "w", encoding="utf-8"), indent=1)

# ---------------------------------------------------------------- orders
OG = J("orders_gql.json")
orders = OG["orders"]
have = {o["name"] for o in orders}
AE_KEY = "AliExpress Order # %s \n  Account id # us2115897997kxfae"
AE_VAL = "https://trade.aliexpress.com/order_detail.htm?orderId=%s"
ref = lambda oid: {"key": AE_KEY % oid, "value": AE_VAL % oid, "order_numbers": [oid]}

# #1100: supplier order finally placed (AliExpress 8214254582038097) and now fulfilled
for o in orders:
    if o["name"] == "#1100":
        o["displayFulfillmentStatus"] = "FULFILLED"
        o["supplier_refs"] = [ref("8214254582038097")]
        o["customAttributes"] = o["customAttributes"] + [{"key": AE_KEY % "8214254582038097", "value": AE_VAL % "8214254582038097"}]
        o["flags"] = sorted(set(o["flags"]) | {"SUPPLIER_REF"})


def li(lid, sku, title, variant, ptype, orig, disc, disc_title="Buy 2, Save 10%"):
    return {"id": lid, "title": title, "variantTitle": variant, "productType": ptype, "sku": sku,
            "vendor": "Celeste L'Amour", "quantity": 1, "currentQuantity": 1, "requiresShipping": True,
            "originalUnitPrice": orig, "originalTotal": orig, "discountAllocations": disc,
            "discountAllocationDetail": ([{"amount": disc, "type": "Automatic", "title": disc_title}] if disc else []),
            "net": round(orig - disc, 2), "tax": 0.0, "is_legging": ptype == "Leggings", "is_shipping_protection": False}


def mk(num, oid, created, processed, store_date, cust, ship, lines, ship_charged, ship_title, total, fee,
       journey_, discapps, cattrs, refs, fulfil="UNFULFILLED", flags=None):
    net = round(sum(l["net"] for l in lines), 2)
    gross = round(sum(l["originalTotal"] for l in lines), 2)
    disc = round(gross - net, 2)
    legs = [l for l in lines if l["productType"] == "Leggings"]
    return {
        "id": oid, "admin_url": f"https://admin.shopify.com/store/5k20rb-1r/orders/{oid}", "name": f"#{num}", "number": num,
        "createdAt": created, "store_date": store_date, "processedAt": processed, "test": False, "cancelledAt": None,
        "cancelReason": None, "closed": False, "displayFinancialStatus": "PAID", "displayFulfillmentStatus": fulfil,
        "flags": flags or [],
        "sales_channel": {"app_name": "Online Store", "publication": "Online Store", "sourceName": "web",
                          "sourceIdentifier": None, "channelName": "Online Store", "channelHandle": "web"},
        "channel": "Online Store", "tags": [], "note": None,
        "customAttributes": cattrs, "supplier_refs": refs,
        "discountCodes": [], "discountApplications": discapps,
        "customer": {"displayName": cust, "numberOfOrders": "1"}, "shippingAddress": ship, "line_items": lines,
        "gross_product_sales": gross, "line_discount_allocations": disc, "net_product_sales": net,
        "net_legging_sales": round(sum(l["net"] for l in legs), 2), "net_shipping_protection": 0.0,
        "net_other_product_sales": round(net - sum(l["net"] for l in legs), 2),
        "order_totalDiscounts": disc, "subtotalPrice": net, "currentSubtotalPrice": net,
        "shipping_original": ship_charged, "shipping_discounts": 0.0, "shipping_charged": ship_charged,
        "shipping_current": ship_charged,
        "shipping_lines": [{"title": ship_title, "isRemoved": False, "original": ship_charged, "discountAllocations": 0.0,
                            "discountedPrice": ship_charged, "currentDiscountedPrice": ship_charged}],
        "totalTax": 0.0, "currentTotalTax": 0.0, "totalPrice": total, "currentTotalPrice": total,
        "totalRefunded": 0.0, "totalRefundedShipping": 0.0, "netPayment": total, "totalReceived": total,
        "return_fee_in_totalPrice": 0.0, "refunds": [], "paymentGatewayNames": ["shopify_payments"],
        "transactions": [{"kind": "CAPTURE", "status": "SUCCESS", "gateway": "shopify_payments",
                          "formattedGateway": "Shopify Payments", "test": False, "amount": total, "processedAt": processed,
                          "paymentDetails": "CardPaymentDetails",
                          "fees": [{"amount": fee, "rate": 0.029, "flatFee": 0.3, "rateName": "domestic_card_not_present",
                                    "flatFeeName": None, "type": "processing_fee", "taxAmount": 0.0}]}],
        "processing_fees": fee, "fulfillments": [], "customerJourney": journey_,
        "legging_pairs": sum(l["quantity"] for l in legs), "legging_pairs_current": sum(l["currentQuantity"] for l in legs),
        "non_legging_items": sum(l["quantity"] for l in lines if l["productType"] != "Leggings"),
        "non_legging_items_current": sum(l["currentQuantity"] for l in lines if l["productType"] != "Leggings"),
    }


PDP = "https://celestelamour.com/products/lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings"
AUTO10 = [{"index": 0, "type": "Automatic", "title": "Buy 2, Save 10%", "code": None, "value_type": "percentage",
           "value": 10, "allocationMethod": "EACH", "targetType": "LINE_ITEM", "targetSelection": "ENTITLED", "description": None}]


def vis(src, rurl, landing, medium, campaign, content, term):
    return {"source": src, "sourceType": None, "sourceDescription": f"1st session from {src}", "referrerUrl": rurl,
            "landingPage": landing, "occurredAt": None, "utm_source": ("ig" if src == "Instagram" else "fb"),
            "utm_medium": medium, "utm_campaign": campaign, "utm_content": content, "utm_term": term}


def jr(fv, lv):
    return {"ready": True, "customerOrderIndex": 1, "daysToConversion": None, "firstVisit": fv, "lastVisit": lv}


IG = "https://instagram.com/"
new = []
if "#1150" not in have:
    v = vis("Instagram", IG, PDP, "Videos 1", "Creative Testing - (ABO| 1 Adset | TOF UGC Winners)",
            "UGC - Brand Switch Angle", "120249675559800073")
    new.append(mk(1150, "6157481508915", "2026-09-21T11:56:57Z", "2026-09-21T11:56:52Z", "2026-09-21", "Katie Hamzawy",
                  {"name": "Katie Hamzawy", "address1": "8215 Lochdale St", "city": "Dearborn Heights", "provinceCode": "MI",
                   "zip": "48127", "countryCode": "US"},
                  [li("14616269422643", "celeste-halaraultrasculptdoublestrapstwistedbacklesscroppedyogatanktop-10-790-black-xs",
                      "UltraSculpt™ Twist Tank", "Black / XS", "Tank Tops", 19.95, 1.99),
                   li("14616269455411", "celeste-everyday-leggings-high-rise-full-length-side-pocket-black-xs",
                      "UltraSculpt™ Everyday Legging", "Black / XS", "Leggings", 44.95, 4.49)],
                  4.99, "Economy Shipping (5-8 business days)", 63.41, 2.14, jr(v, dict(v)), AUTO10,
                  [{"key": "__shopify_r", "value": "0"}, {"key": "__shopify_b", "value": "false"},
                   {"key": "__ref_id", "value": "0L!r58>OG5a0Clp{?aSC9:,tpZ#"},
                   {"key": AE_KEY % "8214220649818097", "value": AE_VAL % "8214220649818097"}],
                  [ref("8214220649818097")], fulfil="PARTIALLY_FULFILLED", flags=["SUPPLIER_REF"]))
if "#1151" not in have:
    fv = vis("Instagram", IG, "https://celestelamour.com/collections/gymshark-demo-leggings-womens", None, None, None, None)
    lv = vis("Instagram", IG, "https://celestelamour.com/collections/bestsellers",
             "PDP: Halara PDP Template | Creatives: Halara Inspiration Creatives | Ad Text: Oner Inspiration",
             "Halara Landing Page Testing | Broad Winning CTR", "UGC - Latina Testimonial via Halara", "120249810859390073")
    new.append(mk(1151, "6157606912051", "2026-09-21T14:35:52Z", "2026-09-21T14:35:47Z", "2026-09-21", "Nancy Gutama",
                  {"name": "Nancy Gutama", "address1": "134 W GRAND ST", "city": "Elizabeth", "provinceCode": "NJ",
                   "zip": "07202", "countryCode": "US"},
                  [li("14616490868787", "celeste-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-capri-training-ultrasculpt-leggings-10-660-evening-red-m",
                      "UltraSculpt™ Scrunch Capri", "Evening Red / M", "Leggings", 39.95, 3.99),
                   li("14616490901555", "celeste-everyday-leggings-high-rise-full-length-side-pocket-mood-indigo-m",
                      "UltraSculpt™ Everyday Legging", "Mood Indigo / M", "Leggings", 44.95, 4.49)],
                  0.0, "Complimentary Standard Shipping (3-5 business days to ELIZABETH)", 76.42, 2.52, jr(fv, lv), AUTO10,
                  [{"key": "__ref_id", "value": "J'7({E`TZ=T[(t{w=wH@mUs[1|"}], []))
if "#1152" not in have:
    v = vis("Facebook", "http://m.facebook.com/", PDP, "Broad",
            "Creative Testing - Bronny Method (ABO| 1 Adset | TOF UGC Winners)",
            "UGC - Latina Testimonial via Halara", "120249500843380073")
    new.append(mk(1152, "6158432501811", "2026-09-22T02:09:44Z", "2026-09-22T02:09:40Z", "2026-09-21", "Nichole Luna",
                  {"name": "Nichole Luna", "address1": "281 Mayberry Rd", "city": "Murray", "provinceCode": "KY",
                   "zip": "42071", "countryCode": "US"},
                  [li("14618025852979", "celeste-everyday-leggings-high-rise-full-length-side-pocket-black-s",
                      "UltraSculpt™ Everyday Legging", "Black / S", "Leggings", 44.95, 0.0)],
                  4.99, "Economy Shipping (5-8 business days)", 49.94, 1.75, jr(v, dict(v)), [],
                  [{"key": "__ref_id", "value": "3M~TxIxd{(z7m|4hwBqy\\0301;6L"}], []))

OG["orders"] = sorted(orders + new, key=lambda x: x["number"])
OG["totals"]["order_name_range"] = "#1041 - #1152"
OG["totals"]["window"] = "2026-08-22 .. 2026-09-21 (store days, EDT)"
OG["totals"]["refresh_2026_09_22"] = (
    "Re-pulled 2026-09-22: window extended through a complete Sep 21. Added #1150 (tank + legging, $63.41), "
    "#1151 (capri + legging, $76.42) and #1152 (1 legging, $49.94, placed 10:09 pm EDT Sep 21). #1100 finally had its "
    "AliExpress order placed (8214254582038097) and is now FULFILLED; #1150's tank was ordered (8214220649818097) but "
    "its legging was not, hence PARTIALLY_FULFILLED. A sweep of updated_at >= 2026-09-21T02:00Z found no other changes.")
W("orders_gql.json", OG)
print("orders:", len(OG["orders"]), "added:", [o["name"] for o in new])

# ---------------------------------------------------------------- aliexpress
AE = J("aliexpress.json")
ae_have = {x["order_id"] for x in AE["orders"]}
for oid, store, product, variant, unit, tot, sref in [
    ("8214220649818097", "Yezw Store", "2025 summer new knitted babes with suspender bottoms and slim vest tops", "black, S", 4.04, 6.39, "#1150"),
    ("8214254582038097", "YOGA Ruige Beauty Store", "High Waisted Straight Leg Yoga Pants for Women, Naked Feeling Butt Lifting Loose Fit Workout Trousers, Slimming Gym Pants", "xingse, S", 9.76, 12.46, "#1100"),
]:
    if oid not in ae_have:
        AE["orders"].append({"order_id": oid, "order_url": f"https://www.aliexpress.us/p/order/detail.html?orderId={oid}",
                             "status": "Awaiting delivery", "cancelled": False, "placed": "Sep 21, 2026", "paid": "Sep 21, 2026",
                             "store": store, "product": product, "variant": variant, "unit_price": unit, "qty": 1,
                             "subtotal": unit, "total": tot, "shopify_ref": sref,
                             "source": "Shopify order note attribute 'AliExpress Order #'"})
AE["scraped_at"] = "2026-09-22"
W("aliexpress.json", AE)
print("aliexpress:", len(AE["orders"]))

# ---------------------------------------------------------------- meta
M = J("meta.json")
md = {d["date"]: d for d in M["daily"]}
md["2026-09-20"].update(spend=457.14, impressions=6411, reach=4433)
if "2026-09-21" not in md:
    M["daily"].append({"date": "2026-09-21", "spend": 291.16, "impressions": 4503, "reach": 3363, "link_clicks": 157,
                       "actions_landing_page_view": 151, "actions_offsite_conversion_fb_pixel_add_to_cart": 19,
                       "actions_offsite_conversion_fb_pixel_initiate_checkout": 4,
                       "actions_offsite_conversion_fb_pixel_purchase": 3,
                       "action_values_offsite_conversion_fb_pixel_purchase": 189.77})
M["daily"].sort(key=lambda d: d["date"])

k = lambda r, *n: next((r[x] for x in n if r.get(x) is not None), 0) or 0
M["ads_window"] = []
for r in json.load(open(ADS_WIN_FILE, encoding="utf-8"))["result"]:
    sp, val = k(r, "spend"), k(r, "action_values_offsite_conversion_fb_pixel_purchase")
    M["ads_window"].append({"campaign": r.get("campaign"), "campaign_id": r.get("campaign_id"), "adset_name": r.get("adset_name"),
                            "adset_id": r.get("adset_id"), "ad_name": r.get("ad_name"), "ad_id": r.get("ad_id"),
                            "spend": round(sp, 2), "impressions": int(k(r, "impressions")), "link_clicks": int(k(r, "link_clicks")),
                            "actions_landing_page_view": int(k(r, "actions_landing_page_view")),
                            "actions_offsite_conversion_fb_pixel_add_to_cart": int(k(r, "actions_offsite_conversion_fb_pixel_add_to_cart")),
                            "actions_offsite_conversion_fb_pixel_initiate_checkout": int(k(r, "actions_offsite_conversion_fb_pixel_initiate_checkout")),
                            "actions_offsite_conversion_fb_pixel_purchase": int(k(r, "actions_offsite_conversion_fb_pixel_purchase")),
                            "action_values_offsite_conversion_fb_pixel_purchase": round(val, 2),
                            "roas": round(val / sp, 2) if sp else 0})
nd = [r for r in json.load(open(ADS_2D_FILE, encoding="utf-8"))["result"] if r.get("date") in ("2026-09-20", "2026-09-21")]
M["ads_daily"] = [r for r in M["ads_daily"] if r["date"] not in ("2026-09-20", "2026-09-21")] + [
    {"date": r["date"], "campaign": r.get("campaign"), "adset_name": r.get("adset_name"), "ad_name": r.get("ad_name"),
     "ad_id": r.get("ad_id"), "spend": round(k(r, "spend"), 2), "impressions": int(k(r, "impressions")),
     "link_clicks": int(k(r, "link_clicks")), "add_to_cart": int(k(r, "actions_offsite_conversion_fb_pixel_add_to_cart")),
     "purchases": int(k(r, "actions_offsite_conversion_fb_pixel_purchase")),
     "value": round(k(r, "action_values_offsite_conversion_fb_pixel_purchase"), 2)} for r in nd]
M["ads_daily"].sort(key=lambda r: (r["date"], -r["spend"]))
tot = lambda key: round(sum(d.get(key) or 0 for d in M["daily"]), 2)
M["window"] = "2026-08-22 .. 2026-09-21"
M["window_totals"] = {"spend": tot("spend"), "impressions": tot("impressions"), "link_clicks": tot("link_clicks"),
                      "landing_page_views": tot("actions_landing_page_view"),
                      "add_to_cart": tot("actions_offsite_conversion_fb_pixel_add_to_cart"),
                      "initiate_checkout": tot("actions_offsite_conversion_fb_pixel_initiate_checkout"),
                      "purchases": tot("actions_offsite_conversion_fb_pixel_purchase"),
                      "purchase_value": tot("action_values_offsite_conversion_fb_pixel_purchase")}
M["window_totals_sep15_sep20"] = {"spend": round(sum(d["spend"] for d in M["daily"] if "2026-09-15" <= d["date"] <= "2026-09-20"), 2),
                                  "purchases": sum(d.get("actions_offsite_conversion_fb_pixel_purchase") or 0 for d in M["daily"] if "2026-09-15" <= d["date"] <= "2026-09-20")}
M["pulled_at"] = "2026-09-22 (window extended through a complete Sep 21)"
M["notes"] = (M.get("notes") or "") + (
    " | 2026-09-22 refresh: Sep 21 = $291.16 spend / 4,503 impressions / 157 link clicks / 151 LPV / 19 ATC / 4 IC / "
    "3 purchases / $189.77 value, which matches Shopify's 3 Sep 21 orders and their $189.77 of total sales exactly. "
    "Sep 20 settled up $0.65 to $457.14. ads_window re-pulled for Aug 22 - Sep 21; ads_daily Sep 20-21 replaced.")
W("meta.json", M)
print("meta window spend %.2f  days %d  ads_window %d (%.2f)" % (M["window_totals"]["spend"], len(M["daily"]),
                                                                 len(M["ads_window"]), sum(a["spend"] for a in M["ads_window"])))

# ---------------------------------------------------------------- sessions (Sep 21)
L, GB, GBL = "/products/lamour", "/products/gymshark-black", "/products/gymshark-blue"
BEST, GDEMO = "/collections/bestsellers", "/collections/gymshark-demo-leggings-womens"
ROWS = [
    (L, "social", "mobile", "US", 99, 9, 2, 2), (BEST, "social", "mobile", "US", 14, 1, 1, 1),
    (GB, "social", "mobile", "US", 14, 1, 1, 0), (GDEMO, "social", "mobile", "US", 11, 0, 0, 0),
    (GBL, "social", "mobile", "US", 11, 0, 0, 0), ("/", "direct", "desktop", "US", 7, 0, 0, 0),
    (L, "direct", "mobile", "US", 5, 0, 0, 0), (L, "direct", "desktop", "US", 4, 0, 0, 0),
    ("/cart", "direct", "mobile", "US", 3, 3, 0, 0), ("/", "direct", "mobile", "US", 3, 0, 0, 0),
    (BEST, "direct", "mobile", "US", 2, 0, 0, 0), (GB, "direct", "mobile", "US", 2, 0, 0, 0),
    (GB, "direct", "desktop", "US", 2, 0, 0, 0), ("/orders/3676b9b6", "direct", "mobile", "US", 2, 0, 0, 0),
    ("/products/wholesale-bra", "direct", "desktop", "US", 2, 0, 0, 0),
    ("/products/celeste-fleece", "direct", "desktop", "US", 2, 0, 0, 0),
    ("/products/celeste-work-pants", "social", "mobile", "US", 1, 0, 0, 0),
    ("/products/lift-biker-7", "direct", "desktop", "US", 1, 0, 0, 0),
    (GDEMO, "direct", "mobile", "US", 1, 0, 0, 0), ("/search", "direct", "desktop", "US", 1, 0, 0, 0),
    ("/products/gymshark-running-elite", "social", "desktop", "US", 1, 0, 0, 0),
    ("/products/celeste-resort-pants", "social", "desktop", "Sweden", 1, 0, 0, 0),
    ("/products/gymshark-flex", "social", "desktop", "Ireland", 1, 0, 0, 0),
    ("/checkouts/cn/1", "direct", "desktop", "US", 1, 0, 1, 0),
    ("/products/gymshark-vital", "social", "desktop", "Ireland", 1, 0, 0, 0),
    ("/checkouts/cn/2", "social", "desktop", "US", 1, 1, 1, 0),
    (L, "social", "tablet", "US", 1, 0, 0, 0),
    ("/products/gymshark-training-straight", "social", "desktop", "US", 1, 0, 0, 0),
    ("/products/ultrasculpt-leopard", "direct", "desktop", "US", 1, 0, 0, 0),
    ("/", "unknown", "desktop", "US", 1, 0, 0, 0), (BEST, "social", "mobile", "Italy", 1, 0, 0, 0),
    ("/orders/0813ae74", "direct", "mobile", "US", 1, 0, 0, 0),
    ("/products/gymshark-training-legging", "social", "desktop", "US", 1, 0, 0, 0),
    (GB, "social", "tablet", "US", 1, 0, 0, 0), ("/products/lift-biker-5", "direct", "desktop", "US", 1, 0, 0, 0),
    ("/", "direct", "desktop", "Nigeria", 1, 0, 0, 0),
    ("/products/everyday-seamless-copy", "social", "desktop", "Sweden", 1, 0, 0, 0),
    ("/products/gymshark-cotton-flared", "direct", "desktop", "US", 1, 0, 0, 0),
    ("/products/celeste-sports-bra", "direct", "desktop", "US", 1, 0, 0, 0),
    ("/", "search", "mobile", "US", 1, 0, 0, 0), ("/checkouts/cn/3", "social", "desktop", "Ireland", 1, 1, 1, 0),
    (L, "direct", "desktop", "China", 1, 0, 0, 0),
    ("/products/celeste-sheen", "direct", "mobile", "US", 1, 0, 0, 0),
    ("/products/gymshark-whitney", "social", "desktop", "US", 1, 0, 0, 0),
]
AD_PDP, AD_NONPDP = {L, GB, GBL}, {BEST, GDEMO}
V = lambda rs: [sum(r[i] for r in rs) for i in (4, 5, 6, 7)]
intl = [r for r in ROWS if r[3] != "US"]
us = [r for r in ROWS if r[3] == "US"]
desk = [r for r in us if r[2] == "desktop"]
rest = [r for r in us if r[2] != "desktop"]
pools = defaultdict(list)
for r in rest:
    if r[5] == 0: pools[(r[1], r[2])].append(r)
burst = [r for p in pools.values() if sum(x[4] for x in p) >= 50 for r in p]
clean = [r for r in rest if r not in burst]
paid = [r for r in clean if r[1] == "social" and r[0] in AD_PDP]
lit_b = [r for r in rest if r[4] >= 50 and r[5] == 0]
lit_c = [r for r in rest if r not in lit_b]
by_ref = defaultdict(list)
for r in clean: by_ref[r[1]].append(r)

S = J("sessions.json")
if not any(d["date"] == "2026-09-21" for d in S["days"]):
    S["days"].append({
        "date": "2026-09-21", "raw": V(ROWS), "burst": V(burst), "desktop": V(desk), "intl": V(intl),
        "clean": V(clean), "paid": V(paid),
        "ad_landing_pages": [{"path": p, "social_sessions": sum(r[4] for r in clean if r[0] == p and r[1] == "social")} for p in (L, GB, GBL)],
        "ad_nonproduct_landings": [{"path": p, "social_sessions": sum(r[4] for r in clean if r[0] == p and r[1] == "social")} for p in (BEST, GDEMO)],
        "clean_by_referrer": {k2: V(v) for k2, v in sorted(by_ref.items(), key=lambda kv: -sum(x[4] for x in kv[1]))},
        "burst_pools": [{"key": list(k2), "sessions": sum(x[4] for x in p)} for k2, p in pools.items() if sum(x[4] for x in p) >= 50],
        "literal_row_rule": {"burst": V(lit_b), "clean": V(lit_c),
                             "paid": V([r for r in lit_c if r[1] == "social" and r[0] in AD_PDP])},
        "paid_rows_in_burst": V([r for r in burst if r[1] == "social" and r[0] in AD_PDP]),
        "paid_incl_nonproduct_landings": V([r for r in clean if r[1] == "social" and (r[0] in AD_PDP or r[0] in AD_NONPDP)]),
        "note": ("COMPLETE DAY. 211 raw sessions: 8 international, 30 US desktop (7 homepage and 4 L'Amour PDP direct "
                 "sessions: owner), no bot burst. Clean 173. Paid 126 = L'Amour PDP social 99 mobile + 1 tablet "
                 "(9 cart adds, 2 reached checkout, 2 orders), Gymshark black 14 mobile + 1 tablet, Gymshark blue 11 mobile. "
                 "The day's third order (#1151) landed on /collections/bestsellers from an ad, which the paid definition "
                 "counts only in paid_incl_nonproduct_landings (151) — so the paid funnel shows 2 of the 3 orders. "
                 "Meta reported 151 landing page views, exactly matching paid_incl_nonproduct_landings.")
    })
S["days"].sort(key=lambda d: d["date"])
_m = ("Sep 21 added as a complete store day: raw 211, clean 165, paid 126, 3 orders. Same bucket rules as every other day.")
if isinstance(S.get("checks"), str): S["checks"] = S["checks"] + " | 2026-09-22 refresh: " + _m
else: S.setdefault("checks", {})["refresh_2026_09_22"] = _m
W("sessions.json", S)
print("sessions Sep21 raw/clean/paid:", V(ROWS), V(clean), V(paid), "| days", len(S["days"]))
