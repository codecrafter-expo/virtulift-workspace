"""Pack-hero photos into the tiles of clx-pack.next.liquid (the working copy). Same contract as patch_v3.py: every
(old, new) must match exactly ONCE, or the run stops before writing anything.
    python audit/patch_v3_images.py [--only img-data|img-js|img-css]

The photos are theme assets already on the dev theme 146164154419 (uploaded + read-back verified by
audit/heroimg/upload_tiles.py): assets/clx-pack-<us|sc>-<3pack|6pack>-<slug>.jpg (600x696) and
assets/clx-pack-<us|sc>-custom.jpg, made by celeste-pack-hero-kit/tools/make_tiles.py from the kit's outputs/final/.

img-data  (a) "image" on every curated default preset, in the kit's job order:
              3-Pack: top-seller, all-black, core, stealth, classic, earth / 6-Pack: staple, black-light, all-black,
              classic, earth. Anchored on each product's own entry lines: the lines repeat across the two products
              ({"colours": ["Black"]} four times), so each anchor is that tier's whole entry list, which holds at least
              one line unique to it. If the line-up changes, these fail loudly - the photos map to it by position.
          (b) "custom_image" / "custom_image6" in each product's defaults (one Custom Pack photo serves both tiers),
              anchored on the product's `when` line.
img-js    (c) the Custom Pack tile falls back to those defaults when custom.pack_config sets no photo.
          (e) a preset's photo is dropped when any of its colours is no longer offered (it would show a legging the
              pack doesn't contain); today every colour exists on both products, so nothing changes.
img-css   (d) with a photo, hide only the drawn colour stack: the "Celeste L'Amour" wordmark and the bold "Custom Pack"
              label stay live text above the photo (img z 0 < art z 1), centred at TC's 13% / 86% of the height.
          (e) the wordmark in solid ink over the photo, as TC's is; object-position stated (TC: centred).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_v3 as P

P.E.clear()
edit = P.edit


def img(name):
    return "{{ '%s' | asset_url | json }}" % name


# ============================================================================== img-data (a): one photo per preset
edit("img-data", "IMG-a1 UltraSculpt 3-Pack photos",
"""          {"colours": ["Black", "Mood Indigo", "Hot Fudge"], "badge": "Top Seller"},
          {"colours": ["Black"]},
          {"colours": ["Black", "Volcanic Ash", "Almond Milk"]},
          {"colours": ["Black", "Carbon", "Deep Woodland Green"]},
          {"colours": ["Black", "Carbon", "Almond Milk"]},
          {"colours": ["Hot Fudge", "Dawn Brown", "Almond Milk"]}],""",
"""          {"colours": ["Black", "Mood Indigo", "Hot Fudge"], "badge": "Top Seller", "image": %s },
          {"colours": ["Black"], "image": %s },
          {"colours": ["Black", "Volcanic Ash", "Almond Milk"], "image": %s },
          {"colours": ["Black", "Carbon", "Deep Woodland Green"], "image": %s },
          {"colours": ["Black", "Carbon", "Almond Milk"], "image": %s },
          {"colours": ["Hot Fudge", "Dawn Brown", "Almond Milk"], "image": %s }],""" % (
    img("clx-pack-us-3pack-top-seller.jpg"), img("clx-pack-us-3pack-all-black.jpg"), img("clx-pack-us-3pack-core.jpg"),
    img("clx-pack-us-3pack-stealth.jpg"), img("clx-pack-us-3pack-classic.jpg"), img("clx-pack-us-3pack-earth.jpg")))

edit("img-data", "IMG-a2 UltraSculpt 6-Pack photos",
"""          {"colours": ["Black", "Carbon", "Mood Indigo", "Hot Fudge", "Volcanic Ash", "Almond Milk"], "badge": "Top Seller"},
          {"colours": ["Black", "Black", "Black", "Almond Milk", "Almond Milk", "Almond Milk"]},
          {"colours": ["Black"]},
          {"colours": ["Black", "Black", "Carbon", "Carbon", "Almond Milk", "Almond Milk"]},
          {"colours": ["Chocolate Torte", "Hot Fudge", "Thick Earthy Brown", "Dawn Brown", "Buckskin", "Almond Milk"]}]}""",
"""          {"colours": ["Black", "Carbon", "Mood Indigo", "Hot Fudge", "Volcanic Ash", "Almond Milk"], "badge": "Top Seller", "image": %s },
          {"colours": ["Black", "Black", "Black", "Almond Milk", "Almond Milk", "Almond Milk"], "image": %s },
          {"colours": ["Black"], "image": %s },
          {"colours": ["Black", "Black", "Carbon", "Carbon", "Almond Milk", "Almond Milk"], "image": %s },
          {"colours": ["Chocolate Torte", "Hot Fudge", "Thick Earthy Brown", "Dawn Brown", "Buckskin", "Almond Milk"], "image": %s }]}""" % (
    img("clx-pack-us-6pack-staple.jpg"), img("clx-pack-us-6pack-black-light.jpg"), img("clx-pack-us-6pack-all-black.jpg"),
    img("clx-pack-us-6pack-classic.jpg"), img("clx-pack-us-6pack-earth.jpg")))

edit("img-data", "IMG-a3 Sculpt Scrunch 3-Pack photos",
"""          {"colours": ["Black", "Mood Indigo", "Hot Fudge"], "badge": "Top Seller"},
          {"colours": ["Black"]},
          {"colours": ["Black", "Volcanic Ash", "Blue Flower Gray"]},
          {"colours": ["Black", "Carbon", "Deep Woodland Green"]},
          {"colours": ["Black", "Carbon", "Blue Flower Gray"]},
          {"colours": ["Hot Fudge", "Dawn Brown", "Thick Earthy Brown"]}],""",
"""          {"colours": ["Black", "Mood Indigo", "Hot Fudge"], "badge": "Top Seller", "image": %s },
          {"colours": ["Black"], "image": %s },
          {"colours": ["Black", "Volcanic Ash", "Blue Flower Gray"], "image": %s },
          {"colours": ["Black", "Carbon", "Deep Woodland Green"], "image": %s },
          {"colours": ["Black", "Carbon", "Blue Flower Gray"], "image": %s },
          {"colours": ["Hot Fudge", "Dawn Brown", "Thick Earthy Brown"], "image": %s }],""" % (
    img("clx-pack-sc-3pack-top-seller.jpg"), img("clx-pack-sc-3pack-all-black.jpg"), img("clx-pack-sc-3pack-core.jpg"),
    img("clx-pack-sc-3pack-stealth.jpg"), img("clx-pack-sc-3pack-classic.jpg"), img("clx-pack-sc-3pack-earth.jpg")))

edit("img-data", "IMG-a4 Sculpt Scrunch 6-Pack photos",
"""          {"colours": ["Black", "Carbon", "Mood Indigo", "Hot Fudge", "Volcanic Ash", "Blue Flower Gray"], "badge": "Top Seller"},
          {"colours": ["Black", "Black", "Black", "Blue Flower Gray", "Blue Flower Gray", "Blue Flower Gray"]},
          {"colours": ["Black"]},
          {"colours": ["Black", "Black", "Carbon", "Carbon", "Volcanic Ash", "Volcanic Ash"]},
          {"colours": ["Hot Fudge", "Hot Fudge", "Thick Earthy Brown", "Thick Earthy Brown", "Dawn Brown", "Dawn Brown"]}]}""",
"""          {"colours": ["Black", "Carbon", "Mood Indigo", "Hot Fudge", "Volcanic Ash", "Blue Flower Gray"], "badge": "Top Seller", "image": %s },
          {"colours": ["Black", "Black", "Black", "Blue Flower Gray", "Blue Flower Gray", "Blue Flower Gray"], "image": %s },
          {"colours": ["Black"], "image": %s },
          {"colours": ["Black", "Black", "Carbon", "Carbon", "Volcanic Ash", "Volcanic Ash"], "image": %s },
          {"colours": ["Hot Fudge", "Hot Fudge", "Thick Earthy Brown", "Thick Earthy Brown", "Dawn Brown", "Dawn Brown"], "image": %s }]}""" % (
    img("clx-pack-sc-6pack-staple.jpg"), img("clx-pack-sc-6pack-black-light.jpg"), img("clx-pack-sc-6pack-all-black.jpg"),
    img("clx-pack-sc-6pack-classic.jpg"), img("clx-pack-sc-6pack-earth.jpg")))

# ============================================================================== img-data (b): the Custom Pack photo
edit("img-data", "IMG-b1 UltraSculpt Custom Pack photo (both tiers)",
"""        {%- when 'ultrasculpt-everyday-legging-b2g1f-49-95' -%}
        {"presets": [""",
"""        {%%- when 'ultrasculpt-everyday-legging-b2g1f-49-95' -%%}
        {"custom_image": %s, "custom_image6": %s,
         "presets": [""" % (img("clx-pack-us-custom.jpg"), img("clx-pack-us-custom.jpg")))

edit("img-data", "IMG-b2 Sculpt Scrunch Custom Pack photo (both tiers)",
"""        {%- when 'lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings' -%}
        {"presets": [""",
"""        {%%- when 'lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings' -%%}
        {"custom_image": %s, "custom_image6": %s,
         "presets": [""" % (img("clx-pack-sc-custom.jpg"), img("clx-pack-sc-custom.jpg")))

# ============================================================================== img-js
edit("img-js", "IMG-c Custom Pack photo: metafield first, else the product's default",
"""    var customImg = S.qty === 6 ? (CFG.customImage6 || CFG.customImage) : CFG.customImage;""",
"""    /* custom.pack_config's photo first (custom_image / custom_image6), else this product's default Custom Pack photo */
    var customImg = S.qty === 6 ? (CFG.customImage6 || CFG.customImage || DEF.custom_image6 || DEF.custom_image) : (CFG.customImage || DEF.custom_image);""")

edit("img-js", "IMG-e1 a pack photo only while every colour in it is offered",
"""      return cs.length ? { id: tag + i, colours: cs, badge: p.badge != null ? p.badge : (i === 0 ? 'Top Seller' : ''), img: p.image || '' } : null;""",
"""      /* the photo shows every colour it was made with: drop it if one of them is no longer offered (the tile then
         falls back to the per-colour composite of what the pack really contains) */
      var whole = cs.length === (p.colours || p.colors || []).length;
      return cs.length ? { id: tag + i, colours: cs, badge: p.badge != null ? p.badge : (i === 0 ? 'Top Seller' : ''), img: whole ? (p.image || '') : '' } : null;""")

# ============================================================================== img-css
edit("img-css", "IMG-d Custom Pack photo keeps the live wordmark + label above it",
"""  .clx-pk__tile-btn.is-custom.has-img .clx-pk__custom-art { display: none; }""",
"""  /* Custom Pack photo (TC: a cover <img>, not lifted, no Customize bar). The photo replaces only the drawn colour stack;
     the wordmark and the bold "Custom Pack" label stay live text ABOVE it (img z 0 < art z 1). TC bakes both into its
     picture: wordmark centred at 13% of the height, label at 86% (audit/tiles/FINDINGS.md section 5). The kit's custom
     photos are cropped for that: plain background behind both lines, bag from 22.5% to 75% of the height. */
  .clx-pk__tile-btn.is-custom.has-img .clx-pk__custom-stack { display: none; }
  .clx-pk__tile-btn.is-custom.has-img .clx-pk__custom-art { z-index: 1; }
  .clx-pk__tile-btn.is-custom.has-img .clx-pk__custom-brand,
  .clx-pk__tile-btn.is-custom.has-img .clx-pk__custom-label { position: absolute; left: 0; right: 0; text-align: center; transform: translateY(-50%); }
  .clx-pk__tile-btn.is-custom.has-img .clx-pk__custom-brand { top: 13%; color: var(--clx-ink); }   /* TC's wordmark is solid black, like its label */
  .clx-pk__tile-btn.is-custom.has-img .clx-pk__custom-label { top: 86%; }""")

edit("img-css", "IMG-e2 Custom Pack img below the art layer, centred",
"""  .clx-pk__tile-btn.is-custom.has-img img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }""",
"""  .clx-pk__tile-btn.is-custom.has-img img { position: absolute; inset: 0; z-index: 0; width: 100%; height: 100%; object-fit: cover; object-position: 50% 50%; }""")

if __name__ == "__main__":
    P.main()
