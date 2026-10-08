"""
Push the 8 new Black frames to product B (Sculpt Scrunch Pocket Legging).

  1. upload B-new-black/01..08
  2. delete the old Black frames, keeping the one unique live shot
     (full rear with the model's head visible) -- same call made on product A
  3. reorder so the new 8 sit at positions 1-8, kept shot at 9

Black is already first in the Color option order (set earlier today).

python tools/push_black_B.py [--dry-run]
"""
import json
import os
import sys
import time

import requests

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env"
SRC = os.path.join(BASE, "B-new-black")
STATE = os.path.join(BASE, "push-state-B.json")
PID = "gid://shopify/Product/7988997128243"
COLOR = "Black"
# 1-based index within the existing Black group to keep (the only full-body
# shot showing the model's head). The new set has no equivalent.
KEEP = [7]
DRY = "--dry-run" in sys.argv

cfg = {}
for line in open(ENV, encoding="utf-8"):
    line = line.strip()
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        cfg[k.strip()] = v.strip()

URL = (f"https://{cfg['SHOPIFY_SHOP']}/admin/api/"
       f"{cfg.get('SHOPIFY_API_VERSION', '2024-10')}/graphql.json")
HDRS = {"X-Shopify-Access-Token": cfg["SHOPIFY_ADMIN_TOKEN"],
        "Content-Type": "application/json"}


def gql(query, variables=None):
    r = requests.post(URL, headers=HDRS, timeout=180,
                      data=json.dumps({"query": query,
                                       "variables": variables or {}}))
    r.raise_for_status()
    body = r.json()
    if "errors" in body:
        raise SystemExit(json.dumps(body["errors"], indent=2))
    for key, payload in (body.get("data") or {}).items():
        if isinstance(payload, dict) and payload.get("userErrors"):
            raise SystemExit(f"{key}: {json.dumps(payload['userErrors'], indent=2)}")
    return body["data"]


Q_PRODUCT = """
query($id: ID!) { product(id: $id) { title
  media(first: 250) { nodes { id alt status
    ... on MediaImage { image { url width height } } } } } }
"""
Q_STAGED = """
mutation($input: [StagedUploadInput!]!) { stagedUploadsCreate(input: $input) {
  stagedTargets { url resourceUrl parameters { name value } }
  userErrors { field message } } }
"""
Q_ATTACH = """
mutation($product: ProductUpdateInput!, $media: [CreateMediaInput!]) {
  productUpdate(product: $product, media: $media) {
    product { id media(first: 250) { nodes { id alt status } } }
    userErrors { field message } } }
"""
Q_DELETE = """
mutation($fileIds: [ID!]!) { fileDelete(fileIds: $fileIds) {
  deletedFileIds userErrors { field message } } }
"""
Q_MOVE = """
mutation($id: ID!, $moves: [MoveInput!]!) {
  productReorderMedia(id: $id, moves: $moves) {
    job { id } userErrors { field message } } }
"""


def product():
    return gql(Q_PRODUCT, {"id": PID})["product"]


def main():
    p = product()
    nodes = p["media"]["nodes"]
    old = [m for m in nodes if m["alt"] == COLOR]
    keep = [old[i - 1] for i in KEEP if i - 1 < len(old)]
    drop = [m for m in old if m not in keep]

    files = [f"{n:02d}_Black.png" for n in range(1, 9)]
    paths = [os.path.join(SRC, f) for f in files]
    for q in paths:
        if not os.path.exists(q):
            raise SystemExit(f"missing {q}")

    print(f"{p['title']}  ({len(nodes)} media, {len(old)} Black)")
    print(f"UPLOAD  {len(paths)} new frames")
    for f, q in zip(files, paths):
        print(f"   {f:16} {os.path.getsize(q)//1024:>5} KB")
    print(f"KEEP    {len(keep)}: " + ", ".join(
        m["image"]["url"].split("/")[-1][:30] for m in keep))
    print(f"DELETE  {len(drop)}: " + ", ".join(
        m["image"]["url"].split("/")[-1][:24] for m in drop))
    if DRY:
        print("\n[dry-run] nothing written")
        return

    json.dump({"before_media": [{"id": m["id"], "alt": m["alt"],
                                 "url": (m.get("image") or {}).get("url")}
                                for m in nodes]},
              open(os.path.join(BASE, "ROLLBACK-B.json"), "w"), indent=2)

    targets = gql(Q_STAGED, {"input": [
        {"resource": "IMAGE", "filename": f, "mimeType": "image/png",
         "httpMethod": "POST", "fileSize": str(os.path.getsize(q))}
        for f, q in zip(files, paths)]})["stagedUploadsCreate"]["stagedTargets"]

    sources = []
    for tgt, path, name in zip(targets, paths, files):
        form = [(x["name"], (None, x["value"])) for x in tgt["parameters"]]
        with open(path, "rb") as fh:
            form.append(("file", (name, fh, "image/png")))
            requests.post(tgt["url"], files=form, timeout=300).raise_for_status()
        sources.append(tgt["resourceUrl"])
        print(f"   staged {name}")

    before = {m["id"] for m in nodes}
    after = gql(Q_ATTACH, {
        "product": {"id": PID},
        "media": [{"alt": COLOR, "mediaContentType": "IMAGE",
                   "originalSource": s} for s in sources],
    })["productUpdate"]["product"]["media"]["nodes"]
    fresh = [m["id"] for m in after if m["id"] not in before]
    print(f"\nattached {len(fresh)}")

    for _ in range(40):
        cur = {m["id"]: m for m in product()["media"]["nodes"]}
        st = [cur[i]["status"] for i in fresh if i in cur]
        if st and all(s == "READY" for s in st):
            print("all READY")
            break
        print(f"  waiting... {st.count('READY')}/{len(fresh)}")
        time.sleep(5)

    gql(Q_DELETE, {"fileIds": [m["id"] for m in drop]})
    print(f"deleted {len(drop)} old Black frames")

    cur = product()["media"]["nodes"]
    order = fresh + [m["id"] for m in keep if
                     m["id"] in {n["id"] for n in cur}]
    rest = [m["id"] for m in cur if m["id"] not in set(order)]
    gql(Q_MOVE, {"id": PID, "moves": [
        {"id": m, "newPosition": str(i)} for i, m in enumerate(order + rest)]})
    print(f"reordered: {len(order)} Black frames at positions 1-{len(order)}")

    json.dump({"new_media": fresh, "kept": [m["id"] for m in keep],
               "deleted": [m["id"] for m in drop],
               "at": time.strftime("%Y-%m-%d %H:%M:%S")},
              open(STATE, "w"), indent=2)


if __name__ == "__main__":
    main()
