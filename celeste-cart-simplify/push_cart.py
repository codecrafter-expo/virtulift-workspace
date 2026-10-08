"""
Push the patched cart files to the sandbox theme.

HARD GUARD: refuses any theme whose role is not 'unpublished'. The live theme is
never a valid target for this script - publishing is the owner's action, in the
Shopify admin, by hand.
"""
import io, json, os, sys, urllib.request, urllib.error

TARGET = 146156912691  # "CART SIMPLIFY - from live Oct 5 (DO NOT PUBLISH)"
ROOT = "C:/Users/keita/OneDrive/Desktop/celeste-cart-simplify/new/"
# SECTION BEFORE TEMPLATE, always. Shopify strips any template setting its section schema
# does not yet know about, so uploading cart.json first silently drops every new setting.
FILES = [
    "sections/hl-bag.liquid",
    "sections/hl-quick-data.liquid",   # the quick-view payload
    "templates/cart.json",
    "templates/cart.halara.json",   # /cart?view=halara - the canonical cart
    "snippets/hl-header.liquid",
    "snippets/hl-bag-line.liquid",
    "snippets/hl-bag-pack.liquid",   # new file
    "snippets/hl-rec-card.liquid",
    "assets/hl-bag.css",
    "assets/hl-bag.js",
    "assets/hl-quick.css",
    "assets/hl-quick.js",
]

env = {}
for line in io.open("C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env", encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
SHOP, TOKEN = env["SHOPIFY_SHOP"], env["SHOPIFY_ADMIN_TOKEN"]


def api(method, path, payload=None):
    req = urllib.request.Request(
        "https://%s/admin/api/2024-10/%s" % (SHOP, path),
        data=json.dumps(payload).encode() if payload else None,
        headers={"X-Shopify-Access-Token": TOKEN, "Content-Type": "application/json"},
        method=method)
    try:
        return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        sys.exit("HTTP %s on %s %s\n%s" % (e.code, method, path, e.read().decode()[:900]))


theme = api("GET", "themes/%d.json" % TARGET)["theme"]
print("target: %d  role=%s  name=%s" % (theme["id"], theme["role"], theme["name"]))
if theme["role"] != "unpublished":
    sys.exit("REFUSED: target role is %r, not 'unpublished'. Never write the live theme." % theme["role"])

for f in FILES:
    value = io.open(ROOT + f, encoding="utf-8", newline="").read()
    api("PUT", "themes/%d/assets.json" % TARGET, {"asset": {"key": f, "value": value}})
    print("  pushed %-32s %7d B" % (f, len(value)))

print("\nread-back check:")
import time
import urllib.parse



def _norm_json(text):
    """Parse a JSON template and drop the empty keys Shopify strips on upload."""
    data = json.loads(text)
    for sec in (data.get("sections") or {}).values():
        if not sec.get("blocks"):
            sec.pop("blocks", None)
        if not sec.get("block_order"):
            sec.pop("block_order", None)
    return data


def fetch(f):
    return api("GET", "themes/%d/assets.json?%s" % (TARGET, urllib.parse.urlencode({"asset[key]": f})))["asset"]["value"]


ok = True
for f in FILES:
    want = io.open(ROOT + f, encoding="utf-8", newline="").read()
    # An asset PUT settles asynchronously: an immediate GET can still serve the PREVIOUS
    # version. Retry before calling it a mismatch, or every push reports a false alarm.
    for attempt in range(4):
        got = fetch(f)
        if got == want:
            break
        time.sleep(1.5)
    if got == want:
        note = "identical"
    elif f.endswith(".json") and _norm_json(got) == _norm_json(want):
        # Shopify normalises JSON templates: it reformats whitespace and DROPS empty
        # "blocks" / "block_order" keys. Both are semantically identical, so compare
        # the normalised data rather than the bytes.
        note = "identical (JSON normalised, %d vs %d B)" % (len(got), len(want))
    else:
        note = "MISMATCH (%d vs %d B)" % (len(got), len(want))
        ok = False
    print("  %-32s %s" % (f, note))
print("\nALL MATCH" if ok else "\nSOME FILES DID NOT MATCH")
