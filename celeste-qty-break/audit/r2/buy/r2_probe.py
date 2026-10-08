"""Round-2 buy/type probe (1 page load): is the dev theme serving the local snippet, and how does the theme's
sticky bar decide to show? Read-only; never clicks anything that submits.  python r2_probe.py us m"""
import asyncio, json, os, re, sys, hashlib
sys.path.insert(0, r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit")
import harness as H

SNIP = r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/theme/snippets/clx-pack.liquid"


def local_blocks():
    src = open(SNIP, encoding="utf-8").read()
    st = re.search(r"<style>(.*?)</style>", src, re.S).group(1)
    sc = re.search(r"<script>\s*(\(function \(\) \{.*?)</script>", src, re.S).group(1)
    return st, sc


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


async def main(site, vp):
    out = {}
    async with H.session() as s:
        pg = await s.open(site, vp)
        sid = await pg.evaluate("() => document.querySelector('.clx-pk').dataset.sectionId")
        out["sid"] = sid
        blocks = await pg.evaluate("""() => {
          const st = [...document.querySelectorAll('style')].map(s => s.textContent).filter(t => t.includes('Clx Pk Sans') && t.includes('.clx-pk__atc'));
          const sc = [...document.querySelectorAll('script:not([src])')].map(s => s.textContent).filter(t => t.includes('clxPkInit'));
          return {st, sc}; }""")
        lst, lsc = local_blocks()
        lsc = lsc.replace("{{ pk_sid | json }}", json.dumps(sid))
        out["deployed_style_n"] = len(blocks["st"])
        out["deployed_script_n"] = len(blocks["sc"])
        if blocks["st"]:
            out["style_equal"] = norm(blocks["st"][0]) == norm(lst)
            out["style_md5"] = [hashlib.md5(norm(blocks["st"][0]).encode()).hexdigest(), hashlib.md5(norm(lst).encode()).hexdigest()]
        if blocks["sc"]:
            d = norm(blocks["sc"][0]); l = norm(lsc)
            out["script_equal"] = d == l or d.startswith(l[:2000]) and d.endswith(l[-2000:])
            out["script_len"] = [len(d), len(l)]
            if d != l:
                # first difference
                i = next((k for k in range(min(len(d), len(l))) if d[k] != l[k]), None)
                out["script_first_diff"] = [i, d[max(0, (i or 0) - 80):(i or 0) + 120], l[max(0, (i or 0) - 80):(i or 0) + 120]]
        if blocks["st"] and not out.get("style_equal"):
            d = norm(blocks["st"][0]); l = norm(lst)
            i = next((k for k in range(min(len(d), len(l))) if d[k] != l[k]), None)
            out["style_first_diff"] = [i, d[max(0, (i or 0) - 80):(i or 0) + 120], l[max(0, (i or 0) - 80):(i or 0) + 120]]

        # the theme's sticky bar
        out["sticky"] = await pg.evaluate("""(sid) => {
          const el = document.getElementById('pp-sticky-atc-' + sid);
          if (!el) return null;
          const cs = getComputedStyle(el); const r = el.getBoundingClientRect();
          const btn = document.getElementById('pp-sticky-atc-btn-' + sid);
          const scripts = [...document.querySelectorAll('script:not([src])')].map(s => s.textContent).filter(t => t.includes('pp-sticky-atc'));
          const snip = scripts.map(t => { const i = t.indexOf('pp-sticky-atc'); return t.slice(Math.max(0, i - 1500), i + 3500); });
          return {html: el.outerHTML.slice(0, 2500), cls: el.className, parent: el.parentElement && el.parentElement.className,
                  display: cs.display, position: cs.position, opacity: cs.opacity, visibility: cs.visibility, transform: cs.transform, transition: cs.transition,
                  zIndex: cs.zIndex, rect: [r.x, r.y, r.width, r.height], btnText: btn && btn.textContent, scripts: snip};
        }""", sid)
        out["fixed"] = await pg.evaluate("""() => [...document.querySelectorAll('body *')].filter(e => { const c = getComputedStyle(e); return c.position === 'fixed' || c.position === 'sticky'; })
            .map(e => { const r = e.getBoundingClientRect(); const c = getComputedStyle(e); return {tag: e.tagName, id: e.id, cls: String(e.className).slice(0, 80), z: c.zIndex, disp: c.display, vis: c.visibility, op: c.opacity, swept: e.getAttribute('data-audit-hidden'), r: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]}; })""")
        out["fonts"] = await pg.evaluate("""async () => { await document.fonts.ready; const f = [];
            document.fonts.forEach(x => { if (/Clx|Figtree|DM Sans/i.test(x.family)) f.push([x.family, x.weight, x.status, x.unicodeRange.slice(0, 24)]); });
            return {faces: f, check700: document.fonts.check('700 16px "Clx Pk Sans"'), check400: document.fonts.check('400 16px "Clx Pk Sans"'),
                    rootToken: getComputedStyle(document.documentElement).getPropertyValue('--clx-pk-font')}; }""")
        out["below"] = await pg.evaluate("""(sid) => { const R = document.querySelector('.clx-pk'); const a = [];
            let n = R; for (let i = 0; i < 6 && n; i++) { const sib = n.nextElementSibling; if (sib) { const r = sib.getBoundingClientRect(); a.push({lvl: i, tag: sib.tagName, cls: String(sib.className).slice(0, 80), hlb: sib.getAttribute('data-hl-block'), y: Math.round(r.top + scrollY), h: Math.round(r.height)}); } n = n.parentElement; }
            const ab = document.getElementById('pdp-add-to-bag-' + sid); const abr = ab && ab.getBoundingClientRect();
            return {chain: a, addToBag: ab ? {y: Math.round(abr.top + scrollY), h: Math.round(abr.height), vis: getComputedStyle(ab).visibility} : null, rootBottom: Math.round(R.getBoundingClientRect().bottom + scrollY)}; }""", sid)
    H.dump(out, "r2buy/probe_%s_%s" % (site, vp))
    print(json.dumps({k: v for k, v in out.items() if k not in ("sticky", "fixed")}, indent=1)[:4000])
    st = out.get("sticky") or {}
    print("STICKY", json.dumps({k: v for k, v in st.items() if k != 'scripts'}, indent=1)[:3000])
    for t in (st.get("scripts") or [])[:3]:
        print("----- SCRIPT -----\n", t[:5000])
    print("FIXED", json.dumps(out["fixed"], indent=0)[:3000])


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
