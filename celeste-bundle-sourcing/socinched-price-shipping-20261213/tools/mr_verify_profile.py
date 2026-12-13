import json, mr_lib as M
PROF = "gid://shopify/DeliveryProfile/98493464627"
PID  = "gid://shopify/Product/7844806524979"

Q = """
query($id:ID!,$cur:String){
  deliveryProfile(id:$id){
    name default productVariantsCount{count}
    profileItems(first:50, after:$cur){
      pageInfo{ hasNextPage endCursor }
      nodes{ product{ id title status } variants(first:100){ nodes{ id } } }
    }
    profileLocationGroups{
      locationGroupZones(first:5){ nodes{
        zone{ name countries{ code{countryCode restOfWorld} } }
        methodDefinitions(first:10){ nodes{ name active
          rateProvider{ ... on DeliveryRateDefinition { price{amount currencyCode} } } } } } }
    }
  }
}"""
cur, prods, nvar = None, [], 0
while True:
    d = M.gql(Q, {"id": PROF, "cur": cur})["deliveryProfile"]
    pi = d["profileItems"]
    for n in pi["nodes"]:
        prods.append((n["product"]["id"], n["product"]["title"], n["product"]["status"]))
        nvar += len(n["variants"]["nodes"])
    if not pi["pageInfo"]["hasNextPage"]: break
    cur = pi["pageInfo"]["endCursor"]

print("profile :", d["name"])
print("default :", d["default"], "(must be False)")
print("variantsCount:", d["productVariantsCount"]["count"])
print("products in profile:", len(prods))
for pid, t, st in prods:
    mark = "OK  " if pid == PID else "FOREIGN >>"
    print("  ", mark, pid.split("/")[-1], t[:55], st)
print("variants walked:", nvar)
print()
for lg in d["profileLocationGroups"]:
    for z in lg["locationGroupZones"]["nodes"]:
        print("zone:", z["zone"]["name"], z["zone"]["countries"])
        for m in z["methodDefinitions"]["nodes"]:
            rp = m["rateProvider"] or {}
            print("   -", m["name"], "| active:", m["active"], "| price:", (rp.get("price") or {}).get("amount"))

ok = len(prods)==1 and prods[0][0]==PID and nvar==100
print("\nPRODUCT-ONLY:", "PASS" if ok else "FAIL")
