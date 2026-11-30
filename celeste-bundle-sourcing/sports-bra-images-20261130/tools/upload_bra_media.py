# -*- coding: utf-8 -*-
"""Give the single sports bra its product images, one per colour.

Product 8085767815219 "UltraSculpt(TM) Sports Bra" is what the three-bra pack
card actually adds to the cart, and it has NO media and NO variant images - which
is why every bra line renders as a blank placeholder in the bag and at checkout,
while the legging lines show photos. Shopify takes a line's image from the variant
first and the product's featured image second; with neither, there is nothing to
draw.

Each image is a single bra cut out of the matching 3-pack photo (those are flat
lays of three bras on white), so the colour a shopper sees is the colour they
bought. Provenance: the pack photos are the supplier's Amazon listing images,
already live on the 3-pack product - these crops are the same asset, not new
photography.

usage: python mr_bra_media.py [--confirm]
"""
import io, json, mimetypes, os, sys, time, urllib.request
import mr_lib

PRODUCT = "gid://shopify/Product/8085767815219"
SRC = os.path.join("bra-src", "picked")
CONFIRM = "--confirm" in sys.argv
# Black first: with no media on the product, the first one becomes the featured
# image, and Black is the colour the pack card defaults to.
ORDER = ["Black", "Grey", "Light Grey", "White", "Blue", "Dark Blue", "Colony Blue",
         "Green", "Quetzal Green", "Brown", "Plum Red", "Red"]
picked = {p["colour"]: p for p in json.load(io.open(os.path.join(SRC, "index.json")))}
for _p in picked.values():
    _p["file"] = os.path.join("bra-src", _p["file"])  # index.json paths are relative to bra-src
assert set(ORDER) == set(picked), (sorted(set(ORDER) ^ set(picked)))

QP = """query($id:ID!){ product(id:$id){ title handle status
  media(first:50){ nodes{ id ... on MediaImage { alt } } }
  options{ name optionValues{ name } }
  variants(first:250){ nodes{ id legacyResourceId title image{ url }
    selectedOptions{ name value } } } } }"""
p = mr_lib.gql(QP, {"id": PRODUCT})["product"]
colour_of = {}
for v in p["variants"]["nodes"]:
    c = next((o["value"] for o in v["selectedOptions"] if o["name"].lower() in ("colour", "color")), None)
    colour_of.setdefault(c, []).append(v["id"])
print("%s  [%s]  media=%d  variants=%d in %d colours"
      % (p["handle"], p["status"], len(p["media"]["nodes"]),
         len(p["variants"]["nodes"]), len(colour_of)))
missing = [c for c in colour_of if c not in picked]
assert not missing, "no image prepared for: %s" % missing
for colour in ORDER:
    f = picked[colour]["file"]
    assert os.path.exists(f), f
    print("   %-14s %-28s %8d bytes  %d variants"
          % (colour, os.path.basename(f), os.path.getsize(f), len(colour_of[colour])))

if p["media"]["nodes"]:
    print("")
    print("product already has %d media - inspect before adding more" % len(p["media"]["nodes"]))
    for m in p["media"]["nodes"]:
        print("    %s  alt=%r" % (m["id"], m.get("alt")))
if not CONFIRM:
    print("")
    print("DRY RUN - pass --confirm to upload and wire the variants")
    raise SystemExit(0)

# ---------------------------------------------------------------- staged upload
STAGE = """mutation($input:[StagedUploadInput!]!){ stagedUploadsCreate(input:$input){
  stagedTargets{ url resourceUrl parameters{ name value } } userErrors{ field message } } }"""
inputs = [{"filename": os.path.basename(picked[c]["file"]), "mimeType": "image/jpeg",
           "resource": "IMAGE", "httpMethod": "POST", "fileSize": str(os.path.getsize(picked[c]["file"]))}
          for c in ORDER]
st = mr_lib.gql(STAGE, {"input": inputs})["stagedUploadsCreate"]
assert not st["userErrors"], st["userErrors"]
targets = st["stagedTargets"]
assert len(targets) == len(ORDER), len(targets)

def post_multipart(url, fields, filename, data):
    boundary = "----celeste%d" % int(time.time() * 1000)
    body = io.BytesIO()
    for k, v in fields:
        body.write(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n"
                    % (boundary, k, v)).encode())
    body.write(("--%s\r\nContent-Disposition: form-data; name=\"file\"; filename=\"%s\"\r\n"
                "Content-Type: image/jpeg\r\n\r\n" % (boundary, filename)).encode())
    body.write(data)
    body.write(("\r\n--%s--\r\n" % boundary).encode())
    req = urllib.request.Request(url, data=body.getvalue(), method="POST", headers={
        "Content-Type": "multipart/form-data; boundary=%s" % boundary,
        "User-Agent": "CelesteOps (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.status

media_input = []
for colour, target in zip(ORDER, targets):
    path = picked[colour]["file"]
    status = post_multipart(target["url"], [(x["name"], x["value"]) for x in target["parameters"]],
                            os.path.basename(path), io.open(path, "rb").read())
    print("uploaded %-14s HTTP %s" % (colour, status))
    media_input.append({"originalSource": target["resourceUrl"], "alt": colour,
                        "mediaContentType": "IMAGE"})

CREATE = """mutation($id:ID!,$media:[CreateMediaInput!]!){ productCreateMedia(productId:$id, media:$media){
  media{ ... on MediaImage { id alt status } } mediaUserErrors{ field message code } } }"""
cm = mr_lib.gql(CREATE, {"id": PRODUCT, "media": media_input})["productCreateMedia"]
assert not cm["mediaUserErrors"], cm["mediaUserErrors"]
print("created %d media" % len(cm["media"]))

# Media must finish processing before it can be attached to a variant.
ready = {}
for _ in range(30):
    cur = mr_lib.gql("""query($id:ID!){ product(id:$id){ media(first:50){ nodes{
      id status ... on MediaImage { alt image{ url width height } } } } } }""",
                     {"id": PRODUCT})["product"]["media"]["nodes"]
    ready = {m["alt"]: m for m in cur if m.get("alt") and m["status"] == "READY"}
    if len(ready) >= len(ORDER):
        break
    time.sleep(4)
print("media READY: %d/%d" % (len(ready), len(ORDER)))
assert len(ready) >= len(ORDER), sorted(set(ORDER) - set(ready))

APPEND = """mutation($id:ID!,$vm:[ProductVariantAppendMediaInput!]!){
  productVariantAppendMedia(productId:$id, variantMedia:$vm){
    productVariants{ id } userErrors{ field message } } }"""
vm = [{"variantId": vid, "mediaIds": [ready[colour]["id"]]}
      for colour, vids in colour_of.items() for vid in vids]
for i in range(0, len(vm), 50):
    res = mr_lib.gql(APPEND, {"id": PRODUCT, "vm": vm[i:i + 50]})["productVariantAppendMedia"]
    assert not res["userErrors"], res["userErrors"]
    print("attached media to %d variants" % len(res["productVariants"]))

after = mr_lib.gql(QP, {"id": PRODUCT})["product"]
bad = []
for v in after["variants"]["nodes"]:
    c = next((o["value"] for o in v["selectedOptions"] if o["name"].lower() in ("colour", "color")), None)
    url = (v.get("image") or {}).get("url")
    if not url:
        bad.append((v["legacyResourceId"], c, "no image"))
print("")
print("variants with an image: %d/%d" % (len(after["variants"]["nodes"]) - len(bad),
                                         len(after["variants"]["nodes"])))
for b in bad[:10]:
    print("   MISSING %s %s" % (b[0], b[1]))
io.open("bra-media-after.json", "w", encoding="utf-8", newline="\n").write(json.dumps(
    {"product": PRODUCT, "media": [{"alt": m["alt"], "id": m["id"],
                                    "url": m["image"]["url"]} for m in ready.values()],
     "variantsWithoutImage": bad}, indent=2) + "\n")
print("")
print("the bra lines will now show the colour the shopper bought" if not bad
      else "*** some variants still have no image ***")
raise SystemExit(1 if bad else 0)
