"""Row 6 on Sculpt Scrunch, SIMULATED: Scrunch has no unbuyable variant at all (200 variants, 0 unavailable), so an init
script edits the in-page variant JSON (ProductJson-<sid>) BEFORE the widget boots, marking Mood Indigo and Hot Fudge
7/8 Length / M unavailable. Only this headless page sees it; nothing is written anywhere. /cart/add aborted.
usage: python t_oos_sim.py sc m"""
import celeste_qa_ua  # noqa: F401  -- tags store requests as CelesteQAbot so Shopify files test runs as bots
import asyncio, json, os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2b
import r2snap as S
from r2b import H

SITE = sys.argv[1] if len(sys.argv) > 1 else "sc"
VP = sys.argv[2] if len(sys.argv) > 2 else "m"
W = ".clx-pk "
OV = ".clx-pk-sheet "
TIER = {6: W + ".clx-pk__tiers > label:nth-child(1)", 3: W + ".clx-pk__tiers > label:nth-child(2)", 1: W + ".clx-pk__tiers > label:nth-child(3)"}
OFF = ["Mood Indigo", "Hot Fudge"]

SIM_JS = r"""
(() => {
  const OFF = %s;
  // registered before any page script, so it runs before the widget's own DOMContentLoaded boot
  document.addEventListener('DOMContentLoaded', () => {
    const el = [...document.querySelectorAll('script[id^="ProductJson-"]')][0];
    if (!el) { window.__sim = 'no ProductJson'; return; }
    let V; try { V = JSON.parse(el.textContent); } catch (e) { window.__sim = 'parse ' + e; return; }
    let n = 0;
    V.forEach(v => { const o = v.options || String(v.title || '').split(' / ');
      if (OFF.includes(o[0]) && o[1] === '7/8 Length' && o[2] === 'M') { v.available = false; n++; } });
    el.textContent = JSON.stringify(V);
    window.__sim = 'marked ' + n;
  }, {once: true});
})();
""" % json.dumps(OFF)


async def run(pg, C):
    sid = await pg.evaluate("() => document.querySelector('.clx-pk').getAttribute('data-section-id')")
    size = lambda v: '.pdp-option-selector[data-section-id="%s"][data-option-position="3"][data-option-value="%s"]' % (sid, v)
    C.info("6", "simulation", await pg.evaluate("() => window.__sim"))
    snap = lambda l: S.snap(pg, C, l)
    await S.mclick(pg, TIER[3], wait=700)
    a = await snap("06s 3-Pack Top Seller (no size)")
    C.check("6", "no size: nothing struck yet", not any(t["off"] for t in a["tiles"]), "none off", [t["id"] for t in a["tiles"] if t["off"]])
    await S.center(pg, size("M"))
    y1 = await pg.evaluate("() => Math.round(scrollY)")
    b = await S.box_of(pg, size("M"))
    await pg.mouse.click(b["x"], b["y"])
    await pg.wait_for_timeout(1400)
    st = await snap("06t main size M: Top Seller now has 2 unbuyable colours")
    off = [t["id"] for t in st["tiles"] if t["off"]]
    C.check("6", "struck tiles = every pack holding Mood Indigo or Hot Fudge (a0, a5)", off == ["a0", "a5"], ["a0", "a5"], off)
    C.check("6", "selected sold-out pack auto-switches to the editor: '2 Items Are Out of Stock' (disabled)",
            st["mode"] == "bundle" and st["atc"]["text"] == "2 Items Are Out of Stock" and st["atc"]["disabled"] and len([x for x in st["slots"] if "(oos)" in x]) == 2,
            "bundle, 2 struck slots", {"mode": st["mode"], "slots": st["slots"], "atc": st["atc"]})
    C.check("6", "auto-switch scrolls the bundle to the centre (TC revealTCustomPack)", abs(st["bundle"]["cy"] - st["vh"] / 2) <= 40, "centred",
            {"bundleCy": st["bundle"]["cy"], "vh": st["vh"], "scrolledBy": st["scrollY"] - y1})
    look = await pg.evaluate("""() => ['a0', 'a5'].map(id => { const t = document.querySelector('.clx-pk [data-pk-preset="' + id + '"]'); const tile = t.closest('.clx-pk__tile'); const e = tile.querySelector('[data-pk-edit]');
        return {id, media: getComputedStyle(tile.querySelector('.clx-pk__tile-media')).opacity, x: getComputedStyle(t, '::after').content, edit: getComputedStyle(e).opacity + '/' + getComputedStyle(e).pointerEvents, aria: t.getAttribute('aria-disabled'), shown: t.offsetParent !== null}; })""")
    C.check("6", "struck look: image .5, X, Customize .5 + inert", all(l["media"] == "0.5" and l["x"] == '""' and l["edit"] == "0.5/none" and l["aria"] == "true" for l in look), "all struck", look)
    await r2b.el_shot(pg, ".clx-pk__colors", "%s_%s_oos_sim_tiles" % (SITE, VP))
    await r2b.el_shot(pg, ".clx-pk__bundle", "%s_%s_oos_sim_bundle" % (SITE, VP))
    # struck tile and its Customize are inert
    await S.mclick(pg, W + '[data-pk-edit="a0"]', wait=600)
    await S.mclick(pg, W + '[data-pk-preset="a0"]', wait=600)
    s2 = await snap("06u clicks on the struck tile + its Customize")
    C.check("6", "struck tile + Customize inert", s2["slots"] == st["slots"] and s2["mode"] == "bundle", "unchanged", s2["slots"])
    # a buyable tile still works; then the 6-Pack Top Seller (has both colours) auto-switches on the tier change
    await S.mclick(pg, W + '[data-pk-preset="a1"]', wait=700)
    s3 = await snap("06v buyable tile a1")
    C.check("6", "buyable tile a1: preset, 'Add To Cart'", s3["mode"] == "preset" and s3["atc"]["inner"] == "Add To Cart", "preset", [s3["mode"], s3["atc"]["inner"]])
    await S.mclick(pg, TIER[6], wait=1200)
    s4 = await snap("06w tier 6: Top Seller holds both colours")
    C.check("6", "6-Pack Top Seller sold out at M -> editor, '2 Items Are Out of Stock'", s4["mode"] == "bundle" and s4["atc"]["text"] == "2 Items Are Out of Stock" and s4["tier"] == "6",
            "bundle", {"mode": s4["mode"], "atc": s4["atc"]["text"], "slots": s4["slots"]})
    # fix one struck slot in the popup: M is off for Mood Indigo, pick L
    idx = next(i for i, x in enumerate(s4["slots"]) if x.startswith("Mood Indigo"))
    await S.mclick(pg, W + '[data-pk-slot="%d"]' % idx, wait=900)
    p = await snap("06x popup on the struck Mood Indigo slot")
    chipM = await pg.evaluate("() => { const c = document.querySelector('.clx-pk-sheet [data-pk-size=\"M\"]'); return c.className + '|' + c.getAttribute('aria-checked'); }")
    C.check("6", "popup: M struck for Mood Indigo, confirm 'Select A Size' disabled", "is-off" in chipM and p["popup"]["confirmDisabled"] and p["popup"]["confirmInner"] == "Select A Size", "M off, disabled", [chipM, p["popup"]["confirmInner"]])
    await S.mclick(pg, OV + '[data-pk-size="L"]', wait=300)
    await S.mclick(pg, OV + "[data-pk-confirm]", scroll=False, wait=900)
    s5 = await snap("06y Mood Indigo -> L")
    C.check("6", "one struck slot left: '1 Item Is Out of Stock'", s5["atc"]["text"] == "1 Item Is Out of Stock" and s5["atc"]["disabled"], "1 Item Is Out of Stock", s5["atc"])
    mixed = s5["size"]
    C.info("2", "after the fix the bundle holds M and L -> main picker", {"label": mixed["label"], "mixed": mixed["mixed"]})
    # unfinished bundle + a struck slot: the count wins over 'Choose Legging Sizes' (TC getSubmitButtonText)
    await S.mclick(pg, TIER[3], wait=700)
    await S.mclick(pg, W + "[data-pk-byo]", wait=1200)
    await S.mclick(pg, W + '[data-pk-slot="0"]', wait=900)
    if not await pg.evaluate("() => { const b = document.querySelector('.clx-pk-sheet [data-pk-sw=\"Mood Indigo\"]'); return !!b && b.offsetParent !== null; }"):
        await S.mclick(pg, OV + "[data-pk-more]", wait=400)      # behind 'More'
    await S.mclick(pg, OV + '[data-pk-sw="Mood Indigo"]', wait=500)
    await S.mclick(pg, OV + '[data-pk-size="L"]', wait=300)
    await S.mclick(pg, OV + "[data-pk-confirm]", scroll=False, wait=900)
    await S.mclick(pg, size("L"), wait=600)
    await S.mclick(pg, size("M"), wait=1000)
    s6 = await snap("06z Custom Pack 1/3 (Mood Indigo), main size -> M")
    C.check("6", "unfinished bundle with a struck slot: '1 Item Is Out of Stock' wins over 'Choose Legging Sizes'",
            s6["atc"]["text"] == "1 Item Is Out of Stock" and s6["atc"]["disabled"] and s6["count"] == "1 / 3", "1 Item Is Out of Stock", {"atc": s6["atc"]["text"], "slots": s6["slots"], "count": s6["count"]})


async def main():
    C = S.Checks(SITE, VP)
    out = {"site": SITE, "vp": VP, "simulated": "ProductJson: %s 7/8 Length / M marked unavailable in this page only" % OFF}
    async with H.session() as s:
        if s.browser is None:
            s.browser = await s.pw.chromium.launch(headless=True)
        orig = s.browser.new_context

        async def nc(**kw):          # add the simulation to the context r2b.open_cl creates
            ctx = await orig(**kw)
            await ctx.add_init_script(SIM_JS)
            return ctx
        s.browser.new_context = nc
        pg = await r2b.open_cl(s, SITE, VP)
        try:
            await run(pg, C)
        except Exception:
            out["exception"] = traceback.format_exc()[-2500:]
            print(out["exception"])
        finally:
            out["errors"] = pg._rec.summary()
            out["rows"], out["steps"] = C.rows, C.steps
            r2b.dump(out, "oos_sim_%s_%s" % (SITE, VP))
    print("\n%s/%s oos-sim: %d checks, %d FAIL; errors %s" % (SITE, VP, len([r for r in C.rows if r["pass"] is not None]), len([r for r in C.rows if r["pass"] is False]), json.dumps(out["errors"]["bySource"])))


asyncio.run(main())
