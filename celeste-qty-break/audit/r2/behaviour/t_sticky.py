"""Sticky Add To Cart on phones (row 12), one page load: every /cart/add aborted here (the real sticky add is cart test a).
States: Singles no size, 3-Pack preset no size, sizeless bundle no size, then (size chosen) empty Custom Pack, 1/3 Custom
Pack, and a complete pack (the aborted request shows what would be posted). Scrolls in steps so the theme's
IntersectionObserver sees the native button leave, as a shopper's scroll would.   usage: python t_sticky.py us m"""
import asyncio, json, os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2b
import r2snap as S
from r2b import H

SITE = sys.argv[1] if len(sys.argv) > 1 else "us"
VP = sys.argv[2] if len(sys.argv) > 2 else "m"
W = ".clx-pk "
TIER = {6: W + ".clx-pk__tiers > label:nth-child(1)", 3: W + ".clx-pk__tiers > label:nth-child(2)", 1: W + ".clx-pk__tiers > label:nth-child(3)"}

TRACE_JS = r"""() => { if (window.__trOn) { window.__tr = []; return; } window.__trOn = 1; window.__tr = [];
  const t0 = () => Math.round(performance.now());
  const top = () => { const s = (new Error().stack || '').split('\n'); const f = s.find((l, i) => i > 1 && /https?:/.test(l)) || ''; const m = f.match(/:(\d+):(\d+)\)?$/); return m ? 'html:' + m[1] : f.trim().slice(0, 80); };
  const sip = Event.prototype.stopImmediatePropagation;
  Event.prototype.stopImmediatePropagation = function () { if (this.type === 'click') window.__tr.push('stopImmediatePropagation by ' + top()); return sip.apply(this, arguments); };
  const siv = Element.prototype.scrollIntoView;
  Element.prototype.scrollIntoView = function (o) { window.__tr.push('scrollIntoView ' + (this.classList.contains('clx-pk') ? 'WIDGET' : (this.className || this.id).toString().slice(0, 50)) + ' ' + JSON.stringify(o) + ' by ' + top()); return siv.apply(this, arguments); };
}"""

STATE_JS = r"""(sid) => { const s = document.getElementById('pp-sticky-atc-' + sid), b = document.getElementById('pp-sticky-atc-btn-' + sid); if (!s || !b) return null;
  const a = getComputedStyle(s), c = getComputedStyle(b), r = b.getBoundingClientRect(), i = s.querySelector('.pp-sticky-product-info');
  return {cls: s.className, display: a.display, bar: a.backgroundColor + '|' + a.borderTopWidth + ' ' + a.borderTopColor + '|pad ' + a.padding, btn: c.backgroundColor + '|' + c.color + '|' + c.fontSize + '/' + c.fontWeight + '/' + c.lineHeight + '|' + c.textTransform + '|r' + c.borderRadius,
          text: b.innerText, w: Math.round(r.width), h: Math.round(r.height), bottom: Math.round(innerHeight - r.bottom), info: i ? getComputedStyle(i).display : null}; }"""


async def scroll_past(pg, sid):
    """Centre the widget's button (the theme's native one sits right under it), then scroll down in steps."""
    await S.center(pg, W + "[data-pk-atc]", wait=400)
    for _ in range(12):
        await pg.mouse.wheel(0, 260)
        await pg.wait_for_timeout(180)
        st = await pg.evaluate(STATE_JS, sid)
        if st and "visible" in st["cls"] and st["display"] != "none" and st["w"] > 0:
            await pg.wait_for_timeout(300)
            return st
    return await pg.evaluate(STATE_JS, sid)


async def tap(pg, C, sid, label, expect):
    st = await scroll_past(pg, sid)
    ok_bar = bool(st and "visible" in st["cls"] and st["w"] > 0)
    C.check("12", "sticky bar shown after scrolling past (%s)" % label, ok_bar, "visible", st)
    if not ok_bar:
        return None
    await pg.evaluate(TRACE_JS)
    await pg.evaluate(S.WATCH_JS, ["[data-pk-slots]", "slots"])
    await pg.evaluate(S.WATCH_JS, ["[data-audit-sizeblk]", "sz"])
    adds0 = len(pg._blocked_adds)
    y0 = await pg.evaluate("() => Math.round(scrollY)")
    b = await S.box_of(pg, "#pp-sticky-atc-btn-" + sid)
    await pg.mouse.click(b["x"], b["y"])
    seen_toast = []
    for _ in range(6):
        await pg.wait_for_timeout(200)
        seen_toast += (await pg.evaluate(S.SNAP_JS))["gate"]["toasts"]
    after = await S.snap(pg, C, "12 sticky tap: " + label)
    res = {"dy": after["scrollY"] - y0, "widgetTop": await pg.evaluate("() => Math.round(document.querySelector('.clx-pk').getBoundingClientRect().top)"),
           "sizeBlockTop": await pg.evaluate("() => { const b = document.querySelector('[data-audit-sizeblk]'); return b ? Math.round(b.getBoundingClientRect().top) : null; }"),
           "slotsShook": await pg.evaluate("() => (window.__w_slots || []).some(x => x.includes('is-shaking'))"),
           "sizeBlock": await pg.evaluate("() => (window.__w_sz || []).slice(0, 4)"), "toastSeen": sorted(set(seen_toast)), "inlineErr": after["gate"]["err"],
           "adds": len(pg._blocked_adds) - adds0, "posted": [a["body"][:5000] for a in pg._blocked_adds[adds0:]], "trace": await pg.evaluate("() => window.__tr.slice()")}
    C.info("12", "sticky tap result (%s)" % label, res)
    expect(res, after)
    return res


async def run(pg, C):
    sid = await pg.evaluate("() => document.querySelector('.clx-pk').getAttribute('data-section-id')")
    await pg.evaluate("(sid) => { const l = document.getElementById('pdp-size-label-' + sid); const b = l && l.closest('.pdp-size-option-block'); if (b) b.setAttribute('data-audit-sizeblk', '1'); }", sid)
    size = lambda v: '.pdp-option-selector[data-section-id="%s"][data-option-position="3"][data-option-value="%s"]' % (sid, v)
    st = await scroll_past(pg, sid)
    C.check("12", "TC's white bar: white, 1px #dbdbdb top border, no thumbnail/price, full-width #0b0b0b 'Add To Cart' 16/700 capitalize",
            st and st["bar"].startswith("rgb(255, 255, 255)|1px rgb(219, 219, 219)") and st["btn"].startswith("rgb(11, 11, 11)|rgb(255, 255, 255)|16px/700") and st["text"] == "Add To Cart" and st["info"] == "none"
            and "capitalize" in st["btn"], "TC bar", st)
    await r2b.page_shot(pg, "sticky_%s_%s" % (SITE, VP))

    def theme_gate(res, after):
        C.info("12", "who handled it", "theme size gate (toast + inline error + scroll to the size block)" if res["toastSeen"] or (res["inlineErr"] not in (None, "hidden")) else "widget guard / other")

    def pack_guard(label, shake):
        def f(res, after):
            C.check("12", "unfinished pack (%s): no add, scrolls to the pack%s" % (label, ", slots shake" if shake else ""),
                    res["adds"] == 0 and -10 <= res["widgetTop"] <= 160 and (res["slotsShook"] if shake else True) and not res["toastSeen"],
                    "no add; widget top in view; %sno toast" % ("slots shake; " if shake else ""), res)
        return f

    # ---- no size chosen: the theme's own size gate listens on window (capture) before the widget's guard
    await tap(pg, C, sid, "Singles, no size", theme_gate)
    await S.mclick(pg, TIER[3], wait=700)
    await tap(pg, C, sid, "3-Pack preset, no size", pack_guard("preset, no size", False))
    await S.mclick(pg, W + '[data-pk-edit="a0"]', wait=1300)
    await tap(pg, C, sid, "sizeless bundle, no size", pack_guard("sizeless bundle, no size", True))
    # ---- size chosen: the theme gate stands down; the widget's guard decides
    await S.mclick(pg, size("M"), wait=900)
    await S.mclick(pg, W + "[data-pk-byo]", wait=1300)
    await tap(pg, C, sid, "empty Custom Pack, size M", pack_guard("Custom Pack 0/3, size M", True))
    await S.mclick(pg, W + '[data-pk-slot="0"]', wait=900)
    await S.mclick(pg, ".clx-pk-sheet [data-pk-confirm]", scroll=False, wait=900)
    await tap(pg, C, sid, "Custom Pack 1/3, size M", pack_guard("Custom Pack 1/3, size M", True))
    await S.mclick(pg, W + '[data-pk-preset="a0"]', wait=900)

    def complete(res, after):
        body = " ".join(res["posted"])
        C.check("12", "complete pack: the sticky posts the pack (request aborted here; real add = cart test a)",
                res["adds"] >= 1 and "items[0][id]" in body and "items[2][id]" in body, ">=1 /cart/add with items[0..2]", {"adds": res["adds"], "posted": res["posted"][:1]})
    await tap(pg, C, sid, "complete 3-Pack Top Seller at M", complete)


async def main():
    C = S.Checks(SITE, VP)
    out = {"site": SITE, "vp": VP}
    async with H.session() as s:
        pg = await r2b.open_cl(s, SITE, VP)
        try:
            await run(pg, C)
        except Exception:
            out["exception"] = traceback.format_exc()[-2500:]
            print(out["exception"])
        finally:
            out["errors"] = pg._rec.summary()
            out["blockedAdds"] = pg._blocked_adds
            out["rows"], out["steps"] = C.rows, C.steps
            r2b.dump(out, "sticky_%s_%s" % (SITE, VP))
    print("\n%s/%s sticky: %d checks, %d FAIL; errors %s" % (SITE, VP, len([r for r in C.rows if r["pass"] is not None]), len([r for r in C.rows if r["pass"] is False]), json.dumps(out["errors"]["bySource"])))


asyncio.run(main())
