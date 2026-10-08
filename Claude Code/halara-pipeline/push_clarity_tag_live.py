"""Install the Microsoft Clarity tag directly in layout/theme.liquid.

Why: the Microsoft Clarity Shopify app's embed renders EMPTY on the storefront
(no tracking tag on any page) and its admin UI returns an Azure 403, so no data
is being collected. This injects the official Clarity snippet server-side,
independent of the app.

Guarded: skips injection at runtime if window.clarity already exists or a
clarity.ms/tag script is already on the page, so if the app embed starts
working again the project is never double-counted. Placed AFTER
{{ content_for_header }} (where app embeds inject) so that guard can see them.
"""
import json, sys, urllib.parse, urllib.request
import halara_common as hc
import upload_shopify_draft as U

KEY = "layout/theme.liquid"
MIRROR = "layout__theme.liquid"
RUN_ROOT = hc.OUTPUT.parent
PROJECT_ID = "y6f2n5nq5q"
MARKER = "CELESTE:CLARITY"

ANCHOR = "    {{ content_for_header }}\n"
SNIPPET = ANCHOR + """
    {%- comment -%} CELESTE:CLARITY — direct Microsoft Clarity tag. The app embed
      (shopify://apps/microsoft-clarity/blocks/clarity_js) was rendering empty, so no
      tag reached the storefront and Clarity recorded 0 sessions. Guarded against
      double-loading if the app embed ever starts emitting again. {%- endcomment -%}
    <script>
      (function () {
        try {
          if (window.clarity || document.querySelector('script[src*="clarity.ms/tag/"]')) return;
          (function (c, l, a, r, i, t, y) {
            c[a] = c[a] || function () { (c[a].q = c[a].q || []).push(arguments) };
            t = l.createElement(r); t.async = 1; t.src = "https://www.clarity.ms/tag/" + i;
            y = l.getElementsByTagName(r)[0]; y.parentNode.insertBefore(t, y);
          })(window, document, "clarity", "script", "__PID__");
        } catch (e) {}
      })();
    </script>
""".replace("__PID__", PROJECT_ID)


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
        raise SystemExit("ABORT: Clarity tag already installed.")
    n = live.count(ANCHOR)
    if n != 1:
        raise SystemExit("expected 1 content_for_header anchor, got %d" % n)
    (RUN_ROOT / "theme_live" / "_orig" / MIRROR.replace(".liquid", ".PRE_CLARITY.liquid")
     ).write_text(live, encoding="utf-8")
    patched = live.replace(ANCHOR, SNIPPET)
    assert patched.count("clarity.ms/tag/") == 1, "expected exactly one tag"
    assert patched.count(PROJECT_ID) == 1, "project id must appear once"
    print("patched (%+d bytes)" % (len(patched) - len(live)))
    if dry:
        i = patched.index(MARKER)
        print(patched[i - 60:i + 900])
        print("[dry-run] not pushed")
        return
    _req(base + "/themes/%s/assets.json" % theme["id"], token, "PUT",
         {"asset": {"key": KEY, "value": patched}})
    (RUN_ROOT / "theme_live" / MIRROR).write_text(patched, encoding="utf-8")
    print("PUT live OK + mirror synced")


if __name__ == "__main__":
    main(sys.argv[1:])
