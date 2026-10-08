"""Inject Celeste L'Amour olive/cream brand CSS for the Kaching Bundles widget +
Kaching Cart drawer into the LIVE theme (layout/theme.liquid, before </head>).

Safe-by-design: GET live theme.liquid, assert the marker is absent (idempotent),
assert exactly one </head>, back up pristine, insert one <style> block before the
first </head>, PUT, sync mirror. Reverts by PUTting the backup.

  PYTHONUTF8=1 python push_kaching_brand_live.py --dry-run
  PYTHONUTF8=1 python push_kaching_brand_live.py
"""
import sys, json, urllib.request, urllib.error
import halara_common as hc
import upload_shopify_draft as U

ASSET_KEY = "layout/theme.liquid"
RUN_ROOT = hc.OUTPUT.parent
BACKUP = RUN_ROOT / "theme_live" / "_orig" / "layout__theme.PRE_KACHINGBRAND.liquid"
MIRROR = RUN_ROOT / "theme_live" / "layout__theme.liquid"
MARKER = "celeste-kaching-brand"

CSS = """
<style id="celeste-kaching-brand">
  /* Celeste L'Amour brand palette for Kaching Bundles + Cart */
  :root{ --cl-olive:#3B4A2E; --cl-olive-soft:#5b6b45; --cl-cream:#F3EFE6; --cl-line:#d8d2c4; --cl-muted:#9a937f; }

  /* ---- Bundle widget (PDP) ---- */
  .kaching-bundles__block-title{ color:var(--cl-olive)!important; letter-spacing:.04em; text-transform:uppercase; }
  .kaching-bundles__bar{ border:1.5px solid var(--cl-line)!important; border-radius:10px!important; }
  .kaching-bundles__bar--selected{
    border-color:var(--cl-olive)!important;
    box-shadow:0 0 0 1px var(--cl-olive) inset!important;
    background:var(--cl-cream)!important;
  }
  .kaching-bundles__bar-radio{ accent-color:var(--cl-olive)!important; }
  .kaching-bundles__bar-title{ color:#26261f!important; }
  /* "Most Popular" / save badge */
  .kaching-bundles__bar-label{
    background:var(--cl-olive)!important; color:var(--cl-cream)!important;
    border-radius:999px!important; letter-spacing:.03em;
  }
  .kaching-bundles__bar-price{ color:var(--cl-olive)!important; font-weight:600!important; }
  .kaching-bundles__bar-full-price{ color:var(--cl-muted)!important; }
  .kaching-bundles__timer,
  .kaching-bundles__timer-title,
  .kaching-bundles__timer-value{ color:var(--cl-olive)!important; }

  /* ---- Cart drawer ---- */
  .kaching-cart__heading{ color:var(--cl-olive)!important; }
  .kaching-cart__progress-bar-fill,
  .kaching-cart [class*="progress"][class*="fill"]{ background:var(--cl-olive)!important; }
  .kaching-cart [class*="upsell"] button,
  .kaching-cart__cta,
  .kaching-cart [class*="checkout"]{ background:var(--cl-olive)!important; border-color:var(--cl-olive)!important; }
  .kaching-cart [class*="save"]{ color:var(--cl-olive)!important; }
</style>
"""


def _req(url, token, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"X-Shopify-Access-Token": token, "Content-Type": "application/json"}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


def main(argv):
    dry = "--dry-run" in argv
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    base = "https://%s/admin/api/%s" % (shop, U.API_VERSION)
    main_theme = next((t for t in _req(base + "/themes.json", token)["themes"] if t["role"] == "main"))
    print("main theme:", main_theme["name"], main_theme["id"])

    url = base + "/themes/%s/assets.json?asset[key]=%s" % (main_theme["id"], ASSET_KEY)
    live = _req(url, token)["asset"]["value"]
    print("fetched %s (%d bytes)" % (ASSET_KEY, len(live)))

    if MARKER in live:
        raise SystemExit("ABORT: brand block already present (idempotent).")
    n = live.count("</head>")
    if n != 1:
        raise SystemExit("ABORT: expected exactly 1 </head>, found %d" % n)

    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    BACKUP.write_text(live, encoding="utf-8")
    patched = live.replace("</head>", CSS + "\n</head>", 1)
    print("inserted brand CSS (%+d bytes)" % (len(patched) - len(live)))

    if dry:
        print("[dry-run] not pushed.")
        return
    _req(base + "/themes/%s/assets.json" % main_theme["id"], token, method="PUT",
         body={"asset": {"key": ASSET_KEY, "value": patched}})
    print("PUT live OK")
    MIRROR.write_text(patched, encoding="utf-8")
    print("synced mirror. Revert by PUTting", BACKUP)


if __name__ == "__main__":
    main(sys.argv[1:])
