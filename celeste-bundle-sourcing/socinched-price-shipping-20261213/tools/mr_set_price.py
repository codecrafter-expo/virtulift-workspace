import json, sys, time, datetime, mr_lib as M

PID   = "gid://shopify/Product/7844806524979"
NEW   = "15.70"
APPLY = "--apply" in sys.argv

Q = """query($id:ID!){ product(id:$id){ title
        variants(first:100){ nodes{ id title price compareAtPrice } } } }"""
p  = M.gql(Q, {"id": PID})["product"]
vs = p["variants"]["nodes"]
print("product :", p["title"][:60])
print("variants:", len(vs))
assert len(vs) == 100, "expected 100 variants"

stamp = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
roll  = "price-rollback-socinched-%s.json" % stamp
json.dump([{"id":v["id"],"price":v["price"],"compareAtPrice":v["compareAtPrice"]} for v in vs],
          open(roll,"w"), indent=1)
print("rollback:", roll)

already = [v for v in vs if v["price"] == NEW]
todo    = [v for v in vs if v["price"] != NEW]
print("already at %s: %d | to change: %d" % (NEW, len(already), len(todo)))
print("from prices:", sorted(set(v["price"] for v in todo)))
print("compare-at left untouched:", sorted(set(str(v["compareAtPrice"]) for v in vs)))

if not APPLY:
    print("\nDRY RUN - no write. pass --apply")
    raise SystemExit

MUT = """
mutation($pid:ID!,$vars:[ProductVariantsBulkInput!]!){
  productVariantsBulkUpdate(productId:$pid, variants:$vars){
    productVariants{ id price }
    userErrors{ field message }
  }
}"""
errs = 0; done = 0
for i in range(0, len(todo), 25):
    chunk = [{"id": v["id"], "price": NEW} for v in todo[i:i+25]]
    r = M.gql(MUT, {"pid": PID, "vars": chunk})["productVariantsBulkUpdate"]
    ue = r["userErrors"]
    if ue:
        errs += len(ue); print("  ERRORS:", ue[:3])
    done += len(r["productVariants"] or [])
    print("  batch %d: updated %d" % (i//25+1, len(r["productVariants"] or [])))
    time.sleep(0.4)
print("\nupdated %d variants, %d errors" % (done, errs))
