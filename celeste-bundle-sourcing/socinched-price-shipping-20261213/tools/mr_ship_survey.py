import json, mr_lib as M

# how many variants really?
C = """query($id:ID!){ product(id:$id){ title variantsCount{count} } }"""
d = M.gql(C, {"id":"gid://shopify/Product/7844806524979"})
print("variantsCount:", d["product"]["variantsCount"]["count"])
print()

Q = """
query{
  deliveryProfiles(first:20){
    nodes{
      id name default
      productVariantsCount{count}
      profileLocationGroups{
        locationGroup{ id locations(first:10){ nodes{ id name } } }
        locationGroupZones(first:20){
          nodes{
            zone{ id name countries{ code{countryCode} name } }
            methodDefinitions(first:20){
              nodes{ id name active
                     rateProvider{ __typename ... on DeliveryRateDefinition { id price{amount currencyCode} } }
                     methodConditions{ field operator conditionCriteria{
                        __typename ... on MoneyV2 {amount currencyCode} ... on Weight {value unit} } } }
            }
          }
        }
      }
    }
  }
}"""
d = M.gql(Q)
profs = d["deliveryProfiles"]["nodes"]
print("profiles:", len(profs))
for p in profs:
    print("="*70)
    print(p["name"], "| default:", p["default"], "| variants:", p["productVariantsCount"]["count"])
    print("  ", p["id"])
    for lg in p["profileLocationGroups"]:
        locs = ", ".join(l["name"] for l in lg["locationGroup"]["locations"]["nodes"])
        print("   locations:", locs)
        for z in lg["locationGroupZones"]["nodes"]:
            cz = z["zone"]
            cc = ", ".join(str((c.get("code") or {}).get("countryCode") or c.get("name") or "?") for c in (cz["countries"] or []))
            print("   zone:", cz["name"], "[", cc, "]")
            for m in z["methodDefinitions"]["nodes"]:
                rp = m["rateProvider"]
                price = rp.get("price",{}).get("amount") if rp.get("__typename")=="DeliveryRateDefinition" else rp.get("__typename")
                conds = [(c["field"], c["operator"], c["conditionCriteria"]) for c in m["methodConditions"]]
                print("      -", m["name"], "| active:", m["active"], "| price:", price, "| cond:", conds)
json.dump(d, open("delivery-profiles-before.json","w"), indent=1)
