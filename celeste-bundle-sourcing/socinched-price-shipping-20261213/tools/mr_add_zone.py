import json, mr_lib as M
PROF     = "gid://shopify/DeliveryProfile/98493464627"
LOCATION = "gid://shopify/Location/75414175795"

MUT = """
mutation($id:ID!,$p:DeliveryProfileInput!){
  deliveryProfileUpdate(id:$id, profile:$p){
    profile{ id name
      profileLocationGroups{
        locationGroup{ id locations(first:5){nodes{name}} }
        locationGroupZones(first:10){ nodes{
          zone{ id name countries{ code{countryCode restOfWorld} } }
          methodDefinitions(first:10){ nodes{ id name active
            rateProvider{ ... on DeliveryRateDefinition { price{amount currencyCode} } } } } } }
      }
    }
    userErrors{ field message }
  }
}"""
payload = {
  "locationGroupsToCreate": [{
     "locations": [LOCATION],
     "zonesToCreate": [{
        "name": "Rest of World",
        "countries": [{"restOfWorld": True}],
        "methodDefinitionsToCreate": [
          {"name": "Standard (3-5 Business Days)", "active": True,
           "rateDefinition": {"price": {"amount": "7.99",  "currencyCode": "USD"}}},
          {"name": "Expedited (2 Business Days)",  "active": True,
           "rateDefinition": {"price": {"amount": "14.99", "currencyCode": "USD"}}},
        ],
     }],
  }],
}
r = M.gql(MUT, {"id": PROF, "p": payload})["deliveryProfileUpdate"]
if r["userErrors"]:
    print("USER ERRORS:", json.dumps(r["userErrors"], indent=1)); raise SystemExit(1)
pr = r["profile"]
print("profile:", pr["name"])
for lg in pr["profileLocationGroups"]:
    print(" locations:", [l["name"] for l in lg["locationGroup"]["locations"]["nodes"]])
    for z in lg["locationGroupZones"]["nodes"]:
        print("  zone:", z["zone"]["name"], z["zone"]["countries"])
        for m in z["methodDefinitions"]["nodes"]:
            print("    -", m["name"], "| active:", m["active"],
                  "| price:", (m["rateProvider"] or {}).get("price",{}).get("amount"))
