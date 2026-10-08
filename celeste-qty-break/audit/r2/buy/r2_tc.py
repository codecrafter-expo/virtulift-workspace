"""Round-2 re-check, True Classic side (1 page load per run):  python r2_tc.py tc3 m
Buy rows (no size, size M, Custom Pack, Apply Code loading/applied), the sticky bar's show/hide positions and coverage.
Never clicks Add To Cart; /cart/add and /cart/change are aborted at the network layer as a guard."""
import asyncio, json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2lib as L
H = L.H

SK, SKB = ".liquid-pdp__sticky-add-to-cart", ".liquid-pdp__sticky-add-to-cart button"
NUM_JS = r"""() => { const t = k => { const e = document.querySelector('[data-r2=' + k + ']'); return e ? (e.innerText || '').replace(/\s+/g, ' ').trim() : null; };
  const sf = document.querySelector('[data-r2=ship_free]'); const atc = document.querySelector('[data-r2=atc]');
  return {per: t('per'), was: t('was'), total: t('total'), dc: t('dc_price'), dcBtn: t('dc_btn_text'), shipfree: sf ? !sf.className.includes('--hidden') : null,
          sfOpacity: sf ? getComputedStyle(sf).opacity : null, atc: atc ? atc.innerText.trim() : null, atcDisabled: atc ? atc.disabled : null,
          atcOpacity: atc ? getComputedStyle(atc).opacity : null, qty: (document.querySelector('[data-r2=qtysel]') || {}).value || null, url: location.pathname + location.search}; }"""


async def main(site, vp):
    t0 = time.time()
    res = {"site": site, "vp": vp, "t": time.strftime("%Y-%m-%d %H:%M:%S"), "states": {}, "nums": {}, "log": [], "errors": [], "requests": []}
    log = res["log"].append
    name = lambda st: "tc_%s_%s_%s" % (site, vp, st)
    async with H.session() as s:
        pg = await s.open(site, vp)
        pg.on("pageerror", lambda e: res["errors"].append(str(e)[:200]))
        pg.on("request", lambda r: res["requests"].append(r.method + " " + r.url[:120]) if re.search(r"/cart|/discount", r.url) else None)

        async def _abort(r):
            await r.abort()
        await pg.context.route(re.compile(r"/cart/(add|change)"), _abort)
        c = await L.cdp(pg)
        tag = lambda: pg.evaluate(L.TC_TAG_JS)
        res["tagged"] = await tag()

        async def state(key, sels=("[data-r2=row]", "[data-r2=ship]", "[data-r2=buy]")):
            await tag()
            await H.to(pg, "[data-r2=row]"); await pg.wait_for_timeout(900)
            m = await L.measure(pg, L.TC)
            m["_btn_after"] = await L.pseudo(pg, "[data-r2=dc_btn]", "::after")
            m["_btn_before"] = await L.pseudo(pg, "[data-r2=dc_btn]", "::before")
            res["states"][key] = m
            res["nums"][key] = await pg.evaluate(NUM_JS)
            m["_shot"] = await L.region(pg, list(sels), name(key))
            return m

        await state("nosize")
        if site == "tc1":
            for q in (2, 3, 6):
                try:
                    await pg.select_option("[data-r2=qtysel]", str(q)); await pg.wait_for_timeout(700)
                    res["nums"]["q%d" % q] = await pg.evaluate(NUM_JS)
                    if q == 3:
                        await state("q3")
                except Exception as e:
                    log("qty %d: %r" % (q, e))
            try:
                await pg.select_option("[data-r2=qtysel]", "1"); await pg.wait_for_timeout(500)
            except Exception:
                pass

        # ---- sticky bar (phones)
        sk = {}
        if vp.startswith("m"):
            await tag()
            g = await pg.evaluate("""() => { const a = document.querySelector('[data-r2=atc]').getBoundingClientRect(); const f = document.querySelector('[data-r2=atc]').closest('product-form, form');
                const fr = f ? f.getBoundingClientRect() : null; const pf = document.querySelector('product-form'); const pr = pf ? pf.getBoundingClientRect() : null;
                return {atcTop: a.top + scrollY, atcBottom: a.bottom + scrollY, formTag: f ? f.tagName + '.' + String(f.className).slice(0, 50) : null,
                        formBottom: fr ? fr.bottom + scrollY : null, pfBottom: pr ? pr.bottom + scrollY : null, pfTop: pr ? pr.top + scrollY : null, vh: innerHeight, docH: document.documentElement.scrollHeight}; }""")
            sk["geom"] = g
            await L.scroll_to(pg, 0); sk["top"] = await L.sticky_state(pg, SK, SKB, 900)
            await L.scroll_to(pg, g["atcTop"] - g["vh"] / 2); sk["atc_in_view"] = await L.sticky_state(pg, SK, SKB, 900)
            hi = int(max(g["atcBottom"], g["pfBottom"] or 0, g["formBottom"] or 0) + 400)
            sk["threshold"] = await L.sticky_threshold(pg, SK, SKB, int(g["atcBottom"] - g["vh"] + 40), hi, wait=1200, by_class=True)
            # how long from crossing the line to fully shown (TC: class flip, then a .5s fade)
            await L.scroll_to(pg, int(g["atcBottom"] - g["vh"] / 2)); await pg.wait_for_timeout(1500)
            await L.scroll_to(pg, hi)
            sk["timeline"] = await pg.evaluate("""async (sel) => { const el = document.querySelector(sel); const t0 = performance.now(); const out = [];
                for (let i = 0; i < 16; i++) { const cs = getComputedStyle(el); out.push([Math.round(performance.now() - t0), el.classList.contains('hidden') ? 'hidden' : 'shown', cs.visibility, Math.round(parseFloat(cs.opacity) * 100) / 100]);
                  await new Promise(r => setTimeout(r, 100)); } return out; }""", SK)
            thr = sk["threshold"].get("threshold")
            if thr:
                sk["threshold"]["atc_bottom_vs_viewport_top"] = round(thr - g["atcBottom"], 1)
                if g.get("pfBottom"):
                    sk["threshold"]["pf_bottom_vs_viewport_top"] = round(thr - g["pfBottom"], 1)
            await L.scroll_to(pg, hi); sk["past"] = await L.sticky_state(pg, SK, SKB, 1000)
            sk["measure"] = await L.measure(pg, {"sticky": SK, "sticky_btn": SKB})
            sk["fonts"] = await L.platform_fonts(c, SKB)
            sk["shot"] = await L.vshot(pg, name("sticky"))
            sk["shot_bar"] = await L.region(pg, [SK], name("sticky_bar"), pad=0, center=False)
            sk["fixed_bottom"] = await pg.evaluate(L.FIXED_BOTTOM_JS, 120)
            sk["swept"] = await pg.evaluate(L.RESTORE_SWEPT_JS, True)
            sk["past_with_swept"] = await L.sticky_state(pg, SK, SKB, 600)
            sk["fixed_bottom_with_swept"] = await pg.evaluate(L.FIXED_BOTTOM_JS, 120)
            await pg.evaluate(L.RESTORE_SWEPT_JS, False)
            await L.scroll_to(pg, int(g["docH"] / 2)); sk["mid"] = await L.sticky_state(pg, SK, SKB, 1000)
            await L.scroll_to(pg, int(g["docH"])); sk["bottom"] = await L.sticky_state(pg, SK, SKB, 1300)
            sk["bottom_fixed"] = await pg.evaluate(L.FIXED_BOTTOM_JS, 160)
            await L.scroll_to(pg, int(g["atcTop"] - g["vh"] / 2)); sk["back_up"] = await L.sticky_state(pg, SK, SKB, 1000)
        res["sticky"] = sk
        L.dump(res, "tc_%s_%s" % (site, vp))

        # ---- size M in the main picker
        hit = await pg.evaluate("""() => { const scope = document.querySelector('product-info') || document;
            for (const el of scope.querySelectorAll('label, button')) { if (el.closest('t-custom-pack')) continue; const r = el.getBoundingClientRect(); if (r.width < 4 || r.height < 4) continue;
              if ((el.innerText || '').trim() === 'M') { el.scrollIntoView({block: 'center'}); el.click(); return el.tagName + '.' + String(el.className).slice(0, 40); } } return null; }""")
        log("size M: %s" % hit); await pg.wait_for_timeout(2600)
        await state("M")
        if await L.force(c, "[data-r2=atc]", ["hover"]):
            await pg.wait_for_timeout(300)
            res["states"]["M"]["_atc_hover"] = (await L.measure(pg, {"atc": "[data-r2=atc]"}))["atc"]
            await L.force(c, "[data-r2=atc]", [])
        if not vp.startswith("m"):
            for w in (1440, 1023, 800, 768, 767):
                await pg.set_viewport_size({"width": w, "height": 900}); await pg.wait_for_timeout(700)
                await tag()
                g = await pg.evaluate("() => { const a = document.querySelector('[data-r2=atc]'); const r = a.getBoundingClientRect(); return {b: r.bottom + scrollY}; }")
                await L.scroll_to(pg, int(g["b"] + 900)); sk["w%d" % w] = await L.sticky_state(pg, SK, SKB, 1000)
            await pg.set_viewport_size({"width": 1440, "height": 900}); await pg.wait_for_timeout(800)
            res["sticky"] = sk

        # ---- Apply Code (throwaway context): loading, then applied
        await pg.evaluate("() => { try { Object.defineProperty(navigator, 'clipboard', {configurable: true, value: {writeText: t => { window.__r2clip = t; return Promise.resolve(); }}}); } catch (e) { window.__r2clipErr = String(e); } }")

        async def slow(route):
            await asyncio.sleep(2.5); await route.continue_()
        await pg.route(re.compile(r"/discount/"), slow)
        await tag(); await H.to(pg, "[data-r2=dc]"); await pg.wait_for_timeout(700)
        try:
            try:
                await pg.click("[data-r2=dc_btn]", timeout=8000)
                res["apply_click"] = "pointer"
            except Exception as e:
                res["apply_click"] = "js (%s)" % str(e).splitlines()[0][:80]
                await pg.evaluate("() => document.querySelector('[data-r2=dc_btn]').click()")
            await pg.wait_for_timeout(450)
            ld = await L.measure(pg, {k: L.TC[k] for k in ("dc", "dc_btn", "dc_btn_text", "dc_content")})
            ld["_after"] = await L.pseudo(pg, "[data-r2=dc_btn]", "::after")
            ld["_html"] = await pg.evaluate("() => document.querySelector('[data-r2=dc_btn]').outerHTML.slice(0, 900)")
            ld["_spin"] = await pg.evaluate("""() => { const b = document.querySelector('[data-r2=dc_btn]'); return [...b.querySelectorAll('*')].filter(e => e.getBoundingClientRect().width > 0)
                 .map(e => { const cs = getComputedStyle(e); const r = e.getBoundingClientRect(); return {tag: e.tagName, cls: String(e.className.baseVal !== undefined ? e.className.baseVal : e.className).slice(0, 50), w: r.width, h: r.height, anim: cs.animationName + ' ' + cs.animationDuration, mis: cs.marginInlineStart, ml: cs.marginLeft}; }); }""")
            ld["_shot"] = await L.region(pg, ["[data-r2=dc]"], name("loading"), center=False)
            res["states"]["loading"] = ld
            for _ in range(30):
                if await pg.evaluate("() => { const b = document.querySelector('.pdp-discount-code__button'); return !!b && (b.className.includes('--applied') || /getting/i.test(b.innerText)); }"):
                    break
                await pg.wait_for_timeout(500)
            await pg.unroute(re.compile(r"/discount/"))
            await pg.wait_for_timeout(800)
            res["clipboard"] = await pg.evaluate("() => ({clip: window.__r2clip || null, err: window.__r2clipErr || null})")
            await state("applied")
        except Exception as e:
            log("apply: %r" % e)

        # ---- Custom Pack (empty slots) last
        if site in ("tc3", "tc6"):
            ok = await pg.evaluate("() => { const b = document.querySelector('product-colors .liquid-pdp__custom-pack-button-wrapper'); if (b) { b.scrollIntoView({block: 'center'}); b.click(); return true; } return false; }")
            await pg.wait_for_timeout(2000)
            log("custom pack: %s url %s" % (ok, pg.url))
            if ok:
                await state("custom")
        res["secs"] = round(time.time() - t0, 1)
        res["url_end"] = pg.url
    L.dump(res, "tc_%s_%s" % (site, vp))
    print("%s %s: states %s, errors %d, secs %s" % (site, vp, list(res["states"].keys()), len(res["errors"]), res.get("secs")))
    for k, v in res["nums"].items():
        print("  ", k, v)
    print("\n".join(res["log"]))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
