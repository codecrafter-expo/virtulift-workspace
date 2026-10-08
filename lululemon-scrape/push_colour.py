"""Push ONE colour's images to the draft product, end to end, with verification.

  python push_colour.py "Red Plum"

Deletes that colour's existing media, uploads the current local files in _1.._N
order, sets alt = "<title> NN - <Colour>" (the theme's gallery-grouping key),
links the first image to every variant of the colour, then re-reads Shopify and
asserts the colour resolves to exactly N images with no leakage.
Never touches product status.
"""
import json, sys, time
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent
ENV = Path(r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env")
cfg = {}
for line in ENV.read_text(encoding="utf-8", errors="replace").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1); cfg[k.strip()] = v.strip().strip('"').strip("'")
SHOP = cfg["SHOPIFY_SHOP"]; TOKEN = cfg["SHOPIFY_ADMIN_TOKEN"]; VER = cfg.get("SHOPIFY_API_VERSION", "2024-10")
GQL = f"https://{SHOP}/admin/api/{VER}/graphql.json"
HDR = {"X-Shopify-Access-Token": TOKEN, "Content-Type": "application/json"}
P = "gid://shopify/Product/7953126916147"
TITLE = "Celeste L'Amour UltraSculpt Leggings"


def gql(q, v=None):
    for a in range(8):
        r = requests.post(GQL, headers=HDR, json={"query": q, "variables": v or {}}, timeout=120)
        if r.status_code == 429:
            time.sleep(2 + a * 2); continue
        r.raise_for_status(); d = r.json()
        if "errors" in d:
            m = json.dumps(d["errors"])
            if "THROTTLED" in m.upper():
                time.sleep(3 + a * 2); continue
            raise RuntimeError(m[:400])
        return d["data"]
    raise RuntimeError("throttled")


def push(colour):
    q = {x["celeste"]: x for x in json.loads((ROOT / "GEN_QUEUE.json").read_text(encoding="utf-8"))}
    if colour not in q:
        raise SystemExit(f"unknown colour {colour!r}")
    files = sorted(Path(q[colour]["out"]).glob("*.png"))
    if not files:
        raise SystemExit(f"no images on disk for {colour}")
    state_p = ROOT / "SHOPIFY_UPLOAD_STATE.json"
    state = json.loads(state_p.read_text(encoding="utf-8")) if state_p.exists() else {}

    # 1. delete existing media for this colour
    old_ids = [v["media_id"] for v in state.values() if v["colour"] == colour]
    if old_ids:
        d = gql("""mutation($id:ID!,$ids:[ID!]!){productDeleteMedia(productId:$id,mediaIds:$ids){deletedMediaIds mediaUserErrors{field message}}}""",
                {"id": P, "ids": old_ids})["productDeleteMedia"]
        if d["mediaUserErrors"]:
            print("  delete errors", d["mediaUserErrors"][:2])
        for k in [k for k, v in state.items() if v["colour"] == colour]:
            state.pop(k)
        print(f"  removed {len(d['deletedMediaIds'])} old media")

    # 2. staged upload + create, with the theme's alt convention
    slug = colour.lower().replace(" ", "-").replace("'", "")
    items = [{"path": str(f), "seq": i, "filename": f"celeste_{slug}_{i:02d}.png",
              "alt": f"{TITLE} {i:02d} - {colour}"} for i, f in enumerate(files, 1)]
    STAGE = """mutation S($input:[StagedUploadInput!]!){stagedUploadsCreate(input:$input){stagedTargets{url resourceUrl parameters{name value}} userErrors{field message}}}"""
    CREATE = """mutation M($id:ID!,$media:[CreateMediaInput!]!){productCreateMedia(productId:$id,media:$media){media{id ... on MediaImage{alt}} mediaUserErrors{field message}}}"""
    t = gql(STAGE, {"input": [{"resource": "IMAGE", "filename": x["filename"], "mimeType": "image/png", "httpMethod": "POST"} for x in items]})["stagedUploadsCreate"]
    if t["userErrors"]:
        raise SystemExit(f"stage errors {t['userErrors']}")
    srcs = []
    for x, tt in zip(items, t["stagedTargets"]):
        form = [(pp["name"], (None, pp["value"])) for pp in tt["parameters"]]
        with open(x["path"], "rb") as fh:
            form.append(("file", (x["filename"], fh, "image/png")))
            r = requests.post(tt["url"], files=form, timeout=180)
        r.raise_for_status(); srcs.append(tt["resourceUrl"])
    d = gql(CREATE, {"id": P, "media": [{"mediaContentType": "IMAGE", "originalSource": s, "alt": x["alt"]} for s, x in zip(srcs, items)]})["productCreateMedia"]
    if d["mediaUserErrors"]:
        raise SystemExit(f"media errors {d['mediaUserErrors']}")
    new_ids = []
    for x, m in zip(items, d["media"]):
        state[x["path"]] = {"media_id": m["id"], "colour": colour, "seq": x["seq"]}; new_ids.append(m["id"])
    state_p.write_text(json.dumps(state, indent=1), encoding="utf-8")
    print(f"  uploaded {len(new_ids)} images")

    # 3. wait for processing, then link hero image to every variant of this colour
    for _ in range(20):
        st = gql("""query($id:ID!){product(id:$id){media(first:250){nodes{id status}}}}""", {"id": P})["product"]["media"]["nodes"]
        pend = [n for n in st if n["id"] in new_ids and n.get("status") not in ("READY", None)]
        if not pend:
            break
        time.sleep(4)
    vq = """query($id:ID!,$after:String){product(id:$id){variants(first:250,after:$after){nodes{id selectedOptions{name value} media(first:5){nodes{id}}} pageInfo{hasNextPage endCursor}}}}"""
    vs = []; after = None
    while True:
        dd = gql(vq, {"id": P, "after": after})["product"]["variants"]; vs += dd["nodes"]
        if not dd["pageInfo"]["hasNextPage"]:
            break
        after = dd["pageInfo"]["endCursor"]
    mine = [v for v in vs if any(o["name"].lower() == "color" and o["value"] == colour for o in v["selectedOptions"])]
    det = [{"variantId": v["id"], "mediaIds": [m["id"] for m in v["media"]["nodes"]]} for v in mine if v["media"]["nodes"]]
    if det:
        gql("""mutation($id:ID!,$m:[ProductVariantDetachMediaInput!]!){productVariantDetachMedia(productId:$id,variantMedia:$m){userErrors{field message}}}""", {"id": P, "m": det})
    app = [{"variantId": v["id"], "mediaIds": [new_ids[0]]} for v in mine]
    ue = gql("""mutation($id:ID!,$m:[ProductVariantAppendMediaInput!]!){productVariantAppendMedia(productId:$id,variantMedia:$m){userErrors{field message}}}""", {"id": P, "m": app})["productVariantAppendMedia"]["userErrors"]
    if ue:
        print("  link errors", ue[:2])
    print(f"  linked hero image to {len(mine)} variants")

    # 4. verify from Shopify's side
    d = gql("""query($id:ID!){product(id:$id){status options{name values} media(first:250){nodes{id ... on MediaImage{alt image{width height}}}}}}""", {"id": P})["product"]
    colours = {c.lower().strip() for o in d["options"] if "colo" in o["name"].lower() for c in o["values"]}
    got = [n for n in d["media"]["nodes"] if (n.get("alt") or "").split(" - ")[-1].strip().lower() == colour.lower()]
    leak = [n for n in d["media"]["nodes"] if (n.get("alt") or "").split(" - ")[-1].strip().lower() not in colours]
    ratios = {round(n["image"]["width"] / n["image"]["height"], 2) for n in got if n.get("image")}
    ok = d["status"] == "DRAFT" and len(got) == len(files) and not leak and ratios <= {0.75}
    print(f"  VERIFY status={d['status']} images={len(got)}/{len(files)} leak={len(leak)} ratios={ratios} -> {'PASS' if ok else 'FAIL'}")
    return ok


if __name__ == "__main__":
    ok = push(sys.argv[1]); sys.exit(0 if ok else 1)
