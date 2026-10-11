"""Read-only: the two UNLISTED pack COPY products - options and size-chart metafields."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
IDS = {"straight_pack_copy": 7999863226419, "plus_pack_copy": 8003770712115}
KEYS = ["pdp_size_chart_data", "pdp_enable_size_chart", "pdp_size_chart_title", "pdp_size_order",
        "pdp_us_size_map", "pdp_axis_label", "pdp_axis_order", "pdp_size_chart_body_measurements"]
Q = """query($id:ID!){ product(id:$id){ id title handle status
  options{ name position values }
  metafields(namespace:"custom", first:60){ nodes{ key type value } } } }"""

res = {}
for name, pid in IDS.items():
    p = gql(Q, {"id": "gid://shopify/Product/%d" % pid})["product"]
    mf = {n["key"]: n["value"] for n in p["metafields"]["nodes"]}
    res[name] = {"id": p["id"], "title": p["title"], "handle": p["handle"], "status": p["status"],
                 "options": p["options"],
                 "metafield_keys": sorted(mf.keys()),
                 "size_chart_present": "pdp_size_chart_data" in mf,
                 "size_chart_bytes": len(mf.get("pdp_size_chart_data") or ""),
                 "size_chart": json.loads(mf["pdp_size_chart_data"]) if mf.get("pdp_size_chart_data") else None}
    for k in KEYS:
        if k != "pdp_size_chart_data":
            res[name][k] = mf.get(k)
with open(os.path.join(OUT, "pack_copy_products.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
for n, v in res.items():
    print("=====", n, v["handle"], v["status"])
    print("  options:", [(o["name"], o["position"], o["values"]) for o in v["options"]])
    print("  size_chart bytes:", v["size_chart_bytes"])
    sc = v["size_chart"]
    if sc:
        print("  lengths:", sc.get("lengths"), "countries:", [c.get("code") for c in sc.get("countries", [])])
        print("  default_length:", sc.get("default_length"), "default_unit:", sc.get("default_unit"), "default_country:", sc.get("default_country"))
        print("  top keys:", sorted(sc.keys()))
        print("  body sizes:", [r.get("size") for r in sc.get("body_measurements", [])])
        print("  product sizes:", [r.get("size") for r in sc.get("product_measurements", [])])
        print("  fit_matrix key present:", "fit_matrix" in sc or "size_guide" in sc)
    print("  axis_label:", v["pdp_axis_label"], "| axis_order:", v["pdp_axis_order"], "| us_map:", v["pdp_us_size_map"])
    print("  enable:", v["pdp_enable_size_chart"], "| title:", v["pdp_size_chart_title"], "| size_order:", v["pdp_size_order"])
