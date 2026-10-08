r"""v6 (2026-10-06, DEV ONLY until the owner approves): the phase-3 photos that need no labels, and the gallery's
missing photos made without ChatGPT, go into the pack page's galleries.

clx-pack-gallery.liquid
- Black: + "profile" = Black's original studio side shot (assets/clx-pack-us-black-side.jpg) - TC's one-colour layout
  (All Black 3 / 6) has a side shot.
- Dawn Brown: "front" = the phase-3 straight front (P3-ONM-01), "full" + "profile" = recoloured on the computer from the
  pixel-aligned Volcanic Ash / Black originals; the 3/4 shot becomes "front2".
- "fabric": the phase-3 fabric close-ups, last in every pack gallery - Black's for packs led by Black, Hot Fudge's for
  the two Earth packs (led by Hot Fudge / Chocolate Torte). Unlabelled, as TC's Seasonal packs end on a fabric macro.
- desktop's odd-count padding photo now goes in before the fabric card, so the fabric card stays last (TC).
clx-pack.liquid
- Custom Pack: the 3- and 6-legging bags (P3-CUS-03 / P3-CUS-06) replace the 4-legging one, as the tile per tier
  (custom_image / custom_image6) and as the gallery photo per tier (custom_hero / custom_hero6).
DETAILS (P3-CAL-01/02) and the 7/8 vs Full image (P3-LEN-01) wait for their labels."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, "theme", "snippets", "clx-pack-gallery.liquid")
W = os.path.join(ROOT, "theme", "snippets", "clx-pack-next-placeholder")   # set below
W = os.path.join(ROOT, "theme", "snippets", "clx-pack.next.liquid")

GALLERY = [
("Black: original side shot as profile",
r"""        "Black": {"front":{{ 'clx-pack-us-black-front.jpg' | asset_url | json }},"front2":29114799718451,"full":29086795694131,"back":29114799685683,"crop":29114799652915},""",
r"""        "Black": {"front":{{ 'clx-pack-us-black-front.jpg' | asset_url | json }},"front2":29114799718451,"full":29086795694131,"back":29114799685683,"profile":{{ 'clx-pack-us-black-side.jpg' | asset_url | json }},"crop":29114799652915},"""),
("Dawn Brown: straight front, full body, side",
r"""        "Dawn Brown": {"front":29086794940467,"back":29086794907699,"crop":29086794874931},""",
r"""        "Dawn Brown": {"front":{{ 'clx-pack-us-dawn-brown-front.jpg' | asset_url | json }},"front2":29086794940467,"full":{{ 'clx-pack-us-dawn-brown-full.jpg' | asset_url | json }},"back":29086794907699,"profile":{{ 'clx-pack-us-dawn-brown-side.jpg' | asset_url | json }},"crop":29086794874931},"""),
("fabric close-ups",
r"""    "details": null,
    "fabric": null""",
r"""    "details": null,
    "fabric": {
      "default": {{ 'clx-pack-us-fabric-black.jpg' | asset_url | json }},
      "Hot Fudge": {{ 'clx-pack-us-fabric-hot-fudge.jpg' | asset_url | json }},
      "Chocolate Torte": {{ 'clx-pack-us-fabric-hot-fudge.jpg' | asset_url | json }}
    }"""),
("padOne: one more photo of the pack's colours (desktop's two-column grid)",
r"""  var pad = function (L, U, used) {
    if (!DESK.matches || L.length % 2 === 0) return L;
    for (var i = 0; i < U.length; i++) {
      var r = ROLES[U[i]] || {};
      for (var j = 0; j < PAD.length; j++) {
        var el = nodeFor(U[i], PAD[j], r[PAD[j]]);
        if (el && !used[idOf(el)]) { used[idOf(el)] = 1; L.push(el); return L; }
      }
    }
    return L;
  };""",
r"""  var padOne = function (L, U, used) {
    for (var i = 0; i < U.length; i++) {
      var r = ROLES[U[i]] || {};
      for (var j = 0; j < PAD.length; j++) {
        var el = nodeFor(U[i], PAD[j], r[PAD[j]]);
        if (el && !used[idOf(el)]) { used[idOf(el)] = 1; L.push(el); return true; }
      }
    }
    return false;
  };
  var pad = function (L, U, used) { if (DESK.matches && L.length % 2) padOne(L, U, used); return L; };"""),
("desktop padding goes before the fabric card",
r"""    else U.slice(1).forEach(function (c) { R(c, 'front'); });
    add(extra(CFG.fabric, c1, 'pk-fabric', 'Fabric'));
    return pad(L, U, used);
  };""",
r"""    else U.slice(1).forEach(function (c) { R(c, 'front'); });
    var fab = extra(CFG.fabric, c1, 'pk-fabric', 'Fabric');
    if (fab && used[idOf(fab)]) fab = null;
    /* desktop's two-column grid: an odd count borrows one more photo, placed BEFORE the fabric card so it stays last (TC) */
    if (DESK.matches && (L.length + (fab ? 1 : 0)) % 2) padOne(L, U, used);
    if (fab) { used[idOf(fab)] = 1; L.push(fab); }
    return L;
  };"""),
]

WIDGET = [
("Custom Pack: 3- and 6-legging bags, tile + gallery",
r"""        {"custom_image": {{ 'clx-pack-us-custom.jpg' | asset_url | json }}, "custom_image6": {{ 'clx-pack-us-custom.jpg' | asset_url | json }},
         "custom_hero": {{ 'clx-pack-us-hero-custom.jpg' | asset_url | json }},""",
r"""        {"custom_image": {{ 'clx-pack-us-custom3.jpg' | asset_url | json }}, "custom_image6": {{ 'clx-pack-us-custom6.jpg' | asset_url | json }},
         "custom_hero": {{ 'clx-pack-us-hero-custom3.jpg' | asset_url | json }}, "custom_hero6": {{ 'clx-pack-us-hero-custom6.jpg' | asset_url | json }},"""),
]


def apply(path, edits):
    s = open(path, encoding="utf-8").read()
    n = 0
    for name, old, new in edits:
        if s.count(old) == 1:
            s = s.replace(old, new); n += 1; print("  ok   " + name)
        elif s.count(new) == 1:
            print("  skip (already applied)  " + name)
        else:
            raise SystemExit("FAIL %s: old text found %d times in %s" % (name, s.count(old), os.path.basename(path)))
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("%d edit(s) -> %s" % (n, os.path.relpath(path, ROOT)))


if __name__ == "__main__":
    apply(G, GALLERY)
    apply(W, WIDGET)
