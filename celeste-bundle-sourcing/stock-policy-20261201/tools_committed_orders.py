# -*- coding: utf-8 -*-
"""Which unfulfilled orders are holding the last five units?"""
import json
import mr_lib
WANT = {"44938485596211", "44938488709171", "44935881916467",
        "44935882178611", "44385723744307"}
Q = """query($cur:String){ orders(first:50, after:$cur, reverse:true,
  query:"fulfillment_status:unfulfilled OR fulfillment_status:partial"){
  pageInfo{hasNextPage endCursor}
  nodes{ name createdAt displayFulfillmentStatus displayFinancialStatus cancelledAt
    lineItems(first:50){ nodes{ title quantity
      variant{ legacyResourceId } } } } } }"""
cur, hits, scanned = None, [], 0
for _ in range(10):
    d = mr_lib.gql(Q, {"cur": cur})
    for o in d["orders"]["nodes"]:
        scanned += 1
        for li in o["lineItems"]["nodes"]:
            v = (li.get("variant") or {}).get("legacyResourceId")
            if v in WANT:
                hits.append({"order": o["name"], "created": o["createdAt"][:10],
                             "fulfillment": o["displayFulfillmentStatus"],
                             "financial": o["displayFinancialStatus"],
                             "cancelled": o["cancelledAt"], "variantId": v,
                             "item": li["title"], "qty": li["quantity"]})
    if not d["orders"]["pageInfo"]["hasNextPage"]:
        break
    cur = d["orders"]["pageInfo"]["endCursor"]
print("scanned %d unfulfilled/partial orders; %d line(s) hold the five units" % (scanned, len(hits)))
for h in hits:
    print("   %-8s %s  %-11s %-10s %-15s %s"
          % (h["order"], h["created"], h["fulfillment"], h["financial"], h["variantId"], h["item"][:38]))
found = {h["variantId"] for h in hits}
print("")
print("accounted for: %d of 5; unaccounted: %s" % (len(found), sorted(WANT - found)))
