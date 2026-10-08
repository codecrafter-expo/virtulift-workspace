"""v5: the pack page's gallery follows the pack (True Classic's pack pages), plus two pack-page fixes.
Applied to clx-pack.next.liquid. Every feature here is gated by the render call's pk_features, which only
templates/product.tc-pack.json sets ('gallery,packpage'), so the snippet behaves exactly as v4 anywhere else.

- pk_features param; 'gallery' renders snippets/clx-pack-gallery.liquid ahead of the widget's script
- presets carry "hero" (the 1024 px pack photo, assets/clx-pack-us-hero-*.jpg) next to the tile "image"
- render() ends with a document event, clx-pack:change, carrying the tier, mode, pack and colours
- the Customize popup's photo strip skips the 80 x 80 colour chips (24 colours showed one, blown up, as slide 8)
- 'packpage': the Length row's link tiles to OTHER products (Capri) are hidden - a pack page never leaves its packs
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_v3 as P
P.E.clear(); edit = P.edit

edit("v5", "params: pk_features",
"""    pk_ship_tz      store IANA time zone (default America/New_York)
{%- endcomment -%}""",
"""    pk_ship_tz      store IANA time zone (default America/New_York)
    pk_features     csv, pack page only (templates/product.tc-pack.json):
                    gallery  - the product gallery follows the pack (snippets/clx-pack-gallery.liquid)
                    packpage - hide the Length row's links to other products (Capri)
{%- endcomment -%}""")

edit("v5", "root carries the features",
"""     data-code-pct="{{ pk_code_pct }}\"""",
"""     data-code-pct="{{ pk_code_pct }}"
     data-features="{{ pk_features | default: '' | escape }}\"""")

edit("v5", "render the gallery module ahead of the widget's script (its event listener must exist before boot)",
"""</style>

<script>
(function () {
  var SID = {{ pk_sid | json }};""",
"""</style>

{%- if pk_features contains 'gallery' -%}{%- render 'clx-pack-gallery', pg_sid: pk_sid, pg_product: pk_p -%}{%- endif %}

<script>
(function () {
  var SID = {{ pk_sid | json }};""")

edit("v5", "Custom Pack gallery photo",
"""        {"custom_image": {{ 'clx-pack-us-custom.jpg' | asset_url | json }}, "custom_image6": {{ 'clx-pack-us-custom.jpg' | asset_url | json }},""",
"""        {"custom_image": {{ 'clx-pack-us-custom.jpg' | asset_url | json }}, "custom_image6": {{ 'clx-pack-us-custom.jpg' | asset_url | json }},
         "custom_hero": {{ 'clx-pack-us-hero-custom.jpg' | asset_url | json }},""")

# every UltraSculpt preset: "image" (the 600 px tile) gains "hero" (the 1024 px gallery photo)
for tier in ("3pack", "6pack"):
    for slug in (("top-seller", "all-black", "core", "stealth", "classic", "earth") if tier == "3pack"
                 else ("staple", "black-light", "all-black", "classic", "earth")):
        edit("v5", "hero %s-%s" % (tier, slug),
             """"image": {{ 'clx-pack-us-%s-%s.jpg' | asset_url | json }} }""" % (tier, slug),
             """"image": {{ 'clx-pack-us-%s-%s.jpg' | asset_url | json }}, "hero": {{ 'clx-pack-us-hero-%s-%s.jpg' | asset_url | json }} }""" % (tier, slug, tier, slug))

edit("v5", "presets keep their hero",
"""      return cs.length ? { id: tag + i, colours: cs, badge: p.badge != null ? p.badge : (i === 0 ? 'Top Seller' : ''), img: whole ? (p.image || '') : '' } : null;""",
"""      return cs.length ? { id: tag + i, colours: cs, badge: p.badge != null ? p.badge : (i === 0 ? 'Top Seller' : ''), img: whole ? (p.image || '') : '', hero: whole ? (p.hero || '') : '' } : null;""")

edit("v5", "features parsed",
"""  var HANDLE = ROOT.getAttribute('data-handle');""",
"""  var HANDLE = ROOT.getAttribute('data-handle');
  var FEAT = {};
  (ROOT.getAttribute('data-features') || '').split(',').forEach(function (f) { f = f.trim(); if (f) FEAT[f] = true; });""")

edit("v5", "emit clx-pack:change at the end of every render",
"""  var render = function (opts) {
    opts = opts || {};""",
"""  /* Every state change ends in render(), and render() ends here: one document event with what the shopper is
     looking at. The pack page's gallery (snippets/clx-pack-gallery.liquid) follows it; nothing else needs to. */
  var emit = function () {
    var p = S.mode === 'single' ? null : presetById(S.preset), its = currentItems(), cols = [];
    its.forEach(function (it) { if (it && it.colour && cols.indexOf(it.colour) === -1) cols.push(it.colour); });
    var six = S.qty === 6;
    var detail = {
      sid: SID, tier: S.qty, mode: S.mode,
      preset: p ? { id: p.id, colours: p.colours.slice(), badge: p.badge, img: p.img, hero: p.hero } : null,
      colours: cols,
      items: its.map(function (it) { return { colour: it && it.colour, len: it && it.len, size: it && it.size }; }),
      mainColour: mainColour(),
      customHero: six ? (DEF.custom_hero6 || DEF.custom_hero || '') : (DEF.custom_hero || ''),
      customImg: six ? (CFG.customImage6 || CFG.customImage || DEF.custom_image6 || DEF.custom_image || '') : (CFG.customImage || DEF.custom_image || '')
    };
    try { document.dispatchEvent(new CustomEvent('clx-pack:change', { detail: detail })); } catch (e) {}
  };

  var render = function (opts) {
    opts = opts || {};""")

edit("v5", "render ends with emit",
"""    rove($('[data-pk-swatches]')); rove($('[data-pk-tiles]'));
    sync();
  };""",
"""    rove($('[data-pk-swatches]')); rove($('[data-pk-tiles]'));
    sync();
    emit();
  };""")

edit("v5", "popup strip: no 80 x 80 colour chips",
"""          if (!alt || !src || m.media_type && m.media_type !== 'image') return;""",
"""          if (!alt || !src || m.media_type && m.media_type !== 'image') return;
          if (m.width && m.width < 200) return;   /* the 80 x 80 colour chips that 24 colours carry as their last photo */""")

edit("v5", "packpage: no Length link tiles to other products",
"""      'body.hl-pdp-page #MainContent .shopdev [data-hl-block="custom_liquid"]:has(> #clx-pk-' + CSS.escape(SID) + '){margin-bottom:0!important}';""",
"""      'body.hl-pdp-page #MainContent .shopdev [data-hl-block="custom_liquid"]:has(> #clx-pk-' + CSS.escape(SID) + '){margin-bottom:0!important}';
    /* the pack page sells packs: TC's Length/Hem switches on a pack page go to the same pack in the other cut, never to a
       single, so the theme's link tiles to OTHER products (UltraSculpt's "Capri") are hidden here */
    if (FEAT.packpage) css.textContent += '.pp-section-' + SID.replace(/[^\\w-]/g, '') + ' .pdp-length-option-block a.bsc-tile--link{display:none!important}';""")

if __name__ == "__main__":
    P.main()
