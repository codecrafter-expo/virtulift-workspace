import json, sys, datetime, mr_lib as M

PID      = "gid://shopify/Product/7844806524979"
LOCATION = "gid://shopify/Location/75414175795"
NAME     = "UltraSculpt Scrunch - Standard $7.99 / Expedited $14.99"
APPLY    = "--apply" in sys.argv

Q = """query($id:ID!){ product(id:$id){ title
       variants(first:100){ nodes{ id deliveryProfile{ id name } } } } }"""
p  = M.gql(Q, {"id": PID})["product"]
vs = p["variants"]["nodes"]
ids = [v["id"] for v in vs]
assert len(ids) == 100, len(ids)
before = {}
for v in vs:
    n = (v["deliveryProfile"] or {}).get("name")
    before[n] = before.get(n, 0) + 1
print("product :", p["title"][:60])
print("variants:", len(ids))
print("currently in:", before)

stamp = datetime.datetime.now(datetime.UTC).strftime("%Y%m%dT%H%M%SZ")
json.dump({"productId": PID,
           "variants": [{"id": v["id"], "profile": v["deliveryProfile"]} for v in vs]},
          open("shipping-rollback-%s.json" % stamp, "w"), indent=1)
print("rollback: shipping-rollback-%s.json" % stamp)

prof = {
  "name": NAME,
  "profileLocationGroups": [{
      "locations": [LOCATION],
      "zonesToCreate": [{
          "name": "Rest of World",
          "countries": [{"restOfWorld": True}],
          "methodDefinitionsToCreate": [
            {"name": "Standard (3-5 Business Days)",  "active": True,
             "rateDefinition": {"price": {"amount": "7.99",  "currencyCode": "USD"}}},
            {"name": "Expedited (2 Business Days)",   "active": True,
             "rateDefinition": {"price": {"amount": "14.99", "currencyCode": "USD"}}},
          ],
      }],
  }],
  "variantsToAssociate": ids,
}
print("\nprofile to create:")
print(json.dumps({k: (v if k != "variantsToAssociate" else "<%d variant ids>" % len(ids))
                  for k, v in prof.items()}, indent=1))

if not APPLY:
    print("\nDRY RUN - no write. pass --apply"); raise SystemExit

MUT = """
mutation($p:DeliveryProfileInput!){
  deliveryProfileCreate(profile:$p){
    profile{ id name productVariantsCount{count} }
    userErrors{ field message }
  }
}"""
r = M.gql(MUT, {"p": prof})["deliveryProfileCreate"]
if r["userErrors"]:
    print("USER ERRORS:", json.dumps(r["userErrors"], indent=1)); raise SystemExit(1)
print("\nCREATED:", r["profile"]["id"], "|", r["profile"]["name"])
print("variants in profile:", r["profile"]["productVariantsCount"]["count"])
open("new-profile-id.txt","w").write(r["profile"]["id"])
