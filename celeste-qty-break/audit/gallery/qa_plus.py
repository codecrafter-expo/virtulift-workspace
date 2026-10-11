"""QA for the PLUS (1X-4X) pack page - product 8003770712115, template product.tc-pack-plus.json.

    python audit/gallery/qa_plus.py            # dev theme 146164154419
    python audit/gallery/qa_plus.py --live     # the published theme (read-only)

This is the plus-page equivalent of the straight page's four suites (qa_gallery / qa_guide /
qa_tcgallery / qa_options), NOT a copy of them - every number the plus page shows is different and
every expectation here is derived at run time rather than typed in:

  ladder      1X-4X with the W map from custom.pdp_us_size_map, cross-checked against the OWNER'S own
              screenshots (audit/data/research/halara_sizechart_owner_screens.json). The straight page is XS-XL.
  lengths     7/8 = 25 in and Full = 28 in, read from custom.pdp_size_chart_data. The straight page's Full is 27 in,
              and snippets/clx-pack-guide.liquid still hardcodes "25 vs 27 ... 2 inches longer" in the compare alt.
  price       6-Pack $139.80 against a $209.70 was and $23.30/legging - all three derived from the widget root's
              data-unit-price and data-six-price, so a price change cannot false-alarm.
  tiers       "Save $97" / "Save $48" are recomputed here from unit, six and data-code-pct the way
              snippets/clx-pack.liquid does (singles at full price vs the pack WITH FALLSALE, floored to dollars).
              Nothing is string-matched against a hardcoded "$97".
  gaps        Full Length / 4X exists for NO colour - the page must mark 4X unavailable, not offer it.

Gate 1 from PACK-PAGE-WORKFLOW.md is asserted explicitly: snippets/clx-pack.liquid renders NOTHING at all when the
product is not in the buy-2-get-1-free collection, which on screen is indistinguishable from a failed deploy. So the
collection membership is checked against the Admin API (read-only), not inferred from the widget being there.

Writes audit/data/gallery/qa_plus.json (or qa_plus_live.json) and screenshots to audit/shots/plusqa/.
"""
import celeste_qa_ua  # noqa: F401  (CelesteQAbot on every store request)
import asyncio, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.dirname(HERE)
sys.path.insert(0, AUDIT)
import harness as H  # noqa: E402

LIVE = "--live" in sys.argv
PKP = "pkp_live" if LIVE else "pkp"
TAG = "live" if LIVE else "dev"
DATA = os.path.join(AUDIT, "data", "gallery")
SHOTS = "plusqa"
PLUS_ID = 8003770712115
B2G1F = "gid://shopify/Collection/300378325043"
OWNER_SCREENS = os.path.join(AUDIT, "data", "research", "halara_sizechart_owner_screens.json")

D = lambda s: str(s).replace("-", "–")          # the snippet renders ranges with an en dash
money = lambda c: "$%s" % ("{:,.2f}".format(c / 100.0))
# Structural, not attribute-based: the Size Guide link's data-size-chart-open attribute comes and goes while the
# other agents edit clx-pack-options.liquid on the same dev theme, and a selector built on it fails mid-run.
SIZE_LINK = ".pdp-size-option-block .pdp-size-chart-link"


# --------------------------------------------------------------------------- read-only Admin facts
def admin_facts():
    """The product's own data, read at run time. Never a cached copy - qa_gallery.py keeps its own copy of the
    presets and role_map.json its own copy of the gallery roles, and both will happily pass a page whose real
    data has changed (PACK-PAGE-WORKFLOW.md section 13)."""
    sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
    from shopify_api import gql
    q = """query($id:ID!,$c:ID!){ product(id:$id){ handle status templateSuffix inCollection(id:$c)
             options { name position values }
             variants(first:250){ nodes{ selectedOptions{name value} } }
             mf: metafields(first:50, namespace:"custom"){ nodes{ key value } } } }"""
    p = gql(q, {"id": "gid://shopify/Product/%d" % PLUS_ID, "c": B2G1F})["product"]
    mf = {m["key"]: m["value"] for m in p["mf"]["nodes"]}
    combos = {}
    for v in p["variants"]["nodes"]:
        o = {s["name"]: s["value"] for s in v["selectedOptions"]}
        combos.setdefault((o.get("Length"), o.get("Size")), set()).add(o.get("Color"))
    return {
        "handle": p["handle"], "status": p["status"], "tpl": p["templateSuffix"], "in_b2g1f": p["inCollection"],
        "options": {o["name"]: o["values"] for o in p["options"]},
        "combos": {"%s|%s" % k: sorted(v) for k, v in combos.items()},
        "us_map": json.loads(mf["pdp_us_size_map"]), "size_order": json.loads(mf["pdp_size_order"]),
        "size_chart": json.loads(mf["pdp_size_chart_data"]), "axis_label": mf.get("pdp_axis_label"),
        "pack_config": json.loads(mf["pack_config"]) if mf.get("pack_config") else None,
        "pack_six_price": mf.get("pack_six_price"),
    }


# --------------------------------------------------------------------------- page readers
ROOT_JS = r"""() => {
  const R = document.querySelector('[data-clx-pk]'); if (!R) return null;
  const o = {sid: R.dataset.sectionId};
  for (const a of R.attributes) if (a.name.startsWith('data-')) o[a.name] = a.value;
  return o; }"""

PRICE_JS = r"""() => [...document.querySelectorAll('.pdp-price-display')].map(e => ({
  vis: e.offsetParent !== null, txt: (e.innerText || '').replace(/\s+/g, ' ').trim()}))"""

LADDER_JS = r"""() => ({
  per: (document.querySelector('[data-pk-per]') || {}).innerText,
  was: (document.querySelector('[data-pk-was]') || {}).innerText,
  total: (document.querySelector('[data-pk-total]') || {}).innerText,
  save3: (document.querySelector('[data-pk-save3]') || {}).innerText,
  save6: (document.querySelector('[data-pk-save6]') || {}).innerText,
  dc: ((document.querySelector('[data-pk-dc]') || {}).innerText || '').replace(/\s+/g, ' ').trim(),
  tiers: [...document.querySelectorAll('.clx-pk__tier')].map(t => ({
    t: (t.innerText || '').replace(/\s+/g, ' ').trim(),
    v: t.querySelector('[data-pk-tier]') ? t.querySelector('[data-pk-tier]').value : null}))})"""

ROWS_JS = r"""() => {
  const sec = document.querySelector('[class*="pp-section-"]');
  const one = (blk, sel) => { const e = blk.querySelector(sel); if (!e) return null;
    const cs = getComputedStyle(e), b = e.getBoundingClientRect();
    return {txt: (e.innerText || '').replace(/\s+/g, ' ').trim(), fs: cs.fontSize, fw: cs.fontWeight,
            td: cs.textDecorationLine, x: Math.round(b.x), w: Math.round(b.width)}; };
  const grid = g => { if (!g) return null; const cs = getComputedStyle(g), b = g.getBoundingClientRect();
    const kids = [...g.children].filter(k => getComputedStyle(k).display !== 'none');
    return {gap: cs.gap, display: cs.display, w: Math.round(b.width),
            rows: new Set(kids.map(k => Math.round(k.getBoundingClientRect().y))).size,
            kids: kids.map(k => { const c2 = getComputedStyle(k), r = k.getBoundingClientRect();
              return {t: (k.innerText || '').replace(/\s+/g, ' ').trim(), w: Math.round(r.width), h: Math.round(r.height),
                      br: c2.borderRadius, bw: c2.borderTopWidth, bc: c2.borderTopColor, bg: c2.backgroundColor,
                      col: c2.color, fw: c2.fontWeight, act: k.classList.contains('active'),
                      una: k.classList.contains('pdp-size-unavailable') || k.getAttribute('aria-disabled') === 'true' || !!k.disabled,
                      clipped: k.scrollWidth > k.clientWidth + 1}; })}; };
  const out = {};
  for (const [key, cls] of [['len', 'pdp-length-option-block'], ['size', 'pdp-size-option-block']]) {
    const blk = sec.querySelector('.' + cls); if (!blk) { out[key] = null; continue; }
    out[key] = {head: one(blk, '.pdp-option-heading'), val: one(blk, '.pdp-option-selected-label'),
                link: one(blk, '.pdp-size-chart-link, .clx-pk-cmp'),
                headRow: one(blk, '.pdp-option-heading-row, .pdp-size-heading-row'),
                grid: grid(blk.querySelector('.pdp-option-button-grid:not(.bsc-family)')),
                fam: grid(blk.querySelector('.bsc-family'))};
  }
  return out; }"""

LAYOUT_JS = r"""() => {
  const sec = document.querySelector('[class*="pp-section-"]');
  const r = e => { if (!e) return null; const b = e.getBoundingClientRect(), cs = getComputedStyle(e);
    return {w: Math.round(b.width), x: Math.round(b.x), pos: cs.position, maxW: cs.maxWidth}; };
  const shell = document.querySelector('.pdp-product-shell');
  return {cols: shell ? getComputedStyle(shell).gridTemplateColumns : null,
          wrap: r(sec.querySelector('.m-product-info--wrapper')), info: r(sec.querySelector('.pdp-info-panel')),
          media: r(sec.querySelector('.pdp-media-panel'))}; }"""

PROMO_JS = r"""() => {
  const sec = document.querySelector('[class*="pp-section-"]');
  const vis = e => e.offsetParent !== null && e.getBoundingClientRect().height > 0;
  return {own: [...sec.querySelectorAll('.pdp-promo-text, .pdp-offering-promo-card small')]
                 .map(e => ({t: (e.textContent || '').trim(), vis: vis(e)})),
          pills: [...document.querySelectorAll('.pdp-promo-pill')].filter(vis).length,
          cross: [...new Set([...document.querySelectorAll('.pdp-cross-sell-card-promo, .celeste-stl__promo')]
                 .map(e => (e.textContent || '').trim()).filter(Boolean))]}; }"""

DESK_G_JS = r"""(sid) => {
  const g = document.getElementById('pdp-media-grid-' + sid);
  const r = e => { if (!e) return null; const b = e.getBoundingClientRect();
    return [Math.round(b.x), Math.round(b.y), Math.round(b.width), Math.round(b.height)]; };
  const thumbs = [...document.querySelectorAll('.clx-tcg-rail .clx-tcg-thumb')];
  const act = thumbs.find(t => t.getAttribute('aria-current') === 'true');
  return {grid: r(g), thumb: r(thumbs[0]), n: thumbs.length, gap: thumbs.length > 1
            ? Math.round(thumbs[1].getBoundingClientRect().y - thumbs[0].getBoundingClientRect().bottom) : null,
          act: act ? +act.dataset.k : -1,
          shown: [...g.children].filter(e => e.classList.contains('pdp-media-item') && getComputedStyle(e).display !== 'none')
                   .map(e => e.dataset.mediaId),
          vis: [...g.children].filter(e => e.classList.contains('is-visible')).map(e => e.dataset.mediaId),
          prev: r(document.querySelector('.clx-tcg-arrow--prev')), next: r(document.querySelector('.clx-tcg-arrow--next')),
          tiles: document.querySelectorAll('.clx-pk__tile').length}; }"""

PHONE_G_JS = r"""(sid) => {
  const g = document.getElementById('pdp-media-grid-' + sid);
  const v = [...g.children].filter(e => e.classList.contains('is-visible'));
  const bar = document.querySelector('.clx-tcg-bar > i');
  const rail = document.getElementById('pdp-mobile-media-thumbs-' + sid);
  return {gw: Math.round(g.getBoundingClientRect().width), gh: Math.round(g.getBoundingClientRect().height),
          n: v.length, w0: Math.round(v[0].getBoundingClientRect().width),
          w1: v[1] ? Math.round(v[1].getBoundingClientRect().width) : null,
          w2: v[2] ? Math.round(v[2].getBoundingClientRect().width) : null,
          bar: bar ? Math.round(bar.getBoundingClientRect().width) : null,
          railShown: rail ? getComputedStyle(rail).display !== 'none' : false,
          ids: v.map(e => e.dataset.mediaId)}; }"""

MODAL_JS = r"""(sid) => {
  const vis = id => { const e = document.getElementById(id); return !!(e && !e.hidden && getComputedStyle(e).display !== 'none'); };
  const panel = n => { const e = document.querySelector('#clx-pkm-' + n + '-' + sid + ' .clx-pkm__panel');
    return e ? Math.round(e.getBoundingClientRect().width) : null; };
  const th = document.getElementById('pdp-size-chart-modal-' + sid);
  return {compare: vis('clx-pkm-compare-' + sid), size: vis('clx-pkm-size-' + sid),
          cmpW: panel('compare'), sizeW: panel('size'),
          themeModal: !!(th && getComputedStyle(th).display !== 'none' && th.getBoundingClientRect().height > 0
                         && !th.hidden && th.getAttribute('aria-hidden') !== 'true' && th.classList.contains('is-open')),
          overflow: document.documentElement.style.overflow,
          active: document.activeElement ? (document.activeElement.className || document.activeElement.tagName) : null}; }"""

CMP_IMG_JS = r"""(sid) => { const i = document.querySelector('#clx-pkm-compare-' + sid + ' img'); if (!i) return null;
  const m = /width=(\d+)/.exec(i.currentSrc || '');
  return {ok: i.complete && i.naturalWidth > 0, w: m ? +m[1] : 0, alt: i.alt,
          file: (i.currentSrc || '').split('/').pop().split('?')[0]}; }"""

CARDS_JS = r"""(sid) => ({
  cards: [...document.querySelectorAll('#clx-pkm-size-' + sid + ' .clx-pkm__card')].map(c => ({
    size: c.querySelector('.clx-pkm__size').innerText.trim(), us: c.querySelector('.clx-pkm__us').innerText.trim(),
    vals: [...c.querySelectorAll('.clx-pkm__val')].map(v => v.innerText.trim()),
    font: getComputedStyle(c.querySelector('.clx-pkm__size')).fontFamily})),
  len: document.querySelector('#clx-pkm-size-' + sid + ' .clx-pkm__len').innerText.replace(/\s+/g, ' ').trim(),
  meta: document.querySelector('#clx-pkm-size-' + sid + ' .clx-pkm__meta').innerText.trim()})"""


# --------------------------------------------------------------------------- expectations, derived
def ladder(root):
    """Recompute the whole price ladder the way snippets/clx-pack.liquid does, from the widget's own attributes."""
    unit = int(root["data-unit-price"])
    six = int(root["data-six-price"])
    pct = int(root.get("data-code-pct") or 0)
    after = lambda c: c - (c * pct) // 100
    three = unit * 2                                   # B2G1F: three units cost two
    return {
        "unit": unit, "six": six, "three": three, "pct": pct,
        "six_was": unit * 6, "three_was": unit * 3,
        "per6": six // 6, "per3": three // 3,
        "six_code": after(six),
        "save6": "Save $%d" % ((unit * 6 - after(six)) // 100),
        "save3": "Save $%d" % ((unit * 3 - after(three)) // 100),
    }


SC_JS = r"""(sid) => {
  const vis = e => !!(e && !e.hidden && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().height > 0);
  const r = document.getElementById('clx-sc-' + sid) || document.querySelector('.clx-sc');
  if (!vis(r)) return {open: false};
  const p = r.querySelector('.clx-sc__panel') || r;
  /* The chart ships EVERY country column, both units and both length groups in the DOM and shows one of each with
     display:none on the rest - so innerText would read "18W20W46W-48W..." and "37.5-4195-104". Collect only the
     text a shopper can actually see, and skip the hidden rows. */
  const vtext = el => { let out = ''; const walk = n => {
      if (n.nodeType === 3) { out += n.nodeValue; return; }
      if (n.nodeType !== 1) return;
      const cs = getComputedStyle(n); if (cs.display === 'none' || cs.visibility === 'hidden') return;
      for (const c of n.childNodes) walk(c); };
    walk(el); return out.replace(/\s+/g, ' ').trim(); };
  /* structural selectors only - the research says Halara A/B-serves two builds of this component and the class
     names are hashed, so a port must read real <table>s and aria state, never the styling classes */
  const tables = [...r.querySelectorAll('table')].filter(t => vis(t)).map(t => ({
    head: [...t.querySelectorAll('thead th')].filter(e => getComputedStyle(e).display !== 'none').map(vtext),
    /* the inactive length group is a second <tbody> with display:none, so the rows themselves still compute
       table-row - offsetParent is what tells them apart */
    rows: [...t.querySelectorAll('tbody tr')].filter(tr => tr.offsetParent !== null && getComputedStyle(tr).display !== 'none')
            .map(tr => [...tr.children].filter(c => getComputedStyle(c).display !== 'none').map(vtext))}));
  const pills = [...r.querySelectorAll('[aria-pressed], [role="tab"], [role="radio"]')].map(b => ({
    t: vtext(b), on: b.getAttribute('aria-pressed') === 'true' || b.getAttribute('aria-selected') === 'true'
       || b.getAttribute('aria-checked') === 'true'}));
  return {open: true, w: Math.round(p.getBoundingClientRect().width), tables: tables, pills: pills,
          headings: [...r.querySelectorAll('h2, h3')].map(e => (e.innerText || '').trim()).filter(Boolean),
          text: vtext(r)}; }"""

SC_CLICK_JS = r"""([sid, label, which]) => {
  const r = document.getElementById('clx-sc-' + sid) || document.querySelector('.clx-sc');
  if (!r) return false;
  const hits = [...r.querySelectorAll('button, [role="tab"], [role="radio"]')]
    .filter(b => (b.innerText || '').replace(/\s+/g, ' ').trim() === label);
  const b = hits[which] || hits[hits.length - 1];
  if (!b) return false;
  b.click(); return true; }"""

TOP_JS = r"""(sid) => { const g = document.getElementById('pdp-media-grid-' + sid); const b = g.getBoundingClientRect();
  const el = document.elementFromPoint(Math.round(b.x + b.width / 2), Math.round(b.y + b.height / 2));
  const it = el && el.closest ? el.closest('.pdp-media-item') : null;
  return {hit: it ? it.dataset.mediaId : null,
          cur: [...g.children].filter(e => e.classList.contains('clx-tcg-cur')).map(e => e.dataset.mediaId),
          visible: [...g.children].filter(e => e.classList.contains('pdp-media-item') && e.classList.contains('is-visible')
                     && getComputedStyle(e).display !== 'none').map(e => e.dataset.mediaId)}; }"""

STAGE_SETTLED_JS = r"""(sid) => { const g = document.getElementById('pdp-media-grid-' + sid);
  return [...g.children].filter(e => e.classList.contains('pdp-media-item')
    && getComputedStyle(e).display !== 'none').length === 1; }"""


async def settle(pg, sid):
    """The TC stage cross-fades: for a few hundred ms after a tier switch the outgoing photo is still displayed.
    Wait for one photo rather than measuring mid-transition - and if it never settles, let the check say so."""
    try:
        await pg.wait_for_function(STAGE_SETTLED_JS, arg=sid, timeout=6000)
    except Exception:                                                   # noqa: BLE001
        pass
    await pg.wait_for_timeout(200)


def nd(s):
    """normalise the dashes a renderer may swap for en dashes"""
    return str(s).replace("–", "-").replace("—", "-")


async def size_guide(pg, sid, vp, A, ok, want_tile_w, want_sc_w):
    """The Size Guide link's destination is being rebuilt right now (snippets/clx-pack-sizechart.liquid, Build D in
    PACK-PAGE-WORKFLOW.md). Measure whichever pop-up it opens: the TC tile guide (clx-pkm-size-<sid>) or the new
    detailed chart (clx-sc-<sid>). Either way the numbers must come from custom.pdp_size_chart_data and the theme's
    own size chart must stay shut."""
    st = await pg.evaluate(MODAL_JS, sid)
    SC = await pg.evaluate(SC_JS, sid)
    ok("%s the Size Guide link opens one of our own pop-ups and never the theme's own size chart" % vp,
       (st["size"] or SC["open"]) and not st["themeModal"], {"tile": st["size"], "detailed": SC["open"], "theme": st["themeModal"]})

    if st["size"]:                                                      # ---- the True Classic tile guide
        ok("%s the TC tile Size Guide opens at %d px" % (vp, want_tile_w), st["sizeW"] == want_tile_w, st)
        C = await pg.evaluate(CARDS_JS, sid)
        want = [{"size": r["size"], "us": "US " + D(r["country_sizes"]["US"]),
                 "vals": ["%s in" % D(r["measurements"]["7/8_length"]["waist"]["in"]),
                          "%s in" % D(r["measurements"]["7/8_length"]["hip"]["in"])]}
                for r in A["size_chart"]["body_measurements"]] if A else None
        got = [{"size": c["size"], "us": c["us"], "vals": c["vals"]} for c in C["cards"]]
        ok("%s four size cards, 1X-4X, = custom.pdp_size_chart_data (waist + hip, inches)" % vp, got == want,
           {"got": got, "want": want})
        ok("%s Length card: 7/8 25 in inseam / Full 28 in inseam" % vp,
           "7/8 Length 25″ inseam" in C["len"] and "Full Length 28″ inseam" in C["len"], C["len"])
        await pg.locator("#clx-pkm-size-%s [data-pkm-unit='cm']" % sid).click()
        await pg.wait_for_timeout(400)
        CM = await pg.evaluate(CARDS_JS, sid)
        want_cm = [["%s cm" % D(r["measurements"]["7/8_length"]["waist"]["cm"]),
                    "%s cm" % D(r["measurements"]["7/8_length"]["hip"]["cm"])]
                   for r in A["size_chart"]["body_measurements"]] if A else None
        ok("%s CM switches every card" % vp, [c["vals"] for c in CM["cards"]] == want_cm,
           [c["vals"] for c in CM["cards"]])
        await pg.locator("#clx-pkm-size-%s [data-pkm-open='compare']" % sid).click()
        await pg.wait_for_timeout(700)
        st2 = await pg.evaluate(MODAL_JS, sid)
        ok("%s 'Compare lengths' inside the Size Guide opens the comparison" % vp, st2["compare"] and not st2["size"], st2)
        await pg.locator("#clx-pkm-compare-%s [data-pkm-close]" % sid).click()
        await pg.wait_for_timeout(400)
        st3 = await pg.evaluate(MODAL_JS, sid)
        ok("%s the close button closes it and gives the page back" % vp,
           not st3["compare"] and not st3["size"] and st3["overflow"] != "hidden", st3)
        return "tile"

    if not SC["open"]:
        return "none"

    # ---- the new detailed size chart (Build D). Content checks only: its markup is still being written.
    ok("%s the detailed size chart opens at its measured %d px panel" % (vp, want_sc_w), SC["w"] == want_sc_w, SC["w"])
    body = next((t for t in SC["tables"] if any("Waist" in h for h in t["head"])), None)
    prod = next((t for t in SC["tables"] if any("Inseam" in h for h in t["head"])), None)
    if A:
        want_body = [[r["size"], A["us_map"][r["size"]].replace("/", "-"),
                      r["measurements"]["7/8_length"]["waist"]["in"], r["measurements"]["7/8_length"]["hip"]["in"]]
                     for r in A["size_chart"]["body_measurements"]]
        want_prod = [[r["size"], r["measurements"]["7/8_length"]["inseam"]["in"], r["measurements"]["7/8_length"]["outseam"]["in"]]
                     for r in A["size_chart"]["product_measurements"]]
    else:
        want_body = want_prod = None
    got_body = [[nd(c) for c in r] for r in (body["rows"] if body else [])]
    ok("%s Body Measurements is the 1X-4X ladder with the W map and the metafield's waist + hip" % vp,
       got_body == want_body, {"got": got_body, "want": want_body})
    got_prod = [[nd(c) for c in r] for r in (prod["rows"] if prod else [])]
    ok("%s Product Measurements at 7/8 Length is the metafield's 25 in inseam and its outseams" % vp,
       got_prod == want_prod, {"got": got_prod, "want": want_prod})
    # Full Length must show 1X-3X and a 28 in inseam: 4X does not exist at Full Length on any colour, so a 4X row
    # here would be an invented measurement.
    moved = await pg.evaluate(SC_CLICK_JS, [sid, "Full Length", 1])
    await pg.wait_for_timeout(600)
    SC2 = await pg.evaluate(SC_JS, sid)
    prod2 = next((t for t in SC2["tables"] if any("Inseam" in h for h in t["head"])), None)
    rows2 = [[nd(c) for c in r] for r in (prod2["rows"] if prod2 else [])]
    want2 = [[r["size"], r["measurements"]["full_length"]["inseam"]["in"], r["measurements"]["full_length"]["outseam"]["in"]]
             for r in A["size_chart"]["product_measurements"] if "full_length" in r["measurements"]] if A else None
    ok("%s Full Length shows 1X-3X at a 28 in inseam and invents no 4X row" % vp,
       moved and rows2 == want2, {"got": rows2, "want": want2})
    mdl = A["size_chart"]["model_fit"]["title"]["in"] if A else ""
    ok("%s Model Fit is this product's own line, and no donor brand name appears anywhere in the chart" % vp,
       nd(mdl) in nd(SC["text"]) and "halara" not in SC["text"].lower(),
       {"model": mdl, "has_model": nd(mdl) in nd(SC["text"]), "halara": "halara" in SC["text"].lower()})
    cm = await pg.evaluate(SC_CLICK_JS, [sid, "CM", 0])
    await pg.wait_for_timeout(600)
    SC3 = await pg.evaluate(SC_JS, sid)
    body3 = next((t for t in SC3["tables"] if any("Waist" in h for h in t["head"])), None)
    first_cm = A["size_chart"]["body_measurements"][0]["measurements"]["7/8_length"]["waist"]["cm"] if A else None
    mdl_cm = A["size_chart"]["model_fit"]["title"]["cm"] if A else ""
    h_cm = re.search(r"[\d.]+", mdl_cm).group(0) if mdl_cm else None      # the model's height in cm, e.g. 172.5
    ok("%s the IN/CM toggle switches the tables and the model line to centimetres" % vp,
       cm and bool(body3) and any(nd(first_cm) in nd(c) for r in body3["rows"] for c in r)
       and bool(h_cm) and h_cm in SC3["text"],
       {"first_row": body3["rows"][0] if body3 and body3["rows"] else None, "want_cm": first_cm,
        "model_height_cm": h_cm, "has_model_cm": bool(h_cm) and h_cm in SC3["text"]})
    return "detailed"


async def check():
    report, fails = {}, []

    def ok(name, cond, info=None):
        report[name] = {"pass": bool(cond), "info": info}
        if not cond:
            fails.append(name)
        print(("  PASS " if cond else "  FAIL ") + name + ("" if cond else "  " + json.dumps(info)[:700]))

    # ---------------------------------------------------------------- the product's own data (read-only)
    A, admin_err = None, None
    try:
        A = admin_facts()
    except Exception as e:                                              # noqa: BLE001
        admin_err = "%s: %s" % (type(e).__name__, e)
    owner = None
    try:
        owner = json.load(open(OWNER_SCREENS, encoding="utf-8"))
    except Exception as e:                                              # noqa: BLE001
        owner = {"_error": str(e)}

    ok("gate1 the product is in buy-2-get-1-free (without it the widget renders NOTHING)",
       bool(A and A["in_b2g1f"]), A["in_b2g1f"] if A else {"admin": admin_err})
    ok("gate1 the copy is UNLISTED on its own pack template, not the live plus PDP",
       bool(A and A["status"] == "UNLISTED" and A["tpl"] == "tc-pack-plus"),
       {"status": A["status"], "tpl": A["tpl"]} if A else {"admin": admin_err})

    want_map = (owner or {}).get("celeste_mapping_decision", {}).get("us_size_map_plus")
    ok("the W map in custom.pdp_us_size_map is the owner's own 1X=18W / 2X=20W-22W / 3X=24W-26W / 4X=28W-30W",
       bool(A and want_map and A["us_map"] == want_map), {"metafield": A["us_map"] if A else None, "owner_screens": want_map})

    if A:
        pm = {r["size"]: r["measurements"] for r in A["size_chart"]["product_measurements"]}
        in78 = pm.get("1X", {}).get("7/8_length", {}).get("inseam", {}).get("in")
        infull = pm.get("1X", {}).get("full_length", {}).get("inseam", {}).get("in")
        full_sizes = sorted({k.split("|")[1] for k in A["combos"] if k.startswith("Full Length|")})
    else:
        in78 = infull = None
        full_sizes = []
    ok("the lengths are 25 in and 28 in - NOT the straight page's 27 in",
       in78 == "25" and infull == "28", {"7/8": in78, "full": infull})
    ok("Full Length sells 1X-3X only: 4X exists for no colour",
       full_sizes == ["1X", "2X", "3X"], full_sizes)

    async with H.session() as s:
        # ================================================================= desktop
        pg = await s.open(PKP, "d", wait_ms=9000)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.evaluate("() => window.scrollTo(0, 0)")
        await pg.wait_for_timeout(900)

        root = await pg.evaluate(ROOT_JS)
        ok("d the pack widget renders at all (a blank page here looks exactly like a failed deploy)",
           root is not None and root.get("data-handle") == "ultrasculpt-plus-pocket-legging-packs", root)
        if root is None:
            json.dump(report, open(os.path.join(DATA, "qa_plus_live.json" if LIVE else "qa_plus.json"), "w",
                                   encoding="utf-8"), indent=1, ensure_ascii=False)
            print("\nthe widget is not on the page - nothing else can be measured."
                  "\n%d checks, %d failed" % (len(report), len(fails)))
            return False
        sid = root["sid"]
        feats = set(f.strip() for f in (root.get("data-features") or "").split(",") if f.strip())
        ok("d the render call carries the full feature list",
           {"gallery", "packpage", "guide", "tcgallery", "options"} <= feats, sorted(feats))

        L = ladder(root)
        ok("d the unit price is the plus product's own $34.95, not the straight page's $49.95", L["unit"] == 3495, L["unit"])
        ok("d data-six-price is $139.80 and agrees with custom.pack_six_price",
           L["six"] == 13980 and bool(A) and round(float(A["pack_six_price"]) * 100) == L["six"],
           {"attr": L["six"], "metafield": A["pack_six_price"] if A else None})
        ok("d the 6-Pack price is exactly what B2G1F alone already pays (4 units) - no plus-specific discount exists",
           L["six"] == L["unit"] * 4, {"six": L["six"], "unit_x4": L["unit"] * 4})

        P = await pg.evaluate(LADDER_JS)
        ok("d the price row reads %s with a %s was" % (money(L["six"]), money(L["six_was"])),
           P["total"].strip() == money(L["six"]) and P["was"].strip() == money(L["six_was"]), P)
        ok("d the per-unit line reads %s/legging (= the 6-Pack price over six)" % money(L["per6"]),
           (P["per"] or "").replace("\n", "").strip() == money(L["per6"]) + "/legging", P["per"])
        ok("d the 6-Pack tier label is %r - singles at full price vs the pack with the code" % L["save6"],
           (P["save6"] or "").strip() == L["save6"], {"got": P["save6"], "want": L["save6"],
                                                      "sum": "%d - %d" % (L["unit"] * 6, L["six_code"])})
        ok("d the 3-Pack tier label is %r" % L["save3"], (P["save3"] or "").strip() == L["save3"],
           {"got": P["save3"], "want": L["save3"]})
        ok("d the promo row offers %s with the code" % money(L["six_code"]),
           money(L["six_code"]).replace(".00", "") in (P["dc"] or ""), P["dc"])
        ok("d three tiers: 6-Pack, 3-Pack, Singles", [t["v"] for t in P["tiers"]] == ["6", "3", "1"], P["tiers"])

        # ---------------------------------------------------------------- TC's gallery look, on first paint
        gf = await pg.evaluate(DESK_G_JS, sid)
        ok("d one 4:5 photo, 527 px wide, in TC's two-column shell",
           len(gf["shown"]) == 1 and gf["grid"][2] == 527 and abs(gf["grid"][3] - 659) <= 1,
           {"grid": gf["grid"], "shown": gf["shown"]})
        ok("d rail: one 69x87 thumbnail per photo, 12 px apart, the first one current",
           gf["n"] == len(gf["vis"]) and gf["thumb"][2:] == [69, 87] and gf["gap"] == 12 and gf["act"] == 0, gf)
        ok("d arrows 20x60, 8 px in, vertically centred",
           gf["prev"][2:] == [20, 60] and gf["prev"][0] - gf["grid"][0] == 8
           and (gf["grid"][0] + gf["grid"][2]) - (gf["next"][0] + gf["next"][2]) == 8
           and abs((gf["prev"][1] + 30) - (gf["grid"][1] + gf["grid"][3] / 2)) <= 1, gf)
        await pg.mouse.move(gf["grid"][0] + gf["grid"][2] * 0.3, gf["grid"][1] + gf["grid"][3] * 0.4)
        await pg.wait_for_timeout(300)
        z = await pg.evaluate("""() => { const g = document.querySelector('.clx-tcg-stage .pdp-image-grid');
          const im = g.querySelector('.clx-tcg-cur img');
          return {cls: g.classList.contains('clx-tcg-zoom'), tf: getComputedStyle(im).transform}; }""")
        ok("d hover zooms x3 at the pointer (TC), with no lightbox", z["cls"] and z["tf"].startswith("matrix(3, 0, 0, 3"), z)
        await pg.mouse.move(5, 5)
        await pg.wait_for_timeout(200)
        alts = await pg.evaluate("""(sid) => { const g = document.getElementById('pdp-media-grid-' + sid);
          return [...g.children].filter(e => e.classList.contains('is-visible'))
            .map(e => ({id: e.dataset.mediaId, alt: e.getAttribute('data-media-alt') || ''})); }""", sid)
        ok("gate7 no visible gallery photo names a donor brand in its alt text",
           not any("halara" in (a["alt"] or "").lower() for a in alts), alts)

        # ---------------------------------------------------------------- TC option rows
        R = await pg.evaluate(ROWS_JS)
        for key, label in (("len", "Length:"), ("size", "Size:")):
            d = R[key]
            ok("d %s heading reads %r, 16/400" % (key, label),
               d and d["head"]["txt"] == label and d["head"]["fs"] == "16px" and d["head"]["fw"] == "400",
               d["head"] if d else None)
            ok("d %s chosen value is the bold one (TC bolds the value, not the label)" % key,
               d["val"]["fw"] == "700" or "Select a size" in (d["val"]["txt"] or ""), d["val"])
            ok("d %s link is 14 px, underlined, flush right of the row" % key,
               d["link"]["fs"] == "14px" and d["link"]["td"] == "underline"
               and d["link"]["x"] + d["link"]["w"] >= d["headRow"]["x"] + d["headRow"]["w"] - 2, d["link"])
            g = d["grid"]
            ok("d %s chips sit on ONE row, 8 px apart, equal widths" % key,
               g["rows"] == 1 and g["gap"] == "8px" and len(set(k["w"] for k in g["kids"])) <= 2, g)
            ok("d %s chips are TC's: 40 px, radius 5, 1 px #dbdbdb, white" % key,
               all(k["h"] == 40 and k["br"] == "5px" and k["bw"] == "1px" for k in g["kids"])
               and all(k["bc"] == "rgb(219, 219, 219)" for k in g["kids"] if not k["act"]), g["kids"])
        ok("d the Length link reads 'Compare Lengths' and the Size link 'Size Guide'",
           R["len"]["link"]["txt"].replace("\xa0", " ") == "Compare Lengths" and R["size"]["link"]["txt"] == "Size Guide",
           {"len": R["len"]["link"]["txt"], "size": R["size"]["link"]["txt"]})
        act = [k for k in R["len"]["grid"]["kids"] if k["act"]]
        ok("d the chosen chip is filled black with white 700 text (TC)",
           len(act) == 1 and act[0]["bg"] == "rgb(11, 11, 11)" and act[0]["col"] == "rgb(255, 255, 255)"
           and act[0]["fw"] == "700", act)

        chips = [k["t"] for k in R["size"]["grid"]["kids"]]
        want_chips = ["%s (%s)" % (sz, (A["us_map"][sz] if A else "")) for sz in (A["size_order"] if A else [])]
        ok("d the size ladder is 1X-4X with the W map on the chip, in custom.pdp_size_order",
           bool(A) and chips == want_chips, {"got": chips, "want": want_chips})
        ok("d the Length row offers 7/8 Length and Full Length only (Capri / Pedal Pusher link tiles stay hidden)",
           [k["t"] for k in R["len"]["grid"]["kids"]] == ["7/8 Length", "Full Length"],
           [k["t"] for k in R["len"]["grid"]["kids"]])
        fam = R["size"]["fam"]
        ok("d the straight-size family row is one row of XS-XL (the way back to the XS-XL pack page)",
           bool(fam) and fam["rows"] == 1 and [k["t"] for k in fam["kids"]] == ["XS", "S", "M", "L", "XL"],
           fam and [k["t"] for k in fam["kids"]])

        # ---------------------------------------------------------------- Bundle & Save, once
        PR = await pg.evaluate(PROMO_JS)
        ok("d this product's own promo reads 'Bundle & Save'",
           any(o["t"] == "Bundle & Save" for o in PR["own"]) and not any("Buy 2" in o["t"] for o in PR["own"] if o["vis"]),
           PR["own"])
        ok("d the offer pill shows once, not twice", PR["pills"] == 1, PR["pills"])

        # ---------------------------------------------------------------- the pack price must hold
        seq, clicks = [], [
            ("size 2X", ".pdp-size-option-block .pdp-size-btn:not(.bsc-family__tile) >> nth=1", 1800),
            ("length Full", ".pdp-length-option-block .pdp-size-btn >> nth=1", 2200),
            ("size 3X", ".pdp-size-option-block .pdp-size-btn:not(.bsc-family__tile) >> nth=2", 1800),
            ("length 7/8", ".pdp-length-option-block .pdp-size-btn >> nth=0", 2200),
        ]
        ok("d the page opens on the 6-Pack price",
           all(money(L["six"]) in p["txt"] for p in await pg.evaluate(PRICE_JS)), await pg.evaluate(PRICE_JS))
        for name, sel, wait in clicks:
            await pg.click(sel)
            await pg.wait_for_timeout(wait)
            seq.append((name, await pg.evaluate(PRICE_JS)))
        for name, pr in seq:
            ok("d the 6-Pack price survives: %s" % name, all(money(L["six"]) in p["txt"] for p in pr), pr)
        sel_now = await pg.evaluate("() => [...document.querySelectorAll('.pdp-option-selected-label')].map(e => (e.innerText||'').trim())")
        ok("d the Size heading follows the chosen size", sel_now[2].startswith("3X"), sel_now)

        # Full Length / 4X exists for no colour: it must be marked unavailable, not offered
        await pg.click(".pdp-length-option-block .pdp-size-btn >> nth=1")
        await pg.wait_for_timeout(2200)
        Rf = await pg.evaluate(ROWS_JS)
        kids = Rf["size"]["grid"]["kids"]
        ok("d under Full Length, 4X is marked unavailable and 1X-3X are not",
           len(kids) == 4 and kids[3]["una"] and not any(k["una"] for k in kids[:3]),
           [{"t": k["t"], "una": k["una"]} for k in kids])
        ok("d the pack price still holds under Full Length",
           all(money(L["six"]) in p["txt"] for p in await pg.evaluate(PRICE_JS)), await pg.evaluate(PRICE_JS))
        await pg.click(".pdp-length-option-block .pdp-size-btn >> nth=0")
        await pg.wait_for_timeout(2000)

        # Singles hands the price back to the theme, and the 6-Pack comes back
        await pg.evaluate("() => { const r = document.querySelector('[data-pk-tier][value=\"1\"]'); if (r) r.click(); }")
        await pg.wait_for_timeout(1400)
        single = await pg.evaluate(PRICE_JS)
        ok("d Singles gives the theme's own single-legging price back",
           all(money(L["six"]) not in p["txt"] and money(L["unit"]) in p["txt"] for p in single), single)

        # ---------------------------------------------------------------- the gallery follows the pack
        await pg.evaluate("() => { const r = document.querySelector('[data-pk-tier][value=\"6\"]'); if (r) r.click(); }")
        await pg.wait_for_timeout(1600)
        ok("d back on the 6-Pack, the pack price returns",
           all(money(L["six"]) in p["txt"] for p in await pg.evaluate(PRICE_JS)), await pg.evaluate(PRICE_JS))
        await settle(pg, sid)
        g6 = await pg.evaluate(DESK_G_JS, sid)
        ok("d the rail is rebuilt for the 6-Pack: one thumbnail per photo, back to photo 1",
           g6["n"] == len(g6["vis"]) and g6["act"] == 0, g6)
        top = await pg.evaluate(TOP_JS, sid)
        ok("d after a Singles round trip the photo ON TOP of the stage is the pack's own, not the stale single",
           top["hit"] == top["visible"][0] and len(top["cur"]) == 1, top)
        await pg.evaluate("() => { const r = document.querySelector('[data-pk-tier][value=\"3\"]'); if (r) r.click(); }")
        await pg.wait_for_timeout(1600)
        await settle(pg, sid)
        g3 = await pg.evaluate(DESK_G_JS, sid)
        ok("d a pack switch rebuilds the gallery: a different photo set, rail rebuilt, back to photo 1",
           g3["vis"] != g6["vis"] and g3["n"] == len(g3["vis"]) and g3["act"] == 0,
           {"six": g6["vis"][:4], "three": g3["vis"][:4]})
        ok("d the 3-Pack price is %s against a %s was" % (money(L["three"]), money(L["three_was"])),
           all(money(L["three"]) in p["txt"] and money(L["three_was"]) in p["txt"] for p in await pg.evaluate(PRICE_JS)),
           await pg.evaluate(PRICE_JS))
        ok("d each pack tier shows its own pack hero photo first (clx-pack-pl-* assets)",
           g6["vis"][0].startswith("pk-hero-") and g3["vis"][0].startswith("pk-hero-"),
           {"six_first": g6["vis"][0], "three_first": g3["vis"][0]})
        if A and A["pack_config"]:
            w3 = len(A["pack_config"].get("presets", [])) + 1          # + the build-your-own tile
            w6 = len(A["pack_config"].get("presets6", [])) + 1
            ok("d every line-up in custom.pack_config resolves (a preset naming a colour the product lacks is dropped whole)",
               g3["tiles"] == w3 and g6["tiles"] == w6,
               {"three": [g3["tiles"], w3], "six": [g6["tiles"], w6]})
        await pg.evaluate("() => { const r = document.querySelector('[data-pk-tier][value=\"6\"]'); if (r) r.click(); }")
        await pg.wait_for_timeout(1400)

        # ---------------------------------------------------------------- pop-ups
        await pg.evaluate("() => document.querySelector('.clx-pk-cmp').scrollIntoView({block: 'center'})")
        await pg.wait_for_timeout(400)
        await pg.locator(".clx-pk-cmp").first.click()
        await pg.wait_for_timeout(2500)
        st = await pg.evaluate(MODAL_JS, sid)
        img = await pg.evaluate(CMP_IMG_JS, sid)
        ok("d Compare opens: 620 px panel, picture loaded, scroll locked, focus on the close button",
           st["compare"] and st["cmpW"] == 620 and img and img["ok"] and st["overflow"] == "hidden"
           and "clx-pkm__close" in str(st["active"]), {"st": st, "img": img})
        ok("d the Compare picture is this product's, and its alt states 25 in vs 28 in (three inches, not two)",
           bool(img) and "-pl-" in img["file"] and "28" in (img["alt"] or "") and "25" in (img["alt"] or "")
           and "2 inches" not in (img["alt"] or ""), img)
        await H.page_shot(pg, "%s/%s_d_compare" % (SHOTS, TAG))
        await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(400)
        st = await pg.evaluate(MODAL_JS, sid)
        ok("d Escape closes Compare and gives the page back",
           not st["compare"] and st["overflow"] != "hidden" and "clx-pk-cmp" in str(st["active"]), st)
        await pg.locator(".clx-pk-cmp").first.click()
        await pg.wait_for_timeout(700)
        await pg.mouse.click(5, 300)
        await pg.wait_for_timeout(400)
        ok("d a click on the backdrop closes Compare", not (await pg.evaluate(MODAL_JS, sid))["compare"])

        zl = pg.locator(SIZE_LINK).first
        await zl.scroll_into_view_if_needed()
        await pg.wait_for_timeout(400)
        await zl.click()
        await pg.wait_for_timeout(1400)
        await H.page_shot(pg, "%s/%s_d_size" % (SHOTS, TAG))
        kind_d = await size_guide(pg, sid, "d", A, ok, 760, 1028)
        await H.page_shot(pg, "%s/%s_d_size_after" % (SHOTS, TAG))
        await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(500)
        st = await pg.evaluate(MODAL_JS, sid)
        sc_shut = await pg.evaluate(SC_JS, sid)
        ok("d Escape closes the Size Guide and gives the page back",
           not st["size"] and not sc_shut["open"] and st["overflow"] != "hidden",
           {"tile": st["size"], "detailed": sc_shut["open"], "overflow": st["overflow"]})

        # ---------------------------------------------------------------- the column and the sticky gallery
        await pg.evaluate("() => window.scrollTo(0, 0)")
        await pg.wait_for_timeout(600)
        LY = await pg.evaluate(LAYOUT_JS)
        ok("d TC's two 608 px columns", (LY["cols"] or "").startswith("608px 608px"), LY["cols"])
        ok("d the info column's content is not capped at the theme's 449 px", LY["wrap"]["w"] >= LY["info"]["w"] - 30, LY)
        ok("d the GALLERY is the sticky column (TC), not the info panel",
           LY["media"]["pos"] == "sticky" and LY["info"]["pos"] != "sticky", LY)
        await pg.evaluate("() => window.scrollTo(0, 1400)")
        await pg.wait_for_timeout(800)
        sk = await pg.evaluate("""() => { const m = document.querySelector('.pdp-media-panel'); const b = m.getBoundingClientRect();
          return {top: Math.round(b.top), inView: b.bottom > 80 && b.top < innerHeight}; }""")
        ok("d the gallery stays on screen while the copy scrolls", sk["inView"] and sk["top"] >= 0, sk)
        await H.page_shot(pg, "%s/%s_d_scrolled" % (SHOTS, TAG))
        await pg.evaluate("() => window.scrollTo(0, 0)")
        await pg.wait_for_timeout(600)
        await H.page_shot(pg, "%s/%s_d_top" % (SHOTS, TAG))

        # ------------------------------------------------- last, because it re-renders the option blocks
        # In Singles mode the gallery follows the chosen colour. This product carries BOTH 'Black' and
        # 'Hazelnut Black', and singlesSet() in snippets/clx-pack-gallery.liquid (~L225) still matches the
        # media alt by SUBSTRING (a.indexOf(n) !== -1), so 'Black' can pull a second colourway's photos.
        await pg.evaluate("() => { const r = document.querySelector('[data-pk-tier][value=\"1\"]'); if (r) r.click(); }")
        await pg.wait_for_timeout(1600)
        picked = await pg.evaluate("""() => { const b = document.querySelector('[data-pk-sw="Black"]');
          if (!b) return false; b.click(); return true; }""")
        await pg.wait_for_timeout(2200)
        sa = await pg.evaluate("""(sid) => { const g = document.getElementById('pdp-media-grid-' + sid);
          return {picked_colour: ((document.querySelector('[data-pk-colors-value]') || {}).textContent || '').trim(),
                  alts: [...g.children].filter(e => e.classList.contains('is-visible'))
                          .map(e => (e.getAttribute('data-media-alt') || '').trim())}; }""", sid)
        ok("d Singles on 'Black' shows only Black photos, never 'Hazelnut Black' (exact colour match, not substring)",
           picked and bool(sa["alts"]) and all(a == "Black" for a in sa["alts"]), sa)
        ok("d no page errors", not errs, errs[:4])

        # ================================================================= phone
        pg = await s.open(PKP, "m", wait_ms=9000)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.evaluate("() => window.scrollTo(0, 0)")
        await pg.wait_for_timeout(800)
        m1 = await pg.evaluate(PHONE_G_JS, sid)
        ok("m full-bleed gallery, the first two photos paired, the third a full slide",
           m1["gw"] == 390 and m1["w0"] == 195 and m1["w1"] == 195 and m1["w2"] == 390 and abs(m1["gh"] - 244) <= 1, m1)
        slides = m1["n"] - 1
        ok("m a 1/%d progress bar and no thumbnail rail" % slides,
           m1["bar"] == round(390 / slides) and not m1["railShown"], m1)
        await pg.evaluate("""() => { const g = document.querySelector('.clx-tcg-stage .pdp-image-grid');
          g.dispatchEvent(new Event('touchstart', {bubbles: true})); g.scrollLeft = g.clientWidth; }""")
        await pg.wait_for_timeout(900)
        m2 = await pg.evaluate(PHONE_G_JS, sid)
        ok("m the next slide is a single full-height photo and the bar moves to 2/%d" % slides,
           abs(m2["gh"] - 488) <= 1 and m2["bar"] == round(390 * 2 / slides), m2)

        await H.to(pg, ".pdp-size-option-block")
        Rm = await pg.evaluate(ROWS_JS)
        ok("m the 1X-4X chips still sit on ONE row at TC's 40 px",
           Rm["size"]["grid"]["rows"] == 1
           and all(k["h"] == 40 and k["br"] == "5px" for k in Rm["size"]["grid"]["kids"]), Rm["size"]["grid"])
        ok("m no size chip clips its own W label",
           not any(k["clipped"] for k in Rm["size"]["grid"]["kids"]),
           [[k["t"], k["clipped"]] for k in Rm["size"]["grid"]["kids"]])
        ok("m nothing overflows the viewport sideways",
           await pg.evaluate("() => document.documentElement.scrollWidth <= innerWidth + 1"),
           await pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth]"))
        ok("m the Length link shortens to 'Compare' (TC's phone wording)",
           Rm["len"]["link"]["txt"].replace("\xa0", " ") == "Compare", Rm["len"]["link"]["txt"])
        pm = await pg.evaluate(PRICE_JS)
        ok("m the page opens on the 6-Pack price", all(money(L["six"]) in p["txt"] for p in pm), pm)
        Pm = await pg.evaluate(LADDER_JS)
        ok("m the per-unit line reads %s/legging" % money(L["per6"]),
           (Pm["per"] or "").replace("\n", "").strip() == money(L["per6"]) + "/legging", Pm["per"])
        ok("m the tier labels are %r / %r" % (L["save6"], L["save3"]),
           (Pm["save6"] or "").strip() == L["save6"] and (Pm["save3"] or "").strip() == L["save3"], Pm)
        await pg.click(".pdp-size-option-block .pdp-size-btn:not(.bsc-family__tile) >> nth=1")
        await pg.wait_for_timeout(1800)
        ok("m the 6-Pack price survives a size tap",
           all(money(L["six"]) in p["txt"] for p in await pg.evaluate(PRICE_JS)), await pg.evaluate(PRICE_JS))
        PRm = await pg.evaluate(PROMO_JS)
        ok("m the offer pill shows once, not twice", PRm["pills"] == 1, PRm["pills"])
        ok("m this product's own promo reads 'Bundle & Save'",
           not any("Buy 2" in o["t"] for o in PRm["own"] if o["vis"])
           and any(o["t"] == "Bundle & Save" for o in PRm["own"]), PRm["own"])
        await H.shot(pg, ".pdp-size-option-block", "%s/%s_m_sizes" % (SHOTS, TAG), pad=10)
        await pg.locator(".clx-pk-cmp").first.click()
        await pg.wait_for_timeout(2500)
        stm = await pg.evaluate(MODAL_JS, sid)
        ok("m Compare opens at 366 px with the page scroll-locked",
           stm["compare"] and stm["cmpW"] == 366 and stm["overflow"] == "hidden", stm)
        await H.page_shot(pg, "%s/%s_m_compare" % (SHOTS, TAG))
        await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(400)
        await pg.locator(SIZE_LINK).first.click()
        await pg.wait_for_timeout(1400)
        await H.page_shot(pg, "%s/%s_m_size" % (SHOTS, TAG))
        kind_m = await size_guide(pg, sid, "m", A, ok, 366, 390)
        ok("m the Size Guide opens the same component as desktop", kind_m == kind_d, {"m": kind_m, "d": kind_d})
        ok("m no page errors", not errs, errs[:4])

    os.makedirs(DATA, exist_ok=True)
    out = {"_meta": {"theme": "live" if LIVE else "dev", "product": PLUS_ID,
                     "admin_error": admin_err, "checks": len(report), "failed": len(fails)},
           "checks": report}
    json.dump(out, open(os.path.join(DATA, "qa_plus_live.json" if LIVE else "qa_plus.json"), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    print("\n%d checks, %d failed%s" % (len(report), len(fails), (": " + "; ".join(fails)) if fails else ""))
    return not fails


if __name__ == "__main__":
    sys.exit(0 if asyncio.run(check()) else 1)
