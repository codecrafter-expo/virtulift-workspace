"""Prepare reconciled inputs for build4: match Alibaba/AliExpress orders to Shopify orders, buckets, product lines.
Usage: python prep4.py <data_dir> -> writes <data_dir>/prepared.json and prints checks."""
import json, re, sys, os
from collections import defaultdict, Counter
from datetime import datetime, timedelta

D = sys.argv[1]
J = lambda f: json.load(open(os.path.join(D, f), encoding="utf-8"))
G = J("orders_gql.json")["orders"]
A = J("alibaba_orders.json")["orders"]
AE = J("aliexpress.json") if os.path.exists(os.path.join(D, "aliexpress.json")) else {"orders": []}
SC = J("shopcamp.json")
SS = J("sessions.json")
M = J("meta.json")
FIN = J("orders_final.json")["orders"] if os.path.exists(os.path.join(D, "orders_final.json")) else []
fin_by = {o["name"]: o for o in FIN}

tok = lambda s: {t for t in re.sub(r"[^a-z ]", " ", (s or "").lower()).split() if len(t) >= 3}
zip5 = lambda z: re.sub(r"\D", "", z or "")[:5]

# ---------------- Shopify orders: normalise
orders = []
for o in sorted(G, key=lambda x: x["number"]):
    sa = o.get("shippingAddress") or {}
    j = o.get("customerJourney") or {}
    lv, fv = (j.get("lastVisit") or {}), (j.get("firstVisit") or {})
    srcs = " ".join(str(x.get(k) or "") for x in (lv, fv) for k in ("source", "referrerUrl", "utm_source", "landingPage")).lower()
    ch = o.get("channel") or ""
    tags = " ".join(o.get("tags") or []).lower()
    if "trybe" in ch.lower() or (o.get("totalPrice") or 0) == 0: bucket = "UGC seeding"
    elif ch == "Shop" or "shop_campaigns" in srcs or "shop campaigns" in srcs: bucket = "Shop"
    elif re.search(r"facebook|instagram|\bfb\b|\big\b|\ban\b|meta", srcs): bucket = "Meta"
    else: bucket = "Organic & codes"
    if fin_by.get(o["name"], {}).get("bucket") in ("Meta", "Shop", "UGC seeding", "Organic & codes") and False:
        bucket = fin_by[o["name"]]["bucket"]
    refs = []
    for x in (o.get("supplier_refs") or []):
        m = re.search(r"orderId=(\d+)", x.get("value") or "") or re.search(r"(\d{13,20})", x.get("key") or "")
        if m: refs.append(m.group(1))
    lines = []
    for li in o.get("line_items") or []:
        t = li.get("title") or ""
        kind = "protection" if "shipping protection" in t.lower() else ("legging" if ("ultrasculpt" in t.lower() or (li.get("productType") or "").lower() == "leggings") else "other")
        lines.append({"title": t, "variant": li.get("variantTitle") or "", "type": li.get("productType") or "", "kind": kind,
                      "qty": li.get("currentQuantity", li.get("quantity")) or 0, "qty_ordered": li.get("quantity") or 0,
                      "net": round(li.get("net") or 0, 2)})
    pairs = sum(l["qty"] for l in lines if l["kind"] == "legging")
    other = sum(l["qty"] for l in lines if l["kind"] == "other")
    fee = o.get("processing_fees")
    gw = ",".join(o.get("paymentGatewayNames") or [])
    orders.append({
        "name": o["name"], "number": o["number"], "id": o["id"], "url": o["admin_url"], "date": o["store_date"], "created": o["createdAt"],
        "channel": ch, "bucket": bucket, "source": (lv.get("source") or fv.get("source") or ""), "landing": (lv.get("landingPage") or fv.get("landingPage") or ""),
        "ship_name": sa.get("name") or "", "ship_city": sa.get("city") or "", "ship_state": sa.get("provinceCode") or "", "ship_zip": zip5(sa.get("zip")),
        "ship_country": sa.get("countryCode") or "US", "lines": lines, "pairs": pairs, "pairs_ordered": sum(l["qty_ordered"] for l in lines if l["kind"] == "legging"),
        "other": other, "protection": sum(l["qty"] for l in lines if l["kind"] == "protection"),
        "product_net": round(o.get("net_product_sales") or 0, 2), "shipping": round(o.get("shipping_charged") or 0, 2), "tax": round(o.get("totalTax") or 0, 2),
        "refunds": round(sum((rf.get("amount") or 0) - (rf.get("refund_line_tax") or 0) for rf in (o.get("refunds") or [])), 2), "refunds_cash": round(o.get("totalRefunded") or 0, 2), "fee": fee, "gateway": gw, "fee_note": ("Actual (Shopify)" if fee is not None else ("No payment ($0)" if (o.get("totalPrice") or 0) == 0 else "Estimated (Shop Pay Installments)")),
        "codes": ", ".join(o.get("discountCodes") or []) + ("; " if o.get("discountCodes") and o.get("discountApplications") else "") + "; ".join(sorted({(d.get("title") or "") for d in (o.get("discountApplications") or []) if d.get("type") == "Automatic"})),
        "ae_refs": refs, "fulfillment": o.get("displayFulfillmentStatus") or "", "financial": o.get("displayFinancialStatus") or "",
        "test": bool(o.get("test")), "cancelled": bool(o.get("cancelledAt")), "tags": ", ".join(o.get("tags") or []),
        "items_text": " + ".join(f"{(l['variant'] or l['title'])[:24]} ×{l['qty']}" for l in lines if l["kind"] != "protection") or "(protection only)",
    })
by_name = {o["name"]: o for o in orders}

# ---------------- Alibaba matching
for a in A:
    st = a.get("ship_to") or {}; nm = st.get("name") or ""; z = zip5(st.get("zip")); at = tok(nm)
    adt = a["order_date"][:10]
    a["match"] = ""; a["how"] = ""; a["use"] = ""
    if a["status"] == "Order closed": a["use"] = "No - order closed / cancelled"
    elif "mory" in at and "keita" in at: a["use"] = "No - owner sample"
    elif (st.get("country") not in (None, "", "United States")) and not re.search(r"\buk\b", nm.lower()): a["use"] = "No - not a customer order"
    else:
        cands = []
        for o in orders:
            ot = tok(o["ship_name"]); ov = len(at & ot)
            zipok = z and o["ship_zip"] == z
            if (zipok and ov >= 1) or ov >= 2 or (zipok and not ot):
                if o["date"] <= (datetime.strptime(adt, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d"):
                    cands.append((abs(o["pairs"] - (a["qty"] if a["qty"] == a["qty"] else 0)), -o["number"], o, zipok, ov))
        if cands:
            cands.sort(key=lambda c: (c[0], c[1]))
            c = cands[0]; a["match"] = c[2]["name"]; a["how"] = "name + zip" if c[3] else "name"; a["use"] = "Yes"
        else:
            a["use"] = "No - customer order before Aug 22 window" if adt < "2026-09-01" else "No - no matching Shopify order found"
ali_by = defaultdict(list)
for a in A:
    if a["use"] == "Yes": ali_by[a["match"]].append(a)

# ---------------- AliExpress matching (by ref)
ae_by = {}
for x in AE.get("orders", []):
    ae_by[str(x.get("order_id") or x.get("ref") or "")] = x

# ---------------- Shop Campaigns billed per order
sc_billed = {m["order_name"]: m for m in SC.get("order_matches", []) if m.get("billed")}

# ---------------- summary / checks
for o in orders:
    al = ali_by.get(o["name"], [])
    o["ali_ids"] = [a["id"] for a in al]
    o["ali_cost"] = round(sum((a["total"] or 0) - (a.get("sales_tax") or 0) for a in al), 2)
    o["ali_qty"] = sum((a["qty"] if a["qty"] == a["qty"] else 0) for a in al)
    o["ali_status"] = "; ".join(sorted({a["status"] for a in al}))
    o["ali_paid"] = "; ".join(sorted({(a.get("paid_on") or "")[:10] for a in al if a.get("paid_on")}))
    aes = [x for x in AE.get("orders", []) if x.get("shopify_ref") == o["name"]]
    for x in aes:
        if x["order_id"] not in o["ae_refs"]: o["ae_refs"].append(x["order_id"])
    o["ae_ids"] = [x["order_id"] for x in aes if not x.get("cancelled")]
    o["ae_found"] = len(aes); o["ae_cost"] = round(sum(x.get("total") or 0 for x in aes if not x.get("cancelled")), 2)
    o["ae_qty"] = sum(x.get("qty") or 0 for x in aes if not x.get("cancelled"))
    o["ae_status"] = "; ".join(sorted({str(x.get("status") or "") for x in aes}))
    o["shop_spend"] = sc_billed.get(o["name"], {}).get("spend", 0) or 0
print("orders", len(orders), "| buckets", Counter(o["bucket"] for o in orders))
print("alibaba use=Yes", sum(1 for a in A if a["use"] == "Yes"), "| shopify with alibaba", len(ali_by), "| qty mismatches:",
      [(o["name"], o["pairs"], o["ali_qty"]) for o in orders if o["ali_ids"] and o["ali_qty"] != o["pairs"]])
print("unmatched alibaba:", [(a["id"][:10], a["use"], (a.get("ship_to") or {}).get("name")) for a in A if a["use"] != "Yes"])
print("no supplier order:", [(o["name"], o["date"], o["bucket"], o["pairs"], o["other"]) for o in orders if not o["ali_ids"] and not o["ae_refs"]])
print("both alibaba+aliexpress:", [(o["name"], o["ali_ids"][0][:10], o["ae_refs"]) for o in orders if o["ali_ids"] and o["ae_refs"]])
json.dump({"orders": orders, "alibaba": A, "aliexpress": AE.get("orders", []), "shopcamp": SC, "sessions": SS, "meta": M}, open(os.path.join(D, "prepared.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("wrote prepared.json")
