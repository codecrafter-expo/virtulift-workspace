"""Add the Simple BOGO PDP gate to layout/theme.liquid.

The template is a whole page, not a section on someone else's page: it renders
its own announcement bar, header, footer, sticky bar and bag. So on this ONE
template suffix the layout has to stand down - otherwise the Celeste header
group, the theme footer, the Halara bag router, the Halara drawer and the two
pop-up embeds all render on top of it, and the page has three cart surfaces
fighting over one cart.

Every edit below is wrapped in `unless sb_page`, and sb_page is only ever true
for template.suffix == 'simple-bogo'. Nothing else on the theme changes: run
this against a pulled copy and diff it to see that for yourself.

    python patch_layout.py <path-to-theme.liquid-in> <path-out>
"""
import sys
import pathlib

SUFFIX = "simple-bogo"

# ---------------------------------------------------------------- 1. <head>
HEAD_ANCHOR = '    <link rel="canonical" href="{{ canonical_url }}">'

HEAD_BLOCK = """    {%- comment -%}
      ==========================================================================================
      SIMPLE BOGO PDP (templates/product.simple-bogo.json).

      This template draws the entire page - its own red bar, its own header with its own bag
      button, its own footer, its own sticky add bar and its own cart drawer - to the brief in
      UltraSculpt-PDP-simple-BOGO.pdf. So the layout stands down for it: the header group, the
      footer group, the Halara bag router, the Halara drawer and the two pop-up embeds are all
      skipped below, each behind `unless sb_page`.

      Gating them is not tidiness. hl-drawer.js patches window.fetch and XMLHttpRequest to open
      the Halara bag on EVERY add site-wide, and hl-bag-router.liquid takes over cart links and
      bag toggles in the capture phase. Left in place, one tap on "Add 2 pairs to bag" would open
      two different bags over each other.
      ==========================================================================================
    {%- endcomment -%}
    {%- assign sb_page = false -%}
    {%- if template.suffix == '__SUFFIX__' -%}{%- assign sb_page = true -%}{%- endif -%}
    {%- if sb_page -%}
      {%- comment -%} base.css paints <body> lavender; this page is white. {%- endcomment -%}
      <style id="sb-first-paint">body{background:#fff}</style>
    {%- endif -%}

""" .replace("__SUFFIX__", SUFFIX)

# ------------------------------------------------------- 2. css + extra weights
CSS_ANCHOR = "    {{ content_for_header }}"

CSS_BLOCK = """    {%- comment -%}
      The Simple BOGO bundle, loaded after base.css so its rules win on equal specificity.
      snippets/css-variables.liquid already emits @font-face for the heading font at 400 and at
      the theme's own bold; the brief sets its prices and headings heavier than that, so the 700
      and 800 cuts are requested here too. font_modify returns nil for a weight the family does
      not publish, which is why each one is guarded rather than piped straight into font_face.
    {%- endcomment -%}
    {%- if sb_page -%}
      {%- assign sb_h700 = settings.type_heading_font | font_modify: 'weight', '700' -%}
      {%- assign sb_h800 = settings.type_heading_font | font_modify: 'weight', '800' -%}
      {%- if sb_h700 -%}<style>{{ sb_h700 | font_face: font_display: 'swap' }}</style>{%- endif -%}
      {%- if sb_h800 -%}<style>{{ sb_h800 | font_face: font_display: 'swap' }}</style>{%- endif -%}
      {{ 'sb-pdp.css' | asset_url | stylesheet_tag }}
      {{ 'sb-cart.css' | asset_url | stylesheet_tag }}
    {%- endif -%}

"""

# --------------------------------------------------------------- 3. the body
SWAPS = [
    (
        "    {% sections 'header-group' %}",
        "    {%- comment -%} sb: the Simple BOGO template renders its own header. {%- endcomment -%}\n"
        "    {%- unless sb_page -%}{% sections 'header-group' %}{%- endunless -%}",
    ),
    (
        "    {% sections 'footer-group' %}",
        "    {%- comment -%} sb: the Simple BOGO template renders its own footer. {%- endcomment -%}\n"
        "    {%- unless sb_page -%}{% sections 'footer-group' %}{%- endunless -%}",
    ),
    (
        "    {%- render 'celeste-capture' -%}\n    {%- render 'justuno-embed' -%}",
        "    {%- comment -%} sb: no pop-ups over the Simple BOGO page - the brief has none. {%- endcomment -%}\n"
        "    {%- unless sb_page -%}\n"
        "      {%- render 'celeste-capture' -%}\n"
        "      {%- render 'justuno-embed' -%}\n"
        "    {%- endunless -%}",
    ),
    (
        "  {%- render 'hl-bag-router' -%}",
        "  {%- comment -%} sb: the Simple BOGO page owns its own bag; the router would re-point it. {%- endcomment -%}\n"
        "  {%- unless sb_page -%}{%- render 'hl-bag-router' -%}{%- endunless -%}",
    ),
    (
        "    {%- section 'hl-drawer' -%}",
        "    {%- comment -%} sb: ditto - hl-drawer.js patches fetch and would open a second bag. {%- endcomment -%}\n"
        "    {%- unless sb_page -%}{%- section 'hl-drawer' -%}{%- endunless -%}",
    ),
]


def patch(text):
    if "sb_page" in text:
        raise SystemExit("already patched - nothing to do")

    def once(hay, needle, repl, what):
        n = hay.count(needle)
        if n != 1:
            raise SystemExit("anchor %r found %d times, expected 1" % (what, n))
        return hay.replace(needle, repl, 1)

    text = once(text, HEAD_ANCHOR, HEAD_BLOCK + HEAD_ANCHOR, "canonical")
    text = once(text, CSS_ANCHOR, CSS_BLOCK + CSS_ANCHOR, "content_for_header")
    for needle, repl in SWAPS:
        text = once(text, needle, repl, needle.strip()[:40])
    return text


if __name__ == "__main__":
    src = pathlib.Path(sys.argv[1])
    dst = pathlib.Path(sys.argv[2])
    out = patch(src.read_text(encoding="utf-8"))
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(out, encoding="utf-8")
    print("patched %s -> %s (%d -> %d bytes)" % (src, dst, src.stat().st_size, len(out.encode("utf-8"))))
