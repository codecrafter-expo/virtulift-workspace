"""Round-2 re-check, Celeste side (1 page load per run):  python r2_cl.py us m
Buy rows in every state, price maths vs PACK-README 2b, the sticky bar, Apply Code (throwaway context), and the
typography inventory. /cart/add|change|update|clear are aborted at the network layer; no add-to-cart control is clicked."""
import asyncio, json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2lib as L
import r2type as TY
H = L.H

EXP = {"us": dict(unit=4990, p3=9980, p6=15999, bundle6=13941), "sc": dict(unit=3995, p3=7990, p6=15980, bundle6=None)}
SHIP_MIN = 7500


def cart_singles(site, q):
    e = EXP[site]; u = e["unit"]
    best = u * (q - q // 3)
    if e["bundle6"] and q >= 6:
        best = min(best, u * q - e["bundle6"])
    return best


def expected(site, state, promo, q=1):
    e = EXP[site]; u = e["unit"]
    p3c, p6c = L.after_code(e["p3"]), L.after_code(e["p6"])
    out = {"save3": "Save $%d" % ((u * 3 - p3c) // 100), "save6": "Save $%d" % ((u * 6 - p6c) // 100)}
    if state == 1:
        cart = cart_singles(site, q)
        basis = L.after_code(cart) if promo else cart
        out.update(total=L.money(u), per=None, was=None, dc=L.money_trim(L.after_code(u)), shipfree=basis >= SHIP_MIN, cart=cart, basis=basis)
    else:
        p = e["p3"] if state == 3 else e["p6"]
        pc = L.after_code(p)
        out.update(total=L.money(p), was=L.money(u * state), per=L.money(((pc if promo else p) // state)), dc=L.money_trim(pc),
                   shipfree=(pc if promo else p) >= SHIP_MIN, cart=p, basis=pc if promo else p)
    return out


NUM_JS = r"""() => { const R = document.querySelector('.clx-pk'); const t = s => { const e = R.querySelector(s); return e ? e.textContent.trim() : null; };
  const hid = s => { const e = R.querySelector(s); return !e || e.hidden || getComputedStyle(e).display === 'none'; };
  const sf = R.querySelector('[data-pk-shipfree]'); const atc = R.querySelector('[data-pk-atc]');
  return {mode: R.dataset.mode, qty: R.querySelector('[data-pk-qty-label]').textContent, sel: R.querySelector('[data-pk-qtyselect]').value,
    per: hid('[data-pk-per]') ? null : t('[data-pk-per-val]'), was: hid('[data-pk-was]') ? null : t('[data-pk-was]'), total: t('[data-pk-total]'),
    dc: t('.clx-pk__dc-details [data-pk-dc-price]'), dcBtnPrice: t('[data-pk-dc-btn-price]'), dcBtn: t('[data-pk-dc-btn-text]'), applied: R.querySelector('[data-pk-dc]').dataset.applied,
    shipfree: !sf.classList.contains('is-hidden'), sfOpacity: getComputedStyle(sf).opacity, sfText: sf.textContent.trim(), sfAria: sf.getAttribute('aria-hidden'), sfState: sf.dataset.state,
    atc: atc.textContent, atcDisabled: atc.disabled, atcAria: atc.getAttribute('aria-disabled'), atcOpacity: getComputedStyle(atc).opacity,
    save3: t('[data-pk-save3]'), save6: t('[data-pk-save6]'), count: t('[data-pk-count]'), colours: t('[data-pk-colors-value]')}; }"""


async def main(site, vp):
    t0 = time.time()
    res = {"site": site, "vp": vp, "t": time.strftime("%Y-%m-%d %H:%M:%S"), "states": {}, "nums": {}, "maths": [], "log": [], "errors": [],
           "console": [], "type": {"probe": [], "ref": {}, "flags": [], "inv_n": 0}, "requests": []}
    log = res["log"].append
    name = lambda st: "cl_%s_%s_%s" % (site, vp, st)
    async with H.session() as s:
        pg = await s.open(site, vp)
        pg.on("pageerror", lambda e: res["errors"].append(str(e)[:300]))
        pg.on("console", lambda m: res["console"].append((m.type, m.text[:200])) if m.type in ("error", "warning") else None)
        pg.on("request", lambda r: res["requests"].append(r.method + " " + r.url[:140]) if re.search(r"/cart|/discount|/checkout", r.url) else None)
        # hard guard: nothing in this run can change a cart
        async def _abort(r):
            await r.abort()
        await pg.context.route(re.compile(r"/cart/(add|change|update|clear)"), _abort)
        c = await L.cdp(pg)
        sid = await pg.evaluate("() => document.querySelector('.clx-pk').dataset.sectionId")
        SK, SKB = '[id="pp-sticky-atc-%s"]' % sid, '[id="pp-sticky-atc-btn-%s"]' % sid
        MAP = dict(L.CL); MAP["sticky"] = SK; MAP["sticky_btn"] = SKB
        res["sid"] = sid
        res["fonts"] = await pg.evaluate(TY.FONTCHECK_JS)
        done, seen, nid = set(), {}, [0]
        res["type"]["ref"] = seen

        async def js(code, wait=700):
            r = await pg.evaluate(code); await pg.wait_for_timeout(wait); return r

        tier = lambda n: js("() => { const i = document.querySelector('.clx-pk [data-pk-tier][value=\"%d\"]'); i.closest('label').click(); return i.checked; }" % n, 900)
        byo = lambda: js("() => { const b = document.querySelector('.clx-pk [data-pk-byo]'); if (!b) return false; b.click(); return true; }", 1100)
        customize = lambda: js("() => { const b = document.querySelector('.clx-pk__tile-btn[aria-checked=\"true\"] [data-pk-edit]') || document.querySelector('.clx-pk [data-pk-edit]'); if (!b) return false; b.click(); return true; }", 1100)
        empty_slot = lambda: js("() => { const b = document.querySelector('.clx-pk [data-pk-slot-empty]'); if (!b) return false; b.click(); return true; }", 1300)
        filled_slot = lambda: js("() => { const b = document.querySelector('.clx-pk [data-pk-slot-filled]'); if (!b) return false; b.click(); return true; }", 1300)
        close = lambda: js("() => { const b = document.querySelector('.clx-pk-sheet [data-pk-close]'); if (b) b.click(); return !!b; }", 900)
        preset0 = lambda: js("() => { const b = document.querySelector('.clx-pk [data-pk-preset]'); if (!b) return false; b.click(); return document.querySelector('.clx-pk').dataset.mode; }", 900)

        async def qty(n):
            await pg.select_option(".clx-pk [data-pk-qtyselect]", str(n)); await pg.wait_for_timeout(350)

        async def nums(key, state, promo, q=1):
            n = await pg.evaluate(NUM_JS)
            res["nums"][key] = n
            ex = expected(site, state, promo, q)
            chk = {"total": n["total"] == ex["total"], "per": n["per"] == ex["per"], "was": n["was"] == ex["was"], "dc": n["dc"] == ex["dc"],
                   "shipfree": n["shipfree"] == ex["shipfree"], "save3": n["save3"] == ex["save3"], "save6": n["save6"] == ex["save6"]}
            res["maths"].append({"key": key, "promo": promo, "q": q, "shown": {k: n[k] for k in ("total", "per", "was", "dc", "shipfree", "save3", "save6", "sfOpacity")},
                                 "expected": ex, "ok": all(chk.values()), "bad": [k for k, v in chk.items() if not v]})
            return n

        async def state(key, shot=True, sels=(".clx-pk .clx-pk__price-row", ".clx-pk .clx-pk__ship", ".clx-pk .clx-pk__buy")):
            await H.to(pg, ".clx-pk .clx-pk__price-row"); await pg.wait_for_timeout(500)
            m = await L.measure(pg, MAP)
            m["_spinner"] = await L.pseudo(pg, ".clx-pk .clx-pk__dc-btn", "::after")
            res["states"][key] = m
            if shot:
                m["_shot"] = await L.region(pg, list(sels), name(key))
            return m

        async def typeprobe(st, roots=(".clx-pk",)):
            try:
                res["type"]["probe"] += await TY.width_probe(pg, vp, SKB, done)
                await TY.ref_check(pg, vp, seen)
                inv, flags = await TY.inventory(pg, c, list(roots), st, nid[0])
                nid[0] += len(inv) + 1000
                res["type"]["inv_n"] += len(inv); res["type"]["flags"] += flags
                res["type"].setdefault("inv", {})[st] = [{k: o.get(k) for k in ("text", "path", "fontSize", "fontWeight", "lineHeight", "letterSpacing", "textTransform", "color", "tw", "lines", "platformFonts")} for o in inv]
            except Exception as e:
                log("typeprobe %s failed: %r" % (st, e))

        async def step(label, coro):
            try:
                return await coro
            except Exception as e:
                log("STEP %s failed: %r" % (label, e)); return None

        # ---------- 1. Singles, no size
        await H.to(pg, ".clx-pk .clx-pk__price-row"); await pg.wait_for_timeout(800)
        await step("s1", state("s1_nosize")); await nums("s1_nosize", 1, False)
        await typeprobe("s1_nosize")
        n_req = len(res["requests"])
        await pg.evaluate("() => { window.__r2shake = 0; const lbl = document.querySelector('[id^=\"pdp-size-label-\"]'); const blk = lbl && lbl.closest('.pdp-size-option-block');"
                          " if (blk) new MutationObserver(() => { if (blk.classList.contains('clx-pk-highlight')) window.__r2shake++; }).observe(blk, {attributes: true, attributeFilter: ['class']}); }")
        url0 = pg.url
        await pg.click(".clx-pk [data-pk-atc]", force=True); await pg.wait_for_timeout(900)
        res["nosize_click"] = {"shakes": await pg.evaluate("() => window.__r2shake"), "cart_requests": [r for r in res["requests"][n_req:] if "/cart/add" in r],
                               "navigated": pg.url != url0, "toast": await pg.evaluate("() => { const t = document.querySelector('.toast'); return t ? getComputedStyle(t).display + ' ' + (t.innerText || '').trim().slice(0, 60) : null; }")}
        # Singles quantity 2 / 3 / 6 (row should stay per item; badge follows the real cart)
        for q in (2, 3, 6):
            await qty(q); await nums("s1_q%d" % q, 1, False, q)
            if q == 3:
                await step("q3", state("s1_q3"))
        await qty(1)
        # ---------- 2. 3-Pack and 6-Pack presets, no size
        await tier(3); await step("p3", state("p3_nosize")); await nums("p3_nosize", 3, False); await typeprobe("p3_nosize")
        tog = await js("() => { const a = document.querySelector('.clx-pk [data-pk-colors-toggle]'); if (a && !a.hidden) { a.click(); return a.textContent; } return null; }", 400)
        if tog:
            await typeprobe("p3_colors_open"); await js("() => document.querySelector('.clx-pk [data-pk-colors-toggle]').click()", 300)
        await tier(6); await step("p6", state("p6_nosize")); await nums("p6_nosize", 6, False); await typeprobe("p6_nosize")
        # ---------- 3. Custom 6 and 3 (empty), popup add without a size
        await byo(); await step("c6", state("c6_empty")); await nums("c6_empty", 6, False)
        if await empty_slot():
            await typeprobe("popup_add_nosize", (".clx-pk-sheet",))
            res["states"]["popup_add_nosize"] = {"shot": await L.vshot(pg, name("popup_add_nosize"))}
            await close()
        await tier(3); await byo(); await step("c3", state("c3_empty")); await nums("c3_empty", 3, False); await typeprobe("c3_empty")
        # ---------- 4. size M via the PDP's own picker
        hit = await pg.evaluate("""() => { for (const b of document.querySelectorAll('.pdp-option-selector[data-option-value]')) {
              const r = b.getBoundingClientRect(); if (r.width < 4) continue; if (/^(m|medium)$/i.test(b.getAttribute('data-option-value').trim())) { b.scrollIntoView({block: 'center'}); b.click(); return b.getAttribute('data-option-position') + ':' + b.getAttribute('data-option-value'); } } return null; }""")
        log("size M: %s" % hit); await pg.wait_for_timeout(1300)
        await tier(1); await step("s1M", state("s1_M")); await nums("s1_M", 1, False); await typeprobe("s1_M")
        # main button hover (CDP-forced)
        if await L.force(c, ".clx-pk [data-pk-atc]", ["hover"]):
            await pg.wait_for_timeout(250)
            res["states"]["s1_M"]["_atc_hover"] = (await L.measure(pg, {"atc": MAP["atc"]}))["atc"]
            await L.force(c, ".clx-pk [data-pk-atc]", [])
        for q in (2, 3, 6):
            await qty(q); await nums("s1_M_q%d" % q, 1, False, q)
        await qty(1)
        await tier(3); await step("p3M", state("p3_M")); await nums("p3_M", 3, False)
        await customize(); await step("b3M", state("b3_M_filled", sels=(".clx-pk .clx-pk__bundle", ".clx-pk .clx-pk__buy"))); await nums("b3_M_filled", 3, False)
        await typeprobe("b3_M_filled")
        if await filled_slot():
            await typeprobe("popup_edit_M", (".clx-pk-sheet",))
            res["states"]["popup_edit_M"] = {"shot": await L.vshot(pg, name("popup_edit_M"))}
            await close()
        await byo()
        if await empty_slot():
            await typeprobe("popup_add_M", (".clx-pk-sheet",))
            res["states"]["popup_add_M"] = {"shot": await L.vshot(pg, name("popup_add_M"))}
            await close()
        await tier(6); await step("p6M", state("p6_M")); await nums("p6_M", 6, False); await typeprobe("p6_M")
        await customize(); await typeprobe("b6_M_filled")
        log("back to preset: %s" % await preset0())
        # gap below the main button (B-09): next laid-out, visible block after the widget
        res["below_gap"] = await pg.evaluate("""() => { const R = document.querySelector('.clx-pk'); const atc = R.querySelector('[data-pk-atc]').getBoundingClientRect();
            const all = [...document.querySelectorAll('body *')]; const i = all.indexOf(R); let nxt = null;
            for (let k = i + 1; k < all.length; k++) { const e = all[k]; if (R.contains(e) || e.closest('.clx-pk-sheet')) continue; const cs = getComputedStyle(e); const r = e.getBoundingClientRect();
              if (cs.visibility === 'hidden' || cs.display === 'none' || r.height < 2 || r.width < 2 || cs.position === 'fixed') continue;
              if (r.top + scrollY < atc.bottom + scrollY - 1) continue; nxt = e; break; }
            const r = nxt && nxt.getBoundingClientRect();
            return {atcBottom: Math.round((atc.bottom + scrollY) * 10) / 10, next: nxt ? {tag: nxt.tagName, cls: String(nxt.className).slice(0, 80), text: (nxt.innerText || '').trim().slice(0, 60), top: Math.round((r.top + scrollY) * 10) / 10} : null,
                    gap: nxt ? Math.round((r.top - atc.bottom) * 10) / 10 : null}; }""")
        res["states"]["below"] = {"shot": await L.region(pg, [".clx-pk .clx-pk__buy", ".pdp-cross-sell-tabs-section"], name("below"), center=True)}

        # ---------- 5. sticky bar
        sk = {}
        if vp.startswith("m"):
            g = await pg.evaluate("""([skb]) => { const a = document.querySelector('.clx-pk [data-pk-atc]').getBoundingClientRect(); const ab = document.querySelector('[id^="pdp-add-to-bag-"]').getBoundingClientRect();
                return {atcTop: a.top + scrollY, atcBottom: a.bottom + scrollY, abTop: ab.top + scrollY, abBottom: ab.bottom + scrollY, vh: innerHeight, docH: document.documentElement.scrollHeight}; }""", [SKB])
            sk["geom"] = g
            await L.scroll_to(pg, 0); sk["top"] = await L.sticky_state(pg, SK, SKB, 900)
            await L.scroll_to(pg, g["atcTop"] - g["vh"] / 2); sk["atc_in_view"] = await L.sticky_state(pg, SK, SKB, 900)
            sk["threshold"] = await L.sticky_threshold(pg, SK, SKB, int(g["atcBottom"] - g["vh"] + 40), int(g["abBottom"] + 300), wait=650)
            thr = sk["threshold"].get("threshold")
            if thr:
                sk["threshold"]["atc_bottom_vs_viewport_top"] = round(thr - g["atcBottom"], 1)   # >0: bar shows that far after the button left the top
            await L.scroll_to(pg, int(g["abBottom"] + 300)); sk["past"] = await L.sticky_state(pg, SK, SKB, 900)
            sk["measure"] = await L.measure(pg, {"sticky": SK, "sticky_btn": SKB, "info": SK + " .pp-sticky-product-info"})
            sk["fonts"] = await L.platform_fonts(c, SKB)
            sk["shot"] = await L.vshot(pg, name("sticky"))
            sk["shot_bar"] = await L.region(pg, [SK], name("sticky_bar"), pad=0, center=False)
            sk["fixed_bottom"] = await pg.evaluate(L.FIXED_BOTTOM_JS, 120)
            sk["swept"] = await pg.evaluate(L.RESTORE_SWEPT_JS, True)
            sk["past_with_swept"] = await L.sticky_state(pg, SK, SKB, 600)
            sk["fixed_bottom_with_swept"] = await pg.evaluate(L.FIXED_BOTTOM_JS, 120)
            await pg.evaluate(L.RESTORE_SWEPT_JS, False)
            await L.scroll_to(pg, int(g["docH"] / 2)); sk["mid"] = await L.sticky_state(pg, SK, SKB, 900)
            await L.scroll_to(pg, int(g["docH"])); sk["bottom"] = await L.sticky_state(pg, SK, SKB, 1200)
            sk["bottom_fixed"] = await pg.evaluate(L.FIXED_BOTTOM_JS, 160)
            sk["bottom_shot"] = await L.vshot(pg, name("sticky_pagebottom"))
            await L.scroll_to(pg, int(g["atcTop"] - g["vh"] / 2)); sk["back_up"] = await L.sticky_state(pg, SK, SKB, 900)
            # bar under an open popup: shown bar + popup open -> the popup must sit on top
            await L.scroll_to(pg, int(g["abBottom"] + 300)); await pg.wait_for_timeout(700)
            await pg.evaluate("() => { const b = document.querySelector('.clx-pk [data-pk-slot-empty], .clx-pk [data-pk-slot-filled]'); if (b) b.click(); }")
            await pg.wait_for_timeout(1200)
            sk["popup_over_bar"] = await pg.evaluate("""([skb]) => { const b = document.querySelector(skb); const r = b.getBoundingClientRect(); const hit = document.elementFromPoint(r.left + r.width / 2, Math.min(innerHeight - 2, r.top + r.height / 2));
                return {sheetOpen: document.querySelector('.clx-pk-sheet').dataset.open, hit: hit ? hit.tagName + '.' + String(hit.className).slice(0, 50) : null, barShown: getComputedStyle(b.closest('.pp-sticky-atc')).display}; }""", [SKB])
            await close()
            # typography of the bar's label
            await L.scroll_to(pg, int(g["abBottom"] + 300)); await pg.wait_for_timeout(800)
            res["type"]["probe"] += await TY.width_probe(pg, vp, SKB, done)
        else:
            # desktop and tablet widths: the bar must stay hidden even past the buy box
            g = await pg.evaluate("() => { const ab = document.querySelector('[id^=\"pdp-add-to-bag-\"]').getBoundingClientRect(); return {abBottom: ab.bottom + scrollY}; }")
            for w in (1440, 1023, 800, 768, 767):
                await pg.set_viewport_size({"width": w, "height": 900}); await pg.wait_for_timeout(500)
                g = await pg.evaluate("() => { const ab = document.querySelector('[id^=\"pdp-add-to-bag-\"]').getBoundingClientRect(); return {abBottom: ab.bottom + scrollY}; }")
                await L.scroll_to(pg, int(g["abBottom"] + 400)); sk["w%d" % w] = await L.sticky_state(pg, SK, SKB, 900)
            await pg.set_viewport_size({"width": 1440, "height": 900}); await pg.wait_for_timeout(600)
        res["sticky"] = sk
        L.dump(res, "cl_%s_%s" % (site, vp))

        # ---------- 5b. layout extras: does the code row push past the column / viewport? what makes the band under the button?
        res["overflow"] = await pg.evaluate("""() => { const b = document.querySelector('.clx-pk [data-pk-dc-btn]'); const r = b.getBoundingClientRect(); let clip = null, n = b.parentElement;
            while (n && n !== document.documentElement) { const cs = getComputedStyle(n); if (/(hidden|clip)/.test(cs.overflowX)) { clip = n.tagName + '.' + String(n.className).slice(0, 60); break; } n = n.parentElement; }
            return {docSW: document.documentElement.scrollWidth, bodySW: document.body.scrollWidth, iw: innerWidth, btnRight: Math.round(r.right * 10) / 10,
                    colRight: Math.round(document.querySelector('.clx-pk').getBoundingClientRect().right * 10) / 10, clipAncestor: clip,
                    htmlOX: getComputedStyle(document.documentElement).overflowX, bodyOX: getComputedStyle(document.body).overflowX}; }""")
        res["parents"] = await pg.evaluate("""() => { const out = []; let n = document.querySelector('.clx-pk');
            for (let i = 0; i < 5 && n; i++) { const cs = getComputedStyle(n); const r = n.getBoundingClientRect(); const nx = n.nextElementSibling; const nr = nx && nx.getBoundingClientRect();
              out.push({tag: n.tagName, cls: String(n.className).slice(0, 70), hlb: n.getAttribute('data-hl-block'), disp: cs.display, gap: cs.rowGap, mar: cs.margin, pad: cs.padding, bottom: Math.round(r.bottom + scrollY),
                        next: nx ? {tag: nx.tagName, cls: String(nx.className).slice(0, 60), hlb: nx.getAttribute('data-hl-block'), top: Math.round(nr.top + scrollY), h: Math.round(nr.height), mar: getComputedStyle(nx).margin} : null});
              n = n.parentElement; }
            return out; }""")
        # throwaway preview of the code-row fix (style injected into this headless page only, removed afterwards)
        FIXCSS = ".clx-pk__dc{grid-template-columns:minmax(0,1fr)}.clx-pk__dc-btn{min-width:92px;padding-left:8px;padding-right:8px}"
        await pg.evaluate("css => { const st = document.createElement('style'); st.id = 'r2-fix'; st.textContent = css; document.head.appendChild(st); }", FIXCSS)
        fx = {}
        for q in (1, 3, 6):
            await tier(q)
            await H.to(pg, ".clx-pk .clx-pk__dc"); await pg.wait_for_timeout(300)
            m = await L.measure(pg, {k: MAP[k] for k in ("row", "dc", "dc_content", "dc_details", "dc_offer", "dc_btn", "dc_price")})
            fx["t%d" % q] = {k: (v["x"], v["w"], v["h"], v.get("lines")) for k, v in m.items() if v}
            fx["t%d_shot" % q] = await L.region(pg, [".clx-pk .clx-pk__price-row"], name("fixpreview_t%d" % q))
        fx["docSW"] = await pg.evaluate("() => document.documentElement.scrollWidth")
        res["fixpreview"] = fx
        await pg.evaluate("() => { const st = document.getElementById('r2-fix'); if (st) st.remove(); }")
        await pg.wait_for_timeout(300)

        # ---------- 6. Apply Code (throwaway context): loading, applied, then every state again with the code
        await tier(3); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { try { Object.defineProperty(navigator, 'clipboard', {configurable: true, value: {writeText: t => { window.__r2clip = t; return Promise.resolve(); }}}); } catch (e) { window.__r2clipErr = String(e); } }")

        async def slow(route):
            await asyncio.sleep(2.5); await route.continue_()
        await pg.route(re.compile(r"/discount/"), slow)
        await H.to(pg, ".clx-pk .clx-pk__dc"); await pg.wait_for_timeout(500)
        await pg.click(".clx-pk [data-pk-dc-btn]")
        await pg.wait_for_timeout(450)
        ld = await L.measure(pg, {"dc": MAP["dc"], "dc_btn": MAP["dc_btn"], "dc_btn_text": MAP["dc_btn_text"], "dc_content": MAP["dc_content"]})
        ld["_spinner"] = await L.pseudo(pg, ".clx-pk .clx-pk__dc-btn", "::after")
        ld["_shot"] = await L.region(pg, [".clx-pk .clx-pk__dc"], name("loading"), center=False)
        res["states"]["loading"] = ld
        for _ in range(30):
            if await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-dc]').dataset.applied") == "true":
                break
            await pg.wait_for_timeout(500)
        res["clipboard"] = await pg.evaluate("() => ({clip: window.__r2clip || null, err: window.__r2clipErr || null})")
        await pg.unroute(re.compile(r"/discount/"))
        await step("a3", state("a_p3")); await nums("a_p3", 3, True)
        res["type"]["probe"] += await TY.width_probe(pg, vp, SKB, done)
        await tier(6); await step("a6", state("a_p6")); await nums("a_p6", 6, True)
        await tier(1); await step("a1", state("a_s1")); await nums("a_s1", 1, True)
        for q in (2, 3, 6):
            await qty(q); await nums("a_s1_q%d" % q, 1, True, q)
            if q == 3:
                await step("a1q3", state("a_s1_q3"))
        await qty(1)
        await tier(3); await customize(); await nums("a_b3", 3, True)
        await preset0(); await tier(6); await customize(); await nums("a_b6", 6, True)
        res["secs"] = round(time.time() - t0, 1)
    L.dump(res, "cl_%s_%s" % (site, vp))
    bad = [m for m in res["maths"] if not m["ok"]]
    print("%s %s: %d states, maths %d/%d ok, type probes %d, flags %d, errors %d, secs %s" % (site, vp, len(res["states"]), len(res["maths"]) - len(bad), len(res["maths"]),
          len(res["type"]["probe"]), len(res["type"]["flags"]), len(res["errors"]), res.get("secs")))
    for b in bad:
        print("  MATH", b["key"], b["bad"], {k: (b["shown"].get(k), b["expected"].get(k)) for k in b["bad"]})
    print("\n".join(res["log"]))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
