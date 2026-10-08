"""Celeste behaviour run (us|sc, m|d): the same rows as the TC runs, on ONE page load (tiers switch in-page).
Order matters - the no-size rows come first because a theme size cannot be un-picked.
NO add to cart here: every /cart/add request is aborted in this context (cart lines are checked in t_cart.py).
usage: python t_cl.py us m"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bt
from bt import H

SITE = sys.argv[1] if len(sys.argv) > 1 else "us"
VP = sys.argv[2] if len(sys.argv) > 2 else "m"

GROUPS_JS = r"""() => { const R = document.querySelector('.clx-pk'); const SID = R.getAttribute('data-section-id'); const g = {};
  document.querySelectorAll('.pdp-option-selector[data-section-id="' + SID + '"]').forEach(b => { const p = b.getAttribute('data-option-position'); (g[p] = g[p] || []).push(b.getAttribute('data-option-value') + (b.classList.contains('active') ? '*' : '') + (b.disabled || b.classList.contains('pdp-size-unavailable') ? '(x)' : '')); });
  return g; }"""

SIZE_UI_JS = r"""() => { const R = document.querySelector('.clx-pk'); const SID = R.getAttribute('data-section-id');
  const e = document.getElementById('pdp-size-error-' + SID); const t = document.querySelector('.hl-size-toast');
  const blk = e && e.closest('.pdp-size-option-block');
  return {sizeError: e ? (e.hidden ? 'hidden' : e.textContent) : null, toast: t ? (t.hidden ? 'hidden' : t.textContent) : null,
          shaking: blk ? blk.classList.contains('is-size-missing') : null, sizeBlockTop: blk ? Math.round(blk.getBoundingClientRect().top) : null,
          active: document.activeElement ? document.activeElement.className.toString().slice(0, 60) + ' ' + (document.activeElement.textContent || '').trim().slice(0, 10) : null}; }"""


async def main():
    L = bt.Log(SITE, VP, bt.CL_SNAP, bt.CL_TAG)
    async with H.session() as s:
        pg = await bt.open_page(s, SITE, VP)
        adds = []

        async def _no_add(route):
            adds.append(route.request.url)
            await route.abort()
        await pg.context.route("**/cart/add**", _no_add)
        dialogs = []
        pg.on("dialog", lambda d: (dialogs.append(d.message), asyncio.ensure_future(d.dismiss())))
        L.attach(pg)
        try:
            await run(pg, L)
        finally:
            L.steps.append({"step": "zz blocked add requests", "adds": adds, "dialogs": dialogs})
            L.dump("%s_%s" % (SITE, VP))
            print("steps", len(L.steps), "console", len(L.console), "pageerrors", len(L.errors), "blocked adds", len(adds))


async def run(pg, L):
    C = lambda n, **k: bt.click(pg, L, n, **k)
    snap = lambda label, extra=None: L.snap(pg, label, extra)
    groups = await pg.evaluate(GROUPS_JS)
    size_pos = next((p for p, v in groups.items() if any(x.split('*')[0].split('(')[0] in ("M", "S", "L") for x in v)), None)
    len_pos = next((p for p, v in groups.items() if p != size_pos and any(("Full" in x or "7/8" in x or "Length" in x or "Inseam" in x or "Regular" in x) for x in v)), None)
    sz = lambda v: "main-opt-%s-%s" % (size_pos, v)
    await snap("00 load", {"lock": getattr(pg, "_audit_lock", None), "groups": groups, "sizePos": size_pos, "lenPos": len_pos,
                           "presets": await pg.evaluate("() => document.querySelectorAll('.clx-pk__tile-btn[data-pk-preset]').length")})

    # ---- Singles, no size --------------------------------------------------------------------
    y = await pg.evaluate("() => Math.round(scrollY)")
    r = await C("atc", wait=150)
    ui1 = await pg.evaluate(SIZE_UI_JS)
    await pg.wait_for_timeout(900)
    await snap("01 click 'Select A Size' (no size)", {"click": r, "yAtClick": L.last_y, "at150ms": ui1, "at1s": await pg.evaluate(SIZE_UI_JS)})
    await bt.page_shot(pg, "behaviour/%s_nosize_click_%s" % (SITE, VP))
    r = await C("sw-more", wait=400)
    await snap("02 swatch 'More'", {"click": r})
    r = await C("sw-more", wait=400)
    await snap("03 swatch 'Less'", {"click": r})
    await L.tag(pg)
    try:
        await pg.locator('[data-audit="qtysel"]').select_option("2")
        await pg.wait_for_timeout(500)
        r = "ok"
    except Exception as e:
        r = str(e).splitlines()[0][:120]
    await snap("04 quantity 2", {"r": r})
    await pg.locator('[data-audit="qtysel"]').select_option("1")
    await pg.wait_for_timeout(300)

    # ---- 3-Pack, no size ---------------------------------------------------------------------
    r = await C("tier-3", wait=500)
    await snap("05 tier 3-Pack (no size)", {"click": r})
    r = await C("colors-toggle", wait=300)
    await snap("06 colours '+N More'", {"click": r})
    r = await C("colors-toggle", wait=300)
    await snap("07 colours 'Hide'", {"click": r})
    r = await C("colors-toggle", wait=300)
    await snap("07b colours '+N More' again (left open)", {"click": r})
    r = await C("plus", wait=400)
    await snap("08 click '+'", {"click": r})
    r = await C("plus", wait=400)
    await snap("08b click '+' again", {"click": r})
    r = await C("edit-0", wait=900)
    await snap("09 Customize tile 1 with NO size", {"click": r, "yAtClick": L.last_y,
                                                    "ctaAnim": await bt.anim(pg, "[data-pk-cta]"), "slotAnim": await bt.anim(pg, ".clx-pk__slot")})
    await L.tag(pg); await bt.shot(pg, '[data-audit="bundle"]', "behaviour/%s_customize_nosize_%s" % (SITE, VP))
    await L.tag(pg)
    await pg.evaluate("() => { document.querySelector('[data-audit=\"atc\"]').setAttribute('data-audit-x', '1'); }")
    r = await C("atc", wait=600, force=True)
    await snap("10 click disabled 'Choose Legging Sizes' (no main size)", {"click": r, "sizeUi": await pg.evaluate(SIZE_UI_JS)})
    r = await C("slot-0", wait=700)
    await snap("11 click sizeless filled slot 1", {"click": r, "yAtClick": L.last_y,
                                                   "overlayAnim": await bt.anim(pg, ".clx-pk-sheet"), "sheetAnim": await bt.anim(pg, ".clx-pk-sheet__panel")})
    await bt.page_shot(pg, "behaviour/%s_popup_edit_%s" % (SITE, VP))
    tabs_b = await bt.tab_walk(pg, 2, shift=True)
    await snap("12a Shift+Tab x2 from the popup's close button", {"tabs": tabs_b})
    await pg.evaluate("() => { const x = document.querySelector('.clx-pk-sheet [data-pk-close]'); x && x.focus(); }")
    tabs = await bt.tab_walk(pg, 12)
    await snap("12 Tab x12 inside the open popup", {"tabs": tabs})
    await pg.evaluate("() => { const x = document.querySelector('.clx-pk-sheet [data-pk-close]'); x && x.focus(); }")
    r = await C("modal-size-L", wait=300)
    await snap("13 popup size L", {"click": r})
    r = await C("confirm", wait=700)
    await snap("14 confirm -> slot 1 = L, others sizeless", {"click": r})
    await L.tag(pg); await bt.shot(pg, '[data-audit="bundle"]', "behaviour/%s_partial_sizes_%s" % (SITE, VP))
    # header CTA
    r = await C("cta", wait=40)
    await snap("15 click 'tap to customize'", {"click": r, "gridAnim": await bt.anim(pg, "[data-pk-slots]")})
    await pg.wait_for_timeout(500)
    # close paths
    for how in ("escape", "backdrop", "x"):
        r = await C("slot-0", wait=700)
        await snap("16 open slot 1 to close via %s" % how, {"click": r, "yAtClick": L.last_y})
        if how == "escape":
            await pg.keyboard.press("Escape")
        elif how == "backdrop":
            await pg.mouse.click(8, 60)
        else:
            await C("close", wait=10, center=False)
        await pg.wait_for_timeout(700)
        await snap("17 closed via %s" % how)

    # ---- main size ---------------------------------------------------------------------------
    r = await C(sz("M"), wait=700)
    await snap("18 main size M", {"click": r, "groups": await pg.evaluate(GROUPS_JS)})
    r = await C("slot-1", wait=700)
    r2 = await C("modal-size-L", wait=300)
    r3 = await C("confirm", wait=700)
    await snap("19 slot 2 -> L via popup (slots M,L,M?)", {"click": [r, r2, r3]})
    await L.tag(pg); await bt.shot(pg, '[data-audit="bundle"]', "behaviour/%s_mixed_%s" % (SITE, VP))
    r = await C("edit-1", wait=900)
    await snap("20 Customize tile 2 while bundle open (were M,L,M)", {"click": r})
    r = await C(sz("S"), wait=700)
    await snap("21 main size S (after a manual L)", {"click": r})

    # ---- tiers with a bundle open --------------------------------------------------------------
    r = await C("tier-6", wait=600)
    await snap("22 tier 6 while bundle open (3 filled)", {"click": r})
    await L.tag(pg); await bt.shot(pg, '[data-audit="bundle"]', "behaviour/%s_6_from3_%s" % (SITE, VP))
    r = await C("tier-3", wait=600)
    await snap("23 back to 3-Pack (bundle open)", {"click": r})
    r = await C("tile-2", wait=600)
    await snap("24 click tile 3 while bundle open", {"click": r})
    r = await C("byo", wait=800)
    await snap("25 Custom Pack tile", {"click": r, "yAtClick": L.last_y})
    await L.tag(pg); await bt.shot(pg, '[data-audit="bundle"]', "behaviour/%s_custompack_%s" % (SITE, VP))
    r = await C("atc", wait=600, force=True)
    await snap("26 click disabled 'Choose Legging Sizes' (main size set)", {"click": r, "sizeUi": await pg.evaluate(SIZE_UI_JS)})
    r = await C("slot-2", wait=700)
    await snap("27 click empty slot 3 (add) - preselected size/colour?", {"click": r})
    r = await C("modal-sw-3", wait=400)
    await snap("28 popup colour #4", {"click": r})
    r = await C("confirm", wait=700)
    await snap("29 confirm (Add to Bundle) - which slot, auto-advance?", {"click": r})
    r = await C("slot-1", wait=700)
    await L.tag(pg)
    try:
        await pg.locator('[data-audit="confirm"]').dblclick(timeout=4000)
        r2 = "ok"
    except Exception as e:
        r2 = str(e).splitlines()[0][:120]
    await pg.wait_for_timeout(900)
    await snap("30 double-click confirm", {"click": r, "dbl": r2})
    # popup More + arrows
    r = await C("slot-2", wait=700)
    r2 = await C("modal-sw-more", wait=400)
    await snap("31 popup swatches 'More'", {"click": [r, r2]})
    await pg.evaluate("() => { const b = document.querySelector('.clx-pk-sheet [data-pk-sw][aria-checked=\"true\"]'); b && b.focus(); }")
    await pg.keyboard.press("ArrowRight")
    await pg.wait_for_timeout(300)
    await snap("32 ArrowRight on the popup swatch")
    await pg.keyboard.press("Escape")
    await pg.wait_for_timeout(500)
    # keyboard: slot Enter / Escape
    await L.tag(pg)
    await pg.evaluate("() => { const b = document.querySelector('[data-audit=\"slot-1\"]'); b && b.focus(); }")
    await pg.keyboard.press("Enter")
    await pg.wait_for_timeout(700)
    await snap("33 Enter on focused slot 2")
    await pg.keyboard.press("Escape")
    await pg.wait_for_timeout(600)
    await snap("34 Escape")
    # keyboard: Customize via Enter
    await L.tag(pg)
    await pg.evaluate("() => { const b = document.querySelector('[data-audit=\"edit-1\"]'); b && b.focus(); }")
    await pg.keyboard.press("Enter")
    await pg.wait_for_timeout(800)
    await snap("35 Enter on focused Customize (tile 2)")
    # rapid tiers
    await L.tag(pg)
    await pg.evaluate(bt.CENTER_JS, "tier-6")
    await pg.wait_for_timeout(300)
    try:
        await pg.locator('[data-audit="tier-6"]').click(timeout=4000)
        await pg.locator('[data-audit="tier-3"]').click(timeout=4000, force=True)
        r = "ok"
    except Exception as e:
        r = str(e).splitlines()[0][:120]
    await pg.wait_for_timeout(600)
    await snap("36 rapid tier 6 then 3", {"click": r})
    # keyboard on tiers / tiles / byo
    await pg.evaluate("() => document.querySelector('[data-pk-tier]:checked').focus()")
    await pg.keyboard.press("ArrowLeft")
    await pg.wait_for_timeout(600)
    await snap("37 ArrowLeft on focused 3-Pack radio")
    await pg.evaluate("() => { const i = document.querySelector('[data-pk-tier]:checked'); i && i.focus(); }")
    tabs = await bt.tab_walk(pg, 14)
    await snap("38 Tab x14 from the tier radio", {"tabs": tabs})
    await pg.evaluate("() => { const b = document.querySelector('.clx-pk__tile-btn[data-pk-preset][aria-checked=\"true\"]') || document.querySelector('.clx-pk__tile-btn[data-pk-preset]'); b && b.focus(); }")
    await pg.keyboard.press("ArrowRight")
    await pg.wait_for_timeout(500)
    await snap("39 ArrowRight on a focused tile")
    await pg.keyboard.press("Enter")
    await pg.wait_for_timeout(500)
    await snap("39b Enter on that focused tile")
    await L.tag(pg)
    await pg.evaluate("() => { const b = document.querySelector('[data-audit=\"byo\"]'); b && b.focus(); }")
    await pg.keyboard.press("Space")
    await pg.wait_for_timeout(700)
    await snap("40 Space on focused Custom Pack")

    # ---- Singles with a size --------------------------------------------------------------------
    r = await C("tier-Single", wait=600)
    await snap("41 tier Singles (size S chosen)", {"click": r})
    r = await C("sw-3", wait=800)
    await snap("42 colour swatch #4", {"click": r})
    await L.tag(pg)
    await pg.locator('[data-audit="qtysel"]').select_option("2")
    await pg.wait_for_timeout(400)
    r = await C("tier-3", wait=600)
    await snap("43 tier 3-Pack (from colour #4, qty 2)", {"click": r})
    r = await C("tier-Single", wait=600)
    await snap("44 back to Singles", {"click": r})
    # ---- Apply Code (own store, throwaway context) ---------------------------------------------
    r = await C("code", wait=60)
    await snap("45 Apply Code (immediately)", {"click": r})
    await pg.wait_for_timeout(2500)
    await snap("46 Apply Code (+2.5s)")
    await snap("47 history", {"hist": await pg.evaluate("() => history.length"), "state": await pg.evaluate("() => JSON.stringify(history.state)")})

    # ---- sold-out rows: a preset whose colour is unavailable at some size -------------------------
    oos = await pg.evaluate(OOS_JS)
    await snap("48 OOS probe", {"oos": oos})
    if oos and oos.get("pick"):
        pk = oos["pick"]
        r1 = await C("tier-3", wait=500)
        r2 = await C("tile-%d" % pk["tile"], wait=500)
        r3 = await C(sz(pk["size"]), wait=700)
        await snap("49 preset tile %d at size %s (colour %s sold out)" % (pk["tile"], pk["size"], pk["colour"]), {"click": [r1, r2, r3]})
        await L.tag(pg); await bt.shot(pg, '[data-audit="colors"]', "behaviour/%s_oos_preset_%s" % (SITE, VP))
        r = await C("edit-%d" % pk["tile"], wait=800)
        await snap("50 Customize that tile (one slot sold out)", {"click": r})
        await L.tag(pg); await bt.shot(pg, '[data-audit="bundle"]', "behaviour/%s_oos_bundle_%s" % (SITE, VP))


OOS_JS = r"""() => {
  const R = document.querySelector('.clx-pk'); const SID = R.getAttribute('data-section-id');
  const j = id => { const el = document.getElementById(id + '-' + SID); try { return el ? JSON.parse(el.textContent) : null; } catch (e) { return null; } };
  const V = (j('ProductJson') || []).slice(); const O = j('ProductOptionsJson') || []; const m = j('ProductMatrixJson');
  if (m && m.v && m.o) { const have = {}; V.forEach(v => have[v.id] = 1); const n = m.n || [];
    m.v.forEach(row => { if (have[row[0]]) return; const opts = n.map((_, k) => { const d = m.o[k] || [], ix = row[1 + k]; return ix >= 0 && ix < d.length ? d[ix] : null; }); const p = 1 + n.length;
      V.push({id: row[0], available: row[p + 2] === 1, options: opts}); }); }
  const ax = re => O.findIndex(o => re.test(String(o)));
  const CA = ax(/colou?r/i), LA = ax(/length/i), ZA = ax(/size/i);
  const cfg = JSON.parse(R.querySelector('[data-pk-config]').textContent);
  const C = cfg.colours.map(c => c.name);
  const act = pos => { const b = document.querySelector('.pdp-option-selector[data-section-id="' + SID + '"][data-option-position="' + pos + '"].active'); return b ? b.getAttribute('data-option-value') : null; };
  const len = LA >= 0 ? act(LA + 1) : null;
  const opt = v => v.options || String(v.title || '').split(' / ');
  const ok = (c, z) => V.some(v => { const o = opt(v); return o[CA] === c && (LA < 0 || o[LA] === len) && o[ZA] === z && v.available; });
  const sizes = [...new Set(V.map(v => opt(v)[ZA]))];
  // presets exactly as the widget derives them: [c0,c1,c2], [c0], [c3,c4,c5], [c6..c8], ...
  const P = [[C[0], C[1], C[2]], [C[0]]]; for (let i = 3; i + 2 < C.length && P.length < 6; i += 3) P.push([C[i], C[i + 1], C[i + 2]]);
  const hits = [];
  P.forEach((cols, t) => sizes.forEach(z => cols.forEach(c => { if (!ok(c, z)) hits.push({tile: t, size: z, colour: c}); })));
  return {variants: V.length, len, sizes, presets: P, hits: hits.slice(0, 12), pick: hits.find(h => h.tile !== 1) || hits[0] || null};
}"""


asyncio.run(main())
