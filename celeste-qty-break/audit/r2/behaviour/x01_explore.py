"""Explore (read-only): theme size-picker / sticky DOM, the live widget build, and a sold-out search over the curated
packs using the same variant data the widget reads (ProductJson + ProductMatrixJson merge).  usage: python x01_explore.py"""
import asyncio, hashlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2b
from r2b import H

LOCAL = os.path.join(r2b.AUDIT, "..", "theme", "snippets", "clx-pack.liquid")

PROBE_JS = r"""() => {
  const R = document.querySelector('.clx-pk'); const SID = R.getAttribute('data-section-id');
  const lbl = document.getElementById('pdp-size-label-' + SID); const blk = lbl && lbl.closest('.pdp-size-option-block');
  const sticky = document.getElementById('pp-sticky-atc-' + SID); const sbtn = document.getElementById('pp-sticky-atc-btn-' + SID);
  const scripts = [...document.querySelectorAll('script')].filter(s => s.textContent.includes("'clx-pk-' + SID") || s.textContent.includes('clx-pk-sheet-'));
  return {
    sid: SID, theme: Shopify.theme.id, handle: R.dataset.handle,
    widgetScriptLen: scripts.map(s => s.textContent.length),
    has: ['syncMainFromBundle', 'revealBundle', 'clx-pk-mixed', 'shakeSize', 'arrowNav', "searchParams.set('pack'", 'aria-busy'].map(k => k + '=' + scripts.some(s => s.textContent.includes(k))),
    sizeLabel: lbl ? {text: lbl.textContent, outer: lbl.outerHTML.slice(0, 300)} : null,
    sizeBlock: blk ? {cls: blk.className, outer: blk.outerHTML.replace(/\s+/g, ' ').slice(0, 2500)} : null,
    sizeError: (document.getElementById('pdp-size-error-' + SID) || {}).outerHTML || null,
    toast: [...document.querySelectorAll('.hl-size-toast, [class*="size-toast"]')].map(e => e.outerHTML.slice(0, 300)),
    sticky: sticky ? {cls: sticky.className, display: getComputedStyle(sticky).display, outer: sticky.outerHTML.replace(/\s+/g, ' ').slice(0, 1500)} : null,
    stickyBtn: sbtn ? {text: sbtn.textContent, tag: sbtn.tagName, type: sbtn.type, form: sbtn.getAttribute('form')} : null,
    nativeAtc: (() => { const n = document.getElementById('pdp-add-to-bag-' + SID); return n ? {text: n.textContent.trim(), type: n.type, outer: n.outerHTML.slice(0, 400)} : null; })(),
    form: (() => { const f = document.getElementById('pdp-product-form-' + SID); return f ? [...new FormData(f).entries()].map(([k, v]) => k + '=' + String(v).slice(0, 40)) : null; })(),
    formInputs: (() => { const f = document.getElementById('pdp-product-form-' + SID); return f ? [...f.elements].map(e => e.tagName + ':' + e.name + ':' + (e.disabled ? 'dis' : '') + ':' + (e.type || '')) : null; })(),
    optionGroups: (() => { const g = {}; document.querySelectorAll('.pdp-option-selector[data-section-id="' + SID + '"]').forEach(b => { const p = b.getAttribute('data-option-position'); (g[p] = g[p] || []).push(b.getAttribute('data-option-value') + (b.classList.contains('active') ? '*' : '')); }); return g; })()
  };
}"""

OOS_JS = r"""() => {
  const R = document.querySelector('.clx-pk'); const SID = R.getAttribute('data-section-id');
  const j = id => { const el = document.getElementById(id + '-' + SID); try { return el ? JSON.parse(el.textContent) : null; } catch (e) { return null; } };
  const V = (j('ProductJson') || []).slice(); const O = j('ProductOptionsJson') || []; const m = j('ProductMatrixJson');
  const base = V.length; let merged = 0, overlap = 0;
  if (m && m.v && m.o) { const have = {}; V.forEach(v => have[v.id] = 1); m.v.forEach(r => { if (have[r[0]]) overlap++; });
    if (overlap >= Math.min(V.length, m.v.length) * 0.5) { const n = m.n || [];
      m.v.forEach(row => { if (have[row[0]]) return; const opts = n.map((_, k) => { const d = m.o[k] || [], ix = row[1 + k]; return ix >= 0 && ix < d.length ? d[ix] : null; }); const p = 1 + n.length;
        V.push({id: row[0], available: row[p + 2] === 1, options: opts}); merged++; }); } }
  const opt = v => (v.options || String(v.title || '').split(' / '));
  const ax = (re, d) => { const i = O.findIndex(o => re.test(String(o))); return i < 0 ? d : i; };
  const CA = ax(/colou?r/i, 0), LA = ax(/length/i, -1), ZA = ax(/size/i, O.length - 1);
  const cfg = JSON.parse(R.querySelector('[data-pk-config]').textContent);
  const names = (cfg.colours || []).map(c => c.name);
  const mp = raw => Array.isArray(raw) ? raw.map(p => (p.colours || p.colors || []).filter(c => names.includes(c))).filter(a => a.length) : [];
  const P3 = mp(cfg.presets).length ? mp(cfg.presets) : mp(cfg.defaults && cfg.defaults.presets);
  const P6 = mp(cfg.presets6).length ? mp(cfg.presets6) : mp(cfg.defaults && cfg.defaults.presets6);
  const lens = LA >= 0 ? [...new Set(V.map(v => opt(v)[LA]))] : [null];
  const sizes = [...new Set(V.map(v => opt(v)[ZA]))];
  const find = (c, l, z) => V.find(v => { const o = opt(v); return o[CA] === c && (LA < 0 || o[LA] === l) && o[ZA] === z; });
  const ok = (c, l, z) => { const v = find(c, l, z); return !!(v && v.available); };
  const hits = [];
  [[3, P3], [6, P6]].forEach(([q, P]) => P.forEach((cols, t) => lens.forEach(l => sizes.forEach(z => {
    const bad = [...new Set(cols)].filter(c => !ok(c, l, z));
    if (bad.length) hits.push({tier: q, tile: t, len: l, size: z, bad, missing: bad.filter(c => !find(c, l, z))});
  }))));
  const unavailable = V.filter(v => !v.available).map(v => opt(v).join(' / '));
  return {variants: V.length, base, merged, overlap, axes: O, CA, LA, ZA, lens, sizes, P3, P6, unavailableCount: unavailable.length,
          unavailable: unavailable.slice(0, 60), hits};
}"""


async def main():
    out = {}
    src = open(LOCAL, encoding="utf-8").read()
    m = re.search(r"<script>\s*\(function \(\) \{(.*)\}\(\)\);\s*</script>", src, re.S)
    out["localScriptChars"] = len(m.group(1)) if m else None
    out["localMd5"] = hashlib.md5(src.encode("utf-8")).hexdigest()
    async with H.session() as s:
        for site in ("us", "sc"):
            pg = await r2b.open_cl(s, site, "m")
            info = await pg.evaluate(PROBE_JS)
            oos = await pg.evaluate(OOS_JS)
            # pick a size: M, then read the label + block again
            sid = info["sid"]
            await pg.evaluate("(sid) => { const b = document.querySelector('.pdp-option-selector[data-section-id=\"' + sid + '\"][data-option-value=\"M\"]'); b && b.scrollIntoView({block:'center'}); }", sid)
            await pg.wait_for_timeout(400)
            await pg.locator('.pdp-option-selector[data-section-id="%s"][data-option-value="M"]' % sid).first.click()
            await pg.wait_for_timeout(800)
            after = await pg.evaluate("(sid) => { const l = document.getElementById('pdp-size-label-' + sid); return {label: l && l.textContent, url: location.search, blk: l && l.closest('.pdp-size-option-block').className}; }", sid)
            # sticky: scroll far past the widget
            await pg.evaluate("() => window.scrollTo(0, document.querySelector('.clx-pk').getBoundingClientRect().bottom + scrollY + 600)")
            await pg.wait_for_timeout(900)
            st = await pg.evaluate("(sid) => { const s = document.getElementById('pp-sticky-atc-' + sid); if (!s) return null; const cs = getComputedStyle(s); const b = document.getElementById('pp-sticky-atc-btn-' + sid); const r = s.getBoundingClientRect(); const bc = b && getComputedStyle(b); return {cls: s.className, display: cs.display, vis: cs.visibility, op: cs.opacity, bg: cs.backgroundColor, borderTop: cs.borderTopWidth + ' ' + cs.borderTopColor, rect: [r.x, r.y, r.width, r.height].map(Math.round), btn: b && {text: b.innerText, bg: bc.backgroundColor, color: bc.color, fs: bc.fontSize, fw: bc.fontWeight, h: Math.round(b.getBoundingClientRect().height), w: Math.round(b.getBoundingClientRect().width), tt: bc.textTransform, ff: bc.fontFamily.slice(0, 40)}}; }", sid)
            await r2b.page_shot(pg, "x01_%s_sticky_m" % site)
            out[site] = {"info": info, "afterM": after, "sticky": st, "oos": oos, "errors": pg._rec.summary()}
            await pg.context.close()
    r2b.dump(out, "x01_explore")
    for site in ("us", "sc"):
        o = out[site]
        print(site, json.dumps(o["info"]["has"]), "scriptLen", o["info"]["widgetScriptLen"], "local", out["localScriptChars"])
        print("  label", o["info"]["sizeLabel"], "-> afterM", o["afterM"])
        print("  sticky", json.dumps(o["sticky"])[:600])
        oo = o["oos"]
        print("  variants", oo["variants"], "base", oo["base"], "merged", oo["merged"], "unavail", oo["unavailableCount"], "lens", oo["lens"], "sizes", oo["sizes"])
        print("  hits", len(oo["hits"]), json.dumps(oo["hits"][:12]))
        print("  errors", json.dumps(o["errors"])[:800])


asyncio.run(main())
