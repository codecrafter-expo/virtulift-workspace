"""Make sb-cart (the attached bag) the only cart on a Celeste theme.

    python apply_universal_cart.py --theme <theme_id>            # dry run
    python apply_universal_cart.py --theme <theme_id> --apply

Refuses to touch the LIVE theme unless --i-know-this-is-live is also passed.
Writes a byte-for-byte backup of every file it changes before changing it.
"""
import argparse, datetime, json, os, sys
sys.path.insert(0, os.environ.get("SB_LIB", r"C:\Users\keita\AppData\Local\Temp\claude\becbb8ec49427274\9b549e8a-fd92-4a4f-9d2a-8b2363dec80e\scratchpad"))
import mr_lib as M

HERE   = os.path.dirname(os.path.abspath(__file__))
ROUTER = os.path.join(HERE, "..", "snippets", "sb-cart-router.liquid")

TC_TEMPLATES = ["templates/product.amazon-bra.json", "templates/product.amazon-bundles.json",
                "templates/product.amazon-socks.json", "templates/product.amazon-true-classic.json",
                "templates/product.true-classic.json"]

# ---------------------------------------------------------------- theme.liquid
A_OLD = """{%- assign sb_bag_cart = false -%}
    {%- if template.name == 'cart' -%}
      {%- for sb_item in cart.items -%}
        {%- if sb_item.properties._sb_set != blank or sb_item.properties._sb_addon != blank -%}
          {%- assign sb_bag_cart = true -%}
          {%- break -%}
        {%- endif -%}
      {%- endfor -%}
    {%- endif -%}"""

A_NEW = """{%- comment -%}
      2026-12-13: THE CART PAGE BELONGS TO SB-CART, FULL STOP.

      The block below used to ask whether the cart carried a line THIS bag had built
      (_sb_set or _sb_addon) and handed everything else to hl-bag. That split the store
      in two: measured on the live catalogue the same day, 3 of 61 active products
      reached this bag and 58 reached the Halara one, so which bag a shopper saw
      depended on which product they happened to click.

      It is now unconditional. Every /cart view renders sb-cart - including
      /cart?view=halara and /cart?view=purple-legacy, because Shopify resolves ?view
      to templates/cart.<view>.json and this layout replaces content_for_layout for
      all of them. That is what takes the other bags out of reach rather than merely
      out of the way.

      THE THREE SUFFIXES BELOW ARE NOT CARTS. templates/cart.hl-checkout.json,
      cart.address.json and cart.review.json are the steps of the custom checkout
      flow; they only live under the cart.* name because Shopify has nowhere else to
      put them. Hijacking those would replace a checkout step with a bag.
    {%- endcomment -%}
    {%- assign sb_bag_cart = false -%}
    {%- assign sb_not_a_bag = 'hl-checkout,address,review' | split: ',' -%}
    {%- if template.name == 'cart' -%}
      {%- assign sb_bag_cart = true -%}
      {%- if sb_not_a_bag contains template.suffix -%}
        {%- assign sb_bag_cart = false -%}
      {%- endif -%}
    {%- endif -%}"""

B_OLD = "{%- unless sb_page -%}{%- render 'hl-bag-router' -%}{%- endunless -%}"
B_NEW = """{%- comment -%}
    2026-12-13: hl-bag-router is RETIRED, not conditioned.

    Its whole job was to catch cart links and bag toggles and send them to
    /cart?view=halara, because the drawer and /cart were two different bags. They are
    one bag now, so a cart link may simply be a cart link: it lands on /cart, which is
    sb-cart. snippets/hl-bag-router.liquid is left on the theme, unreferenced, so this
    is one line to revert.
  {%- endcomment -%}
  {%- render 'sb-cart-router' -%}"""

C_OLD = """{%- unless request.page_type == 'cart' -%}
    {%- comment -%} sb: ditto - hl-drawer.js patches fetch and would open a second bag. {%- endcomment -%}
    {%- unless sb_page -%}{%- section 'hl-drawer' -%}{%- endunless -%}
  {%- endunless -%}"""
C_NEW = """{%- comment -%}
    2026-12-13: sb-cart replaces hl-drawer as the drawer that opens after an add.

    Not rendered where the page already carries one - the Simple BOGO template and the
    square-hero family render sections/sb-cart.liquid themselves - because two
    [data-sb-cart] roots in one document means assets/sb-cart.js binds the first and
    leaves the second as dead markup on the page.

    Not rendered on /cart either: there sb-cart IS the page (sb_bag_cart above).
  {%- endcomment -%}
  {%- assign sb_tpl_owns_cart = false -%}
  {%- if sb_page -%}{%- assign sb_tpl_owns_cart = true -%}{%- endif -%}
  {%- if hl_suffix contains 'square-hero' -%}{%- assign sb_tpl_owns_cart = true -%}{%- endif -%}
  {%- unless sb_tpl_owns_cart or request.page_type == 'cart' -%}
    {%- section 'sb-cart' -%}
  {%- endunless -%}"""

D_OLD = """{{ 'sb-pdp.css' | asset_url | stylesheet_tag }}
      {{ 'sb-cart.css' | asset_url | stylesheet_tag }}
      {{ 'sb-size-chart.css' | asset_url | stylesheet_tag }}
    {%- endif -%}"""
D_NEW = """{{ 'sb-pdp.css' | asset_url | stylesheet_tag }}
      {{ 'sb-cart.css' | asset_url | stylesheet_tag }}
      {{ 'sb-size-chart.css' | asset_url | stylesheet_tag }}
    {%- endif -%}
    {%- comment -%}
      sb-cart everywhere else. sections/sb-cart.liquid pulls in its own JS but NOT its
      stylesheet - on the Simple BOGO page the block above was doing that for it. Now
      that the bag renders on every page, the stylesheet has to follow it, or the bag
      opens as unstyled markup down the page. Shopify de-duplicates an asset already
      on the page, so this costs nothing where the block above ran.
    {%- endcomment -%}
    {%- unless sb_page -%}{{ 'sb-cart.css' | asset_url | stylesheet_tag }}{%- endunless -%}"""

# --------------------------------------------------- sections/sb-cart.liquid
# `{% section 'sb-cart' %}` in the layout is a STATIC render: it takes the section
# schema's DEFAULTS, not the per-template JSON settings. So the defaults are what
# the store-wide drawer runs on, and two of them were written for one product page.
E_OLD = '"label": "What the bag shows", "default": "offer",'
E_NEW = '"label": "What the bag shows", "default": "cart",'
# 'offer' paints the offer as designed and totals the lines itself; 'cart' reads
# cart.total_price, which already carries every automatic and Function result. With
# 58 more products and four different offer mechanics reaching this bag, the only
# honest default is what Shopify will actually charge.

# "Keep shopping" on /cart fell back to one hard-coded legging. Store-wide that is wrong
# for 60 products out of 61. The default is REMOVED rather than blanked: Shopify refuses
# the whole upsert with `setting with id="back_handle" default can't be blank`, and that
# refusal arrives as userErrors on a mutation that otherwise reads like a success.
# An absent default leaves the setting blank and the liquid already falls through to '/'.
# NOTE the \r\n - sections/sb-cart.liquid is CRLF, unlike layout/theme.liquid.
F_OLD = '"label": "...otherwise this product, by handle",\r\n      "default": "ultrasculpt-everyday-legging-b2g1f-49-95" },'
F_NEW = '"label": "...otherwise this product, by handle" },'

SB_EDITS = [("E pricing_mode default -> what Shopify charges", E_OLD, E_NEW),
            ("F back_handle default -> site root", F_OLD, F_NEW)]

EDITS = [("A widen sb_bag_cart to every cart view", A_OLD, A_NEW),
         ("B retire hl-bag-router, add sb-cart-router", B_OLD, B_NEW),
         ("C replace hl-drawer with the sb-cart drawer", C_OLD, C_NEW),
         ("D load sb-cart.css site-wide", D_OLD, D_NEW)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", required=True)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--i-know-this-is-live", action="store_true")
    a = ap.parse_args()

    themes = {str(t["id"]): t for t in M.themes()}
    t = themes.get(str(a.theme))
    if not t:
        sys.exit("no such theme: %s" % a.theme)
    print("theme : %s  %s  [%s]" % (t["id"], t["name"][:50].encode("ascii", "replace").decode(), t["role"]))
    if t["role"] == "MAIN" and not a.i_know_this_is_live:
        sys.exit("REFUSING: that is the LIVE theme. Pass --i-know-this-is-live to proceed.")

    stamp = datetime.datetime.now(datetime.UTC).strftime("%Y%m%dT%H%M%SZ")
    bdir = os.path.join(HERE, "..", "backup-%s-%s" % (a.theme, stamp))

    want = ["layout/theme.liquid", "sections/footer-group.json",
            "sections/sb-cart.liquid"] + TC_TEMPLATES
    cur = M.read_files(a.theme, want)["files"]
    writes = {}

    # ---- layout/theme.liquid
    body = cur["layout/theme.liquid"]["content"]
    for label, old, new in EDITS:
        n = body.count(old)
        print("  %-46s found %d" % (label, n))
        if n != 1:
            sys.exit("ABORT: anchor not unique (%d) for %s" % (n, label))
        body = body.replace(old, new)
    writes["layout/theme.liquid"] = body

    # ---- sections/sb-cart.liquid: the schema defaults the static render uses
    sb = cur["sections/sb-cart.liquid"]["content"]
    for label, old, new in SB_EDITS:
        n = sb.count(old)
        print("  %-46s found %d" % (label, n))
        if n != 1:
            sys.exit("ABORT: anchor not unique (%d) for %s" % (n, label))
        sb = sb.replace(old, new)
    writes["sections/sb-cart.liquid"] = sb

    # ---- footer-group: the three rival drawers
    raw = cur["sections/footer-group.json"]["content"]
    head, jtxt = raw[:raw.index("{")], raw[raw.index("{"):]
    d = json.loads(jtxt)
    for key in ("cart-drawer", "gs-cart-drawer", "quick-view-drawer"):
        if key in d.get("sections", {}):
            d["sections"][key]["disabled"] = True
            print("  footer-group: disabled %s" % key)
    writes["sections/footer-group.json"] = head + json.dumps(d, indent=2, ensure_ascii=False) + "\n"

    # ---- tc-cart-drawer out of the amazon / true-classic product templates
    for name in TC_TEMPLATES:
        if name not in cur:
            print("  (absent) %s" % name); continue
        raw = cur[name]["content"]
        head, jtxt = raw[:raw.index("{")], raw[raw.index("{"):]
        d = json.loads(jtxt)
        hit = [k for k, v in d.get("sections", {}).items() if v.get("type") == "tc-cart-drawer"]
        if not hit:
            continue
        for k in hit:
            d["sections"].pop(k, None)
            if k in d.get("order", []):
                d["order"].remove(k)
        print("  %-44s removed %s" % (name, hit))
        writes[name] = head + json.dumps(d, indent=2, ensure_ascii=False) + "\n"

    # ---- the new snippet
    writes["snippets/sb-cart-router.liquid"] = open(ROUTER, encoding="utf-8").read()

    print("\nfiles to write: %d" % len(writes))
    for k in writes: print("   ", k)
    if not a.apply:
        print("\nDRY RUN - nothing written. pass --apply")
        return

    os.makedirs(bdir, exist_ok=True)
    for name, f in cur.items():
        p = os.path.join(bdir, name.replace("/", "__"))
        open(p, "w", encoding="utf-8").write(f["content"])
    print("backup -> %s" % bdir)

    # CHECK userErrors. themeFilesUpsert answers HTTP 200 with an EMPTY
    # upsertedThemeFiles list and the reason in userErrors when it refuses a file, so a
    # caller that only prints its own byte count reports a write that never happened.
    # That is how a schema-default edit was lost here on 2026-12-13: Shopify refused
    # `default: ""` on a text setting and this loop still printed "wrote ... DONE".
    failed = []
    for name, content in writes.items():
        res = M.upsert_text(a.theme, name, content)
        errs = res.get("userErrors") or []
        got = [f["filename"] for f in (res.get("upsertedThemeFiles") or [])]
        if errs or name not in got:
            failed.append(name)
            print("  !! REFUSED %s -> %s" % (name, json.dumps(errs)))
        else:
            print("  wrote %s (%d bytes)" % (name, len(content)))
    if failed:
        sys.exit("\nINCOMPLETE: %d file(s) refused, listed above. The theme is now PART "
                 "WRITTEN - restore from %s, or fix and re-run." % (len(failed), bdir))
    print("\nDONE")


if __name__ == "__main__":
    main()
