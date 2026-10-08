"""Diagnose (read-only) the theme's sticky Add To Cart: save every inline script that mentions it, find the listener on the
sticky button with its real source, then replay the failing tap (unfinished bundle, no size) with an event trace.
usage: python x03_sticky.py"""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2b
import r2snap as S
from r2b import H

OUTDIR = os.path.join(r2b.AUDIT, "data", r2b.AREA)

TRACE_JS = r"""() => {
  window.__trace = [];
  const t0 = performance.now(); const T = () => Math.round(performance.now() - t0);
  const st = () => (new Error().stack || '').split('\n').slice(2, 6).map(s => s.trim().slice(0, 140)).join(' < ');
  ['pointerdown', 'pointerup', 'touchend', 'mousedown', 'mouseup', 'click'].forEach(ty => window.addEventListener(ty, e => {
    window.__trace.push(T() + ' ' + ty + ' target=' + (e.target.id || e.target.className || e.target.tagName).toString().slice(0, 60)); }, true));
  const sip = Event.prototype.stopImmediatePropagation, sp = Event.prototype.stopPropagation, pd = Event.prototype.preventDefault;
  Event.prototype.stopImmediatePropagation = function () { if (/click|pointer|touch|mouse/.test(this.type)) window.__trace.push(T() + ' stopImmediatePropagation(' + this.type + ') ' + st()); return sip.apply(this, arguments); };
  Event.prototype.stopPropagation = function () { if (/click|pointer|touch|mouse/.test(this.type)) window.__trace.push(T() + ' stopPropagation(' + this.type + ') ' + st()); return sp.apply(this, arguments); };
  Event.prototype.preventDefault = function () { if (/click|pointer|touch|mouse/.test(this.type)) window.__trace.push(T() + ' preventDefault(' + this.type + ') ' + st()); return pd.apply(this, arguments); };
  const siv = Element.prototype.scrollIntoView;
  Element.prototype.scrollIntoView = function (o) { window.__trace.push(T() + ' scrollIntoView ' + (this.id || this.className).toString().slice(0, 60) + ' ' + JSON.stringify(o) + ' ' + st()); return siv.apply(this, arguments); };
  const sto = window.scrollTo;
  window.scrollTo = function () { window.__trace.push(T() + ' scrollTo ' + JSON.stringify([...arguments]).slice(0, 80) + ' ' + st()); return sto.apply(this, arguments); };
  const sb = window.scrollBy;
  window.scrollBy = function () { window.__trace.push(T() + ' scrollBy ' + JSON.stringify([...arguments]).slice(0, 80) + ' ' + st()); return sb.apply(this, arguments); };
  return true;
}"""


async def main():
    out = {}
    async with H.session() as s:
        pg = await r2b.open_cl(s, "us", "m")
        sid = await pg.evaluate("() => document.querySelector('.clx-pk').getAttribute('data-section-id')")
        # 1. save inline scripts mentioning the sticky bar
        scripts = await pg.evaluate(r"""() => [...document.scripts].filter(s => !s.src && /pp-sticky|sticky-atc/.test(s.textContent)).map(s => s.textContent)""")
        os.makedirs(OUTDIR, exist_ok=True)
        for i, t in enumerate(scripts):
            with open(os.path.join(OUTDIR, "x03_inline_sticky_%d.js.txt" % i), "w", encoding="utf-8") as f:
                f.write(t)
        out["inlineSaved"] = [len(t) for t in scripts]
        # 2. listener on the sticky button with its real source (scriptParsed gives each script's start line)
        cd = await pg.context.new_cdp_session(pg)
        parsed = {}
        cd.on("Debugger.scriptParsed", lambda ev: parsed.__setitem__(ev["scriptId"], ev))
        await cd.send("Debugger.enable")
        await pg.wait_for_timeout(500)
        ev = await cd.send("Runtime.evaluate", {"expression": "document.getElementById('pp-sticky-atc-btn-%s')" % sid})
        ls = await cd.send("DOMDebugger.getEventListeners", {"objectId": ev["result"]["objectId"], "depth": 0})
        rows = []
        for L in ls.get("listeners", []):
            info = parsed.get(L["scriptId"], {})
            src = (await cd.send("Debugger.getScriptSource", {"scriptId": L["scriptId"]}))["scriptSource"]
            lines = src.split("\n")
            rl = L["lineNumber"] - info.get("startLine", 0)
            col = L["columnNumber"] - (info.get("startColumn", 0) if rl == 0 else 0)
            off = sum(len(x) + 1 for x in lines[:rl]) + col if 0 <= rl < len(lines) else -1
            rows.append({"type": L["type"], "capture": L["useCapture"], "url": info.get("url", "")[-80:], "startLine": info.get("startLine"), "line": L["lineNumber"], "relLine": rl,
                         "code": src[max(0, off - 600): off + 1600] if off >= 0 else None, "scriptLen": len(src)})
        out["stickyBtnListeners"] = rows
        # 3. replay: 3-Pack, Customize a0 (no size) -> scroll past -> tap the sticky, with a trace
        await S.mclick(pg, ".clx-pk .clx-pk__tiers > label:nth-child(2)", wait=600)
        await S.mclick(pg, '.clx-pk [data-pk-edit="a0"]', wait=1300)
        await pg.evaluate(TRACE_JS)
        res = {}
        for attempt in range(2):
            await pg.evaluate("() => { const R = document.querySelector('.clx-pk'); window.scrollTo({top: R.getBoundingClientRect().bottom + scrollY + 700, behavior: 'instant'}); }")
            await pg.wait_for_timeout(1000)
            vis = await pg.evaluate("(sid) => { const s = document.getElementById('pp-sticky-atc-' + sid); const n = document.getElementById('pdp-add-to-bag-' + sid); const r = n.getBoundingClientRect(); return {cls: s.className, disp: getComputedStyle(s).display, nativeRect: [Math.round(r.top), Math.round(r.height)], y: Math.round(scrollY)}; }", sid)
            b = await S.box_of(pg, "#pp-sticky-atc-btn-" + sid)
            hit = await pg.evaluate("([x, y]) => { const e = document.elementFromPoint(x, y); return e ? (e.id || e.className || e.tagName).toString().slice(0, 80) : null; }", [b["x"], b["y"]]) if b else None
            await pg.evaluate("() => { window.__trace = []; }")
            if b and b["w"] > 0:
                await pg.mouse.click(b["x"], b["y"])
            await pg.wait_for_timeout(1300)
            tr = await pg.evaluate("() => window.__trace.slice()")
            st = await pg.evaluate(S.SNAP_JS)
            res["try%d" % attempt] = {"stickyVisible": vis, "box": b, "elementAtPoint": hit, "trace": tr, "after": {"scrollY": st["scrollY"], "mode": st["mode"], "gate": st["gate"], "slotsShaking": st["slotsShaking"]}}
        out["replay"] = res
        await pg.context.close()
    r2b.dump(out, "x03_sticky")
    for r in out["stickyBtnListeners"]:
        print("LISTENER", r["type"], "capture" if r["capture"] else "", r["url"], "startLine", r["startLine"], "line", r["line"], "len", r["scriptLen"])
        print((r["code"] or "")[:2200])
    for k, v in out["replay"].items():
        print("==", k, json.dumps(v["stickyVisible"]), "at-point:", v["elementAtPoint"], json.dumps(v["after"]))
        for t in v["trace"]:
            print("   ", t[:400])


asyncio.run(main())
