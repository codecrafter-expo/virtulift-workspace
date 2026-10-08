"""READ-ONLY: inspect the non-demo product and collections whose updatedAt falls inside the upload window. Queries only."""
import sys, json, os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\shopify_upload')
from upload_gymshark_demo import Admin, load_env, DEFAULT_ENV, STATE_PATH

OUT = os.path.dirname(os.path.abspath(__file__))
admin = Admin(*load_env(DEFAULT_ENV))
R = {}

def safe(q, v=None):
    try:
        return admin.call(q, v)
    except Exception as e:  # noqa
        return {"error": str(e)[:600]}

pid = "gid://shopify/Product/7844806492211"
R['product'] = safe("""query($id: ID!) { product(id: $id) { handle title status updatedAt tags
  events(first: 15, sortKey: CREATED_AT, reverse: true) { nodes { id createdAt message appTitle attributeToApp attributeToUser criticalAlert
     ... on BasicEvent { action subjectType additionalContent additionalData } } }
  metafields(first: 250) { nodes { namespace key type updatedAt createdAt } }
  variants(first: 100) { nodes { sku title updatedAt inventoryItem { updatedAt } } }
  media(first: 50) { nodes { id ... on MediaImage { createdAt updatedAt } } }
  collections(first: 50) { nodes { handle updatedAt } }
} }""", {"id": pid})
p = R['product'].get('product') if isinstance(R['product'], dict) else None
if p:
    lo, hi = "2026-09-15T10:30:00Z", "2026-09-15T11:30:00Z"
    R['product_summary'] = {
        "events": [(e["createdAt"], e.get("message"), e.get("appTitle"), e.get("action"), e.get("attributeToApp"), e.get("attributeToUser")) for e in p["events"]["nodes"]],
        "metafields_in_window": [(m["namespace"], m["key"], m["updatedAt"]) for m in p["metafields"]["nodes"] if lo <= m["updatedAt"] <= hi],
        "metafields_gymshark_ns": [(m["namespace"], m["key"]) for m in p["metafields"]["nodes"] if m["namespace"] == "gymshark" or m["key"].startswith("filter_")],
        "variants_in_window": [(v["sku"], v["updatedAt"], v["inventoryItem"]["updatedAt"]) for v in p["variants"]["nodes"] if lo <= v["updatedAt"] <= hi or lo <= (v["inventoryItem"]["updatedAt"] or "") <= hi],
        "media_in_window": [m for m in p["media"]["nodes"] if lo <= (m.get("updatedAt") or "") <= hi],
        "collections": [(c["handle"], c["updatedAt"]) for c in p["collections"]["nodes"]],
    }
    print(json.dumps(R['product_summary'], ensure_ascii=False, indent=1))

R['collections'] = safe("""{ collections(first: 20, query: "updated_at:>='2026-09-15T11:00:00Z' AND updated_at:<='2026-09-15T11:30:00Z'") { nodes { handle title sortOrder updatedAt productsCount { count }
  events(first: 5, sortKey: CREATED_AT, reverse: true) { nodes { createdAt message appTitle ... on BasicEvent { action } } } } } }""")
print(json.dumps(R['collections'], ensure_ascii=False, indent=1)[:6000])

R['orders_window'] = safe("""{ orders(first: 20, query: "created_at:>='2026-09-15T10:30:00Z' AND created_at:<='2026-09-15T11:30:00Z'", sortKey: CREATED_AT) { nodes { name createdAt
  lineItems(first: 20) { nodes { product { handle } } } } } }""")
print(json.dumps(R['orders_window'], ensure_ascii=False)[:3000])
json.dump(R, open(os.path.join(OUT, "a3_inspect.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
