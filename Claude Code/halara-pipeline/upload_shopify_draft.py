"""Test-upload up to 5 LEGGINGS products to Shopify as DRAFTS (connectivity +
rendering proof, NOT a launch).

SAFETY (hard-coded, non-negotiable):
  * default cap 5 (--max N to change, clamped to SAFETY_CEILING=500). Never unbounded.
  * Every product created/updated with status=DRAFT. Never ACTIVE.
  * Source is output/pilot/leggings-DRAFT-5.xlsx (already leggings-only, draft-shaped).

Credentials come ONLY from env (never hardcoded / never read from repo files):
  SHOPIFY_SHOP          e.g. your-store.myshopify.com
  SHOPIFY_ADMIN_TOKEN   custom-app Admin API token with write_products scope
  SHOPIFY_API_VERSION   optional, default 2024-10

Uses the GraphQL Admin API (products here have up to 125 variants, which exceeds
the REST 100-variant cap, so the new variant model is required).

Idempotent: if a handle already exists it is reused and its scalar fields +
metafields are re-applied; variants/media are not duplicated.

Usage:
  python upload_shopify_draft.py --dry-run     # parse + print payload, no network
  python upload_shopify_draft.py               # upload (needs env creds)
  python upload_shopify_draft.py --delete      # delete the products from the last run
"""
import os
import sys
import csv
import json
import time
import urllib.request
import urllib.error

import openpyxl
import halara_common as hc

LOG = hc.setup_logger("upload_shopify_draft")

DEFAULT_MAX = 5                       # default cap; --max can raise up to SAFETY_CEILING
SAFETY_CEILING = 500                  # never upload more than this in one run
XLSX = hc.OUTPUT / "pilot" / "leggings-DRAFT-5.xlsx"
RESULT = hc.OUTPUT / "pilot" / "shopify_upload_result.json"
API_VERSION = os.environ.get("SHOPIFY_API_VERSION", "2024-10")
VARIANT_BATCH = 100                   # productVariantsBulkCreate per-call cap
MEDIA_BATCH = 20

# Matrixify [type] -> Shopify metafield type (mostly identical).
TYPE_FIX = {"string": "single_line_text_field"}


# --------------------------------------------------------------------------- #
# Parse the DRAFT-5 xlsx into product payloads
# --------------------------------------------------------------------------- #
def parse_products(xlsx=XLSX, max_products=DEFAULT_MAX):
    wb = openpyxl.load_workbook(xlsx, read_only=True)
    ws = wb["Products"]
    it = ws.iter_rows(values_only=True)
    hdr = list(next(it))
    idx = {h: i for i, h in enumerate(hdr)}
    meta_cols = [h for h in hdr if h.startswith("Metafield: ")]

    def g(r, n):
        v = r[idx[n]]
        return "" if v is None else v

    groups = []
    order = []
    by_handle = {}
    for r in it:
        h = g(r, "Handle")
        if h not in by_handle:
            by_handle[h] = []
            order.append(h)
        by_handle[h].append(r)

    products = []
    for h in order[:max_products]:        # HARD STOP at max_products
        rows = by_handle[h]
        r0 = rows[0]
        variants, images, seen_img = [], [], set()
        for r in rows:
            if g(r, "Option1 Value"):
                variants.append({
                    "color": g(r, "Option1 Value"),
                    "size": g(r, "Option2 Value"),
                    "price": str(g(r, "Variant Price") or ""),
                    "compare_at": str(g(r, "Variant Compare At Price") or ""),
                    "sku": g(r, "Variant SKU"),
                    "image": g(r, "Variant Image"),
                })
            src = g(r, "Image Src")
            if src and src not in seen_img:
                seen_img.add(src)
                images.append({"src": src, "position": g(r, "Image Position"),
                               "alt": g(r, "Image Alt Text")})
        metafields = []
        for c in meta_cols:
            val = g(r0, c)
            if val in ("", None):
                continue
            body = c[len("Metafield: "):]
            ns_key, _, typ = body.partition(" [")
            typ = typ.rstrip("]").strip()
            ns, dot, key = ns_key.partition(".")
            if not dot or not key:
                # dotless SEO identifiers (title_tag/description_tag) are not
                # regular metafields -> skip (out of scope; not custom.pdp_*)
                continue
            metafields.append({
                "namespace": ns, "key": key,
                "type": TYPE_FIX.get(typ, typ), "value": str(val),
                "raw_type": typ,
            })
        products.append({
            "handle": h,
            "title": g(r0, "Title"),
            "vendor": g(r0, "Vendor"),
            "body_html": g(r0, "Body HTML"),
            "type": g(r0, "Type"),
            "template_suffix": g(r0, "Template Suffix"),
            "tags": [t.strip() for t in str(g(r0, "Tags")).split(",") if t.strip()],
            "option1_name": g(r0, "Option1 Name") or "Color",
            "option2_name": g(r0, "Option2 Name") or "Size",
            "variants": variants,
            "images": images,
            "metafields": metafields,
        })
    wb.close()
    return products


def is_reference_type(t):
    return "_reference" in t or t.endswith("reference")


# --------------------------------------------------------------------------- #
# GraphQL client (rate-limit aware)
# --------------------------------------------------------------------------- #
class Shopify:
    def __init__(self, shop, token, version):
        self.url = "https://%s/admin/api/%s/graphql.json" % (shop, version)
        self.shop = shop
        self.headers = {
            "Content-Type": "application/json",
            "X-Shopify-Access-Token": token,
            "Accept": "application/json",
        }

    def call(self, query, variables=None, tries=6):
        payload = json.dumps({"query": query, "variables": variables or {}}).encode()
        last = None
        for attempt in range(tries):
            try:
                req = urllib.request.Request(self.url, data=payload,
                                             headers=self.headers, method="POST")
                with urllib.request.urlopen(req, timeout=60) as resp:
                    obj = json.loads(resp.read().decode("utf-8", "replace"))
            except urllib.error.HTTPError as e:
                last = e
                if e.code == 429:
                    wait = float(e.headers.get("Retry-After", 2)) + attempt
                    LOG.warning("HTTP 429; sleeping %.1fs", wait)
                    time.sleep(wait)
                    continue
                body = e.read().decode("utf-8", "replace") if hasattr(e, "read") else ""
                raise RuntimeError("HTTP %d: %s" % (e.code, body[:300]))
            except urllib.error.URLError as e:
                last = e
                time.sleep(2 * (attempt + 1))
                continue
            # GraphQL-level throttle?
            errs = obj.get("errors")
            if errs and any("throttl" in json.dumps(e).lower() for e in errs):
                LOG.warning("GraphQL throttled; backing off")
                time.sleep(3 * (attempt + 1))
                continue
            # proactively pace using cost extensions
            cost = (obj.get("extensions") or {}).get("cost") or {}
            ts = cost.get("throttleStatus") or {}
            avail = ts.get("currentlyAvailable")
            restore = ts.get("restoreRate") or 50
            if avail is not None and avail < 200:
                time.sleep(min(2.0, (200 - avail) / max(restore, 1)))
            if errs:
                raise RuntimeError("GraphQL errors: %s" % json.dumps(errs)[:300])
            return obj["data"]
        raise RuntimeError("call failed after retries: %s" % last)


# --------------------------------------------------------------------------- #
# Mutations
# --------------------------------------------------------------------------- #
Q_FIND = """query($q:String!){products(first:1,query:$q){edges{node{id legacyResourceId status}}}}"""
Q_CREATE = """mutation($input:ProductInput!){productCreate(input:$input){
  product{id legacyResourceId} userErrors{field message}}}"""
Q_UPDATE = """mutation($input:ProductInput!){productUpdate(input:$input){
  product{id legacyResourceId} userErrors{field message}}}"""
Q_MEDIA = """mutation($pid:ID!,$media:[CreateMediaInput!]!){productCreateMedia(productId:$pid,media:$media){
  media{... on MediaImage{id image{url} status}} mediaUserErrors{field message}}}"""
Q_VARIANTS = """mutation($pid:ID!,$variants:[ProductVariantsBulkInput!]!,$strategy:ProductVariantsBulkCreateStrategy){
  productVariantsBulkCreate(productId:$pid,variants:$variants,strategy:$strategy){
  productVariants{id} userErrors{field message}}}"""
Q_METASET = """mutation($mf:[MetafieldsSetInput!]!){metafieldsSet(metafields:$mf){
  metafields{id} userErrors{field message code}}}"""
Q_VARCOUNT = """query($id:ID!){product(id:$id){variantsCount{count} mediaCount{count}}}"""
Q_DELETE = """mutation($input:ProductDeleteInput!){productDelete(input:$input){deletedProductId userErrors{field message}}}"""


def upload_product(sp, p):
    res = {"handle": p["handle"], "title": p["title"], "variants": 0,
           "images": 0, "metafields_set": 0, "metafields_failed": [],
           "mode": "create", "admin_url": None, "errors": []}

    # ---- idempotency: find existing by handle ----
    found = sp.call(Q_FIND, {"q": "handle:%s" % p["handle"]})
    edges = found["products"]["edges"]
    existing = edges[0]["node"] if edges else None

    product_options = [
        {"name": p["option1_name"],
         "values": [{"name": v} for v in _uniq(x["color"] for x in p["variants"])]},
        {"name": p["option2_name"],
         "values": [{"name": v} for v in _uniq(x["size"] for x in p["variants"])]},
    ]
    base_input = {
        "title": p["title"], "vendor": p["vendor"],
        "descriptionHtml": p["body_html"], "productType": p["type"],
        "tags": p["tags"], "status": "DRAFT",            # <<< always DRAFT
    }
    if p.get("template_suffix"):
        base_input["templateSuffix"] = p["template_suffix"]

    if existing:
        res["mode"] = "update"
        pid = existing["id"]
        sp.call(Q_UPDATE, {"input": dict(base_input, id=pid)})
        cnt = sp.call(Q_VARCOUNT, {"id": pid})["product"]
        res["variants"] = (cnt.get("variantsCount") or {}).get("count", 0)
        res["images"] = (cnt.get("mediaCount") or {}).get("count", 0)
        LOG.info("exists -> updated %s (%s); leaving %d variants / %d media as-is",
                 p["handle"], pid, res["variants"], res["images"])
    else:
        out = sp.call(Q_CREATE, {"input": dict(base_input, handle=p["handle"],
                                               productOptions=product_options)})
        ue = out["productCreate"]["userErrors"]
        if ue or not out["productCreate"]["product"]:
            res["errors"].append("productCreate: %s" % ue)
            return res
        pid = out["productCreate"]["product"]["id"]

        # ---- media ----
        url_to_media = {}
        for batch in _chunks(p["images"], MEDIA_BATCH):
            media_in = [{"originalSource": im["src"], "mediaContentType": "IMAGE",
                         "alt": im["alt"]} for im in batch]
            m = sp.call(Q_MEDIA, {"pid": pid, "media": media_in})
            mu = m["productCreateMedia"]["mediaUserErrors"]
            if mu:
                res["errors"].append("media: %s" % mu[:2])
            for im, node in zip(batch, m["productCreateMedia"]["media"]):
                if node and node.get("id"):
                    url_to_media[im["src"]] = node["id"]
            res["images"] += len([x for x in m["productCreateMedia"]["media"] if x])
            time.sleep(0.3)

        # ---- variants (new model, up to 2048) ----
        first = True
        for batch in _chunks(p["variants"], VARIANT_BATCH):
            vin = []
            for v in batch:
                item = {
                    "optionValues": [
                        {"name": v["color"], "optionName": p["option1_name"]},
                        {"name": v["size"], "optionName": p["option2_name"]},
                    ],
                    "price": v["price"] or "0",
                    "inventoryItem": {"sku": v["sku"]} if v["sku"] else None,
                    "inventoryPolicy": "CONTINUE",   # in-stock / purchasable
                }
                if v["compare_at"]:
                    item["compareAtPrice"] = v["compare_at"]
                mid = url_to_media.get(v["image"])
                if mid:
                    item["mediaId"] = mid
                vin.append({k: val for k, val in item.items() if val is not None})
            strat = "REMOVE_STANDALONE_VARIANT" if first else "DEFAULT"
            out = sp.call(Q_VARIANTS, {"pid": pid, "variants": vin, "strategy": strat})
            ue = out["productVariantsBulkCreate"]["userErrors"]
            if ue:
                res["errors"].append("variants: %s" % ue[:2])
            res["variants"] += len(out["productVariantsBulkCreate"]["productVariants"] or [])
            first = False
            time.sleep(0.4)

    # ---- metafields (value batched; references individually to flag) ----
    pid = pid if not existing else existing["id"]
    value_mf = [m for m in p["metafields"] if not is_reference_type(m["type"])]
    ref_mf = [m for m in p["metafields"] if is_reference_type(m["type"])]

    def mf_input(m):
        return {"ownerId": pid, "namespace": m["namespace"], "key": m["key"],
                "type": m["type"], "value": m["value"]}

    def set_each(items):
        # metafieldsSet is ATOMIC per call: one bad field fails the whole batch.
        # So set individually -> a bad field flags only itself, good fields land.
        for m in items:
            out = sp.call(Q_METASET, {"mf": [mf_input(m)]})
            if out["metafieldsSet"]["metafields"]:
                res["metafields_set"] += 1
            for e in out["metafieldsSet"]["userErrors"]:
                res["metafields_failed"].append(
                    {"metafield": "%s.%s" % (m["namespace"], m["key"]),
                     "type": m["type"], "message": e.get("message")})

    def set_list(items, batch_size):
        # fast path: try a batch; if it errors, fall back to per-field isolation.
        for batch in _chunks(items, batch_size):
            out = sp.call(Q_METASET, {"mf": [mf_input(m) for m in batch]})
            if out["metafieldsSet"]["userErrors"]:
                set_each(batch)
            else:
                res["metafields_set"] += len(out["metafieldsSet"]["metafields"] or [])

    set_list(value_mf, 25)
    set_each(ref_mf)   # references always per-field (bad GID flags just itself)

    legacy = pid.split("/")[-1]
    res["admin_url"] = "https://%s/admin/products/%s" % (sp.shop, legacy)
    res["product_gid"] = pid
    return res


def _uniq(seq):
    seen, out = set(), []
    for x in seq:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def _chunks(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i:i + n]


# --------------------------------------------------------------------------- #
def _creds():
    # Reads from .env (auto-loaded by halara_common) or real env; prompts/instructs
    # if missing. API_VERSION is re-read here so .env can override the default.
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    return shop, token


def do_delete():
    res = hc.read_json(RESULT, default=None)
    if not res:
        print("No %s from a prior run; nothing to delete." % RESULT)
        return 0
    shop, token = _creds()
    sp = Shopify(shop, token, API_VERSION)
    for p in res.get("products", []):
        gid = p.get("product_gid")
        if not gid:
            continue
        out = sp.call(Q_DELETE, {"input": {"id": gid}})
        d = out["productDelete"]["deletedProductId"]
        print("deleted %s -> %s" % (p["handle"], d))
    return 0


def main(argv):
    if "--delete" in argv:
        return do_delete()
    dry = "--dry-run" in argv
    xlsx = argv[argv.index("--xlsx") + 1] if "--xlsx" in argv else XLSX
    max_products = int(argv[argv.index("--max") + 1]) if "--max" in argv else DEFAULT_MAX
    max_products = max(1, min(max_products, SAFETY_CEILING))   # clamp to safety ceiling
    products = parse_products(xlsx=xlsx, max_products=max_products)
    assert len(products) <= max_products, "SAFETY: parsed more than the cap"
    print("Source: %s" % xlsx)
    print("Parsed %d products (cap %d, ceiling %d), all will be status=DRAFT.\n"
          % (len(products), max_products, SAFETY_CEILING))
    for p in products:
        nref = sum(1 for m in p["metafields"] if is_reference_type(m["type"]))
        print("  %-58s variants=%3d images=%3d metafields=%2d (ref=%d)"
              % (p["handle"][:58], len(p["variants"]), len(p["images"]),
                 len(p["metafields"]), nref))
    if dry:
        print("\n--dry-run: no network calls made. Set env creds and re-run to upload.")
        return 0

    shop, token = _creds()
    sp = Shopify(shop, token, API_VERSION)
    LOG.info("uploading to %s (api %s)", shop, API_VERSION)
    results = []
    for i, p in enumerate(products, 1):
        if i > max_products:
            break
        LOG.info("[%d/%d] %s", i, len(products), p["handle"])
        try:
            results.append(upload_product(sp, p))
        except Exception as e:
            LOG.error("FAILED %s: %s", p["handle"], e)
            results.append({"handle": p["handle"], "errors": [str(e)],
                            "admin_url": None})
    hc.write_json(RESULT, {"shop": shop, "api_version": API_VERSION,
                           "products": results})

    # ---- summary ----
    print("\n" + "=" * 74)
    print("SHOPIFY DRAFT UPLOAD SUMMARY  (status=DRAFT, invisible to customers)")
    print("=" * 74)
    tv = ti = tm = 0
    for r in results:
        tv += r.get("variants", 0); ti += r.get("images", 0); tm += r.get("metafields_set", 0)
        print("\n%s  [%s]" % (r["handle"], r.get("mode", "?")))
        print("  admin: %s" % r.get("admin_url"))
        print("  variants=%d images=%d metafields_set=%d"
              % (r.get("variants", 0), r.get("images", 0), r.get("metafields_set", 0)))
        if r.get("metafields_failed"):
            print("  metafields FAILED (%d):" % len(r["metafields_failed"]))
            for f in r["metafields_failed"][:12]:
                print("     - %s" % f)
        if r.get("errors"):
            print("  ERRORS: %s" % r["errors"])
    print("\nTOTAL: products=%d variants=%d images=%d metafields=%d"
          % (len(results), tv, ti, tm))
    print("\nDRAFT ADMIN URLS:")
    for r in results:
        if r.get("admin_url"):
            print("  %s" % r["admin_url"])
    print("\nThese are DRAFTS (status=draft, not published) -- invisible to customers.")
    print("To remove them after review:  python upload_shopify_draft.py --delete")
    print("(or in Admin: Products -> filter Status=Draft -> select -> Delete.)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
