"""Fix: celeste-pdp.js sweeps every text node matching /Buy 2,? Get 1 Free/ and
rewrites it to "Bundle & Save More" -- which also hits the KACHING BUNDLE BAR
(span.kaching-bundles__bar-title), turning the real offer into
"Bundle & Save More!". Whether it lands is a race (init runs at DOMContentLoaded
AND at 1200ms) vs. the async Kaching widget, so some PDPs looked correct.

Exclude Kaching-owned DOM from the rewrite so the app always renders its own
offer text. The theme's own surfaces (cross-sell tabs, offering cards, promo
pill) keep the rebrand exactly as before.
"""
import json
import sys
import urllib.parse
import urllib.request

import halara_common as hc
import upload_shopify_draft as U

KEY = "assets/celeste-pdp.js"
MIRROR = "assets__celeste-pdp.js"
RUN_ROOT = hc.OUTPUT.parent
MARKER = "kaching"

OLD = ("if(nd.nodeValue && reTest.test(nd.nodeValue) && "
       "!(nd.parentElement && nd.parentElement.closest('.cr-review-list, .cr-reviews'))) hits.push(nd);")
NEW = ("if(nd.nodeValue && reTest.test(nd.nodeValue) && "
       "!(nd.parentElement && nd.parentElement.closest("
       "'.cr-review-list, .cr-reviews, [class*=\"kaching\"], kaching-bundle, "
       "kaching-bundles-block, kaching-popup-v2, kaching-cart'))) hits.push(nd);")


def _req(url, token, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    h = {"X-Shopify-Access-Token": token, "Content-Type": "application/json"}
    return json.loads(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=h, method=method), timeout=120).read())


def main(argv):
    dry = "--dry-run" in argv
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    base = "https://%s/admin/api/%s" % (shop, U.API_VERSION)
    theme = next(t for t in _req(base + "/themes.json", token)["themes"] if t["role"] == "main")
    print("main theme:", theme["name"], theme["id"])
    live = _req(base + "/themes/%s/assets.json?asset[key]=%s" % (theme["id"], urllib.parse.quote(KEY)),
                token)["asset"]["value"]
    print("fetched %s (%d bytes)" % (KEY, len(live)))
    if MARKER in live:
        raise SystemExit("ABORT: already excludes kaching.")
    n = live.count(OLD)
    if n != 1:
        raise SystemExit("expected 1 anchor, got %d" % n)
    (RUN_ROOT / "theme_live" / "_orig" / MIRROR.replace(".js", ".PRE_KACHINGEXCL.js")
     ).write_text(live, encoding="utf-8")
    patched = live.replace(OLD, NEW)
    print("patched (%+d bytes)" % (len(patched) - len(live)))
    if dry:
        print("[dry-run]")
        return
    _req(base + "/themes/%s/assets.json" % theme["id"], token, "PUT",
         {"asset": {"key": KEY, "value": patched}})
    (RUN_ROOT / "theme_live" / MIRROR).write_text(patched, encoding="utf-8")
    print("PUT live OK + mirror synced")


if __name__ == "__main__":
    main(sys.argv[1:])
