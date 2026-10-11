"""Ground truth: every automatic discount node + which collections/products it targets."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")

Q = """
query($cursor: String){
  automaticDiscountNodes(first: 50, after: $cursor){
    pageInfo{ hasNextPage endCursor }
    nodes{
      id
      automaticDiscount{
        __typename
        ... on DiscountAutomaticBasic{
          title status startsAt endsAt
          minimumRequirement{ __typename ... on DiscountMinimumQuantity{ greaterThanOrEqualToQuantity } ... on DiscountMinimumSubtotal{ greaterThanOrEqualToSubtotal{ amount } } }
          customerGets{
            value{ __typename ... on DiscountPercentage{ percentage } ... on DiscountAmount{ amount{ amount } appliesOnEachItem } }
            items{ __typename
              ... on DiscountCollections{ collections(first:20){ nodes{ id handle title } } }
              ... on DiscountProducts{ products(first:20){ nodes{ id handle } } }
              ... on AllDiscountItems{ allItems }
            }
          }
        }
        ... on DiscountAutomaticBxgy{
          title status startsAt endsAt usesPerOrderLimit
          customerBuys{ value{ __typename ... on DiscountQuantity{ quantity } } items{ __typename
              ... on DiscountCollections{ collections(first:20){ nodes{ id handle title } } }
              ... on DiscountProducts{ products(first:20){ nodes{ id handle } } }
              ... on AllDiscountItems{ allItems } } }
          customerGets{ value{ __typename ... on DiscountOnQuantity{ quantity{ quantity } effect{ __typename ... on DiscountPercentage{ percentage } } } }
            items{ __typename
              ... on DiscountCollections{ collections(first:20){ nodes{ id handle title } } }
              ... on DiscountProducts{ products(first:20){ nodes{ id handle } } }
              ... on AllDiscountItems{ allItems } } }
        }
        ... on DiscountAutomaticApp{ title status startsAt endsAt appDiscountType{ functionId title } }
      }
    }
  }
}
"""

nodes, cursor = [], None
while True:
    d = gql(Q, {"cursor": cursor})["automaticDiscountNodes"]
    nodes.extend(d["nodes"])
    if not d["pageInfo"]["hasNextPage"]:
        break
    cursor = d["pageInfo"]["endCursor"]

print("automatic discount nodes:", len(nodes))
summary = []
for n in nodes:
    dd = n["automaticDiscount"]
    summary.append({"id": n["id"], "type": dd.get("__typename"), "title": dd.get("title"),
                    "status": dd.get("status"), "startsAt": dd.get("startsAt"), "endsAt": dd.get("endsAt")})
    print("%-34s %-9s %s" % (dd.get("__typename", "")[:34], dd.get("status"), dd.get("title")))

with open(os.path.join(OUT, "probe_discounts.json"), "w", encoding="utf-8") as f:
    json.dump({"count": len(nodes), "nodes": nodes}, f, indent=1, ensure_ascii=False)
print("WROTE probe_discounts.json")
