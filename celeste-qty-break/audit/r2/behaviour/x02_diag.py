"""Diagnose (read-only): who handles the sticky Add To Cart tap, when the theme shows its sticky bar, and which theme CSS
keeps an .active size button looking selected under .clx-pk-mixed.  usage: python x02_diag.py"""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2b
from r2b import H

CSS_JS = r"""(sid) => {
  const l = document.getElementById('pdp-size-label-' + sid); const blk = l.closest('.pdp-size-option-block');
  const btn = blk.querySelector('.pdp-option-selector.active') || blk.querySelector('.pdp-option-selector');
  const out = [];
  const walk = (rules, href, media) => { for (const r of rules) {
      if (r.cssRules && !r.selectorText) { walk(r.cssRules, href, (r.conditionText || r.media && r.media.mediaText || '')); continue; }
      if (!r.selectorText) continue;
      let hit = false; try { hit = btn.matches(r.selectorText); } catch (e) {}
      if (!hit) continue;
      const st = r.style; const props = [];
      for (let i = 0; i < st.length; i++) { const p = st[i]; if (/border|shadow|outline|background|color|font-weight/.test(p)) props.push(p + ':' + st.getPropertyValue(p) + (st.getPropertyPriority(p) ? ' !' + st.getPropertyPriority(p) : '')); }
      if (props.length) out.push({sel: r.selectorText.slice(0, 300), props, href: (href || 'inline').slice(-80), media});
  } };
  for (const ss of document.styleSheets) { try { walk(ss.cssRules, ss.href, ''); } catch (e) { out.push({err: String(e).slice(0, 80), href: ss.href}); } }
  return {btn: btn.outerHTML.slice(0, 300), cls: btn.className, rules: out};
}"""


async def main():
    out = {}
    async with H.session() as s:
        pg = await r2b.open_cl(s, "us", "m")
        sid = await pg.evaluate("() => document.querySelector('.clx-pk').getAttribute('data-section-id')")
        # theme scripts that mention the sticky bar
        srcs = await pg.evaluate(r"""() => [...document.scripts].map(s => ({src: s.src, len: s.textContent.length, inline: !s.src, hit: s.textContent.includes('pp-sticky-atc') || s.textContent.includes('sticky-atc')}))""")
        hits = [x for x in srcs if x["hit"]]
        ext = [x["src"] for x in srcs if x["src"] and "/cdn/shop/t/" in x["src"]]
        out["inlineStickyScripts"] = hits
        found = []
        for u in ext:
            try:
                txt = await pg.evaluate("async (u) => (await fetch(u)).text()", u)
            except Exception as e:
                continue
            for mm in re.finditer(r"sticky", txt):
                pass
            if "pp-sticky" in txt or "sticky-atc" in txt:
                idx = [m.start() for m in re.finditer(r"pp-sticky|sticky-atc", txt)]
                found.append({"src": u[-90:], "n": len(idx), "snips": [txt[max(0, i - 400): i + 600] for i in idx[:6]]})
        # inline scripts
        inl = await pg.evaluate(r"""() => [...document.scripts].filter(s => !s.src && (s.textContent.includes('pp-sticky-atc') || s.textContent.includes('sticky-atc'))).map(s => { const t = s.textContent; const out = []; let i = -1;
            while ((i = t.indexOf('sticky', i + 1)) !== -1 && out.length < 12) out.push(t.slice(Math.max(0, i - 300), i + 500)); return {len: t.length, snips: out}; })""")
        out["themeStickyCode"] = found
        out["inlineStickyCode"] = inl
        # listeners on the sticky button, window, document (CDP)
        cd = await pg.context.new_cdp_session(pg)
        await cd.send("Debugger.enable")
        await cd.send("DOM.enable")
        lst = {}
        for name, expr in (("stickyBtn", "document.getElementById('pp-sticky-atc-btn-%s')" % sid), ("sticky", "document.getElementById('pp-sticky-atc-%s')" % sid),
                           ("window", "window"), ("document", "document"), ("nativeAtc", "document.getElementById('pdp-add-to-bag-%s')" % sid)):
            ev = await cd.send("Runtime.evaluate", {"expression": expr})
            oid = ev["result"].get("objectId")
            if not oid:
                continue
            ls = await cd.send("DOMDebugger.getEventListeners", {"objectId": oid, "depth": 0})
            rows = []
            for L in ls.get("listeners", []):
                if L["type"] not in ("click", "pointerdown", "pointerup", "touchstart", "touchend", "mousedown", "mouseup", "scroll"):
                    continue
                snippet = ""
                try:
                    srcd = await cd.send("Debugger.getScriptSource", {"scriptId": L["scriptId"]})
                    lines = srcd["scriptSource"].split("\n")
                    ln = lines[L["lineNumber"]] if L["lineNumber"] < len(lines) else ""
                    snippet = ln[max(0, L["columnNumber"] - 60): L["columnNumber"] + 700]
                except Exception as e:
                    snippet = "ERR " + str(e)[:60]
                rows.append({"type": L["type"], "capture": L["useCapture"], "once": L.get("once"), "line": L["lineNumber"], "col": L["columnNumber"], "scriptId": L["scriptId"], "code": snippet})
            lst[name] = rows
        # map scriptIds to urls
        out["listeners"] = lst
        out["css"] = await pg.evaluate(CSS_JS, sid)
        # click size M then read the active button rules
        await pg.locator('.pdp-option-selector[data-section-id="%s"][data-option-position="3"][data-option-value="M"]' % sid).first.click()
        await pg.wait_for_timeout(700)
        await pg.evaluate("(sid) => document.getElementById('pdp-size-label-' + sid).closest('.pdp-size-option-block').classList.add('clx-pk-mixed')", sid)
        out["cssActiveMixed"] = await pg.evaluate(CSS_JS, sid)
        out["activeComputed"] = await pg.evaluate("""(sid) => { const b = document.querySelector('.pdp-option-selector.active[data-section-id="' + sid + '"][data-option-position="3"]'); const c = getComputedStyle(b);
            return {border: c.borderTopColor + ' ' + c.borderTopWidth, shadow: c.boxShadow, bg: c.backgroundColor, outline: c.outline}; }""", sid)
        await pg.context.close()
    r2b.dump(out, "x02_diag")
    print(json.dumps(out["inlineStickyScripts"])[:600])
    for f in out["themeStickyCode"]:
        print("== theme", f["src"], f["n"])
    for k, v in out["listeners"].items():
        print("== listeners", k)
        for r in v:
            print("  ", r["type"], "capture" if r["capture"] else "", "line", r["line"], "|", r["code"][:300].replace("\n", " "))
    print("== active computed under clx-pk-mixed", out["activeComputed"])
    for r in out["cssActiveMixed"]["rules"]:
        if any(("border" in p or "shadow" in p) for p in r.get("props", [])):
            print("  ", r.get("sel"), "|", r.get("props"), "|", r.get("href"), r.get("media"))


asyncio.run(main())
