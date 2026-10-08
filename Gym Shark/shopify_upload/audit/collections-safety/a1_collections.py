"""READ-ONLY audit: demo collections (sortOrder, publications, product order vs intended). Queries only."""
import sys, json, os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\shopify_upload')
from upload_gymshark_demo import Admin, load_env, DEFAULT_ENV, Data, STATE_PATH

OUT = os.path.dirname(os.path.abspath(__file__))
admin = Admin(*load_env(DEFAULT_ENV))
data = Data()
state = json.load(open(STATE_PATH, encoding='utf-8'))
id2handle = {v: k for k, v in state['products'].items()}

Q = """query($id: ID!, $cursor: String) { collection(id: $id) {
  id handle title sortOrder productsCount { count precision } updatedAt
  ruleSet { appliedDisjunctively }
  resourcePublicationsV2(first: 50, onlyPublished: false) { nodes { isPublished publishDate publication { id name } } }
  publishedOnCurrentPublication
  products(first: 250, after: $cursor, sortKey: COLLECTION_DEFAULT) { nodes { id handle tags status } pageInfo { hasNextPage endCursor } }
} }"""

# intended orders (mirrors stage_collections)
def dedupe(seq):
    seen, out = set(), []
    for x in seq:
        if x not in seen:
            seen.add(x); out.append(x)
    return seen, out

specs = [("gymshark-demo-leggings-womens", data.site_order["relevance"]),
         ("gymshark-demo-leggings-womens-discount-high-to-low", data.site_order["highest_discount"])]
for s in data.standalone:
    specs.append((f"gymshark-demo-{s['handle']}", [o for o in s["site_order"] if o in data.by_oid]))

report = {}
for handle, order in specs:
    dup = len(order) - len(set(order))
    exp_handles = [data.by_oid[o]["algolia_record"]["handle"] for o in order if o in data.by_oid]
    _, exp_handles_d = dedupe(exp_handles)
    not_in_dataset = [o for o in order if o not in data.by_oid]
    cid = state['collections'].get(handle)
    entry = {"state_id": cid, "intended_len_raw": len(order), "intended_dupes": dup, "intended_not_in_dataset": len(not_in_dataset),
             "intended_len": len(exp_handles_d)}
    if not cid:
        entry["error"] = "not in state"; report[handle] = entry; continue
    nodes, cursor, c = [], None, None
    while True:
        d = admin.call(Q, {"id": cid, "cursor": cursor})["collection"]
        if d is None:
            break
        c = c or d
        nodes += d["products"]["nodes"]
        if not d["products"]["pageInfo"]["hasNextPage"]:
            break
        cursor = d["products"]["pageInfo"]["endCursor"]
    if c is None:
        entry["error"] = "collection not found in store"; report[handle] = entry; continue
    store_handles = [n["handle"] for n in nodes]
    entry.update({"store_handle": c["handle"], "title": c["title"], "sortOrder": c["sortOrder"], "productsCount": c["productsCount"],
                  "updatedAt": c["updatedAt"], "smart": c["ruleSet"] is not None,
                  "publications": [(n["publication"]["name"], n["isPublished"], n["publishDate"]) for n in c["resourcePublicationsV2"]["nodes"]],
                  "published_any": any(n["isPublished"] for n in c["resourcePublicationsV2"]["nodes"]),
                  "publishedOnCurrentPublication": c["publishedOnCurrentPublication"],
                  "store_len": len(store_handles),
                  "non_demo_products": [n["handle"] for n in nodes if "gymshark-demo" not in n["tags"]],
                  "non_state_products": [n["handle"] for n in nodes if n["id"] not in id2handle],
                  "order_match": store_handles == exp_handles_d,
                  "missing": [h for h in exp_handles_d if h not in store_handles],
                  "extra": [h for h in store_handles if h not in exp_handles_d]})
    if not entry["order_match"]:
        mism = [(i, exp_handles_d[i] if i < len(exp_handles_d) else None, store_handles[i] if i < len(store_handles) else None)
                for i in range(max(len(exp_handles_d), len(store_handles)))
                if (exp_handles_d[i] if i < len(exp_handles_d) else None) != (store_handles[i] if i < len(store_handles) else None)]
        entry["first_mismatches"] = mism[:15]
        entry["mismatch_count"] = len(mism)
    report[handle] = entry
    json.dump({"handle": handle, "store": store_handles, "expected": exp_handles_d}, open(os.path.join(OUT, f"order_{handle}.json"), "w", encoding="utf-8"), indent=0)

json.dump(report, open(os.path.join(OUT, "a1_collections.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for h, e in report.items():
    print(h, json.dumps({k: v for k, v in e.items()}, ensure_ascii=False)[:1500])
