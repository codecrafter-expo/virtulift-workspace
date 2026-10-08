"""QA for the pack page's Length "Compare" pop-up and tile "Size Guide" (snippets/clx-pack-guide.liquid).

    python audit/guide/qa_guide.py            # dev theme
    python audit/guide/qa_guide.py --live     # the live page (read-only)

Phone (390) and desktop (1440): the links' labels and styles, opening / closing (button, Escape, the backdrop), focus
and scroll lock, the comparison picture, every size card against custom.pdp_size_chart_data (in and cm), the Length
card, "Compare lengths" from inside the size guide, that the theme's own size chart never opens, the corrected fit tip,
no page errors, and nothing of this on the two original PDPs. Screenshots in audit/shots/guide/.
"""
import celeste_qa_ua  # noqa: F401  (CelesteQAbot on every store request)
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import harness as H  # noqa: E402

LIVE = "--live" in sys.argv
PK, US, SC = ("pk_live", "us_live", "sc_live") if LIVE else ("pk", "us", "sc")
DATA = os.path.join(os.path.dirname(HERE), "data", "guide")
MF = json.load(open(os.path.join(os.path.dirname(HERE), "data", "gallery", "pack_product_metafields.json"), encoding="utf-8"))
SCD = json.loads([m for m in MF if m["key"] == "pdp_size_chart_data"][0]["value"])
D = lambda s: str(s).replace("-", "–")


async def state(pg):
    return await pg.evaluate("""() => {
      const sid = document.querySelector('[data-clx-pk]').dataset.sectionId;
      const vis = id => { const e = document.getElementById(id); return !!(e && !e.hidden && getComputedStyle(e).display !== 'none'); };
      const panel = n => { const e = document.querySelector('#clx-pkm-' + n + '-' + sid + ' .clx-pkm__panel'); if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; };
      const theme = document.getElementById('pdp-size-chart-modal-' + sid);
      return {sid, compare: vis('clx-pkm-compare-' + sid), size: vis('clx-pkm-size-' + sid), cmpPanel: panel('compare'), sizePanel: panel('size'),
              themeModal: !!(theme && getComputedStyle(theme).display !== 'none' && theme.getBoundingClientRect().height > 0 && !theme.hidden && theme.getAttribute('aria-hidden') !== 'true' && theme.classList.contains('is-open')),
              overflow: document.documentElement.style.overflow, active: document.activeElement ? (document.activeElement.className || document.activeElement.tagName) : null};
    }""")


async def check():
    report, fails = {}, []
    def ok(name, cond, info=None):
        report[name] = {"pass": bool(cond), "info": info}
        if not cond: fails.append(name)
        print(("  PASS " if cond else "  FAIL ") + name + ("" if cond else "  " + json.dumps(info)[:700]))
    async with H.session() as s:
        for vp in ("m", "d"):
            pg = await s.open(PK, vp)
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            sid = (await state(pg))["sid"]
            # ---------------------------------------------------------------- the two links
            links = await pg.evaluate("""(sid) => {
              const c = document.querySelector('.pp-section-' + sid + ' .pdp-length-option-block .pdp-option-heading-row .clx-pk-cmp');
              const z = document.querySelector('.pdp-size-chart-link[data-size-chart-open="' + sid + '"]');
              const st = e => { if (!e) return null; const cs = getComputedStyle(e); const r = e.getBoundingClientRect();
                return {text: e.innerText.trim(), size: cs.fontSize, deco: cs.textDecorationLine, offset: cs.textUnderlineOffset, color: cs.color, right: Math.round(r.right), w: Math.round(r.width)}; };
              const fit = [...document.querySelectorAll('.clx-fit-cue')].map(e => e.innerText.trim());
              return {compare: st(c), size: st(z), rowRight: c ? Math.round(c.parentElement.getBoundingClientRect().right) : null, fit};
            }""", sid)
            want_cmp = "Compare Lengths" if vp == "d" else "Compare"
            ok("%s Compare link in the Length row, '%s', 14px underlined, right-aligned" % (vp, want_cmp),
               links["compare"] and links["compare"]["text"].replace("\xa0", " ") == want_cmp and links["compare"]["size"] == "14px"
               and links["compare"]["deco"] == "underline" and abs(links["compare"]["right"] - links["rowRight"]) <= 1, links)
            ok("%s size link reads 'Size Guide', 14px underlined, no icon" % vp,
               links["size"] and links["size"]["text"] == "Size Guide" and links["size"]["size"] == "14px" and links["size"]["deco"] == "underline", links["size"])
            ok("%s fit tip says size DOWN for more compression" % vp, any("size down for more compression" in f for f in links["fit"]) and not any("size up for more" in f for f in links["fit"]), links["fit"])
            # ---------------------------------------------------------------- Compare pop-up
            await pg.evaluate("(sid) => document.querySelector('.pp-section-' + sid + ' .clx-pk-cmp').scrollIntoView({block: 'center'})", sid)
            await pg.wait_for_timeout(300)
            await pg.locator(".clx-pk-cmp").first.click()
            await pg.wait_for_function("(sid) => { const i = document.querySelector('#clx-pkm-compare-' + sid + ' img'); return i && i.complete && i.naturalWidth > 0; }", arg=sid, timeout=15000)
            st = await state(pg)
            img = await pg.evaluate("(sid) => { const i = document.querySelector('#clx-pkm-compare-' + sid + ' img'); const m = /width=(\\d+)/.exec(i.currentSrc); return {w: m ? +m[1] : 0, ok: i.complete && i.naturalWidth > 0, cur: i.currentSrc.split('/').pop().slice(0, 80)}; }", sid)
            want_w = 620 if vp == "d" else 366
            ok("%s Compare opens: panel %dpx, picture loaded, scroll locked, focus on close" % (vp, want_w),
               st["compare"] and st["cmpPanel"][2] == want_w and img["ok"] and img["w"] >= 600 and st["overflow"] == "hidden" and "clx-pkm__close" in str(st["active"]), {"st": st, "img": img})
            await H.page_shot(pg, "guide/%s_%s_compare" % ("live" if LIVE else "dev", vp))
            await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
            st = await state(pg)
            ok("%s Escape closes it and gives the page back" % vp, not st["compare"] and st["overflow"] != "hidden" and "clx-pk-cmp" in str(st["active"]), st)
            await pg.locator(".clx-pk-cmp").first.click(); await pg.wait_for_timeout(500)
            await pg.mouse.click(5, 300); await pg.wait_for_timeout(300)
            st = await state(pg)
            ok("%s a click on the backdrop closes it" % vp, not st["compare"], st)
            # ---------------------------------------------------------------- Size Guide
            await pg.evaluate("(sid) => document.querySelector('.pdp-size-chart-link[data-size-chart-open=\"' + sid + '\"]').scrollIntoView({block: 'center'})", sid)
            await pg.wait_for_timeout(300)
            await pg.locator(".pdp-size-chart-link[data-size-chart-open='%s']" % sid).first.click()
            await pg.wait_for_timeout(700)
            st = await state(pg)
            want_w = 760 if vp == "d" else 366
            ok("%s Size Guide opens (%dpx), the theme's own size chart does not" % (vp, want_w), st["size"] and st["sizePanel"][2] == want_w and not st["themeModal"], st)
            cards = await pg.evaluate("""(sid) => [...document.querySelectorAll('#clx-pkm-size-' + sid + ' .clx-pkm__card')].map(c => ({
                size: c.querySelector('.clx-pkm__size').innerText.trim(), us: c.querySelector('.clx-pkm__us').innerText.trim(),
                vals: [...c.querySelectorAll('.clx-pkm__val')].map(v => v.innerText.trim()), bg: getComputedStyle(c).backgroundColor,
                font: getComputedStyle(c.querySelector('.clx-pkm__size')).fontFamily}))""", sid)
            want = [{"size": r["size"], "us": "US " + D(r["country_sizes"]["US"]),
                     "vals": ["%s in" % D(r["measurements"]["7/8_length"]["waist"]["in"]), "%s in" % D(r["measurements"]["7/8_length"]["hip"]["in"])]} for r in SCD["body_measurements"]]
            got = [{"size": c["size"], "us": c["us"], "vals": c["vals"]} for c in cards]
            ok("%s 5 size cards = the size chart (waist + hip, inches)" % vp, got == want, {"got": got, "want": want})
            fonts_ok = await pg.evaluate("() => document.fonts.check('40px \"Clx Pk Serif\"')")
            ok("%s size letters in the display serif" % vp, fonts_ok and "Clx Pk Serif" in cards[0]["font"], {"loaded": fonts_ok, "font": cards[0]["font"]})
            lenc = await pg.evaluate("(sid) => document.querySelector('#clx-pkm-size-' + sid + ' .clx-pkm__len').innerText.replace(/\\s+/g, ' ').trim()", sid)
            ok("%s Length card: 7/8 25″ / Full 27″ inseam" % vp, "7/8 Length 25″ inseam" in lenc and "Full Length 27″ inseam" in lenc, lenc)
            await H.page_shot(pg, "guide/%s_%s_size_in" % ("live" if LIVE else "dev", vp))
            await pg.locator("#clx-pkm-size-%s [data-pkm-unit='cm']" % sid).click(); await pg.wait_for_timeout(300)
            cm = await pg.evaluate("""(sid) => ({vals: [...document.querySelectorAll('#clx-pkm-size-' + sid + ' .clx-pkm__card')].map(c => [...c.querySelectorAll('.clx-pkm__val')].map(v => v.innerText.trim())),
                len: document.querySelector('#clx-pkm-size-' + sid + ' .clx-pkm__len').innerText.replace(/\\s+/g, ' ').trim(),
                meta: document.querySelector('#clx-pkm-size-' + sid + ' .clx-pkm__meta').innerText.trim()})""", sid)
            want_cm = [["%s cm" % D(r["measurements"]["7/8_length"]["waist"]["cm"]), "%s cm" % D(r["measurements"]["7/8_length"]["hip"]["cm"])] for r in SCD["body_measurements"]]
            ok("%s CM switches every card, the Length card and the model line" % vp,
               cm["vals"] == want_cm and "63.5 cm inseam" in cm["len"] and "68.5 cm inseam" in cm["len"] and "175.5 cm" in cm["meta"], cm)
            await H.page_shot(pg, "guide/%s_%s_size_cm" % ("live" if LIVE else "dev", vp))
            await pg.locator("#clx-pkm-size-%s [data-pkm-open='compare']" % sid).click(); await pg.wait_for_timeout(600)
            st = await state(pg)
            ok("%s 'Compare lengths' inside the guide opens the comparison" % vp, st["compare"] and not st["size"], st)
            await pg.locator("#clx-pkm-compare-%s [data-pkm-close]" % sid).click(); await pg.wait_for_timeout(300)
            st = await state(pg)
            ok("%s the close button closes it and gives the page back" % vp, not st["compare"] and not st["size"] and st["overflow"] != "hidden", st)
            # the theme's size-measure line (after a size is picked) opens the same guide
            await pg.evaluate("(sid) => { const b = document.querySelector('.pdp-option-selector[data-section-id=\"' + sid + '\"][data-option-position=\"3\"][data-option-value=\"M\"]'); if (b) b.click(); }", sid)
            await pg.wait_for_timeout(500)
            has = await pg.evaluate("(sid) => { const b = document.getElementById('bsc-size-measure-' + sid); return !!(b && !b.hidden && b.offsetParent); }", sid)
            if has:
                await pg.evaluate("(sid) => document.getElementById('bsc-size-measure-' + sid).click()", sid); await pg.wait_for_timeout(500)
                st = await state(pg)
                ok("%s the size-measure line opens the Size Guide too" % vp, st["size"] and not st["themeModal"], st)
                await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
            ok("%s no page errors" % vp, not errs, errs[:5])
        for site in (US, SC):
            pg = await s.open(site, "m")
            o = await pg.evaluate("() => ({pkm: !!document.querySelector('.clx-pkm, .clx-pk-cmp'), guide: typeof window.ClxPackGuide, size: (document.querySelector('.pdp-size-chart-link') || {}).innerText})")
            ok("%s original PDP: no pop-ups of ours, its own size link" % site, not o["pkm"] and o["guide"] == "undefined", o)
    json.dump(report, open(os.path.join(DATA, "qa_guide_live.json" if LIVE else "qa_guide.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("\n%d checks, %d failed%s" % (len(report), len(fails), (": " + ", ".join(fails)) if fails else ""))
    return not fails


if __name__ == "__main__":
    sys.exit(0 if asyncio.run(check()) else 1)
