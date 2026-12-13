import json, mr_lib as M

MUT = """
mutation($in:DraftOrderInput!){
  draftOrderCalculate(input:$in){
    calculatedDraftOrder{
      subtotalPrice
      availableShippingRates{ handle title price{amount currencyCode} }
      lineItems{ title quantity originalUnitPrice{amount} }
    }
    userErrors{ field message }
  }
}"""
ADDR = {"address1":"350 5th Ave","city":"New York","provinceCode":"NY",
        "countryCode":"US","zip":"10118","firstName":"QA","lastName":"Bot"}

def check(label, variant_ids):
    inp = {"lineItems":[{"variantId":v,"quantity":1} for v in variant_ids],
           "shippingAddress":ADDR}
    r = M.gql(MUT, {"in": inp})["draftOrderCalculate"]
    if r["userErrors"]:
        print(label, "ERRORS:", r["userErrors"]); return
    c = r["calculatedDraftOrder"]
    print("==", label)
    for li in c["lineItems"]:
        print("    line:", li["title"][:45], "x", li["quantity"], "@", li["originalUnitPrice"]["amount"])
    print("    subtotal:", c["subtotalPrice"])
    rates = c["availableShippingRates"] or []
    if not rates:
        print("    !! NO SHIPPING RATES")
    for s in rates:
        print("    rate:", s["title"], "->", s["price"]["amount"], s["price"]["currencyCode"])
    print()

# target product variant (Carbon / XS)
TARGET = "gid://shopify/ProductVariant/44369658019891"
check("TARGET product alone (expect 7.99 + 14.99)", [TARGET])

# a different active legging, to prove the rates did not leak
Q = """query{ products(first:6, query:"status:active"){ nodes{ id title
        variants(first:1){ nodes{ id deliveryProfile{ name } } } } } }"""
for p in M.gql(Q)["products"]["nodes"]:
    v = p["variants"]["nodes"][0]
    if v["id"] == TARGET: continue
    prof = (v["deliveryProfile"] or {}).get("name")
    check("OTHER: %s [profile: %s]" % (p["title"][:40], prof), [v["id"]])
    break

# mixed cart
Q2 = """query{ products(first:6, query:"status:active"){ nodes{ id title variants(first:1){nodes{id}} } } }"""
others = [p["variants"]["nodes"][0]["id"] for p in M.gql(Q2)["products"]["nodes"]
          if p["variants"]["nodes"][0]["id"] != TARGET]
if others:
    check("MIXED: target + one other", [TARGET, others[0]])
