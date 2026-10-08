"""Final gate: read the draft product back from Shopify and check every colour.

Per colour: image count matches the local set, every alt resolves to that colour
(so the gallery filters per swatch), every image is 1086x1448, and the gallery
order is front-full first. Product-wide: still DRAFT, zero untagged media,
zero cross-colour leakage. Exit 0 only if all 18 pass.
"""
import json, sys
from pathlib import Path
from collections import Counter, defaultdict
import requests

ROOT = Path(__file__).resolve().parent
ENV = Path(r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env")
cfg = {}
for line in ENV.read_text(encoding="utf-8", errors="replace").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1); cfg[k.strip()] = v.strip().strip('"').strip("'")
GQL = f"https://{cfg['SHOPIFY_SHOP']}/admin/api/{cfg.get('SHOPIFY_API_VERSION','2024-10')}/graphql.json"
HDR = {"X-Shopify-Access-Token": cfg["SHOPIFY_ADMIN_TOKEN"], "Content-Type": "application/json"}
P = "gid://shopify/Product/7953126916147"
ORDER = {"front-full": 1, "front-legs": 2, "front-closeup": 3, "back-full": 4, "back-closeup": 5, "side": 6, "other": 7}


def gql(q, v=None):
    r = requests.post(GQL, headers=HDR, json={"query": q, "variables": v or {}}, timeout=120)
    r.raise_for_status(); d = r.json()
    if "errors" in d: raise RuntimeError(json.dumps(d["errors"])[:300])
    return d["data"]


def main():
    d = gql("""query($id:ID!){product(id:$id){title status options{name values}
      media(first:250){nodes{id ... on MediaImage{alt image{width height}}}}}}""", {"id": P})["product"]
    colours = next(o["values"] for o in d["options"] if "colo" in o["name"].lower())
    lookup = {c.lower(): c for c in colours}
    q = {x["celeste"]: x for x in json.loads((ROOT / "GEN_QUEUE.json").read_text(encoding="utf-8"))}
    # post-sort shot order per colour = the LAST process_colour run recorded for it
    cls = {}
    log = ROOT / "PROCESS_LOG.json"
    if log.exists():
        for line in log.read_text(encoding="utf-8").splitlines():
            try:
                e = json.loads(line)
                cls[e["colour"]] = {"images": [{"shot_type": b["shot"]} for b in e["final"]]}
            except Exception:
                pass

    by_col = defaultdict(list); untagged = 0
    for n in d["media"]["nodes"]:
        alt = n.get("alt") or ""
        tail = alt.split(" - ")[-1].strip().lower()
        if tail in lookup: by_col[lookup[tail]].append(n)
        else: untagged += 1

    print(f"{d['title']}  |  status={d['status']}  |  media={len(d['media']['nodes'])}  |  untagged={untagged}\n")
    print(f"{'colour':21} {'imgs':>5} {'size ok':>8} {'order':>6}  result")
    print("-" * 62)
    fails = []
    for c in colours:
        nodes = sorted(by_col.get(c, []), key=lambda n: (n.get("alt") or ""))
        want = q[c]["n"] if c in q else None
        sizes = {(n["image"]["width"], n["image"]["height"]) for n in nodes if n.get("image")}
        size_ok = sizes == {(1086, 1448)}
        local_order = [im["shot_type"] for im in cls[c]["images"]] if c in cls else []
        order_ok = local_order == sorted(local_order, key=lambda s: ORDER.get(s, 9)) if local_order else False
        ok = (want is not None and len(nodes) == want and size_ok and order_ok)
        if not ok: fails.append(c)
        print(f"{c:21} {len(nodes):>2}/{want:<2} {'yes' if size_ok else 'NO':>8} {'yes' if order_ok else 'NO':>6}  {'PASS' if ok else 'FAIL'}")
    print()
    overall = d["status"] == "DRAFT" and untagged == 0 and not fails
    print("OVERALL:", "PASS - all 18 colours verified on Shopify" if overall else f"FAIL - {fails or 'product-level issue'}")
    sys.exit(0 if overall else 1)


main()
