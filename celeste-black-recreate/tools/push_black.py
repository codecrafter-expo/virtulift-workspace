"""
Push the rebuilt Black frames to Shopify and make Black the first colour.

Product A  7990595289139  UltraSculpt High-Rise Pocket Legging
    - upload the 8 new 2414x2800 Black frames
    - delete the 6 old Black frames they replace
    - keep the 2 unique live shots (face shot, ghost flat-lay) as frames 9-10
    - move the Black group to the front of the gallery
    - reorder the Color option so Black is the first value

Product B  7988997128243  Sculpt Scrunch Pocket Legging
    - DIFFERENT GARMENT (sku hl-socinched-*, visible scrunch seat).
      A's photos are NOT pushed here. Only the reorder runs, using B's own
      Black imagery.

Phases are separate so each can be verified before the next:
    python tools/push_black.py snapshot
    python tools/push_black.py upload      # product A only
    python tools/push_black.py cleanup     # product A only
    python tools/push_black.py reorder A|B
Add --dry-run to any phase to print the plan without writing.
"""
import json
import os
import sys
import time

import requests

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env"
STATE = os.path.join(BASE, "push-state.json")
ROLLBACK = os.path.join(BASE, "ROLLBACK.json")
OUT = os.path.join(BASE, "output-black")

PRODUCTS = {
    "A": "gid://shopify/Product/7990595289139",
    "B": "gid://shopify/Product/7988997128243",
}
COLOR = "Black"
COLOR_OPTION = "Color"
# Live Black frames to KEEP on product A: the only shot with the model's face,
# and the ghost flat-lay. Indices are 1-based within the Black group.
KEEP_A = [7, 8]

cfg = {}
for line in open(ENV, encoding="utf-8"):
    line = line.strip()
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        cfg[k.strip()] = v.strip()

SHOP = cfg["SHOPIFY_SHOP"]
TOKEN = cfg["SHOPIFY_ADMIN_TOKEN"]
API = cfg.get("SHOPIFY_API_VERSION", "2024-10")
URL = f"https://{SHOP}/admin/api/{API}/graphql.json"
HDRS = {"X-Shopify-Access-Token": TOKEN, "Content-Type": "application/json"}

DRY = "--dry-run" in sys.argv


def gql(query, variables=None):
    r = requests.post(
        URL, headers=HDRS,
        data=json.dumps({"query": query, "variables": variables or {}}),
        timeout=120,
    )
    r.raise_for_status()
    body = r.json()
    if "errors" in body:
        raise SystemExit(json.dumps(body["errors"], indent=2))
    for key, payload in (body.get("data") or {}).items():
        if isinstance(payload, dict):
            errs = payload.get("userErrors") or payload.get("mediaUserErrors")
            if errs:
                raise SystemExit(f"{key} userErrors: {json.dumps(errs, indent=2)}")
    return body["data"]


Q_PRODUCT = """
query($id: ID!) {
  product(id: $id) {
    id title handle
    options { id name position optionValues { id name } }
    media(first: 250) {
      nodes {
        id alt status
        ... on MediaImage { image { url width height } }
      }
    }
  }
}
"""


def fetch(pid):
    return gql(Q_PRODUCT, {"id": pid})["product"]


def black_ids(prod):
    return [m for m in prod["media"]["nodes"] if m["alt"] == COLOR]


def load_state():
    return json.load(open(STATE)) if os.path.exists(STATE) else {}


def save_state(s):
    json.dump(s, open(STATE, "w"), indent=2)


# ---------------------------------------------------------------- snapshot
def phase_snapshot():
    snap = {}
    for key, pid in PRODUCTS.items():
        p = fetch(pid)
        snap[key] = {
            "id": pid,
            "title": p["title"],
            "handle": p["handle"],
            "media_order": [
                {"id": m["id"], "alt": m["alt"],
                 "url": (m.get("image") or {}).get("url")}
                for m in p["media"]["nodes"]
            ],
            "options": [
                {"id": o["id"], "name": o["name"],
                 "values": [{"id": v["id"], "name": v["name"]}
                            for v in o["optionValues"]]}
                for o in p["options"]
            ],
        }
        blk = black_ids(p)
        print(f"{key} {p['title'][:48]:50} media {len(p['media']['nodes'])}  "
              f"Black {len(blk)}")
    json.dump(snap, open(ROLLBACK, "w"), indent=2)
    print(f"\nrollback written -> {ROLLBACK}")


# ------------------------------------------------------------------ upload
Q_STAGED = """
mutation($input: [StagedUploadInput!]!) {
  stagedUploadsCreate(input: $input) {
    stagedTargets { url resourceUrl parameters { name value } }
    userErrors { field message }
  }
}
"""

Q_ATTACH = """
mutation($product: ProductUpdateInput!, $media: [CreateMediaInput!]) {
  productUpdate(product: $product, media: $media) {
    product { id media(first: 250) { nodes { id alt status } } }
    userErrors { field message }
  }
}
"""


def phase_upload():
    files = [f"{n:02d}_Black.png" for n in range(1, 9)]
    paths = [os.path.join(OUT, f) for f in files]
    for p in paths:
        if not os.path.exists(p):
            raise SystemExit(f"missing {p}")

    print(f"uploading {len(paths)} frames to product A")
    for p in paths:
        print(f"  {os.path.basename(p):16} {os.path.getsize(p)//1024:>6} KB")
    if DRY:
        print("\n[dry-run] no upload performed")
        return

    targets = gql(Q_STAGED, {"input": [
        {"resource": "IMAGE", "filename": f, "mimeType": "image/png",
         "httpMethod": "POST", "fileSize": str(os.path.getsize(p))}
        for f, p in zip(files, paths)
    ]})["stagedUploadsCreate"]["stagedTargets"]

    sources = []
    for tgt, path, name in zip(targets, paths, files):
        form = [(p["name"], (None, p["value"])) for p in tgt["parameters"]]
        with open(path, "rb") as fh:
            form.append(("file", (name, fh, "image/png")))
            r = requests.post(tgt["url"], files=form, timeout=300)
        r.raise_for_status()
        sources.append(tgt["resourceUrl"])
        print(f"  staged {name}")

    before = {m["id"] for m in fetch(PRODUCTS["A"])["media"]["nodes"]}
    data = gql(Q_ATTACH, {
        "product": {"id": PRODUCTS["A"]},
        "media": [{"alt": COLOR, "mediaContentType": "IMAGE",
                   "originalSource": s} for s in sources],
    })
    after = data["productUpdate"]["product"]["media"]["nodes"]
    new_ids = [m["id"] for m in after if m["id"] not in before]
    print(f"\nattached {len(new_ids)} new media")

    st = load_state()
    st["A_new_media"] = new_ids
    st["A_uploaded_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    save_state(st)
    print(f"state -> {STATE}")


def wait_ready(pid, ids, tries=40):
    for i in range(tries):
        nodes = {m["id"]: m for m in fetch(pid)["media"]["nodes"]}
        st = [nodes[i_]["status"] for i_ in ids if i_ in nodes]
        if st and all(s == "READY" for s in st):
            print(f"  all {len(st)} READY")
            return True
        print(f"  waiting... {st.count('READY')}/{len(ids)} ready")
        time.sleep(5)
    return False


# ----------------------------------------------------------------- cleanup
Q_DELETE = """
mutation($fileIds: [ID!]!) {
  fileDelete(fileIds: $fileIds) { deletedFileIds userErrors { field message } }
}
"""


def phase_cleanup():
    st = load_state()
    new_ids = set(st.get("A_new_media", []))
    if not new_ids:
        raise SystemExit("no uploaded media in state; run `upload` first")

    p = fetch(PRODUCTS["A"])
    old = [m for m in black_ids(p) if m["id"] not in new_ids]
    keep = [old[i - 1] for i in KEEP_A if i - 1 < len(old)]
    drop = [m for m in old if m not in keep]

    print(f"old Black frames: {len(old)}")
    print(f"  KEEP  {len(keep)}: " + ", ".join(
        m["image"]["url"].split("/")[-1][:28] for m in keep))
    print(f"  DELETE {len(drop)}: " + ", ".join(
        m["image"]["url"].split("/")[-1][:28] for m in drop))
    if DRY:
        print("\n[dry-run] nothing deleted")
        return

    res = gql(Q_DELETE, {"fileIds": [m["id"] for m in drop]})
    print(f"deleted {len(res['fileDelete']['deletedFileIds'])}")
    st["A_kept_media"] = [m["id"] for m in keep]
    st["A_deleted_media"] = [m["id"] for m in drop]
    save_state(st)


# ----------------------------------------------------------------- reorder
Q_REORDER_MEDIA = """
mutation($id: ID!, $moves: [MoveInput!]!) {
  productReorderMedia(id: $id, moves: $moves) {
    job { id done } userErrors { field message }
  }
}
"""

Q_REORDER_OPTS = """
mutation($productId: ID!, $options: [OptionReorderInput!]!) {
  productOptionsReorder(productId: $productId, options: $options) {
    product { id options { name optionValues { name } } }
    userErrors { field message }
  }
}
"""


def phase_reorder(key):
    pid = PRODUCTS[key]
    p = fetch(pid)
    nodes = p["media"]["nodes"]
    st = load_state()

    blk = black_ids(p)
    if key == "A":
        order = [i for i in st.get("A_new_media", []) if
                 i in {m["id"] for m in blk}]
        order += [m["id"] for m in blk if m["id"] not in set(order)]
    else:
        order = [m["id"] for m in blk]

    rest = [m["id"] for m in nodes if m["id"] not in set(order)]
    target = order + rest
    moves = [{"id": mid, "newPosition": str(i)}
             for i, mid in enumerate(target)]

    opt = [o for o in p["options"] if o["name"] == COLOR_OPTION][0]
    vals = [v["name"] for v in opt["optionValues"]]
    new_vals = [COLOR] + [v for v in vals if v != COLOR]

    print(f"{key}  {p['title'][:50]}")
    print(f"  media: {len(blk)} Black frames -> positions 1-{len(order)} "
          f"(of {len(nodes)})")
    print(f"  Color: '{vals[0]}' first  ->  '{new_vals[0]}' first "
          f"(Black was #{vals.index(COLOR)+1})")
    if DRY:
        print("  [dry-run] nothing written")
        return

    gql(Q_REORDER_MEDIA, {"id": pid, "moves": moves})
    print("  media reordered")
    # productOptionsReorder requires EVERY option, not just the one changing.
    payload = []
    for o in p["options"]:
        vals_o = o["optionValues"]
        if o["name"] == COLOR_OPTION:
            vals_o = sorted(vals_o, key=lambda v: new_vals.index(v["name"]))
        payload.append({"id": o["id"],
                        "values": [{"id": v["id"]} for v in vals_o]})
    gql(Q_REORDER_OPTS, {"productId": pid, "options": payload})
    print("  Color option reordered -- Black is now first")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cmd = args[0] if args else "snapshot"
    if cmd == "snapshot":
        phase_snapshot()
    elif cmd == "upload":
        phase_upload()
    elif cmd == "wait":
        wait_ready(PRODUCTS["A"], load_state()["A_new_media"])
    elif cmd == "cleanup":
        phase_cleanup()
    elif cmd == "reorder":
        phase_reorder(args[1] if len(args) > 1 else "A")
    else:
        raise SystemExit(__doc__)
