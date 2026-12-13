import json, sys, mr_lib as M
PID = "gid://shopify/Product/7844806524979"

PUBS = """query{ publications(first:50){ nodes{ id name supportsFuturePublishing } } }"""
pubs = M.gql(PUBS)["publications"]["nodes"]
print("store publications:", len(pubs))

Q = """query($id:ID!){ product(id:$id){ title status publishedAt
     resourcePublications(first:50){ nodes{ isPublished publishDate
        publication{ id name } } } } }"""
p = M.gql(Q, {"id": PID})["product"]
print("product:", p["title"][:55], "| status:", p["status"], "| publishedAt:", p["publishedAt"])
on = {}
for rp in p["resourcePublications"]["nodes"]:
    on[rp["publication"]["id"]] = rp["isPublished"]
print()
missing = []
for pb in pubs:
    st = on.get(pb["id"])
    flag = "PUBLISHED" if st else ("not published" if st is False else "ABSENT")
    print("  %-34s %s" % (pb["name"][:34], flag))
    if not st:
        missing.append(pb)
print("\nmissing from %d channel(s):" % len(missing), [m["name"] for m in missing])
json.dump([{"id":m["id"],"name":m["name"]} for m in missing], open("channels-missing.json","w"), indent=1)
