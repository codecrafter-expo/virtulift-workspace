"""Upload branded images to the DRAFT product, ordered by colour, and attach to variants.

Never changes product status. Draft stays draft.
"""
import json, os, sys, time, mimetypes
from pathlib import Path
import requests

ENV = Path(r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env")
cfg = {}
for line in ENV.read_text(encoding="utf-8", errors="replace").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1); cfg[k.strip()] = v.strip().strip('"').strip("'")
SHOP = cfg["SHOPIFY_SHOP"]; TOKEN = cfg["SHOPIFY_ADMIN_TOKEN"]; VER = cfg.get("SHOPIFY_API_VERSION", "2024-10")
GQL = f"https://{SHOP}/admin/api/{VER}/graphql.json"
HDR = {"X-Shopify-Access-Token": TOKEN, "Content-Type": "application/json"}
PRODUCT = "gid://shopify/Product/7953126916147"

def gql(query, variables=None):
    for attempt in range(5):
        r = requests.post(GQL, headers=HDR, json={"query": query, "variables": variables or {}}, timeout=90)
        if r.status_code == 429:
            time.sleep(2 + attempt * 2); continue
        r.raise_for_status()
        d = r.json()
        if "errors" in d:
            raise RuntimeError(json.dumps(d["errors"])[:600])
        return d["data"]
    raise RuntimeError("throttled")

STAGE = """mutation S($input:[StagedUploadInput!]!){stagedUploadsCreate(input:$input){
 stagedTargets{url resourceUrl parameters{name value}} userErrors{field message}}}"""

CREATE = """mutation M($id:ID!,$media:[CreateMediaInput!]!){productCreateMedia(productId:$id,media:$media){
 media{id status ... on MediaImage{ id alt }} mediaUserErrors{field message} }}"""

def upload_batch(items):
    """items: list of dicts with path, filename, alt. Returns list of media ids in order."""
    inp = [{"resource": "IMAGE", "filename": it["filename"], "mimeType": "image/png", "httpMethod": "POST"} for it in items]
    d = gql(STAGE, {"input": inp})
    errs = d["stagedUploadsCreate"]["userErrors"]
    if errs: raise RuntimeError(f"stage errors: {errs}")
    targets = d["stagedUploadsCreate"]["stagedTargets"]
    sources = []
    for it, t in zip(items, targets):
        form = [(p["name"], (None, p["value"])) for p in t["parameters"]]
        with open(it["path"], "rb") as fh:
            form.append(("file", (it["filename"], fh, "image/png")))
            r = requests.post(t["url"], files=form, timeout=180)
        if r.status_code not in (200, 201, 204):
            raise RuntimeError(f"GCS upload failed {r.status_code} for {it['filename']}: {r.text[:200]}")
        sources.append(t["resourceUrl"])
    media = [{"mediaContentType": "IMAGE", "originalSource": s, "alt": it["alt"]}
             for s, it in zip(sources, items)]
    d = gql(CREATE, {"id": PRODUCT, "media": media})
    me = d["productCreateMedia"]["mediaUserErrors"]
    if me: raise RuntimeError(f"media errors: {me}")
    return [m["id"] for m in d["productCreateMedia"]["media"]]

def main():
    plan = json.loads(Path("SHOPIFY_UPLOAD_PLAN.json").read_text(encoding="utf-8"))
    state_path = Path("SHOPIFY_UPLOAD_STATE.json")
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
    todo = [p for p in plan if p["path"] not in state]
    print(f"{len(plan)} planned, {len(state)} already uploaded, {len(todo)} to go", flush=True)
    B = 5
    for i in range(0, len(todo), B):
        batch = todo[i:i + B]
        try:
            ids = upload_batch(batch)
        except Exception as e:
            print(f"  BATCH FAIL ({batch[0]['colour']}): {str(e)[:300]}", flush=True)
            state_path.write_text(json.dumps(state, indent=1), encoding="utf-8")
            continue
        for it, mid in zip(batch, ids):
            state[it["path"]] = {"media_id": mid, "colour": it["colour"], "seq": it["seq"]}
        state_path.write_text(json.dumps(state, indent=1), encoding="utf-8")
        print(f"  +{len(ids):2}  {batch[0]['colour']:22} ({len(state)}/{len(plan)})", flush=True)
    print("UPLOAD DONE", len(state), "media created")

if __name__ == "__main__":
    main()
