"""Fix: celeste-pdp.js hard-overwrites EVERY .pdp-promo-text with
"Bundle & Save More  >" on load, clobbering the metafield-driven pill until a
variant click rebuilds it. Make that override respect per-product metafield text.

  1. section: mark the metafield-driven pill span with data-promo-locked
     (all render points: mobile SSR, desktop SSR, and the variant-change JS const)
  2. celeste-pdp.js: retext only :not([data-promo-locked]) pills

Other products keep the "Bundle & Save More" rebrand; products that define
custom.pdp_promo_text (this one -> "Buy 2, Get 3 Free") now win on first paint.
"""
import json
import sys
import urllib.parse
import urllib.request

import halara_common as hc
import upload_shopify_draft as U

RUN_ROOT = hc.OUTPUT.parent
SEC_KEY = "sections/shopdev-halara-legging-product-page-new.liquid"
SEC_MIRROR = "sections__shopdev-halara-legging-product-page-new.liquid"
JS_KEY = "assets/celeste-pdp.js"
JS_MIRROR = "assets__celeste-pdp.js"

SEC_OLD = '<span class="pdp-promo-text">{{ mf_promo_text }}</span>'
SEC_NEW = '<span class="pdp-promo-text" data-promo-locked>{{ mf_promo_text }}</span>'

JS_OLD = ("document.querySelectorAll('.pdp-promo-text').forEach(function(el){ "
          "el.textContent='Bundle & Save More  ›'; });")
JS_NEW = ("document.querySelectorAll('.pdp-promo-text:not([data-promo-locked])')"
          ".forEach(function(el){ el.textContent='Bundle & Save More  ›'; });")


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

    # ---- 1. section ----
    sec = _req(base + "/themes/%s/assets.json?asset[key]=%s" % (theme["id"], urllib.parse.quote(SEC_KEY)),
               token)["asset"]["value"]
    n = sec.count(SEC_OLD)
    print("section: %d metafield pill spans found" % n)
    if n == 0 and SEC_NEW in sec:
        print("   already locked")
    else:
        if n < 2:
            raise SystemExit("expected >=2 pill spans (mobile+desktop+jsconst), got %d" % n)
        (RUN_ROOT / "theme_live" / "_orig" / SEC_MIRROR.replace(".liquid", ".PRE_PROMOLOCK.liquid")
         ).write_text(sec, encoding="utf-8")
        sec_new = sec.replace(SEC_OLD, SEC_NEW)
        if not dry:
            _req(base + "/themes/%s/assets.json" % theme["id"], token, "PUT",
                 {"asset": {"key": SEC_KEY, "value": sec_new}})
            (RUN_ROOT / "theme_live" / SEC_MIRROR).write_text(sec_new, encoding="utf-8")
        print("   locked %d spans %s" % (n, "(dry)" if dry else "PUT OK"))

    # ---- 2. celeste-pdp.js ----
    js = _req(base + "/themes/%s/assets.json?asset[key]=%s" % (theme["id"], urllib.parse.quote(JS_KEY)),
              token)["asset"]["value"]
    if JS_NEW in js:
        print("js: already patched")
    else:
        c = js.count(JS_OLD)
        print("js: override occurrences =", c)
        if c != 1:
            raise SystemExit("expected 1 override, got %d" % c)
        (RUN_ROOT / "theme_live" / "_orig" / (JS_MIRROR.replace(".js", ".PRE_PROMOLOCK.js"))
         ).write_text(js, encoding="utf-8")
        js_new = js.replace(JS_OLD, JS_NEW)
        if not dry:
            _req(base + "/themes/%s/assets.json" % theme["id"], token, "PUT",
                 {"asset": {"key": JS_KEY, "value": js_new}})
            (RUN_ROOT / "theme_live" / JS_MIRROR).write_text(js_new, encoding="utf-8")
        print("   scoped override %s" % ("(dry)" if dry else "PUT OK"))

    print("\nDONE%s" % (" (dry-run)" if dry else ""))


if __name__ == "__main__":
    main(sys.argv[1:])
