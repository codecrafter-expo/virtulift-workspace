# -*- coding: utf-8 -*-
"""Clear endsAt on the V10 bundle's Function discount, as the app that owns it.

An app discount's own fields are writable only by the app that created it: the
merchant token answers "Discount does not exist", and the merchant-side
discountAutomaticActivate fails outright while endsAt sits in the past.

Mints a client-credentials Admin token for celeste-checkout-functions (the
documented path for this app), prints only scope names and outcomes - never the
secret or the token - and deletes the credential file afterwards.

usage: python mr_appfix.py [--confirm] [--rollback]
"""
import io, json, os, re, sys, urllib.request
import mr_lib

ENV = ".appenv"
AUTO = "gid://shopify/DiscountAutomaticNode/1468850700339"
NODE = "gid://shopify/DiscountNode/1468850700339"
CONFIRM = "--confirm" in sys.argv
ROLLBACK = "--rollback" in sys.argv
SHOP = mr_lib.SHOP
VERSION = "2025-10"


def post(url, payload, headers):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def form_post(url, fields):
    body = "&".join("%s=%s" % (k, v) for k, v in fields.items()).encode()
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


text = io.open(ENV, encoding="utf-8", errors="replace").read()
key = re.search(r"SHOPIFY_API_KEY\s*=\s*(\S+)", text).group(1).strip().strip('"')
secret = re.search(r"SHOPIFY_API_SECRET\s*=\s*(\S+)", text).group(1).strip().strip('"')
assert key and secret
print("app client id: %s...%s" % (key[:6], key[-4:]))

tok = form_post("https://%s/admin/oauth/access_token" % SHOP,
                {"client_id": key, "client_secret": secret, "grant_type": "client_credentials"})
token = tok.get("access_token")
assert token, {k: v for k, v in tok.items() if k != "access_token"}
print("minted an app-scoped token; granted scopes: %s" % tok.get("scope"))

H = {"Content-Type": "application/json", "X-Shopify-Access-Token": token,
     "User-Agent": "CelesteOps (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)"}
URL = "https://%s/admin/api/%s/graphql.json" % (SHOP, VERSION)

scopes = post(URL, {"query": "{ currentAppInstallation { accessScopes { handle } } }"}, H)
have = sorted(s["handle"] for s in
              (scopes.get("data") or {}).get("currentAppInstallation", {}).get("accessScopes", []))
print("installed scopes: %s" % have)
can_write = "write_discounts" in have
print("write_discounts granted: %s" % can_write)

if not can_write:
    print("")
    print("STOP: this app cannot write discounts. Reactivating needs either the scope")
    print("added to the app (a re-consent and another full app deploy) or one click in")
    print("the Shopify admin on the discount itself.")
    os.remove(ENV)
    raise SystemExit(3)

before = mr_lib.gql("""query($id:ID!){ discountNode(id:$id){ discount{
  ... on DiscountAutomaticApp { title status startsAt endsAt } } } }""",
                    {"id": NODE})["discountNode"]["discount"]
print("before: %s" % before)
if not CONFIRM:
    print("DRY RUN - pass --confirm to write")
    os.remove(ENV)
    raise SystemExit(0)

M = """mutation($id:ID!,$d:DiscountAutomaticAppInput!){
  discountAutomaticAppUpdate(id:$id, automaticAppDiscount:$d){
    automaticAppDiscount{ ... on DiscountAutomaticApp { title status startsAt endsAt } }
    userErrors{ field message code } } }"""
ends = before["endsAt"] if ROLLBACK else None
out = post(URL, {"query": M, "variables": {"id": AUTO, "d": {"endsAt": ends}}}, H)
res = (out.get("data") or {}).get("discountAutomaticAppUpdate") or {}
print("errors: %s" % (out.get("errors") or res.get("userErrors")))
os.remove(ENV)
after = mr_lib.gql("""query($id:ID!){ discountNode(id:$id){ discount{
  ... on DiscountAutomaticApp { title status startsAt endsAt
    appDiscountType{ functionId } combinesWith{ productDiscounts } discountClasses } } } }""",
                   {"id": NODE})["discountNode"]["discount"]
print("after:  %s" % after)
