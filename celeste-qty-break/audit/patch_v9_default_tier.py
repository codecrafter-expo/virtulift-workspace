r"""v9 (owner 2026-10-06, "you have my okay on everything"): the pack page opens on the 6-Pack, as True Classic's pack
URLs open on their pack, and the price under the title follows the selected pack (plan section 5, item 2).

clx-pack.liquid
- pk_default_tier (1 / 3 / 6, default 1): the tier a link WITHOUT ?pack= opens on. ?pack=1 now opens Singles
  explicitly, and the URL only carries ?pack= when the tier differs from the default (a reload keeps the tier).
- 'packpage': in pack mode the theme's price displays (title area, mobile summary) show the pack total and the struck
  "N x single" price, exactly the buy box's numbers; the theme re-renders them on every variant change, so a
  MutationObserver re-applies them; back on Singles the theme's own last render is put back. The Shop Pay
  instalments line is hidden in pack mode: Shopify prices it per legging, so it would quote one legging for a pack.
clx-pack-gallery.liquid
- the early (while-parsing) pack paint also runs for the default tier when the link has no ?pack=.
sections/clx-pack-boot.liquid
- hides the gallery until the pack paint for ?pack=3|6 AND for links without ?pack= when the default tier is a pack."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, "theme", "snippets", "clx-pack.next.liquid")
G = os.path.join(ROOT, "theme", "snippets", "clx-pack-gallery.liquid")
B = os.path.join(ROOT, "theme", "sections", "clx-pack-boot.liquid")

WIDGET = [
("doc: pk_default_tier",
r"""    pk_features     csv, pack page only (templates/product.tc-pack.json):""",
r"""    pk_default_tier 1 / 3 / 6 (default 1): the tier a link without ?pack= opens on (the pack page: 6, as TC's pack URLs)
    pk_features     csv, pack page only (templates/product.tc-pack.json):"""),

("root carries the default tier",
r"""     data-features="{{ pk_features | default: '' | escape }}""" + '"',
r"""     data-features="{{ pk_features | default: '' | escape }}"
     data-default-tier="{{ pk_default_tier | default: 1 }}""" + '"'),

("render the gallery with the default tier",
r"""{%- if pk_features contains 'gallery' -%}{%- render 'clx-pack-gallery', pg_sid: pk_sid, pg_product: pk_p -%}{%- endif %}""",
r"""{%- if pk_features contains 'gallery' -%}{%- render 'clx-pack-gallery', pg_sid: pk_sid, pg_product: pk_p, pg_default_tier: pk_default_tier -%}{%- endif %}"""),

("JS: default tier",
r"""  var FEAT = {};""",
r"""  var DEF_TIER = parseInt(ROOT.getAttribute('data-default-tier'), 10) || 1;
  if (DEF_TIER !== 3 && DEF_TIER !== 6) DEF_TIER = 1;
  var FEAT = {};"""),

("URL carries ?pack= only when it differs from the default",
r"""    try { var u = new URL(location.href); if (q > 1) u.searchParams.set('pack', String(q)); else u.searchParams.delete('pack'); history.replaceState(history.state, '', u.toString()); } catch (e) {}""",
r"""    try { var u = new URL(location.href); if (q !== DEF_TIER) u.searchParams.set('pack', String(q)); else u.searchParams.delete('pack'); history.replaceState(history.state, '', u.toString()); } catch (e) {}"""),

("boot: ?pack=1|3|6, else the default tier",
r"""  var pq = parseInt(new URLSearchParams(location.search).get('pack'), 10);""",
r"""  var pqs = new URLSearchParams(location.search).get('pack');
  var pq = parseInt(pqs, 10);
  if (pq !== 1 && pq !== 3 && pq !== 6) pq = DEF_TIER;"""),

("top price follows the tier (packpage), instalments hidden in pack mode",
r"""  var render = function (opts) {
    opts = opts || {};""",
r"""  /* The price under the title follows the pack (plan 5.2). The theme writes those displays itself on every variant
     update, so the pack numbers are re-applied after it; Singles gets the theme's own last render back. */
  var TOP = null, topBusy = false;
  var topPrice = function () {
    if (!FEAT.packpage) return;
    var sec = document.querySelector('.pp-section-' + SID.replace(/[^\w-]/g, ''));
    if (!sec) return;
    if (!TOP) {
      TOP = { els: Array.prototype.slice.call(sec.querySelectorAll('.pdp-price-display')), mo: null };
      TOP.els.forEach(function (el) { el.setAttribute('data-pk-theme', el.innerHTML); });
      TOP.mo = new MutationObserver(function (recs) {
        if (topBusy) return;
        recs.forEach(function (r) { var el = r.target.closest ? r.target.closest('.pdp-price-display') : null; if (el && !el.hasAttribute('data-pk-mine')) el.setAttribute('data-pk-theme', el.innerHTML); });
        topPrice();
      });
      TOP.els.forEach(function (el) { TOP.mo.observe(el, { childList: true, subtree: true, characterData: true }); });
    }
    var t = totals(), q = S.qty, pay = sec.querySelector('[data-celeste-installments]');
    topBusy = true;
    TOP.els.forEach(function (el) {
      if (q === 1) {
        if (el.hasAttribute('data-pk-mine')) { el.innerHTML = el.getAttribute('data-pk-theme') || el.innerHTML; el.removeAttribute('data-pk-mine'); }
        return;
      }
      var promo = el.querySelector('.pdp-inline-promo-pill, .pdp-promo-pill');
      var html = '<span class="pdp-sale-price">' + money(t.total) + '</span>' +
        (el.getAttribute('data-show-compare-price') !== 'false' ? '<span class="pdp-compare-price">' + money(t.was) + '</span>' : '') +
        (promo ? promo.outerHTML : '');
      if (el.getAttribute('data-pk-mine') !== html) { el.innerHTML = html; el.setAttribute('data-pk-mine', html); }
    });
    if (pay) pay.style.display = q === 1 ? '' : 'none';
    if (TOP.mo) TOP.mo.takeRecords();
    topBusy = false;
  };

  var render = function (opts) {
    opts = opts || {};"""),

("render ends with the top price",
r"""    sync();
    emit();
  };""",
r"""    sync();
    emit();
    topPrice();
  };"""),
]

GALLERY = [
("early paint: the default tier too",
r"""    var m = /[?&]pack=(3|6)(?:&|$)/.exec(location.search);
    if (!m) return;
    var t = +m[1], W = {};""",
r"""    var m = /[?&]pack=(1|3|6)(?:&|$)/.exec(location.search);
    var t = m ? +m[1] : DEF_TIER, W = {};
    if (t !== 3 && t !== 6) return;"""),
("default tier from the render call",
r"""  var SID = {{ pg_sid | json }};
  var CFG = {};""",
r"""  var SID = {{ pg_sid | json }};
  var DEF_TIER = {{ pg_default_tier | default: 1 | json }};
  var CFG = {};"""),
]

BOOT = [
("boot guard: ?pack=3|6, or no ?pack= when the default tier is a pack",
r"""      if (!/[?&]pack=(3|6)(&|$)/.test(location.search)) return;""",
r"""      var m = /[?&]pack=(1|3|6)(&|$)/.exec(location.search), def = {{ section.settings.default_tier | default: '1' | json }};
      var tier = m ? m[1] : def;
      if (tier !== '3' && tier !== '6') return;"""),
("boot section setting",
r"""  "settings": [
    { "type": "paragraph", "content": "Pack page only. Keeps the gallery hidden for a moment when a link opens a pack (?pack=3 or ?pack=6), until the pack's own photos are in place. Renders nothing visible." }
  ]""",
r"""  "settings": [
    { "type": "paragraph", "content": "Pack page only. Keeps the gallery hidden for a moment when a link opens a pack (?pack=3 or ?pack=6, or no ?pack= when the page opens on a pack), until the pack's own photos are in place. Renders nothing visible." },
    { "type": "select", "id": "default_tier", "label": "Tier a link without ?pack= opens on (match the widget's pk_default_tier)", "default": "1",
      "options": [{ "value": "1", "label": "Singles" }, { "value": "3", "label": "3-Pack" }, { "value": "6", "label": "6-Pack" }] }
  ]"""),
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
    apply(W, WIDGET)
    apply(G, GALLERY)
    apply(B, BOOT)
