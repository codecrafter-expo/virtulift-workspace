"""READ-ONLY audit: store-wide safety (counts, draft, publications, non-demo products touched, menus). Queries only."""
import sys, json, os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\shopify_upload')
from upload_gymshark_demo import Admin, load_env, DEFAULT_ENV, STATE_PATH

OUT = os.path.dirname(os.path.abspath(__file__))
admin = Admin(*load_env(DEFAULT_ENV))
state = json.load(open(STATE_PATH, encoding='utf-8'))
state_ids = set(state['products'].values())
demo_coll_ids = set(state['collections'].values())
R = {}

# --- counts
q = """{ all: productsCount(limit: null) { count precision }
  demo: productsCount(query: "tag:gymshark-demo", limit: null) { count precision }
  demoDraft: productsCount(query: "tag:gymshark-demo AND status:draft", limit: null) { count precision }
  demoActive: productsCount(query: "tag:gymshark-demo AND status:active", limit: null) { count precision }
  nonDemo: productsCount(query: "-tag:gymshark-demo", limit: null) { count precision }
  gsVendor: productsCount(query: "vendor:Gymshark", limit: null) { count precision }
  active: productsCount(query: "status:active", limit: null) { count precision }
  draft: productsCount(query: "status:draft", limit: null) { count precision }
  archived: productsCount(query: "status:archived", limit: null) { count precision }
  demoColls: collections(first: 50, query: "handle:gymshark-demo*") { nodes { id handle } }
  publications(first: 50) { nodes { id name } }
  shop { myshopifyDomain primaryDomain { host } ianaTimezone }
}"""
R['counts'] = admin.call(q)
pubs = R['counts']['publications']['nodes']
print(json.dumps(R['counts'], ensure_ascii=False))

# --- all demo-tagged products (and vendor Gymshark) with status + publications + collections
Qp = """query($cursor: String, $q: String!) { products(first: 50, after: $cursor, query: $q) { nodes {
  id handle status tags vendor createdAt updatedAt publishedAt
  resourcePublicationsV2(first: 50, onlyPublished: false) { nodes { isPublished publishDate publication { id name } } }
  publishedOnCurrentPublication
  collections(first: 30) { nodes { id handle } }
} pageInfo { hasNextPage endCursor } } }"""
def fetch(qs):
    nodes, cursor = [], None
    while True:
        d = admin.call(Qp, {"cursor": cursor, "q": qs})["products"]
        nodes += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return nodes
        cursor = d["pageInfo"]["endCursor"]
demo = fetch("tag:gymshark-demo")
demo = [n for n in demo if "gymshark-demo" in n["tags"]]
gsv = fetch("vendor:Gymshark")
R['demo_products'] = {
    "count": len(demo),
    "not_draft": [(n["handle"], n["status"]) for n in demo if n["status"] != "DRAFT"],
    "published_any_v2": [(n["handle"], [(x["publication"]["name"], x["isPublished"]) for x in n["resourcePublicationsV2"]["nodes"]]) for n in demo if n["resourcePublicationsV2"]["nodes"]],
    "publishedOnCurrentPublication": [n["handle"] for n in demo if n["publishedOnCurrentPublication"]],
    "publishedAt_set": [(n["handle"], n["publishedAt"]) for n in demo if n["publishedAt"]],
    "ids_not_in_state": [n["handle"] for n in demo if n["id"] not in state_ids],
    "state_ids_not_tagged": sorted(set(state['products']) - {n["handle"] for n in demo}),
    "handle_id_mismatch": [n["handle"] for n in demo if state['products'].get(n["handle"]) not in (None, n["id"])],
    "in_non_demo_collections": {},
    "created_range": [min(n["createdAt"] for n in demo), max(n["createdAt"] for n in demo)] if demo else None,
}
coll_members = {}
for n in demo:
    for c in n["collections"]["nodes"]:
        if c["id"] not in demo_coll_ids:
            coll_members.setdefault(c["handle"], []).append(n["handle"])
R['demo_products']['in_non_demo_collections'] = {k: len(v) for k, v in coll_members.items()}
R['vendor_gymshark'] = {"count": len(gsv), "not_tagged": [(n["handle"], n["status"], n["createdAt"]) for n in gsv if "gymshark-demo" not in n["tags"]]}

# per-publication check (secondary confirmation) for every demo product and collection
Qpp = """query($ids: [ID!]!, $pub: ID!) { nodes(ids: $ids) { id ... on Product { handle publishedOnPublication(publicationId: $pub) }
  ... on Collection { handle publishedOnPublication(publicationId: $pub) } } }"""
ids = [n["id"] for n in demo] + list(demo_coll_ids)
pub_hits = []
for p in pubs:
    for i in range(0, len(ids), 100):
        for nd in admin.call(Qpp, {"ids": ids[i:i + 100], "pub": p["id"]})["nodes"]:
            if nd and nd.get("publishedOnPublication"):
                pub_hits.append((p["name"], nd["handle"]))
R['publishedOnPublication_hits'] = pub_hits
R['publications_checked'] = [p["name"] for p in pubs]

# --- non-demo products recently updated
Qr = """query($q: String) { products(first: 20, query: $q, sortKey: UPDATED_AT, reverse: true) { nodes { id handle title status tags updatedAt createdAt vendor } } }"""
R['non_demo_recent'] = admin.call(Qr, {"q": "-tag:gymshark-demo"})["products"]["nodes"]
R['non_demo_in_window'] = admin.call("""query($q: String) { products(first: 100, query: $q, sortKey: UPDATED_AT, reverse: true) { nodes { id handle title status tags updatedAt vendor } } }""",
                                     {"q": "-tag:gymshark-demo AND updated_at:>='2026-09-15T10:30:00Z' AND updated_at:<='2026-09-15T11:30:00Z'"})["products"]["nodes"]

# --- collections store-wide: non-demo collections containing demo products; duplicates of demo handles
Qc = """query($cursor: String) { collections(first: 100, after: $cursor) { nodes { id handle title updatedAt sortOrder productsCount { count }
  ruleSet { appliedDisjunctively rules { column relation condition } } } pageInfo { hasNextPage endCursor } } }"""
colls, cursor = [], None
while True:
    d = admin.call(Qc, {"cursor": cursor})["collections"]
    colls += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cursor = d["pageInfo"]["endCursor"]
R['collections_total'] = len(colls)
R['collections_gymshark_named'] = [(c["handle"], c["id"], c["id"] in demo_coll_ids) for c in colls if "gymshark" in c["handle"].lower() or "gymshark" in c["title"].lower()]
R['collections_updated_today'] = [(c["handle"], c["updatedAt"], c["productsCount"]["count"], bool(c["ruleSet"])) for c in colls if c["updatedAt"] >= "2026-09-15T10:00:00Z" and c["id"] not in demo_coll_ids]
snap = json.load(open(r'C:\Users\keita\OneDrive\Desktop\Gym Shark\shopify_filters\store_snapshot\store_audit_raw.json', encoding='utf-8'))['data']
before = {e['node']['handle']: e['node']['productsCount']['count'] for e in snap['collections']['edges']}
R['collection_count_changes_vs_snapshot'] = [(c["handle"], before.get(c["handle"]), c["productsCount"]["count"], json.dumps(c["ruleSet"]) if c["ruleSet"] else None)
                                             for c in colls if c["id"] not in demo_coll_ids and before.get(c["handle"]) != c["productsCount"]["count"]]

# --- menus
Qm = """{ menus(first: 50) { nodes { id handle title items { title type url resourceId items { title type url resourceId items { title type url resourceId } } } } } }"""
menus = admin.call(Qm)["menus"]["nodes"]
hits, total_items = [], 0
def walk(items, path, mh):
    global total_items
    for it in items or []:
        total_items += 1
        s = json.dumps(it).lower()
        if (it.get("resourceId") in demo_coll_ids or it.get("resourceId") in state_ids
                or "gymshark" in (it.get("url") or "").lower() or "gymshark" in (it.get("title") or "").lower()):
            hits.append((mh, path + [it["title"]], it.get("url"), it.get("resourceId")))
        walk(it.get("items"), path + [it["title"]], mh)
for m in menus:
    walk(m["items"], [], m["handle"])
R['menus'] = {"count": len(menus), "handles": [m["handle"] for m in menus], "items_scanned": total_items, "demo_hits": hits}

json.dump(R, open(os.path.join(OUT, "a2_safety.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for k in R:
    if k == 'counts':
        continue
    print("==", k, json.dumps(R[k], ensure_ascii=False)[:3000])
