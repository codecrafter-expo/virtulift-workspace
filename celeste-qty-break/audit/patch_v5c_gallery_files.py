r"""v5c (2026-10-06, owner: "add black's original front photos"): a colour role may be a THEME FILE as well as a product
media id. Black's straight front (Desktop/celeste-black-recreate/current-black/02_Black.png, the original studio front,
pixel-aligned with Volcanic Ash's) becomes assets/clx-pack-us-black-front.jpg and Black's "front" in the pack galleries;
the 3/4 hand-in-pocket shot becomes Black's "front2". The product's own Black photos are untouched.
Also: theme files load through the CDN's width= resizing (920 in the gallery, 110 as a thumbnail, 1600 in the theme's
zoom), and model photos shown from theme files carry the model-fit note like the product's own photos; only pack/bag
photos drop it. Applied to theme/snippets/clx-pack-gallery.liquid."""
import os
F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "theme", "snippets", "clx-pack-gallery.liquid")

EDITS = [
("doc: roles can be theme files",
r"""  "roles" names each colour's photos by what they show (audit/gallery/role_map.json, from the 2026-10-06 media
  inventory of product 7999863226419). A colour with no entry, or a photo id that is gone, falls back to that colour's
  own photos in product order, skipping the 80 x 80 colour chips.""",
r"""  "roles" names each colour's photos by what they show (audit/gallery/role_map.json, from the 2026-10-06 media
  inventory of product 7999863226419): a product media id, or a theme file's URL for a photo the product doesn't carry
  (Black's straight front, owner 2026-10-06 - the product's own Black photos stay as they are). A colour with no entry,
  or a photo id that is gone, falls back to that colour's own photos in product order, skipping the 80 x 80 chips."""),

("Black front = theme file, 3/4 shot = front2",
r"""        "Black": {"front":29114799718451,"full":29086795694131,"back":29114799685683,"crop":29114799652915},""",
r"""        "Black": {"front":{{ 'clx-pack-us-black-front.jpg' | asset_url | json }},"front2":29114799718451,"full":29086795694131,"back":29114799685683,"crop":29114799652915},"""),

("synth: kind, CDN width, model note on model photos",
r"""  /* a pack photo as a gallery node + thumbnail, built once and kept out of the DOM while not shown */
  var synth = function (key, src, ph, alt) {
    if (cache[key]) return cache[key].item;
    var it = document.createElement('div');
    it.className = 'pdp-bg-product pdp-media-item';
    it.setAttribute('data-section-id', SID); it.setAttribute('data-media-id', key);
    it.setAttribute('data-media-alt', ''); it.setAttribute('data-variant-ids', ''); it.setAttribute('data-pk-synth', '');
    var im = document.createElement('img');
    im.className = 'w-full h-auto object-cover'; im.alt = alt || ''; im.decoding = 'async'; im.width = 1024; im.height = 1188;
    if (ph) im.style.backgroundImage = 'url("' + String(ph).replace(/"/g, '%22') + '")';
    im.src = src;
    it.appendChild(im);
    var th = document.createElement('button');
    th.type = 'button'; th.className = 'pdp-mobile-media-thumb';
    th.setAttribute('data-section-id', SID); th.setAttribute('data-media-id', key); th.setAttribute('data-pk-synth', '');
    th.setAttribute('aria-label', alt || 'View image');
    var ti = document.createElement('img'); ti.alt = ''; ti.loading = 'lazy'; ti.src = ph || src;
    th.appendChild(ti);
    cache[key] = { item: it, thumb: th };
    return it;
  };""",
r"""  /* theme files resize on the CDN like product photos: 920 wide in the gallery (the theme's own size, which its zoom
     swaps for 1600), 110 for a thumbnail */
  var sized = function (u, w) {
    u = String(u).replace(/([?&])width=\d+&?/, '$1').replace(/[?&]$/, '');
    return u + (u.indexOf('?') > -1 ? '&' : '?') + 'width=' + w;
  };
  /* a gallery node + thumbnail for a theme file, built once and kept out of the DOM while not shown. kind 'pack' = a
     pack or bag photo (no model, so no model-fit note); 'photo' = a model photo, which carries the note like the rest */
  var synth = function (key, src, ph, alt, kind) {
    if (cache[key]) return cache[key].item;
    kind = kind || 'pack';
    var it = document.createElement('div');
    it.className = 'pdp-bg-product pdp-media-item';
    it.setAttribute('data-section-id', SID); it.setAttribute('data-media-id', key);
    it.setAttribute('data-media-alt', ''); it.setAttribute('data-variant-ids', ''); it.setAttribute('data-pk-synth', kind);
    var im = document.createElement('img');
    im.className = 'w-full h-auto object-cover'; im.alt = alt || ''; im.decoding = 'async'; im.width = 1024; im.height = 1188;
    if (ph) im.style.backgroundImage = 'url("' + String(ph).replace(/"/g, '%22') + '")';
    im.src = sized(src, 920);
    it.appendChild(im);
    if (kind === 'photo' && grid) {
      var note = grid.querySelector('.pdp-media-item:not([data-pk-synth]) .bsc-model-note');
      if (note) {
        it.appendChild(note.cloneNode(true));
        var sr = note.parentNode.querySelector('.bsc-model-note__sr');
        if (sr) it.appendChild(sr.cloneNode(true));
      }
    }
    var th = document.createElement('button');
    th.type = 'button'; th.className = 'pdp-mobile-media-thumb';
    th.setAttribute('data-section-id', SID); th.setAttribute('data-media-id', key); th.setAttribute('data-pk-synth', kind);
    th.setAttribute('aria-label', alt || 'View image');
    var ti = document.createElement('img'); ti.alt = ''; ti.loading = 'lazy'; ti.src = sized(ph || src, 110);
    th.appendChild(ti);
    cache[key] = { item: it, thumb: th };
    return it;
  };
  /* one role's photo: a product media id, or a theme file shown as a model photo */
  var slug = function (v) { return norm(v).replace(/ /g, '-'); };
  var nodeFor = function (c, role, v) {
    if (v == null || v === '') return null;
    if (/^\d+$/.test(String(v))) return realNode(v);
    return synth('pk-ph-' + slug(c) + '-' + role, String(v), '', c + ' leggings', 'photo');
  };"""),

("pick: roles through nodeFor",
r"""    if (r) for (var i = 0; i < chain.length; i++) {
      var el = r[chain[i]] && realNode(r[chain[i]]);
      if (el && !used[idOf(el)]) return el;
    }""",
r"""    if (r) for (var i = 0; i < chain.length; i++) {
      var el = nodeFor(c, chain[i], r[chain[i]]);
      if (el && !used[idOf(el)]) return el;
    }"""),

("extra: pack kind",
r"""    return synth(key + '-' + norm(spec[c1] ? c1 : 'default').replace(/ /g, '-'), v, '', alt);""",
r"""    return synth(key + '-' + slug(spec[c1] ? c1 : 'default'), v, '', alt, 'pack');"""),

("pad: roles through nodeFor",
r"""        var el = r[PAD[j]] && realNode(r[PAD[j]]);
        if (el && !used[idOf(el)]) { used[idOf(el)] = 1; L.push(el); return L; }""",
r"""        var el = nodeFor(U[i], PAD[j], r[PAD[j]]);
        if (el && !used[idOf(el)]) { used[idOf(el)] = 1; L.push(el); return L; }"""),

("hero: pack kind",
r"""    if (p.hero || p.img) add(synth('pk-hero-' + d.tier + '-' + p.id, p.hero || p.img, p.img, heroAlt(d.tier, p.colours)));""",
r"""    if (p.hero || p.img) add(synth('pk-hero-' + d.tier + '-' + p.id, p.hero || p.img, p.img, heroAlt(d.tier, p.colours), 'pack'));"""),

("custom bag: pack kind",
r"""    if (!U.length) return bag ? [synth('pk-custom-' + d.tier, bag, d.customImg, 'Custom ' + d.tier + '-Pack')] : null;""",
r"""    if (!U.length) return bag ? [synth('pk-custom-' + d.tier, bag, d.customImg, 'Custom ' + d.tier + '-Pack', 'pack')] : null;"""),

("zoom: only pack photos drop the note",
r"""      if (it && it.hasAttribute('data-pk-synth')) HTML.setAttribute('data-pk-zoom-plain', ''); else HTML.removeAttribute('data-pk-zoom-plain');""",
r"""      if (it && it.getAttribute('data-pk-synth') === 'pack') HTML.setAttribute('data-pk-zoom-plain', ''); else HTML.removeAttribute('data-pk-zoom-plain');"""),
]


def main():
    s = open(F, encoding="utf-8").read()
    n = 0
    for name, old, new in EDITS:
        if s.count(old) == 1:
            s = s.replace(old, new); n += 1; print("  ok   " + name)
        elif s.count(new) == 1:
            print("  skip (already applied)  " + name)
        else:
            raise SystemExit("FAIL %s: old text found %d times" % (name, s.count(old)))
    open(F, "w", encoding="utf-8", newline="").write(s)
    print("%d edit(s) -> %s" % (n, F))


if __name__ == "__main__":
    main()
