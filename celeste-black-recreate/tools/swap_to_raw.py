"""
Replace the detail-transferred Black frames on product A with the raw ChatGPT
downloads (new-black/), which read better on the live PDP.

  1. upload the 8 files in new-black/
  2. delete the 8 previously uploaded (output-black/) frames
  3. reorder: new 8 at positions 1-8, the 2 kept live shots at 9-10

python tools/swap_to_raw.py [--dry-run]
"""
import json
import os
import sys
import time

import requests

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env"
STATE = os.path.join(BASE, "push-state.json")
SRC = os.path.join(BASE, "new-black")
PID = "gid://shopify/Product/7990595289139"
COLOR = "Black"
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
query($id: ID!) { product(id: $id) {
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


def media(pid=PID):
    return gql(Q_PRODUCT, {"id": pid})["product"]["media"]["nodes"]


def main():
    st = json.load(open(STATE))
    stale = st["A_new_media"]
    kept = st["A_kept_media"]

    files = [f"{n:02d}_Black.png" for n in range(1, 9)]
    paths = [os.path.join(SRC, f) for f in files]
    for p in paths:
        if not os.path.exists(p):
            raise SystemExit(f"missing {p}")

    print("UPLOAD  8 raw ChatGPT frames from new-black/")
    for f, p in zip(files, paths):
        print(f"   {f:16} {os.path.getsize(p)//1024:>5} KB")
    print(f"DELETE  {len(stale)} edited frames currently live")
    print(f"KEEP    {len(kept)} original live shots (face shot, flat-lay)")
    if DRY:
        print("\n[dry-run] nothing written")
        return

    targets = gql(Q_STAGED, {"input": [
        {"resource": "IMAGE", "filename": f, "mimeType": "image/png",
         "httpMethod": "POST", "fileSize": str(os.path.getsize(p))}
        for f, p in zip(files, paths)]})["stagedUploadsCreate"]["stagedTargets"]

    sources = []
    for tgt, path, name in zip(targets, paths, files):
        form = [(q["name"], (None, q["value"])) for q in tgt["parameters"]]
        with open(path, "rb") as fh:
            form.append(("file", (name, fh, "image/png")))
            requests.post(tgt["url"], files=form, timeout=300).raise_for_status()
        sources.append(tgt["resourceUrl"])
        print(f"   staged {name}")

    before = {m["id"] for m in media()}
    after = gql(Q_ATTACH, {
        "product": {"id": PID},
        "media": [{"alt": COLOR, "mediaContentType": "IMAGE",
                   "originalSource": s} for s in sources],
    })["productUpdate"]["product"]["media"]["nodes"]
    fresh = [m["id"] for m in after if m["id"] not in before]
    print(f"\nattached {len(fresh)}")

    for _ in range(40):
        nodes = {m["id"]: m for m in media()}
        states = [nodes[i]["status"] for i in fresh if i in nodes]
        if states and all(s == "READY" for s in states):
            print("all READY")
            break
        print(f"  waiting... {states.count('READY')}/{len(fresh)}")
        time.sleep(5)

    gql(Q_DELETE, {"fileIds": stale})
    print(f"deleted {len(stale)} edited frames")

    nodes = media()
    order = fresh + [k for k in kept if k in {m['id'] for m in nodes}]
    rest = [m["id"] for m in nodes if m["id"] not in set(order)]
    gql(Q_MOVE, {"id": PID, "moves": [
        {"id": m, "newPosition": str(i)} for i, m in enumerate(order + rest)]})
    print(f"reordered: {len(order)} Black frames at positions 1-{len(order)}")

    st["A_new_media"] = fresh
    st["A_replaced_edited_with_raw_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    json.dump(st, open(STATE, "w"), indent=2)


if __name__ == "__main__":
    main()
