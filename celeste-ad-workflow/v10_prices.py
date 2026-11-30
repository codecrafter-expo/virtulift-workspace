"""What does the v10 page actually charge? Read the live automatic discounts
rather than trusting a number typed into a brief - ad copy that quotes a price
the page does not honour is the worst kind of error to ship at scale.
"""
import json
import time
from pathlib import Path

import requests

ROOT = Path(r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline")
env = {}
for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
SHOP = env["SHOPIFY_SHOP"].replace("https://", "").replace("/", "")
URL = f"https://{SHOP}/admin/api/{env.get('SHOPIFY_API_VERSION','2024-10')}/graphql.json"
H = {"X-Shopify-Access-Token": env["SHOPIFY_ADMIN_TOKEN"],
     "Content-Type": "application/json"}


def sa(x):
    return str(x).encode("ascii", "replace").decode("ascii")


def gql(q, v=None):
    last = None
    for a in range(6):
        r = requests.post(URL, headers=H, json={"query": q,
                                                "variables": v or {}},
                          timeout=120)
        j = r.json()
        if "errors" not in j and j.get("data") is not None:
            return j["data"]
        last = j
        if "THROTTLED" in json.dumps(j)[:300]:
            time.sleep(8 * (a + 1))
            continue
        break
    raise RuntimeError("GQL: " + json.dumps(last)[:400])


# paginate: a first:20 has hidden a live discount on this store before
Q = """
query($c: String) {
  discountNodes(first: 50, after: $c) {
    pageInfo { hasNextPage endCursor }
    edges { node { id discount {
      __typename
      ... on DiscountAutomaticBasic { title status startsAt endsAt }
      ... on DiscountAutomaticBxgy { title status startsAt endsAt }
      ... on DiscountAutomaticApp  { title status startsAt endsAt }
      ... on DiscountCodeBasic { title status }
      ... on DiscountCodeBxgy  { title status }
      ... on DiscountCodeApp   { title status }
    } } }
  }
}
"""
nodes, cur = [], None
while True:
    d = gql(Q, {"c": cur})["discountNodes"]
    nodes += [e["node"] for e in d["edges"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

print(f"{len(nodes)} discount nodes\n")
print("ACTIVE DISCOUNTS")
for n in nodes:
    d = n.get("discount") or {}
    if d.get("status") != "ACTIVE":
        continue
    print(f"  {d.get('__typename'):<26} {sa(d.get('title'))}")

print("\nV10 / LADDER-RELATED (any status)")
for n in nodes:
    d = n.get("discount") or {}
    t = (d.get("title") or "").lower()
    if any(k in t for k in ("v10", "b1g1", "b2g2", "b3g3", "64", "99", "129",
                            "get 1 free", "get 2 free", "get 3 free",
                            "bundle", "tier")):
        print(f"  {d.get('status'):<10} {d.get('__typename'):<26} "
              f"{sa(d.get('title'))}   id {n['id'].split('/')[-1]}")

print("\nV10 PRODUCT + VARIANT PRICES")
QP = """
{
  productByHandle(handle: "ultrasculpt-high-waisted-tummy-control-leggings-v10-0") {
    title status handle
    variants(first: 12) { edges { node { title price } } }
    metafields(first: 30) { edges { node { namespace key value } } }
  }
}
"""
p = gql(QP)["productByHandle"]
if not p:
    print("  product NOT FOUND by that handle")
else:
    print(f"  {sa(p['title'])}  [{p['status']}]")
    seen = set()
    for e in p["variants"]["edges"]:
        pr = e["node"]["price"]
        if pr not in seen:
            seen.add(pr)
            print(f"    variant price ${pr}")
    for e in p["metafields"]["edges"]:
        n = e["node"]
        if any(k in (n["key"] + n["namespace"]).lower()
               for k in ("offer", "tier", "bundle", "price", "pack")):
            print(f"    metafield {n['namespace']}.{n['key']} = "
                  f"{sa(n['value'])[:260]}")
