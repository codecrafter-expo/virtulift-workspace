"""Build the open-fulfillment work queue for the Amazon/AutoDS sourcing run.
Reads the Shopify Admin API (token via celeste-pdp-rebuild/tools/shopify_api.py, never printed).
Writes queue.csv (one row per unfulfilled line) and queue.md (paste-ready table, no customer PII).
Usage: python build_queue.py
"""
import sys, csv, re, html, datetime as dt
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

OUT = r"C:\Users\keita\OneDrive\Desktop\celeste-fulfillment-queue"
NOW = dt.datetime.now(dt.timezone.utc)
Q = """query($c:String){ orders(first:50, after:$c, sortKey:CREATED_AT,
  query:"status:open AND (fulfillment_status:unfulfilled OR fulfillment_status:partial OR fulfillment_status:on_hold) AND -financial_status:refunded AND -financial_status:voided") {
  pageInfo{hasNextPage endCursor}
  nodes{ name createdAt test cancelledAt displayFinancialStatus displayFulfillmentStatus tags note
    app{name} customAttributes{key value}
    shippingAddress{provinceCode countryCodeV2}
    currentTotalPriceSet{shopMoney{amount}}
    fulfillmentOrders(first:10){nodes{status fulfillmentHolds{reason reasonNotes}
      lineItems(first:30){nodes{remainingQuantity lineItem{name sku vendor requiresShipping
        originalUnitPriceSet{shopMoney{amount}} discountedUnitPriceSet{shopMoney{amount}}
        variant{title} product{handle productType onlineStoreUrl descriptionHtml}}}}}}
    events(first:25, reverse:true){nodes{message}}
  } } }"""

def features(desc):
    t = html.unescape(re.sub(r"<[^>]+>", " ", desc or ""))
    t = re.sub(r"\s+", " ", t).strip()
    keys = re.findall(r"(built[- ]in bra|removable pads?|padded|high[- ]waist(?:ed)?|scrunch|seamless|pockets?|squat[- ]proof|tummy control|flare[d]?|wide[- ]leg|cropped|racerback|twist|halter|ribbed|maxi|v[- ]back|cross[- ]?back)", t, re.I)
    seen = []
    for k in keys:
        k = k.lower()
        if k not in seen: seen.append(k)
    return ", ".join(seen[:6])

rows, c = [], None
while True:
    d = gql(Q, {"c": c})["orders"]
    for o in d["nodes"]:
        if o["test"] or o["cancelledAt"]:
            continue
        ch = (o["app"] or {}).get("name") or "?"
        ev = " ".join(e["message"] for e in o["events"]["nodes"])
        attrs = {a["key"]: a["value"] for a in o["customAttributes"]}
        already = []
        if re.search(r"DSers", ev): already.append("DSers touched")
        if re.search(r"AutoDS", ev): already.append("AutoDS touched")
        if any(re.search(r"aliexpress|order #", k, re.I) for k in attrs): already.append("supplier order attr")
        days = (NOW - dt.datetime.fromisoformat(o["createdAt"].replace("Z", "+00:00"))).days
        for fo in o["fulfillmentOrders"]["nodes"]:
            if fo["status"] in ("CLOSED", "CANCELLED", "INCOMPLETE"):
                continue
            hold = "; ".join(h["reasonNotes"] or h["reason"] for h in fo["fulfillmentHolds"])
            for li in fo["lineItems"]["nodes"]:
                L = li["lineItem"]
                if li["remainingQuantity"] <= 0 or not L["requiresShipping"]:
                    continue
                p = L["product"] or {}
                vendor = L["vendor"] or ""
                paid = float(L["discountedUnitPriceSet"]["shopMoney"]["amount"])
                order_total = float(o["currentTotalPriceSet"]["shopMoney"]["amount"])
                if ch == "Shop": prio = 1
                elif order_total > 0: prio = 2
                else: prio = 3
                flag = []
                if re.search(r"gymshark|lululemon|alo|nike|adidas|vuori|halara", vendor + " " + L["name"], re.I):
                    flag.append("THIRD-PARTY BRAND - do not substitute; refund or source genuine")
                if "protection" in L["name"].lower():
                    continue
                rows.append({
                    "priority": prio, "order": o["name"], "days_waiting": days, "channel": ch,
                    "ship_to": f'{(o["shippingAddress"] or {}).get("provinceCode","")}-{(o["shippingAddress"] or {}).get("countryCodeV2","")}',
                    "status": fo["status"], "hold": hold, "qty": li["remainingQuantity"],
                    # full line name keeps colour/size even when the variant was since deleted
                    "item": L["name"].replace("\u2122", "").replace("\ufffd", "").strip(),
                    "variant": L["variant"]["title"] if L["variant"] else "(variant deleted)", "vendor": vendor,
                    "paid_unit": f"{paid:.2f}", "features": features(p.get("descriptionHtml")),
                    "url": p.get("onlineStoreUrl") or (f'https://celestelamour.com/products/{p.get("handle")}' if p.get("handle") else ""),
                    "already": ", ".join(already), "flag": "; ".join(flag),
                })
    if not d["pageInfo"]["hasNextPage"]:
        break
    c = d["pageInfo"]["endCursor"]

rows.sort(key=lambda r: (r["priority"], -r["days_waiting"], r["order"]))
cols = list(rows[0].keys()) if rows else []
with open(OUT + r"\queue.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
P = {1: "P1 Shop", 2: "P2 paid", 3: "P3 $0 sample"}
with open(OUT + r"\queue.md", "w", encoding="utf-8") as f:
    f.write(f"Open fulfillment queue - generated {NOW:%Y-%m-%d %H:%M} UTC - {len({r['order'] for r in rows})} orders / {sum(r['qty'] for r in rows)} units\n\n")
    f.write("| # | Pri | Order | Days | Item (colour / size) | Qty | Paid/unit | Must match | Ship to | Notes |\n|---|---|---|---|---|---|---|---|---|---|\n")
    for i, r in enumerate(rows, 1):
        notes = "; ".join(x for x in (r["flag"], r["hold"], r["already"]) if x)
        f.write(f"| {i} | {P[r['priority']]} | {r['order']} | {r['days_waiting']} | {r['item'][:90]} | {r['qty']} | ${r['paid_unit']} | {r['features'] or '-'} | {r['ship_to']} | {notes or '-'} |\n")
print(len(rows), "lines,", len({r['order'] for r in rows}), "orders,", sum(r['qty'] for r in rows), "units")
from collections import Counter
print(Counter(P[r["priority"]] for r in rows))
print("flagged brand lines:", sum(1 for r in rows if r["flag"]), "| already-touched lines:", sum(1 for r in rows if r["already"]))

# ---- sourcing list: one Amazon search per unique item (product + colour + size), mapped back to orders
groups = {}
for r in rows:
    if r["flag"]:
        continue
    k = r["item"]
    g = groups.setdefault(k, {"units": 0, "orders": [], "features": r["features"], "pri": r["priority"], "url": r["url"], "touched": False})
    g["units"] += r["qty"]
    g["orders"].append(f'{r["order"]}x{r["qty"]}')
    g["pri"] = min(g["pri"], r["priority"])
    g["touched"] = g["touched"] or bool(r["already"])
glist = sorted(groups.items(), key=lambda kv: (kv[1]["pri"], -kv[1]["units"], kv[0]))
with open(OUT + r"\sourcing_list.md", "w", encoding="utf-8") as f:
    f.write(f"SOURCING LIST - {len(glist)} unique items / {sum(g['units'] for _, g in glist)} units (third-party-brand lines excluded)\n\n")
    f.write("| S# | Pri | Item to source (product - colour / size) | Units | Must match | Orders served | My listing |\n|---|---|---|---|---|---|---|\n")
    for i, (k, g) in enumerate(glist, 1):
        f.write(f"| S{i} | {P[g['pri']]} | {k} | {g['units']} | {g['features'] or '-'} | {', '.join(g['orders'])}{' (AutoDS previously failed)' if g['touched'] else ''} | {g['url']} |\n")
print("unique items to source:", len(glist))
