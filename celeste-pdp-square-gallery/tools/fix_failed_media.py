# -*- coding: utf-8 -*-
"""Re-create any media Shopify marked FAILED, keeping it in its original position.

Seen 2026-10-20: celeste-gallery-mobile-carbon-hero came back IMAGE_PROCESSING_FAILURE
("the uploaded image is corrupt") even though the same URL serves fine on the live page.
Retrying the fetch clears it; if it fails twice the bytes are pushed through a staged
upload instead of asking Shopify to fetch them.
"""
import os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql
from square_sets import parse, ALLOWED

UA = ("Mozilla/5.0 CelesteQA/1.0 (compatible; CelesteQAbot/1.0; "
      "+https://celestelamour.com/robots.txt)")
PID = int(sys.argv[1]) if len(sys.argv) > 1 else 8021324103731
GID = "gid://shopify/Product/%d" % PID
SCRATCH = os.path.join(os.environ.get("TEMP", "."), "celeste-media-fix")

Q = """query($id:ID!){ product(id:$id){ media(first:250){ nodes{ id status
  ... on MediaImage { alt } } } } }"""
DEL = """mutation($p:ID!,$ids:[ID!]!){ productDeleteMedia(productId:$p, mediaIds:$ids){
  deletedMediaIds mediaUserErrors{ message } } }"""
ADD = """mutation($p:ID!,$m:[CreateMediaInput!]!){ productCreateMedia(productId:$p, media:$m){
  media{ ... on MediaImage { id alt status } } mediaUserErrors{ field message } } }"""
STAGE = """mutation($in:[StagedUploadInput!]!){ stagedUploadsCreate(input:$in){
  stagedTargets{ url resourceUrl parameters{ name value } } userErrors{ message } } }"""
REORDER = """mutation($id:ID!,$moves:[MoveInput!]!){ productReorderMedia(id:$id, moves:$moves){
  job{ id } mediaUserErrors{ message } } }"""


def alt_to_url():
    sets, out = parse(), {}
    for c in ALLOWED:
        urls, labels = sets[c]
        for i, u in enumerate(urls):
            label = labels[i] if i < len(labels) else "Product photo %d" % (i + 1)
            out["%s - %s" % (c, label)] = u
    return out


def staged(url, alt):
    """Download the bytes ourselves and hand Shopify a staged file instead of a URL."""
    os.makedirs(SCRATCH, exist_ok=True)
    name = url.split("/")[-1].split("?")[0]
    path = os.path.join(SCRATCH, name)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    open(path, "wb").write(data)
    print("    downloaded %d bytes" % len(data))
    t = gql(STAGE, {"in": [{"filename": name, "mimeType": "image/png",
                            "resource": "IMAGE", "httpMethod": "POST",
                            "fileSize": str(len(data))}]})["stagedUploadsCreate"]
    if t["userErrors"]:
        raise SystemExit(t["userErrors"])
    tgt = t["stagedTargets"][0]
    body, boundary = [], "----celeste%d" % int(time.time())
    for p in tgt["parameters"]:
        body.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n"
                     % (boundary, p["name"], p["value"])).encode())
    body.append(("--%s\r\nContent-Disposition: form-data; name=\"file\"; filename=\"%s\"\r\n"
                 "Content-Type: image/png\r\n\r\n" % (boundary, name)).encode())
    body.append(data)
    body.append(("\r\n--%s--\r\n" % boundary).encode())
    payload = b"".join(body)
    req = urllib.request.Request(tgt["url"], data=payload, headers={
        "Content-Type": "multipart/form-data; boundary=%s" % boundary})
    with urllib.request.urlopen(req, timeout=180) as r:
        r.read()
    print("    staged upload ok")
    return tgt["resourceUrl"]


def main():
    urls = alt_to_url()
    nodes = gql(Q, {"id": GID})["product"]["media"]["nodes"]
    order = [m.get("alt") for m in nodes]
    failed = [m for m in nodes if m["status"] == "FAILED"]
    print("media=%d  failed=%d" % (len(nodes), len(failed)))
    if not failed:
        return
    for m in failed:
        alt = m.get("alt")
        src = urls.get(alt)
        print("  %s -> %s" % (alt, (src or "NO SOURCE")[-60:]))
        if not src:
            continue
        gql(DEL, {"p": GID, "ids": [m["id"]]})
        r = gql(ADD, {"p": GID, "m": [{"originalSource": src, "alt": alt,
                                       "mediaContentType": "IMAGE"}]})["productCreateMedia"]
        if r["mediaUserErrors"]:
            print("    retry rejected: %s" % r["mediaUserErrors"])
            continue
        new_id = r["media"][0]["id"]
        for _ in range(24):
            time.sleep(5)
            st = [n for n in gql(Q, {"id": GID})["product"]["media"]["nodes"]
                  if n["id"] == new_id]
            if st and st[0]["status"] == "READY":
                print("    re-fetch worked")
                break
            if st and st[0]["status"] == "FAILED":
                print("    re-fetch failed again; pushing the bytes instead")
                gql(DEL, {"p": GID, "ids": [new_id]})
                res = staged(src, alt)
                r2 = gql(ADD, {"p": GID, "m": [{"originalSource": res, "alt": alt,
                                                "mediaContentType": "IMAGE"}]})["productCreateMedia"]
                print("    staged create: %s" % (r2["mediaUserErrors"] or "ok"))
                break

    # put it back where it belongs in the colour run
    nodes = gql(Q, {"id": GID})["product"]["media"]["nodes"]
    want = [a for a in order if a in {n.get("alt") for n in nodes}]
    by_alt = {n.get("alt"): n["id"] for n in nodes}
    moves = [{"id": by_alt[a], "newPosition": str(i)} for i, a in enumerate(want) if a in by_alt]
    r = gql(REORDER, {"id": GID, "moves": moves})["productReorderMedia"]
    print("reorder: %s" % (r["mediaUserErrors"] or "queued"))


main()
