"""Phase 4a - upload the owner-supplied offer-module artwork to Shopify Files.

Only the five images the offer module actually needs are uploaded. The six colourway
PNGs are NOT uploaded: every V6 variant already carries the identical store image
(celeste-gallery-mobile-<slug>-hero-20261014), which the reference app.js itself falls
back to, so the module reads those from the product instead of duplicating them.

Names are V6-specific (us-v6-*) so no original V3 asset name is overwritten.
Idempotent: an already-uploaded file with the same name is reused.
Uploading a file changes no live surface.
"""
import hashlib
import json
import mimetypes
import pathlib
import sys
import time
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sapi  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "package" / "offer-reference" / "assets"
if not SRC.exists():  # heavy assets live only in the main checkout, not in a worktree
    SRC = pathlib.Path(r"C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing"
                       r"\v6-claude-handoff\package\offer-reference\assets")
OUT = ROOT / "build"
OUT.mkdir(exist_ok=True)

WANTED = {
    "leggings-model-cutout.png": "us-v6-leggings-model-cutout",
    "free-gifts-duo.png": "us-v6-free-gifts-duo",
    "free-gifts-trio.png": "us-v6-free-gifts-trio",
    "gift-shorts.png": "us-v6-gift-shorts",
    "gift-flare.png": "us-v6-gift-flare",
}

ALT = {
    "us-v6-leggings-model-cutout": "UltraSculpt black high-waisted pocket leggings on a model",
    "us-v6-free-gifts-duo": "Free leggings pair and black pocket shorts photographed together",
    "us-v6-free-gifts-trio": "Free leggings pair, black pocket shorts and black flare leggings photographed together",
    "us-v6-gift-shorts": "Free black pocket shorts",
    "us-v6-gift-flare": "Free black flare leggings",
}


def find_existing(name):
    d = sapi.gql(
        """query($q: String!){ files(first: 10, query: $q){
             nodes{ id fileStatus alt ... on MediaImage{ image{ url width height } } } } }""",
        {"q": f"filename:{name}*"},
    )
    return d["files"]["nodes"]


def upload(path, name):
    data = path.read_bytes()
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    filename = f"{name}.png"
    staged = sapi.gql(
        """mutation($input: [StagedUploadInput!]!){
             stagedUploadsCreate(input: $input){
               stagedTargets{ url resourceUrl parameters{ name value } }
               userErrors{ field message }
             }
           }""",
        {"input": [{"filename": filename, "mimeType": mime,
                    "resource": "FILE", "httpMethod": "POST",
                    "fileSize": str(len(data))}]},
    )["stagedUploadsCreate"]
    if staged["userErrors"]:
        raise SystemExit(json.dumps(staged["userErrors"]))
    tgt = staged["stagedTargets"][0]

    # multipart/form-data POST to the staged target
    boundary = "----celestev6" + hashlib.sha1(filename.encode()).hexdigest()[:16]
    body = b""
    for p in tgt["parameters"]:
        body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"{p['name']}\"\r\n\r\n"
                 f"{p['value']}\r\n").encode()
    body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; "
             f"filename=\"{filename}\"\r\nContent-Type: {mime}\r\n\r\n").encode()
    body += data + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(tgt["url"], data=body,
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=300) as r:
        if r.status not in (200, 201, 204):
            raise SystemExit(f"staged upload HTTP {r.status}")

    created = sapi.gql(
        """mutation($files: [FileCreateInput!]!){
             fileCreate(files: $files){
               files{ id fileStatus alt ... on MediaImage{ image{ url width height } } }
               userErrors{ field message }
             }
           }""",
        {"files": [{"originalSource": tgt["resourceUrl"], "contentType": "IMAGE",
                    "alt": ALT[name], "filename": filename}]},
    )["fileCreate"]
    if created["userErrors"]:
        raise SystemExit(json.dumps(created["userErrors"]))
    return created["files"][0]


def main():
    print("source dir:", SRC)
    result = {}
    for src_name, v6_name in WANTED.items():
        p = SRC / src_name
        if not p.exists():
            raise SystemExit("missing source asset: " + str(p))
        existing = [n for n in find_existing(v6_name)]
        if existing:
            node = existing[0]
            print(f"RESUME {v6_name}: already on Files ({node['id']})")
        else:
            print(f"uploading {src_name} -> {v6_name}.png ({p.stat().st_size} bytes)")
            node = upload(p, v6_name)
        # The CDN url appears once processing finishes.
        for _ in range(30):
            if node.get("image") and node["image"].get("url"):
                break
            time.sleep(3)
            node = sapi.gql(
                """query($id: ID!){ node(id:$id){ ... on MediaImage{ id fileStatus alt
                     image{ url width height } } } }""", {"id": node["id"]})["node"]
        img = node.get("image") or {}
        result[v6_name] = {
            "file_id": node["id"], "status": node.get("fileStatus"), "alt": node.get("alt"),
            "url": img.get("url"), "width": img.get("width"), "height": img.get("height"),
            "source": src_name,
            "source_sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
        }
        print("   ->", img.get("url"))

    (OUT / "v6-file-map.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("wrote", OUT / "v6-file-map.json")


if __name__ == "__main__":
    main()
