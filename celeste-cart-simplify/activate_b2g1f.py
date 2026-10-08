"""
Activate the per-product Buy 2 Get 1 Free function, and retire the native BXGY.

WHY THIS EXISTS INSTEAD OF A FEW CLICKS
---------------------------------------
An app discount cannot be created from the Shopify admin unless the app serves its own
embedded create page. Shopify always opens the app's `application_url` for one, and
celeste-checkout-functions still points at the placeholder
(https://shopify.dev/apps/default-app-home), which renders the
"Find this app in the pages where you work" dead end. So the discount is created over the
Admin API with a token belonging to THAT app - the shop's own admin token cannot do it,
because `discountAutomaticAppCreate` only accepts a functionId the CALLING app owns.

WHAT IT DOES, IN ONE RUN SO THERE IS NO OVERLAP
-----------------------------------------------
Both discounts are PRODUCT class and the native one has combinesWith.productDiscounts = true,
so while both are active they STACK - a 3-pack would earn two free units instead of one.
This creates the new one and deactivates the old one back to back, and if the create fails it
touches nothing.

PREREQUISITES
-------------
1. `write_discounts` is in the app's access_scopes (added 2026-10-06) AND the app has been
   redeployed and re-authorised on the shop so the scope is actually granted.
2. The client secret for app 6ff672402b91d1cfb9bfdb6f16814104 is readable from the env file
   below as CELESTE_FN_CLIENT_SECRET. It is never printed by this script.

    python activate_b2g1f.py            # dry run: shows what it WOULD do
    python activate_b2g1f.py --apply    # does it
"""
import io, json, sys, urllib.error, urllib.parse, urllib.request

ENV = "C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env"
CLIENT_ID = "6ff672402b91d1cfb9bfdb6f16814104"
API = "2025-10"

# The native Buy X Get Y this replaces. Collection-scoped, so it pools every eligible unit and
# hands the free ones to the cheapest product - which is the behaviour being retired.
NATIVE_BXGY = "gid://shopify/DiscountAutomaticNode/1466095829043"

TITLE = "Buy 2, Get 1 Free (per product)"
# Mirrors the native discount exactly, so the volume ladders and FALLSALE keep stacking the
# way they do today. Dropping productDiscounts here would silently stop the ladders combining.
COMBINES = {"orderDiscounts": True, "productDiscounts": True, "shippingDiscounts": True}

APPLY = "--apply" in sys.argv

env = {}
for line in io.open(ENV, encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()

SHOP = env["SHOPIFY_SHOP"]
# Process environment first, so the secret can be supplied for a single run without being
# written to disk at all. Falls back to the env file for unattended use.
import os
SECRET = os.environ.get("CELESTE_FN_CLIENT_SECRET") or env.get("CELESTE_FN_CLIENT_SECRET")
if not SECRET:
    sys.exit(
        "Missing CELESTE_FN_CLIENT_SECRET in %s\n"
        "Partner dashboard -> Apps -> celeste-checkout-functions -> Client credentials,\n"
        "then append a line  CELESTE_FN_CLIENT_SECRET=<secret>  to that file." % ENV
    )


def post(url, payload, headers):
    req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
    try:
        return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        sys.exit("HTTP %s on %s\n%s" % (e.code, url, e.read().decode()[:600]))


# --------------------------------------------------------------- token for the FUNCTION's app
tok = post(
    "https://%s/admin/oauth/access_token" % SHOP,
    json.dumps({"client_id": CLIENT_ID, "client_secret": SECRET,
                "grant_type": "client_credentials"}).encode(),
    {"Content-Type": "application/json"},
)
TOKEN = tok.get("access_token")
if not TOKEN:
    sys.exit("No access_token returned. Keys: %s" % list(tok))
print("got a client-credentials token for the app; scopes: %s" % tok.get("scope"))
if "write_discounts" not in (tok.get("scope") or ""):
    sys.exit("REFUSED: the granted scopes do not include write_discounts.\n"
             "Redeploy the app after the scope change and re-authorise it on the shop.")


def gql(q, v=None):
    d = post("https://%s/admin/api/%s/graphql.json" % (SHOP, API),
             json.dumps({"query": q, "variables": v or {}}).encode(),
             {"X-Shopify-Access-Token": TOKEN, "Content-Type": "application/json"})
    if d.get("errors"):
        sys.exit("GraphQL errors: %s" % json.dumps(d["errors"])[:600])
    return d["data"]


# --------------------------------------------------------------------------- find the function
fns = gql("{ shopifyFunctions(first:50){ nodes{ id title apiType } } }")["shopifyFunctions"]["nodes"]
print("\nfunctions this app owns:")
for f in fns:
    print("   %-40s %-28s %s" % (f["title"][:40], f["apiType"], f["id"]))

target = [f for f in fns if "b2g1f" in (f["title"] or "").lower()
          or "Buy 2 Get 1 Free" in (f["title"] or "")]
if not target:
    sys.exit("\nCould not find the b2g1f function above. Has `shopify app deploy` run since it "
             "was added?")
if len(target) > 1:
    sys.exit("\nMore than one candidate; refusing to guess: %s" % [f["title"] for f in target])
fn = target[0]
print("\nusing: %s  (%s)" % (fn["title"], fn["id"]))

if not APPLY:
    print("\nDRY RUN - nothing was changed. What --apply would do:")
    print("   1. create automatic app discount %r bound to that function" % TITLE)
    print("      combinesWith=%s, starts now, no end date" % COMBINES)
    print("   2. deactivate the native BXGY %s" % NATIVE_BXGY)
    raise SystemExit

# ------------------------------------------------------------------------------ create the new
created = gql("""
mutation($d: DiscountAutomaticAppInput!) {
  discountAutomaticAppCreate(automaticAppDiscount: $d) {
    automaticAppDiscount { discountId title status }
    userErrors { field message }
  }
}""", {"d": {
    "title": TITLE,
    "functionId": fn["id"],
    "combinesWith": COMBINES,
    "startsAt": "2020-01-01T00:00:00Z",   # already started; no scheduling gap
    "discountClasses": ["PRODUCT"],
}})["discountAutomaticAppCreate"]

if created["userErrors"]:
    sys.exit("create FAILED, nothing was deactivated: %s" % json.dumps(created["userErrors"]))
print("\ncreated: %s" % json.dumps(created["automaticAppDiscount"]))

# ------------------------------------------- only now retire the native one, so there is no gap
off = gql("""
mutation($id: ID!) {
  discountAutomaticDeactivate(id: $id) {
    automaticDiscountNode { id automaticDiscount { ... on DiscountAutomaticBxgy { title status } } }
    userErrors { field message }
  }
}""", {"id": NATIVE_BXGY})["discountAutomaticDeactivate"]

if off["userErrors"]:
    print("\n*** WARNING: the new discount is LIVE but the native BXGY is STILL ACTIVE.")
    print("*** Both are product discounts that combine - shoppers get DOUBLE free units.")
    print("*** Deactivate it by hand now: %s" % NATIVE_BXGY)
    sys.exit(json.dumps(off["userErrors"]))

print("deactivated native BXGY: %s" % json.dumps(off["automaticDiscountNode"]))
print("\nDone. Verify with a 3-leggings + 3-jeans cart: expect ONE free legging and ONE free "
      "jean, not two free leggings.")
